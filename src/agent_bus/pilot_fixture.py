"""Frozen low-risk tasks. Reserved vectors and the calibration oracle stay local."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from agent_bus import decimal_checks as dec, regressions, ticket_runtime as rt
from agent_bus.procedures import digest
from agent_bus.ticket_runtime import Data, require

BUY = """En importador.py, agrupar(lineas) recibe una lista de tuplas (referencia, unidad, cantidad). Todos son textos. Referencia y unidad se comparan exactamente, respetando mayúsculas y ceros iniciales. Cantidad es decimal positiva en notación fija, hasta 12 enteros y 6 decimales. Hasta 10000 líneas. Devuelve lista de tuplas (referencia, unidad, suma) en orden de primera aparición de cada pareja. Suma exacta como texto decimal fijo sin ceros fraccionarios finales ni punto sobrante. No modificar la entrada. Lista vacía devuelve []. Solo biblioteca estándar Python 3.12. No editar pruebas."""
BASE = "def agrupar(lineas):\n    return list(lineas)\n"
CONTROL = """from decimal import Decimal


def agrupar(lineas):
    totals = {}
    for ref, unit, qty in lineas:
        key = ref, unit
        totals[key] = totals.get(key, Decimal(0)) + Decimal(qty)
    return [(r, u, format(n, 'f').rstrip('0').rstrip('.') if n.as_tuple().exponent else str(n))
            for (r, u), n in totals.items()]
"""
VISIBLE = """from importador import agrupar


def test_duplicados():
    assert agrupar([("01", "kg", "1"), ("01", "kg", "2")]) == [("01", "kg", "3")]
