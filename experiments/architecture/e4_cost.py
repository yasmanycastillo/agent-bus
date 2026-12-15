"""Disposable microbenchmark. Never alters the product checkpoint format."""

import asyncio
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
from statistics import median
import tempfile
from time import perf_counter_ns
from typing import Callable

from agent_bus.core import continuity
from e4_load import template


def micros(fn: Callable[[], object]) -> float:
    start = perf_counter_ns()
    fn()
    return (perf_counter_ns() - start) / 1000


async def measure(root: Path, n: int) -> None:
    db = root / "project.db"
    checkpoint = root / "independent" / "required"
    checkpoint.parent.mkdir()
    await template(db, n)
    continuity.administer(db, checkpoint, "enroll")
    samples = []
    with closing(sqlite3.connect(db)) as c:
        previous = continuity.fingerprint(c)
        last = c.execute(
            "SELECT receipt FROM exclusive_decisions ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
        leaf = (last[0] if last else "").encode()
        for _ in range(25):
            start = perf_counter_ns()
            wait = micros(lambda: c.execute("BEGIN IMMEDIATE"))
            read = micros(
                lambda: c.execute(
                    "SELECT verdict FROM exclusive_current WHERE review='r0'"
                ).fetchone()
            )
            fp = micros(lambda: continuity.fingerprint(c))
            record = json.loads(checkpoint.read_text())
            sync = micros(lambda: continuity._save(checkpoint, record))
            c.commit()
            total = (perf_counter_ns() - start) / 1000
            incremental = micros(lambda: hashlib.sha256(bytes.fromhex(previous) + leaf).hexdigest())
            protected = micros(lambda: continuity.verify(c, checkpoint))
            samples.append((wait, read, fp, sync, total, incremental, protected))
        # Each mutation is outside v1's projection. Returning to the old snapshot is indistinguishable.
        outside: list[str] = []
        for sql in [
            "UPDATE sessions SET role='admin'",
            "UPDATE sessions SET revoked=1",
            "UPDATE tasks SET owner='new' WHERE task_id='i0'",
            "handoff",
        ]:
            c.execute("BEGIN IMMEDIATE")
            if sql == "handoff":
                c.execute("UPDATE tasks SET status='in_review' WHERE task_id='i0'")
                c.execute(
                    """INSERT INTO runtime_attempts(attempt_id,task_id,idempotency_key,state,external_ref,updated_at,candidate_sha)
                             VALUES('handoff-more','i0','more','completed','mcp:dev','1',?)""",
                    ("b" * 40,),
                )
            else:
                assert c.execute(sql).rowcount
            continuity.verify(c, checkpoint)
            c.rollback()
            continuity.verify(c, checkpoint)
            outside.append(["role", "revocation", "owner", "handoff"][len(outside)])
        if n:
            with c:
                c.execute("UPDATE exclusive_decisions SET content='{}' WHERE rowid=1")
                try:
                    continuity.verify(c, checkpoint)
                except continuity.Discontinuity:
                    c.rollback()
                else:
                    raise AssertionError("full scan missed corruption")
            # Both files can agree on an older history after a simultaneous restore.
            old = checkpoint.read_bytes()
            c.execute("BEGIN IMMEDIATE")
            c.execute("UPDATE exclusive_decisions SET content='{}' WHERE rowid=1")
            continuity.advance(c, checkpoint)
            c.rollback()
            try:
                continuity.verify(c, checkpoint)
            except continuity.Discontinuity:
                pass
            else:
                raise AssertionError("advanced fence missed")
            checkpoint.write_bytes(old)
            continuity.verify(c, checkpoint)
        keys = "begin read fingerprint replace_fsync transaction incremental_hash verify".split()
        print(
            json.dumps(
                dict(
                    history=n,
                    repeats=len(samples),
                    median_us=dict(zip(keys, [round(median(col), 2) for col in zip(*samples)])),
                    uncovered=outside,
                )
            )
        )


async def main() -> None:
    for history in (0, 32, 128):
        with tempfile.TemporaryDirectory() as root:
            await measure(Path(root), history)


if __name__ == "__main__":
    asyncio.run(main())
