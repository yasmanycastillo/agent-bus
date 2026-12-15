"""Review decisions and keyed handoffs are different contracts."""

import asyncio
from types import SimpleNamespace
from unittest.mock import patch

from agent_bus.core.instructions import InstructionLog, assign_work
from lab import series


async def observe(lab, case):
    if case.startswith("key"):
        await lab.task()
        if case == "key_parallel":
            barrier = asyncio.Barrier(2)

            async def send():
                await barrier.wait()
                return await lab.deliver(lab.a, "a" * 40)

            responses = await asyncio.gather(send(), send())
        else:
            first = await lab.deliver(lab.a, "a" * 40)
            client = (await lab.client("alice"))[0] if case == "key_session" else lab.a
            second = await lab.deliver(client, ("b" if case == "key_conflict" else "a") * 40)
            responses = [first, second]
        rows = await lab.db.conn.execute_fetchall(
            "SELECT candidate_sha FROM runtime_attempts WHERE task_id='T1'"
        )
        return dict(
            http=sorted(r.status_code for r in responses),
            attempts=len(rows),
            replay=sum(bool(r.json().get("replayed")) for r in responses),
        )

    log = InstructionLog(lab.db)
    await log.ensure_schema()
    item = await log.submit(
        "operator",
        "Synthetic",
        True,
        [{"agent_id": "alice", "provider": "codex"}, {"agent_id": "bob", "provider": "claude"}],
    )

    async def assign(name, role):
        return (await assign_work(lab.bus, item["instruction_id"], name, role, role))["task_id"]

    review = await assign("bob", "review")
    impl = await assign("alice", "implement")
    author, _ = await lab.client("alice")
    reviewer, session = await lab.client(
        "bob", session=await lab.bus.sessions.create("bob", ttl_seconds=120)
    )

    async def submit(letter):
        return await author.post(
            "/coordination/handoff",
            json={
                "task_id": impl,
                "to_agent": "bob",
                "operation_key": letter,
                "candidate_sha": letter * 40,
                "summary": "Synthetic",
                "validation_commands": ["fixture"],
                "validation_summary": "synthetic",
            },
        )

    (await submit("a")).raise_for_status()
    path = "/tasks/" + review
    body = {"verdict": "approve", "sha": "a" * 40, "reason": "original"}
    # The observer sees persistence, the next client never receives the response.
    (await reviewer.post(path + "/verdict", json=body)).raise_for_status()

    async def history():
        return await lab.db.conn.execute_fetchall(
            "SELECT review_id,sha,verdict,reviewer_agent_id FROM reviews WHERE task_id=? ORDER BY rowid",
            (review,),
        )

    first = await history()
    assert len(first) == 1
    client = reviewer
    old = None
    if case in ("revoked", "new_session", "next", "later", "revised"):
        if case == "revoked":
            await lab.bus.sessions.revoke(session["session_id"])
        else:
            # Only the session store's clock advances. S2 is created at this new time.
            lab.stack.enter_context(
                patch(
                    "agent_bus.security.time",
                    SimpleNamespace(time=lambda: session["expires_at"] + 1),
                )
            )
        old = (await reviewer.get(path + "/reviews")).status_code
        if case != "revoked":
            client, _ = await lab.client("bob")
    if case == "reader":
        client, _ = await lab.client("observer")
    if case == "invalid":
        client, _ = await lab.client("unknown")
        client.headers["Authorization"] = "Bearer synthetic-invalid"
    later = None
    if case in ("later", "revised"):
        later = (
            await client.post(
                path + "/verdict", json={**body, "verdict": "changes_requested", "reason": "later"}
            )
        ).status_code
    before_read = await history()
    read = await client.get(path + "/reviews")
    identified = read.status_code == 200 and any(
        r["review_id"] == first[0][0] and r["reviewer_agent_id"] == "bob" and r["sha"] == "a" * 40
        for r in read.json()
    )
    unchanged = [tuple(r) for r in await history()] == [tuple(r) for r in before_read]
    candidate = None
    if case in ("next", "revised"):
        candidate = (await submit("b")).status_code
        assert candidate == 200, candidate
    before = await history()
    state_before = [(await lab.bus.tasks.get(n)).status.value for n in (review, impl)]
    retry = None
    if case != "normal":
        retry = (await client.post(path + "/verdict", json=body)).status_code
    after = await history()
    audit = await lab.db.conn.execute_fetchall(
        "SELECT COUNT(*) FROM audit_log WHERE task_id=? AND action='gatekeeper_review'", (review,)
    )
    assert all(r[3] == "bob" for r in after)
    assert old in (None, 401)
    state_after = [(await lab.bus.tasks.get(n)).status.value for n in (review, impl)]

    def duplicated(rows):
        keys = [(r[1], r[2], r[3]) for r in rows]
        return len(keys) != len(set(keys))

    assert duplicated(first + first) and not duplicated(first)
    return dict(
        read=read.status_code,
        identified=identified,
        old=old,
        later=later,
        distinct_ids=len(set(r[0] for r in after)),
        audit=audit[0][0],
        read_unchanged=unchanged,
        candidate=candidate,
        retry=retry,
        extra=len(after) - len(before),
        duplicate=duplicated(after),
        trail=[r[1][0] + ":" + r[2] for r in after],
        states=[state_before, state_after],
    )


if __name__ == "__main__":
    asyncio.run(
        series(
            [
                "normal",
                "same",
                "new_session",
                "reader",
                "invalid",
                "revoked",
                "next",
                "later",
                "revised",
                "key_parallel",
                "key_conflict",
                "key_session",
            ],
            observe,
        )
    )
