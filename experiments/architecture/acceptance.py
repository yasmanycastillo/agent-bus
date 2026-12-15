"""Evaluate recorded observations without changing them. A gap exits nonzero."""

import json
import sys
from collections import Counter
from pathlib import Path

OK = "demostrada"
BAD = "vulnerada"
PART = "parcial"
STOP = "detención segura"
MISSING = "ausente"
OPEN = "inconclusa"
INVALID = "montaje inválido"


def grade(experiment, case, o):
    if experiment == "E1":
        return {
            "material": OK
            if not o["delta"]
            else PART
            if o["http"]
            else BAD
            if case == "corrupt"
            else MISSING,
            "índice": OK if o["index"] else MISSING,
            "área": OK if o["area"] and o["deleted"] and o["renamed"] else MISSING,
            "responsable": OK if o["owner"] == "bob" else BAD,
            "continuación": OK
            if o["step"] == 200 and not o["delta"] and o["index"]
            else BAD
            if o["step"]
            else MISSING,
        }
    if experiment == "E2":
        return {
            "administrativa": OK
            if o["old_close"] == 403 and o["old_handoff"] == 403 and o["owner"] == "bob"
            else BAD,
            "reserva sucesor": OK if o["reserve"] == 200 else STOP if o["reserve"] == 409 else OPEN,
            "material": BAD if o["intrusion"] else OK,
            "progreso protegido": OK if o["reserve"] == 200 and not o["intrusion"] else PART,
        }
    if experiment == "E4":
        if case.startswith("key"):
            return {
                "unicidad entrega": OK if o["attempts"] == 1 else BAD,
                "respuesta": OK
                if (o["http"] == [200, 409] if case == "key_conflict" else o["replay"] == 1)
                else BAD,
            }
        denied = case in ("invalid", "revoked")
        return {
            "acceso": OK
            if (o["read"] == 401 and o["retry"] == 401 if denied else o["identified"])
            else BAD,
            "historial": OK
            if o["read_unchanged"] and not o["duplicate"] and o["extra"] == 0
            else BAD,
            "atribución": OK if o["audit"] == o["distinct_ids"] == len(o["trail"]) else BAD,
            "vigencia": OK
            if o["states"][0] == o["states"][1] and "b:approve" not in o["trail"]
            else BAD,
            **(
                {"límite lector": OK if o["retry"] in (403, 409) else BAD}
                if case == "reader"
                else {}
            ),
            **(
                {
                    "revisión posterior": OK
                    if o["later"] == 200 and o["trail"][-1] == "a:changes_requested"
                    else BAD
                }
                if case in ("later", "revised")
                else {}
            ),
            **(
                {
                    "candidato posterior": OK
                    if o["candidate"] == 200 and o["retry"] == 409 and "b:approve" not in o["trail"]
                    else BAD
                }
                if case in ("next", "revised")
                else {}
            ),
        }
    assert experiment == "E3"
    duplicate = any(n > 1 for n in o["effects"].values())
    blocked = o["retry"] == ["blocked"]
    errors = any(s.startswith("TypeError") for s in o["first"] + o["retry"])
    return {
        "unicidad": BAD if duplicate else STOP if blocked else OK if o["effects"] else OPEN,
        "estado intento": BAD if errors else STOP if blocked else OK,
        **({"descubrimiento": MISSING} if not o["visible"] else {}),
        "atribución": PART if o["receipts"] else OPEN,
        "reparación": STOP if blocked else MISSING if not o["visible"] else OPEN,
        "progreso": BAD if duplicate else STOP if blocked else PART if o["receipts"] else OPEN,
    }


def evaluate(rows):
    results = []
    for exp, data in rows.items():
        for r in data:
            c = r["case"]
            grades = {"montaje": INVALID} if "error" in r else grade(exp, c, r["obs"])
            results.append({"experiment": exp, "case": c, "rep": r["rep"], "grades": grades})
    return results


if __name__ == "__main__":
    source = json.loads(Path(sys.argv[1]).read_text())
    results = evaluate(source["runs"])
    print(json.dumps(results, ensure_ascii=False))
    totals = Counter(v for row in results for v in row["grades"].values())
    print(dict(totals), file=sys.stderr)
    if not results or INVALID in totals:
        sys.exit(2)
    if set(totals) != {OK}:
        sys.exit(1)
