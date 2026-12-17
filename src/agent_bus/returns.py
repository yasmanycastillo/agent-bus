"""Opt-in nominal budget for one existing, operator-authorized Odoo return."""

from __future__ import annotations

import ast
from contextlib import closing
import sqlite3
import json
from pathlib import Path
import time

from agent_bus import correction, learning, procedures, ticket as jobs, ticket_runtime as runtime
from agent_bus.ticket_runtime import Data, require


def replace_test(source: str, old: str, new: str, method: str) -> str:
    require(source.count(old) == 1 and method.startswith("test_"), "Fragmento de prueba ambiguo.")
    before = ast.parse(source)
    funcs = [n for n in ast.walk(before) if isinstance(n, ast.FunctionDef) and n.name == method]
    require(len(funcs) == 1, "Prueba no autorizada.")
    fn = funcs[0]
    lines = source.splitlines(keepends=True)
    lo = len("".join(lines[: fn.lineno - 1]))
    hi = len("".join(lines[: fn.end_lineno]))
    start = source.index(old)
    require(
        lo <= start and start + len(old.rstrip("\n")) <= hi, "Edición fuera del método autorizado."
    )
    revised = source.replace(old, new, 1)
    after = ast.parse(revised)

    def mask(tree: ast.Module) -> str:
        names = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == method]
        require(
            len(names) == 1
            and any(
                isinstance(n, ast.Attribute) and n.attr.startswith("assert")
                for n in ast.walk(names[0])
            ),
            "Faltan aserciones.",
        )
        names[0].body = []
        return ast.dump(tree)

    require(mask(before) == mask(after), "Se alteraron otras pruebas.")
    return revised


def policy(folder: Path, d: Data, operation: str, method: str) -> None:
    require(
        not d.get("return_run") and method.isidentifier() and method.startswith("test_"),
        "Devolución repetida o prueba inválida.",
    )
    hold = correction.prepare(folder, d, d["hold"]["request"])
    require(
        hold["operation"] == operation
        and hold["window"]["started"] is None
        and not hold["usage"]
        and not hold["uncertain"]
        and hold["next"] == "dev",
        "Ventana ocupada o incierta.",
    )
    require(
        not (folder / "return.db").exists()
        and jobs.git(folder / "dev", "rev-parse", "HEAD") == hold["source"]
        and not jobs.git(folder / "dev", "status", "--porcelain"),
        "Candidato no disponible.",
    )
    limit = min(65009, hold["remaining"], correction.balance(d))
    require(limit >= 47000, "Reserva insuficiente.")
    d["return_run"] = dict(
        mode="target",
        operation=operation,
        authorized=time.time(),
        limit=limit,
        method=method,
        scope="one-return",
        authority="operator",
        version=procedures.INDEX,
        targets={"dev": 25000, "bob": 22000},
        margin=limit - 47000,
        prior_spent=d["spent"],
        prior_sha=hold["source"],
        prior_resolution=hold["resolution"],
    )
    learning.queue(d, "target-authorized")
    d.update(state="iniciando", phase="Devolución autorizada")
    for k in ("error", "ended", "notice_finished", "desktop"):
        d.pop(k, None)
    jobs.save(folder, d)


def estimate(prompt: str, role: str) -> int:
    # Approximate JSON and CLI envelope plus bounded generation, not a hard ceiling.
    return (len(prompt.encode()) + 2) // 3 + 4500 + (8000 if role == "dev" else 4000)


