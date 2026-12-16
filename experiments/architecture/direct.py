"""H25 direct workspaces. Synthetic by default. Never publishes to main."""

from __future__ import annotations

import argparse
import asyncio
from contextlib import asynccontextmanager
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import resource
from typing import Any, AsyncIterator
from unittest.mock import patch

import httpx
import uvicorn
from agent_bus.core import verification
from agent_bus.core.bus import MessageBus
from agent_bus.core.inbox import InboxManager
from agent_bus.core.registry import AgentRegistry
from agent_bus.reputation.database import Database

import direct_worker as worker
import h28
import h31_case
from pilot import coordinate, git, save

Data = dict[str, Any]
CONTRACT = [
    "D1-v1. Implement millis(text) in duration.py. Input: signed finite decimal seconds with up to 10 integer and 6 fractional digits, no spaces or exponents.",
    "D2-v1. Return integer milliseconds rounded to nearest, ties to even, including negative values.",
    "D3-v1. Python 3.12 standard library only. Only duration.py may change. Preserve original tests, target and satisfy independent cases.",
]
ORIGINAL = """import unittest
from duration import millis
class Duration(unittest.TestCase):
    def test_zero(self): self.assertEqual(millis("0"),0)
    def test_fraction(self): self.assertEqual(millis("1.2346"),1235)
"""
# This command is never included in participant workspaces or prompts.
RESERVED = """import sys
sys.path.insert(0,'.')
from duration import millis
for x,y in [('0',0),('0.0005',0),('-0.0015',-2),('0.0025',2),('+2.999501',3000),('-7.2345',-7234),('9999999999.999999',10000000000000),('1.234499',1234)]:
 v=millis(x)
 assert type(v) is int and v==y
print("8/8")
"""


