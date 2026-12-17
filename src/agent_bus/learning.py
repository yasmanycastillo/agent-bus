"""Ticket outbox and deterministic, project-local precedent projection."""

from __future__ import annotations

from contextlib import closing
import difflib
import json
import os
from pathlib import Path
import re
import sqlite3
import time

from agent_bus import procedures
from agent_bus.ticket_runtime import Data, require

RULE = "document-generation.v1"
SKILL = "odoo-testing"
CASE = "Antecedente local, no mandato. Un auxiliar ya había creado el vínculo. Afirma ausencia y presencia reales y prueba ambos lados de la generación antes de validar."
GUIDE = "Ante una transición, contrasta el mismo intento antes y después del evento y conserva evidencia del estado de los derivados."
EDITION = procedures.digest((procedures.INDEX + GUIDE).encode())
ACTIONS = ("approve", "discard", "withdraw", "revert", "revoke", "conflict")


def home(repo: Path) -> Path:
    return (
        Path.home()
        / ".local/share/agent-bus/tickets"
        / procedures.digest(os.fsencode(repo.resolve()))
    )


def version(d: Data) -> str:
    return str(d.get("odoo", {}).get("version", "python"))


def queue(
    d: Data, kind: str, *, proof: str = "", criterion: str = "", verified: bool = False
) -> None:
    key = procedures.digest(
        json.dumps(
            [
                kind,
                d.get("sha"),
                d.get("revision"),
                d.get("round"),
                criterion,
                proof,
                d.get("hold", {}).get("operation"),
            ]
        ).encode()
    )
    events = d.setdefault("observations", {})
    if key in events:
        return
    source = d.get("dispatch_context", {})
    prior = [r for r in source.values() if r.get("role") == "bob"]
    included = [e for e in prior[-1].get("included", []) if e["name"] == SKILL] if prior else []
    cause = "pending"
    if kind == "unknown-operation":
        cause = "project-only"
    elif kind == "missing-knowledge":
        cause = "propose-procedure"
    elif criterion == RULE and verified:
        cause = (
            "unknown-delivery"
            if not prior
            else "regression"
            if included and prior[-1].get("transport")
            else "check-delivery"
        )
    events[key] = dict(
        event=kind,
        sha=d.get("sha"),
        revision=d.get("revision"),
        criterion=criterion,
        time=time.time(),
        version=version(d),
        operation=d.get("hold", {}).get("operation"),
        proof=proof,
        verified=verified,
        cause=cause,
        skill=included or None,
        scope="project",
        policy=d.get("return_run", {}).copy() if kind == "target-authorized" else None,
        transport=prior[-1].get("transport", "unknown") if prior else "unknown",
        result=d.get("state") if kind == "return-finished" else None,
        initial="linked-pending" if criterion == RULE else None,
        action="effective-write" if criterion == RULE else None,
        expected="blocked" if criterion == RULE else None,
        observed=(
            "allowed" if kind == "counterexample" else "blocked" if kind == "confirmed" else None
        ),
    )


def capture(d: Data) -> None:
    if d.get("hold") and not any(
        e.get("operation") == d["hold"]["operation"] and e["event"] == "reopened"
        for e in d.get("observations", {}).values()
    ):
        queue(d, "reopened")
    if d.get("previous") or d.get("request"):
        queue(d, "requested")
    for report in d.get("reports", []):
        if report.get("sha") == d.get("sha") and report.get("verdict") == "changes_requested":
            # Reopening carries the rejected report until a new candidate exists.
            if not any(
                event["event"] == "changes-requested"
                and event["sha"] == report["sha"]
                and event["revision"] == d.get("revision")
                for event in d.get("observations", {}).values()
            ):
                queue(d, "changes-requested")
    if (
        d.get("state") == "bloqueado"
        and d.get("error")
        and (not d.get("independent_history") or d.get("uncertain"))
    ):
        queue(d, "interrupted")
    result = d.get("verification", {}).get("result", {})
    if (
        result
        and result.get("status") != "passed"
        and any(r.get("verdict") == "approve" for r in d.get("reports", []))
    ):
        queue(d, "verification-disagreement")
    if d.get("state") == "aceptado" and d.get("observations"):
        queue(d, "accepted")
    if (
        d.get("return_run")
        and d.get("ended")
        and not any(
            e.get("operation") == d["hold"]["operation"] and e["event"] == "return-finished"
            for e in d.get("observations", {}).values()
        )
    ):
        queue(d, "return-finished")


