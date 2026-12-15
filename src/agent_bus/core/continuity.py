"""Opt-in local E4 continuity fence. Operator commands require a stopped hub."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from uuid import uuid4


class Discontinuity(RuntimeError):
    """The operator must reconcile the store before admitting more work."""


def fingerprint(conn: sqlite3.Connection) -> str:
    # Only facts that must survive later handoffs and mailbox acknowledgements.
    digest = hashlib.sha256()
    for row in conn.execute("""
        SELECT d.operation_key,d.review,d.revision,d.sha,d.verdict,d.content,d.receipt,
               a.actor_agent_id,a.actor_session_id,a.created_at,
               i.to_agent,i.related_task,i.body
        FROM exclusive_decisions d
        LEFT JOIN audit_log a ON a.task_id=d.review AND a.action='exclusive_verdict'
          AND json_extract(a.evidence,'$.resolution_id')=json_extract(d.receipt,'$.resolution_id')
        LEFT JOIN inbox i ON i.message_id=json_extract(d.receipt,'$.message_id')
          AND i.to_agent=json_extract(d.receipt,'$.implementer')
        ORDER BY d.operation_key
    """):
        if not row[7] or (row[4] == "changes_requested" and not row[10]):
            raise Discontinuity("Missing E4 audit or notice")
        digest.update(json.dumps(tuple(row), separators=(",", ":")).encode())
    return digest.hexdigest()


def _record(conn: sqlite3.Connection, held: bool) -> dict[str, object]:
    row = conn.execute(
        "SELECT project_id, pairing FROM project_metadata,exclusive_pairing"
    ).fetchone()
    if not row:
        raise Discontinuity("Missing project or pairing")
    return {
        "format": 1,
        "project": row[0],
        "pairing": row[1],
        "required": fingerprint(conn),
        "held": held,
    }


def _save(path: Path, record: dict[str, object], *, create: bool = False) -> None:
    # A requirement, never an assertion that the main transaction committed.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w") as stream:
        tmp = Path(stream.name)
        try:
            json.dump(record, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
            if create:
                os.link(tmp, path)
            else:
                os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    directory = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def verify(conn: sqlite3.Connection, path: Path | None, *, held: bool = False) -> None:
    if path is None:
        raise Discontinuity("Missing independent checkpoint configuration")
    try:
        if path.is_symlink() or not path.is_file():
            raise Discontinuity("Missing independent checkpoint")
        actual = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise Discontinuity("Unreadable checkpoint") from exc
    if actual != _record(conn, held):
        raise Discontinuity("Held project or mismatched checkpoint")


def advance(conn: sqlite3.Connection, path: Path) -> None:
    try:
        _save(path, _record(conn, False))
    except OSError as exc:
        raise Discontinuity("Cannot persist required checkpoint") from exc


def administer(database: Path, path: Path, action: str) -> None:
    """Only the OS operator with independent custody can enroll or lift a hold."""
    if not path.is_absolute() or path.parent.resolve() == database.resolve().parent:
        raise ValueError("Use an absolute checkpoint in a separate private directory")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=rw", uri=True)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if action == "enroll":
            if conn.execute("SELECT 1 FROM exclusive_pairing").fetchone():
                raise Discontinuity("Cannot replace a pairing")
            conn.execute("INSERT INTO exclusive_pairing VALUES(1,?)", (uuid4().hex,))
            _save(path, _record(conn, False), create=True)
        elif action in ("hold", "resume", "check"):
            verify(conn, path, held=action == "resume")
            if action != "check":
                _save(path, _record(conn, action == "hold"))
        else:
            raise ValueError("Unknown operation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("enroll", "check", "hold", "resume"))
    parser.add_argument("database", type=Path)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    administer(args.database, args.checkpoint, args.action)
    print("E4", args.action, "OK")
