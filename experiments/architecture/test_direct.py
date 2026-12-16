"""Opt-in H25 calibration, with no model requests. Linux and bwrap required."""

import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

import pytest

import direct
from pilot import git


def init(tmp_path, mode="C2", scenario="straight"):
    root = tmp_path / mode
    direct.initialize(root, mode, "deterministic", scenario, "Synthetic conversion", "fixture")
    return root


def read(root):
    return json.loads((root / "run.json").read_text())


def observe(root):
    d = read(root)
    repo = root / "target"
    assert git(repo, "symbolic-ref", "HEAD") == "refs/heads/main"
    assert git(repo, "rev-parse", "HEAD") == d["base"]
    assert not git(repo, "status", "--porcelain")
    assert not git(repo, "remote")
    return d


def test_correction(tmp_path):
    root = init(tmp_path, scenario="correction")
    direct.operate(root, "run")
    d = observe(root)
    assert d["state"] == "awaiting_human" and d["accepted"] is None and d["quality"]
    assert d["manual_sha"] == d["manual_verdict"] == d["manual_code"] == 0
    assert d["round"] == 2
    with sqlite3.connect(root / "lab.db") as c:
        rows = c.execute(
            "SELECT revision,sha,verdict FROM exclusive_decisions ORDER BY rowid"
        ).fetchall()
        assert [r[2] for r in rows] == ["changes_requested", "approve"]
        assert len({r[0] for r in rows}) == len({r[1] for r in rows}) == 2
        assert rows[1][1] == git(root / "target", "rev-parse", "topic")
        assert c.execute("SELECT count(*) FROM reviews").fetchone() == (0,)
        assert c.execute("SELECT count(*) FROM exclusive_checks").fetchone() == (1,)
        assert c.execute(
            "SELECT count(DISTINCT actor_session_id) FROM audit_log WHERE action in ('exclusive_verdict','complete_handoff','verification_finish')"
        ).fetchone() == (3,)
    assert (
        git(root / "target", "merge-tree", "--write-tree", d["base"], d["sha"])
        == d["evidence"]["result"]["tree"]
    )
    with pytest.raises(ValueError, match="not eligible"):
        direct.operate(root, "run")
    direct.operate(root, "accept", reason="calibration only")
    assert observe(root)["accepted"]
    with pytest.raises(ValueError):
        direct.operate(root, "accept", reason="repeat")


@pytest.mark.parametrize(
    "scenario,expected",
    [("lost-session", "HTTP 401"), ("timeout", "TimeoutExpired"), ("repeat", "no progress")],
)
def test_holds(tmp_path, scenario, expected):
    root = init(tmp_path, scenario=scenario)
    with pytest.raises(ValueError, match="held"):
        direct.operate(root, "run")
    d = observe(root)
    assert (
        d["state"] == "held" and d["accepted"] is None and expected in d["exceptions"][0]["error"]
    )
    with sqlite3.connect(root / "lab.db") as c:
        assert not c.execute("SELECT * FROM exclusive_checks").fetchall()
    with pytest.raises(ValueError):
        direct.operate(root, "run")


def test_manual(tmp_path):
    root = init(tmp_path, "B2")
    direct.operate(root, "begin")
    direct.operate(root, "produce")
    direct.operate(root, "review", sha=read(root)["sha"])
    review = read(root)["reports"][-1]
    direct.operate(root, "decide", decision=review["verdict"], reason=review["reason"])
    d = observe(root)
    assert d["quality"] and d["manual_sha"] == d["manual_verdict"] == 1
    assert not (root / "lab.db").exists()
    (root / "target" / "unexpected").touch()
    with pytest.raises(ValueError, match="Git drift"):
        direct.operate(root, "accept", reason="stale")


def test_interruption(tmp_path):
    root = init(tmp_path, scenario="timeout")
    with subprocess.Popen(
        [sys.executable, str(Path(direct.__file__)), str(root), "run"]
    ) as process:
        try:
            deadline = time.monotonic() + 12
            while not (root / "dev-1").exists():
                assert time.monotonic() < deadline and process.poll() is None
                time.sleep(0.01)
            with pytest.raises(ValueError, match="already running"):
                direct.operate(root, "run")
        finally:
            process.kill()
            process.wait()
    direct.operate(root, "status")
    d = observe(root)
    assert d["state"] == "held" and "abandoned" in d["exceptions"][0]["error"]
    with pytest.raises(ValueError):
        direct.operate(root, "run")


def test_isolation_and_live_gate(tmp_path):
    root = init(tmp_path)
    check = direct.worker.isolated(
        root / "target",
        ["-c", "import os; assert not os.path.exists('/home'); open('duration.py','w')"],
    )
    assert check.returncode and "Read-only" in check.stderr
    d = read(root)
    d["engine"] = "claude"
    direct.save(root / "run.json", d)
    with pytest.raises(ValueError, match="explicit live"):
        direct.operate(root, "run")
    assert read(root)["state"] == "ready"


