"""Exclusive review over authenticated product routes and disposable SQLite files."""

import asyncio
from contextvars import ContextVar
import json
import sqlite3
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from contextlib import contextmanager

import httpx
import pytest

from agent_bus.core.bus import MessageBus
from agent_bus.core.inbox import InboxManager
from agent_bus.core.registry import AgentRegistry
from agent_bus.reputation.database import Database

SHA = "a" * 40


def auth(session):
    return {"Authorization": "Bearer " + session["token"]}


@pytest.fixture
async def project(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_BUS_ALLOW_UNSIGNED", "0")
    db = Database(str(tmp_path / "bus.db"))
    await db.initialize()
    bus = MessageBus(
        db, AgentRegistry(), InboxManager(db), project_id="demo", project_root=tmp_path
    )
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=bus.app), base_url="http://test"
    ) as client:
        try:
            users = {
                name: await bus.sessions.create(name, "admin" if name == "lead" else "agent")
                for name in ("lead", "dev", "bob", "sam")
            }
            client.headers.update(auth(users["lead"]))
            yield bus, client, users
        finally:
            await db.close()


async def prepare(client, users, *, exclusive=True):
    result = await client.post(
        "/instructions",
        json={
            "instruction": "Odoo ficticio: redondear subtotal de prueba",
            "confirmed": True,
            "agents": [
                {"agent_id": "dev", "provider": "codex"},
                {"agent_id": "bob", "provider": "agy"},
            ],
        },
    )
    url = "/instructions/" + result.raise_for_status().json()["instruction_id"] + "/assignments"
    impl = (
        (await client.post(url, json={"assignee": "dev", "role": "implement", "title": "Subtotal"}))
        .raise_for_status()
        .json()["task_id"]
    )
    review = (
        (
            await client.post(
                url,
                json={"assignee": "bob", "role": "review", "title": "Validar", "reviews": [impl]},
            )
        )
        .raise_for_status()
        .json()["task_id"]
    )
    if exclusive:
        (
            await client.post(f"/exclusive/{review}/mandate", json={"implementation": impl})
        ).raise_for_status()
    await deliver(client, users, impl, "first")
    return review, impl


async def deliver(client, users, impl, key, sha=SHA):
    (
        await client.post(
            "/coordination/handoff",
            headers=auth(users["dev"]),
            json={
                "task_id": impl,
                "operation_key": impl + key,
                "to_agent": "bob",
                "candidate_sha": sha,
                "summary": "Odoo demo: round(subtotal, 2)",
            },
        )
    ).raise_for_status()


async def test_lost_response(project):
    bus, client, users = project
    review, impl = await prepare(client, users)
    url = f"/exclusive/{review}/verdict"
    revision = (await client.get(f"/exclusive/{review}")).json()["revision"]
    payload = {
        "revision": revision,
        "author": "bob",
        "implementation": impl,
        "sha": SHA,
        "verdict": "approve",
        "reason": "Subtotal correcto",
        "operation_key": "lost",
    }
    first = await client.post(url, headers=auth(users["bob"]), json=payload)
    second = await client.post(url, headers=auth(await bus.sessions.create("bob")), json=payload)
    assert first.status_code == second.status_code == 200
    assert first.json()["receipt"] == second.json()["receipt"]


async def intent(client, review, key="initial", verdict="changes_requested"):
    current = (await client.get(f"/exclusive/{review}")).raise_for_status().json()
    return {k: current[k] for k in ("implementation", "revision", "sha")} | {
        "operation_key": key,
        "author": current["reviewer"],
        "verdict": verdict,
        "reason": "Subtotal Odoo demo",
    }


