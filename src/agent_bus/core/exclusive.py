"""One assigned review per implementation, one binding judgment per handoff."""

from __future__ import annotations

import json
import sqlite3
import time
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Literal
from uuid import uuid4

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from agent_bus.core import continuity
from agent_bus.core.tasks import REVIEW_WAIT
from agent_bus.security import Principal
from agent_bus.types import Envelope, MessageType

if TYPE_CHECKING:
    from agent_bus.core.bus import MessageBus

# Install after the legacy migrations. Guard shared writes even from older clients.
SCHEMA = """
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS exclusive_pairing(
    singleton INTEGER PRIMARY KEY CHECK(singleton=1), pairing TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS exclusive_attempt_task ON runtime_attempts(task_id)
 WHERE state='completed' AND candidate_sha IS NOT NULL;
CREATE TABLE IF NOT EXISTS exclusive_mandates (
    review TEXT PRIMARY KEY, implementation TEXT UNIQUE NOT NULL,
    issuer TEXT NOT NULL, issued_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS exclusive_decisions (
    operation_key TEXT PRIMARY KEY, review TEXT NOT NULL, revision TEXT UNIQUE NOT NULL,
    sha TEXT NOT NULL, verdict TEXT NOT NULL, content TEXT NOT NULL, receipt TEXT NOT NULL
);
CREATE VIEW IF NOT EXISTS exclusive_missing_notices AS
SELECT review,revision FROM exclusive_decisions d
WHERE d.verdict='changes_requested' AND NOT EXISTS (
 SELECT 1 FROM inbox WHERE message_id=json_extract(d.receipt,'$.message_id')
 AND to_agent=json_extract(d.receipt,'$.implementer'));
CREATE VIEW IF NOT EXISTS exclusive_current AS
SELECT m.*, r.owner AS reviewer, r.status AS review_status, r.independent_from,
       i.owner AS implementer, i.status AS implementation_status,
       a.attempt_id AS revision, a.candidate_sha AS sha, a.external_ref,
       d.verdict
FROM exclusive_mandates m JOIN tasks r ON r.task_id=m.review
JOIN tasks i ON i.task_id=m.implementation
LEFT JOIN runtime_attempts a ON a.rowid=(
    SELECT max(rowid) FROM runtime_attempts WHERE task_id=m.implementation
    AND state='completed' AND candidate_sha IS NOT NULL)
LEFT JOIN exclusive_decisions d ON d.revision=a.attempt_id AND d.sha=a.candidate_sha
    AND d.review=m.review;
CREATE TRIGGER IF NOT EXISTS exclusive_legacy BEFORE INSERT ON reviews
WHEN EXISTS (SELECT 1 FROM exclusive_mandates WHERE NEW.task_id IN (review,implementation)
 OR implementation=json_extract(NEW.evidence,'$.implementation_task_id'))
BEGIN SELECT RAISE(ABORT,'exclusive review required'); END;
CREATE TRIGGER IF NOT EXISTS exclusive_close BEFORE UPDATE OF status ON tasks
WHEN NEW.status='done' AND EXISTS (
 SELECT 1 FROM exclusive_current WHERE NEW.task_id IN (implementation,review)
 AND (verdict IS NOT 'approve' OR implementation_status!='in_review'
      OR (NEW.task_id=implementation AND review_status!='done')))
BEGIN SELECT RAISE(ABORT,'exclusive approval required'); END;
CREATE TRIGGER IF NOT EXISTS exclusive_late BEFORE INSERT ON runtime_attempts
WHEN EXISTS (SELECT 1 FROM exclusive_current WHERE NEW.task_id=implementation
 AND (implementation_status!='in_review' OR NEW.state!='completed'
      OR NEW.candidate_sha IS NULL OR NEW.external_ref IS NOT ('mcp:' || implementer)
      OR NEW.attempt_id NOT GLOB 'handoff-*'))
BEGIN SELECT RAISE(ABORT,'exclusive handoff required'); END;
CREATE TRIGGER IF NOT EXISTS exclusive_frozen BEFORE UPDATE ON runtime_attempts
WHEN EXISTS (SELECT 1 FROM exclusive_mandates WHERE OLD.task_id=implementation)
BEGIN SELECT RAISE(ABORT,'exclusive handoff is immutable'); END;
CREATE TABLE IF NOT EXISTS exclusive_git (
    integration TEXT PRIMARY KEY, review TEXT UNIQUE NOT NULL, implementation TEXT UNIQUE NOT NULL,
    objective TEXT NOT NULL, coordinator TEXT NOT NULL, repo TEXT NOT NULL,
    candidate TEXT NOT NULL, target TEXT NOT NULL, mandate_at TEXT NOT NULL, issuer TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS exclusive_checks (
    operation_key TEXT PRIMARY KEY, integration TEXT NOT NULL, intent TEXT NOT NULL,
    context TEXT NOT NULL, result TEXT
);
CREATE TRIGGER IF NOT EXISTS exclusive_no_publish BEFORE INSERT ON reviews
WHEN EXISTS (SELECT 1 FROM exclusive_git WHERE NEW.task_id=integration)
BEGIN SELECT RAISE(ABORT,'exclusive verification only'); END;
CREATE TRIGGER IF NOT EXISTS exclusive_no_accept BEFORE UPDATE OF status ON tasks
WHEN NEW.status='done' AND EXISTS (
    SELECT 1 FROM exclusive_git WHERE NEW.task_id IN (integration,implementation))
BEGIN SELECT RAISE(ABORT,'exclusive verification only'); END;
COMMIT;
"""


