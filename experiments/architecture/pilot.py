"""Local, synthetic A/B/C rehearsal and guided operator log. Run only on disposable inputs."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tempfile
import time
from typing import Any

import httpx

from agent_bus.core.bus import MessageBus
from agent_bus.core.inbox import InboxManager
from agent_bus.core.registry import AgentRegistry
from agent_bus.reputation.database import Database

Data = dict[str, Any]
EVAL = Path(__file__).with_name("pilot_eval.py").resolve()
PHASES = "setup coding review coordination correction recovery acceptance".split()
START = "def rounded(text):\n    return '0.00' if text == '0' else text\n"
TEST = """import unittest, money
class Check(unittest.TestCase):
    def test_zero(self): self.assertEqual(money.rounded('0'),'0.00')
    def test_money(self): self.assertEqual(money.rounded('1.235'),'1.24')
"""
FIX = """from decimal import Decimal, ROUND_HALF_UP

def rounded(text):
    n = Decimal(text).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return format(abs(n) if not n else n, '.2f')
"""


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        [
            "git",
            "-c",
            "core.hooksPath=" + os.devnull,
            "-c",
            "user.name=pilot",
            "-c",
            "user.email=pilot@example.invalid",
            *args,
        ],
        cwd=root,
        text=True,
        env=dict(
            PATH=os.environ["PATH"],
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_DATE="2026-01-01T00:00:00Z",
            GIT_COMMITTER_DATE="2026-01-01T00:00:00Z",
        ),
    ).strip()


def save(path: Path, data: Data) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def init(root: Path) -> None:
    root.mkdir(mode=0o700)
    for case in ("ordinary", "interrupt"):
        for order, mode in enumerate("ABC", 1):
            folder = root / case / mode
            repo = folder / "target"
            repo.mkdir(parents=True)
            git(repo, "init", "-q", "-b", "main")
            (repo / "money.py").write_text(START)
            (repo / "test_money.py").write_text(TEST)
            git(repo, "add", ".")
            git(repo, "commit", "-qm", "base")
            git(repo, "worktree", "add", "-q", "-b", "topic", str(folder / "dev"))
            save(
                folder / "run.json",
                dict(
                    block=1,
                    case=case,
                    mode=mode,
                    order=order,
                    base=git(repo, "rev-parse", "HEAD"),
                    python=platform.python_version(),
                    git=git(repo, "--version"),
                    profile="base" if mode == "C" else None,
                    evaluator=hashlib.sha256(EVAL.read_bytes()).hexdigest(),
                    cache="fresh checkout, host cache unknown",
                    source="operator",
                    intervals=[],
                    deliveries=[],
                    decisions=[],
                    accepted=None,
                    ai_cost=None,
                    infra_cost=None,
                    other_cost=None,
                    currency=None,
                    price_date=None,
                    price_source=None,
                    assumptions=None,
                    subscription=None,
                    imputed=None,
                    participants=[
                        dict(
                            role=role,
                            provider=None,
                            model=None,
                            version=None,
                            calls=None,
                            input=None,
                            output=None,
                            cached=None,
                            cost=None,
                        )
                        for role in (["assistant"] if mode == "A" else ["producer", "reviewer"])
                    ],
                    transfers=None,
                    interventions=None,
                    clarifications=None,
                    blocks=None,
                    escalations=None,
                    repeated_work=None,
                    wait_s=None,
                    automatic_s=None,
                    critical_path=None,
                    setup_s=None,
                    bus_cost=None,
                    critical_defects=None,
                    recovery_s=None,
                    recovery_tokens=None,
                    lost=None,
                    missed_constraints=None,
                    human_reconstruction=None,
                ),
            )
    assert len({json.loads(p.read_text())["base"] for p in root.glob("*/*/run.json")}) == 1


async def coordinate(folder: Path, d: Data, action: str) -> None:
    repo = folder / "target"
    os.environ.update(AGENT_BUS_ALLOW_UNSIGNED="0", AGENT_BUS_E4_VERIFY_ROOT=str(repo))
    os.environ.pop("AGENT_BUS_E4_WITNESS", None)
    db = Database(str(folder / "lab.db"), project_id="pilot")
    await db.initialize()
    try:
        bus = MessageBus(
            db, AgentRegistry(), InboxManager(db), project_id="pilot", project_root=repo
        )
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=bus.app), base_url="http://test"
        ) as client:

            async def post(url: str, payload: Data, who: str = "lead") -> Data:
                session = await bus.sessions.create(who, "admin" if who == "lead" else "agent")
                response = await client.post(
                    url, json=payload, headers={"Authorization": "Bearer " + session["token"]}
                )
                result: Data = response.raise_for_status().json()
                return result

            if action == "start":
                objective = await post(
                    "/instructions",
                    dict(
                        instruction=d.get("objective", "Synthetic decimal rounding"),
                        confirmed=True,
                        agents=[
                            dict(agent_id=a, provider=d.get("roster", {}).get(a, "codex"))
                            for a in ("dev", "bob")
                        ],
                    ),
                )
                url = "/instructions/" + objective["instruction_id"] + "/assignments"
                i = (await post(url, dict(assignee="dev", role="implement", title="Round")))[
                    "task_id"
                ]
                r = (
                    await post(url, dict(assignee="bob", role="review", title="Check", reviews=[i]))
                )["task_id"]
                await post(f"/exclusive/{r}/mandate", dict(implementation=i))
                g = await post(
                    f"/verification/{r}/bind",
                    dict(implementation=i, candidate="topic", target="main"),
                )
                d.update(i=i, r=r, g=g["integration"])
                if "contract" in d:
                    # The assignment and bind APIs lack criteria fields. Seed only this disposable fixture.
                    await db.conn.executemany(
                        "UPDATE tasks SET acceptance_criteria=? WHERE task_id=?",
                        [(json.dumps(d["contract"]), task) for task in (i, r, d["g"])],
                    )
                    await db.conn.commit()
                    d["instruction_id"] = objective["instruction_id"]
            elif action == "lookup":
                d["observed"] = await post(
                    "/verification/" + d["g"] + "/lookup", dict(operation_key="check")
                )
            elif action == "deliver":
                await post(
                    "/coordination/handoff",
                    dict(
                        task_id=d["i"],
                        operation_key="submit" + str(len(d["deliveries"])),
                        to_agent="bob",
                        candidate_sha=d["deliveries"][-1],
                        summary="Synthetic delivery",
                    ),
                    "dev",
                )
            elif action in ("approve", "reject"):
                session = await bus.sessions.create("bob")
                url = "/exclusive/" + d["r"]
                state = (
                    (await client.get(url, headers={"Authorization": "Bearer " + session["token"]}))
                    .raise_for_status()
                    .json()
                )
                assert state["sha"] == d["deliveries"][-1]
                receipt = (
                    await post(
                        url + "/verdict",
                        dict(
                            implementation=d["i"],
                            revision=state["revision"],
                            sha=state["sha"],
                            operation_key="judge" + str(len(d["deliveries"])),
                            author="bob",
                            reason=d["reviews"][-1]["reason"] if "reviews" in d else "Pilot review",
                            verdict="approve" if action == "approve" else "changes_requested",
                        ),
                        "bob",
                    )
                )["receipt"]
                if "reviews" in d:
                    d["reviews"][-1]["receipt"] = {
                        k: receipt[k]
                        for k in (
                            "resolution_id",
                            "implementation",
                            "review",
                            "revision",
                            "sha",
                            "verdict",
                            "author",
                            "reason",
                        )
                    }
                if action == "approve":
                    check = {k: receipt[k] for k in ("revision", "resolution_id", "sha")}
                    check.update(base=d["base"], operation_key="check")
                    url = "/verification/" + d["g"]
                    result = await post(url + "/prepare", check)
                    recovered = await post(url + "/lookup", dict(operation_key="check"))
                    assert result["result"] == recovered["result"] and recovered["current"]
                    if "contract" in d:
                        d["evidence"] = recovered
                    d["verification"] = dict(
                        tree=result["result"].get("tree"),
                        status=result["result"]["status"],
                        resolution=receipt["resolution_id"],
                        published=result["result"]["published_sha"],
                    )
    finally:
        await db.close()


def evaluate(folder: Path, sha: str) -> Data:
    repo = folder / "target"
    with tempfile.TemporaryDirectory() as tmp:
        anonymous = Path(tmp) / "money.py"
        anonymous.write_bytes(subprocess.check_output(["git", "show", sha + ":money.py"], cwd=repo))
        env = {"PATH": os.defpath, "HOME": tmp}
        code = [sys.executable, "-I", "-B"]
        test = subprocess.run(
            [*code, str(EVAL), str(anonymous)], cwd=tmp, capture_output=True, env=env, timeout=10
        )
        result: Data = (
            json.loads(test.stdout)
            if test.returncode == 0
            else dict(quality=False, error="evaluation failed")
        )
        (Path(tmp) / "test_money.py").write_text(TEST)
        original = subprocess.run(
            [*code, "-m", "unittest", "discover"], cwd=tmp, env=env, capture_output=True, timeout=10
        )
        result["original"] = original.returncode == 0
        result["quality"] &= (
            result["original"] and git(repo, "diff", "--name-only", "main", sha) == "money.py"
        )
        return result


def step(folder: Path, action: str, phase: str | None = None) -> Data:
    path = folder / "run.json"
    d: Data = json.loads(path.read_text())
    dev = folder / "dev"
    repo = folder / "target"
    now = time.time()
    if action != "start" and "started" not in d:
        raise ValueError("Start the run first")
    if action == "tick" and not phase:
        raise ValueError("Phase required")
    if "ended" in d:
        raise ValueError("Closed run")
    if action == "start":
        if "started" in d:
            raise ValueError("Already started")
        d["started"] = now
    elif action == "tick":
        if d["intervals"]:
            d["intervals"][-1]["end"] = now
        d["intervals"].append(dict(phase=phase, start=now))
    elif action == "deliver":
        if len(d["deliveries"]) >= 2 or d["decisions"] != ["reject"] * len(d["deliveries"]):
            raise ValueError("Review required or limit reached")
        if git(dev, "status", "--porcelain") or git(dev, "branch", "--show-current") != "topic":
            raise ValueError("Commit on topic first")
        sha = git(dev, "rev-parse", "HEAD")
        d["deliveries"].append(sha)
    elif action in ("approve", "reject"):
        if len(d["deliveries"]) != len(d["decisions"]) + 1:
            raise ValueError("Delivery required")
        d["decisions"].append(action)
    elif action in ("finish", "abandon"):
        d["unchanged"] = (
            git(repo, "rev-parse", "HEAD") == d["base"] == git(repo, "rev-parse", "main")
            and not git(repo, "status", "--porcelain")
            and git(repo, "symbolic-ref", "HEAD") == "refs/heads/main"
        )
        if action == "finish":
            assert (
                d["decisions"][-1] == "approve"
                and d["evaluator"] == hashlib.sha256(EVAL.read_bytes()).hexdigest()
            )
            d["checks"] = [evaluate(folder, s) for s in d["deliveries"]]
            d["quality"] = d["checks"][-1]["quality"] and d["unchanged"]
        else:
            d.update(quality=False, abandoned=True, accepted=False)
        d["ended"] = time.time()
        d["elapsed_s"] = round(d["ended"] - d["started"], 4)
        if d["elapsed_s"] > 1800:
            d.update(quality=False, abandoned=True, accepted=False)
        if d["intervals"]:
            d["intervals"][-1]["end"] = d["ended"]
            d["active_s"] = {
                name: sum(t["end"] - t["start"] for t in d["intervals"] if t["phase"] == name)
                for name in PHASES + ["wait"]
            }
            d["wait_s"] = d["active_s"].pop("wait")
    if d["mode"] == "C" and action in ("start", "deliver", "approve", "reject"):
        asyncio.run(coordinate(folder, d, action))
    save(path, d)
    return d


def simulate(folder: Path) -> None:
    start = time.perf_counter()
    cpu = os.times()
    step(folder, "start")
    setup = time.perf_counter() - start
    dev = folder / "dev"
    for code, decision in [(START.replace("else text", "else '1.24'"), "reject"), (FIX, "approve")]:
        (dev / "money.py").write_text(code)
        git(dev, "commit", "-qam", "simulated submission")
        d = step(folder, "deliver")
        if decision == "reject" and d["case"] == "interrupt":
            resumed = time.perf_counter()
            subprocess.run(
                [sys.executable, __file__, "reject", str(folder)],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            recovery = time.perf_counter() - resumed
        else:
            step(folder, decision)
    d = step(folder, "finish")
    assert d["quality"] and not d["checks"][0]["quality"]
    if d["mode"] == "C":
        assert d["verification"]["status"] == "passed" and d["verification"]["published"] is None
    end = os.times()
    d.update(
        source="simulation",
        setup_s=round(setup, 4),
        automatic_s=d["elapsed_s"],
        cpu_s=round(sum(end[:4]) - sum(cpu[:4]), 4),
        rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        bytes=sum(p.stat().st_size for p in folder.rglob("*") if p.is_file()),
    )
    if d["case"] == "interrupt":
        d["recovery_s"] = round(recovery, 4)
    save(folder / "run.json", d)
    print(json.dumps(d))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "init",
            "simulate",
            "start",
            "tick",
            "deliver",
            "approve",
            "reject",
            "finish",
            "abandon",
        ],
    )
    parser.add_argument("folder", type=Path)
    parser.add_argument("phase", nargs="?", choices=PHASES + ["wait"])
    args = parser.parse_args()
    folder = args.folder.resolve()
    if args.action == "init":
        init(folder)
    elif args.action == "simulate":
        simulate(folder)
    else:
        print(json.dumps(step(folder, args.action, args.phase)))
