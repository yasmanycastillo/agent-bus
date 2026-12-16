"""Read-only discovery of Odoo modules from committed Git objects."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess

import click

from agent_bus.ticket import git
from agent_bus.odoo_profile import discover


def inventory(repo: Path, community: Path | None) -> list[str]:
    head = git(repo, "rev-parse", "HEAD")
    manifests, blobs = discover(repo)
    lines = [f"{repo} · {head[:12]} · solo lectura de Git"]
    if git(repo, "status", "--porcelain"):
        lines.append("Hay cambios locales excluidos del análisis. Usar una copia limpia.")
    known = {p.parent.name if p.parent.parts else repo.name for p in manifests}
    if community:
        revision = git(community, "rev-parse", "HEAD")
        files = git(
            community, "ls-tree", "-rz", "--name-only", revision, "--", "addons", "odoo/addons"
        )
        known.update(
            m[1]
            for path in files.split("\0")
            if (m := re.fullmatch(r"(?:odoo/)?addons/(\w+)/__manifest__\.py", path))
        )
        lines.append(
            f"Community · {revision[:12]} · presencia de manifiestos, sin validar compatibilidad"
        )
    for path, data in manifests.items():
        deps = data.get("depends", [])
        tests = sorted(
            str(p) for p in blobs if p.parent == path.parent / "tests" and p.match("test_*.py")
        )
        label = "archivo de prueba" if len(tests) == 1 else "archivos de prueba"
        lines.append(
            f"{path.parent if path.parent.parts else repo.name} · {data.get('version', 'sin versión')} · {len(tests)} {label}"
        )
        if not data.get("installable", True):
            lines.append("Marcado como no instalable.")
        lines.append("Dependencias directas · " + (", ".join(deps) or "ninguna declarada"))
        missing = sorted(set(deps) - known)
        if missing:
            lines.append("Fuera de las rutas consultadas · " + ", ".join(missing))
        lines.extend("  " + name for name in tests)
    lines.append("Sin instalar módulos, abrir bases de datos ni iniciar agentes.")
    return lines


@click.command("preparar-odoo")
@click.option(
    "--community",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Raíz Git de Odoo Community para buscar dependencias directas.",
)
def preparar_odoo(community: Path | None) -> None:
    """Inspecciona módulos y pruebas del proyecto sin ejecutar el código."""
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel"))
        for line in inventory(root, community):
            click.echo("".join(ch if ch.isprintable() else "?" for ch in line))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise click.ClickException(str(exc)) from exc
