"""Process completion, Git evidence and a synthetic destination are independent."""

import subprocess
import sys

import pytest
import pytest_asyncio

from agent_bus.core.reviews import ReviewLog
from agent_bus.core.tasks import TaskManager
from agent_bus.reputation.database import Database
from agent_bus.runtimes.external import ExternalCommandRuntime
from agent_bus.runtimes.protocol import RuntimeStartRequest

pytestmark = pytest.mark.asyncio


def git(work, *args):
    return subprocess.check_output(["git", *args], cwd=work, text=True).strip()


@pytest_asyncio.fixture
async def lab(tmp_path, monkeypatch):
    work = tmp_path / "workspace"
    work.mkdir()
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(key, raising=False)
    db = Database(str(tmp_path / "local.db"))
    await db.initialize()
    try:
        await TaskManager(db).create("T", "Synthetic")
        yield db, work
    finally:
        await db.close()


async def launch(db, work, script="pass"):
    runtime = ExternalCommandRuntime(db, [sys.executable, "-c", script])
    session = await runtime.start(RuntimeStartRequest("att", "T", "key", "agent", str(work)))
    return runtime, session


@pytest.mark.parametrize("unborn", [False, True], ids=["no-repository", "unborn"])
async def test_success_without_head(lab, unborn):
    db, work = lab
    if unborn:
        git(work, "init", "-q")
    runtime, session = await launch(db, work)
    result = await runtime.wait(session, 10)
    assert result.state == result.outcome == "completed"
    assert result.candidate_sha is None
    assert await runtime.status(session) == result
    assert not await ReviewLog(db).list_for_task("T")
    assert (await TaskManager(db).get("T")).status.value == "pending"


def initialized(work):
    git(work, "init", "-q")
    git(work, "config", "user.name", "Synthetic")
    git(work, "config", "user.email", "synthetic@example.invalid")
    git(work, "config", "commit.gpgSign", "false")
    git(work, "commit", "--allow-empty", "-qm", "base")
    return git(work, "rev-parse", "HEAD")


@pytest.mark.parametrize("change", [False, True], ids=["unchanged", "candidate"])
async def test_success_with_head(lab, change):
    db, work = lab
    base = initialized(work)
    script = (
        "from pathlib import Path; import subprocess; Path('x').write_text('change'); "
        "subprocess.check_call(['git','add','x']); subprocess.check_call(['git','commit','-qm','candidate'])"
    )
    runtime, session = await launch(db, work, script if change else "pass")
    result = await runtime.wait(session, 10)
    assert result.state == result.outcome == "completed"
    assert result.candidate_sha == git(work, "rev-parse", "HEAD")
    assert (result.candidate_sha != base) == change
    (review,) = await ReviewLog(db).list_for_task("T")
    assert review.sha == result.candidate_sha and review.evidence["attempt_id"] == "att"


async def test_inspection_exception_visible(lab, monkeypatch):
    db, work = lab
    initialized(work)

    async def unavailable(*args):
        raise OSError("inspection unavailable")

    monkeypatch.setattr(ExternalCommandRuntime, "_diff", unavailable)
    runtime, session = await launch(db, work)
    with pytest.raises(OSError, match="inspection unavailable"):
        await runtime.wait(session, 10)
    assert runtime._processes["att"].returncode == 0
    assert not await ReviewLog(db).list_for_task("T")


@pytest.mark.parametrize("effect", [False, True], ids=["error", "response-lost"])
async def test_exit_code_cannot_establish_external_effect(lab, effect):
    db, work = lab
    journal = work.parent / "destination"
    command = (
        "from pathlib import Path; Path('../destination').write_text('applied'); " if effect else ""
    )
    runtime, session = await launch(db, work, command + "raise SystemExit(7)")
    result = await runtime.wait(session, 10)
    assert result.state == result.outcome == "failed"
    assert result.candidate_sha is None and journal.exists() == effect
    if effect:
        assert journal.read_text() == "applied"
    assert not await ReviewLog(db).list_for_task("T")
    assert (await TaskManager(db).get("T")).status.value == "pending"