def observe(path, review):
    with sqlite3.connect(path) as db:
        rows = db.execute(
            "SELECT receipt,verdict,revision,sha FROM exclusive_decisions WHERE review=? ORDER BY rowid",
            (review,),
        ).fetchall()
        receipts = [json.loads(r[0]) for r in rows]
        audits = db.execute(
            "SELECT actor_agent_id,actor_session_id,evidence FROM audit_log WHERE action='exclusive_verdict' AND task_id=? ORDER BY audit_id",
            (review,),
        ).fetchall()
        assert [(r["author"], r["session"], r["resolution_id"]) for r in receipts] == [
            (a, s, json.loads(e)["resolution_id"]) for a, s, e in audits
        ]
        for r, (_, verdict, revision, sha) in zip(receipts, rows, strict=True):
            assert (r["verdict"], r["revision"], r["sha"]) == (verdict, revision, sha)
            actual = db.execute(
                "SELECT task_id,external_ref FROM runtime_attempts WHERE attempt_id=? AND candidate_sha=?",
                (revision, sha),
            ).fetchone()
            assert actual == (r["implementation"], "mcp:" + r["implementer"])
            notices = db.execute(
                "SELECT message_id FROM inbox WHERE related_task=? AND json_extract(body,'$.revision')=? AND json_extract(body,'$.verdict')='changes_requested'",
                (actual[0], revision),
            ).fetchall()
            if verdict == "approve":
                assert r["obligations"] == ["close_review"] and not notices
            else:
                assert set(r["obligations"]) == {"local_inbox", "hold_review", "return_to_owner"}
                assert notices == [(r["message_id"],)], "missing notice"
                assert (
                    db.execute(
                        "SELECT COUNT(*) FROM inbox WHERE message_id=? AND to_agent=? AND related_task=? AND json_extract(body,'$.revision')=?",
                        (r["message_id"], r["implementer"], r["implementation"], r["revision"]),
                    ).fetchone()[0]
                    == 1
                ), "missing notice"
        if receipts:
            last = receipts[-1]
            if last["verdict"] == "changes_requested":
                assert db.execute(
                    "SELECT status,owner FROM tasks WHERE task_id=?", (last["implementation"],)
                ).fetchone() == ("in_progress", last["implementer"])
                assert db.execute(
                    "SELECT status FROM tasks WHERE task_id=?", (review,)
                ).fetchone() == ("blocked",)
        return len(receipts), len(audits)


@pytest.mark.parametrize(
    "first,second",
    [
        ("approve", "changes_requested"),
        ("changes_requested", "approve"),
        ("changes_requested", "changes_requested"),
    ],
)
async def test_racing_writers(project, monkeypatch, first, second):
    bus, client, users = project
    review, impl = await prepare(client, users)
    original = await intent(client, review, verdict=first)
    other = (
        original if first == second else dict(original, verdict=second, operation_key="opposite")
    )
    barrier = asyncio.Barrier(2)
    leader = ContextVar("leader")
    writer = asyncio.Event()
    transaction = bus.db.transaction
    connections = []
    loop = asyncio.get_running_loop()

    async def gated(action, *, write=True):
        if not write:
            return await transaction(action, write=False)
        await asyncio.wait_for(barrier.wait(), 5)
        if not leader.get():
            await asyncio.wait_for(writer.wait(), 5)

        def run(conn):
            connections.append(conn)
            loop.call_soon_threadsafe(writer.set)
            return action(conn)

        return await transaction(run)

    monkeypatch.setattr(bus.db, "transaction", gated)

    async def post(payload, first_writer):
        leader.set(first_writer)
        return await client.post(
            f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=payload
        )

    a, b = await asyncio.gather(post(original, True), post(other, False))
    assert a.status_code == 200 and a.json()["receipt"]["verdict"] == first
    assert b.status_code == (200 if first == second else 409)
    assert len(set(connections)) == 2
    assert observe(bus.db.db_path, review) == (1, 1)


