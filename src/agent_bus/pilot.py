"""Subscription ticket profile. The local owner, not the participant, controls transitions."""

from __future__ import annotations

import asyncio
from contextlib import nullcontext
import json
import os
from pathlib import Path
import time
from uuid import uuid4, UUID

import click

from agent_bus import learning, pilot_fixture as fixture, procedures, subscription, ticket as jobs
from agent_bus.procedures import digest
from agent_bus.ticket_runtime import Data, LIMIT, require, usage as measured

MODES = ("individual", "revision-secuencial")
SCENARIOS = (
    "ok",
    "repair",
    "bad",
    "reject",
    "always-reject",
    "lost",
    "malformed",
    "tests",
    "outside",
    "unchanged",
    "pause",
    "quota",
    "slow",
    "no-notify",
    "checkpoint",
)


def home() -> Path:
    return Path.home() / ".local/share/agent-bus/pilots"


def stamp(value: object) -> str:
    return digest(json.dumps(value, sort_keys=True).encode())


def history(repo: Path, ref: str) -> str:
    return digest(jobs.git(repo, "reflog", "show", "--format=%H:%gs", ref).encode())


def event(folder: Path, d: Data, phase: str, reason: str) -> None:
    d["events"].append(
        dict(
            at=time.time(),
            previous=d["phase"],
            phase=phase,
            reason=reason,
            sha=d.get("sha"),
            owner=d["owner"],
        )
    )
    d["phase"] = phase
    jobs.save(folder, d)


def authority(d: Data) -> str:
    return stamp(
        [
            d[k]
            for k in (
                "pilot",
                "text",
                "base",
                "repo",
                "branch",
                "started",
                "files",
                "tests",
                "rules",
                "model",
            )
        ]
    )


def valid(folder: Path, d: Data) -> None:
    policy = d["pilot"]
    require(
        (folder / "authority").read_text() == authority(d)
        and policy["uid"] == os.getuid()
        and policy["id"] == folder.name
        and policy["skills"] == procedures.INDEX
        and policy["checks"]
        == fixture.fingerprints(policy["name"], version=policy.get("checks_version", 1)),
        "Mandato, titular o perfil cambiado.",
    )
    require((folder / "owner").read_text() == d["owner"], "Titular vencido.")
    jobs.source_ok(d)
    require(history(Path(d["repo"]), "main") == policy["base_log"], "Historia de base modificada.")
    target = folder / "target"
    if "target_log" in d:
        require(
            jobs.git(target, "rev-parse", "main") == d["base"]
            and history(target, "main") == d["target_log"]
            and not jobs.git(target, "status", "--porcelain"),
            "Destino alterado.",
        )
    if d.get("sha"):
        require(
            jobs.git(target, "rev-parse", "topic") == d["sha"]
            and history(target, "topic") == d["candidate_log"]
            and jobs.diff(folder, d) == d["diff"]
            and not jobs.git(folder / "dev", "status", "--porcelain"),
            "Entrega obsoleta.",
        )
        review = folder / f"review-{d['round']}"
        require(
            jobs.git(review, "rev-parse", "HEAD") == d["sha"]
            and not jobs.git(review, "status", "--porcelain"),
            "Copia de revisión alterada.",
        )


def guard(folder: Path, d: Data) -> int:
    valid(folder, d)
    require(not (folder / "cancel").exists(), "Cancelación solicitada.")
    remaining = int(d["started"] + LIMIT - time.time())
    require(0 < remaining <= LIMIT, "Plazo agotado.")
    return remaining


