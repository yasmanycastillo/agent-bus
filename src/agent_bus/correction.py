"""Plan a bounded return inside the original private ticket, preserving E4 history."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3
from contextlib import closing
import time
from typing import Callable

from agent_bus import odoo_profile, procedures, ticket as jobs, ticket_runtime as runtime
from agent_bus.ticket_runtime import Data, require


def balance(d: Data) -> int:
    require(not d.get("uncertain"), "Consumo incierto.")
    total = 0
    for report in d["reports"]:
        measured = runtime.usage({"usage": report})
        require(
            measured["tokens"] == report["tokens"]
            and report["models"] == [d["model"]]
            and report.get("turns") == 1,
            "Telemetría sin conciliar.",
        )
        total += report["tokens"]
    require(total == d["spent"] and total <= jobs.budget(d), "Saldo inconsistente.")
    return jobs.budget(d) - total


def reconcile(folder: Path, d: Data) -> None:
    odoo_profile.validate(d)
    jobs.source_ok(d)
    target = folder / "target"
    sha = d["sha"]
    require(
        [r["actor"] for r in d["reports"]] == ["dev", "bob"]
        and all(r["sha"] == sha and r["round"] == 1 for r in d["reports"])
        and d["round"] == 1,
        "Ronda incorrecta.",
    )
    require(
        jobs.git(target, "rev-parse", "main") == d["base"]
        and jobs.git(target, "rev-parse", "topic") == sha
        and jobs.git(target, "rev-parse", sha + "^") == d["base"]
        and jobs.diff(folder, d) == d["diff"]
        and (folder / "entrega-1.patch").read_text() == d["diff"] + "\n",
        "Referencias o parche alterados.",
    )
    with closing(sqlite3.connect((folder / "bus.db").as_uri() + "?mode=ro", uri=True)) as db:
        row = db.execute(
            "SELECT receipt FROM exclusive_decisions WHERE review=? AND revision=? AND sha=? AND verdict='approve'",
            (d["bob"], d["revision"], sha),
        ).fetchone()
        check = db.execute(
            "SELECT context,result FROM exclusive_checks WHERE integration=? AND operation_key='test'",
            (d["check"],),
        ).fetchone()
    require(row and check, "Faltan E4 o G.")
    decision = json.loads(row[0])
    ctx, result = map(json.loads, check)
    require(
        decision["resolution_id"]
        == ctx["resolution_id"]
        == d["resolution"]
        == d["reports"][-1]["resolution"]
        and ctx["revision"] == d["revision"]
        and ctx["sha"] == sha
        and ctx["base"] == d["base"]
        and result["tree"] == jobs.git(target, "rev-parse", sha + "^{tree}")
        and result["status"] == "passed"
        and result["published_sha"] is None
        and ctx == d["verification"]["context"]
        and result == d["verification"]["result"]
        and not d["verification"]["publication_authorized"],
        "No coincide la evidencia de la entrega.",
    )
    balance(d)


def authorize_window(folder: Path, d: Data, operation: str) -> Data:
    """One window per return, consumed only by the first eligible transport."""
    require(d.get("hold") and operation == d["hold"]["operation"], "Devolución distinta.")
    plan = prepare(folder, d, d["hold"]["request"])
    require(not plan["uncertain"], "Consumo incierto.")
    if "window" not in plan:
        require(plan["next"] == "dev" and not plan["usage"], "Devolución ya iniciada.")
        require(plan["remaining"] >= sum(plan["caps"].values()), "Sin reserva de revisión.")
        plan["window"] = dict(
            operation=operation,
            authorized_at=time.time(),
            seconds=runtime.LIMIT,
            ceiling=plan["remaining"],
            started=None,
        )
        jobs.save(folder, d)
    window: Data = plan["window"]
    return window


def seconds_left(plan: Data) -> int:
    window = plan.get("window")
    now = time.time()
    if window is None:
        return int(runtime.LIMIT - (now - plan["started"]))
    require(
        window["operation"] == plan["operation"]
        and window["seconds"] == runtime.LIMIT
        and window["ceiling"]
        == plan["remaining"] + sum(r["tokens"] for r in plan["usage"].values()),
        "Ventana o saldo alterado.",
    )
    start = window["started"]
    if start is None:
        require(not plan["usage"] and plan["next"] == "dev", "Inicio de ventana perdido.")
        return runtime.LIMIT
    require(window["authorized_at"] <= start <= now, "Reloj de devolución inconsistente.")
    return int(start + runtime.LIMIT - now)


def bounded_call(
    plan: Data,
    role: str,
    prompt: str,
    transport: Callable[[str, int, int], Data] | None,
    persist: Callable[[], None],
) -> Data:
    """Only adapters enforcing an aggregate token ceiling may enter this branch."""
    require(
        role in ("dev", "bob") and not plan["uncertain"] and plan["next"] == role,
        "Operación repetida o incierta.",
    )
    require(seconds_left(plan) > 10, "Plazo de devolución agotado.")
    cap = plan["caps"][role]
    require(
        plan["remaining"] >= cap + (plan["caps"]["bob"] if role == "dev" else 0)
        and (len(prompt.encode()) + 2) // 3 < cap,
        "Sin margen para producción y revisión.",
    )
    require(transport is not None, "Sin límite estricto de tokens agregados.")
    assert transport
    if "window" in plan and plan["window"]["started"] is None:
        plan["window"]["started"] = time.time()
    plan["uncertain"] = True
    persist()
    timeout = seconds_left(plan)
    require(timeout > 0, "Ventana agotada antes del transporte.")
    reply = transport(prompt, cap, timeout)
    usage = runtime.usage(reply)
    require(
        not reply.get("is_error")
        and usage["models"] == [runtime.MODEL]
        and usage["turns"] == 1
        and usage["tokens"] <= cap,
        "Falta conciliar consumo o modelo.",
    )
    plan["remaining"] -= usage["tokens"]
    plan["usage"][role] = usage
    plan.update(uncertain=False, next="review_pending" if role == "dev" else "done")
    persist()
    require(seconds_left(plan) > 0, "Respuesta fuera de plazo. Consumo conservado.")
    return reply


def prepare(folder: Path, d: Data, request: Data) -> Data:
    require(
        set(request) == {"sha", "contract", "dev", "bob", "limit", "counterexample"}
        and request["sha"] == d["sha"]
        and all(
            isinstance(request[k], str) and 0 < len(request[k].strip()) <= 6000
            for k in ("contract", "dev", "bob", "counterexample")
        )
        and type(request["limit"]) is int
        and request["limit"] > 0,
        "Solicitud incompleta o candidato distinto.",
    )
    op = procedures.digest(
        json.dumps([folder.name, d["sha"], request], sort_keys=True, ensure_ascii=False).encode()
    )
    reconcile(folder, d)
    if "hold" in d:
        require(
            d["hold"]["operation"] == op and d["state"] == "bloqueado",
            "Hay otra solicitud registrada.",
        )
        stored: Data = d["hold"]
        require(
            stored["request"] == request
            and stored["started"] == d["started"]
            and stored["source"] == d["sha"]
            and stored["remaining"]
            == min(request["limit"], balance(d))
            - sum(r["tokens"] for r in stored["usage"].values()),
            "Devolución alterada.",
        )
        return stored
    require(d["state"] == "pendiente de decisión", "No hay entrega pendiente.")
    remaining = min(request["limit"], balance(d))
    plan = dict(
        operation=op,
        round=2,
        source=d["sha"],
        resolution=d["resolution"],
        started=d["started"],
        remaining=remaining,
        caps=dict(dev=30000, bob=25000),
        usage={},
        next="dev",
        uncertain=False,
        request=request,
    )
    original = folder / "original-1.json"
    if not original.exists():
        with original.open("xb") as stream:
            stream.write((folder / "ticket.json").read_bytes())
    require(json.loads(original.read_text()) == d, "Archivo histórico distinto.")
    d.update(
        hold=plan,
        state="bloqueado",
        phase="Corrección solicitada",
        error="Contraejemplo vigente. Aprobación histórica sin aceptación. "
        + request["counterexample"],
    )
    jobs.save(folder, d)
    return plan


def messages(folder: Path, d: Data, review: Data | None = None) -> dict[str, str]:
    plan = d["hold"]
    request = plan["request"]
    delivery = d.get("return_run", {}).get("delivery", 2)
    root = folder / f"review-{delivery - 1}"
    require(
        jobs.git(root, "rev-parse", "HEAD") == plan["source"]
        and not jobs.git(root, "status", "--porcelain"),
        "Candidato de partida alterado.",
    )
    current = dict(
        d,
        repo=str(root),
        base=plan["source"],
        text=request["contract"],
        round=delivery,
        correction=True,
        counterexamples=[request["counterexample"]],
        decisions=[
            dict(status="active", text="Conservar contrato y corregir solo el incumplimiento.")
        ],
        spent=jobs.budget(d) - plan["remaining"],
        preflight=d["preview"],
    )
    output = {}
    for role in ("dev", "bob"):
        sample = dict(current)
        if role == "bob":
            if review:
                require(
                    set(review) == {"sha", "diff", "preview"}
                    and review["sha"] != plan["source"]
                    and review["diff"],
                    "Falta entrega de corrección.",
                )
            sample.update(
                review
                or dict(
                    sha=None,
                    diff="Pendiente de entrega. Solo ensayo.",
                    preview={"status": "pendiente"},
                )
            )
            sample["original_base"] = d["base"]
            sample["cumulative_files"] = d["changed"]
        feedback = request[role]
        if d.get("return_run"):
            if delivery == 3:
                feedback += (
                    " JSON estricto y conciso. Máximo 1600 caracteres por campo explicativo."
                )
            elif role == "dev":
                feedback += (
                    " Solo ediciones incrementales breves. Para la prueba contradictoria sustituye un fragmento único dentro del método "
                    + d["return_run"]["method"]
                    + " sin tocar otros métodos. Añade las pruebas nuevas al final con old vacío. No elimines aserciones. Conserva el hecho tras cancelar o eliminar cuando sea posible sin migraciones de datos históricos. Las pruebas se ejecutan fuera de tu sesión. Salida JSON estricta y concisa, máximo 8000 tokens."
                )
            else:
                feedback += (
                    " Devuelve exclusivamente JSON. Limita reason a 1600 caracteres y risks a 1000."
                )
        output[role] = jobs.build_prompt(sample, role, root, feedback)
    return output


def rehearsal(folder: Path, d: Data) -> Data:
    plan = d["hold"]
    packets = messages(folder, d)
    summary = {}
    for role, prompt in packets.items():
        packet = json.loads(prompt.split("\n", 1)[1])["procedures"]
        require(
            packet["context"]["role"] == role
            and packet["context"]["round"] == 2
            and "agent-bus-continuity" in packet["steps"],
            "Falta contexto de corrección.",
        )
        expected = procedures.packet(
            dict(d, text=plan["request"]["contract"], round=2, correction=True),
            role,
            plan["remaining"],
        )
        require(packet["steps"] == expected["steps"], "Pasos incorrectos en transporte.")
        summary[role] = procedures.evidence(prompt, plan["operation"] + "/" + role)
        summary[role]["excluded"] = expected["excluded"]
    for role in ("lead", "verify"):
        summary[role] = procedures.local(
            dict(d, text=plan["request"]["contract"], correction=True, round=2),
            role,
            plan["remaining"],
            plan["operation"] + "/" + role,
        )
    return dict(
        operation=plan["operation"],
        remaining=plan["remaining"],
        caps=plan["caps"],
        expired=seconds_left(plan) <= 10,
        window=plan.get("window"),
        original_expired=time.time() - plan["started"] >= runtime.LIMIT - 10,
        strict_token_cap=False,
        reserve_ok=plan["remaining"] >= sum(plan["caps"].values()),
        margin=plan["remaining"] - sum(plan["caps"].values()),
        delivery="ensayo sin proveedor, sin candidato nuevo",
        contexts=summary,
    )
