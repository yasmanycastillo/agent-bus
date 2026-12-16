from click.testing import CliRunner

from agent_bus.cli.main import app
from agent_bus.ticket import git


def test_plan_uses_committed_manifests_and_finds_direct_dependencies(tmp_path):
    repo = tmp_path / "addons"
    core = tmp_path / "core"
    for root, path, manifest in [
        (repo, "inventory", "{'version':'18.0.1.0.0','depends':['base','extra']}"),
        (core, "odoo/addons/base", "{}"),
    ]:
        folder = root / path
        (folder / "tests").mkdir(parents=True)
        (folder / "__manifest__.py").write_text(manifest)
        (folder / "tests/test_inventory.py").write_text("raise RuntimeError()")
        git(root, "init")
        git(root, "add", ".")
        git(root, "commit", "-m", "fixture")
    (repo / "inventory/__manifest__.py").write_text("invalid")
    result = CliRunner().invoke(
        app, ["--project", str(repo), "preparar-odoo", "--community", str(core)]
    )
    assert result.exit_code == 0, result.output
    assert "18.0.1.0.0" in result.output and "inventory/tests/test_inventory.py" in result.output
    assert "Fuera de las rutas consultadas · extra" in result.output
    assert "cambios locales" in result.output


def test_manifest_is_never_executed(tmp_path):
    git(tmp_path, "init")
    marker = tmp_path / "executed"
    (tmp_path / "__manifest__.py").write_text(f"open({str(marker)!r},'w')")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "fixture")
    result = CliRunner().invoke(app, ["--project", str(tmp_path), "preparar-odoo"])
    assert result.exit_code != 0 and "No se ejecuta código" in result.output
    assert not marker.exists()