def test_observations(tmp_path):
    root = init(tmp_path)
    direct.operate(root, "run")
    with pytest.raises(ValueError, match="overlapping"):
        direct.operate(root, "metrics", reason='{"attention_s":1801}')
    direct.operate(root, "metrics", reason='{"attention_s":0.1,"terminals":1}')
    assert read(root)["attention_s"] == 0.1 and read(root)["coordination_cost"] is None
    for reason in ('{"attention_s":0}', '{"accepted":1}', '{"app_switches":-1}'):
        with pytest.raises(ValueError):
            direct.operate(root, "metrics", reason=reason)


def test_human_timing():
    d = {"elapsed_s": 100}
    direct.record_observations(
        d,
        dict(
            setup_s=30,
            monitoring_s=5,
            blocked_s=15,
            continuous_s=[20, 30],
            usable_autonomy_s=25,
            exceptional_interventions=1,
        ),
    )
    assert "operational_autonomy_pct" not in d
    direct.record_observations(d, dict(attention_s=20, decision_s=10))
    assert d["potential_s"] == d["operational_autonomy_pct"] == 80
    direct.record_observations(d, {"secondary_activity": "parcial"})
    with pytest.raises(ValueError):
        direct.record_observations(d, {"secondary_activity": "completa"})
    for invalid in (
        dict(continuous_s=[101]),
        dict(blocked_s=80, usable_autonomy_s=30),
        dict(attention_s=1, monitoring_s=2),
        dict(continuous_s=[False]),
    ):
        with pytest.raises(ValueError):
            direct.record_observations({"elapsed_s": 100}, invalid)


def test_manual_stop(tmp_path):
    root = init(tmp_path, "B2")
    direct.operate(root, "begin")
    direct.operate(root, "abort", reason="operator unavailable")
    direct.operate(root, "metrics", reason='{"exceptional_interventions":1}')
    assert observe(root)["state"] == "held"
    with pytest.raises(ValueError):
        direct.operate(root, "produce")


def test_client_error_usage(monkeypatch, tmp_path):
    worker = direct.worker
    monkeypatch.setenv("ROLE_OAUTH", "fixture")
    monkeypatch.setenv("H25_CLI", "/usr/bin/false")
    result = {
        "is_error": True,
        "usage": dict(
            input_tokens=1,
            output_tokens=2,
            cache_read_input_tokens=3,
            cache_creation_input_tokens=4,
        ),
    }
    monkeypatch.setattr(
        worker.subprocess,
        "run",
        lambda *a, **kw: subprocess.CompletedProcess([], 1, json.dumps(result)),
    )
    _, usage = worker.participant(
        dict(engine="claude", role="dev", model="fixture", timeout=1), tmp_path, ""
    )
    assert usage["failed"] and usage["tokens"] == 10


@pytest.mark.parametrize("mode", ["B2", "C2"])
def test_h28_pair(tmp_path, mode):
    root = tmp_path / mode
    direct.initialize(
        root, mode, "deterministic", "correction", direct.h28.BRIEF, "fixture", protocol="H28"
    )
    initial = observe(root)
    assert initial["remaining"] == 80000 and initial["rounds"] == 2
    assert initial["contract"] == direct.h28.CONTRACT
    assert {p.name for p in (root / "target").iterdir()} == {
        ".git",
        "duration.py",
        "test_duration.py",
    }
    if mode == "B2":
        direct.operate(root, "begin")
        for _ in range(2):
            direct.operate(root, "produce")
            direct.operate(root, "review", sha=read(root)["sha"])
            verdict = read(root)["reports"][-1]
            direct.operate(root, "decide", decision=verdict["verdict"], reason=verdict["reason"])
    else:
        direct.operate(root, "run")
    d = observe(root)
    assert (
        d["state"] == "awaiting_human" and d["accepted"] is None and d["independent"] == "129/129"
    )
    assert d["manual_sha"] == d["manual_verdict"] == (2 if mode == "B2" else 0)
    assert d["round"] == 2 and d["reports"][1]["verdict"] == "changes_requested"
    if mode == "C2":
        assert (
            d["evidence"]["result"]["tree"] == d["tree"]
            and not d["evidence"]["publication_authorized"]
        )
    else:
        assert not (root / "lab.db").exists()
    assert direct.worker.isolated(root / "bob-1", ["-c", direct.h28.RESERVED]).returncode != 0
    direct.operate(root, "accept", reason="synthetic only")
    assert observe(root)["accepted"]
