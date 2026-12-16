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

    def wait_for_notice(path):
        # The supervisor writes aviso.txt before the desktop request completes.
        deadline = time.monotonic() + 20
        while "notice_finished" not in jobs.load(path) and time.monotonic() < deadline:
            time.sleep(0.1)
        assert (path / "aviso.txt").exists() and "notice_finished" in jobs.load(path)

    wait_for_notice(folder)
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
    wait_for_notice(current)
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


@pytest.mark.parametrize(
    ("verdict", "recover"),
    [
        ("approve", False),
        ("changes_requested", False),
        ("approve", True),
        ("changes_requested", True),
    ],
)
def test_successor_limits_preserve_parent(project, monkeypatch, verdict, recover):
    from agent_bus import ticket_odoo as o

    for path, source in [
        (
            o.SOURCE,
            "class Demo:\n    def action_generate_template(self): return 'PRIVATE_TEMPLATE'\n    def action_import(self): return 0\n",
        ),
        (o.TEST, "def test_original(): pass\n"),
    ]:
        file = project / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(source)
    jobs.git(project, "add", ".")
    jobs.git(project, "commit", "-m", "inventory")
    monkeypatch.setattr(o, "BASE", jobs.git(project, "rev-parse", "HEAD"))
    home = tickets.ticket_home(project)
    parent = home / "origin"
    parent.mkdir(parents=True)
    (home / "current").write_text(parent.name)
    jobs.git(parent, "clone", "--no-local", str(project), "target")
    target = parent / "target"
    jobs.git(target, "checkout", "-b", "topic")
    jobs.git(target, "commit", "--allow-empty", "-m", "candidate")
    monkeypatch.setattr(o, "PARENT", jobs.git(target, "rev-parse", "HEAD"))
    monkeypatch.setattr(o, "check_environment", lambda *a, **kw: project)
    old = jobs.plan(project, "inventory", (o.SOURCE,), (o.TEST,))
    old.update(
        inventory18=True,
        sha=o.PARENT,
        state="pendiente de decisión",
        spent=116488,
        started=time.time(),
    )
    jobs.save(parent, old)
    original = (parent / "ticket.json").read_bytes()
    cli = CliRunner()
    prepared = cli.invoke(app, ["ticket", "preparar-sucesor"])
    assert prepared.exit_code == 0, prepared.output
    repo = tickets.prepare_successor(parent, old)
    assert str(repo) in prepared.output
    assert not jobs.git(repo, "remote")
    monkeypatch.chdir(repo)
    draft = tickets.latest(tickets.ticket_home(repo))
    d = jobs.load(draft)
    assert jobs.budget(d) == 80000 and not d["spent"] and "started" not in d
    for action in ("iniciar", "aceptar", "rechazar", "corregir"):
        assert cli.invoke(app, ["ticket", action]).exit_code != 0
    monkeypatch.setattr(runtime, "preflight", lambda: None)
    calls = []

    def invoke(prompt, timeout):
        assert "PRIVATE_TEMPLATE" not in json.loads(prompt.split("\n", 1)[1])["files"][o.SOURCE]
        assert "Do not change the signature" in prompt
        calls.append(prompt)
        if len(calls) == 1:
            return response(
                dict(
                    cause="x",
                    solution="y",
                    risks="z",
                    edits=[
                        dict(path=o.SOURCE, old="return 0", new="return 1"),
                        dict(path=o.TEST, old="", new="\ndef test_more(): pass\n"),
                    ],
                )
            )
        payload = json.loads(prompt.split("\n", 1)[1])
        assert payload["files_version"] == "base" and "return 0" in payload["files"][o.SOURCE]
        assert payload["diff"] == jobs.load(draft)["diff"] and "return 1" in payload["diff"]
        return response(dict(verdict=verdict, reason="review", risks="none"))

    monkeypatch.setattr(runtime, "invoke", invoke)
    monkeypatch.setattr(
        jobs,
        "run_suite",
        lambda root, data: dict(
            status="passed",
            summary="fixture",
            failures=[],
            tests=110,
            independent=True,
            command=["odoo-bin"],
            ruff=dict(exit=0, command=["ruff", *data["changed"]]),
        ),
    )

    def fake_start(folder, data, fd):
        data.setdefault("started", time.time())
        jobs.save(folder, data)
        monkeypatch.setattr(jobs, "notify", lambda *_: "fixture")
        jobs.supervise(folder)

    monkeypatch.setattr(tickets, "start", fake_start)
    jobs.save(parent, {**old, "state": "rechazado"})
    assert cli.invoke(app, ["ticket", "iniciar", "--autorizar"]).exit_code != 0
    jobs.save(parent, old)
    real_prompt = jobs.build_prompt

    def broken_prompt(data, actor, workspace, feedback):
        if actor == "bob" and data.get("revision"):
            raise ValueError("Contexto del sucesor excesivo.")
        return real_prompt(data, actor, workspace, feedback)

    if recover:
        monkeypatch.setattr(jobs, "build_prompt", broken_prompt)
    run = cli.invoke(app, ["ticket", "iniciar", "--autorizar"])
    assert run.exit_code == 0, run.output
    d = jobs.load(draft)
    if recover:
        assert len(calls) == 1 and d["state"] == "bloqueado" and d["spent"] == 10
        monkeypatch.setattr(jobs, "build_prompt", real_prompt)
        before = (draft / "ticket.json").read_bytes()
        recorded = (draft / "bus.db").read_bytes()
        dry = cli.invoke(app, ["ticket", "recuperar"])
        assert dry.exit_code == 0 and d["sha"] in dry.output, dry.output
        assert (
            before == (draft / "ticket.json").read_bytes()
            and recorded == (draft / "bus.db").read_bytes()
        )
        assert cli.invoke(app, ["ticket", "reanudar-revision"]).exit_code != 0
        resume = ["ticket", "reanudar-revision", "--autorizar"]
        for change in (
            dict(uncertain=True),
            dict(spent=11),
            dict(rules=["private"]),
            dict(max_calls=3),
            dict(started=time.time() + 500),
            dict(started=time.time() - runtime.LIMIT),
            dict(sha="a" * 40),
        ):
            jobs.save(draft, {**d, **change})
            assert cli.invoke(app, resume).exit_code != 0
        jobs.save(draft, d)
        patch = draft / "entrega-1.patch"
        saved = patch.read_bytes()
        patch.write_text("bad")
        assert cli.invoke(app, resume).exit_code != 0
        patch.write_bytes(saved)
        assert len(calls) == 1
        resumed = cli.invoke(app, resume)
        assert resumed.exit_code == 0, resumed.output
        after = jobs.load(draft)
        assert after["started"] == d["started"] and after["sha"] == d["sha"]
        assert after["revision"] == d["revision"] and after["reports"][0] == d["reports"][0]
        assert cli.invoke(app, resume).exit_code != 0
        d = after
    assert len(calls) == 2 and d["spent"] == 20, d
    if verdict == "approve":
        assert d["state"] == "pendiente de decisión", d.get("error")
        assert d["verification"]["result"]["original"]["independent"]
        assert "corregir" not in cli.invoke(app, ["ticket"]).output
    else:
        assert d["state"] == "bloqueado" and "no quedan entregas" in d["error"]
    assert not (draft / "entrega-2.patch").exists()
    with pytest.raises(ValueError, match="Secuencia"):
        jobs.turn(draft, d, "dev", repo, "")
    assert cli.invoke(app, ["ticket", "iniciar", "--autorizar"]).exit_code != 0
    with pytest.raises(ValueError, match="ronda"):
        tickets.correct(
            home, draft, {**d, "state": "pendiente de decisión"}, -1, "otra", False, True
        )
    assert (parent / "ticket.json").read_bytes() == original and tickets.latest(home) == parent


