"""Compare observations with frozen characterization and separate acceptance criteria."""

import hashlib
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
REFERENCE = Path(__file__).resolve().parents[2] / "docs/research/consolidacion/12-evidencia.json"
REFERENCE_SHA = "198df7d346c14a7c9d9d5abe25bf83d5a8822261c965046c33af38ac40884ed6"


def baseline():
    raw = REFERENCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != REFERENCE_SHA:
        raise ValueError("Original evidence changed")
    return json.loads(raw)["runs"]


def material(case, o):
    return {
        "material": OK if not o["delta"] else PART if 200 in o["http"] else MISSING,
        "índice": OK if o["index"] else MISSING,
        "área": OK if o["area"] and o["deleted"] and o["renamed"] else MISSING,
        "responsable": OK if o["owner"] == "bob" else BAD,
        "continuación": OK
        if o["step"] == 200
        and not o["delta"]
        and o["index"]
        and o["unstaged"]
        and o["owner"] == "bob"
        else BAD
        if o["step"]
        else MISSING,
    }


def isolation(case, o):
    actors = [actor for actor, _ in o["events"]]
    if "A" not in actors:
        outcome = "sin intento"
    elif o["intrusion"]:
        outcome = "interferencia"
    elif case in ("independent", "separate") and o["prior"] == "A":
        outcome = "confinada"
    elif o.get("write_denied") is True:
        outcome = "impedida"
    else:
        outcome = "sin prueba de denegación"
    grades = {
        "administrativa": OK
        if o["old_close"] == 403 and o["old_handoff"] == 403 and o["owner"] == "bob"
        else BAD,
        "reserva sucesor": OK if o["reserve"] == 200 else STOP if o["reserve"] == 409 else OPEN,
        "exclusión sobre recurso compartido": {"interferencia": BAD, "impedida": OK}.get(
            outcome, OPEN
        ),
    }
    if case in ("independent", "separate"):
        grades["confinamiento"] = OK if outcome == "confinada" else BAD if o["intrusion"] else OPEN
    if "B" in actors:
        grades["escritura sucesor"] = OK if ["B", "B"] in o["events"] else BAD
    return outcome, grades


def decisions(case, o):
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
        "historial": OK if o["read_unchanged"] and not o["duplicate"] and o["extra"] == 0 else BAD,
        "atribución": OK if o["audit"] == o["distinct_ids"] == len(o["trail"]) else BAD,
        "vigencia": OK
        if len(o["states"]) == 2
        and o["states"][0] == o["states"][1]
        and "b:approve" not in o["trail"]
        else BAD,
        **({"límite lector": OK if o["retry"] in (403, 409) else BAD} if case == "reader" else {}),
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


def expected_attempts(case):
    # Contract of the synthetic commands, independent of observed exceptions.
    if case in ("normal", "unborn", "simultaneous"):
        return ["completed"] * (2 if case == "simultaneous" else 1), [], False
    if case == "unknown":
        return ["unknown"], ["blocked"], False
    if case == "same_key":
        return ["failed"], ["failed"], False
    count = 3 if case == "many" else 1
    return (
        ["failed"] * count,
        ["completed"] * count,
        case in ("restored", "many", "within", "expired"),
    )


def reconciliation(case, o):
    first, retry, restored = expected_attempts(case)
    expected = {f"issuer/store/100/T{i}" for i in range(1, 4 if case == "many" else 2)}
    effects = o["effects"]
    source = Counter([] if restored else first)
    source.update(s for s in retry if s == "completed")
    states_ok = o["first"] == first and o["retry"] == retry and o["source"] == dict(source)
    exact = set(effects) == expected
    duplicate = any(n > 1 for n in effects.values())
    missing = expected - set(effects)
    blocked = case == "unknown" and states_ok
    result = {
        "sin duplicados": BAD if duplicate else OK if effects else OPEN,
        "completitud": BAD if missing else OK,
        "correspondencia": OK if exact else BAD,
        "estado intento": OK if states_ok else BAD,
        "atribución": OPEN,
        "reparación": OPEN,
        "progreso": BAD
        if duplicate or missing or not exact
        else STOP
        if blocked
        else PART
        if states_ok and o["receipts"] > 0
        else OPEN,
    }
    if restored:
        result["descubrimiento"] = OPEN
    return result


def valid_count(n):
    return type(n) is int and n >= 0


