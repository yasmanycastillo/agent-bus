import json
from contextlib import closing

import pytest

from agent_bus import learning, regressions as reg, pilot_fixture as pf, decimal_checks as dc
from agent_bus.structured_review import parse

GOOD = pf.CONTROL.encode()
BAD = GOOD.replace(b"format(n, 'f')", b"format(n, '.2f')")
ROWS = [["X", "kg", "0.000001"]]


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    return reg.Ledger(tmp_path / "repo")


def observe(ledger, code=BAD, source="review"):
    d = dict(sha=dc.blob(code))
    learning.finding(d, source, reg.CRITERION, "contradiction", reg.digest(b"proof"))
    return ledger.observe(code, next(iter(d["observations"].values())), b"proof")


def test_scope_freeze_replay(ledger, tmp_path):
    a = observe(ledger)
    b = observe(ledger, source="external")
    assert ledger.select(reg.POLICY) == []
    for claim in (a, b, a):
        ledger.verify(BAD, claim, ROWS, "first")
    assert len(ledger.events()) == 4 and len(ledger.effective()) == 1
    checks = pf.fingerprints("compras")
    plan = ledger.freeze("second", checks)
    assert len(plan["cases"]) == 1 and len(plan["cases"][0]["origins"]) == 2
    foreign = reg.Ledger(tmp_path / "other")
    observe(foreign)
    assert not foreign.select(reg.POLICY) and not ledger.select("rounded")
    with pytest.raises(ValueError):
        ledger.verify(GOOD, a, ROWS, "mismatch")
    with pytest.raises(ValueError):
        ledger.verify(BAD, a, [["x", "kg", "1e2"]], "invalid")
    with pytest.raises(ValueError):
        ledger.observe(BAD, {}, b"")
    ledger.withdraw(a, "withdraw")
    ledger.withdraw(b, "withdraw")
    assert not ledger.select(reg.POLICY) and ledger.freeze("second", checks) == plan
    with pytest.raises(ValueError):
        ledger.freeze("second", pf.fingerprints("compras", version=2))


def test_conflict_and_recovery(ledger, monkeypatch):
    a = observe(ledger)
    ledger.verify(BAD, a, ROWS, "A")
    issue = next(iter(ledger.effective()))
    proposal = ledger.propose(issue, "lossless", "exact")
    with pytest.raises(ValueError):
        ledger.editorial(proposal, "approve")
    with monkeypatch.context() as m:
        m.setattr(
            dc,
            "evaluate",
            lambda *_: [dict(expected=ROWS, observed=ROWS, structure=True, passed=True)],
        )
        b = ledger.verify(BAD, a, ROWS, "B")
    assert ledger.effective()[issue]["status"] == "conflict"
    assert not ledger.select(reg.POLICY)
    ledger.withdraw(b, "revoked")
    assert ledger.select(reg.POLICY)
    ledger.editorial(proposal, "approve", authorized=True)
    ledger.editorial(proposal, "withdraw", authorized=True)
    assert len(ledger.effective()[issue]["editorial"]) == 2
    assert ledger.select(reg.POLICY)


def test_missing_then_out_of_order(ledger):
    a = observe(ledger)
    ledger.verify(BAD, a, ROWS, "one")
    with closing(learning.database(ledger.root)) as db, db:
        db.execute("DELETE FROM regression_events WHERE id=?", (a,))
    assert not ledger.select(reg.POLICY)
    assert observe(ledger) == a and ledger.select(reg.POLICY)
    claim = observe(ledger, GOOD)
    ledger.verify(GOOD, claim, ROWS, "good")
    assert {g["status"] for g in ledger.effective().values()} == {"reproduced", "refuted"}