def launch(
    text: str,
    name: str,
    mode: str,
    client: str,
    demo: bool,
    check: bool,
    execute: bool,
    extra: bool,
    scenario: str,
    capture: Path | None = None,
    checks_version: int = 1,
    project: Path | None = None,
) -> None:
    require(not capture or (not demo and client == "claude"), "Captura solo para Claude Max real.")
    from agent_bus.cli.tickets import start, acquire

    require(
        sum((demo, check, execute)) == 1 and (demo or scenario == "ok"),
        "Elige --simular, --comprobar o --ejecutar.",
    )
    require(
        mode in MODES and client in ("claude", "codex", "agy"),
        "Indica modalidad y una suscripción.",
    )
    require(scenario in SCENARIOS and (demo or name == "compras"), "Ensayo no permitido.")
    require(project is None or name == "compras", "Memoria privada solo para compras.")
    root = home()
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (root / "lock").open("a") as lock:
        require(acquire(lock.fileno()), "Otra ejecución está activa.")
        folder = root / uuid4().hex
        folder.mkdir(mode=0o700)
        repo = folder / "source"
        fixture.prepare(repo, name)
        contract = fixture.fixture(name)[0]
        require(
            text.strip()
            and len(text) < 500
            and not any(
                k in text.lower() for k in ("password", "api_key", "token=", "sk-", "-----begin")
            ),
            "Falta un objetivo público sin secretos.",
        )
        d = jobs.plan(repo, text + "\n" + contract, (), ())
        d.update(
            started=time.time(),
            phase="Preparación",
            owner=uuid4().hex,
            round=1,
            events=[],
            calls=[],
            feedback="",
            step="prepare",
            metrics=dict(
                quota_before=None,
                quota_after=None,
                human_attention_s=None,
                coordinator_dispatches=0,
            ),
            frozen_precedents=[],
            attempt=1,
            model="double-" + client if demo else d["model"],
        )
        p = d["pilot"] = dict(
            id=folder.name,
            uid=os.getuid(),
            client=client,
            demo=demo,
            scenario=scenario,
            mode=mode,
            name=name,
            checks=fixture.fingerprints(name, version=checks_version),
            checks_version=checks_version,
            base_log=history(repo, "main"),
            limit=1 + int(extra),
            skills=procedures.INDEX,
            version=1,
            seconds=LIMIT,
            process_timeout=420,
            inactivity_timeout=420,
            queue_wait=0,
        )
        click.echo(
            f"ID {folder.name} · {mode} · {client} · {p['limit']} por rol · 30 min · 420 s por proceso"
        )
        if project is not None:
            p["project"] = str(project.resolve())
            p["local"] = fixture.project_ticket(project, folder.name, version=checks_version)
        try:
            fixture.calibrate(repo, d)
            click.echo("Base defectuosa y control correcto. " + contract)
            p["account"] = subscription.access(client, demo, capture=capture)
        except Exception as exc:
            d.update(state="bloqueado", error=jobs.failure(exc), step="stop")
            event(folder, d, "Preparación", d["error"])
            raise
        (folder / "authority").write_text(authority(d))
        (folder / "owner").write_text(d["owner"])
        event(folder, d, "Preparado", "Base y controles congelados.")
        if check:
            d.update(state="comprobado", step="stop")
            jobs.save(folder, d)
            click.echo(
                "Comprobación local sin inferencia. Válida para iniciar este ID durante cinco minutos."
            )
            return
        click.echo(
            "Cuenta de ensayo · sin inferencia"
            if demo
            else "Claude Max · créditos desactivados según comprobación humana"
        )
        start(folder, d, lock.fileno())


