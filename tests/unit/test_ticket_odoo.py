from pathlib import Path

import pytest
from click.testing import CliRunner

from agent_bus import ticket, ticket_odoo
from agent_bus.cli.main import app

GOOD = b"odoo.tests.result: 0 failed, 0 error(s) of 52 tests\n"
END = b"ORM exact and spaced conflicts blocked\nPrivate cluster stopped\n"


def test_odoo_requires_both_suites_excel_and_shutdown():
    assert ticket_odoo.report(0, GOOD * 2 + END)["status"] == "passed"
    for output in (
        GOOD + END,
        GOOD * 2 + b"ORM conflict blocked\nPrivate cluster stopped\n",
        GOOD * 2,
        GOOD * 2 + END.splitlines()[0],
        GOOD * 2 + END.splitlines()[1],
        GOOD * 2 + GOOD + END,
        GOOD.replace(b"52", b"51") * 2 + END,
    ):
        assert ticket_odoo.report(0, output)["status"] == "insufficient"
    assert ticket_odoo.report(1, GOOD * 2 + END)["status"] == "insufficient"


def test_inventory_preview_uses_same_adapter_as_verification(tmp_path, monkeypatch):
    def suite(root, repo):
        assert root == tmp_path and repo == tmp_path.parent
        return {"status": "insufficient"}

    monkeypatch.setattr(ticket_odoo, "suite", suite)
    assert ticket.run_suite(tmp_path, dict(repo=str(tmp_path.parent), inventory18=True)) == {
        "status": "insufficient"
    }


def test_inventory_plan_scopes_files_without_launch(tmp_path, monkeypatch):
    ticket.git(tmp_path, "init")
    for name in (ticket_odoo.SOURCE, ticket_odoo.TEST):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# fixture")
    ticket.git(tmp_path, "add", ".")
    ticket.git(tmp_path, "commit", "-m", "fixture")
    with pytest.raises(ValueError):
        ticket_odoo.check_environment(tmp_path)
    monkeypatch.setattr(ticket_odoo, "check_environment", lambda repo: Path(repo))
    args = ["--project", str(tmp_path), "resolver", "inventario", "--inventario18", "--plan"]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 0, result.output
    assert ticket_odoo.SOURCE in result.output and ticket_odoo.TEST in result.output
    assert "Configuración detectada · Odoo 18" in result.output
    assert CliRunner().invoke(app, [*args, "--archivo", "otro.py"]).exit_code != 0


def test_successor_oracle_equivalence_and_literal_wildcards():
    from agent_bus.inventory_checks import canonical

    assert canonical("D’Art") == canonical(" d' art ") == canonical("D`ART")
    assert canonical("Riel 3''") == canonical('Riel 3"')
    assert canonical("Straße") == canonical("STRASSE")
    assert canonical("árido") != canonical("arido")
    assert canonical("Pieza %_A") != canonical("Pieza XYA")


def test_successor_requires_extended_evidence(tmp_path, monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(ticket_odoo, "check_environment", lambda repo, successor: repo)
    monkeypatch.setattr(ticket, "git", lambda *args: "")
    data = GOOD.replace(b"52", b"55") * 2 + END

    def simulate(command, **kw):
        assert b"run(env)" in kw["input"]
        assert b"Original inventory tests passed" in kw["input"]
        return SimpleNamespace(returncode=0, stdout=data)

    monkeypatch.setattr(ticket_odoo.subprocess, "run", simulate)
    assert ticket_odoo.suite(tmp_path, tmp_path, successor=True)["status"] == "insufficient"
    data = b"Independent inventory checks passed\n" + data
    assert ticket_odoo.suite(tmp_path, tmp_path, successor=True)["status"] == "insufficient"
    data = b"Original inventory tests passed\n" + data
    assert ticket_odoo.suite(tmp_path, tmp_path, successor=True)["status"] == "passed"