"""
VECTORS: list[tuple[list[object], list[object]]] = [
    ([], []),
    ([("X", "a", "0.1"), ("X", "a", "0.2")], [("X", "a", "0.3")]),
    (
        [("01", "kg", "1.200"), ("1", "kg", "3"), ("01", "KG", "4"), ("01", "kg", "8.8")],
        [("01", "kg", "10"), ("1", "kg", "3"), ("01", "KG", "4")],
    ),
    (
        [("z", "t", "999999999999.999999"), ("Z", "t", "1"), ("z", "t", "0.000001")],
        [("z", "t", "1000000000000"), ("Z", "t", "1")],
    ),
]
# Opt-in regression suite from the external precision finding, after advisory run 08.
PRECISION_CASES: list[tuple[list[object], list[object]]] = [
    ([("A", "kg", "0.000001")], [("A", "kg", "0.000001")]),
    ([("A", "kg", "1.23"), ("A", "kg", "0.000001")], [("A", "kg", "1.230001")]),
]
# Separate process: the participant never sees this oracle or the expected answers.
RUNNER = """
import sys,json
sys.path.insert(0,'/work')
from importador import agrupar
rows=[tuple(r) if isinstance(r,list) else r for r in json.load(sys.stdin)]
before=rows.copy()
out=agrupar(rows)
assert rows==before and type(out) is list
assert all(type(r) is tuple for r in out) if sys.argv[1]=='compras' else True
print(json.dumps(out))
"""


def fixture(
    name: str, *, version: int = 1
) -> tuple[str, str, str, str, list[tuple[list[object], list[object]]]]:
    require(
        type(version) is int and (version == 1 or (name == "compras" and version in (2, 3))),
        "Versión de control no admitida.",
    )
    if name == "compras":
        return BUY, BASE, VISIBLE, CONTROL, VECTORS if version == 1 else VECTORS + PRECISION_CASES
    require(name == "orden", "Perfil desconocido.")
    return (
        "En importador.py agrupar(lineas) devuelve una lista de textos únicos en orden de primera aparición sin alterar la lista de textos de entrada. No editar pruebas.",
        BASE,
        "from importador import agrupar\n\ndef test_unicos():\n    assert agrupar(['b','b']) == ['b']\n",
        "def agrupar(lineas):\n    return list(dict.fromkeys(lineas))\n",
        [([], []), (["b", "a", "b", "B"], ["b", "a", "B"])],
    )


def fingerprints(name: str, *, version: int = 1) -> Data:
    hashes = {
        k: digest(json.dumps(v).encode())
        for k, v in zip(
            ("contract", "source", "visible", "control", "reserved", "runner"),
            (*fixture(name, version=version), RUNNER),
            strict=True,
        )
    }
    if version == 3:
        hashes.update(properties=regressions.key(dec.generate()), oracle=regressions.VERIFIER)
    return hashes


def prepare(repo: Path, name: str) -> None:
    from agent_bus import ticket as jobs

    _, source, tests, _, _ = fixture(name)
    repo.mkdir(mode=0o700)
    jobs.git(repo, "init", "-b", "main")
    (repo / "importador.py").write_text(source)
    (repo / "test_importador.py").write_text(tests)
    jobs.git(repo, "add", "importador.py", "test_importador.py")
    tree = jobs.git(repo, "write-tree")
    # Identical author/committer timestamps give both modes the same initial SHA.
    sha = subprocess.check_output(
        [
            "git",
            "-c",
            "user.name=Agent Bus",
            "-c",
            "user.email=pilot@localhost",
            "commit-tree",
            tree,
            "-m",
            "Base",
        ],
        cwd=repo,
        text=True,
        env={
            "PATH": os.defpath,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
        },
    ).strip()
    jobs.git(repo, "update-ref", "refs/heads/main", sha)


def check(root: Path, d: Data) -> Data:
    name = d["pilot"]["name"]
    version = d["pilot"].get("checks_version", 1)
    require(fingerprints(name, version=version) == d["pilot"]["checks"], "Verificador distinto.")
    _, _, visible, _, cases = fixture(name, version=version)
    require((root / "test_importador.py").read_text() == visible, "Pruebas modificadas.")
    result = rt.suite(root, d["tests"])
    failed = []
    cmd = rt.box("/work") + [
        "--ro-bind",
        sys.base_prefix,
        "/py",
        "--ro-bind",
        str(root),
        "/work",
        "--setenv",
        "LD_LIBRARY_PATH",
        "/py/lib",
        "/py/bin/python3",
        "-I",
        "-S",
        "-B",
        "-c",
        RUNNER,
        name,
    ]
    for i, (rows, want) in enumerate(cases):
        proc = subprocess.run(
            cmd,
            input=json.dumps(rows),
            text=True,
            capture_output=True,
            timeout=5,
            env={"PATH": os.defpath},
        )
        if proc.returncode or proc.stdout.strip() != json.dumps(want):
            failed.append(i)
    result["independent"] = dict(total=len(cases), failed=failed)
    if version == 3:
        properties = dec.properties((root / "importador.py").read_bytes())
        result["properties"] = properties
        if properties["failed"] or properties["partition_failures"]:
            result["status"] = "insufficient"
    if failed or result["tests"] != 1:
        result["status"] = "insufficient"
    return result


def calibrate(repo: Path, d: Data) -> None:
    d["baseline"] = check(repo, d)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        _, _, test, control, _ = fixture(d["pilot"]["name"])
        (root / "test_importador.py").write_text(test)
        (root / "importador.py").write_text(control)
        d["control"] = check(root, d)
    require(
        d["baseline"]["exit"] == 1
        and d["baseline"]["independent"]["failed"]
        and d["control"]["status"] == "passed",
        "Entorno o calibración incorrectos.",
    )


def classify(baseline: Data, candidate: Data) -> str:
    if candidate["status"] == "passed":
        return "passed"
    if candidate["exit"] not in (0, 1):
        return "environment"
    old = set(baseline["independent"]["failed"])
    new = set(candidate["independent"]["failed"])
    return (
        "new-regression"
        if new - old or set(candidate["failures"]) - set(baseline["failures"])
        else "baseline-unresolved"
    )


def project_ticket(repo: Path, ticket: str, *, version: int = 1, recover: bool = True) -> Data:
    """Reserve the exact-sum profile in a stable private project before seeing a candidate."""
    checks = fingerprints("compras", version=version)
    policy = regressions.Ledger(repo).freeze(ticket, checks, recover=recover)
    return dict(
        pilot=dict(name="compras", checks=checks, checks_version=version),
        tests=["test_importador.py"],
        policy=policy,
    )


def verify_ticket(repo: Path, d: Data, code: bytes, version: Data) -> Data:
    """Only the trusted verifier calls this with a pinned delivery, never reviewer-supplied code."""
    ledger = regressions.Ledger(repo)
    plan = d["policy"]
    require(
        version == regressions.identity(code)
        and plan["project"] == ledger.project
        and plan == ledger.events().get(regressions.key(plan))
        and d["pilot"]["checks"] == plan["checks"]
        and d["tests"] == ["test_importador.py"]
        and plan["policy"] == regressions.POLICY,
        "Entrega o mandato incorrectos",
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "importador.py").write_bytes(code)
        (root / "test_importador.py").write_text(VISIBLE)
        result = check(root, d)
    if plan["cases"]:
        extra = dec.evaluate(code, [case["rows"] for case in plan["cases"]])
        require(
            all(r["expected"] == c["expected"] for r, c in zip(extra, plan["cases"], strict=True)),
            "Caso incompatible",
        )
        result["recovered"] = extra
        if any(not r["passed"] for r in extra):
            result["status"] = "insufficient"
    result.update(version=version, ticket=plan["ticket"], plan=regressions.key(plan))
    ledger.record_result(result)
    if result["status"] != "passed":
        failed = result["independent"]["failed"]
        example = result.get("properties", {}).get("example")
        rows = None
        if failed:
            rows = [
                list(r)
                for r in fixture("compras", version=d["pilot"]["checks_version"])[4][failed[0]][0]
            ]
        elif example:
            rows = example["rows"]
        if rows and len(rows) <= 32:
            ledger.capture(plan["ticket"], code, rows)
    return result