def test_successor_reserve_and_overrun(project, monkeypatch, tmp_path):
    d = jobs.plan(project, "Fix", (), ())
    d.update(
        predecessor={},
        started=time.time(),
        round=1,
        spent=60001,
        reports=[dict(actor="dev", tokens=60001)],
    )
    with pytest.raises(ValueError, match="Saldo"):
        jobs.turn(tmp_path, d, "bob", project, "")
    d.update(spent=60000, reports=[dict(actor="dev", tokens=60000)], diff="diff", preview={})
    monkeypatch.setattr(jobs, "prompt_files", lambda *_: {})
    reply = response({})
    reply["usage"]["input_tokens"] = 19998
    monkeypatch.setattr(runtime, "invoke", lambda *_: reply)
    with pytest.raises(ValueError, match="superior"):
        jobs.turn(tmp_path, d, "bob", project, "")
    assert jobs.load(tmp_path)["spent"] == 80001


def test_successor_review_uses_base_once_and_rejects_oversize(tmp_path):
    from agent_bus import ticket_odoo as o

    base = tmp_path / "base"
    candidate = tmp_path / "candidate"
    source = "    def action_generate_template(self): pass\n    def action_import(self): pass\n"
    for repo, n in ((base, 49000), (candidate, 65000)):
        path = repo / o.SOURCE
        path.parent.mkdir(parents=True)
        path.write_text(source + "x" * n)
    d = dict(
        repo=str(base),
        predecessor={},
        files=[o.SOURCE],
        tests=[],
        rules=[],
        text="test",
        base="b" * 40,
        sha="a" * 40,
        diff="+" + "x" * 16000,
        preview={"tests": 67},
    )
    assert jobs.review_capacity(base, d) >= 30000
    with pytest.raises(ValueError, match="excesivo"):
        jobs.prompt_files(candidate, d)
    data = json.loads(jobs.build_prompt(d, "bob", candidate, "").split("\n", 1)[1])
    assert data["diff"] == d["diff"] and data["verification"] == d["preview"]
    assert data["candidate"] == d["sha"] and data["base"] == d["base"]
    with pytest.raises(ValueError, match="Contexto excesivo"):
        jobs.build_prompt(dict(d, diff="+" * 50000), "bob", candidate, "")
    with pytest.raises(ValueError, match="Falta espacio"):
        jobs.review_capacity(base, dict(d, text="t" * 15000))