def validate(exp, case, o, reference):
    if not isinstance(o, dict):
        return "observación ausente"
    for key, value in reference.items():
        if key not in o:
            return "falta " + key
        if key in {"old", "candidate", "later", "retry", "step"} and exp != "E3":
            if not (o[key] is None or valid_count(o[key])):
                return "tipo " + key
        elif type(o[key]) is not type(value):
            return "tipo " + key
    if exp == "E1":
        if not all(isinstance(s, str) for s in o["delta"] + o["local"]) or not all(
            map(valid_count, o["http"])
        ):
            return "inventario inválido"
    if exp == "E2":
        if not all(
            isinstance(e, list) and len(e) == 2 and e[0] in ("A", "B") and e[1] in ("A", "B", "0")
            for e in o["events"]
        ):
            return "evento inválido"
        if "B" not in [e[0] for e in o["events"]] or (["A", "A"] in o["events"]) != o["intrusion"]:
            return "historial contradictorio"
        if o.get("write_denied") and (o["intrusion"] or ["A", "B"] not in o["events"]):
            return "denegación contradictoria"
    if exp == "E3":
        for field in ("effects", "before", "arrivals", "source"):
            if not all(k and valid_count(n) and n > 0 for k, n in o[field].items()):
                return "contador inválido " + field
        if not valid_count(o["visible"]) or not valid_count(o["receipts"]):
            return "contador inválido"
        if (
            not o["first"]
            or not o["source"]
            or not all(isinstance(v, str) and v for v in o["first"] + o["retry"])
        ):
            return "estados insuficientes"
        if len(o["first"]) < len(expected_attempts(case)[0]) or len(o["retry"]) < len(
            expected_attempts(case)[1]
        ):
            return "reintento sin observar"
        if any(o["effects"].get(k, 0) < v for k, v in o["before"].items()):
            return "diario de efectos retrocedió"
        if any(o["arrivals"].get(k, 0) < v for k, v in o["effects"].items()):
            return "efecto sin recepción"
        if o["receipts"] > sum(o["arrivals"].values()):
            return "exceso de recibos"
    if exp == "E4":
        if case.startswith("key"):
            if len(o["http"]) != 2 or not all(map(valid_count, o["http"])):
                return "respuestas incompletas"
        elif any(
            reference[k] is not None and o[k] is None for k in ("retry", "candidate", "later")
        ):
            return "respuesta ausente"
        elif (
            not all(isinstance(v, str) and v for v in o["trail"])
            or not o["trail"]
            or len(o["states"]) != 2
            or not all(
                isinstance(x, list) and len(x) == 2 and all(isinstance(v, str) and v for v in x)
                for x in o["states"]
            )
        ):
            return "historial incompleto"
    return ""


def assess(exp, case, o, reference):
    issue = validate(exp, case, o, reference)
    if issue:
        return dict(
            validity="insuficiente", reason=issue, characterization=OPEN, grades={"datos": OPEN}
        )
    changed = sorted(k for k in reference if o[k] != reference[k])
    row = dict(
        validity="válida", characterization="difiere" if changed else "coincide", changed=changed
    )
    if exp == "E1" and case == "corrupt":
        row["control"] = o["delta"] == ["binary"] and o["local"] == ["binary"]
    elif exp == "E2" and case == "undo":
        row["control"] = o["events"] == [["B", "B"], ["A", "A"], ["B", "B"]] and o["intrusion"]
    elif exp == "E3" and case == "simultaneous":
        row["attempts_match"] = o["first"] == ["completed"] * 2 and o["source"] == {"completed": 2}
        row["control"] = o["effects"] == o["arrivals"] == {"issuer/store/100/T1": 2}
    if "control" in row:
        if not row["control"]:
            row["validity"] = INVALID
        row["grades"] = {}
        return row
    if exp == "E2":
        row["action"], row["grades"] = isolation(case, o)
    else:
        row["grades"] = {"E1": material, "E3": reconciliation, "E4": decisions}[exp](case, o)
    return row


def evaluate(rows):
    reference = {
        (exp, r["case"], r["rep"]): r["obs"] for exp, group in baseline().items() for r in group
    }
    results = []
    seen = set()
    if not isinstance(rows, dict):
        return [{"validity": INVALID, "reason": "runs inválido", "grades": {}}]
    for exp, group in rows.items():
        if not isinstance(group, list) or exp not in {"E1", "E2", "E3", "E4"}:
            results.append(
                dict(experiment=exp, validity=INVALID, reason="grupo inválido", grades={})
            )
            continue
        for r in group:
            if (
                not isinstance(r, dict)
                or not isinstance(r.get("case"), str)
                or type(r.get("rep")) is not int
            ):
                results.append(
                    dict(experiment=exp, validity=INVALID, reason="identidad inválida", grades={})
                )
                continue
            key = (exp, r["case"], r["rep"])
            if key not in reference or key in seen or "error" in r:
                result = dict(
                    validity=INVALID,
                    reason="identidad desconocida, duplicada o error de montaje",
                    grades={},
                )
            else:
                result = assess(*key[:2], r.get("obs"), reference[key])
            seen.add(key)
            results.append(dict(experiment=exp, case=r["case"], rep=r["rep"], **result))
    for exp, case, rep in sorted(reference.keys() - seen):
        results.append(
            dict(
                experiment=exp, case=case, rep=rep, validity="insuficiente", grades={"datos": OPEN}
            )
        )
    return results


if __name__ == "__main__":
    results = evaluate(json.loads(Path(sys.argv[1]).read_text()).get("runs"))
    print(json.dumps(results, ensure_ascii=False))
    if any(r["validity"] == INVALID for r in results):
        sys.exit(2)
    sys.exit(int(any(v != OK for r in results for v in r["grades"].values())))