def observe(d: Data, checks: list[Data], proof: str, *, retrospective: bool = False) -> None:
    """Input is supplied by the independent verifier, never from a model answer."""
    require(
        bool(re.fullmatch("[0-9a-f]{64}", proof))
        and checks
        and all(
            row.get("sha") == d["sha"]
            and row.get("linked") is True
            and row.get("pending") is True
            and row.get("received") == 0
            and row.get("result") in ("allowed", "denied-by-rule")
            for row in checks
        ),
        "Faltan precondiciones verificadas.",
    )
    old = d.get("independent_history", {}).get(proof)
    if old:
        require(
            old["checks"] == checks and old["sha"] == d["sha"],
            "Evidencia contradictoria para la misma huella.",
        )
        return
    failed = any(row["result"] == "allowed" for row in checks)
    queue(
        d, "counterexample" if failed else "confirmed", proof=proof, criterion=RULE, verified=True
    )
    d.setdefault("independent_history", {}).setdefault(
        proof, dict(sha=d["sha"], backfill=retrospective, checks=checks)
    )
    if failed:
        d.update(state="bloqueado", error="Contraejemplo independiente vigente. No aceptar.")


def database(root: Path) -> sqlite3.Connection:
    db = sqlite3.connect(root / "lessons.sqlite", timeout=3)
    db.execute(
        "CREATE TABLE IF NOT EXISTS facts(ticket TEXT, event TEXT, body TEXT, PRIMARY KEY(ticket,event))"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS editorial(id INTEGER PRIMARY KEY, version TEXT, action TEXT, stamp REAL, resource TEXT)"
    )
    return db


def project(folder: Path, d: Data) -> None:
    if "pilot" in d:
        # Keep disposable trials isolated from each other, including their indexes.
        if folder != Path(d["repo"]).parent or folder.name != d["pilot"]["id"]:
            return
        root = folder
    elif not d.get("observations") or not d.get("repo") or folder.parent != home(Path(d["repo"])):
        return
    else:
        root = folder.parent
    if not d.get("observations"):
        return
    with closing(database(root)) as db, db:
        for key, row in d["observations"].items():
            db.execute(
                "INSERT OR IGNORE INTO facts VALUES(?,?,?)",
                (folder.name, key, json.dumps(row, ensure_ascii=False)),
            )


def recover(root: Path) -> None:
    if not root.is_dir():
        return
    for path in root.glob("*/ticket.json"):
        if path.is_symlink() or path.parent.is_symlink():
            continue
        try:
            project(path.parent, json.loads(path.read_text()))
        except (OSError, ValueError, KeyError):
            continue


