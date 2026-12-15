"""Disposable Linux ASGI experiment. Print one JSON observation per closed-loop run."""

from __future__ import annotations

import argparse
import asyncio
from collections import Counter
from contextlib import AsyncExitStack, closing
from itertools import count
import json
import math
import os
from pathlib import Path
import sqlite3
import tempfile
import time
from typing import Any
from unittest.mock import patch

import httpx
from agent_bus.core.bus import MessageBus
from agent_bus.core.continuity import administer
from agent_bus.core.inbox import InboxManager
from agent_bus.core.registry import AgentRegistry
from agent_bus.reputation.database import Database

SHA = "a" * 40
DURATION = 3.0
CAPACITY = 4096
busy: list[int] = []


class Meter(sqlite3.Connection):
    def execute(self, sql: str, parameters: Any = (), /) -> sqlite3.Cursor:
        try:
            return super().execute(sql, parameters)
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", 0) & 255 in (
                sqlite3.SQLITE_BUSY,
                sqlite3.SQLITE_LOCKED,
            ):
                busy.append(1)
            raise


def rss() -> int:
    return int(Path("/proc/self/status").read_text().split("VmRSS:")[1].split()[0])


def bus_for(db: Database) -> MessageBus:
    return MessageBus(
        db,
        AgentRegistry(),
        InboxManager(db),
        project_id="load",
        project_root=Path(db.db_path).parent,
    )


def payload(index: int, key: str) -> dict[str, str]:
    return dict(
        implementation=f"i{index}",
        revision=f"handoff-{index}",
        sha=SHA,
        verdict="approve",
        reason="Synthetic Odoo subtotal",
        author="bob",
        operation_key=key,
    )


async def template(path: Path, history: int) -> list[str]:
    db = Database(str(path), project_id="load")
    await db.initialize()
    try:
        bus = bus_for(db)
        tokens = [(await bus.sessions.create("bob"))["token"] for _ in range(32)]
        with closing(sqlite3.connect(path)) as c, c:
            for n in range(-history, CAPACITY):
                i, r = f"i{n}", f"r{n}"
                c.executemany(
                    "INSERT INTO tasks(task_id,title,owner,status,created_at,updated_at,independent_from) VALUES(?,?,?,?,'0','0',?)",
                    [
                        (i, i, "dev", "in_review", "[]"),
                        (r, r, "bob", "in_progress", json.dumps([i])),
                    ],
                )
                c.execute("INSERT INTO exclusive_mandates VALUES(?,?,'lead','0')", (r, i))
                c.execute(
                    "INSERT INTO runtime_attempts(attempt_id,task_id,idempotency_key,state,external_ref,updated_at,candidate_sha) VALUES(?,?,?,'completed','mcp:dev','0',?)",
                    (f"handoff-{n}", i, i, SHA),
                )
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=bus.app),
            base_url="http://fixture",
            headers={"Authorization": "Bearer " + tokens[0]},
        ) as client:
            for n in range(-history, 0):
                (
                    await client.post(f"/exclusive/r{n}/verdict", json=payload(n, str(n)))
                ).raise_for_status()
        return tokens
    finally:
        await db.close()


