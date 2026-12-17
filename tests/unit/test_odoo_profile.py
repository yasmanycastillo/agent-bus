"""Synthetic addons only. No participant or enterprise repository required."""

from pathlib import Path
import json

import pytest
from click.testing import CliRunner

from agent_bus import odoo_profile as profile, ticket as jobs, ticket_runtime as runtime
from agent_bus.cli.main import app
from agent_bus.cli import tickets


def fixture(repo: Path, name: str, nested: bool = False) -> Path:
    repo.mkdir()
    jobs.git(repo, "init", "-b", "main")
    addon = repo / "addons" / name if nested else repo
    (addon / "tests").mkdir(parents=True)
    (addon / "__init__.py").write_text("from . import calc\n")
    (addon / "__manifest__.py").write_text(
        repr(
            dict(
                name=name,
                version="18.0.1.0.0",
                license="LGPL-3",
                depends=["helper_demo" if nested else "base"],
            )
        )
    )
    (addon / "calc.py").write_text("def total(n):\n    return n + 1\n")
    (addon / "tests/__init__.py").write_text("from . import test_calc\n")
    (addon / "tests/test_calc.py").write_text(
        "from odoo.tests.common import TransactionCase\nfrom ..calc import total\n\nclass TestTotal(TransactionCase):\n    def test_total(self):\n        self.assertEqual(total(1), 2)\n"
    )
    if nested:
        helper = repo / "other" / "helper_demo"
        helper.mkdir(parents=True)
        (helper / "__init__.py").touch()
        (helper / "__manifest__.py").write_text(
            repr(dict(name="Demo", version="18.0.1.0.0", license="LGPL-3", depends=["base"]))
        )
    jobs.git(repo, "add", ".")
    jobs.git(repo, "commit", "-m", "Synthetic addon")
    return addon


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    core = tmp_path / "community"
    fixture(core, "community")
    (core / "odoo/addons/base").mkdir(parents=True)
    (core / "odoo/addons/base/__manifest__.py").touch()
    monkeypatch.setattr(profile, "environment", lambda: core)
    monkeypatch.setattr(runtime, "invoke", lambda *_: pytest.fail("unexpected inference"))
    monkeypatch.setattr(runtime, "preflight", lambda: None)
    return tmp_path


@pytest.mark.parametrize("nested", [False, True])
def test_two_layouts_and_recovery_of_plan(setup, nested, monkeypatch):
    repo = setup / "demo"
    addon = fixture(repo, "demo", nested)
    cli = CliRunner()
    args = ["--project", str(repo)]
    request = ["resolver", "En demo corregir total", "--odoo", "--presupuesto", "90000"]
    result = cli.invoke(app, args + request + ["--plan"])
    assert result.exit_code == 0, result.output
    assert not tickets.ticket_home(repo).exists()
    assert "90,000" in result.output and "calc.py" in result.output
    monkeypatch.setattr(jobs, "run_suite", lambda *_: dict(status="passed", summary="ok"))
    check = cli.invoke(app, args + request + ["--comprobar"])
    assert check.exit_code == 0, check.output
    report = json.loads(cli.invoke(app, args + ["ticket", "preparacion"]).output)
    assert report["files"] == [str((addon / "calc.py").relative_to(repo))]
    assert report["odoo"]["module"] == "demo" and jobs.budget(report) == 90000
    assert ("helper_demo" in report["odoo"]["local"]) == nested
    assert report["preflight"]["status"] == "passed" and not report["reports"]
    profile.validate(report)
    with pytest.raises(ValueError):
        profile.validate(dict(report, budget=100000))
    assert cli.invoke(app, args + request + ["--comprobar", "--autorizar"]).exit_code != 0


@pytest.mark.parametrize(
    "manifest",
    [
        "__import__('os').getcwd()",
        "{'version':'17.0.1'}",
        "{'version':'18.0.1','depends':['missing']}",
        "{'version':'18.0.1','installable':False}",
    ],
)
def test_fail_closed(setup, manifest):
    repo = setup / "demo"
    fixture(repo, "demo")
    (repo / "__manifest__.py").write_text(manifest)
    jobs.git(repo, "commit", "-am", "invalid")
    with pytest.raises(ValueError):
        profile.prepare(repo, "demo", 100000)


def test_ambiguity_budget_and_missing_tests(setup):
    repo = setup / "demo"
    addon = fixture(repo, "demo", True)
    with pytest.raises(ValueError, match="Identifica"):
        profile.prepare(repo, "total", 100000)
    with pytest.raises(ValueError, match="Presupuesto"):
        profile.prepare(repo, "demo", 500)
    (addon / "tests/test_calc.py").unlink()
    jobs.git(repo, "commit", "-am", "no tests")
    with pytest.raises(ValueError, match="pruebas"):
        profile.prepare(repo, "demo", 100000)


