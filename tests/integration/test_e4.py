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
from contextlib import asynccontextmanager, contextmanager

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
    monkeypatch.delenv("AGENT_BUS_E4_WITNESS", raising=False)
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


async def prepare(client, users, *, exclusive=True, first_sha=SHA):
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
    await deliver(client, users, impl, "first", first_sha)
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
            deciding = False

            def trace(sql):
                nonlocal deciding
                deciding |= sql.strip().startswith(
                    ("INSERT INTO exclusive_decisions", "UPDATE exclusive_checks SET result")
                )
                if deciding and cut and " ".join(sql.split()).startswith(cut):
                    os._exit(71)

            conn.set_trace_callback(trace)
            return action(conn)

        return await transaction(db, run, write=write)

    Database.transaction = instrument

    @app.middleware("http")
    async def interrupt(request, call_next):
        response = await call_next(request)
        if (
            cut == "after"
            and request.url.path.endswith(("/verdict", "/prepare"))
            and response.status_code == 200
        ):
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


def backup(source, target):
    with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
        src.backup(dst)


@asynccontextmanager
async def reboot(path):
    db = Database(str(path), project_id="demo")
    await db.initialize()
    try:
        bus = MessageBus(
            db, AgentRegistry(), InboxManager(db), project_id="demo", project_root=path.parent
        )
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=bus.app), base_url="http://test"
        ) as client:
            yield client
    finally:
        await db.close()


async def protected(project, tmp_path, monkeypatch):
    from agent_bus.core.continuity import administer

    bus, client, users = project
    review, impl = await prepare(client, users)
    body = await intent(client, review)
    path = Path(bus.db.db_path)
    await bus.db.close()
    folder = tmp_path / "independent"
    folder.mkdir(mode=0o700)
    witness = folder / "checkpoint"
    administer(path, witness, "enroll")
    monkeypatch.setenv("AGENT_BUS_E4_WITNESS", str(witness))
    return path, witness, review, impl, body, users


async def test_checkpoint_restore(project, tmp_path, monkeypatch):
    from agent_bus.core.continuity import administer, Discontinuity

    path, witness, review, impl, body, users = await protected(project, tmp_path, monkeypatch)
    url = f"/exclusive/{review}/verdict"
    old = tmp_path / "before.db"
    backup(path, old)
    async with reboot(path) as client:
        (await client.post(url, headers=auth(users["bob"]), json=body)).raise_for_status()
    intact = tmp_path / "good.db"
    backup(path, intact)
    partial = tmp_path / "partial.db"
    backup(path, partial)
    with sqlite3.connect(partial) as conn:
        conn.execute("DELETE FROM inbox WHERE json_extract(body,'$.verdict')='changes_requested'")
    # Keep the admin and remove all sender information available to the new client.
    del users["bob"]
    for restored in (old, partial):
        async with reboot(restored) as client:
            assert (await client.get("/health")).status_code == 503
            assert (
                await client.post(
                    url,
                    headers=auth(users["lead"]),
                    json=dict(body, verdict="approve", operation_key="conflict"),
                )
            ).status_code == 503
            assert (
                await client.post(f"/tasks/{impl}/integrated", headers=auth(users["lead"]), json={})
            ).status_code == 503
    assert observe(old, review) == (0, 0)
    async with reboot(path) as client:
        assert (await client.get("/health")).status_code == 200
    administer(path, witness, "hold")
    with pytest.raises(Discontinuity):
        administer(old, witness, "resume")
    async with reboot(intact) as client:
        assert (await client.get("/health")).status_code == 503
        assert (
            await client.post("/exclusive/resume", headers=auth(users["lead"]))
        ).status_code == 503
    administer(intact, witness, "resume")
    async with reboot(intact) as client:
        assert (await client.get("/health")).status_code == 200
        await deliver(client, users, impl, "after-hold")
        assert (await client.get(f"/exclusive/{review}", headers=auth(users["lead"]))).json()[
            "revision"
        ] != body["revision"]
    print(
        json.dumps(
            dict(
                rollback=503,
                missing_consequence=503,
                ordinary_restart=200,
                hold=503,
                verified_resume=200,
            )
        )
    )