def test_delivery_and_control(ledger, tmp_path):
    repo = tmp_path / "repo"

    def run(name, **kw):
        d = pf.project_ticket(repo, name, **kw)
        return pf.verify_ticket(repo, d, BAD, reg.identity(BAD))

    assert run("A", version=2)["status"] == "insufficient"
    assert run("B")["status"] == "insufficient"
    assert run("control", recover=False)["status"] == "passed"
    with pytest.raises(ValueError):
        pf.verify_ticket(repo, pf.project_ticket(repo, "C"), GOOD, reg.identity(BAD))


def test_v3():
    assert not dc.properties(GOOD)["failed"]
    assert dc.properties(GOOD.replace(b"format(n, 'f')", b"format(float(n), 'f')"))["failed"]
    assert dc.oracle(ROWS) == ROWS
    assert pf.fingerprints("compras", version=3) != pf.fingerprints("compras", version=2)


OK = '{"verdict":"approve","summary":"ok","findings":[]}'
FENCE = "```json\n" + OK + "\n```"


def test_fence_opt_in():
    assert parse(OK)["valid"] and not parse(FENCE)["valid"]
    record = parse(FENCE, "fenced-v1")
    assert (
        record["valid"]
        and record["raw"] == FENCE
        and record["extracted_sha256"] == reg.digest(OK.encode())
    )


@pytest.mark.parametrize(
    "bad",
    [
        "extra" + FENCE,
        FENCE + "x",
        FENCE + FENCE,
        OK[:-1] + ',"summary":"x"}',
        OK.replace("[]", "[NaN]"),
        OK.replace("[]", "[Infinity]"),
        OK.replace("[]", "[1e9999]"),
        "{}",
        OK.replace("[]", "false"),
        OK.replace("[]", "[" * 18 + "]" * 18),
        OK.replace('"ok"', '"' + ("x" * 65536) + '"'),
        OK.replace("approve", "changes_requested"),
        json.dumps(
            dict(
                verdict="approve",
                summary="x",
                findings=[
                    dict(
                        criterion="c",
                        location="l",
                        cause="r",
                        input=[],
                        expected=[],
                        predicted=[],
                        blocking=True,
                    )
                ],
            )
        ),
    ],
)
def test_invalid_review(bad):
    assert parse(bad, "fenced-v1")["status"] == "inconclusive"


def test_ordinary_profile_checks_bound_blob(ledger, tmp_path):
    from agent_bus import pilot

    repo = tmp_path / "repo"
    d = pf.project_ticket(repo, "earlier", version=2)
    pf.verify_ticket(repo, d, BAD, reg.identity(BAD))
    current = pf.project_ticket(repo, "later")
    p = dict(project=str(repo), local=current)
    review = tmp_path / "review"
    pf.prepare(review, "compras")
    (review / "importador.py").write_bytes(BAD)
    git = pilot.jobs.git
    git(review, "add", "importador.py")
    tree = git(review, "write-tree")
    commit = git(
        review,
        "-c",
        "user.name=Pilot",
        "-c",
        "user.email=test@localhost",
        "commit-tree",
        tree,
        "-m",
        "Temporary fixture",
    )
    assert git(review, "rev-parse", commit + "^{tree}") == tree
    assert len({commit, tree, dc.blob(BAD)}) == 3
    preview = pilot.verify_delivery(review, dict(sha=commit, pilot=p))
    assert (
        preview["status"] == "insufficient"
        and preview["recovered_count"] == 1
        and "recovered" not in preview
    )
    (review / "importador.py").write_bytes(GOOD)
    with pytest.raises(ValueError, match="Blob distinto"):
        pilot.verify_delivery(review, dict(sha=commit, pilot=p))


def test_ledger_stops_on_changed_proof(ledger):
    claim = observe(ledger)
    ledger.verify(BAD, claim, ROWS, "first")
    with closing(learning.database(ledger.root)) as db, db:
        db.execute("UPDATE regression_events SET body='{}' WHERE id=?", (claim,))
    with pytest.raises(ValueError, match="dañado"):
        ledger.select(reg.POLICY)