async def test_rounds_and_gates(project):
    bus, client, users = project
    review, impl = await prepare(client, users)
    base = f"/exclusive/{review}"

    async def post(data):
        return await client.post(base + "/verdict", headers=auth(users["bob"]), json=data)

    a = await intent(client, review, verdict="approve")
    approved = (await post(a)).raise_for_status().json()
    for status in ("in_review", "done"):
        invalid = await client.post(
            "/coordination/handoff",
            headers=auth(users["dev"]),
            json={
                "task_id": impl,
                "task_status": status,
                "operation_key": "empty" + status,
                "summary": "no sha",
                "to_agent": "bob",
            },
        )
        assert invalid.status_code == 409
    await deliver(client, users, impl, "B", "b" * 40)
    await deliver(client, users, impl, "A")
    assert (await post(dict(a, operation_key="stale"))).status_code == 409
    current = await intent(client, review, "reject")
    assert (await post(dict(current, reason="  "))).status_code == 422
    assert (await post(current)).status_code == 200
    for key, value in [
        ("sha", "f" * 40),
        ("reason", "other"),
        ("verdict", "approve"),
        ("revision", "x"),
        ("implementation", "else"),
    ]:
        assert (await post(current | {key: value})).status_code == 409
    before = (await post(a)).json()
    assert (
        before["receipt"] == approved["receipt"]
        and before["current"]["verdict"] == "changes_requested"
    )
    legacy = {"task_id": impl, "sha": SHA, "verdict": "approve", "reason": "old"}
    for route, data, user in [
        ("/reviews", legacy, "lead"),
        (
            "/reviews",
            dict(legacy, task_id="other", evidence={"implementation_task_id": impl}),
            "lead",
        ),
        (f"/tasks/{review}/verdict", legacy, "bob"),
        (f"/tasks/{impl}/done", {}, "dev"),
        (f"/tasks/{impl}/integrated", {}, "lead"),
        (f"/tasks/{review}/done", {}, "lead"),
        (
            "/coordination/handoff",
            {
                "task_id": impl,
                "task_status": "done",
                "operation_key": "done",
                "summary": "old",
                "to_agent": "bob",
            },
            "dev",
        ),
    ]:
        result = await client.post(route, headers=auth(users[user]), json=data)
        assert result.status_code == 409, (route, result.text)
    assert observe(bus.db.db_path, review) == (2, 2)
    await deliver(client, users, impl, "same")
    assert (await post(current)).json()["current"]["implementation_status"] == "in_review"
    new = await intent(client, review, "new", "approve")
    assert (await post(new)).status_code == 200
    assert (await client.post(f"/tasks/{impl}/done", json={})).status_code == 200
    assert observe(bus.db.db_path, review) == (3, 3)


async def test_independent_scopes_and_access(project):
    bus, client, users = project
    r, i = await prepare(client, users)
    other, j = await prepare(client, users)
    payload = await intent(client, r)
    base = f"/exclusive/{r}"

    async def send(name, data):
        return await client.post(base + "/verdict", headers=auth(users[name]), json=data)

    async def change(name):
        (await client.post(f"/tasks/{r}/reassign", json={"new_owner": name})).raise_for_status()

    assert (await send("sam", payload)).status_code == 403
    assert (await send("bob", dict(payload, implementation=j))).status_code == 409
    await change("dev")
    assert (await send("dev", dict(payload, author="dev"))).status_code == 403
    await change("sam")
    assert (await send("bob", payload)).status_code == 403
    assert (await send("sam", payload)).status_code == 403
    original = (
        (await send("sam", dict(payload, author="sam", operation_key="own")))
        .raise_for_status()
        .json()
    )
    await change("bob")
    for key in ("missing", "own"):
        assert (
            await client.post(
                base + "/lookup", headers=auth(users["sam"]), json={"operation_key": key}
            )
        ).status_code == 403
    replay = await send("bob", original["receipt"] | {"bad": 1})
    assert replay.status_code == 422
    replay = (await send("bob", dict(payload, author="sam", operation_key="own"))).json()
    assert replay["actor"] == "bob" and replay["receipt"]["author"] == "sam"
    assert (await client.get(f"/tasks/{r}/evidence", headers=auth(users["dev"]))).json()[
        "evidence"
    ] == []
    with sqlite3.connect(bus.db.db_path) as db:
        assert db.execute(
            "SELECT actor_agent_id FROM audit_log WHERE action='exclusive_replay'"
        ).fetchall() == [("bob",)]
    await bus.sessions.revoke(users["bob"]["session_id"])
    assert (await send("bob", payload)).status_code == 401
    assert (await client.get(f"/exclusive/{other}")).json()["verdict"] is None
    assert observe(bus.db.db_path, other) == (0, 0)