async def measure(
    root: Path,
    src: Path,
    tokens: list[str],
    history: int,
    width: int,
    mode: str,
    protected: bool,
    duration: float,
) -> dict[str, Any]:
    path = root / "bus.db"
    wal = Path(str(path) + "-wal")
    with closing(sqlite3.connect(src)) as source, closing(sqlite3.connect(path)) as dest:
        source.backup(dest)
    if protected:
        witness = root / "independent" / "checkpoint"
        witness.parent.mkdir(mode=0o700)
        administer(path, witness, "enroll")
        os.environ["AGENT_BUS_E4_WITNESS"] = str(witness)
    else:
        os.environ.pop("AGENT_BUS_E4_WITNESS", None)
    db = Database(str(path), project_id="load")
    await db.initialize()
    results: Counter[str] = Counter()
    times: list[float] = []
    ticket = count()
    connect = sqlite3.connect

    def instrument(*args: Any, **kwargs: Any) -> sqlite3.Connection:
        return connect(*args, **kwargs, factory=Meter)

    try:
        bus = bus_for(db)
        async with AsyncExitStack() as stack:
            clients = [
                await stack.enter_async_context(
                    httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=bus.app, raise_app_exceptions=False),
                        base_url="http://fixture",
                        headers={"Authorization": "Bearer " + token},
                    )
                )
                for token in tokens[:width]
            ]
            for client in clients:
                (await client.get("/health")).raise_for_status()
            with closing(connect(path)) as c:
                c.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
                page = c.execute("PRAGMA page_size").fetchone()[0]
                initial = c.execute("PRAGMA page_count").fetchone()[0]
            busy.clear()
            initial_rss = peak = rss()
            wal_peak = 0

            async def monitor() -> None:
                nonlocal peak, wal_peak
                while True:
                    peak = max(peak, rss())
                    wal_peak = max(wal_peak, wal.stat().st_size if wal.exists() else 0)
                    await asyncio.sleep(0.05)

            async def run(client: httpx.AsyncClient) -> None:
                while time.perf_counter() < start + duration:
                    seq = next(ticket)
                    read = mode == "mixed" and seq % 4 != 0
                    n = 0 if mode == "same" else seq // 4 if mode == "mixed" else seq
                    assert n < CAPACITY
                    url = f"/exclusive/r{n}"
                    then = time.perf_counter()
                    if read:
                        reply = await client.get(url)
                    else:
                        reply = await client.post(url + "/verdict", json=payload(n, str(seq)))
                    times.append((time.perf_counter() - then) * 1000)
                    results[("read" if read else "write") + str(reply.status_code)] += 1

            sampler = asyncio.create_task(monitor())
            try:
                with patch("sqlite3.connect", instrument):
                    cpu = time.process_time()
                    start = time.perf_counter()
                    await asyncio.gather(*(run(client) for client in clients))
                    elapsed = time.perf_counter() - start
                    used = time.process_time() - cpu
            finally:
                sampler.cancel()
                await asyncio.gather(sampler, return_exceptions=True)
            with closing(connect(path)) as c:
                growth = (c.execute("PRAGMA page_count").fetchone()[0] - initial) * page
                assert (
                    c.execute("SELECT count(*) FROM exclusive_decisions").fetchone()[0]
                    == history + results["write200"]
                )
                assert (
                    c.execute(
                        "SELECT count(*) FROM audit_log WHERE action='exclusive_verdict'"
                    ).fetchone()[0]
                    == history + results["write200"]
                )
                assert (
                    c.execute("SELECT count(*) FROM tasks WHERE status='done'").fetchone()[0]
                    == history + results["write200"]
                )
                if mode == "same":
                    assert results["write200"] == 1
                wal_peak = max(wal_peak, wal.stat().st_size)
    finally:
        await db.close()
    restart = time.perf_counter()
    fresh = Database(str(path), project_id="load")
    await fresh.initialize()
    try:
        hub = bus_for(fresh)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=hub.app), base_url="http://fixture"
        ) as probe:
            (await probe.get("/health")).raise_for_status()
        recovery = 1000 * (time.perf_counter() - restart)
    finally:
        await fresh.close()
    times.sort()
    errors = sum(
        v
        for k, v in results.items()
        if k not in ("read200", "write200") and not (mode == "same" and k == "write409")
    )
    return dict(
        history=history,
        clients=width,
        mode=mode,
        protected=protected,
        seconds=round(elapsed, 3),
        requests=len(times),
        statuses=results,
        errors=errors,
        busy=len(busy),
        ops_s=round(len(times) / elapsed, 2),
        **{f"p{p}_ms": round(times[math.ceil(len(times) * p / 100) - 1], 2) for p in (50, 95, 99)},
        db_growth=growth,
        wal_peak=wal_peak,
        cpu_s=round(used, 3),
        cpu_pct=round(used * 100 / elapsed, 1),
        rss_start_kib=initial_rss,
        rss_peak_kib=peak,
        recovery_ms=round(recovery, 2),
    )


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--controls",
        action="store_true",
        help="Add intermediate baselines and sustained paired runs.",
    )
    extra = parser.parse_args().controls
    os.environ.pop("AGENT_BUS_E4_WITNESS", None)
    os.environ["AGENT_BUS_ALLOW_UNSIGNED"] = "0"
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for history in (0, 128):
            src = root / f"template-{history}.db"
            tokens = await template(src, history)
            for width in (4, 8, 16) if extra else (1, 4, 8, 16, 32):
                for protected in (
                    (False,) if extra else (False, True) if width in (1, 32) else (True,)
                ):
                    for mode in ("independent", "same", "mixed"):
                        with tempfile.TemporaryDirectory(dir=root) as case:
                            print(
                                json.dumps(
                                    await measure(
                                        Path(case),
                                        src,
                                        tokens,
                                        history,
                                        width,
                                        mode,
                                        protected,
                                        DURATION,
                                    )
                                ),
                                flush=True,
                            )
            if extra and history == 128:
                for protected in (False, True):
                    with tempfile.TemporaryDirectory(dir=root) as case:
                        result = await measure(
                            Path(case), src, tokens, history, 8, "mixed", protected, 30.0
                        )
                        print(json.dumps(result), flush=True)
            os.environ.pop("AGENT_BUS_E4_WITNESS", None)


if __name__ == "__main__":
    asyncio.run(main())