class Mandate(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    implementation: str = Field(min_length=1, max_length=256)


class Lookup(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    operation_key: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._-]+$")


class Judgment(Lookup):
    implementation: str = Field(min_length=1, max_length=256)
    revision: str = Field(min_length=1, max_length=256)
    sha: str = Field(pattern=r"^([0-9a-f]{40}|[0-9a-f]{64})$")
    verdict: Literal["approve", "changes_requested"]
    reason: str = Field(pattern=r"\S", max_length=4096)
    author: str = Field(min_length=1, max_length=128)


def _actor(conn: sqlite3.Connection, request: Request) -> Principal:
    actor: Principal | None = request.state.principal
    if (
        not actor
        or not conn.execute(
            "SELECT 1 FROM sessions WHERE session_id=? AND agent_id=? AND project_id=? AND role=? "
            "AND revoked=0 AND expires_at>?",
            (actor.session_id, actor.agent_id, actor.project_id, actor.role, time.time()),
        ).fetchone()
    ):
        raise HTTPException(401, "Valid session required")
    return actor


def _current(conn: sqlite3.Connection, review: str, actor: Principal) -> sqlite3.Row:
    row: sqlite3.Row | None = conn.execute(
        "SELECT * FROM exclusive_current WHERE review=?", (review,)
    ).fetchone()
    if not row or (
        not actor.is_admin
        and (
            actor.agent_id != row["reviewer"]
            or actor.agent_id == row["implementer"]
            or row["external_ref"] == f"mcp:{actor.agent_id}"
        )
    ):
        raise HTTPException(403, "Exclusive review access denied")
    return row


def _resolve(
    bus: MessageBus, conn: sqlite3.Connection, actor: Principal, row: sqlite3.Row, body: Judgment
) -> None:
    review, impl = row["review"], row["implementation"]
    dev = row["implementer"]
    if (
        actor.agent_id != row["reviewer"]
        or actor.agent_id != body.author
        or dev == body.author
        or dev == "free"
    ):
        raise HTTPException(403, "Independent review owner required")
    if (
        body.implementation != impl
        or body.revision != row["revision"]
        or body.sha != row["sha"]
        or row["verdict"]
        or row["implementation_status"] != "in_review"
        or row["review_status"] != "in_progress"
        or row["external_ref"] != f"mcp:{dev}"
        or not body.revision.startswith("handoff-")
        or json.loads(row["independent_from"]) != [impl]
    ):
        raise HTTPException(409, "Review or handoff is no longer eligible")
    policy = conn.execute(
        "SELECT require_distinct_provider FROM evidence_policies WHERE task_id=?", (impl,)
    ).fetchone()
    if policy and policy[0]:

        def providers(agent: str) -> set[str]:
            return {
                p[0]
                for p in conn.execute(
                    "SELECT provider FROM sessions WHERE agent_id=? AND provider IS NOT NULL",
                    (agent,),
                )
            }

        authors, reviewers = providers(dev), providers(body.author)
        if not authors or not reviewers or authors & reviewers:
            raise HTTPException(403, "Distinct providers required")
    now = datetime.now(timezone.utc).isoformat()
    reject = body.verdict == "changes_requested"
    message = (
        Envelope(
            from_agent=body.author,
            to_agent=dev,
            message_type=MessageType.INBOX,
            reply_needed=True,
            related_task=impl,
            body={
                "text": body.reason,
                "sha": body.sha,
                "verdict": body.verdict,
                "revision": body.revision,
            },
        )
        if reject
        else None
    )
    receipt = dict(
        body.model_dump(),
        review=review,
        resolution_id=uuid4().hex,
        session=actor.session_id,
        decided_at=now,
        mandate="exclusive-v1",
        issuer=row["issuer"],
        distinct_provider=bool(policy and policy[0]),
        implementer=dev,
        message_id=message.message_id if message else None,
        obligations=["return_to_owner", "hold_review", "local_inbox"]
        if reject
        else ["close_review"],
    )
    conn.execute(
        "INSERT INTO exclusive_decisions VALUES(?,?,?,?,?,?,?)",
        (
            body.operation_key,
            review,
            body.revision,
            body.sha,
            body.verdict,
            body.model_dump_json(),
            json.dumps(receipt),
        ),
    )
    if message:
        conn.execute(
            "UPDATE tasks SET status='in_progress',updated_at=? WHERE task_id=?", (now, impl)
        )
        conn.execute(
            "UPDATE tasks SET status='blocked',blocked_reason=?,updated_at=? WHERE task_id=?",
            (REVIEW_WAIT, now, review),
        )
        bus.inbox._send(conn, message, [dev], None)
    else:
        conn.execute("UPDATE tasks SET status='done',updated_at=? WHERE task_id=?", (now, review))
    conn.execute(
        "INSERT INTO audit_log(action,task_id,actor_agent_id,actor_session_id,evidence,created_at)"
        " VALUES('exclusive_verdict',?,?,?,?,?)",
        (
            review,
            body.author,
            actor.session_id,
            json.dumps({"resolution_id": receipt["resolution_id"]}),
            now,
        ),
    )


def setup_exclusive_routes(bus: MessageBus) -> None:
    from agent_bus.core.verification import setup_verification

    setup_verification(bus)

    @bus.app.exception_handler(continuity.Discontinuity)
    async def discontinuity(request: Request, exc: continuity.Discontinuity) -> JSONResponse:
        return JSONResponse(
            {"error": "E4 continuity unavailable. Reconcile offline."}, status_code=503
        )

    @bus.app.exception_handler(sqlite3.OperationalError)
    async def busy(request: Request, exc: sqlite3.OperationalError) -> JSONResponse:
        if getattr(exc, "sqlite_errorcode", 0) & 255 not in (
            sqlite3.SQLITE_BUSY,
            sqlite3.SQLITE_LOCKED,
        ):
            raise exc
        return JSONResponse(
            {"error": "Database busy. Retry with the same operation key"},
            status_code=503,
            headers={"Retry-After": "1"},
        )

    @bus.app.exception_handler(sqlite3.IntegrityError)
    async def conflict(request: Request, exc: sqlite3.IntegrityError) -> JSONResponse:
        if not str(exc).startswith("exclusive "):
            raise exc
        return JSONResponse({"error": str(exc)}, status_code=409)

    @bus.app.post("/exclusive/{review}/mandate")
    async def mandate(review: str, body: Mandate, request: Request) -> dict[str, str]:
        def register(conn: sqlite3.Connection) -> dict[str, str]:
            actor = _actor(conn, request)
            if not actor.is_admin:
                raise HTTPException(403, "Administrator required")
            impl = body.implementation
            if not conn.execute(
                "SELECT 1 FROM work_assignments r JOIN work_assignments i USING(instruction_id) "
                "JOIN tasks t ON t.task_id=i.task_id WHERE r.task_id=? AND i.task_id=? "
                "AND r.role='review' AND i.role='implement' AND r.covers=? AND t.status='in_progress' "
                "AND NOT EXISTS (SELECT 1 FROM runtime_attempts WHERE task_id=?) "
                "AND NOT EXISTS (SELECT 1 FROM reviews WHERE task_id IN (?,?) "
                "OR json_extract(evidence,'$.implementation_task_id')=?)",
                (review, impl, json.dumps([impl]), impl, review, impl, impl),
            ).fetchone():
                raise HTTPException(409, "Requires a fresh explicitly paired assignment")
            if not conn.execute(
                "INSERT OR IGNORE INTO exclusive_mandates VALUES(?,?,?,?)",
                (review, impl, actor.agent_id, datetime.now(timezone.utc).isoformat()),
            ).rowcount:
                raise HTTPException(409, "Mandate already assigned")
            return {"review": review, "implementation": impl}

        return await bus.db.transaction(register)

    @bus.app.get("/exclusive/{review}")
    async def current(review: str, request: Request) -> dict[str, Any]:
        def read(conn: sqlite3.Connection) -> dict[str, Any]:
            return dict(_current(conn, review, _actor(conn, request)))

        return await bus.db.transaction(read, write=False)

    async def operation(review: str, body: Lookup, request: Request) -> dict[str, Any]:
        def transaction(conn: sqlite3.Connection) -> dict[str, Any]:
            actor = _actor(conn, request)
            row = _current(conn, review, actor)

            def saved() -> sqlite3.Row | None:
                result: sqlite3.Row | None = conn.execute(
                    "SELECT * FROM exclusive_decisions WHERE operation_key=?", (body.operation_key,)
                ).fetchone()
                return result

            decision = saved()
            replayed = bool(decision)
            if decision and decision["review"] != review:
                raise HTTPException(
                    409 if isinstance(body, Judgment) else 404,
                    "No receipt. Reconcile before resubmission",
                )
            if isinstance(body, Judgment):
                if not decision:
                    if bus.db.e4_protected:
                        continuity.verify(conn, bus.db.e4_checkpoint)
                    _resolve(bus, conn, actor, row, body)
                    if bus.db.e4_protected:
                        assert bus.db.e4_checkpoint is not None
                        continuity.advance(conn, bus.db.e4_checkpoint)
                    decision = saved()
                elif decision["content"] != body.model_dump_json():
                    raise HTTPException(409, "Operation content changed")
            if not decision:
                raise HTTPException(404, "No receipt. Reconcile before resubmission")
            receipt = json.loads(decision["receipt"])
            observed = datetime.now(timezone.utc).isoformat()
            if isinstance(body, Judgment) and replayed:
                conn.execute(
                    "INSERT INTO audit_log(action,task_id,actor_agent_id,actor_session_id,evidence,created_at)"
                    " VALUES('exclusive_replay',?,?,?,?,?)",
                    (
                        review,
                        actor.agent_id,
                        actor.session_id,
                        json.dumps({"resolution_id": receipt["resolution_id"]}),
                        observed,
                    ),
                )
            state = dict(_current(conn, review, actor))
            state.update(
                observed_at=observed, source="project SQLite", external_application="unknown"
            )
            state["same_revision"] = state["revision"] == receipt["revision"]
            if receipt["message_id"]:
                delivered = conn.execute(
                    "SELECT archived FROM inbox WHERE message_id=? AND to_agent=?",
                    (receipt["message_id"], receipt["implementer"]),
                ).fetchone()
                state["notice"] = (
                    "uncertain: escalate"
                    if not delivered
                    else "archived"
                    if delivered[0]
                    else "deposited"
                )
            return {
                "receipt": receipt,
                "current": state,
                "actor": actor.agent_id,
                "replayed": replayed,
            }

        return await bus.db.transaction(transaction, write=isinstance(body, Judgment))

    @bus.app.post("/exclusive/{review}/verdict")
    async def verdict(review: str, body: Judgment, request: Request) -> dict[str, Any]:
        return await operation(review, body, request)

    @bus.app.post("/exclusive/{review}/lookup")
    async def lookup(review: str, body: Lookup, request: Request) -> dict[str, Any]:
        return await operation(review, body, request)