def call(folder: Path, d: Data, role: str, prompt: str, review_prompt: str) -> tuple[Data, Data]:
    run = d["return_run"]
    hold = d["hold"]
    dev = role == "dev"
    require(
        run["mode"] == "target"
        and run["version"] == procedures.INDEX
        and run["operation"] == hold["operation"]
        and not hold["uncertain"]
        and not d.get("uncertain")
        and hold["next"] == role
        and list(hold["usage"]) == ([] if dev else ["dev"]),
        "Operación incierta, repetida o fuera de secuencia.",
    )
    spent = sum(r["tokens"] for r in hold["usage"].values())
    require(d["spent"] == run["prior_spent"] + spent, "Consumo divergente.")
    available = min(run["limit"] - spent, hold["remaining"], correction.balance(d))
    expected = estimate(prompt, role)
    reserve = max(run["targets"]["bob"], estimate(review_prompt, "bob")) if dev else 0
    require(
        expected + reserve <= available,
        f"Faltan {expected + reserve - available} tokens para la actuación y reserva.",
    )
    require(correction.seconds_left(hold) > 10, "Plazo agotado.")
    op = hold["operation"] + "/" + role
    receipt = procedures.evidence(prompt, op)
    payload = json.loads(prompt.split("\n", 1)[1])
    steps = payload["procedures"]["steps"]
    require(
        steps
        == procedures.packet(
            dict(
                d, text=hold["request"]["contract"], correction=True, round=run.get("delivery", 2)
            ),
            role,
            available,
        )["steps"],
        "Paquete incompleto.",
    )
    notes = payload.get("local_precedents", [])
    receipt.update(
        estimate=expected,
        reserve=reserve,
        available=available,
        history=bool(notes),
        history_hash=procedures.digest(json.dumps(notes).encode()) if notes else None,
        index=procedures.INDEX,
        history_bytes=len(json.dumps(notes, ensure_ascii=False).encode()) if notes else 0,
    )
    d.setdefault("dispatch_context", {})[op] = receipt
    if dev:
        require(hold["window"]["started"] is None, "Ventana ya iniciada.")
        hold["window"]["started"] = time.time()
    hold["uncertain"] = True
    d.update(uncertain=True, phase="Producción" if dev else "Revisión", phase_at=time.time())
    jobs.save(folder, d)
    reply = runtime.invoke(
        prompt, min(420, correction.seconds_left(hold)), output_limit=8000 if dev else 4000
    )
    receipt["transport"] = "respuesta recibida"
    report = runtime.usage(reply)
    report.update(
        actor=role,
        round=run.get("delivery", 2),
        started=d["phase_at"],
        seconds=time.time() - d["phase_at"],
        prompt_bytes=len(prompt.encode()),
        deviation=report["tokens"] - run["targets"][role],
    )
    hold["usage"][role] = report.copy()
    hold["remaining"] -= report["tokens"]
    d["spent"] += report["tokens"]
    d["reports"].append(report)
    reliable = (
        report["models"] == [d["model"]] and report["turns"] == 1 and not reply.get("is_error")
    )
    hold.update(next="delivery" if dev else "done", uncertain=not reliable)
    d["uncertain"] = not reliable
    run["overrun"] = max(0, spent + report["tokens"] - run["limit"])
    jobs.save(folder, d)
    require(reliable, "Falta conciliar respuesta, modelo o turnos.")
    require(correction.seconds_left(hold) > 0, "Respuesta fuera de plazo, consumo conservado.")
    return reply, report


def turn(folder: Path, d: Data, role: str, workspace: Path) -> Data:
    review = None
    if role == "bob":
        review = dict(
            sha=d["sha"],
            diff=jobs.git(folder / "target", "diff", d["hold"]["source"], d["sha"]),
            preview=d["preview"],
        )
    messages = correction.messages(folder, d, review)
    prompt, _ = learning.attach(
        messages[role], dict(d, text=d["hold"]["request"]["contract"]), role
    )
    review_prompt, _ = learning.attach(
        messages["bob"], dict(d, text=d["hold"]["request"]["contract"]), "bob"
    )
    reply, report = call(folder, d, role, prompt, review_prompt)
    return jobs.apply_response(workspace, d, reply, report, role == "dev")


async def execute(folder: Path, d: Data) -> None:
    hold = d["hold"]
    delivery = d["return_run"].get("delivery", 2)
    if delivery == 3:
        verify_rejected(folder, d)
    else:
        correction.reconcile(folder, d)
    target = folder / "target"
    dev = folder / "dev"
    reviewer = folder / f"review-{delivery}"
    require(
        not reviewer.exists()
        and not (folder / ("return-3.db" if delivery == 3 else "return.db")).exists(),
        "La devolución ya tiene efectos.",
    )
    d.update(state="en curso", phase="Asignación", round=1)
    async with jobs.channel(folder, d) as bus:
        # A new mandate in this ticket has its own E4 round counter.
        mandate = dict(d, text=hold["request"]["contract"])
        await jobs.assign(bus, mandate)
        for k in ("dev", "bob", "check"):
            d[k] = mandate[k]
        await jobs.context(bus, mandate, "dev")
        producer = turn(folder, d, "dev", dev)
        jobs.git(dev, "commit", "-qam", f"Ticket · devolución {delivery}")
        d["sha"] = producer["sha"] = jobs.git(dev, "rev-parse", "HEAD")
        require(jobs.git(dev, "rev-parse", "HEAD^") == hold["source"], "Padre inesperado.")
        d["diff"] = jobs.diff(folder, d)
        (folder / f"entrega-{delivery}.patch").write_text(d["diff"] + "\n")
        d["lint"] = d["changed"] = jobs.git(
            target, "diff", "--name-only", d["base"], d["sha"]
        ).splitlines()
        require(set(d["changed"]) <= set(d["files"] + d["tests"]), "Cambio fuera de alcance.")
        d.update(phase="Pruebas de devolución")
        jobs.save(folder, d)
        jobs.git(target, "worktree", "add", "--detach", str(reviewer), d["sha"])
        d["preview"] = producer["tests"] = jobs.run_suite(reviewer, d)
        await bus.call(
            "/coordination/handoff",
            "dev",
            task_id=d["dev"],
            to_agent="bob",
            operation_key=f"submit-{delivery}",
            candidate_sha=d["sha"],
            summary=producer["solution"][:500],
        )
        mandate["sha"] = d["sha"]
        await jobs.context(bus, mandate, "bob")
        d["revision"] = mandate["revision"]
        hold["next"] = "bob"
        d.pop("verification", None)
        d.pop("resolution", None)
        jobs.save(folder, d)
        jobs.source_ok(d)
        require(
            await jobs.finish_review(bus, folder, d, reviewer),
            "Revisor solicita cambios. Sin rondas adicionales.",
        )
        d.update(
            state="bloqueado",
            phase="Contraste independiente",
            error="Pendiente de comprobación independiente y decisión humana.",
        )


