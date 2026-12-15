"""E1: bytes, Git index and authority are observed independently."""

import asyncio
import hashlib
import shutil
import subprocess
import sys

from agent_bus.core.artifacts import ArtifactStore
from lab import series


def git(path, *args):
    return subprocess.check_output(["git", *args], cwd=path)


def observe_tree(path):
    files = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in path.iterdir() if f.is_file()
    }
    return files, git(path, "ls-files", "--stage")


def matches(before, after):
    return sorted(n for n in before.keys() | after.keys() if before.get(n) != after.get(n))


async def observe(lab, case):
    await lab.task()
    path = lab.root / "area"
    path.mkdir()
    git(path, "init", "-q")
    for name in ["view.xml", "removed", "old"]:
        (path / name).write_text("initial")
    git(path, "add", ".")
    base = git(path, "write-tree").strip()
    # No commit or final handoff. The writer exits before the successor starts.
    writer = subprocess.Popen(
        [
            sys.executable,
            "-c",
            """
from pathlib import Path
import subprocess, os
Path('old').rename('renamed')
Path('removed').unlink()
Path('view.xml').write_text('<staged/>')
subprocess.run(['git','add','view.xml'],check=True)
Path('view.xml').write_text('<working/>')
Path('new').write_text('synthetic')
Path('binary').write_bytes(bytes([0,255,19]))
print('ready', flush=True)
input()
os._exit(17)
""",
        ],
        cwd=path,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    lab.stack.callback(stop, writer)
    assert writer.stdout.readline() == b"ready\n"
    files, index = observe_tree(path)
    assert set(files) == {"view.xml", "new", "binary", "renamed"}
    assert (path / "view.xml").read_text() == "<working/>"
    assert git(path, "write-tree").strip() != base
    assert git(path, "show", ":view.xml") == b"<staged/>"
    store = ArtifactStore(lab.db, lab.bus.project_id)
    if case in ("explicit", "missing"):
        # Explicit participant action. Only actual file bytes, no synthetic recovery manifest.
        for f in sorted(path.iterdir()):
            if f.is_file():
                item = await store.publish(
                    task_id="T1",
                    producer="alice",
                    kind="structured-data",
                    media_type="application/octet-stream",
                    content=f.read_bytes(),
                    summary=f.name,
                )
                if case == "missing" and f.name == "binary":
                    (lab.root / "artifacts" / lab.bus.project_id / item.artifact_id).unlink()
    writer.communicate(b"exit\n", timeout=5)
    assert writer.returncode == 17
    if case in ("lost", "explicit", "missing"):
        shutil.rmtree(path)
    if case == "corrupt":
        (path / "binary").write_bytes(bytes([0, 255, 18]))
    await lab.transfer()
    current = (await lab.b.get("/tasks/T1")).raise_for_status().json()
    owner = current["owner"]
    recovered, after = observe_tree(path) if path.exists() else ({}, None)
    local = matches(files, recovered)
    http = []
    for meta in (await lab.b.get("/tasks/T1/artifacts")).raise_for_status().json():
        r = await lab.b.get("/artifacts/" + meta["artifact_id"] + "/content")
        http.append(r.status_code)
        if r.status_code == 200:
            recovered[meta["summary"]] = hashlib.sha256(r.content).hexdigest()
    # The comparator never supplies bytes or a path to the successor.
    delta = matches(files, recovered)
    if case == "corrupt":
        assert delta == ["binary"]
    delivery = None
    if path.exists() and owner == "bob":
        (path / "next").write_text("next authorized step")
        r = await lab.b.post(
            "/tasks/T1/artifacts",
            json={"kind": "structured-data", "content": {"step": (path / "next").read_text()}},
        )
        delivery = r.status_code
    return dict(
        delta=delta,
        local=local,
        index=after == index,
        area=path.exists(),
        unstaged=path.exists() and (path / "view.xml").read_bytes() == b"<working/>",
        deleted=path.exists() and not (path / "removed").exists(),
        renamed=path.exists() and not (path / "old").exists() and (path / "renamed").exists(),
        http=http,
        owner=owner,
        step=delivery,
    )


def stop(writer):
    if writer.poll() is None:
        writer.kill()
        writer.wait()


if __name__ == "__main__":
    asyncio.run(series(["reopen", "lost", "explicit", "missing", "corrupt"], observe))