def dispatch(folder: Path, d: Data, role: str, work: Path) -> Data:
    p = d["pilot"]
    guard(folder, d)
    require(
        not d.get("uncertain") and sum(c["role"] == role for c in d["calls"]) < p["limit"],
        "Límite o despacho incierto.",
    )
    if role == "bob" and p["scenario"] in ("pause", "quota") and not d.get("paused"):
        d["paused"] = True
        raise ValueError(
            "Cuota agotada antes de revisar."
            if p["scenario"] == "quota"
            else "Pausa antes de revisar."
        )
    require(
        not d.get("sha") or d.get("diff") == jobs.diff(folder, d), "Falta contexto de la entrega."
    )
    prompt = jobs.build_prompt(dict(d, round=d["attempt"]), role, work, d["feedback"])
    prompt = prompt.replace(
        "Para agregar pruebas al final de los archivos de prueba usa old vacío y new iniciado por salto de línea.",
        "Solo se permite modificar importador.py.",
    )
    require(len(prompt.encode()) <= 90000, "Contexto excesivo.")
    op = f"{folder.name}/{role}/{d['attempt']}"
    receipt = procedures.evidence(prompt, op)
    receipt.update(transport="prepared", precedents=d["frozen_precedents"])
    call = dict(
        id=op,
        role=role,
        owner=d["owner"],
        attempt=d["attempt"],
        revision=d.get("revision"),
        sha=d.get("sha", d["base"]),
        phase="prevista",
        spent=d["spent"],
        context=receipt,
        started=time.time(),
    )
    subscription.verify(p)
    d["calls"].append(call)
    event(folder, d, role, "Contexto y autoridad comprobados.")
    remaining = guard(folder, d)
    d["uncertain"] = True
    call["phase"] = "despachada"
    event(folder, d, role, "Despacho registrado antes de iniciar el proceso.")
    reply = subscription.invoke(d, role, prompt, min(420, remaining), folder)
    receipt["transport"] = "response-received"
    usage = measured(reply)
    report = dict(usage, actor=role, round=d["attempt"], seconds=time.time() - call["started"])
    d["spent"] += usage["tokens"]
    d["reports"].append(report)
    call.update(
        phase="confirmada",
        answer=digest(str(reply.get("result")).encode()),
        seconds=report["seconds"],
    )
    d.update(uncertain=False, step="stop")
    event(folder, d, role, "Respuesta recibida y consumo registrado.")
    guard(folder, d)
    require(
        usage["models"] == [d["model"]] and usage["turns"] == 1 and not reply.get("is_error"),
        "Modelo o respuesta no conciliados.",
    )
    try:
        answer = json.loads(reply["result"])
    except (TypeError, ValueError):
        call["redacted"] = {
            "bytes": len(str(reply.get("result")).encode()),
            "digest": call["answer"],
        }
        raise ValueError("JSON inválido. Respuesta aislada sin nuevo despacho.") from None
    require(isinstance(answer, dict), "Respuesta inválida.")
    if role == "dev":
        require(
            all(e["path"] == "importador.py" for e in answer["edits"]),
            "Cambios fuera del archivo asignado.",
        )
    if role == "dev":
        require(any(e["old"] != e["new"] for e in answer["edits"]), "Respuesta sin progreso.")
    return jobs.apply_response(work, d, reply, report, role == "dev")


def advance(d: Data, reason: str) -> None:
    require(d["attempt"] < d["pilot"]["limit"], "No quedan devoluciones. " + reason[:160])
    d.update(attempt=d["attempt"] + 1, feedback=reason, step="produce")


def verify_delivery(review: Path, d: Data) -> Data:
    p = d["pilot"]
    if "local" not in p:
        result = fixture.check(review, d)
    else:
        from agent_bus import regressions

        require((review / "test_importador.py").read_text() == fixture.VISIBLE, "Prueba modificada")
        code = (review / "importador.py").read_bytes()
        version = regressions.identity(code)
        require(
            jobs.git(review, "rev-parse", d["sha"] + ":importador.py") == version["git"],
            "Blob distinto",
        )
        result = fixture.verify_ticket(Path(p["project"]), p["local"], code, version)
        # Keep private cases and untrusted candidate output out of subsequent prompts.
        if "recovered" in result:
            result["recovered_count"] = len(result.pop("recovered"))
    if "properties" in result:
        result["properties"].pop("example", None)
    return result