async def test_negative_control_and_restore(project, tmp_path, caplog):
    bus, client, users = project
    r, i = await prepare(client, users)
    data = await intent(client, r)
    with sqlite3.connect(bus.db.db_path) as src, sqlite3.connect(tmp_path / "before") as old:
        src.backup(old)
    url = f"/exclusive/{r}"
    receipt = (
        (await client.post(url + "/verdict", headers=auth(users["bob"]), json=data))
        .raise_for_status()
        .json()["receipt"]
    )
    assert observe(tmp_path / "before", r) == (0, 0)
    assert observe(bus.db.db_path, r) == (1, 1)
    with sqlite3.connect(bus.db.db_path) as db:
        db.execute("DELETE FROM inbox WHERE message_id=?", (receipt["message_id"],))
    with pytest.raises(AssertionError, match="missing notice"):
        observe(bus.db.db_path, r)
    result = (await client.post(url + "/verdict", headers=auth(users["bob"]), json=data)).json()
    assert result["current"]["notice"] == "uncertain: escalate"
    assert result["receipt"] == receipt
    restarted = Database(bus.db.db_path)
    await restarted.initialize()
    await restarted.close()
    assert "1 exclusive notices uncertain" in caplog.text
    restored = Database(str(tmp_path / "before"))
    await restored.initialize()
    try:
        old_bus = MessageBus(restored, AgentRegistry(), InboxManager(restored), project_id="demo")
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=old_bus.app), base_url="http://test"
        ) as old_client:
            response = await old_client.post(
                url + "/lookup", headers=auth(users["bob"]), json={"operation_key": "initial"}
            )
            assert response.status_code == 404
            again = await old_client.post(url + "/verdict", headers=auth(users["bob"]), json=data)
            assert (
                again.raise_for_status().json()["receipt"]["resolution_id"]
                != receipt["resolution_id"]
            )
    finally:
        await restored.close()


def crash_server():
    """Only this disposable Uvicorn child can terminate at the selected boundary."""
    import uvicorn
    from agent_bus.core.bus import create_app

    app = create_app()
    cut = sys.argv[2]
    transaction = Database.transaction

    async def instrument(db, action, *, write=True):
        def run(conn):
            def trace(sql):
                if cut and " ".join(sql.split()).startswith(cut):
                    os._exit(71)

            conn.set_trace_callback(trace)
            return action(conn)

        return await transaction(db, run, write=write)

    Database.transaction = instrument

    @app.middleware("http")
    async def interrupt(request, call_next):
        response = await call_next(request)
        if cut == "after" and request.url.path.endswith("/verdict") and response.status_code == 200:
            os._exit(72)
        return response

    uvicorn.run(app, fd=int(sys.argv[1]), log_level="error")


@contextmanager
def server(env, ports, cut=""):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        ports.add(port)
        url = f"http://127.0.0.1:{port}"
        start = time.perf_counter()
        child = subprocess.Popen(
            [sys.executable, __file__, str(sock.fileno()), cut], pass_fds=(sock.fileno(),), env=env
        )
        try:
            with httpx.Client(timeout=0.4, trust_env=False) as probe:
                while child.poll() is None and time.perf_counter() - start < 15:
                    try:
                        if probe.get(url + "/health").status_code == 200:
                            break
                    except httpx.TransportError:
                        time.sleep(0.02)
                else:
                    pytest.fail("Disposable hub failed to start")
            yield child, url, round((time.perf_counter() - start) * 1000, 2)
        finally:
            if child.poll() is None:
                child.terminate()
            child.wait(10)
            ports.remove(port)


