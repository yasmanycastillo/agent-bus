"""Local Odoo 18 profile. Discover committed manifests without importing them."""

from __future__ import annotations

import ast
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile

from agent_bus.ticket import git
from agent_bus.ticket_runtime import Data, require


def discover(repo: Path) -> tuple[dict[PurePosixPath, Data], list[PurePosixPath]]:
    head = git(repo, "rev-parse", "HEAD")
    entries = git(repo, "ls-tree", "-rlz", head).split("\0")
    blobs: dict[PurePosixPath, tuple[str, int]] = {}
    for entry in entries:
        if entry:
            meta, name = entry.split("\t", 1)
            mode, kind, oid, raw_size = meta.split()
            if mode in ("100644", "100755") and kind == "blob":
                blobs[PurePosixPath(name)] = (oid, int(raw_size))
    manifests = sorted(p for p in blobs if p.name == "__manifest__.py")
    if not manifests:
        raise ValueError("No hay manifiestos Odoo regulares en el commit.")
    modules = {}
    for path in manifests:
        oid, size = blobs[path]
        if size > 131072:
            raise ValueError(f"Manifiesto demasiado grande en {path}")
        try:
            data = ast.literal_eval(git(repo, "cat-file", "blob", oid))
        except (SyntaxError, ValueError, RecursionError) as exc:
            raise ValueError(f"Revisar manualmente {path}. No se ejecuta código.") from exc
        if not isinstance(data, dict):
            raise ValueError(f"Manifiesto inválido en {path}")
        deps = data.get("depends", [])
        if not isinstance(deps, (tuple, list)) or not all(
            isinstance(x, str) and re.fullmatch(r"\w+", x) for x in deps
        ):
            raise ValueError(f"Dependencias inválidas en {path}")
        modules[path] = data
    return modules, list(blobs)


def environment() -> Path:
    core = Path.home() / "src/odoo/core"
    require(
        (Path.home() / ".virtualenvs/v18/bin/python").is_file()
        and Path("/usr/lib/postgresql/16/bin/initdb").is_file(),
        "Falta el entorno local v18 o PostgreSQL 16.",
    )
    require(
        not git(core, "status", "--porcelain", "--untracked-files=no")
        and re.search(r"^version_info = \(18, 0,", git(core, "show", "HEAD:odoo/release.py"), re.M),
        "Se requiere Community 18.0 limpio.",
    )
    return core


def prepare(repo: Path, text: str, limit: int) -> Data:
    from agent_bus import ticket

    require(80000 <= limit <= 120000, "Presupuesto nominal admitido de 80000 a 120000 tokens.")
    manifests, paths = discover(repo)
    modules = {p.parent.name or repo.name: p for p in manifests}
    require(len(modules) == len(manifests), "Hay módulos con nombre técnico duplicado.")
    words = set(re.findall(r"\w+", text.lower()))
    choices = list(modules) if len(modules) == 1 else [m for m in modules if m.lower() in words]
    requested = re.findall(r"\[module:(\w+)\]", text)
    if requested:
        require(len(requested) == 1 and requested[0] in modules, "Módulo explícito inválido.")
        choices = requested
    require(len(choices) == 1, "Identifica un módulo en la descripción entre " + ", ".join(modules))
    module = choices[0]
    core = environment()
    local: dict[str, str] = {}
    visiting: set[str] = set()

    def include(name: str) -> None:
        require(re.fullmatch("[a-zA-Z_][a-zA-Z_0-9]*", name), "Nombre de módulo inválido.")
        standard = any(
            (core / sub / name / "__manifest__.py").is_file() for sub in ("odoo/addons", "addons")
        )
        if name not in modules:
            require(standard, f"Dependencia ausente: {name}")
            return
        require(not standard, f"Colisión con Community: {name}")
        require(name not in visiting, f"Dependencia circular: {name}")
        if name in local:
            return
        path = modules[name]
        meta = manifests[path]
        require(
            meta.get("installable", True) and str(meta.get("version", "")).startswith("18.0."),
            f"{name} necesita versión 18.0 explícita e instalación habilitada.",
        )
        visiting.add(name)
        local[name] = str(path.parent)
        for dep in meta.get("depends", []):
            include(dep)
        visiting.remove(name)

    include(module)
    manifest = modules[module]
    base = manifest.parent
    files = [
        p
        for p in paths
        if p.is_relative_to(base)
        and p.suffix == ".py"
        and not p.name.startswith("_")
        and not any(part in ("migrations", "upgrades") for part in p.parts)
        and not any(
            other.parent in p.parents
            for other in manifests
            if other != manifest and other.parent.is_relative_to(base)
        )
    ]
    sources = [p for p in files if "tests" not in p.parts and not p.name.startswith("test_")]
    tests = [p for p in files if p.parent == base / "tests" and p.match("test_*.py")]
    require(
        sources and tests,
        "Se requiere implementación Python y pruebas tests/test_*.py en el módulo.",
    )

    def select(items: list[PurePosixPath], maximum: int) -> tuple[str, ...]:
        scores = {
            p: len(words.intersection(re.findall(r"[^\W_]+", p.stem.lower())))
            + 10 * int(p.stem.lower() in words)
            for p in items
        }
        ranked = sorted(items, key=lambda p: (-scores[p], str(p)))
        if len(items) > maximum:
            ranked = [p for p in ranked if scores[p]]
            require(
                ranked
                and (
                    len(ranked) <= maximum or scores[ranked[maximum - 1]] > scores[ranked[maximum]]
                ),
                "Alcance ambiguo. Concreta los nombres funcionales del problema.",
            )
        return tuple(str(p) for p in ranked[:maximum])

    d = ticket.plan(repo, text, select(sources, 5), select(tests, 3))
    meta = manifests[manifest]
    # Only explicitly named, tracked data files of this addon are editable.
    for relative in dict.fromkeys(re.findall(r"\[xml:([^\]]*)\]", text)):
        path = base / relative
        require(
            re.fullmatch(r"(?:views|report|data|security)/[a-zA-Z0-9_]+\.xml", relative)
            and isinstance(meta.get("data"), (tuple, list))
            and relative in meta["data"]
            and path in paths
            and len(d["files"]) < 10,
            "XML fuera del alcance del módulo.",
        )
        d["files"].append(str(path))
    d["rules"] = sorted(
        set(d["rules"])
        | {
            str(parent / name)
            for filename in d["files"]
            for parent in PurePosixPath(filename).parents
            for name in ("AGENTS.md", "CLAUDE.md")
            if parent / name in paths
        }
    )
    ticket.contents(repo, d)
    d["odoo"] = dict(
        module=module,
        version=meta["version"],
        depends=list(meta.get("depends", [])),
        local=local,
        community=git(core, "rev-parse", "HEAD"),
        test_count=len(tests),
        budget=limit,
    )
    d["config"] = [
        f"Odoo {meta['version']} · {module} · instalación y actualización · archivos de pruebas {len(tests)}",
        "Dependencias: " + ", ".join(d["odoo"]["depends"]),
    ]
    d["budget"] = limit
    d["procedure_version"] = 1
    d["producer_bytes"] = len(ticket.build_prompt(d, "dev", repo, "").encode())
    d["review_space"] = ticket.review_capacity(repo, d)
    return d


