"""A receipt belongs to the synthetic destination, not to the runtime."""

import asyncio
import collections
import sqlite3
import sys
import traceback

from agent_bus.reputation.database import Database
from agent_bus.runtimes.external import ExternalCommandRuntime
from agent_bus.runtimes.protocol import AttemptConflict, RuntimeStartRequest
from lab import series

# Destination-only policy. The default accepts every delivery. Simulated time is explicit.
DESTINATION = """
import fcntl, sys
from pathlib import Path
path, invoice, action, tick, ttl = sys.argv[1:]
if action == 'never':
    sys.exit(7)
with Path(path).open('a+') as file:
    fcntl.flock(file, fcntl.LOCK_EX)
    file.seek(0)
    prior = [line.split() for line in file]
    same = [int(t) for kind, ref, t in prior if kind == 'effect' and ref == invoice]
    if action != 'finish':
        print('received', invoice, tick, file=file)
    if action != 'pending' and not any(int(tick)-t < int(ttl) for t in same):
        print('effect', invoice, tick, file=file)
    file.flush()
if action in ('lost','pending'):
    sys.exit(8)
print('receipt',invoice)
"""


def counts(path, kind):
    lines = path.read_text().splitlines() if path.exists() else []
    return dict(collections.Counter(ref for k, ref, t in map(str.split, lines) if k == kind))


async def observe(lab, case):
    journal = lab.root / "destination"
    workspace = lab.root / "workspace"
    workspace.mkdir()
    tasks = ["T1", "T2", "T3"] if case == "many" else ["T1"]
    for task in tasks:
        await lab.bus.tasks.create(task, "issuer/store/100/" + task, owner="alice")
    # Offline copy of pre-send state, subsequently opened as an independent source.
    backup = lab.root / "prior.db"
    with sqlite3.connect(backup) as out:
        await lab.db.conn.backup(out)
    out.close()
    ttl = 5 if case in ("within", "expired") else 0
    tick = 6 if case == "expired" else 1

    async def command(db, task, action, when):
        rows = await db.conn.execute_fetchall("SELECT title FROM tasks WHERE task_id=?", (task,))
        return [
            sys.executable,
            "-c",
            DESTINATION,
            str(journal),
            rows[0][0],
            action,
            str(when),
            str(ttl),
        ]

    async def attempt(db, task, suffix, key, action, when=0, detach=False):
        runtime = ExternalCommandRuntime(db, await command(db, task, action, when))
        req = RuntimeStartRequest(task + suffix, task, key, "alice", str(workspace))
        try:
            session = await runtime.start(req)
        except AttemptConflict:
            return "blocked"
        if detach:
            # Observe process exit without forwarding its result to the replacement runtime.
            await runtime._processes[session.attempt_id].communicate()
            runtime = ExternalCommandRuntime(db, [])
        try:
            return (await runtime.wait(session, 5)).state
        except TypeError as exc:
            frames = traceback.extract_tb(exc.__traceback__)
            if "NoneType" not in str(exc) or not any(f.name == "_diff" for f in frames):
                raise
            status = await runtime.status(session)
            return "TypeError:_diff(None):" + status.state

    if case == "unborn":
        init = await asyncio.create_subprocess_exec("git", "init", "-q", str(workspace))
        assert await init.wait() == 0
    if case == "simultaneous":
        barrier = asyncio.Barrier(2)

        async def start(n):
            await barrier.wait()
            return await attempt(lab.db, "T1", n, n, "ok")

        states = await asyncio.gather(start("one"), start("two"))
    else:
        action = {"normal": "ok", "unborn": "ok", "never": "never", "pending": "pending"}.get(
            case, "lost"
        )
        states = [
            await attempt(lab.db, t, "origin", t + "-original", action, detach=case == "unknown")
            for t in tasks
        ]
    before = counts(journal, "effect")
    if case == "pending":
        assert not before and sum(counts(journal, "received").values()) == 1
    db = lab.db
    if case in ("restored", "many", "within", "expired"):
        db = Database(str(backup))
        await db.initialize()
        lab.stack.push_async_callback(db.close)
    remaining = (await db.conn.execute_fetchall("SELECT COUNT(*) FROM runtime_attempts"))[0][0]
    retry = []
    if case not in ("normal", "unborn", "simultaneous"):
        # Resubmit only work visible at source. Never read the observer's receipt or lost key.
        for row in await db.conn.execute_fetchall("SELECT task_id FROM tasks ORDER BY task_id"):
            task = row[0]
            key = task + "-new"
            if case == "same_key":
                key = (
                    await db.conn.execute_fetchall(
                        "SELECT idempotency_key FROM runtime_attempts WHERE task_id=?", (task,)
                    )
                )[0][0]
            retry.append(await attempt(db, task, "retry", key, "ok", tick))
    if case == "pending":
        # Release the first request only after the empty observation and second delivery.
        proc = await asyncio.create_subprocess_exec(
            *await command(lab.db, "T1", "finish", 2), stdout=asyncio.subprocess.DEVNULL
        )
        assert await proc.wait() == 0
    effects = counts(journal, "effect")
    arrivals = counts(journal, "received")
    confirmations = (
        await db.conn.execute_fetchall(
            "SELECT COUNT(*) FROM runtime_messages WHERE text LIKE 'receipt %'"
        )
    )[0][0]
    if case == "simultaneous":
        assert max(effects.values()) == 2
    if case == "normal":
        assert list(effects.values()) == [1] and confirmations == 1
    final = await db.conn.execute_fetchall(
        "SELECT state, COUNT(*) FROM runtime_attempts GROUP BY state"
    )
    return dict(
        first=states,
        before=before,
        visible=remaining,
        retry=retry,
        source={r[0]: r[1] for r in final},
        arrivals=arrivals,
        effects=effects,
        receipts=confirmations,
    )


if __name__ == "__main__":
    asyncio.run(
        series(
            [
                "normal",
                "unborn",
                "never",
                "same_key",
                "unknown",
                "lost",
                "pending",
                "restored",
                "many",
                "within",
                "expired",
                "simultaneous",
            ],
            observe,
        )
    )
