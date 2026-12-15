"""Isolated characterization only. Run as scripts, outside pytest discovery."""

import asyncio
import json
import os
import tempfile
import traceback
from contextlib import AsyncExitStack
from pathlib import Path

import httpx

from agent_bus.core.bus import MessageBus
from agent_bus.core.inbox import InboxManager
from agent_bus.core.registry import AgentRegistry
from agent_bus.reputation.database import Database


class Lab:
    def __init__(self, root, db, stack):
        self.root = root
        self.db = db
        self.stack = stack
        self.bus = MessageBus(
            db, AgentRegistry(), InboxManager(db), project_id="synthetic", project_root=root
        )

    async def client(self, name, role="agent", session=None):
        session = session or await self.bus.sessions.create(name, role=role)
        client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.bus.app),
            base_url="http://fixture",
            headers={"Authorization": "Bearer " + session["token"]},
        )
        await self.stack.enter_async_context(client)
        return client, session

    async def task(self):
        await self.bus.tasks.create("T1", "Complete synthetic XML", owner="alice")
        self.a, self.sa = await self.client("alice")
        self.b, self.sb = await self.client("bob")
        self.admin, _ = await self.client("operator", "admin")

    async def transfer(self):
        r = await self.admin.post("/tasks/T1/reassign", json={"new_owner": "bob"})
        assert r.status_code == 200 and r.json()["owner"] == "bob", r.status_code

    async def deliver(self, client, sha):
        return await client.post(
            "/coordination/handoff",
            json={
                "task_id": "T1",
                "to_agent": "operator",
                "operation_key": "delivery",
                "summary": "Synthetic candidate",
                "candidate_sha": sha,
                "validation_commands": ["synthetic check"],
                "validation_summary": "Observed locally",
            },
        )


async def series(cases, observe):
    if os.environ.get("AGENT_BUS_ALLOW_UNSIGNED") != "0" or not __debug__:
        raise RuntimeError("Use the isolated environment documented in report 12")
    rows = []
    for case in cases:
        for rep in range(1, 4):
            row = {"case": case, "rep": rep}
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    async with AsyncExitStack() as stack:
                        root = Path(tmp)
                        db = Database(str(root / "bus.db"))
                        await db.initialize()
                        stack.push_async_callback(db.close)
                        lab = Lab(root, db, stack)
                        row["obs"] = await asyncio.wait_for(observe(lab, case), 30)
            except Exception:
                row["error"] = traceback.format_exc(limit=4)
            rows.append(row)
    print(json.dumps(rows, sort_keys=True))