def validate(d: Data) -> None:
    from agent_bus import procedures, ticket

    repo = Path(d["repo"])
    expected = prepare(repo, d["text"], d["budget"])
    if "procedure_version" not in d:
        # Compare historical sizes using the exact pre-procedure serialization.
        sample = dict(expected, sha="0" * 40, diff="", preview={})

        def original(role: str) -> int:
            prompt = ticket.build_prompt(sample, role, repo, "")
            return int(procedures.evidence(prompt, "historical")["before"])

        expected.update(producer_bytes=original("dev"), review_space=90000 - original("bob"))
    else:
        require(
            d["procedure_version"] == expected["procedure_version"],
            "Versión de procedimientos incompatible.",
        )
    require(
        all(
            expected[k] == d[k]
            for k in (
                "base",
                "branch",
                "model",
                "files",
                "tests",
                "rules",
                "odoo",
                "producer_bytes",
                "review_space",
            )
        )
        and not any(
            k in d
            for k in ("previous", "predecessor", "continuation", "inventory18", "imports_only")
        ),
        "El perfil de Odoo cambió.",
    )


RUN = r"""
createdb -T template0 -E UTF8 upgrade
odoo -d upgrade --addons-path="$common,/base" -i "$mod" --stop-after-init || { show_errors; exit 1; }
for db in codec_preparacion upgrade; do
    mode=-i
    if [[ "$db" = upgrade ]]; then mode=-u; fi
    : > /tmp/odoo.log
    odoo -d "$db" --addons-path="$common,/custom" "$mode" "$mod" --test-tags "/$mod" --stop-after-init || {
        show_errors
        exit 1
    }
    grep 'odoo.tests.result' /tmp/odoo.log
    test "$(psql -d "$db" -Atc "SELECT state FROM ir_module_module WHERE name='$mod'")" = installed
done
pg_ctl -D /tmp/pg -m fast -w -t 15 stop
trap - EXIT
test ! -e /tmp/socket/.s.PGSQL.54182 && test ! -f /tmp/pg/postmaster.pid && echo 'Private cluster stopped'
"""


def suite(root: Path, d: Data) -> Data:
    from agent_bus import ticket_odoo as adapter

    validate(d)
    profile = d["odoo"]
    module = profile["module"]
    core = Path.home() / "src/odoo/core"
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        git(tmp, "clone", "--no-local", "--no-checkout", "--", d["repo"], "original")
        git(tmp / "original", "checkout", "--detach", d["base"])
        paths = git(tmp / "original", "ls-files", "-z").split("\0")[:-1]
        for name, relative in profile["local"].items():
            for filename in paths:
                path = Path(filename)
                if not path.is_relative_to(relative):
                    continue
                for folder, source in (("base", tmp / "original"), ("custom", root)):
                    dest = tmp / folder / name / path.relative_to(relative)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source / path, dest)
        script = adapter.START + "mod=" + module + "\n" + RUN
        result = adapter.isolated(
            core, script, [(tmp / "base", "/base"), (tmp / "custom", "/custom")]
        )
    data = adapter.report(result.returncode, result.stdout, module=module)
    data.update(base=d["base"], community=profile["community"], module=module)
    return data
