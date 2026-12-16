"""Coordinator-only, local E4 verification. No publication or task completion."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
from typing import Any, TYPE_CHECKING
from uuid import uuid4

from fastapi import HTTPException, Request
from pydantic import Field

from agent_bus.core import continuity
from agent_bus.core.exclusive import Lookup, Mandate, _actor
from agent_bus.security import Principal
from agent_bus.worker.gatekeeper import ReviewRequest, is_test_path
from agent_bus.worker.integrator import BranchIntegrator, _blocking_target_status

if TYPE_CHECKING:
    from agent_bus.core.bus import MessageBus

Data = dict[str, Any]
SHA = r"^([0-9a-f]{40}|[0-9a-f]{64})$"
COMMAND = [sys.executable, "-I", "-B", "-m", "unittest", "discover"]


class Binding(Mandate):
    candidate: str = Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_./-]{0,127}$")
    target: str = Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_./-]{0,127}$")


class Check(Lookup):
    revision: str
    resolution_id: str
    sha: str = Field(pattern=SHA)
    base: str = Field(pattern=SHA)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _audit(c: sqlite3.Connection, actor: Principal, g: str, action: str, data: Data) -> None:
    c.execute(
        "INSERT INTO audit_log(action,task_id,actor_agent_id,actor_session_id,evidence,created_at) VALUES(?,?,?,?,?,?)",
        ("verification_" + action, g, actor.agent_id, actor.session_id, json.dumps(data), _now()),
    )


def _context(c: sqlite3.Connection, g: str) -> Data | None:
    row = c.execute(
        """
        SELECT b.*, e.revision,e.sha,e.implementer,e.reviewer,d.receipt,
          (SELECT count(*) FROM runtime_attempts WHERE task_id=b.implementation
           AND state='completed' AND candidate_sha IS NOT NULL) AS round,
          t.acceptance_criteria, i.acceptance_criteria AS criteria
        FROM exclusive_git b JOIN exclusive_current e USING(review,implementation)
        JOIN tasks t ON t.task_id=b.integration JOIN tasks i ON i.task_id=b.implementation
        JOIN instructions o ON o.instruction_id=b.objective AND o.coordinator_agent_id=b.coordinator
        JOIN work_assignments a ON a.instruction_id=b.objective AND a.task_id=i.task_id
          AND a.role='implement' AND a.agent_id=e.implementer
        JOIN work_assignments r ON r.instruction_id=b.objective AND r.task_id=b.review
          AND r.role='review' AND r.agent_id=e.reviewer AND r.covers=e.independent_from
        JOIN exclusive_decisions d ON d.revision=e.revision AND d.review=e.review
        JOIN sessions s ON s.session_id=json_extract(d.receipt,'$.session')
          AND s.agent_id=e.reviewer AND s.revoked=0
        JOIN audit_log l ON l.action='exclusive_verdict' AND l.task_id=b.review
          AND l.actor_session_id=s.session_id AND l.actor_agent_id=e.reviewer
          AND json_extract(l.evidence,'$.resolution_id')=json_extract(d.receipt,'$.resolution_id')
        WHERE b.integration=? AND e.issued_at=b.mandate_at AND e.issuer=b.issuer
          AND e.verdict='approve' AND e.review_status='done' AND e.implementation_status='in_review'
          AND e.reviewer!=e.implementer AND e.external_ref='mcp:'||e.implementer
          AND e.revision GLOB 'handoff-*' AND e.independent_from=json_array(i.task_id)
          AND t.depends_on=json_array(b.review) AND t.owner=b.coordinator AND t.status='blocked'
    """,
        (g,),
    ).fetchone()
    if not row:
        return None
    data = dict(row)
    receipt = json.loads(data.pop("receipt"))
    expected = {
        k: data[k] for k in ("review", "implementation", "revision", "sha", "issuer", "implementer")
    }
    expected.update(author=data["reviewer"], mandate="exclusive-v1", verdict="approve")
    if any(receipt.get(k) != v for k, v in expected.items()):
        return None
    policies = [
        dict(p)
        for p in c.execute(
            "SELECT * FROM evidence_policies WHERE task_id IN (?,?,?) ORDER BY task_id",
            (g, data["implementation"], data["review"]),
        )
    ]
    distinct = any(p["require_distinct_provider"] for p in policies)
    if distinct != receipt["distinct_provider"]:
        return None
    if distinct:

        def providers(agent: str) -> set[str]:
            return {
                p[0]
                for p in c.execute(
                    "SELECT provider FROM sessions WHERE agent_id=? AND provider IS NOT NULL",
                    (agent,),
                )
            }

        a, b = providers(data["implementer"]), providers(data["reviewer"])
        if not a or not b or a & b:
            return None
    return dict(
        data, resolution_id=receipt["resolution_id"], mandate=receipt["mandate"], policies=policies
    )


def review_gap(c: sqlite3.Connection, g: str, impl: str, sha: str) -> tuple[bool, str | None]:
    if not c.execute(
        "SELECT 1 FROM exclusive_mandates WHERE implementation=? UNION ALL SELECT 1 FROM exclusive_git WHERE integration=? OR implementation=?",
        (impl, g, impl),
    ).fetchone():
        return False, None
    data = _context(c, g)
    if not data or data["implementation"] != impl or data["sha"] != sha:
        return True, "exclusive approval or binding is missing"
    return True, None


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        [
            "git",
            "-c",
            "core.hooksPath=" + os.devnull,
            "-c",
            "user.name=Verifier",
            "-c",
            "user.email=verify@example.invalid",
            *args,
        ],
        cwd=root,
        env={
            "PATH": os.environ["PATH"],
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_NO_REPLACE_OBJECTS": "1",
        },
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    ).stdout.rstrip("\n")


def _snapshot(data: Data) -> list[str] | None:
    root = Path(data["repo"])
    try:
        for branch in (data["candidate"], data["target"]):
            _git(root, "check-ref-format", "refs/heads/" + branch)
        for marker in (
            "MERGE_HEAD",
            "CHERRY_PICK_HEAD",
            "REVERT_HEAD",
            "rebase-merge",
            "rebase-apply",
        ):
            if (root / _git(root, "rev-parse", "--git-path", marker)).exists():
                return None
        if (
            _git(root, "rev-parse", "--show-toplevel") != str(root)
            or _git(root, "symbolic-ref", "HEAD") != "refs/heads/" + data["target"]
            or _git(root, "rev-parse", "HEAD") != data["base"]
            or _git(root, "rev-parse", "--verify", "refs/heads/" + data["candidate"]) != data["sha"]
            or _blocking_target_status(_git(root, "status", "--porcelain"))
            or _git(root, "merge-base", data["base"], data["sha"]) == data["sha"]
        ):
            return None
        return _git(root, "diff", "--name-only", "-z", data["base"] + "..." + data["sha"]).split(
            "\0"
        )[:-1]
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None


def _test(root: Path) -> Data:
    proc = subprocess.run(
        COMMAND,
        cwd=root,
        env={"PATH": os.defpath, "HOME": str(root.parent)},
        capture_output=True,
        timeout=60,
    )
    output = proc.stderr.decode(errors="replace")
    count = re.search(r"^Ran (\d+) tests? in ", output, re.M)
    status = "environment_error"
    if count and not int(count[1]):
        status = "insufficient"
    elif count and proc.returncode == 0:
        status = "insufficient" if "skipped=" in output else "passed"
    elif count and "FAIL:" in output and "ERROR:" not in output:
        status = "candidate_failure"
    return dict(
        status=status,
        exit=proc.returncode,
        tests=int(count[1]) if count else None,
        stderr_sha256=hashlib.sha256(proc.stderr).hexdigest(),
    )


def _compose(data: Data, suite: Callable[[Path], Data] | None = None) -> Data:
    run_tests = suite or _test
    result: Data = dict(
        status="environment_error",
        published_sha=None,
        command=COMMAND if suite is None else None,
        python=platform.python_version(),
        platform=platform.system(),
        isolation="temporary clone",
    )
    try:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "check"
            base, sha = data["base"], data["sha"]
            _git(Path(temp), "clone", "--no-local", "--no-checkout", "--", data["repo"], str(root))
            _git(root, "remote", "remove", "origin")
            _git(root, "checkout", "--detach", base)
            try:
                _git(root, "merge", "--no-ff", "--no-commit", sha)
            except subprocess.CalledProcessError:
                if _git(root, "ls-files", "-u"):
                    return dict(result, status="conflict", reason="unmerged paths")
                raise
            tree = _git(root, "write-tree")
            result.update(
                tree=tree,
                integration_sha=None,
                git=_git(root, "--version"),
                compose=["git", "merge", "--no-ff", "--no-commit", sha],
            )
            diff = _git(root, "diff", "--no-ext-diff", base, tree)
            paths = _git(
                root, "diff", "--no-renames", "--name-only", "-z", "--diff-filter=MDT", base, tree
            ).split("\0")
            changed = [p for p in paths if is_test_path(p)]
            if not diff or any(p["strict"] for p in data["policies"]):
                return dict(
                    result,
                    status="insufficient",
                    reason="empty diff or strict artifact policy requires separate proof",
                )
            result["suite"] = run_tests(root)
            if suite is not None:
                result["command"] = result["suite"]["command"]
            status = result["suite"]["status"]
            if _git(root, "write-tree") != tree or _git(root, "diff", "--name-only"):
                return dict(result, status="insufficient", reason="tests mutated tracked files")
            if changed and status == "passed":
                _git(root, "--literal-pathspecs", "restore", "--source=" + base, "--", *changed)
                result["original"] = run_tests(root)
                status = result["original"]["status"]
            if status != "passed":
                return dict(
                    result,
                    status=status,
                    reason="unittest failure, error or incomplete discovery"
                    if suite is None
                    else "isolated suite failed or incomplete",
                )
            gate = BranchIntegrator(root).gatekeeper.evaluate(
                ReviewRequest(
                    task_id=data["integration"],
                    sha=sha,
                    diff=diff,
                    changed_tests=changed,
                    acceptance_criteria=json.loads(data["criteria"])
                    + json.loads(data["acceptance_criteria"]),
                )
            )
            ok = gate.verdict.value == "approve" and gate.sha == sha
            return dict(
                result,
                status="passed" if ok else "insufficient",
                gate=gate.verdict.value,
                reason=gate.reason,
            )
    except (OSError, subprocess.SubprocessError, UnicodeError) as exc:
        return dict(result, reason=type(exc).__name__)


def _digest(context: Data, result: Data) -> str:
    return hashlib.sha256(json.dumps([context, result], sort_keys=True).encode()).hexdigest()


def setup_verification(bus: MessageBus) -> None:
    def authorize(c: sqlite3.Connection, request: Request) -> Principal:
        actor = _actor(c, request)
        if not actor.is_admin:
            raise HTTPException(403, "Administrative coordinator required")
        if bus.db.e4_protected:
            continuity.verify(c, bus.db.e4_checkpoint)
        return actor

    def enabled() -> str:
        if not bus.project_root or os.getenv("AGENT_BUS_E4_VERIFY_ROOT") != str(bus.project_root):
            raise HTTPException(403, "Operator must enable this trusted project")
        return str(bus.project_root)

    @bus.app.post("/verification/{review}/bind")
    async def bind(review: str, body: Binding, request: Request) -> Data:
        def register(c: sqlite3.Connection) -> Data:
            actor = authorize(c, request)
            row = c.execute(
                """SELECT o.instruction_id,e.issued_at,e.issuer FROM exclusive_current e
                JOIN work_assignments i ON i.task_id=e.implementation
                JOIN work_assignments r ON r.task_id=e.review AND r.instruction_id=i.instruction_id
                JOIN instructions o ON o.instruction_id=i.instruction_id
                WHERE e.review=? AND e.implementation=? AND o.coordinator_agent_id=?
                AND e.implementation_status IN ('in_review','in_progress')""",
                (review, body.implementation, actor.agent_id),
            ).fetchone()
            if not row or body.candidate == body.target:
                raise HTTPException(409, "Invalid pair, branches or coordinator")
            values = (
                review,
                body.implementation,
                row[0],
                actor.agent_id,
                enabled(),
                body.candidate,
                body.target,
                row[1],
                row[2],
            )
            prior = c.execute("SELECT * FROM exclusive_git WHERE review=?", (review,)).fetchone()
            if prior:
                if tuple(prior)[1:] != values:
                    raise HTTPException(409, "Binding already exists")
                return dict(prior)
            g = "e4-verify-" + uuid4().hex
            c.execute("INSERT INTO exclusive_git VALUES(?,?,?,?,?,?,?,?,?,?)", (g, *values))
            c.execute(
                """INSERT INTO tasks(task_id,title,owner,status,depends_on,created_at,updated_at,blocked_reason)
                VALUES(?,'E4 verification',?,'blocked',?,?,?,'Verification only')""",
                (g, actor.agent_id, json.dumps([review]), _now(), _now()),
            )
            _audit(c, actor, g, "bind", dict(review=review, objective=row[0]))
            return dict(
                c.execute("SELECT * FROM exclusive_git WHERE integration=?", (g,)).fetchone()
            )

        return await bus.db.transaction(register)

    async def operate(g: str, body: Lookup, request: Request) -> Data:
        key = body.operation_key

        def access(c: sqlite3.Connection) -> Principal:
            actor = authorize(c, request)
            if not c.execute(
                """SELECT 1 FROM exclusive_git b JOIN instructions o ON o.instruction_id=b.objective
                WHERE b.integration=? AND b.coordinator=? AND o.coordinator_agent_id=b.coordinator""",
                (g, actor.agent_id),
            ).fetchone():
                raise HTTPException(403, "Not the coordinator")
            return actor

        def load(c: sqlite3.Connection) -> tuple[Data, bool]:
            actor = access(c)
            saved = c.execute(
                "SELECT * FROM exclusive_checks WHERE operation_key=?", (key,)
            ).fetchone()
            if saved:
                if saved["integration"] != g or (
                    isinstance(body, Check) and saved["intent"] != body.model_dump_json()
                ):
                    raise HTTPException(409, "Operation content changed")
                return json.loads(saved["context"]), True
            if not isinstance(body, Check):
                raise HTTPException(404, "No recorded operation")
            data = _context(c, g)
            if (
                not data
                or data["repo"] != enabled()
                or any(data[k] != getattr(body, k) for k in ("sha", "resolution_id", "revision"))
            ):
                raise HTTPException(409, "Binding or resolution not current")
            return dict(data, base=body.base, author=actor.agent_id, operation_key=key), False

        data, replay = await bus.db.transaction(load, write=False)

        def valid(c: sqlite3.Connection, files: list[str] | None) -> bool:
            current = _context(c, g)
            if (
                files is None
                or not current
                or data["repo"] != str(bus.project_root)
                or os.getenv("AGENT_BUS_E4_VERIFY_ROOT") != data["repo"]
                or any(data[k] != v for k, v in current.items())
            ):
                return False
            paths = {str(Path(data["repo"]) / p) for p in files}
            return not any(
                row[0] in paths
                for row in c.execute(
                    "SELECT file_path FROM locks WHERE locked_by!=? AND (expires_at IS NULL OR expires_at>?)",
                    (data["implementer"], time.time()),
                )
            )

        if not replay:
            files = await asyncio.to_thread(_snapshot, data)

            def reserve(c: sqlite3.Connection) -> bool:
                actor = access(c)
                if not valid(c, files):
                    raise HTTPException(409, "Stale Git snapshot, lease or approval")
                if not c.execute(
                    "INSERT OR IGNORE INTO exclusive_checks VALUES(?,?,?,?,NULL)",
                    (key, g, body.model_dump_json(), json.dumps(data)),
                ).rowcount:
                    return False
                _audit(
                    c,
                    actor,
                    g,
                    "start",
                    dict(operation_key=key, resolution_id=data["resolution_id"]),
                )
                return True

            if not await bus.db.transaction(reserve):
                data, replay = await bus.db.transaction(load, write=False)
        # Installed by the local coordinator only. A request cannot select a command.
        suite = getattr(bus.app.state, "isolated_suite", None)
        report = None
        if not replay:
            report = (
                await asyncio.to_thread(_compose, data, suite)
                if suite
                else await asyncio.to_thread(_compose, data)
            )
        after = await asyncio.to_thread(_snapshot, data)

        def finish(c: sqlite3.Connection) -> Data:
            actor = access(c)
            current = valid(c, after)
            result: Data | None
            if report is not None:
                result = dict(report, completed_at=_now(), conditions_held=current)
                if not current:
                    result.update(status="changed", technical_status=report["status"])
                if not c.execute(
                    "UPDATE exclusive_checks SET result=? WHERE operation_key=? AND result IS NULL",
                    (json.dumps(result), key),
                ).rowcount:
                    raise HTTPException(409, "Reservation lost")
                action = "finish"
            else:
                stored = c.execute(
                    "SELECT result FROM exclusive_checks WHERE operation_key=? AND integration=?",
                    (key, g),
                ).fetchone()
                if not stored:
                    raise HTTPException(409, "Reservation lost")
                result = json.loads(stored[0]) if stored[0] else None
                if (
                    result
                    and not c.execute(
                        "SELECT 1 FROM audit_log WHERE task_id=? AND action='verification_finish' "
                        "AND json_extract(evidence,'$.digest')=?",
                        (g, _digest(data, result)),
                    ).fetchone()
                ):
                    raise HTTPException(409, "Evidence differs from audit")
                action = "replay" if isinstance(body, Check) else "lookup"
            _audit(
                c,
                actor,
                g,
                action,
                dict(
                    operation_key=key,
                    status=result["status"] if result else "pending",
                    digest=_digest(data, result) if result else None,
                ),
            )
            return dict(
                context=data,
                result=result,
                replayed=replay,
                current=bool(current and result and result["conditions_held"]),
                publication_authorized=False,
            )

        return await bus.db.transaction(finish)

    @bus.app.post("/verification/{g}/prepare")
    async def prepare(g: str, body: Check, request: Request) -> Data:
        return await operate(g, body, request)

    @bus.app.post("/verification/{g}/lookup")
    async def lookup(g: str, body: Lookup, request: Request) -> Data:
        return await operate(g, body, request)
