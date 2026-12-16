"""Run Git, the authenticated bus, review, isolated tests and decision without inference."""

import json
import shutil
import time

from click.testing import CliRunner
import pytest

from agent_bus import ticket as jobs, ticket_runtime as runtime
from agent_bus.cli import tickets
from agent_bus.cli.main import app


@pytest.fixture
def project(tmp_path, monkeypatch):
    repo = tmp_path / "project"
    repo.mkdir()
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(repo)
    jobs.git(repo, "init", "-b", "main")
    (repo / "calc.py").write_text("def value():\n    return 0\n")
    (repo / "test_calc.py").write_text(
        "from calc import value\ndef test_value(): assert value()==2\n"
    )
    (repo / "AGENTS.md").write_text("Do not change the signature")
    jobs.git(repo, "add", ".")
    jobs.git(repo, "commit", "-m", "base")
    monkeypatch.setattr(runtime, "invoke", lambda *_: pytest.fail("unexpected inference"))
    return repo


def response(data):
    return dict(
        modelUsage={runtime.MODEL: {}},
        usage=dict(
            input_tokens=7,
            output_tokens=2,
            cache_creation_input_tokens=1,
            cache_read_input_tokens=0,
        ),
        total_cost_usd=0.01,
        result=json.dumps(data),
    )


def test_plan_and_consent(project, monkeypatch):
    config = project.parent / "xdg"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    (config / "git").mkdir(parents=True)
    (config / "git/ignore").write_text("local-only\n")
    (project / "local-only").touch()
    cli = CliRunner()
    result = cli.invoke(app, ["resolver", "Corrige calc.py", "--plan"])
    assert (
        result.exit_code == 0 and "AGENTS.md" in result.output and "test_calc.py" in result.output
    )
    monkeypatch.setattr(runtime, "preflight", lambda: None)
    result = cli.invoke(app, ["resolver", "Corrige calc.py"], input="n\n")
    assert result.exit_code != 0 and not tickets.location()[1].exists()
    (project / "dirty").touch()
    assert cli.invoke(app, ["resolver", "Fix", "--plan"]).exit_code != 0


@pytest.mark.skipif(not shutil.which("bwrap"), reason="Linux bubblewrap required")
def test_correction_and_decision(project, monkeypatch):
    d = jobs.plan(project, "Corrige calc.py", (), ())
    _, home = tickets.location()
    folder = home / "abc123"
    folder.mkdir(parents=True)
    (home / "current").write_text(folder.name)
    d["started"] = time.time()
    calls = []

    def fake(prompt, timeout):
        calls.append(prompt)
        assert "Do not change the signature" in prompt and timeout <= 300
        if len(calls) == 1:
            return response(
                dict(
                    cause="constant",
                    solution="change",
                    risks="none",
                    edits=[dict(path="calc.py", old="return 0", new="return 1")],
                )
            )
        if len(calls) == 2:
            assert "return 1" in prompt and "insufficient" in prompt
            return response(dict(verdict="changes_requested", reason="must equal two", risks="bad"))
        if len(calls) == 3:
            assert "must equal two" in prompt
            return response(
                dict(
                    cause="constant",
                    solution="two",
                    risks="none",
                    edits=[
                        dict(path="calc.py", old="return 1", new="return 2"),
                        dict(
                            path="test_calc.py", old="", new="\ndef test_more(): assert value()>0\n"
                        ),
                    ],
                )
            )
        return response(dict(verdict="approve", reason="ok", risks="limited"))

    monkeypatch.setattr(runtime, "invoke", fake)
    import asyncio

    asyncio.run(jobs.execute(folder, d))
    jobs.save(folder, d)
    assert len(calls) == 4 and d["spent"] == 40 and d["state"] == "pendiente de decisión"
    assert d["verification"]["result"]["original"]["tests"] == 1
    assert d["verification"]["result"]["suite"]["tests"] == 2
    assert d["reports"][0]["sha"] != d["sha"] and d["verification"]["current"]
    assert jobs.git(project, "rev-parse", "HEAD") == d["base"] and not jobs.git(
        project, "status", "--porcelain"
    )
    cli = CliRunner()
    assert "must equal two" in cli.invoke(app, ["ticket"]).output
    (project / "dirty").touch()
    assert cli.invoke(app, ["ticket", "aceptar"]).exit_code != 0
    (project / "dirty").unlink()
    result = cli.invoke(app, ["ticket", "aceptar"])
    assert result.exit_code == 0 and jobs.load(folder)["state"] == "aceptado", result.output
    assert cli.invoke(app, ["ticket", "rechazar"]).exit_code != 0


def test_safety_and_abandonment(project, monkeypatch):
    d = jobs.plan(project, "Fix", (), ())
    for path in ("../outside", "test_calc.py", "AGENTS.md"):
        with pytest.raises(ValueError):
            jobs.apply_edits(project, d, dict(edits=[dict(path=path, old="a", new="b")]))
    folder = tickets.location()[1] / "one"
    folder.mkdir(parents=True)
    (folder.parent / "current").write_text(folder.name)
    d.update(started=time.time(), spent=100001)
    with pytest.raises(ValueError, match="Saldo"):
        jobs.turn(folder, d, "dev", project, "")
    jobs.save(folder, d)
    monkeypatch.setattr(jobs, "notify", lambda *_: None)
    cli = CliRunner()
    assert "interrumpido" in cli.invoke(app, ["ticket"]).output
    assert cli.invoke(app, ["ticket", "aceptar"]).exit_code != 0
    assert cli.invoke(app, ["ticket", "rechazar"]).exit_code == 0