async def test_checkpoint_evidence_loss(project, tmp_path, monkeypatch):
    path, witness, review, impl, body, users = await protected(project, tmp_path, monkeypatch)
    saved = witness.read_bytes()
    for invalid in (None, b"corrupt", b"{}"):
        if invalid is None:
            witness.unlink()
        else:
            witness.write_bytes(invalid)
        async with reboot(path) as client:
            assert (
                await client.post(
                    f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=body
                )
            ).status_code == 503
    witness.write_bytes(saved)
    monkeypatch.delenv("AGENT_BUS_E4_WITNESS")
    async with reboot(path) as client:
        assert (await client.get("/health")).status_code == 503
    assert observe(path, review) == (0, 0)


@pytest.mark.parametrize("cut", ["INSERT INTO audit_log", "COMMIT", "after"])
async def test_checkpoint_crashes(project, tmp_path, monkeypatch, allowed_test_ports, cut):
    path, witness, review, impl, body, users = await protected(project, tmp_path, monkeypatch)
    env = dict(
        os.environ,
        AGENT_BUS_PROJECT_ID="demo",
        AGENT_BUS_DATABASE_PATH=str(path),
        PYTHONPATH=str(Path(__file__).resolve().parents[2] / "src"),
    )
    before = witness.read_bytes()
    with server(env, allowed_test_ports, cut) as (child, url, _):
        async with httpx.AsyncClient(base_url=url, trust_env=False) as client:
            with pytest.raises(httpx.TransportError):
                await client.post(
                    f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=body
                )
            assert child.wait(5) == (72 if cut == "after" else 71)
    assert (witness.read_bytes() == before) == (cut == "INSERT INTO audit_log")
    count = int(cut == "after")
    assert observe(path, review) == (count, count)
    start = time.perf_counter()
    async with reboot(path) as client:
        status = (await client.get("/health")).status_code
        assert status == (503 if cut == "COMMIT" else 200)
        if count:
            reply = await client.post(
                f"/exclusive/{review}/lookup",
                headers=auth(users["lead"]),
                json={"operation_key": body["operation_key"]},
            )
            assert reply.raise_for_status().json()["current"]["notice"] == "deposited"
        print(
            json.dumps(
                dict(
                    cut=cut,
                    decisions=count,
                    health=status,
                    recovery_ms=round((time.perf_counter() - start) * 1000, 2),
                )
            )
        )


async def test_git_boundary(project, tmp_path, monkeypatch):
    """Use real commits, product gates and HTTP. Never publish a ref or invoke merge."""
    from agent_bus.worker.gatekeeper import ReviewRequest
    from agent_bus.worker.integrator import BranchIntegrator
    from agent_bus.workflows.runner import _independent_review_gap

    bus, client, users = project
    for name in tuple(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    main = tmp_path / "target"
    main.mkdir()
    candidate = tmp_path / "candidate"

    def git(directory, *args):
        return subprocess.run(
            [
                "git",
                "-c",
                "user.name=E4",
                "-c",
                "user.email=e4@example.invalid",
                "-c",
                "core.hooksPath=" + os.devnull,
                *args,
            ],
            cwd=directory,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    git(main, "init", "-b", "main")
    git(main, "commit", "--allow-empty", "-m", "baseline")
    target = git(main, "rev-parse", "HEAD")
    git(main, "worktree", "add", "-b", "candidate", str(candidate))

    def submit(expression):
        (candidate / "odoo_demo.py").write_text(
            "def subtotal(value):\n    return " + expression + "\n"
        )
        git(candidate, "add", "odoo_demo.py")
        git(candidate, "commit", "-m", "synthetic rounding")
        return git(candidate, "rev-parse", "HEAD")

    def probe():
        return subprocess.run(
            [
                sys.executable,
                "-B",
                "-c",
                "from odoo_demo import subtotal; assert subtotal(1.234)==1.23",
            ],
            cwd=candidate,
            capture_output=True,
        ).returncode

    first = submit("value")
    assert probe() != 0
    review, impl = await prepare(client, users, first_sha=first)

    async def decide(key, verdict):
        body = await intent(client, review, key, verdict)
        reply = await client.post(
            f"/exclusive/{review}/verdict", headers=auth(users["bob"]), json=body
        )
        return reply.raise_for_status().json()["receipt"]

    assert (await decide("reject", "changes_requested"))["sha"] == first
    second = submit("round(value, 2)")
    assert probe() == 0
    await deliver(client, users, impl, "corrected", second)
    receipt = await decide("accept-candidate", "approve")
    assert receipt["sha"] == second
    await bus.tasks.create("integration", "Integrate", depends_on=[review])
    gap = await _independent_review_gap(bus, "integration", impl, second)
    assert gap == "exclusive approval or binding is missing"
    seen = []

    async def record(response):
        seen.append(response.status_code)

    @asynccontextmanager
    async def factory(timeout):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=bus.app),
            base_url="http://test",
            headers=auth(users["lead"]),
            timeout=timeout,
            event_hooks={"response": [record]},
        ) as transport:
            yield transport

    integrator = BranchIntegrator(
        main, agent_id="lead", bus_url="http://127.0.0.1", client_factory=factory
    )
    assert await integrator._preflight(candidate, "candidate", "main") is None
    snapshot = await integrator._snapshot(candidate, "candidate", "main")
    assert snapshot == {"sha": second, "target_sha": target}
    assert not await integrator._candidate_is_merged(second, "main")
    decision = integrator.gatekeeper.evaluate(
        ReviewRequest(
            task_id=impl,
            sha=second,
            diff=git(main, "diff", target, second),
            test_passed=True,
            reviewer_agent_id="lead",
        )
    )
    assert decision.verdict.value == "approve"
    assert await integrator._record_review(decision) is None
    assert seen == [409]
    # A dedicated integration task accepts technical evidence, but does not prove a human approval.
    technical = await integrator._record_review(
        decision.model_copy(update={"task_id": "integration"})
    )
    assert technical and technical.sha == second and seen == [409, 200]
    assert await _independent_review_gap(bus, "integration", impl, second) == gap
    moved = submit("round(value, 3)")
    assert (
        (await integrator._snapshot(candidate, "candidate", "main"))["sha"]
        == moved
        != receipt["sha"]
    )
    assert git(main, "rev-parse", "HEAD") == target and not git(main, "remote")
    print(
        json.dumps(
            dict(
                target_before=target,
                rejected=first,
                approved=second,
                head_after_drift=moved,
                target_after=git(main, "rev-parse", "HEAD"),
                gatekeeper=decision.verdict.value,
                workflow_gap=gap,
                implementation_http=seen[0],
                integration_http=seen[1],
                published=False,
            )
        )
    )