async def test_cli_crash_and_recovery(project, tmp_path, allowed_test_ports):
    bus, client, users = project
    review, impl = await prepare(client, users)
    payload = await intent(client, review)
    path = bus.db.db_path
    await bus.db.close()
    credential = tmp_path / "bob.json"
    credential.write_text(json.dumps(users["bob"]))
    credential.chmod(0o600)
    env = dict(
        os.environ,
        AGENT_BUS_PROJECT_ID="demo",
        AGENT_BUS_DATABASE_PATH=path,
        AGENT_BUS_AGENT_ID="bob",
        AGENT_BUS_SESSION_FILE=str(credential),
        PYTHONPATH=str(Path(__file__).resolve().parents[2] / "src"),
    )
    file = tmp_path / "intent.json"
    cmd = [
        str(Path(sys.executable).with_name("agent-bus")),
        "work",
        "exclusive",
        review,
        "--file",
        str(file),
    ]

    def cli(url, *args):
        return subprocess.run(
            [*cmd, *args],
            env=dict(env, AGENT_BUS_URL=url),
            capture_output=True,
            text=True,
            timeout=20,
        )

    cuts = [
        "UPDATE tasks SET status='in_progress'",
        "UPDATE tasks SET status='blocked'",
        "INSERT OR IGNORE INTO inbox ",
        "INSERT INTO audit_log",
        "COMMIT",
        "after",
    ]
    for index, cut in enumerate(cuts):
        with server(env, allowed_test_ports, cut) as (child, url, _):
            args = (
                ["--retry"]
                if index
                else [
                    "--implementation",
                    impl,
                    "--revision",
                    payload["revision"],
                    "--sha",
                    SHA,
                    "--verdict",
                    "changes_requested",
                    "--reason",
                    "Corregir subtotal Odoo",
                ]
            )
            failed = cli(url, *args)
            assert failed.returncode != 0 and file.stat().st_mode & 0o777 == 0o600, (
                cut,
                failed.stderr,
            )
            assert "Outcome unknown" in failed.stderr
            assert child.wait(5) == (72 if cut == "after" else 71), failed.stderr
        if cut != "after":
            assert observe(path, review) == (0, 0)
            with sqlite3.connect(path) as db:
                assert db.execute(
                    "SELECT status FROM tasks WHERE task_id=?", (impl,)
                ).fetchone() == ("in_review",)
                assert db.execute(
                    "SELECT status FROM tasks WHERE task_id=?", (review,)
                ).fetchone() == ("in_progress",)
                assert not db.execute(
                    "SELECT 1 FROM inbox WHERE json_extract(body,'$.verdict')='changes_requested'"
                ).fetchone()
    from agent_bus.security import SessionStore

    new_db = Database(path)
    await new_db.initialize()
    try:
        sessions = SessionStore(new_db, "demo")
        await sessions.revoke(users["bob"]["session_id"])
        renewed = await sessions.create("bob")
    finally:
        await new_db.close()
    credential.write_text(json.dumps(renewed))
    with server(env, allowed_test_ports) as (_, url, elapsed):
        assert observe(path, review) == (1, 1)
        recovered = cli(url)
        assert recovered.returncode == 0, recovered.stderr
        result = json.loads(recovered.stdout)
        assert result["current"]["notice"] == "deposited"
        assert result["receipt"]["session"] == users["bob"]["session_id"]
        saved = json.loads(file.read_text())["intent"]
        async with httpx.AsyncClient(
            base_url=url, headers=auth(renewed), trust_env=False
        ) as remote:
            responses = await asyncio.gather(
                *(remote.post(f"/exclusive/{review}/verdict", json=saved) for _ in range(2))
            )
            assert all(
                r.raise_for_status().json()["receipt"] == result["receipt"] for r in responses
            )
        assert observe(path, review) == (1, 1)
        with sqlite3.connect(path) as db:
            assert db.execute(
                "SELECT count(*) FROM audit_log WHERE action='exclusive_replay'"
            ).fetchone() == (2,)
        print(
            json.dumps(
                {
                    "cuts": cuts,
                    "restart_ms": elapsed,
                    "cli_sends": len(cuts),
                    "lookup": 1,
                    "http_replays": 2,
                    "dictamen": 1,
                    "resolucion": 1,
                    "obligaciones": result["receipt"]["obligations"],
                    "audit_verdict": 1,
                    "audit_replay": 2,
                }
            )
        )