def test_overrun_persisted_before_edits(project, tmp_path, monkeypatch):
    d = jobs.plan(project, "Fix", (), ())
    d.update(started=time.time(), round=1)
    result = response({})
    result["usage"]["input_tokens"] = runtime.BUDGET
    monkeypatch.setattr(runtime, "invoke", lambda *_: result)
    with pytest.raises(ValueError, match="superior"):
        jobs.turn(tmp_path, d, "dev", project, "")
    assert jobs.load(tmp_path)["spent"] > runtime.BUDGET
    assert not jobs.git(project, "status", "--porcelain")


def test_detached_cli(project, tmp_path, monkeypatch):
    """Exercise the shipped entry point, process lock and sandbox with a fake binary."""
    if not shutil.which("bwrap"):
        pytest.skip("requires bubblewrap")
    import os
    import subprocess
    import sys
    from pathlib import Path

    cli = Path(sys.executable).parent / "agent-bus"
    if not cli.is_file():
        pytest.skip("requires installed CLI")
    fake = tmp_path / "claude"
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude/.credentials.json").write_text("{}")
    implement = response(
        dict(
            cause="constant",
            solution="two",
            risks="limited",
            edits=[
                dict(path="calc.py", old="return 0", new="return 2"),
                dict(
                    path="test_calc.py",
                    old="",
                    new="\nimport pytest\n\ndef test_extra():\n    assert value()==pytest.approx(2)\n",
                ),
            ],
        )
    )
    review = response(dict(verdict="approve", reason="ok", risks="limited"))
    fake.write_text(
        "#!/bin/sh\n"
        + """
if [ "$1" = auth ]; then echo '{"loggedIn":true,"apiProvider":"firstParty"}'; exit; fi
if grep -q 'Revisa independientemente'; then
printf '%s' '"""
        + json.dumps(review)
        + """'
else
printf '%s' '"""
        + json.dumps(implement)
        + """'
fi
"""
    )
    fake.chmod(0o700)
    env = dict(HOME=str(tmp_path), PATH=str(tmp_path) + ":" + os.defpath)

    def run(*args):
        return subprocess.run([cli, *args], capture_output=True, text=True, env=env, timeout=20)

    result = run("resolver", "Corrige calc.py", "--autorizar")
    assert result.returncode == 0, result.stderr
    folder = tickets.latest(tickets.location()[1])
    assert folder
    deadline = time.monotonic() + 20
    while not (folder / "aviso.txt").exists() and time.monotonic() < deadline:
        time.sleep(0.1)
    assert "pendiente de decisión" in run("ticket").stdout, jobs.load(folder)
    assert run("resolver", "Otro cambio", "--autorizar").returncode != 0
    original = jobs.load(folder)
    fix = response(
        dict(
            cause="late import",
            solution="move",
            risks="limited",
            move=dict(
                path="test_calc.py", statement="import pytest", before="from calc import value"
            ),
        )
    )
    fake.write_text(fake.read_text().replace(json.dumps(implement), json.dumps(fix)))
    result = run(
        "ticket", "corregir", "Mover el import al principio", "--solo-importaciones", "--autorizar"
    )
    assert result.returncode == 0, result.stderr
    current = tickets.latest(tickets.location()[1])
    assert current and current != folder
    deadline = time.monotonic() + 20
    while not (current / "aviso.txt").exists() and time.monotonic() < deadline:
        time.sleep(0.1)
    updated = jobs.load(current)
    assert updated["state"] == "pendiente de decisión", updated.get("error")
    assert original == jobs.load(folder) and updated["spent"] == 40
    assert original["supervisor"]["sid"] != original["launcher"]["sid"]
    assert updated["supervisor"]["pid"] == updated["supervisor"]["sid"]
    assert updated["notice_finished"] >= updated["ended"]
    assert updated["started"] == original["started"]
    assert updated["request"] == "Mover el import al principio"
    assert updated["reports"][:2] == original["reports"]
    assert updated["verification"]["result"]["suite"]["ruff"]["exit"] == 0
    assert updated["resolution"] != original["resolution"]
    assert jobs.git(current / "dev", "rev-parse", "HEAD^") == original["sha"]
    assert original["sha"] in run("ticket", "anterior").stdout
    assert run("ticket", "corregir", "again", "--autorizar").returncode != 0
    assert run("ticket", "aceptar").returncode == 0
    assert not jobs.git(project, "status", "--porcelain")


def test_return_limits_and_scope(project, tmp_path):
    d = jobs.plan(project, "Fix", (), ())
    d.update(
        state="pendiente de decisión",
        round=1,
        started=time.time(),
        spent=60001,
        reports=[dict(tokens=50000), dict(tokens=10001)],
    )
    with pytest.raises(ValueError, match="Saldo"):
        tickets.correct(tmp_path, tmp_path, d, 0, "Revisar", True, True)
    d.update(
        spent=20, reports=[dict(tokens=10), dict(tokens=10)], started=time.time() - runtime.LIMIT
    )
    with pytest.raises(ValueError, match="Plazo"):
        tickets.correct(tmp_path, tmp_path, d, 0, "Revisar", True, True)
    with pytest.raises(ValueError, match="Solo se permite"):
        jobs.move_import(project, d, dict(move=dict(path="calc.py")))
    assert not jobs.git(project, "status", "--porcelain")