async def execute(folder: Path, d: Data) -> None:
    p = d["pilot"]
    seq = p["mode"] == "revision-secuencial"
    target, dev = folder / "target", folder / "dev"
    d.update(state="en curso")
    guard(folder, d)
    if d["step"] == "prepare":
        jobs.git(folder, "clone", "--no-local", "--", d["repo"], "target")
        jobs.git(target, "remote", "remove", "origin")
        jobs.git(target, "worktree", "add", "-b", "topic", str(dev), d["base"])
        d["target_log"] = history(target, "main")
    async with jobs.channel(folder, d) if seq else nullcontext() as bus:
        if d["step"] == "prepare":
            if seq:
                assert bus is not None
                await jobs.assign(bus, d)
            d["step"] = "produce"
            event(folder, d, "Producción", "Perfil y área privada disponibles.")
        while True:
            guard(folder, d)
            if d["step"] == "produce":
                if seq:
                    assert bus is not None
                    await jobs.context(bus, d, "dev")
                producer = dispatch(folder, d, "dev", dev)
                jobs.git(dev, "commit", "-qam", f"Entrega {d['attempt']}")
                sha = jobs.git(dev, "rev-parse", "HEAD")
                require(
                    jobs.git(dev, "rev-parse", "HEAD^") == d.get("sha", d["base"]),
                    "Padre inesperado.",
                )
                d["sha"] = producer["sha"] = sha
                d["candidate_log"] = history(target, "topic")
                d["diff"] = jobs.diff(folder, d)
                d["changed"] = jobs.git(target, "diff", "--name-only", d["base"], sha).splitlines()
                require(d["changed"] == d["files"], "Sin progreso o fuera de alcance.")
                d["round"] = d["attempt"]
                review = folder / f"review-{d['round']}"
                jobs.git(target, "worktree", "add", "--detach", str(review), sha)
                (folder / f"entrega-{d['round']}.patch").write_text(d["diff"] + "\n")
                d["step"] = "check"
                event(folder, d, "Verificación", "Candidato privado confirmado.")
                if p["demo"] and p["scenario"] == "checkpoint":
                    time.sleep(3)
            review = folder / f"review-{d['round']}"
            if d["step"] == "check":
                d["preview"] = verify_delivery(review, d)
                d["preview"].update(
                    candidate=d["sha"], tree=jobs.git(review, "rev-parse", "HEAD^{tree}")
                )
                d["preview"]["classification"] = fixture.classify(d["baseline"], d["preview"])
                producer_report = d["reports"][-1]
                producer_report["tests"] = d["preview"]

                guard(folder, d)
                if d["preview"]["status"] != "passed":
                    failed = d["preview"]["independent"]["failed"]
                    for index in failed:
                        learning.finding(
                            d,
                            "external",
                            f"contract-{index}",
                            "contradiction",
                            stamp([index, d["sha"], p["checks"]]),
                        )
                    require(
                        d["preview"]["classification"] != "environment",
                        "Fallo de entorno o recolección.",
                    )
                    d["counterexamples"] = [
                        "Ejecutar test_importador.py sobre "
                        + d["sha"]
                        + " y contrastar el criterio de agrupación."
                    ]
                    d["step"] = "stop"
                    advance(
                        d,
                        "No satisface el contrato. Reproduce la prueba visible y comprueba precisión, orden e inmutabilidad."
                        if failed or d["preview"]["exit"] == 0
                        else "Prueba visible fallida.",
                    )
                    event(folder, d, "Corrección", "Falló una comprobación del contrato.")
                    continue
                learning.finding(d, "external", "contract", "confirmation", stamp(d["preview"]))
                if not seq:
                    break
                assert bus is not None
                await bus.call(
                    "/coordination/handoff",
                    "dev",
                    task_id=d["dev"],
                    to_agent="bob",
                    operation_key=f"submit-{d['attempt']}",
                    candidate_sha=d["sha"],
                    summary="Candidato comprobado",
                )
                d["e4_round"] = d.get("e4_round", 0) + 1
                await jobs.context(bus, d, "bob")
                d["step"] = "review"
                event(folder, d, "Revisión", "Entrega vinculada al mandato.")
            require(d["step"] == "review" and seq, "Paso sin conciliación.")
            assert bus is not None
            await jobs.context(bus, d, "bob")
            if await jobs.finish_review(bus, folder, d, review):
                break
            reason = d["reports"][-1]["reason"]
            learning.finding(d, "review", "review", "observation", stamp(reason))
            advance(d, reason)
            event(folder, d, "Corrección", "Dictamen desfavorable.")
        guard(folder, d)
        d.update(state="pendiente de decisión", step="done")
        event(folder, d, "Operador", "Controles satisfechos. Sin publicación.")