def git_at(repo, *args):
    return subprocess.check_output(
        [
            "git",
            "-c",
            "user.name=E4",
            "-c",
            "user.email=e4@example.invalid",
            "-c",
            "core.hooksPath=" + os.devnull,
            *args,
        ],
        cwd=repo,
        text=True,
    ).strip()


def destination(repo):
    import hashlib

    return dict(
        ref=git_at(repo, "rev-parse", "refs/heads/main"),
        head=git_at(repo, "rev-parse", "HEAD"),
        branch=git_at(repo, "symbolic-ref", "HEAD"),
        index=git_at(repo, "ls-files", "-s"),
        tree={
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in repo.iterdir()
            if p.is_file()
        },
        status=git_at(repo, "status", "--porcelain"),
    )


@pytest.fixture
async def verified_pair(project, tmp_path, monkeypatch):
    bus, client, users = project
    for name in tuple(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    repo = tmp_path / "repo"
    repo.mkdir()
    bus.project_root = repo
    monkeypatch.setenv("AGENT_BUS_E4_VERIFY_ROOT", str(repo))
    git_at(repo, "init", "-b", "main")
    (repo / "test_money.py").write_text(
        "import unittest, money\nclass T(unittest.TestCase):\n def test_round(self): self.assertEqual(money.rounded(1.234),1.23)\n"
    )
    git_at(repo, "add", ".")
    git_at(repo, "commit", "-m", "original tests")
    dev = tmp_path / "dev"
    git_at(repo, "worktree", "add", "-b", "topic", str(dev))
    (repo / "base").write_text("target only")
    git_at(repo, "add", ".")
    git_at(repo, "commit", "-m", "target")
    before = destination(repo)

    def submit(code):
        (dev / "money.py").write_text(code + "\n")
        git_at(dev, "add", ".")
        git_at(dev, "commit", "-m", "delivery")
        return git_at(dev, "rev-parse", "HEAD")

    rejected = submit("def rounded(x): return x")
    r, i = await prepare(client, users, first_sha=rejected)
    link = dict(implementation=i, candidate="topic", target="main")
    response = await client.post(f"/verification/{r}/bind", json=link)
    g = response.raise_for_status().json()["integration"]
    assert (await client.post(f"/verification/{r}/bind", json=link)).json()["integration"] == g
    for key, verdict in [("no", "changes_requested"), ("yes", "approve")]:
        if key == "yes":
            sha = submit("def rounded(x): return round(x,2)")
            await deliver(client, users, i, "second", sha)
        receipt = (
            (
                await client.post(
                    f"/exclusive/{r}/verdict",
                    json=await intent(client, r, key, verdict),
                    headers=auth(users["bob"]),
                )
            )
            .raise_for_status()
            .json()["receipt"]
        )
    body = {k: receipt[k] for k in ("revision", "sha", "resolution_id")}
    body.update(operation_key="compose", base=before["ref"])
    yield g, i, r, body, repo, dev, submit, before
    assert destination(repo) == before and not git_at(repo, "remote")


async def test_verification(project, verified_pair, tmp_path):
    from agent_bus.workflows.runner import _independent_review_gap, _integrate
    from agent_bus.worker.integrator import BranchIntegrator

    bus, client, users = project
    g, i, r, body, repo, dev, submit, before = verified_pair
    url = f"/verification/{g}/"
    assert await _independent_review_gap(bus, g, i, body["sha"]) is None
    assert await _independent_review_gap(bus, "other", i, body["sha"])
    assert (await _integrate(bus, g, i, str(repo), str(dev), "topic", 10))[
        "status"
    ] == "verification_required"
    assert (
        await client.post(url + "prepare", json=body, headers=auth(users["dev"]))
    ).status_code == 403
    assert (await client.post(url + "prepare", json=dict(body, base="c" * 40))).status_code == 409
    result = (await client.post(url + "prepare", json=body)).raise_for_status().json()
    assert result["current"] and result["result"]["status"] == "passed", result
    assert result["result"]["integration_sha"] is None and result["result"]["published_sha"] is None
    assert (await client.post(url + "prepare", json=body)).json()["replayed"]
    assert (await client.post(url + "prepare", json=dict(body, sha="f" * 40))).status_code == 409
    assert (
        await client.post("/verification/other/lookup", json={"operation_key": "compose"})
    ).status_code == 403
    for task in (i, g):
        for route in ("integrated", "done"):
            assert (await client.post(f"/tasks/{task}/{route}", json={})).status_code == 409
    direct = await BranchIntegrator(repo).integrate_task(g, "dev", dev, "topic")
    assert not direct.merged and direct.status == "blocked"
    other = await BranchIntegrator(repo).integrate_task("other", "dev", dev, "topic")
    assert not other.merged and other.status == "blocked"
    publication = await BranchIntegrator(repo)._publish(body["sha"], "main", body["base"])
    assert not publication.published and publication.error == "E4 verification only"
    with sqlite3.connect(bus.db.db_path) as c:
        assert c.execute("SELECT count(*) FROM reviews").fetchone() == (0,)
        assert c.execute("SELECT count(*) FROM exclusive_checks").fetchone() == (1,)
        assert c.execute("SELECT count(*) FROM exclusive_decisions").fetchone() == (2,)
        assert c.execute(
            "SELECT count(*) FROM audit_log WHERE action='verification_finish'"
        ).fetchone() == (1,)

        def observe_check():
            row = c.execute("SELECT context,result FROM exclusive_checks").fetchone()
            assert json.loads(row[0])["sha"] == git_at(dev, "rev-parse", "HEAD")
            assert json.loads(row[1])["tree"] == git_at(
                repo, "merge-tree", "--write-tree", body["base"], body["sha"]
            )

        observe_check()
        c.execute("UPDATE exclusive_checks SET result=json_set(result,'$.tree','altered')")
        with pytest.raises(AssertionError):
            observe_check()
        c.rollback()
    clone = tmp_path / "control"
    git_at(tmp_path, "clone", "--no-local", str(repo), str(clone))
    assert destination(clone) == before
    git_at(clone, "commit", "--allow-empty", "-m", "negative")
    assert destination(clone) != before
    print(
        json.dumps(
            dict(
                before=before,
                after=destination(repo),
                context=dict(result["context"], repo="synthetic"),
                result=result["result"],
                workflow_gap=None,
                reviews=0,
                decisions=2,
                negative_controls=2,
            )
        )
    )


@pytest.mark.parametrize(
    "change",
    [
        "candidate",
        "base",
        "owner",
        "policy",
        "mandate",
        "revocation",
        "same",
        "aba",
        "lease",
        "witness",
    ],
)
async def test_verification_barrier(project, verified_pair, monkeypatch, tmp_path, change):
    import threading
    from agent_bus.core import verification, continuity

    bus, client, users = project
    g, i, r, body, repo, dev, submit, before = verified_pair
    url = f"/verification/{g}/"
    key = {"operation_key": "compose"}
    started, release = threading.Event(), threading.Event()
    compose = verification._compose

    def barrier(data):
        started.set()
        assert release.wait(10)
        return compose(data)

    monkeypatch.setattr(verification, "_compose", barrier)
    db = Path(bus.db.db_path)
    if change == "witness":
        folder = tmp_path / "witness"
        folder.mkdir()
        checkpoint = folder / "required"
        continuity.administer(db, checkpoint, "enroll")
        bus.db.e4_checkpoint = checkpoint
        bus.db.e4_protected = True
    pending = asyncio.create_task(client.post(url + "prepare", json=body))
    try:
        assert await asyncio.to_thread(started.wait, 5)
        second = (await client.post(url + "prepare", json=body)).raise_for_status().json()
        assert second["replayed"] and second["result"] is None
        if change == "candidate":
            submit("def rounded(x): return 0")
        elif change == "base":
            git_at(repo, "commit", "--allow-empty", "-m", "drift")
            before.update(
                ref=git_at(repo, "rev-parse", "HEAD"), head=git_at(repo, "rev-parse", "HEAD")
            )
        elif change in ("same", "aba"):
            if change == "aba":
                await deliver(client, users, i, "againB", "b" * 40)
            await deliver(client, users, i, "againA", body["sha"])
        else:
            with sqlite3.connect(db) as c:
                if change == "owner":
                    c.execute("UPDATE tasks SET owner='sam' WHERE task_id=?", (r,))
                elif change == "policy":
                    c.execute("INSERT INTO evidence_policies VALUES(?,1,1,1,0)", (g,))
                elif change == "mandate":
                    c.execute("UPDATE exclusive_mandates SET issued_at='later'")
                elif change == "revocation":
                    c.execute("UPDATE sessions SET revoked=1 WHERE agent_id='bob'")
                elif change == "lease":
                    c.execute(
                        "INSERT INTO locks(file_path,locked_by,locked_at,expires_at) VALUES(?,'sam','0',?)",
                        (str(repo / "money.py"), time.time() + 60),
                    )
                else:
                    backup(db, tmp_path / "good")
                    c.execute("UPDATE exclusive_decisions SET content='{}'")
    finally:
        release.set()
    response = await pending
    if change == "witness":
        assert response.status_code == 503
        await bus.db.close()
        continuity.administer(tmp_path / "good", checkpoint, "hold")
        continuity.administer(tmp_path / "good", checkpoint, "resume")
        monkeypatch.setenv("AGENT_BUS_E4_WITNESS", str(checkpoint))
        async with reboot(tmp_path / "good") as restored:
            assert (
                await restored.post(url + "lookup", json=key, headers=auth(users["lead"]))
            ).json()["result"] is None
        return
    result = response.raise_for_status().json()
    assert result["result"]["status"] == "changed" and not result["current"]
    assert not (await client.post(url + "lookup", json=key)).json()["current"]
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT count(*) FROM exclusive_checks").fetchone() == (1,)


@pytest.mark.parametrize(
    "case", ["candidate_failure", "environment_error", "conflict", "original", "insufficient"]
)
async def test_verification_diagnosis(project, verified_pair, case):
    bus, client, users = project
    g, i, r, body, repo, dev, submit, before = verified_pair
    if case == "conflict":
        (dev / "base").write_text("incompatible")
    if case == "original":
        (dev / "test_money.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n def test_false(self): pass\n"
        )
    sha = submit(
        "import missing_e4_dependency"
        if case == "environment_error"
        else "def rounded(x): return 42"
    )
    await deliver(client, users, i, "new", sha)
    decision = await intent(client, r, "updated", "approve")
    receipt = (
        (await client.post(f"/exclusive/{r}/verdict", headers=auth(users["bob"]), json=decision))
        .raise_for_status()
        .json()["receipt"]
    )
    if case == "insufficient":
        with sqlite3.connect(bus.db.db_path) as c:
            c.execute("INSERT INTO evidence_policies VALUES(?,1,1,1,0)", (g,))
    body.update(revision=receipt["revision"], resolution_id=receipt["resolution_id"], sha=sha)
    result = (
        (await client.post(f"/verification/{g}/prepare", json=body))
        .raise_for_status()
        .json()["result"]
    )
    assert result["status"] == ("candidate_failure" if case == "original" else case), result
    assert (await client.get(f"/exclusive/{r}")).json()["implementation_status"] == "in_review"


async def test_verification_process(project, verified_pair, tmp_path, allowed_test_ports):
    bus, client, users = project
    g, i, r, body, repo, dev, submit, before = verified_pair
    renewed = await bus.sessions.create("lead", "admin")
    db = bus.db.db_path
    await bus.db.close()
    credential = tmp_path / "lead.json"
    credential.write_text(json.dumps(users["lead"]))
    credential.chmod(0o600)
    env = dict(
        os.environ,
        AGENT_BUS_PROJECT_ROOT=str(repo),
        AGENT_BUS_PROJECT_ID="demo",
        AGENT_BUS_DATABASE_PATH=db,
        AGENT_BUS_AGENT_ID="lead",
        AGENT_BUS_SESSION_FILE=str(credential),
        PYTHONPATH=str(Path(__file__).resolve().parents[2] / "src"),
    )
    path = tmp_path / "request.json"

    def cli(url, action, payload):
        path.write_text(json.dumps(payload))
        return subprocess.run(
            [
                str(Path(sys.executable).with_name("agent-bus")),
                "work",
                "verify",
                action,
                g,
                str(path),
            ],
            env=dict(env, AGENT_BUS_URL=url),
            capture_output=True,
            text=True,
            timeout=25,
        )

    for cut in ("COMMIT", "after"):
        body["operation_key"] = cut
        with server(env, allowed_test_ports, cut) as (child, url, _):
            sent = cli(url, "prepare", body)
            assert sent.returncode != 0 and child.poll() in (71, 72), sent.stderr
        with sqlite3.connect(db) as c:
            saved = c.execute(
                "SELECT result FROM exclusive_checks WHERE operation_key=?", (cut,)
            ).fetchone()
            assert saved and bool(saved[0]) == (cut == "after")
    credential.write_text(json.dumps(renewed))
    with server(env, allowed_test_ports) as (_, url, _):
        for key in ("COMMIT", "after"):
            got = cli(url, "lookup", dict(operation_key=key))
            assert got.returncode == 0, got.stderr
            assert json.loads(got.stdout)["current"] == (key == "after")
        assert json.loads(cli(url, "prepare", body).stdout)["replayed"]
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT count(*),count(result) FROM exclusive_checks").fetchone() == (2, 1)


async def test_verification_recovery_and_upgrade(project, verified_pair, tmp_path):
    bus, client, users = project
    g, i, r, body, repo, dev, submit, before = verified_pair
    url = f"/verification/{g}/"
    key = {"operation_key": "compose"}
    path = bus.db.db_path
    assert (await client.post(url + "prepare", json=body)).json()["current"]
    copy = tmp_path / "down.db"
    backup(path, copy)
    with sqlite3.connect(copy) as c:
        c.executescript(
            "DROP TRIGGER exclusive_no_accept; DROP TRIGGER exclusive_no_publish; DROP TABLE exclusive_checks; DROP TABLE exclusive_git;"
        )
        assert c.execute("SELECT count(*) FROM exclusive_decisions").fetchone() == (2,)
    async with reboot(copy):
        with sqlite3.connect(copy) as c:
            assert c.execute("SELECT count(*) FROM exclusive_checks").fetchone() == (0,)
            assert c.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    with sqlite3.connect(path) as c:
        c.execute("UPDATE exclusive_checks SET result=json_set(result,'$.tree','changed')")
    assert (await client.post(url + "lookup", json=key)).status_code == 409
    assert (await client.post(url + "prepare", json=dict(body, operation_key="deliberate"))).json()[
        "current"
    ]
    git_at(repo, "merge", "--no-ff", "--no-edit", "topic")
    before.update(destination(repo))
    from agent_bus.worker.integrator import BranchIntegrator

    assert not (await BranchIntegrator(repo).integrate_task(g, "dev", dev, "topic")).merged
    assert not (await client.post(url + "lookup", json={"operation_key": "deliberate"})).json()[
        "current"
    ]