def verify_rejected(folder: Path, d: Data) -> None:
    from agent_bus import odoo_profile

    odoo_profile.validate(d)
    jobs.source_ok(d)
    correction.balance(d)
    sha = d["sha"]
    target = folder / "target"
    require(
        len(d["reports"]) == 4
        and [(r["round"], r["actor"]) for r in d["reports"]]
        == [(1, "dev"), (1, "bob"), (2, "dev"), (2, "bob")]
        and all(r["sha"] == sha for r in d["reports"][-2:])
        and d["reports"][-1]["verdict"] == "changes_requested"
        and jobs.git(target, "rev-parse", "main") == d["base"]
        and jobs.git(target, "rev-parse", "topic")
        == jobs.git(folder / "dev", "rev-parse", "HEAD")
        == sha
        and jobs.git(target, "rev-parse", "topic^")
        == d["reports"][0]["sha"]
        == d["reports"][1]["sha"]
        and not jobs.git(folder / "dev", "status", "--porcelain")
        and jobs.diff(folder, d) == d["diff"]
        and (folder / "entrega-2.patch").read_text() == d["diff"] + "\n"
        and not (folder / "return-3.db").exists()
        and not (folder / "review-3").exists(),
        "Entrega anterior alterada o devolución repetida.",
    )
    with closing(sqlite3.connect((folder / "return.db").as_uri() + "?mode=ro", uri=True)) as db:
        row = db.execute(
            "SELECT receipt FROM exclusive_decisions WHERE review=? AND revision=? AND sha=? AND verdict='changes_requested'",
            (d["bob"], d["revision"], sha),
        ).fetchone()
    require(
        row
        and json.loads(row[0])["resolution_id"]
        == d["resolution"]
        == d["reports"][-1]["resolution"],
        "Falta dictamen de devolución.",
    )


def extend(folder: Path, d: Data, request: Data) -> None:
    prior = d["hold"]
    require(
        d["state"] == "bloqueado"
        and prior["round"] == 2
        and prior["next"] == "done"
        and not prior["uncertain"]
        and d["return_run"]["operation"] == prior["operation"]
        and jobs.budget(d) == 120000,
        "Devolución no disponible.",
    )
    require(
        set(request)
        == {"sha", "resolution", "contract", "counterexample", "dev", "bob", "total", "limit"}
        and request["sha"] == d["sha"]
        and request["resolution"] == d["resolution"]
        and request["total"] == 160000
        and request["limit"] == 65000
        and all(
            isinstance(request[k], str) and 0 < len(request[k].strip()) <= 6000
            for k in ("contract", "counterexample", "dev", "bob")
        ),
        "Autorización inválida.",
    )
    verify_rejected(folder, d)
    limit = min(request["limit"], request["total"] - d["spent"])
    require(limit >= 51000, "Reserva insuficiente.")
    operation = procedures.digest(json.dumps(request, sort_keys=True).encode())
    now = time.time()
    archive = folder / "original-2.json"
    snapshot = (folder / "ticket.json").read_bytes()
    if not archive.exists():
        with archive.open("xb") as out:
            out.write(snapshot)
    require(archive.read_bytes() == snapshot, "Historial distinto.")
    d["return_run"] = dict(
        mode="target",
        operation=operation,
        delivery=3,
        authorized=now,
        authorized_total=request["total"],
        limit=limit,
        method="",
        scope="one-return",
        authority="operator",
        version=procedures.INDEX,
        targets=dict(dev=28000, bob=23000),
        margin=limit - 51000,
        prior_spent=d["spent"],
        prior_sha=d["sha"],
        prior_resolution=d["resolution"],
        prior_operation=prior["operation"],
        archive_sha256=procedures.digest(snapshot),
    )
    d["hold"] = dict(
        round=3,
        source=d["sha"],
        resolution=d["resolution"],
        operation=operation,
        request=request,
        remaining=limit,
        usage={},
        uncertain=False,
        next="dev",
        window=dict(
            operation=operation,
            authorized_at=now,
            seconds=runtime.LIMIT,
            ceiling=limit,
            started=None,
        ),
    )
    learning.queue(d, "target-authorized")
    d.update(state="iniciando", phase="Devolución autorizada")
    for key in ("error", "ended", "notice_finished", "desktop"):
        d.pop(key, None)
    jobs.save(folder, d)