def inspect_ticket(ident: str, action: str, note: str | None, *, authorize: bool = False) -> None:
    from agent_bus.cli.tickets import acquire, start

    require(UUID(ident).hex == ident, "ID inválido.")
    folder = home() / ident
    require(folder.is_dir() and not folder.is_symlink(), "ID desconocido.")
    with (home() / "lock").open("a") as lock:
        free = acquire(lock.fileno())
        d = jobs.load(folder)
        p = d["pilot"]
        if action in ("estado", "detalle", "cambios"):
            require(not note, "Consulta sin observaciones.")
            if action == "detalle":
                click.echo(json.dumps(d, ensure_ascii=False))
            elif action == "cambios":
                click.echo(d.get("diff", "Sin entrega"))
            else:
                click.echo(
                    f"{ident} · {d['state']} · {d['phase']} · {p['mode']} · {p['client']} · {'SIMULACIÓN' if p['demo'] else 'suscripción'}"
                )
                click.echo(d["text"].splitlines()[0][:170])
                if d["reports"]:
                    click.echo(
                        "Riesgos · " + str(d["reports"][-1].get("risks", "sin evaluar"))[:140]
                    )
                if d.get("uncertain"):
                    click.echo("Despacho incierto. Conciliar antes de continuar.")
                click.echo(
                    f"{d.get('sha', 'Sin entrega')} · {d.get('changed', [])} · {len(d['calls'])} despachos · {d['spent']} tokens · {d.get('ended', time.time()) - d['started']:.1f} s"
                )
                click.echo(
                    f"Pruebas {d.get('preview', {}).get('status', 'pendientes')} · independientes {d.get('preview', {}).get('independent', 'pendientes')}"
                )
                click.echo(
                    "Sin revisión IA · G no aplica"
                    if p["mode"] == "individual"
                    else f"E4 {d.get('resolution', 'pendiente')} · G {d.get('verification', {}).get('result', {}).get('status', 'pendiente')}"
                )
                click.echo(
                    d.get("error")
                    or (
                        "Supervisor ausente"
                        if free and d["state"] in ("en curso", "iniciando")
                        else d["events"][-1]["reason"]
                    )
                )
                click.echo(
                    "Siguiente · "
                    + {
                        "done": "cambios y aceptar o rechazar",
                        "review": "revisar estado o reanudar",
                        "stop": "inspeccionar detalle",
                        "closed": "expediente cerrado",
                    }.get(d["step"], "esperar")
                )
            if action == "cambios" and free and d["state"] == "pendiente de decisión":
                valid(folder, d)
                (folder / "inspected").write_text(stamp(d))
            return
        if action == "iniciar":
            require(authorize, "Indica --autorizar para iniciar la inferencia.")
            require(
                free
                and not note
                and d["state"] == "comprobado"
                and not p["demo"]
                and d["step"] == "stop"
                and not d["calls"],
                "Comprobación no disponible.",
            )
            guard(folder, d)
            subscription.verify(p)
            guard(folder, d)
            require(0 <= time.time() - p["account"]["at"] <= 300, "Repite la comprobación.")
            d.update(state="iniciando", step="prepare")
            event(folder, d, "Autorizado", "Inicio explícito con comprobación humana de créditos.")
            start(folder, d, lock.fileno())
            click.echo(f"Piloto {ident} delegado · Claude Max · {p['mode']} · {p['limit']} por rol")
            return
        require(
            d["state"] not in ("aceptado", "rechazado", "cancelado", "comprobado"),
            "Expediente cerrado.",
        )
        if action == "cancelar":
            require(note, "Indica el motivo.")
            (folder / "cancel").write_text(str(note))
            if not free:
                click.echo("Cancelación registrada, sin nuevos despachos.")
                return
        require(free, "Supervisor activo.")
        if action == "reanudar":
            require(
                d["step"] in ("review", "check", "produce")
                and not d.get("uncertain")
                and not any(c["phase"] != "confirmada" for c in d["calls"]),
                "No repetir sin conciliación.",
            )
            guard(folder, d)
            d.update(owner=uuid4().hex, state="iniciando")
            (folder / "owner").write_text(d["owner"])
            for key in ("ended", "error", "desktop", "notice_finished"):
                d.pop(key, None)
            event(folder, d, "Reanudación", "Titularidad exclusiva recuperada.")
            start(folder, d, lock.fileno())
            return
        require(
            action in ("aceptar", "rechazar", "cancelar", "solicitar-cambios"),
            "Acción no disponible.",
        )
        if action == "aceptar":
            require(
                d["state"] == "pendiente de decisión"
                and d["step"] == "done"
                and (folder / "inspected").exists()
                and (folder / "inspected").read_text() == stamp(d),
                "Inspecciona cambios de esta versión.",
            )
            valid(folder, d)
            require(
                verify_delivery(folder / f"review-{d['round']}", d)["status"] == "passed",
                "Controles caducados.",
            )
            if p["mode"] == "revision-secuencial":
                from agent_bus.cli.tickets import validate

                asyncio.run(validate(folder, d))
            valid(folder, d)
            require(
                stamp(jobs.load(folder)) == stamp(d) and not (folder / "cancel").exists(),
                "Decisión desactualizada.",
            )
            state = "aceptado"
        else:
            require(note, "Indica motivo.")
            state = "cancelado" if action == "cancelar" else "rechazado"
        d.update(state=state, decided=time.time(), step="closed", human_action=action)
        event(folder, d, "Decisión humana", note or "Aceptación local")
        click.echo(state + " · sin publicación")
