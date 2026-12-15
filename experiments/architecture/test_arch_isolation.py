"""Two real writers gated by pipes. The parent observes both the bus and the file."""

import asyncio
import os
import subprocess
import sys

from lab import series

WRITER = """
import sys
with open(sys.argv[1], "r+b", buffering=0) as f:
    print("open", flush=True)
    for line in sys.stdin:
        f.seek(0)
        f.write(line.strip().encode())
        print("written", flush=True)
"""


def writer(lab, path):
    p = lab.stack.enter_context(
        subprocess.Popen(
            [sys.executable, "-c", WRITER, str(path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
    )
    lab.stack.callback(p.stdin.close)
    assert p.stdout.readline().strip() == "open"
    return p


def write(p, data):
    print(data, file=p.stdin, flush=True)
    assert p.stdout.readline().strip() == "written"


async def observe(lab, case):
    await lab.task()
    target, old = lab.root / "active", lab.root / "prior"
    target.write_text("0")
    if case in ("separate", "independent"):
        old.write_text("0")
    else:
        os.link(target, old)
    a, b = writer(lab, old), writer(lab, target)

    async def reserve(client, key):
        return await client.post(
            "/coordination/prepare-edit", json={"paths": ["active"], "operation_key": key}
        )

    first = await reserve(lab.a, "initial")
    assert first.status_code == 200
    await lab.transfer()
    if case in ("expired", "independent"):
        start = lab.bus.locks._clock()
        lab.bus.locks._clock = lambda: start + 301
    reservation = await reserve(lab.b, "next")
    events = []

    def record(actor, proc, value):
        write(proc, value)
        events.append([actor, target.read_text()])

    if case == "before":
        record("A", a, "A")
    record("B", b, "B")
    if case == "delivered":
        delivery = await lab.deliver(lab.b, "b" * 40)
        assert delivery.status_code == 200, delivery.status_code
    if case not in ("before", "no_return"):
        record("A", a, "A")
    if case == "undo":
        record("B", b, "B")
    handoff = await lab.deliver(lab.a, "a" * 40)
    close = await lab.a.post("/tasks/T1/done", json={"agent_id": "alice"})
    current = await lab.bus.tasks.get("T1")
    intrusion = ["A", "A"] in events
    if case == "undo":
        assert intrusion and target.read_text() == "B"
    return dict(
        events=events,
        intrusion=intrusion,
        reserve=reservation.status_code,
        old_handoff=handoff.status_code,
        old_close=close.status_code,
        owner=current.owner,
        state=current.status.value,
        prior=old.read_text(),
    )


if __name__ == "__main__":
    asyncio.run(
        series(
            [
                "no_return",
                "separate",
                "independent",
                "before",
                "after",
                "expired",
                "delivered",
                "undo",
            ],
            observe,
        )
    )