async def test_upgrade_existing_copy(tmp_path):
    previous = tmp_path / "previous.db"
    copy = tmp_path / "copy.db"
    with sqlite3.connect(previous) as old, sqlite3.connect(copy) as target:
        old.execute("""CREATE TABLE reviews(review_id TEXT PRIMARY KEY, task_id TEXT, reviewer_agent_id TEXT,
            reviewer_session_id TEXT, sha TEXT, verdict TEXT, reason TEXT, evidence TEXT, test_results TEXT, created_at TEXT)""")
        old.execute(
            "INSERT INTO reviews VALUES('old','r','bob','s',?,'approve','legacy','{}','{}','2026-01-01')",
            (SHA,),
        )
        old.commit()
        old.backup(target)
    for _ in range(2):
        db = Database(str(copy))
        await db.initialize()
        try:
            bus = MessageBus(db, AgentRegistry(), InboxManager(db), project_id="demo")
            assert (await bus.reviews.get("old")).reason == "legacy"
            assert not await db.conn.execute_fetchall("SELECT * FROM exclusive_decisions")
        finally:
            await db.close()


async def test_revocation_at_write_and_policy(project, monkeypatch):
    bus, client, users = project
    review, impl = await prepare(client, users)
    data = await intent(client, review)
    url = f"/exclusive/{review}/verdict"
    with sqlite3.connect(bus.db.db_path) as db:
        db.execute(
            "INSERT INTO evidence_policies(task_id,strict,require_review,require_sha_match,require_distinct_provider) VALUES(?,1,1,1,1)",
            (impl,),
        )
    assert (await client.post(url, headers=auth(users["bob"]), json=data)).status_code == 403
    await bus.sessions.create("dev", provider="codex")
    agent = await bus.sessions.create("bob", provider="agy")
    original = bus.db.transaction

    async def revoke(action, *, write=True):
        await bus.sessions.revoke(agent["session_id"])
        return await original(action, write=write)

    monkeypatch.setattr(bus.db, "transaction", revoke)
    assert (await client.post(url, headers=auth(agent), json=data)).status_code == 401
    assert observe(bus.db.db_path, review) == (0, 0)


@pytest.mark.parametrize("width", [1, 4])
async def test_local_volume(project, monkeypatch, width):
    bus, client, users = project
    count = 8
    original = sqlite3.connect
    busy = []

    class Measured(sqlite3.Connection):
        def execute(self, statement, *args):
            try:
                return super().execute(statement, *args)
            except sqlite3.OperationalError as error:
                if error.sqlite_errorcode & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                    busy.append(statement)
                raise

    def connect(*args, **kwargs):
        return original(*args, **kwargs, factory=Measured)

    monkeypatch.setattr(sqlite3, "connect", connect)

    def size():
        with original(bus.db.db_path) as db:
            return db.execute(
                "SELECT page_count*page_size FROM pragma_page_count, pragma_page_size"
            ).fetchone()[0]

    for run in range(3):
        jobs = []
        for n in range(count):
            review, _ = await prepare(client, users)
            jobs.append((review, await intent(client, review, f"batch-{run}-{n}")))
        before = size()
        busy.clear()

        async def decide(r, data):
            start = time.perf_counter()
            response = await client.post(
                f"/exclusive/{r}/verdict", headers=auth(users["bob"]), json=data
            )
            response.raise_for_status()
            return round((time.perf_counter() - start) * 1000, 2)

        times = []
        for n in range(0, count, width):
            times.extend(await asyncio.gather(*(decide(*job) for job in jobs[n : n + width])))
        assert all(observe(bus.db.db_path, r) == (1, 1) for r, _ in jobs)
        print(
            json.dumps(
                dict(
                    run=run + 1,
                    concurrency=width,
                    ms=times,
                    busy=len(busy),
                    growth_bytes=size() - before,
                    errors=0,
                )
            )
        )