def test_recover_only_pending_review(setup, monkeypatch):
    repo = setup / "demo"
    fixture(repo, "demo")
    monkeypatch.chdir(repo)
    cli = CliRunner()
    calls = []

    def invoke(prompt, timeout):
        payload = json.loads(prompt.split("\n", 1)[1])
        if "diff" in payload:
            assert payload["files_version"] == "base" and "n * 2" in payload["diff"]
            calls.append("review")
            data = dict(verdict="approve", reason="checked", risks="test")
        else:
            calls.append("produce")
            data = dict(
                cause="fixture",
                solution="double",
                risks="test",
                edits=[dict(path="calc.py", old="n + 1", new="n * 2")],
            )
        return dict(
            result=json.dumps(data),
            modelUsage={runtime.MODEL: {}},
            usage=dict(
                input_tokens=7,
                output_tokens=2,
                cache_creation_input_tokens=1,
                cache_read_input_tokens=0,
            ),
            total_cost_usd=0,
        )

    monkeypatch.setattr(runtime, "invoke", invoke)
    monkeypatch.setattr(jobs, "notify", lambda *_: "test")
    monkeypatch.setattr(
        jobs,
        "run_suite",
        lambda *_: dict(
            status="passed",
            summary="synthetic",
            failures=[],
            tests=2,
            command=["odoo-bin"],
            ruff=dict(exit=0, command=["ruff", "calc.py"]),
        ),
    )

    def start(folder, d, fd):
        import time

        d.setdefault("started", time.time())
        jobs.save(folder, d)
        (folder.parent / "current").write_text(folder.name)
        jobs.supervise(folder)

    monkeypatch.setattr(tickets, "start", start)
    turn = jobs.turn

    def cut(folder, d, actor, workspace, feedback):
        if actor == "bob":
            raise ValueError("interrupción controlada")
        return turn(folder, d, actor, workspace, feedback)

    monkeypatch.setattr(jobs, "turn", cut)
    r = cli.invoke(
        app, ["resolver", "demo total", "--odoo", "--presupuesto", "90000", "--autorizar"]
    )
    assert r.exit_code == 0, r.output
    folder = tickets.latest(tickets.ticket_home(repo))
    before = jobs.load(folder)
    assert before["state"] == "bloqueado" and calls == ["produce"]
    monkeypatch.setattr(jobs, "turn", turn)
    dry = CliRunner().invoke(app, ["ticket", "recuperar"])
    assert dry.exit_code == 0 and "89990" in dry.output and before["sha"] in dry.output, dry.output
    assert jobs.load(folder) == before and calls == ["produce"]
    assert cli.invoke(app, ["ticket", "reanudar-revision"]).exit_code != 0
    resumed = cli.invoke(app, ["ticket", "reanudar-revision", "--autorizar"])
    assert resumed.exit_code == 0, resumed.output
    after = jobs.load(folder)
    assert after["state"] == "pendiente de decisión", after.get("error")
    assert calls == ["produce", "review"] and after["spent"] == 20
    assert all(
        after[k] == before[k]
        for k in ("started", "revision", "sha", "budget", "dev", "bob", "check")
    )
    assert cli.invoke(app, ["ticket", "reanudar-revision", "--autorizar"]).exit_code != 0


def test_xml_must_be_explicit_tracked_and_declared(setup):
    repo = setup / "demo"
    addon = fixture(repo, "demo")
    manifest = addon / "__manifest__.py"
    manifest.write_text(
        manifest.read_text()[:-1] + ", 'data':['views/form.xml','data/missing.xml']}"
    )
    (addon / "views").mkdir()
    for name in ("form", "other"):
        (addon / f"views/{name}.xml").write_text("<odoo/>")
    jobs.git(repo, "add", ".")
    jobs.git(repo, "commit", "-m", "Add views")
    assert profile.prepare(repo, "demo", 80000)["files"] == ["calc.py"]
    plan = profile.prepare(repo, "demo [xml:views/form.xml]", 80000)
    assert plan["files"] == ["calc.py", "views/form.xml"]
    profile.validate(plan)
    for path in ("views/other.xml", "data/missing.xml", "../views/form.xml", "calc.py"):
        with pytest.raises(ValueError, match="XML"):
            profile.prepare(repo, f"demo [xml:{path}]", 80000)


def test_explicit_module_with_dependency_context(setup):
    repo = setup / "project"
    fixture(repo, "demo", nested=True)
    d = profile.prepare(repo, "[module:demo] usa helper_demo", 80000)
    assert d["odoo"]["module"] == "demo"
    with pytest.raises(ValueError, match="explícito"):
        profile.prepare(repo, "[module:unknown] demo", 80000)


def test_odoo_validates_xml_and_ruff_receives_python_only(setup, monkeypatch):
    paths = ["models.py", "views/form.xml", "tests/test_flow.py"]
    monkeypatch.setattr(profile, "suite", lambda *_: {"status": "passed"})
    monkeypatch.setattr(runtime, "with_lint", lambda root, report, files: files)
    assert jobs.run_suite(setup, {"odoo": {}, "lint": paths}) == [paths[0], paths[2]]
    assert jobs.lint_paths({}, paths) == paths
