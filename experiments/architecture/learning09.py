"""Offline acceptance replay. No model client, no business repository, no external API."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import zipfile

from agent_bus import decimal_checks as dc, pilot_fixture as pf, regressions as reg
from agent_bus import structured_review, ticket_runtime as rt

ARCHIVE = "019a381cc015b8aaf471a332819b38db15a1694d9f5933ff5eccdc7ca70184b7"
HERE = Path(__file__).resolve()
EXTERNAL = """
import json,runpy,hashlib
from pathlib import Path
from itertools import zip_longest
ref=runpy.run_path('07-verificar-piloto.py')
codes=json.loads(Path('fuentes.json').read_text())
src=codes['candidato']
assert src.count('format(total, "f")')==1
codes['float']=src.replace('format(total, "f")','format(float(total), "f")')
fns={}
for name,source in codes.items():
    ns={}
    exec(source,ns)
    fns[name]=ns['agrupar']
results={k:dict(passed=0,wrong_groups=0) for k in codes}
groups=0
for count,(case,rows) in enumerate(ref['cases'](),1):
    expected=ref['oracle'](rows)
    groups+=len(expected)
    for name,fn in fns.items():
        data=rows.copy()
        out=fn(data)
        results[name]['passed']+=int(type(out) is list and all(type(r) is tuple for r in out) and data==rows and out==expected)
        results[name]['wrong_groups']+=sum(a!=b for a,b in zip_longest(out,expected))