def require(ok: object, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def platform_version(engine: str) -> str:
    if engine == "deterministic":
        return sys.version.split()[0]
    return subprocess.check_output(
        ["claude", "--version"], text=True, env={"PATH": os.environ["PATH"], "HOME": "/nonexistent"}
    ).strip()


def initialize(
    root: Path,
    mode: str,
    engine: str,
    scenario: str,
    brief: str,
    model: str,
    extra: list[str] | None = None,
    protocol: str = "H25",
) -> None:
    pair = {"H31-1": 1, "H31-2": 2}.get(protocol)
    controlled = pair == 1 and mode == "C2" and scenario == "correction"
    require(
        engine != "claude" or scenario == "straight" or controlled,
        "No injected faults in measured runs",
    )
    require(brief.strip() and len(brief) < 1600, "Invalid objective")
    require(pair or protocol in ("H25", "H28"), "unknown protocol")
    extended = protocol == "H28"
    require(not extended or scenario in ("straight", "correction"), "unsupported H28 scenario")
    contract = (h28.CONTRACT if extended else CONTRACT) + (extra or [])
    root.mkdir(mode=0o700)
    repo = root / "target"
    repo.mkdir()
    git(repo, "init", "-qb", "main")
    if pair:
        brief, contract = h31_case.BRIEF, h31_case.contract(pair)
        (repo / "reconcile.py").write_text(h31_case.START)
        (repo / "test_reconcile.py").write_text(h31_case.VISIBLE)
    else:
        (repo / "duration.py").write_text(
            h28.START if extended else "def millis(text):\n    raise NotImplementedError\n"
        )
        (repo / "test_duration.py").write_text(h28.VISIBLE if extended else ORIGINAL)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", protocol + (" reconciliation" if pair else " duration"))
    git(repo, "worktree", "add", "-qb", "topic", str(root / "dev"))
    base = git(repo, "rev-parse", "HEAD")
    d = dict(
        protocol=protocol,
        mode=mode,
        engine=engine,
        scenario=scenario,
        model=model,
        objective=brief + "\n" + "\n".join(contract),
        contract=contract,
        # The registry requires a supported provider. Only engine selects the executable.
        roster={"dev": "claude", "bob": "claude"},
        base=base,
        sha=base,
        state="ready",
        accepted=None,
        round=0,
        remaining=80000 if extended or pair else 20000,
        limit_s=1800,
        rounds=2,
        reports=[],
        seen=[],
        coordination_s=None,
        detection_s=None,
        commands=1,
        engine_version=platform_version(engine),
        manual_code=0,
        manual_sha=0,
        manual_verdict=0,
        exceptions=[],
        retries=0,
        unproductive=0,
        coordination_cost=None,
        marginal_cost=None,
        imputed_cost=None,
        recovery_tokens=None,
        attention_s=None,
        usable_autonomy_s=None,
        terminals=None,
        app_switches=None,
        clarifications=None,
        routine_interventions=None,
    )
    if pair:
        d.update(pair=pair, rules=h31_case.fingerprint(pair), controlled=controlled)
    save(root / "run.json", d)


def stable(root: Path, d: Data) -> None:
    repo = root / "target"
    require(
        git(repo, "rev-parse", "main") == d["base"] == git(repo, "rev-parse", "HEAD")
        and git(repo, "symbolic-ref", "HEAD") == "refs/heads/main"
        and not git(repo, "status", "--porcelain")
        and not git(repo, "remote")
        and git(repo, "rev-parse", "topic") == d["sha"]
        and git(root / "dev", "branch", "--show-current") == "topic"
        and not git(root / "dev", "status", "--porcelain"),
        "Git drift or unexpected remote",
    )


@asynccontextmanager
async def hub(root: Path, d: Data) -> AsyncIterator[tuple[str, dict[str, str]]]:
    if d["mode"] == "B2":
        yield "", {}
        return
    os.environ.update(AGENT_BUS_ALLOW_UNSIGNED="0", AGENT_BUS_E4_VERIFY_ROOT=str(root / "target"))
    os.environ.pop("AGENT_BUS_E4_WITNESS", None)
    db = Database(str(root / "lab.db"), project_id="pilot")
    await db.initialize()
    try:
        bus = MessageBus(
            db, AgentRegistry(), InboxManager(db), project_id="pilot", project_root=root / "target"
        )
        sessions = {
            role: (
                await bus.sessions.create(
                    role, "admin" if role == "lead" else "agent", ttl_seconds=1800
                )
            )["token"]
            for role in ("lead", "dev", "bob")
        }
        if d["scenario"] == "lost-session":
            sessions["bob"] = "invalid"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            url = "http://127.0.0.1:" + str(sock.getsockname()[1])
            server = uvicorn.Server(
                uvicorn.Config(bus.app, lifespan="off", access_log=False, log_level="error")
            )
            task = asyncio.create_task(server.serve(sockets=[sock]))
            try:
                async with asyncio.timeout(5):
                    while not server.started:
                        require(not task.done(), "hub unavailable")
                        await asyncio.sleep(0.01)
                # Same product verifier, with its unittest process confined to a read-only snapshot.
                with patch.object(
                    verification, "COMMAND", worker.box(".") + worker.PYTHON + worker.VISIBLE
                ):
                    yield url, sessions
            finally:
                server.should_exit = True
                await task
    finally:
        await db.close()


def subprocess_role(payload: Data) -> Data:
    env = {"PATH": os.defpath}
    if payload["engine"] == "claude":
        cli = shutil.which("claude")
        require(cli, "Missing Claude CLI")
        env["H25_CLI"] = str(cli)
        env["ROLE_OAUTH"] = os.environ["H25_" + payload["role"].upper() + "_OAUTH"]
    p = subprocess.run(
        [sys.executable, str(Path(worker.__file__).resolve())],
        input=json.dumps(payload),
        env=env,
        text=True,
        capture_output=True,
        timeout=payload["timeout"] + 10,
        check=True,
    )
    result: Data = json.loads(p.stdout)
    return result


async def turn(root: Path, d: Data, role: str, url: str, sessions: dict[str, str]) -> None:
    if "pair" in d:
        free = d["remaining"]
        need = 41000 if role == "dev" else 17000
        d["forecast"] = dict(
            next_role=role,
            minimum=need,
            second_round_at_risk=d["round"] == 1 and role == "bob" and free < 56000,
        )
        require(
            free >= need,
            f"presupuesto preventivo: {role} requiere {need} incluyendo reserva, saldo {free}",
        )
    left = int(d["started"] + d["limit_s"] - time.time())
    require(left > 10 and d["remaining"] > 0, "budget exhausted")
    if role == "dev":
        require(d["round"] < d["rounds"], "round limit")
        d["round"] += 1
    data = {
        k: d[k]
        for k in (
            "protocol",
            "pair",
            "role",
            "mode",
            "engine",
            "model",
            "objective",
            "contract",
            "round",
            "sha",
            "base",
            "seen",
            "scenario",
            "i",
            "r",
            "revision",
            "remaining",
        )
        if k in d
    }
    workspace = root / f"{role}-{d['round']}"
    data.update(
        role=role,
        repo=str(root / "target"),
        workspace=str(workspace),
        timeout=min(left - 10, 240),
        url=url,
        token=sessions.get(role, ""),
        feedback=d.get("feedback", ""),
    )
    if d.get("controlled") and role == "dev" and d["round"] == 1:
        data["engine"] = "deterministic"
    if d["scenario"] == "timeout":
        data["timeout"] = 1
    d.update(phase=role, phase_at=time.time())
    save(root / "run.json", d)
    try:
        outcome = await asyncio.to_thread(subprocess_role, data)
    except Exception:
        if d["engine"] == "claude":
            d["remaining"] = None
        raise
    outcome.update(actor=role, round=d["round"], wall_s=time.time() - d["phase_at"])
    d["reports"].append(outcome)
    if "usage" in outcome:
        d["remaining"] -= outcome["usage"]["tokens"]
    elif d["engine"] == "claude":
        d["remaining"] = None
    if outcome.get("stop") == "no progress":
        d["unproductive"] += 1
    require(not outcome.get("stop"), outcome.get("stop", "unknown"))
    if role == "dev":
        d["seen"].append(outcome["digest"])
        d.update(sha=outcome["sha"], state="submitted")
    else:
        require(
            outcome["sha"] == d["sha"] and outcome["digest"] == d["seen"][-1], "review mismatch"
        )
        d.update(revision=outcome.get("revision"), state="reviewed")
    stable(root, d)
    save(root / "run.json", d)


async def verify(root: Path, d: Data, url: str, sessions: dict[str, str]) -> None:
    d.update(phase="verification", phase_at=time.time())
    save(root / "run.json", d)
    repo = root / "target"
    stable(root, d)
    filename = "reconcile.py" if "pair" in d else "duration.py"
    require(git(repo, "diff", "--name-only", d["base"], d["sha"]) == filename, "scope mismatch")
    tree = git(repo, "rev-parse", d["sha"] + "^{tree}")
    if d["mode"] == "C2":
        verdict = d["reports"][-1]
        request = dict(
            operation_key="check",
            resolution_id=verdict["resolution_id"],
            revision=d["revision"],
            sha=d["sha"],
            base=d["base"],
        )
        async with httpx.AsyncClient(
            base_url=url,
            headers={"Authorization": "Bearer " + sessions["lead"]},
            trust_env=False,
            timeout=100,
        ) as client:
            endpoint = "/verification/" + d["g"]
            first = (
                (await client.post(endpoint + "/prepare", json=request)).raise_for_status().json()
            )
            got = (
                (await client.post(endpoint + "/lookup", json={"operation_key": "check"}))
                .raise_for_status()
                .json()
            )
            d["evidence"] = got
            require(
                got["context"]["resolution_id"] == verdict["resolution_id"]
                and got["context"]["sha"] == d["sha"]
                and got["context"]["round"] == d["round"]
                and json.loads(got["context"]["criteria"]) == d["contract"]
                and json.loads(got["context"]["acceptance_criteria"]) == d["contract"]
                and first["result"] == got["result"]
                and got["current"]
                and got["result"]["status"] == "passed"
                and got["result"]["tree"] == tree
                and not got["publication_authorized"]
                and got["result"]["published_sha"] is None,
                "G not current or not passed",
            )
    review = root / f"bob-{d['round']}"
    require(
        hashlib.sha256((review / filename).read_bytes()).hexdigest() == d["seen"][-1],
        "review snapshot changed",
    )
    program, expected = (h28.RESERVED, "129/129") if d["protocol"] == "H28" else (RESERVED, "8/8")
    if "pair" in d:
        program, expected = h31_case.reserved(d["pair"]), "37/37"
    result = await asyncio.to_thread(worker.isolated, review, ["-c", program])
    d.update(
        tree=tree,
        quality=result.returncode == 0 and result.stdout.strip() == expected,
        unchanged=True,
        finished=time.time(),
    )
    d["independent"] = expected if d["quality"] else "failed"
    stable(root, d)
    require(d["quality"], "independent evaluation failed")
    require(d["finished"] - d["started"] <= d["limit_s"], "deadline exceeded")
    d["state"] = "awaiting_human"
    d["elapsed_s"] = d["finished"] - d["started"]
    d["client_s"] = sum(r["usage"]["elapsed_s"] for r in d["reports"])
    d["phase"] = "human decision"


async def execute(root: Path, d: Data, action: str, sha: str, decision: str, reason: str) -> None:
    if action in ("run", "begin"):
        d["started"] = time.time()
        stable(root, d)
        if action == "run":
            await coordinate(root, d, "start")
    require(time.time() - d["started"] < d["limit_s"], "deadline exceeded")
    async with hub(root, d) as (url, sessions):
        if action == "produce":
            await turn(root, d, "dev", url, sessions)
        elif action == "review":
            require(sha == d["sha"], "incorrect manual SHA")
            d["manual_sha"] += 1
            await turn(root, d, "bob", url, sessions)
        elif action == "decide":
            verdict = d["reports"][-1]
            require(
                decision == verdict["verdict"] and reason == verdict["reason"],
                "manual verdict mismatch",
            )
            d["manual_verdict"] += 1
            if decision == "approve":
                await verify(root, d, url, sessions)
            else:
                require(d["round"] < d["rounds"], "round limit")
                d.update(state="assigned", feedback=reason)
        elif action == "begin":
            d["state"] = "assigned"
        else:
            while True:
                await turn(root, d, "dev", url, sessions)
                await turn(root, d, "bob", url, sessions)
                if d["reports"][-1]["verdict"] == "approve":
                    await verify(root, d, url, sessions)
                    break


def show(d: Data) -> None:
    print(
        json.dumps(
            {
                k: d.get(k)
                for k in (
                    "protocol",
                    "independent",
                    "mode",
                    "engine",
                    "state",
                    "phase",
                    "sha",
                    "round",
                    "remaining",
                    "quality",
                    "elapsed_s",
                    "client_s",
                    "manual_sha",
                    "manual_verdict",
                    "tree",
                    "accepted",
                    "exceptions",
                    "reports",
                    "objective",
                    "manual_code",
                    "secondary_activity",
                    "attention_s",
                    "usable_autonomy_s",
                    "coordination_s",
                    "setup_s",
                    "monitoring_s",
                    "blocked_s",
                    "continuous_s",
                    "potential_s",
                    "operational_autonomy_pct",
                    "decision_s",
                    "routine_interventions",
                    "exceptional_interventions",
                )
            },
            indent=2,
        )
    )


def record_observations(d: Data, observed: Data) -> None:
    durations = {
        "attention_s",
        "usable_autonomy_s",
        "coordination_s",
        "detection_s",
        "monitoring_s",
        "blocked_s",
        "setup_s",
        "decision_s",
    }
    counts = {
        "terminals",
        "app_switches",
        "clarifications",
        "routine_interventions",
        "exceptional_interventions",
        "recovery_tokens",
    }
    costs = {"coordination_cost", "marginal_cost", "imputed_cost"}
    for key, val in observed.items():
        if key == "secondary_activity":
            require(
                d.get("secondary_activity") is None and val in ("completa", "parcial", "ninguna"),
                "invalid or duplicate secondary activity",
            )
            continue
        require(
            key in durations | counts | costs | {"continuous_s"} and d.get(key) is None,
            "unknown or previously recorded field",
        )
        if key == "continuous_s":
            require(
                isinstance(val, list)
                and all(type(v) in (int, float) and math.isfinite(v) and v > 0 for v in val),
                "invalid autonomous periods",
            )
        else:
            require(
                type(val) in (int, float)
                and math.isfinite(val)
                and val >= 0
                and (key not in counts or type(val) is int),
                "invalid observation",
            )
    d.update(observed)
    total = d.get("elapsed_s")
    attention = d.get("attention_s")
    if attention is not None:
        for key in ("coordination_s", "monitoring_s"):
            require((d.get(key) or 0) <= attention, "activity exceeds attention")
    if total is None or total <= 0:
        return
    available = total - (attention or 0)
    periods = d.get("continuous_s")
    usable = d.get("usable_autonomy_s") or 0
    blocked = d.get("blocked_s") or 0
    require(usable <= available and blocked + usable <= total, "overlapping durations")
    if periods is not None:
        require(
            usable <= sum(periods) <= min(available, total - blocked),
            "inconsistent autonomous periods",
        )
    if attention is not None:
        d.update(potential_s=available, operational_autonomy_pct=100 * available / total)


def operate(
    root: Path,
    action: str,
    *,
    sha: str = "",
    decision: str = "",
    reason: str = "",
    live: bool = False,
    managed: bool = False,
) -> None:
    path = root / "run.json"
    start_cpu = sum(os.times()[:4])
    require(path.is_file(), "Initialize the run first")
    with (root / "operator.jsonl").open("a") as stream:
        print(
            json.dumps(
                dict(at=time.time(), command=action, note=reason if action == "note" else None)
            ),
            file=stream,
        )
    if action == "note":
        return
    with (root / "lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            require(action == "status", "already running")
            show(json.loads(path.read_text()) | {"state": "running"})
            return
        d = json.loads(path.read_text())
        if managed:
            require(
                d["protocol"] == f"H31-{d['pair']}"
                and d["rules"] == h31_case.fingerprint(d["pair"])
                and d["contract"] == h31_case.contract(d["pair"]),
                "frozen rules changed",
            )
        else:
            require(d["protocol"] in ("H25", "H28"), "wrong experiment")
        if d.get("pending"):
            if d["engine"] == "claude":
                d["remaining"] = None
            d["exceptions"].append(
                dict(
                    error="abandoned operation; reconcile offline",
                    detected=time.time(),
                    since=d["pending"],
                )
            )
            d.update(state="held", pending=None)
            save(path, d)
        if action == "status":
            show(d)
            return
        if action == "metrics":
            require(d["state"] in ("held", "closed", "awaiting_human"), "not finished")
            observed = json.loads(reason)
            require(isinstance(observed, dict) and observed, "expected observations")
            record_observations(d, observed)
        elif action == "abort":
            require(
                d["state"] in ("assigned", "submitted", "reviewed") and reason.strip(),
                "not between manual steps or no reason",
            )
            d.update(state="held", phase="operator stop")
            d["exceptions"].append(dict(error="operator stop", reason=reason, detected=time.time()))
        elif action in ("accept", "decline"):
            require(
                d["state"] == "awaiting_human" and reason.strip(),
                "explicit decision and reason required",
            )
            if action == "accept":
                stable(root, d)
                if managed:
                    require(
                        d.get("independent") == "37/37"
                        and d["reports"][-1].get("verdict") == "approve"
                        and d["reports"][-1]["sha"] == d["sha"],
                        "missing decision evidence",
                    )
                require(
                    d["quality"]
                    and git(root / "target", "rev-parse", d["sha"] + "^{tree}") == d["tree"],
                    "unverified candidate",
                )
                if d["mode"] == "C2":
                    asyncio.run(coordinate(root, d, "lookup"))
                    require(
                        d["observed"]["current"]
                        and d["observed"]["result"] == d["evidence"]["result"]
                        and d["observed"]["context"] == d["evidence"]["context"],
                        "stale G",
                    )
            d.update(
                state="closed", accepted=action == "accept", human_reason=reason, closed=time.time()
            )
        else:
            allowed = {
                "ready": "run" if d["mode"] == "C2" else "begin",
                "assigned": "produce",
                "submitted": "review",
                "reviewed": "decide",
            }
            require(allowed.get(d["state"]) == action, "not eligible; inspect status")
            if d["engine"] == "claude":
                require(
                    live
                    and os.getenv("H25_DEV_OAUTH")
                    and os.getenv("H25_BOB_OAUTH")
                    and os.environ["H25_DEV_OAUTH"] != os.environ["H25_BOB_OAUTH"],
                    "explicit live flag and separate credentials required",
                )
            require(
                platform_version(d["engine"]) == d["engine_version"], "participant version changed"
            )
            d["pending"] = time.time()
            save(path, d)
            try:
                asyncio.run(execute(root, d, action, sha, decision, reason))
            except Exception as exc:
                d["state"] = "held"
                d["exceptions"].append(
                    dict(
                        error=str(exc) if isinstance(exc, ValueError) else type(exc).__name__,
                        detected=time.time(),
                        since=max(d.get("phase_at", 0), d["pending"]),
                    )
                )
            d["pending"] = None
        if d["state"] == "held" and action != "metrics":
            d["elapsed_s"] = d["exceptions"][-1]["detected"] - d["started"]
        d["commands"] += 1
        d["cpu_s"] = round(d.get("cpu_s", 0) + sum(os.times()[:4]) - start_cpu, 4)
        d["peak_parent_kib"] = max(
            d.get("peak_parent_kib", 0), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        )
        d["bytes"] = sum(
            p.stat().st_size for p in root.rglob("*") if not p.is_symlink() and p.is_file()
        )
        save(path, d)
        show(d)
        require(
            action in ("abort", "metrics") or d["state"] != "held",
            "held; preserve files and inspect status",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "action",
        choices="init run begin produce review decide status note metrics abort accept decline".split(),
    )
    parser.add_argument("--protocol", choices=["H25", "H28"], default="H25")
    parser.add_argument("--mode", choices=["B2", "C2"], default="C2")
    parser.add_argument("--engine", choices=["deterministic", "claude"], default="deterministic")
    parser.add_argument("--model", default="claude-opus-5-5")
    parser.add_argument(
        "--scenario",
        choices=["straight", "correction", "repeat", "lost-session", "timeout"],
        default="straight",
    )
    parser.add_argument(
        "--brief",
        default=None,
    )
    parser.add_argument("--criterion", action="append")
    parser.add_argument("--sha", default="")
    parser.add_argument("--decision", default="")
    parser.add_argument("--reason", default="")
    parser.add_argument("--live", action="store_true")
    a = parser.parse_args()
    try:
        if a.action == "init":
            initialize(
                a.folder.resolve(),
                a.mode,
                a.engine,
                a.scenario,
                a.brief
                if a.brief is not None
                else (
                    h28.BRIEF
                    if a.protocol == "H28"
                    else "Convert signed duration strings to milliseconds. Never publish or change tests."
                ),
                a.model,
                a.criterion,
                a.protocol,
            )
        else:
            operate(
                a.folder.resolve(),
                a.action,
                sha=a.sha,
                decision=a.decision,
                reason=a.reason,
                live=a.live,
            )
    except ValueError as e:
        parser.error(str(e))