def inspect(root: Path) -> Data:
    recover(root)
    with closing(database(root)) as db:
        events = [
            dict(ticket=t, **json.loads(v))
            for t, v in db.execute("SELECT ticket,body FROM facts ORDER BY rowid")
        ]
        decisions = list(
            db.execute("SELECT version,action,stamp,resource FROM editorial ORDER BY id")
        )
    cases: dict[str, Data] = {}
    for e in events:
        if e["criterion"] != RULE or not e["verified"]:
            continue
        item = cases.setdefault(e["version"], dict(evidence=set(), fixed=[], status="active"))
        if e["event"] == "counterexample":
            item["evidence"].add(e["proof"])
        if e["event"] == "confirmed":
            item["fixed"].append(e["sha"])
        item["outcome"] = "confirmed" if e["event"] == "confirmed" else "unresolved"
    for v, item in cases.items():
        item["evidence"] = sorted(item["evidence"])
        failures = {
            e["sha"] for e in events if e["version"] == v and e["event"] == "counterexample"
        }
        if failures.intersection(item["fixed"]):
            item["status"] = "suspended"
        item["fixed"] = sorted(set(item["fixed"]))
        item["pending"] = True
    for v, action, _, resource in decisions:
        if v not in cases:
            continue
        item = cases[v]
        item["pending"] = action == "conflict"
        if action in ("conflict", "revoke"):
            item["status"] = "suspended"
        elif action == "approve" and resource == EDITION:
            item.update(status="active", edition=resource)
        else:
            item.pop("edition", None)
    for v, item in cases.items():
        if item["evidence"]:
            base = procedures.read(SKILL)
            item.update(
                reason="Precondición con contraejemplo comprobado. Contrastar la cobertura existente antes de promover.",
                proposal="".join(
                    difflib.unified_diff(
                        base.splitlines(True),
                        (base + "\n" + GUIDE + "\n").splitlines(True),
                        fromfile=SKILL,
                        tofile=SKILL,
                    )
                ),
            )
    return dict(events=events, cases=cases, decisions=decisions)


def edit(root: Path, versions: list[str], action: str, authorized: bool) -> None:
    require(authorized and action in ACTIONS and versions, "Decisión editorial no autorizada.")
    cases = inspect(root)["cases"]
    with closing(database(root)) as db, db:
        for v in set(versions):
            require(v in cases and cases[v].get("proposal"), "Sin propuesta sustentada.")
            db.execute(
                "INSERT INTO editorial(version,action,stamp,resource) VALUES(?,?,?,?)",
                (v, action, time.time(), EDITION),
            )


def select(d: Data, role: str, limit: int) -> list[str]:
    if (
        not d.get("odoo")
        or d.get("blind")
        or role not in ("dev", "bob", "verify")
        or d.get("criterion", RULE) != RULE
    ):
        return []
    if not re.search(
        r"recepci|factur|documento|picking|invoice|receipt|al generar", d["text"], re.I
    ):
        return []
    root = home(Path(d["repo"]))
    if not root.is_dir():
        return []
    case = inspect(root)["cases"].get(version(d), {})
    if case.get("status") != "active" or not case.get("evidence"):
        return []
    notes = [CASE] + ([GUIDE] if case.get("edition") == EDITION else [])
    return notes if len(json.dumps(notes, ensure_ascii=False).encode()) <= min(limit, 512) else []


def attach(prompt: str, d: Data, role: str) -> tuple[str, Data]:
    head, raw = prompt.split("\n", 1)
    before = len(prompt.encode())
    try:
        notes = select(d, role, 90000 - before - 64)
    except (sqlite3.Error, OSError, ValueError, KeyError):
        return prompt, dict(status="unavailable")
    if not notes:
        return prompt, dict(status="none")
    data = json.loads(raw)
    data["local_precedents"] = notes
    out = head + "\n" + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    require(len(out.encode()) <= 90000, "Antecedente excesivo.")
    return out, dict(
        status="included",
        retrieved=True,
        criterion=RULE,
        phase="return" if d.get("hold") else "ordinary",
        bytes=len(out.encode()) - before,
        hash=procedures.digest(json.dumps(notes).encode()),
        application="unknown",
    )


def finding(d: Data, source: str, criterion: str, status: str, proof: str) -> None:
    require(
        source in ("external", "review")
        and status in ("observation", "contradiction", "confirmation", "refutation")
        and re.fullmatch("[0-9a-f]{64}", proof),
        "Hallazgo inválido.",
    )
    key = procedures.digest(
        json.dumps([source, d["sha"], d.get("resolution"), criterion, status, proof]).encode()
    )
    d.setdefault("observations", {}).setdefault(
        key,
        dict(
            event="finding",
            source=source,
            criterion=criterion,
            sha=d["sha"],
            revision=d.get("revision"),
            resolution=d.get("resolution"),
            status=status,
            proof=proof,
            time=time.time(),
            verified=False,
            version=version(d),
            scope="project",
            cause="pending",
        ),
    )