print(json.dumps(dict(total=count,groups=groups,results=results)))
"""


def load(p):
    return json.loads(p.read_text())


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def sandbox(root, *args):
    cmd = rt.box("/work") + [
        "--ro-bind",
        sys.base_prefix,
        "/py",
        "--setenv",
        "LD_LIBRARY_PATH",
        "/py/lib",
        "--ro-bind",
        str(root),
        "/work",
        "/usr/bin/prlimit",
        "--as=536870912",
        "--cpu=50",
        "--",
        "/py/bin/python3",
        "-I",
        "-B",
        "-S",
        *args,
    ]
    return subprocess.check_output(cmd, text=True, timeout=65, env={"PATH": os.defpath})


def sources(root):
    codes = load(root / "fuentes.json")
    original = codes["candidato"]
    assert original.count('format(total, "f")') == 1
    codes["float"] = original.replace('format(total, "f")', 'format(float(total), "f")')
    return {k: v.encode() for k, v in codes.items()}


def matrix(root, out, seed):
    records = {}
    for name, code in sources(root).items():
        row = records[name] = dict(identity=reg.identity(code))
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            (work / "importador.py").write_bytes(code)
            (work / "test_importador.py").write_text(pf.VISIBLE)
            for v in (1, 2, 3):
                d = dict(
                    tests=["test_importador.py"],
                    pilot=dict(
                        name="compras",
                        checks_version=v,
                        checks=pf.fingerprints("compras", version=v),
                    ),
                )
                start = time.monotonic()
                r = pf.check(work, d)
                row[str(v)] = dict(
                    status=r["status"],
                    visible=r["exit"] == 0,
                    independent=r["independent"],
                    properties=r.get("properties"),
                    seconds=time.monotonic() - start,
                )
        start = time.monotonic()
        ext = dc.properties(code, seed, extended=True)
        row["extended"] = dict(seconds=time.monotonic() - start, **ext)
    save(out / "matriz.json", records)
    for v, n in enumerate([4, 5, 6], 1):
        assert (
            sum(
                r[str(v)]["status"] != "passed"
                for k, r in records.items()
                if k not in ("base", "control", "candidato")
            )
            == n
        )
        assert all(records[k][str(v)]["status"] == "passed" for k in ("control", "candidato"))
    assert all(
        (not r["extended"]["failed"]) == (k in ("control", "candidato")) for k, r in records.items()
    )


def phase(root, out, stage):
    project = root.parent / "project"
    code = sources(root)
    ledger = reg.Ledger(project)

    def check(ticket, sample, version=1, recover=True, repo=project):
        d = pf.project_ticket(repo, ticket, version=version, recover=recover)
        blob = code[sample]
        result = pf.verify_ticket(repo, d, blob, reg.identity(blob))
        save(out / (ticket + ".json"), dict(pid=os.getpid(), plan=d["policy"], result=result))
        return result["status"]

    if stage == "learn":
        for fact in load(root / "eventos.json")["events"].values():
            proof = (
                root / ("v1.json" if fact["source"] == "external" else "hallazgos.json")
            ).read_bytes()
            ledger.observe(code["precisión"], fact, proof)
        assert check("A", "precisión", version=2) == "insufficient"
        assert len(ledger.effective()) == 1
        save(out / "estado-A.json", ledger.effective())
    elif stage == "recall":
        assert check("B", "precisión") == "insufficient"
        assert check("sin-recuperacion", "precisión", recover=False) == "passed"
        assert check("otro-proyecto", "precisión", repo=root.parent / "other") == "passed"
        rounded = ledger.freeze("redondeo", pf.fingerprints("compras"), policy="rounding-allowed")
        assert rounded["cases"] == []
        save(out / "redondeo.json", rounded)
        assert check("correcto", "candidato") == "passed"
        assert len(ledger.select(reg.POLICY)) == 1
        assert check("F", "float", version=3) == "insufficient"
        assert len(ledger.effective()) == 2
        for issue, g in ledger.effective().items():
            ledger.propose(
                issue,
                "Conservar precisión al agregar, convertir y representar",
                "Compras con suma exacta y escala del contrato",
            )
        save(out / "antes-retirada.json", ledger.effective())
    elif stage == "withdraw":
        for issue in ledger.effective().values():
            if issue["version"] == reg.identity(code["precisión"]):
                for claim in issue["sources"]:
                    ledger.withdraw(claim, "Fin de vigencia del caso de prueba")
        remaining = ledger.select(reg.POLICY)
        assert len(remaining) == 1 and remaining[0]["rows"] == [["A", "kg", "999999999999.999999"]]
        assert check("retirada-parcial", "precisión") == "insufficient"
        for origin in remaining[0]["origins"]:
            ledger.withdraw(origin["verification"], "Fin del segundo caso")
        assert ledger.select(reg.POLICY) == []
        assert check("retirado", "precisión") == "passed"
        save(out / "eventos.json", ledger.events())


def main(package, out):
    assert sys.version_info[:2] == (3, 12) and __debug__
    archive = package / "08-evaluacion.zip"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE
    freeze = load(package / "freeze.json")
    assert freeze["versions"] == [pf.fingerprints("compras", version=v) for v in (1, 2, 3)]
    out.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "historico"
        with zipfile.ZipFile(archive) as z:
            z.extractall(root)
        (out / "reproduccion.txt").write_text(sandbox(root, "reproducir.py"))
        result = json.loads(sandbox(root, "-c", EXTERNAL))
        save(out / "oraculo.json", result)
        assert result["total"] == 10007 and result["groups"] == 136523
        assert result["results"]["float"] == dict(passed=89, wrong_groups=111669)
        assert result["results"]["candidato"]["passed"] == 10007
        matrix(root, out, int((package / "seed.txt").read_text()))
        reply = load(root / "6941cfc570e44ec0a7df1454153c596e.json")
        audited = [
            structured_review.parse(reply["response"], mode) for mode in ("strict-v1", "fenced-v1")
        ]
        assert (
            not audited[0]["valid"]
            and audited[1]["valid"]
            and audited[1]["sha256"] == reply["call"]["answer"]
        )
        save(out / "extraccion.json", audited)
        env = dict(HOME=tmp, PATH=os.defpath, LANG="C.UTF-8")
        repo = Path(tmp) / "project"
        subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
        for stage in ["learn", "recall", "withdraw"]:
            subprocess.run(
                [sys.executable, "-I", "-B", str(HERE), "--phase", stage, str(root), str(out)],
                env=env,
                check=True,
            )
            cli = Path(sys.executable).parent / "agent-bus"
            view = subprocess.check_output(
                [cli, "ticket", "aprendizaje", "regresiones"], env=env, cwd=repo, text=True
            )
            save(out / ("consulta-" + stage + ".json"), json.loads(view))
    print("OK", out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--phase", choices=["learn", "recall", "withdraw"])
    args = parser.parse_args()
    if args.phase:
        phase(args.package.resolve(), args.output.resolve(), args.phase)
    else:
        main(args.package.resolve(), args.output.resolve())
