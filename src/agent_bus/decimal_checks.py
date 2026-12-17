"""Exact purchases profile. The parent computes expectations, the child sees inputs only."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess
import sys
import tempfile

from agent_bus import ticket_runtime as rt
from agent_bus.ticket_runtime import Data, require

SCALE = 10**6
MAX = 10**18 - 1
SEED = 90137
Rows = list[list[str]]
RUN = """
import json,sys
sys.path.insert(0,'/work')
from importador import agrupar
def check(rows):
    data = list(map(tuple,rows))
    before = data.copy()
    out = agrupar(data)
    return [data == before and type(out) is list and all(type(row) is tuple for row in out),out]
print(json.dumps([check(rows) for rows in json.load(sys.stdin)]))
"""


def units(value: str) -> int:
    whole, _, frac = value.partition(".")
    return int(whole) * SCALE + int(frac.ljust(6, "0"))


def fixed(n: int) -> str:
    a, b = divmod(n, SCALE)
    return f"{a}.{b:06}".rstrip("0").rstrip(".")


def oracle(rows: Rows) -> Rows:
    require(type(rows) is list and len(rows) <= 10000, "Número de líneas inválido")
    totals: dict[tuple[str, str], int] = {}
    for row in rows:
        require(
            type(row) is list and len(row) == 3 and all(type(v) is str for v in row),
            "Fila inválida",
        )
        a, b, q = row
        require(
            re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,6})?", q) and units(q) > 0, "Cantidad no válida"
        )
        totals[a, b] = totals.get((a, b), 0) + units(q)
    return [[a, b, fixed(n)] for (a, b), n in totals.items()]


def generate(seed: int = SEED, *, extended: bool = False) -> list[Rows]:
    rng = Random(seed)

    def row(n: int) -> list[str]:
        return ["A", "kg", fixed(n)]

    cases: list[Rows] = [
        [row(n)] for n in [1, MAX, MAX - SCALE + 1, MAX - 9, MAX // 2, 10**16 + 1, 1230001]
    ]
    cases += [
        [row(1230000), row(1)],
        [row(MAX), row(1)],
        [["01", "KG", "00001.200000"], ["1", "KG", "1"], ["01", "kg", "2"], ["01", "KG", "0.01"]],
        [row(1)] * 10000,
        [row(MAX)] * 10000,
        [[str(i), "u", "0.000001"] for i in range(10000)],
    ]
    for i in range(128 if extended else 8):
        n = rng.randrange(2, 10 ** (12 + i % 7)) * 10 ** (6 - i % 7)
        part = rng.randrange(1, n)
        rest = [["a", "KG", "1"], row(rng.randint(1, MAX))]
        cases.extend([[row(n), *rest], [row(part), row(n - part), *rest]])
    return cases


def blob(code: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(code)).encode() + b"\0" + code).hexdigest()


def evaluate(code: bytes, cases: list[Rows]) -> list[Data]:
    require(
        0 < len(cases) <= 512 and sum(map(len, cases)) <= 50000 and len(code) <= 90000,
        "Límite de verificación",
    )
    payload = json.dumps(cases).encode()
    require(len(payload) <= 4000000, "Entradas excesivas")
    expected = [oracle(rows) for rows in cases]
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as output:
        (Path(tmp) / "importador.py").write_bytes(code)
        cmd = rt.box("/work") + [
            "--ro-bind",
            sys.base_prefix,
            "/py",
            "--setenv",
            "LD_LIBRARY_PATH",
            "/py/lib",
            "--ro-bind",
            tmp,
            "/work",
            "/usr/bin/prlimit",
            "--cpu=5",
            "--as=268435456",
            "--fsize=8388608",
            "--nproc=32",
            "--",
            "/py/bin/python3",
            "-I",
            "-B",
            "-S",
            "-c",
            RUN,
        ]
        subprocess.run(
            cmd,
            input=payload,
            stdout=output,
            stderr=subprocess.DEVNULL,
            timeout=8,
            check=True,
            env={"PATH": os.defpath},
        )
        output.seek(0)
        replies = json.load(output)
    require(isinstance(replies, list) and len(replies) == len(cases), "Respuesta incompleta")
    results = []
    for want, (shape, out) in zip(expected, replies, strict=True):
        require(
            type(shape) is bool
            and isinstance(out, list)
            and len(out) <= 10000
            and all(
                type(r) is list and len(r) == 3 and all(type(v) is str for v in r) for r in out
            ),
            "Salida no comprobable",
        )
        keys = shape and [r[:2] for r in out] == [r[:2] for r in want]
        numeric = keys and all(
            re.fullmatch(r"[0-9]{1,16}(?:\.[0-9]{1,6})?", v[2]) and units(v[2]) == units(w[2])
            for v, w in zip(out, want, strict=True)
        )
        results.append(
            dict(
                expected=want,
                observed=out,
                structure=keys,
                numeric=numeric,
                passed=keys and out == want,
            )
        )
    return results


def properties(code: bytes, seed: int = SEED, *, extended: bool = False) -> Data:
    cases = generate(seed, extended=extended)
    results = evaluate(code, cases)
    failed = [i for i, r in enumerate(results) if not r["passed"]]
    partitions = [
        i for i in range(13, len(cases), 2) if results[i]["observed"] != results[i + 1]["observed"]
    ]
    small = next(
        (
            dict(index=i, rows=cases[i], **results[i])
            for i in sorted(failed, key=lambda k: len(cases[k]))
            if len(cases[i]) <= 8
        ),
        None,
    )
    return dict(
        total=len(cases), failed=failed, partition_failures=partitions, example=small, seed=seed
    )
