"""One current ticket per Git checkout, with private, durable history."""

from __future__ import annotations

import asyncio
import fcntl
from functools import partial
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from textwrap import shorten
import time
from uuid import uuid4

import click

from agent_bus import ticket as jobs
from agent_bus import ticket_runtime as runtime
from agent_bus.ticket_runtime import BUDGET, LIMIT, MODEL, Data, require


def location() -> tuple[Path, Path]:
    repo = Path(jobs.git(Path.cwd(), "rev-parse", "--show-toplevel"))
    return repo, ticket_home(repo)


def ticket_home(repo: Path) -> Path:
    key = hashlib.sha256(os.fsencode(repo)).hexdigest()
    return Path.home() / ".local/share/agent-bus/tickets" / key


def latest(home: Path) -> Path | None:
    marker = home / "current"
    if marker.exists():
        return home / marker.read_text()
    return None


def acquire(fd: int) -> bool:
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


def launch(home: Path, d: Data) -> None:
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (home / "lock").open("a") as lock:
        require(acquire(lock.fileno()), "Ya hay un encargo activo. Consulta agent-bus ticket.")
        old = latest(home)
        require(
            not old or jobs.load(old)["state"] in ("aceptado", "rechazado"),
            "Hay un ticket pendiente. Consulta agent-bus ticket antes de iniciar otro.",
        )
        jobs.source_ok(d)
        dispatch(home, d, lock.fileno())


def dispatch(home: Path, d: Data, fd: int) -> None:
    folder = home / uuid4().hex
    folder.mkdir(mode=0o700)
    start(folder, d, fd)