async def test_legacy_interrupted_reopening(project, monkeypatch):
    bus, client, users = project
    review, impl = await prepare(client, users, exclusive=False)

    async def stop(*args):
        raise RuntimeError("legacy interruption")

    monkeypatch.setattr(bus, "_reopen_rejected_implementation", stop)
    body = {
        "implementation_task_id": impl,
        "verdict": "changes_requested",
        "reason": "legacy",
        "sha": SHA,
    }
    url = f"/tasks/{review}/verdict"
    assert (
        await client.post(url, headers=auth(users["bob"]), json=dict(body, operation_key="lost"))
    ).status_code == 409
    with pytest.raises(RuntimeError, match="legacy interruption"):
        await client.post(url, headers=auth(users["bob"]), json=body)
    with sqlite3.connect(bus.db.db_path) as db:
        assert db.execute("SELECT verdict FROM reviews WHERE task_id=?", (review,)).fetchone() == (
            "changes_requested",
        )
        assert db.execute("SELECT status FROM tasks WHERE task_id=?", (impl,)).fetchone() == (
            "in_review",
        )


async def test_in_flight_external_effect_and_unrelated_block(project, tmp_path):
    bus, client, users = project
    review, impl = await prepare(client, users)
    await bus.tasks.create("unrelated", "Separate gate", depends_on=[review])
    await bus.tasks.block("unrelated", reason="manual")
    before = await bus.tasks.get("unrelated")

    async def send(data):
        return (
            (
                await client.post(
                    f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=data
                )
            )
            .raise_for_status()
            .json()
        )

    await send(await intent(client, review, "old", "approve"))
    journal = tmp_path / "synthetic-destination"
    journal.write_text("already applied" + chr(10))
    started, release = asyncio.Event(), asyncio.Event()

    async def outside():
        started.set()
        await release.wait()
        with journal.open("a") as target:
            target.write("already started" + chr(10))

    process = asyncio.create_task(outside())
    await started.wait()
    await deliver(client, users, impl, "repeated")
    result = await send(await intent(client, review, "reject"))
    release.set()
    await process
    assert journal.read_text().splitlines() == ["already applied", "already started"]
    assert result["current"]["external_application"] == "unknown"
    assert (await client.post(f"/tasks/{impl}/integrated", json={})).status_code == 409
    assert (await bus.tasks.get("unrelated")) == before


if __name__ == "__main__":
    crash_server()


async def test_owner_cannot_accept_own_approved_work(project):
    _, client, users = project
    review, impl = await prepare(client, users)
    body = await intent(client, review, verdict="approve")
    (
        await client.post(f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=body)
    ).raise_for_status()
    response = await client.post(f"/tasks/{impl}/done", headers=auth(users["dev"]), json={})
    assert response.status_code in (403, 409)


async def test_exclusive_relay_preserves_hold(project):
    _, client, users = project
    review, impl = await prepare(client, users)
    body = await intent(client, review)
    (
        await client.post(f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=body)
    ).raise_for_status()
    result = await client.post(f"/tasks/{review}/reassign", json={"new_owner": "sam"})
    assert result.raise_for_status().json()["status"] == "blocked"
    await deliver(client, users, impl, "next")
    assert (await client.get(f"/exclusive/{review}")).json()["review_status"] == "in_progress"


async def test_observer_rejects_missing_obligation_in_receipt(project):
    bus, client, users = project
    review, _ = await prepare(client, users)
    body = await intent(client, review)
    (
        await client.post(f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=body)
    ).raise_for_status()
    with sqlite3.connect(bus.db.db_path) as db:
        db.execute("UPDATE exclusive_decisions SET receipt=json_set(receipt,'$.message_id',NULL)")
    with pytest.raises(AssertionError):
        observe(bus.db.db_path, review)