def test_continuation_base_and_role_boundaries(project, monkeypatch):
    from agent_bus import ticket_odoo as o

    for path, text in (
        (o.SOURCE, "visible\n" * 91 + "OMITTED\n" + "x\n" * 1100),
        (o.TEST, "product_id, error, warnings = self.wizard._find_product()\n"),
    ):
        file = project / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
    jobs.git(project, "add", ".")
    jobs.git(project, "commit", "-m", "blocked")
    monkeypatch.setattr(o, "BLOCKED", jobs.git(project, "rev-parse", "HEAD"))
    with pytest.raises(ValueError, match="árbol"):
        o.fix_reactivation_test(project)
    monkeypatch.setattr(o, "CORRECTED_TREE", jobs.git(project, "rev-parse", "HEAD^{tree}"))
    assert o.corrected_base(project)
    d = jobs.plan(project, o.CONTINUATION, (o.SOURCE,), (o.TEST,), continuation=True)
    d.update(predecessor={}, round=1, sha="0" * 40, diff="+candidate", preview={"tests": 67})
    assert jobs.budget(d) == 100000 and jobs.review_capacity(project, d) >= 30000
    producer, reviewer = (jobs.build_prompt(d, role, project, "") for role in ("dev", "bob"))
    assert "Fallo restante" in producer and "Fallo restante" not in reviewer
    assert "+candidate" in reviewer and "+candidate" not in producer
    assert "OMITTED" not in producer + reviewer
    assert "inventory_checks" not in producer + reviewer
    d.update(spent=64001, reports=[dict(actor="dev", tokens=64001)])
    with pytest.raises(ValueError, match="Saldo"):
        jobs.turn(project, d, "bob", project, "")