def start(folder: Path, d: Data, fd: int) -> None:
    home = folder.parent
    d.setdefault("started", time.time())
    d["launcher"] = dict(pid=os.getpid(), sid=os.getsid(0), dispatched=time.time())
    jobs.save(folder, d)
    (home / "next").write_text(folder.name)
    (home / "next").replace(home / "current")
    env = {
        k: os.environ[k]
        for k in (
            "HOME",
            "PATH",
            "DBUS_SESSION_BUS_ADDRESS",
            "XDG_RUNTIME_DIR",
            "XDG_CONFIG_HOME",
            "DISPLAY",
            "WAYLAND_DISPLAY",
            "LANG",
        )
        if k in os.environ
    }
    if "pilot" in d:
        env["AGENT_BUS_LOCK_FD"] = str(fd)
        env["AGENT_BUS_RUN_OWNER"] = d["owner"]
    subprocess.Popen(
        [sys.executable, "-I", "-B", "-m", "agent_bus.ticket", str(folder)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        cwd=folder,
        start_new_session=True,
        pass_fds=(fd,),
        env=env,
        umask=0o077,
    )


def correct(
    home: Path, folder: Path, d: Data, fd: int, reason: str, imports: bool, authorized: bool
) -> None:
    require(
        d["state"] == "pendiente de decisión"
        and "odoo" not in d
        and "predecessor" not in d
        and "previous" not in d
        and d["round"] == 1
        and not d.get("uncertain")
        and len(d["reports"]) == 2,
        "No queda una ronda de corrección disponible.",
    )
    require(0 < len(reason.strip()) <= 1000, "Explica la corrección en 1 a 1000 caracteres.")
    require(
        d["spent"] == sum(r["tokens"] for r in d["reports"]) and BUDGET - d["spent"] >= 60000,
        "Saldo preventivo insuficiente o incierto.",
    )
    require(time.time() - d["started"] < LIMIT - 10, "Plazo original agotado.")
    require((Path(sys.executable).parent / "ruff").is_file(), "Ruff no está instalado.")
    asyncio.run(validate(folder, d))
    runtime.preflight()
    click.echo(
        f"Una entrega y una revisión adicionales. Saldo nominal {BUDGET - d['spent']} tokens. "
        f"Misma cuenta y alcance. Se exigirán {'Odoo' if d.get('inventory18') else 'pytest'} y Ruff. Sin publicación."
    )
    if not authorized:
        click.confirm(
            "¿Autorizas devolver el ticket a Claude con esta observación?",
            default=False,
            abort=True,
        )
    renewed = {
        k: d[k]
        for k in (
            "repo",
            "base",
            "branch",
            "files",
            "tests",
            "rules",
            "config",
            "model",
            "started",
            "spent",
            "reports",
        )
    }
    if d.get("inventory18"):
        renewed["inventory18"] = True
    renewed.update(
        state="iniciando",
        request=reason,
        imports_only=imports,
        requested=time.time(),
        text=d["text"] + "\nDevolución del operador: " + reason,
        ticket_id=folder.name,
        previous=dict(
            folder=folder.name,
            sha=d["sha"],
            revision=d["revision"],
            resolution=d["resolution"],
            ended=d["ended"],
            text=d["text"],
            check=d["check"],
        ),
    )
    dispatch(home, renewed, fd)
    click.echo(
        "Corrección delegada. La aprobación anterior queda en el historial. Consulta agent-bus ticket."
    )


def show(d: Data) -> None:
    if d["state"] == "preparado":
        click.echo(
            f"Preparado · sin iniciar · {jobs.budget(d):,} tokens nominales · una entrega · dos llamadas"
        )
        click.echo(d["text"])
        click.echo("Base privada · " + d["base"])
        click.echo("Archivos · " + ", ".join(d["files"] + d["tests"]))
        return
    elapsed = d.get("ended", time.time()) - d["started"]
    if d.get("return_run"):
        start_at = d["hold"]["window"]["started"]
        elapsed = d.get("ended", time.time()) - start_at if start_at else 0
        click.echo(
            f"Devolución {d['hold']['round']} · objetivo con margen · sin aceptación automática"
        )
    if "previous" in d:
        elapsed -= d["requested"] - d["previous"]["ended"]
    click.echo(f"{d['state']} · {d.get('phase', 'Inicio')} · {elapsed:.0f} s de ejecución")
    click.echo("Objetivo · " + d.get("previous", {}).get("text", d["text"]))
    if "request" in d:
        click.echo("Devolución · " + shorten(d["request"], width=150, placeholder="…"))
    if "error" in d:
        click.echo(d["error"])
    if d.get("uncertain"):
        click.echo("Consumo pendiente de confirmar.")
    if (
        d["state"] == "bloqueado"
        and jobs.single_delivery(d)
        and d.get("revision")
        and len(d["reports"]) == 1
        and not d.get("uncertain")
    ):
        click.echo("Comprueba la entrega sin inferencia con agent-bus ticket recuperar.")
    costs = [r["usd"] for r in d["reports"]]
    cost = f" · estimación del cliente USD {sum(costs):.4f}" if costs and None not in costs else ""
    click.echo(f"Tokens confirmados {d['spent']:,} de {jobs.budget(d):,}{cost}")
    if d.get("changed"):
        click.echo("Archivos · " + ", ".join(d["changed"]))
    reports = d["reports"][2:] if "previous" in d else d["reports"]
    for actor, key, label in (("dev", "solution", "Solución"), ("bob", "reason", "Revisión")):
        report = next((r for r in reversed(reports) if r["actor"] == actor and key in r), None)
        if report:
            verdict = report.get("verdict", "")
            click.echo(
                label
                + " · "
                + (verdict + " · " if verdict else "")
                + shorten(report[key], width=180, placeholder="…")
            )
    for r in reports:
        if r.get("verdict") == "changes_requested":
            click.echo("Devolución · " + r["reason"][:180])
    if reports and reports[-1].get("risks"):
        click.echo(
            "Observaciones · "
            + shorten(reports[-1]["risks"], width=180, placeholder="…")
            + " (ver detalle)"
        )
    result = d.get("verification", {}).get("result", {})
    for suite, label in (
        (result.get("suite") or d.get("preview"), "Pruebas"),
        (result.get("original"), "Originales"),
    ):
        if suite:
            click.echo(label + " · " + suite["summary"])
            for cause in suite.get("failures", [])[:4]:
                click.echo("  " + cause)
            if "ruff" in suite and label == "Pruebas":
                click.echo(
                    "Ruff · "
                    + ("aprobado" if suite["ruff"]["exit"] == 0 else "falló, consulta detalle")
                )
    if result:
        click.echo(
            "Verificación Git registrada · " + result["status"] + " · se revalida al aceptar."
        )
    if d["state"] == "pendiente de decisión":
        options = (
            "aceptar o rechazar"
            if "previous" in d or jobs.single_delivery(d) or d["round"] > 1
            else "aceptar, corregir o rechazar"
        )
        click.echo(f"Decide con agent-bus ticket ({options}). Consulta cambios o detalle.")
    if d.get("return_run"):
        click.echo("Saldo objetivo " + str(d["hold"]["remaining"]) + " · no publicar.")
        return
    if d.get("hold") and d["state"] == "bloqueado":
        if "window" in d["hold"]:
            from agent_bus import correction

            left = correction.seconds_left(d["hold"])
            status = (
                "autorizada, sin iniciar"
                if d["hold"]["window"]["started"] is None
                else f"{max(0, left)} s restantes"
            )
            click.echo(
                f"Ventana de devolución {status}. Claude Code sin tope conjunto verificable. Saldo {d['hold']['remaining']} tokens."
            )
        click.echo(
            "No aceptar. Devolución registrada sin despacho. El dictamen y las pruebas anteriores son históricos."
        )
        return
    if d["state"] == "bloqueado":
        click.echo(
            "Sin reintento automático. Revisa el detalle y el consumo antes de cerrar con rechazar."
        )


@click.command()
@click.argument("problema")
@click.option("--archivo", multiple=True, help="Archivo Python editable, relativo a la raíz.")
@click.option("--prueba", multiple=True, help="Prueba pytest del proyecto, relativa a la raíz.")
@click.option("--odoo", is_flag=True, help="Descubre un módulo Odoo 18 y sus pruebas.")
@click.option("--presupuesto", type=int, help="Tokens nominales agregados para --odoo.")
@click.option(
    "--comprobar",
    is_flag=True,
    help="Comprueba el piloto o el perfil Odoo sin inferencia.",
)
@click.option("--inventario18", is_flag=True, help="Piloto local de importación Excel en Odoo 18.")
@click.option("--plan", is_flag=True, help="Solo muestra el alcance. Sin agentes ni consumo.")
@click.option(
    "--autorizar", is_flag=True, help="Autoriza el envío y gasto sin pregunta interactiva."
)
@click.option(
    "--controles", type=click.IntRange(1, 3), help="Versión de controles del piloto de compras."
)
@click.option(
    "--regresiones-privadas",
    is_flag=True,
    help="Vincula el perfil de compras al proyecto Git actual.",
)
@click.option("--piloto", type=click.Choice(["compras", "orden"]))
@click.option("--modalidad", type=click.Choice(["individual", "revision-secuencial"]))
@click.option("--suscripcion", type=click.Choice(["claude", "codex", "agy"]))
@click.option("--simular", is_flag=True)
@click.option(
    "--acreditar",
    type=click.Path(path_type=Path),
    help="Captura PNG local del ajuste de créditos de Claude Max.",
)
@click.option("--ejecutar", is_flag=True)
@click.option("--devolucion", is_flag=True)
@click.option("--escenario", default="ok", hidden=True)
def resolver(
    piloto: str | None,
    controles: int | None,
    regresiones_privadas: bool,
    modalidad: str | None,
    suscripcion: str | None,
    simular: bool,
    acreditar: Path | None,
    ejecutar: bool,
    devolucion: bool,
    escenario: str,
    problema: str,
    archivo: tuple[str, ...],
    prueba: tuple[str, ...],
    plan: bool,
    autorizar: bool,
    inventario18: bool,
    odoo: bool,
    presupuesto: int | None,
    comprobar: bool,
) -> None:
    """Delega un ticket de Python en este repositorio, sin publicar."""
    try:
        if (
            piloto
            or regresiones_privadas
            or controles
            or modalidad
            or suscripcion
            or simular
            or acreditar
            or ejecutar
            or devolucion
            or escenario != "ok"
        ):
            from agent_bus import pilot

            require(
                piloto
                and suscripcion
                and not (
                    archivo or prueba or odoo or presupuesto or plan or inventario18 or autorizar
                ),
                "Elige --piloto y --suscripcion sin otros perfiles.",
            )
            pilot.launch(
                problema,
                str(piloto),
                modalidad or "individual",
                str(suscripcion),
                simular,
                comprobar,
                ejecutar,
                devolucion,
                escenario,
                acreditar,
                controles or 1,
                location()[0] if regresiones_privadas else None,
            )
            return
        repo, home = location()
        require(
            odoo or (presupuesto is None and not comprobar), "Usa --odoo para preparar este perfil."
        )
        require(
            not (comprobar and plan or autorizar and (plan or comprobar)),
            "Separa planificación, comprobación y autorización.",
        )
        if odoo:
            from agent_bus import odoo_profile

            require(
                not inventario18 and not archivo and not prueba and presupuesto is not None,
                "Usa --odoo con --presupuesto, sin archivos ni otro perfil.",
            )
            assert presupuesto is not None
            d = odoo_profile.prepare(repo, problema, presupuesto)
        elif inventario18:
            from agent_bus import ticket_odoo

            require(not archivo and not prueba, "El piloto ya delimita archivos y pruebas.")
            ticket_odoo.check_environment(repo)
            archivo, prueba = (ticket_odoo.SOURCE,), (ticket_odoo.TEST,)
        if not odoo:
            d = jobs.plan(repo, problema, archivo, prueba)
        if inventario18:
            d.update(
                inventory18=True,
                config=["Odoo 18 · instalación, actualización y Excel independiente"],
            )
        from agent_bus import procedures

        for role in ("lead", "dev", "bob", "verify"):
            context = procedures.packet(d, role, jobs.budget(d))
            click.echo(f"{role} · " + ", ".join(context["steps"]))
        click.echo(f"{repo} · {d['branch']} · {d['text']}")
        if comprobar or plan:
            click.echo("Comprobación local sin inferencia ni envío del encargo.")
        else:
            click.echo(
                "Se enviarán a Anthropic el ticket, estos archivos, los cambios y resultados de pruebas."
            )
        click.echo("Modificar · " + ", ".join(d["files"]))
        click.echo("Ejecutar y permitir añadir pruebas · " + ", ".join(d["tests"]))
        click.echo("Instrucciones · " + (", ".join(d["rules"]) or "ninguna detectada"))
        click.echo(
            "Configuración detectada · " + (", ".join(d["config"]) or "pytest predeterminado")
        )
        calls = "Una entrega, dos llamadas" if odoo else "Hasta dos entregas, cuatro llamadas"
        click.echo(
            f"Claude ({MODEL}) produce y revisa en sesiones separadas de la misma cuenta. {calls}, pruebas en copia aislada sin red y decisión humana sin publicar."
        )
        click.echo(
            f"{jobs.budget(d):,} tokens nominales, {LIMIT // 60} min. Una llamada puede exceder el saldo y generar cargos."
        )
        if odoo:
            click.echo(
                f"Productor {d['producer_bytes']} bytes · espacio para revisión {d['review_space']} bytes · reserva 32.000 tokens."
            )
            try:
                runtime.preflight()
                auth = True
                click.echo("Sesión local reconocida. Cuota y acceso al modelo sin comprobar.")
            except (OSError, ValueError, subprocess.SubprocessError):
                auth = False
                click.echo("Sesión local sin confirmar. Inicio deshabilitado.")
            if comprobar or not plan:
                start_at = time.monotonic()
                check = jobs.run_suite(repo, d)
                jobs.source_ok(d)
                d.update(
                    preflight=check, auth_local=auth, check_seconds=time.monotonic() - start_at
                )
                home.mkdir(mode=0o700, parents=True, exist_ok=True)
                record = home / ("preparacion-" + uuid4().hex + ".json")
                with record.open("x") as stream:
                    json.dump(d, stream, ensure_ascii=False, indent=2)
                click.echo(check["summary"])
                click.echo(f"Evidencia {record} · {d['check_seconds']:.2f} s")
                require(
                    check["status"] == "passed", "Base sin validar. Consulta ticket preparacion."
                )
                if comprobar:
                    return
                require(auth, "Revisa la sesión local antes de iniciar.")
        elif not plan:
            runtime.preflight()
        if plan:
            return
        if not autorizar:
            click.confirm("¿Autorizas el envío y la ejecución?", default=False, abort=True)
        launch(home, d)
        click.echo("Delegado. Puedes cerrar la terminal. Al volver usa agent-bus ticket.")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise click.ClickException(jobs.failure(exc)) from exc


async def validate(folder: Path, d: Data) -> None:
    require((folder / "bus.db").is_file(), "Falta el registro de revisión.")
    async with jobs.channel(folder, d) as bus:
        await jobs.verify(bus, folder, d, False)


def prepare_successor(folder: Path, parent: Data) -> Path:
    from agent_bus import ticket_odoo as o

    continuation = parent.get("sha") == o.BLOCKED
    if continuation:
        require(
            parent["state"] == "bloqueado" and not parent.get("continuation"),
            "Se requiere el sucesor bloqueado.",
        )
        validate_successor(parent)
        jobs.check_recovery(folder, parent)
    else:
        require(
            parent.get("inventory18")
            and parent.get("sha") == o.PARENT
            and parent["state"] == "pendiente de decisión"
            and parent["base"] == o.BASE,
            "Se necesita la entrega de inventario pendiente.",
        )
        jobs.source_ok(parent)
    origin = folder / "target"
    require(jobs.git(origin, "rev-parse", "topic") == parent["sha"], "La entrega cambió.")
    repo = folder.parent / ("sucesor-" + folder.name)
    if repo.exists():
        existing = latest(ticket_home(repo))
        require(
            existing and jobs.load(existing).get("predecessor", {}).get("folder") == folder.name,
            "La copia ya existe sin un vínculo válido.",
        )
        return repo
    o.check_environment(Path(parent["repo"]), successor=continuation)
    repo.mkdir(mode=0o700)
    jobs.git(repo, "clone", "--no-local", "--no-checkout", "--", str(origin), ".")
    jobs.git(repo, "remote", "remove", "origin")
    jobs.git(repo, "checkout", "-b", "sucesor", parent["sha"])
    if continuation:
        o.fix_reactivation_test(repo)
    d = jobs.plan(
        repo,
        o.CONTINUATION if continuation else o.BRIEF,
        (o.SOURCE,),
        (o.TEST,),
        continuation=continuation,
    )
    d.update(
        state="preparado",
        inventory18=True,
        predecessor=dict(
            folder=folder.name,
            repo=parent["repo"],
            sha=parent["sha"],
            base=parent["base"],
            digest=hashlib.sha256((folder / "ticket.json").read_bytes()).hexdigest(),
        ),
        budget=100000 if continuation else 80000,
        max_calls=2,
        max_deliveries=1,
        config=["Odoo 18 · nombres"],
    )
    jobs.prompt_files(repo, d)
    home = ticket_home(repo)
    home.mkdir(mode=0o700, parents=True, exist_ok=False)
    draft = home / uuid4().hex
    draft.mkdir(mode=0o700)
    jobs.save(draft, d)
    (home / "current").write_text(draft.name)
    return repo


def validate_successor(d: Data) -> None:
    from agent_bus import ticket_odoo as o

    link = d["predecessor"]
    parent_dir = latest(ticket_home(Path(link["repo"])))
    require(
        parent_dir is not None
        and parent_dir.name == link["folder"]
        and hashlib.sha256((parent_dir / "ticket.json").read_bytes()).hexdigest() == link["digest"],
        "El expediente anterior cambió.",
    )
    assert parent_dir is not None
    parent = jobs.load(parent_dir)
    jobs.source_ok(parent)
    continuation = d.get("continuation", False)
    if continuation:
        require(
            parent.get("sha") == o.BLOCKED
            and not parent.get("continuation")
            and parent["state"] == "bloqueado",
            "El sucesor cambió.",
        )
        validate_successor(parent)
        jobs.check_recovery(parent_dir, parent)
    jobs.source_ok(d)
    repo = Path(d["repo"])
    o.check_environment(repo, successor=True)
    require(
        (
            link["sha"] == o.BLOCKED and o.corrected_base(repo)
            if continuation
            else d["base"] == link["sha"] == o.PARENT
        )
        and d["inventory18"]
        and d["budget"] == jobs.budget(d)
        and d["max_calls"] == 2
        and d["max_deliveries"] == 1
        and link["base"] == (o.PARENT if continuation else o.BASE)
        and not jobs.git(repo, "remote")
        and d["files"] == [o.SOURCE]
        and d["tests"] == [o.TEST]
        and d["text"] == (o.CONTINUATION if continuation else o.BRIEF)
        and d["model"] == MODEL
        and d["rules"]
        == jobs.plan(repo, d["text"], (o.SOURCE,), (o.TEST,), continuation=continuation)["rules"],
        "Cambió el alcance del sucesor.",
    )


def start_successor(folder: Path, d: Data, fd: int) -> None:
    require(
        d["state"] == "preparado"
        and "predecessor" in d
        and not d["reports"]
        and d["spent"] == 0
        and "started" not in d,
        "El sucesor no está disponible para iniciar.",
    )
    validate_successor(d)
    jobs.review_capacity(Path(d["repo"]), d)
    jobs.build_prompt(d, "dev", Path(d["repo"]), "")
    runtime.preflight()
    d["state"] = "iniciando"
    start(folder, d, fd)


@click.command()
@click.argument(
    "accion",
    default="estado",
    type=click.Choice(
        [
            "cancelar",
            "reanudar",
            "solicitar-cambios",
            "aprendizaje",
            "editorial",
            "contraste",
            "objetivo",
            "ventana",
            "procedimientos",
            "preparacion",
            "recuperar",
            "reanudar-revision",
            "preparar-sucesor",
            "iniciar",
            "estado",
            "cambios",
            "detalle",
            "anterior",
            "corregir",
            "aceptar",
            "rechazar",
        ]
    ),
)
@click.argument("observacion", required=False)
@click.option(
    "--solo-importaciones",
    is_flag=True,
    help="Limita la corrección a mover un import existente en pruebas.",
)
@click.option(
    "--autorizar",
    is_flag=True,
    help="Autoriza el inicio del piloto, la devolución, el inicio del sucesor o su revisión.",
)
@click.option("--id", "ident")
def ticket(
    ident: str | None,
    accion: str,
    observacion: str | None,
    solo_importaciones: bool,
    autorizar: bool,
) -> None:
    """Consulta o decide el último ticket del repositorio. Nunca publica."""
    try:
        if ident:
            from agent_bus import pilot

            pilot.inspect_ticket(ident, accion, observacion, authorize=autorizar)
            return
        require(accion not in ("cancelar", "reanudar", "solicitar-cambios"), "Indica --id.")
        if accion == "procedimientos":
            from agent_bus import procedures

            require(not autorizar and not solo_importaciones, "Solo lectura.")
            if observacion:
                click.echo(procedures.read(observacion))
            else:
                for row in procedures.catalogue():
                    click.echo(
                        f"{row['name']} {row['version']} {row['trigger']} {' '.join(row['roles'])}"
                    )
            return
        repo, home = location()
        if not home.exists():
            raise ValueError("Aún no hay tickets en este repositorio.")
        if accion == "aprendizaje" and observacion == "regresiones":
            from agent_bus.regressions import Ledger

            ledger = Ledger(repo)
            click.echo(
                json.dumps(
                    dict(effective=ledger.effective(), events=ledger.events()), ensure_ascii=False
                )
            )
            return
        if accion == "preparacion":
            require(not (observacion or autorizar or solo_importaciones), "Consulta sin opciones.")
            record = max(
                home.glob("preparacion-*.json"), key=lambda p: p.stat().st_mtime_ns, default=None
            )
            if record is None:
                raise ValueError("No hay comprobación previa.")
            click.echo(record.read_text())
            return
        with (home / "lock").open("a") as lock:
            free = acquire(lock.fileno())
            folder = latest(home)
            if folder is None:
                raise ValueError("No hay tickets en este repositorio.")
            d = jobs.load(folder)
            require(d["repo"] == str(repo), "El ticket pertenece a otro repositorio.")
            if accion in ("aprendizaje", "editorial", "contraste", "objetivo"):
                from agent_bus import learning, returns

                require(not solo_importaciones, "Opción incompatible.")
                if accion == "aprendizaje":
                    view = learning.inspect(home)
                    if not observacion:
                        view = dict(
                            observaciones=len(view["events"]),
                            propuestas=[
                                k
                                for k, v in view["cases"].items()
                                if v.get("pending") and "proposal" in v
                            ],
                            decisiones=len(view["decisions"]),
                        )
                    click.echo(json.dumps(view, ensure_ascii=False))
                    return
                require(free and autorizar, "Requiere autorización y expediente libre.")
                if accion == "editorial":
                    action, *versions = (observacion or "").split()
                    learning.edit(home, versions, action, autorizar)
                    return
                if accion == "contraste":
                    payload = json.loads(click.get_text_stream("stdin").read())
                    require(
                        d.get("sha")
                        and d["state"] in ("bloqueado", "pendiente de decisión")
                        and jobs.git(folder / "target", "rev-parse", "topic") == d["sha"],
                        "Candidato distinto.",
                    )
                    learning.observe(
                        d,
                        payload["checks"],
                        payload["digest"],
                        retrospective=payload.get("backfill", False),
                    )
                    jobs.save(folder, d)
                    click.echo("Contraste registrado.")
                    return
                require(observacion and "hold" in d, "Indica operación y método de prueba.")
                runtime.preflight()
                if observacion == "ampliar":
                    returns.extend(folder, d, json.loads(click.get_text_stream("stdin").read()))
                else:
                    op, method = (observacion or "").split()
                    returns.policy(folder, d, op, method)
                start(folder, d, lock.fileno())
                click.echo("Devolución con objetivo y margen delegada en el mismo expediente.")
                return
            if accion == "ventana":
                from agent_bus import correction

                require(
                    free and autorizar and observacion and not solo_importaciones,
                    "Usa ticket ventana OPERACIÓN --autorizar para autorizar 30 minutos sin inferencia.",
                )
                window = correction.authorize_window(folder, d, observacion or "")
                click.echo(json.dumps(window))
                return
            if accion in ("recuperar", "reanudar-revision"):
                require(
                    free
                    and d["state"] == "bloqueado"
                    and jobs.single_delivery(d)
                    and not observacion
                    and not solo_importaciones,
                    "La recuperación requiere una entrega bloqueada y libre del perfil compatible.",
                )
                if "odoo" not in d:
                    validate_successor(d)
            elif free and d["state"] in ("iniciando", "en curso"):
                d.update(
                    state="bloqueado",
                    error="Supervisor interrumpido. Conciliar antes de reintentar.",
                    ended=time.time(),
                )
                jobs.save(folder, d)
                jobs.notify(folder, d)
            elif (
                not free
                and not d.get("return_run")
                and "started" in d
                and time.time() - d["started"] > LIMIT
            ):
                click.echo("Plazo superado. El supervisor sigue ocupado.")
            if accion in ("recuperar", "reanudar-revision"):
                reserve = jobs.review_reserve(d)
                if accion == "recuperar":
                    require(not autorizar, "La comprobación local no admite autorización de gasto.")
                    report = asyncio.run(jobs.recover_review(folder, d))
                    click.echo("Recuperación local sin inferencia · " + report["sha"])
                    click.echo(
                        f"Encargo · {d['text']}\nMandato exclusivo · {d['bob']} · revisión {d['revision']} · implementación {d['dev']} · consumo {d['spent']}"
                    )

                    click.echo(
                        f"Revisión {report['prompt_bytes']} de 90000 bytes · saldo {report['remaining']} tokens · plazo restante {report['seconds_left']} s"
                    )
                    click.echo(report["preview"]["summary"])
                    for cause in report["preview"]["failures"]:
                        click.echo(cause)
                    if report["seconds_left"] <= 10:
                        click.echo("Reanudación no disponible. Plazo original agotado.")
                    elif report["remaining"] < reserve:
                        click.echo("Reanudación no disponible. Saldo de revisión insuficiente.")
                    else:
                        click.echo(
                            "Siguiente acción posible con autorización: ticket reanudar-revision --autorizar. Solo revisor."
                        )
                    return
                require(
                    autorizar, "Se requiere autorización explícita para llamar solo al revisor."
                )
                jobs.check_recovery(folder, d)
                require(time.time() - d["started"] < LIMIT - 10, "Plazo original agotado.")
                require(jobs.budget(d) - d["spent"] >= reserve, "Saldo de revisión insuficiente.")
                runtime.preflight()
                backup = folder / ("bloqueo-" + uuid4().hex + ".json")
                backup.write_bytes((folder / "ticket.json").read_bytes())
                for key in ("error", "ended", "desktop", "notice_finished"):
                    d.pop(key, None)
                d.update(state="iniciando", phase="Recuperando revisión", resume_review=True)
                start(folder, d, lock.fileno())
                click.echo("Reanudación delegada solo al revisor, sin reiniciar saldo ni plazo.")
                return
            if accion in ("preparar-sucesor", "iniciar"):
                require(
                    free and not observacion and not solo_importaciones, "Operación no disponible."
                )
                if accion == "preparar-sucesor":
                    require(not autorizar, "La preparación no admite autorización de gasto.")
                    click.echo(str(prepare_successor(folder, d)))
                else:
                    require(
                        autorizar, "Se requiere autorización explícita para iniciar el sucesor."
                    )
                    start_successor(folder, d, lock.fileno())
                    click.echo("Sucesor delegado sin publicación.")
                return
            if accion == "corregir":
                require(free, "Hay una operación en curso.")
                if "odoo" in d:
                    from agent_bus import correction

                    require(
                        not solo_importaciones and observacion,
                        "Se necesita solicitud JSON vinculada al candidato.",
                    )
                    request = json.loads(observacion or "{}")
                    require(isinstance(request, dict), "Solicitud no válida.")
                    correction.prepare(folder, d, request)
                    report = correction.rehearsal(folder, d)
                    click.echo(json.dumps(report, ensure_ascii=False))
                    if autorizar:
                        # Claude Code has no aggregate input + cache + output token cap.
                        correction.bounded_call(
                            d["hold"],
                            "dev",
                            correction.messages(folder, d)["dev"],
                            None,
                            partial(jobs.save, folder, d),
                        )
                    return
                correct(
                    home, folder, d, lock.fileno(), observacion or "", solo_importaciones, autorizar
                )
                return
            require(
                not (observacion or solo_importaciones or autorizar),
                "Las opciones de devolución requieren corregir.",
            )
            if accion == "anterior":
                require("previous" in d, "No hay una devolución anterior.")
                folder = home / d["previous"]["folder"]
                d = jobs.load(folder)
                accion = "detalle"
            if accion == "cambios":
                click.echo(d.get("diff", "Todavía no hay una entrega."))
                return
            if accion == "detalle":
                click.echo(str(folder))
                click.echo(
                    json.dumps(
                        {k: v for k, v in d.items() if k != "diff"}, ensure_ascii=False, indent=2
                    )
                )
                click.echo(d.get("diff", ""))
                return
            if accion != "estado":
                require(free, "Hay una operación en curso.")
                require(
                    d["state"] in ("pendiente de decisión", "bloqueado"),
                    "No hay decisión pendiente.",
                )
                if accion == "aceptar":
                    require(
                        not d.get("hold") and d["state"] == "pendiente de decisión",
                        "Faltan verificaciones o hay una objeción vigente.",
                    )
                    asyncio.run(validate(folder, d))
                d.update(
                    state="aceptado" if accion == "aceptar" else "rechazado",
                    decided=time.time(),
                    phase="Cerrado",
                )
                jobs.save(folder, d)
                click.echo("Decisión local registrada. No se ha publicado ningún cambio.")
            show(d)
    except Exception as exc:
        raise click.ClickException(jobs.failure(exc)) from exc
