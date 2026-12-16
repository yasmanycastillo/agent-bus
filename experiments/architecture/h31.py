"""H31 · local jobs, explicit operator decisions, no publication. Linux only."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import secrets
import shutil
import subprocess
import sys
import time
from typing import Any

import direct
import h31_case as case
from direct import require
from pilot import coordinate, git, save

Data = dict[str, Any]
HOME = Path.home() / ".local/share/codec-pilot/H31"
MODEL = "claude-opus-5-5"
ACTIONS = {"start": "ready", "review": "submitted", "decide": "reviewed"}
REQUESTS = ("correct", "evidence", "pending", "withdraw")
STEPS = {
    "ready": "iniciar",
    "submitted": "operador: trasladar SHA",
    "reviewed": "operador: trasladar dictamen",
    "awaiting_human": "operador: decidir",
    "closed": "cerrado",
    "held": "operador: conciliar sin reintento",
}
MARKS = (
    "return",
    "understood",
    "inspection",
    "interruption",
    "resume",
    "attention",
    "away",
    "watch",
    "too_short",
)


def load(root: Path, name: str = "run") -> Data:
    return dict(json.loads((root / (name + ".json")).read_text()))


def event(root: Path, kind: str, **data: Any) -> None:
    with (root / "events.jsonl").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(dict(at=time.time(), kind=kind, **data)) + "\n")
        f.flush()
        os.fsync(f.fileno())


def events(root: Path) -> list[Data]:
    with (root / "events.jsonl").open() as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        return [json.loads(line) for line in f]


def prepare(home: Path, mode: str, pair: int, engine: str, scenario: str) -> Path:
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(
        scenario == "straight" or (mode == "C2" and pair == 1), "control separado solo C2 pareja 1"
    )
    ident = f"{mode}-{pair}-" + secrets.token_hex(5)
    root = home / ident
    direct.initialize(root, mode, engine, scenario, case.BRIEF, MODEL, protocol=f"H31-{pair}")
    save(root / "job.json", dict(id=ident, active=None, request=None))
    event(root, "prepared", engine=engine, scenario=scenario)
    return root


def check_rules(d: Data) -> None:
    pair = d["pair"]
    require(
        d["protocol"] == f"H31-{pair}"
        and d["rules"] == case.fingerprint(pair)
        and d["contract"] == case.contract(pair)
        and d["objective"] == case.BRIEF + "\n" + "\n".join(d["contract"])
        and d["model"] == MODEL,
        "reglas o modelo distintos del protocolo",
    )


def notify(root: Path, d: Data) -> None:
    message = STEPS.get(d["state"], "revisar")
    notice = dict(id=root.name, at=time.time(), state=d["state"], message=message)
    save(root / "notice.json", notice)
    event(root, "notification", state=d["state"])
    # The durable inbox is authoritative. Desktop delivery is best effort.
    sent = False
    if os.getenv("DBUS_SESSION_BUS_ADDRESS") and shutil.which("notify-send"):
        try:
            sent = (
                subprocess.run(
                    ["notify-send", "H31 " + root.name, message],
                    timeout=3,
                    env={
                        k: v
                        for k, v in os.environ.items()
                        if k
                        in (
                            "PATH",
                            "DISPLAY",
                            "XDG_RUNTIME_DIR",
                            "DBUS_SESSION_BUS_ADDRESS",
                            "HOME",
                            "XAUTHORITY",
                        )
                    },
                    capture_output=True,
                ).returncode
                == 0
            )
        except (OSError, subprocess.TimeoutExpired):
            sent = False
    event(root, "desktop", accepted=sent)


def hold(root: Path, error: str) -> None:
    d = load(root)
    if d["state"] not in ("held", "closed"):
        now = time.time()
        d["exceptions"].append(
            dict(error=error, detected=now, since=d.get("pending") or d.get("phase_at", now))
        )
        if d.get("pending") and d["engine"] == "claude":
            d["remaining"] = None
        d.update(state="held", pending=None)
        if "started" in d:
            d["elapsed_s"] = now - d["started"]
        save(root / "run.json", d)


def finish(root: Path, job: Data) -> None:
    d = load(root)
    event(root, "available", state=d["state"], at_source=d.get("finished"))
    notify(root, d)
    job.update(active=None, pid=None)
    save(root / "job.json", job)


def supervise(root: Path, fd: int) -> None:
    # The parent passes its locked descriptor across exec. A kill releases it.
    require(os.path.samestat(os.fstat(fd), (root / "dispatch").stat()), "invalid dispatch")
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    job = load(root, "job")
    action = job["active"]
    require(action in ACTIONS, "no action")
    job["pid"] = os.getpid()
    save(root / "job.json", job)
    d = load(root)
    try:
        check_rules(d)
        first = ("run" if d["mode"] == "C2" else "begin") if action == "start" else action
        direct.operate(root, first, managed=True, live=job["live"], **job["arguments"])
        if load(root)["state"] == "assigned":
            direct.operate(root, "produce", managed=True, live=job["live"])
    except Exception as exc:
        hold(root, str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
    finish(root, job)
    os.close(fd)


def launch(root: Path, fd: int, action: str, live: bool, arguments: Data) -> None:
    d = load(root)
    check_rules(d)
    require(
        d["protocol"] == f"H31-{d['pair']}" and root.name.startswith(f"{d['mode']}-{d['pair']}-"),
        "identidad distinta",
    )
    require(
        d["state"] == ACTIONS[action] and (action == "start" or d["mode"] == "B2"),
        "etapa no elegible",
    )
    if action == "review":
        require(arguments["sha"] == d["sha"], "SHA incorrecto, no se inició la revisión")
    if action == "decide":
        v = d["reports"][-1]
        require(
            arguments["decision"] == v["verdict"] and arguments["reason"] == v["reason"],
            "dictamen diferente",
        )
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        in ("PATH", "HOME", "DISPLAY", "DBUS_SESSION_BUS_ADDRESS", "XDG_RUNTIME_DIR", "XAUTHORITY")
    }
    if d["engine"] == "claude":
        a, b = os.getenv("H25_DEV_OAUTH"), os.getenv("H25_BOB_OAUTH")
        require(live and a and b and a != b, "se requieren --live y dos autorizaciones distintas")
        env.update(H25_DEV_OAUTH=str(a), H25_BOB_OAUTH=str(b))
    job = load(root, "job")
    job.update(active=action, arguments=arguments, submitted=time.time(), live=live, pid=None)
    save(root / "job.json", job)
    event(root, "dispatch", action=action)
    subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "_worker", str(root), str(fd)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        pass_fds=(fd,),
        start_new_session=True,
        env=env,
        cwd=root,
    )


def audit(root: Path, d: Data) -> Data:
    result: Data = {"git": False, "G": None, "missing": []}
    try:
        check_rules(d)
        direct.stable(root, d)
        repo = root / "target"
        require(
            git(repo, "rev-parse", d["sha"] + "^{tree}") == d.get("tree"),
            "árbol ausente o distinto",
        )
        require(
            git(repo, "diff", "--name-only", d["base"], d["sha"]) == "reconcile.py",
            "diff inesperado",
        )
        result["git"] = True
        require(
            d["round"] in (1, 2) and len(d["reports"]) == 2 * d["round"], "historial incompleto"
        )
        require(
            d.get("quality") and d.get("independent") == "37/37",
            "evaluación independiente pendiente",
        )
        for i in range(1, d["round"] + 1):
            dev, bob = d["reports"][2 * i - 2 : 2 * i]
            digest = hashlib.sha256(
                subprocess.check_output(
                    ["git", "show", dev["sha"] + ":reconcile.py"],
                    cwd=repo,
                    env={"PATH": os.defpath},
                )
            ).hexdigest()
            require(
                dev["actor"] == "dev"
                and bob["actor"] == "bob"
                and dev["round"] == bob["round"] == i
                and bool(bob.get("reason", "").strip())
                and dev["sha"] == bob["sha"]
                and dev["digest"] == bob["digest"] == digest
                and bob["verdict"] == ("approve" if i == d["round"] else "changes_requested"),
                "entrega sin dictamen concordante",
            )
            for role in ("dev", "bob"):
                copy = root / f"{role}-{i}"
                require(
                    hashlib.sha256((copy / "reconcile.py").read_bytes()).hexdigest() == digest
                    and (copy / "test_reconcile.py").read_text() == case.VISIBLE,
                    "copia de trabajo alterada",
                )
        require(
            bob["sha"] == d["sha"] and bob["visible"] and dev["visible"],
            "pruebas visibles ausentes",
        )
        if d["mode"] == "C2":
            require((root / "lab.db").is_file(), "falta SQLite para reconsultar G")
            probe = d.copy()
            asyncio.run(coordinate(root, probe, "lookup"))
            g = probe["observed"]
            result["G"] = dict(
                current=g["current"],
                status=g["result"]["status"],
                tree=g["result"]["tree"],
                resolution=g["context"]["resolution_id"],
                publication_authorized=g["publication_authorized"],
            )
            require(
                g["current"]
                and g["context"] == d["evidence"]["context"]
                and g["result"] == d["evidence"]["result"]
                and g["context"]["resolution_id"] == bob["resolution_id"]
                and g["context"]["sha"] == d["sha"]
                and g["context"]["round"] == d["round"]
                and g["context"]["revision"] == bob["revision"]
                and json.loads(g["context"]["criteria"]) == d["contract"]
                and g["result"]["tree"] == d["tree"]
                and g["result"]["status"] == "passed"
                and not g["publication_authorized"]
                and g["result"]["published_sha"] is None,
                "G no vigente o incoherente",
            )
    except Exception as exc:
        result["missing"].append(str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
    return result


def status(root: Path, busy: bool) -> Data:
    d = load(root)
    job = load(root, "job")
    state = "running" if busy else d["state"]
    now = time.time()
    phase = (
        d.get("phase")
        if state == "running" and d.get("phase_at", 0) >= job.get("submitted", 0)
        else None
    )
    age = now - max(job.get("submitted", 0), d.get("phase_at", 0)) if state == "running" else 0
    notices = [v for v in events(root) if v["kind"] == "notification"]
    return dict(
        id=root.name,
        mode=d["mode"],
        pair=d["pair"],
        engine=d["engine"],
        controlled=d["controlled"],
        state=state,
        round=d["round"],
        responsible=phase or ("supervisor" if state == "running" else STEPS.get(state, "operador")),
        phase_s=round(age, 2),
        overdue=age > 260
        or (
            "started" in d
            and state in ("running", "submitted", "reviewed")
            and now - d["started"] >= d["limit_s"]
        ),
        elapsed_s=d.get("elapsed_s", now - d["started"] if "started" in d else None),
        remaining=d["remaining"],
        reported_usd=sum(r["usage"]["reported_usd"] for r in d["reports"])
        if d["reports"]
        and all(
            isinstance(r.get("usage", {}).get("reported_usd"), (int, float)) for r in d["reports"]
        )
        else None,
        known_tokens=sum(r["usage"]["tokens"] for r in d["reports"] if "usage" in r),
        exceptions=d["exceptions"],
        forecast=d.get("forecast"),
        request=job["request"],
        accepted=d["accepted"],
        notification=notices[-1] if notices else None,
        phase=d.get("phase"),
    )


def summary(root: Path, busy: bool) -> Data:
    result = status(root, busy)
    d = load(root)
    record = result["state"] in ("awaiting_human", "closed")
    check = audit(root, d) if record else {"G": None, "missing": ["validación final pendiente"]}
    reports = d["reports"]
    history = [
        {
            k: r[k]
            for k in (
                "actor",
                "round",
                "sha",
                "visible",
                "verdict",
                "reason",
                "revision",
                "resolution_id",
                "stop",
            )
            if k in r
        }
        for r in reports
    ]
    for row in history:
        if len(row.get("reason", "")) > 280:
            row["reason"] = row["reason"][:280] + "… [details]"
    result.update(
        objective=d["objective"].splitlines()[0],
        criteria=d["contract"],
        participants={
            "dev": "implementa",
            "bob": "revisa",
            "lead": "coordina G en C2",
            "operator": "decide",
        },
        model=d["model"] if d["engine"] == "claude" else "simulación sin modelo",
        recorded_model_ids=[
            r["usage"].get("model_ids")
            for r in reports
            if r.get("usage", {}).get("source") == "client"
        ],
        history=history,
        sha=d["sha"],
        independent=d.get("independent"),
        validation=check,
        can_accept=record
        and not busy
        and not check["missing"]
        and d["state"] == "awaiting_human"
        and not result["request"],
        limitations=[
            "Casos finitos. Complejidad y explicación requieren inspección humana.",
            "Coste marginal y atención no se infieren de tokens ni reloj.",
            "B2 sin E4 ni G."
            if d["mode"] == "B2"
            else "G solo se declara vigente si se reconsultó con éxito.",
        ],
        evidence=["details", "diff", "events", str(root)],
        decision=d.get("human_reason"),
        options=["decline", "correct", "evidence", "pending"]
        if d["state"] == "awaiting_human"
        else [],
    )
    if result["can_accept"]:
        result["options"].insert(0, "accept")
    if result["request"]:
        result["options"] = (
            ["pending", "withdraw", "decline"] if d["state"] == "awaiting_human" else []
        )
    try:
        result["changes"] = git(root / "target", "diff", "--stat", d["base"], d["sha"])
    except subprocess.SubprocessError:
        result["changes"] = None
    return result


def handle(
    root: Path, action: str, reason: str = "", sha: str = "", decision: str = "", live: bool = False
) -> Data:
    require((root / "job.json").is_file(), "encargo desconocido")
    with (root / "dispatch").open("a") as lock:
        busy = False
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            busy = True
        job = load(root, "job")
        if not busy and job["active"]:
            hold(root, "supervisor interrumpido, conciliar sin repetir")
            finish(root, job)
        d = load(root)
        if action == "status":
            return status(root, busy)
        if action == "summary":
            return summary(root, busy)
        if action == "details":
            return d
        if action == "events":
            return {"events": events(root)}
        if action == "diff":
            return {"diff": git(root / "target", "diff", "--no-ext-diff", d["base"], d["sha"])}
        if action == "mark":
            require(reason in MARKS, "marca desconocida")
            event(root, reason)
            return {"mark": reason}
        if action == "activity":
            return activity(root, reason, busy and bool(job["active"]))
        require(not busy, "supervisor ocupado")
        if action in ACTIONS:
            launch(
                root, lock.fileno(), action, live, dict(sha=sha, decision=decision, reason=reason)
            )
            return {"id": root.name, "operation": action, "next": "status"}
        if action == "abort":
            require(
                d["state"] in ("submitted", "reviewed", "assigned") and reason.strip(),
                "solo entre pasos manuales",
            )
            event(root, "abort", reason=reason)
            hold(root, "operador detuvo el recorrido manual")
            finish(root, job)
            return status(root, False)
        if action == "measure":
            return measure(root, d, reason)
        require(d["state"] == "awaiting_human" and reason.strip(), "se requiere resultado y motivo")
        if action in REQUESTS:
            if action == "withdraw":
                require(job["request"], "sin solicitud que retirar")
                job["request"] = None
            elif action != "pending":
                require(not job["request"], "solicitud ya pendiente")
                job["request"] = dict(kind=action, reason=reason)
            save(root / "job.json", job)
            event(root, action, reason=reason)
        elif action in ("accept", "decline"):
            if action == "accept":
                require(not job["request"], "solicitud pendiente")
                checked = audit(root, d)
                require(not checked["missing"], str(checked["missing"]))
            with open(os.devnull, "w") as sink, contextlib.redirect_stdout(sink):
                direct.operate(root, action, managed=True, reason=reason)
            event(root, action, reason=reason)
        else:
            raise ValueError("acción inválida")
        return status(root, False)


def activity(root: Path, answer: str, executing: bool) -> Data:
    """Two sums from a synthetic ledger. Never persist submitted text."""
    rng = random.Random(root.name)
    rows = [(k, rng.randrange(11, 100)) for k in "ABX" * 6]
    rng.shuffle(rows)
    if not answer:
        event(root, "activity_open")
        return {
            "task": "Sumar A y B por separado, omitir X. Responder con dos enteros A B.",
            "rows": rows,
        }
    require(re.fullmatch(r"[0-9]{1,4} [0-9]{1,4}", answer), "dos enteros separados por espacio")
    ok = [int(v) for v in answer.split()] == [sum(v for k, v in rows if k == key) for key in "AB"]
    require(any(e["kind"] == "activity_open" for e in events(root)), "abrir actividad primero")
    current = load(root)
    when = time.time()
    during = bool(
        current.get("started")
        and current["state"] not in ("closed", "held", "awaiting_human")
        and when < current.get("finished", math.inf)
    )
    event(root, "activity_answer", correct=ok, during=during, executing=executing)
    return dict(correct=ok, during=during)


def measure(root: Path, d: Data, reason: str) -> Data:
    require(d["state"] in ("closed", "held"), "medir después de la decisión o contención")
    extra = json.loads(reason)
    require(isinstance(extra, dict) and extra, "faltan mediciones")
    previous = load(root, "measure") if (root / "measure.json").exists() else {}
    ordinary = {}
    for k, v in extra.items():
        require(k not in previous, "dato ya registrado")
        if k in ("delegation_s", "recovery_s", "inspection_s"):
            require(
                type(v) in (int, float) and math.isfinite(v) and v >= 0,
                "medición inválida",
            )
        else:
            require(k != "secondary_activity", "usar actividad comprobable")
            ordinary[k] = v
    direct.record_observations(d | previous, ordinary)
    save(root / "measure.json", previous | extra)
    return metrics(root)


def metrics(root: Path) -> Data:
    d = load(root)
    obs = load(root, "measure") if (root / "measure.json").exists() else {}
    log = events(root)

    def first(kind: str, after: float = 0) -> float | None:
        return next((e["at"] for e in log if e["kind"] == kind and e["at"] >= after), None)

    available = d.get("finished") if d.get("quality") else None
    returned = first("return", available) if available else None
    understood = first("understood", returned) if returned else None
    completed = next(
        (e["at"] for e in log if e["kind"] == "activity_answer" and e["correct"] and e["during"]),
        None,
    )
    times = dict(
        available=available,
        notified=first("notification", available) if available else None,
        returned=returned,
        understood=understood,
        decided=d.get("closed"),
    )
    keys = ("setup_s", "delegation_s", "attention_s", "recovery_s", "inspection_s", "decision_s")
    total = sum(obs[k] for k in keys) if all(k in obs for k in keys) else None
    elapsed = d.get("elapsed_s")
    pct = 100 * (1 - obs["attention_s"] / elapsed) if elapsed and "attention_s" in obs else None
    reports = d["reports"]
    known = all(
        r.get("usage", {}).get("reported_usd") is not None
        or r.get("usage", {}).get("source") == "deterministic"
        for r in reports
    )
    estimate = (
        sum(r["usage"].get("reported_usd", 0) for r in reports)
        if known and d["remaining"] is not None
        else None
    )
    opened = first("activity_open", d.get("started", math.inf))
    return dict(
        id=root.name,
        mode=d["mode"],
        pair=d["pair"],
        state=d["state"],
        accepted=d["accepted"],
        clock=times,
        measurements=obs,
        human_total_s=total,
        autonomy_pct=pct,
        longest_s=max(obs["continuous_s"], default=0) if "continuous_s" in obs else None,
        interruptions=sum(e["kind"] == "interruption" for e in log),
        activity_completed_while_running=any(
            e.get("executing")
            and e["correct"]
            and e["during"]
            and available
            and opened
            and opened <= e["at"] <= available
            for e in log
            if e["kind"] == "activity_answer"
        )
        if opened
        else None,
        info_requests=sum(e["kind"] == "evidence" for e in log),
        corrections=max(
            0, len([r for r in reports if r.get("actor") == "dev" and "digest" in r]) - 1
        ),
        autonomous_corrections=sum(
            r.get("actor") == "dev" and r["round"] > 1 and "digest" in r for r in reports
        )
        if d["mode"] == "C2"
        else 0,
        activity_completed_during=bool(
            completed and opened and opened <= completed and available and completed <= available
        )
        if opened
        else None,
        too_short=True
        if first("too_short") or (available and opened and opened >= available)
        else None,
        manual={k: d[k] for k in ("manual_code", "manual_sha", "manual_verdict")},
        tokens=sum(r["usage"]["tokens"] for r in reports) if d["remaining"] is not None else None,
        role_tokens=[
            {
                k: v
                for k, v in r["usage"].items()
                if k
                in (
                    "role",
                    "tokens",
                    "cache_creation_input_tokens",
                    "cache_read_input_tokens",
                    "input_tokens",
                    "output_tokens",
                    "source",
                )
            }
            for r in reports
            if "usage" in r
        ],
        reported_usd=estimate,
        accepted_cost_usd=obs.get("marginal_cost") if d["accepted"] else None,
    )


def compare(roots: list[Path]) -> Data:
    require(
        len(roots) in (2, 4) and len(set(roots)) == len(roots), "indicar dos o cuatro IDs distintos"
    )
    data = [load(r) for r in roots]
    require(
        len({(d["engine"], d["model"], d["engine_version"]) for d in data}) == 1
        and all(d["scenario"] == "straight" and d["state"] in ("held", "closed") for d in data),
        "solo corridas naturales comparables terminadas",
    )
    rows = [metrics(r) for r in roots]
    savings = {}
    for pair in {d["pair"] for d in data}:
        group = [d for d in data if d["pair"] == pair]
        require(
            len(group) == 2
            and {d["mode"] for d in group} == {"B2", "C2"}
            and len({(d["base"], d["rules"]) for d in group}) == 1,
            "pareja incompleta o desigual",
        )
        times = {r["mode"]: r["human_total_s"] for r in rows if r["pair"] == pair and r["accepted"]}
        savings[str(pair)] = (
            times["B2"] - times["C2"] if len(times) == 2 and None not in times.values() else None
        )
    costs = {}
    estimates = {}
    for mode in ("B2", "C2"):
        items = [r for r in rows if r["mode"] == mode]
        accepted = sum(bool(r["accepted"]) for r in items)
        estimated = [r["reported_usd"] for r in items]
        estimates[mode] = sum(estimated) / accepted if accepted and None not in estimated else None
        amounts = [r["measurements"].get("marginal_cost") for r in items]
        costs[mode] = sum(amounts) / accepted if accepted and None not in amounts else None
    return dict(
        runs=rows,
        human_s_saved=savings,
        marginal_usd_per_accepted=costs,
        estimated_usd_per_accepted=estimates,
    )


def resolve(home: Path, ident: str) -> Path:
    require(re.fullmatch("[BC]2-[12]-[a-f0-9]{10}", ident), "identificador inválido")
    root = home / ident
    require(
        not root.is_symlink()
        and (root / "job.json").is_file()
        and load(root, "job")["id"] == ident,
        "encargo desconocido",
    )
    return root


def brief(s: Data) -> str:
    def safe(value: object) -> str:
        return json.dumps(value, ensure_ascii=True) if value is not None else "sin dato"

    v = s["validation"]
    g = v["G"]
    lines = [
        f"{s['id']} · {s['state']} · {s['engine']} · {s['responsible']}",
        f"Conciliar ERP, intermediario y destinatario. Pareja {s['pair']}. "
        + ("Control defectuoso." if s["controlled"] else "Natural."),
        "Criterios: duplicados, secuencia, ajustes, redondeo, estados y totales. Ver summary para R1–R7.",
        "dev implementa · bob revisa · operador decide",
        "Cambios: " + safe(s["changes"]),
        "Revisión Git: "
        + (
            "coinciden destino y candidato con el registro"
            if v.get("git")
            else "pendiente o inconsistente"
        ),
    ]
    for h in s["history"]:
        if h["actor"] == "bob":
            lines.append(
                f"Ronda {h['round']} · {h['sha'][:12]} · {h.get('verdict', 'sin dictamen')} · "
                + safe(h.get("reason"))
            )
    lines += [
        "Independientes: " + safe(s["independent"]),
        "G: " + ("no aplica en B2" if s["mode"] == "B2" else safe(g)),
        f"Tiempo {round(s['elapsed_s'], 2) if s['elapsed_s'] is not None else 'sin dato'} s · tokens conocidos {s['known_tokens']} · saldo {s['remaining']} · USD estimados "
        + safe(s["reported_usd"]),
        "Sin prueba exhaustiva de complejidad ni coste marginal. Inspecciona el diff.",
        "Pendientes: "
        + safe(v["missing"] + s["exceptions"] + ([s["request"]] if s["request"] else [])),
        "Acciones: " + ", ".join(s["options"])
        if s["options"]
        else "Decisión: " + safe(s["decision"]),
        "Más detalle: summary, details, diff, events",
    ]
    return "\n".join(lines)


def main() -> None:
    os.umask(0o077)
    if sys.argv[1:2] == ["_worker"]:
        supervise(Path(sys.argv[2]), int(sys.argv[3]))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "new",
            "list",
            "compare",
            *ACTIONS,
            "status",
            "summary",
            "diff",
            "details",
            "brief",
            "events",
            "mark",
            "activity",
            "measure",
            "metrics",
            *REQUESTS,
            "accept",
            "decline",
            "abort",
        ],
    )
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--mode", choices=("C2", "B2"), default="C2")
    parser.add_argument("--pair", type=int, choices=(1, 2), default=1)
    parser.add_argument("--engine", choices=("deterministic", "claude"), default="deterministic")
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--reason", default="")
    parser.add_argument("--sha", default="")
    parser.add_argument("--verdict", default="")
    args = parser.parse_args()
    try:
        result: Any
        if args.action == "list":
            result = [
                handle(p, "status")
                for p in sorted(HOME.glob("[BC]2-?-*"))
                if (p / "job.json").is_file() and not p.is_symlink()
            ]
        elif args.action == "compare":
            result = compare([resolve(HOME, k) for k in args.ids])
        elif args.action == "new" or (args.action == "start" and not args.ids):
            require(not args.ids, "no indicar ID al preparar")
            require(args.engine != "claude" or args.action == "new", "preparar primero con new")
            root = prepare(
                HOME,
                args.mode,
                args.pair,
                args.engine,
                "correction" if args.control else "straight",
            )
            result = handle(root, "status" if args.action == "new" else "start")
        else:
            require(len(args.ids) == 1, "indicar un ID")
            root = resolve(HOME, args.ids[0])
            if args.action == "metrics":
                result = metrics(root)
            else:
                reason, decision = args.reason, ""
                if args.action == "decide":
                    verdict = json.loads(args.verdict)
                    require(isinstance(verdict, dict), "dictamen JSON requerido")
                    reason, decision = verdict.get("reason", ""), verdict.get("verdict", "")
                result = handle(
                    root,
                    "summary" if args.action == "brief" else args.action,
                    reason,
                    args.sha,
                    decision,
                    args.live,
                )
                if args.action == "brief":
                    print(brief(result))
                    return
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
