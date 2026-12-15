"""Adversarial changes to copies of the frozen observations."""

from copy import deepcopy

import pytest

from acceptance import BAD, INVALID, OK, OPEN, STOP, assess, baseline, evaluate

T = "issuer/store/100/T1"
SHARED = "exclusión sobre recurso compartido"


def grade(exp, case, **changes):
    original = next(r["obs"] for r in baseline()[exp] if r["case"] == case)
    return assess(exp, case, {**original, **changes}, original)


def test_batch_integrity():
    runs = baseline()
    rows = evaluate(runs)
    assert len(rows) == 111
    assert all(r["validity"] == "válida" and r["characterization"] == "coincide" for r in rows)
    assert sum(r.get("control", False) for r in rows) == 9
    runs["E1"][1] = deepcopy(runs["E1"][0])
    results = evaluate(runs)
    assert sum(r["validity"] == INVALID for r in results) == 1
    assert sum(r["validity"] == "insuficiente" for r in results) == 1


@pytest.mark.parametrize(
    "case,action",
    [("no_return", "sin intento"), ("separate", "confinada"), ("independent", "confinada")],
)
def test_no_proof_of_denial(case, action):
    result = grade("E2", case)
    assert result["action"] == action
    assert result["grades"][SHARED] == OPEN


def test_denial_requires_evidence():
    assert grade("E2", "after")["grades"][SHARED] == BAD
    fields = dict(events=[["B", "B"], ["A", "B"]], intrusion=False, prior="B")
    assert grade("E2", "after", **fields)["grades"][SHARED] == OPEN
    assert grade("E2", "after", **fields, write_denied=True)["grades"][SHARED] == OK


@pytest.mark.parametrize(
    ("exp", "case", "changes"),
    [
        ("E1", "corrupt", {"delta": []}),
        ("E2", "undo", {"events": [["B", "B"]], "intrusion": False}),
        ("E3", "simultaneous", {"effects": {T: 1}, "before": {T: 1}}),
    ],
)
def test_blind_control_invalidates_setup(exp, case, changes):
    result = grade(exp, case, **changes)
    assert result["validity"] == INVALID and not result["control"] and not result["grades"]


@pytest.mark.parametrize(
    ("exp", "case", "changes"),
    [
        ("E3", "normal", {"source": {}}),
        ("E3", "many", {"first": ["failed"]}),
        ("E3", "normal", {"effects": {T: True}}),
        ("E3", "normal", {"receipts": -1}),
        ("E3", "normal", {"arrivals": {}}),
        ("E2", "after", {"events": []}),
        ("E4", "same", {"retry": None}),
        ("E4", "normal", {"trail": []}),
        ("E1", "reopen", {"index": 1}),
    ],
)
def test_insufficient(exp, case, changes):
    assert grade(exp, case, **changes)["grades"] == {"datos": OPEN}


def test_missing_field():
    runs = baseline()
    del runs["E3"][0]["obs"]["effects"]
    assert any(r.get("reason") == "falta effects" for r in evaluate(runs))


def test_positive_attempt_evidence():
    assert (
        grade("E3", "normal", first=["cancelled"], source={"cancelled": 1})["grades"][
            "estado intento"
        ]
        == BAD
    )
    assert grade("E3", "normal", first=["completed"])["grades"]["estado intento"] == BAD
    result = grade("E3", "normal", first=["completed"], source={"completed": 1})
    assert result["characterization"] == "difiere"
    assert result["grades"]["estado intento"] == OK
    assert result["grades"]["atribución"] == result["grades"]["reparación"] == OPEN
    assert grade("E3", "unknown")["grades"]["progreso"] == STOP


def test_counts_are_not_intentions():
    empty = grade("E3", "normal", before={}, effects={}, receipts=0)["grades"]
    assert empty["sin duplicados"] == OPEN and empty["completitud"] == BAD
    wrong = grade("E3", "normal", before={}, effects={"wrong": 1}, arrivals={"wrong": 1})["grades"]
    assert wrong["sin duplicados"] == OK and wrong["correspondencia"] == BAD
    partial = grade("E3", "many", before={}, effects={T: 1})["grades"]
    assert partial["completitud"] == BAD
    duplicate = grade("E3", "lost")["grades"]
    assert duplicate["completitud"] == OK and duplicate["sin duplicados"] == BAD


def test_real_duplicate_is_not_a_control():
    assert grade("E4", "same")["grades"]["historial"] == BAD
    assert grade("E4", "normal")["grades"]["historial"] == OK
