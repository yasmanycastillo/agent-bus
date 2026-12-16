"""No live accounts or network inference. Each test has its own private jobs."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

import direct
import h31
from pilot import git, save


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    for key in ("H25_DEV_OAUTH", "H25_BOB_OAUTH", "DBUS_SESSION_BUS_ADDRESS"):
        monkeypatch.delenv(key, raising=False)


def new(tmp_path, mode="C2", pair=1, scenario="straight"):
    return h31.prepare(tmp_path, mode, pair, "deterministic", scenario)


def wait(root):
    limit = time.monotonic() + 45
    while time.monotonic() < limit:
        if not h31.load(root, "job")["active"]:
            with (root / "dispatch").open("a") as lock:
                try:
                    h31.fcntl.flock(lock, h31.fcntl.LOCK_EX | h31.fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                return h31.load(root)
        time.sleep(0.04)
    pytest.fail("supervisor timeout")


def test_control_detached(tmp_path):
    env = dict(os.environ, HOME=str(tmp_path))
    cli = [sys.executable, str(Path(h31.__file__).resolve())]
    raw = subprocess.check_output(cli + ["start", "--control"], env=env, text=True)
    ident = json.loads(raw)["id"]
    root = tmp_path / ".local/share/codec-pilot/H31" / ident
    with pytest.raises(ValueError):
        h31.handle(root, "start")
    d = wait(root)
    assert d["state"] == "awaiting_human" and d["round"] == 2
    first, second = d["reports"][1::2]
    assert first["verdict"] == "changes_requested" and second["verdict"] == "approve"
    assert first["sha"] != second["sha"] and first["revision"] != second["revision"]
    assert direct.worker.isolated(root / "bob-1", ["-c", h31.case.reserved(1)]).returncode != 0
    assert d["manual_sha"] == d["manual_code"] == d["manual_verdict"] == 0
    s = json.loads(subprocess.check_output(cli + ["summary", ident], env=env, text=True))
    assert s["validation"]["G"]["current"] and s["can_accept"]
    assert "37/37" in h31.brief(s)
    assert h31.load(root, "notice")["state"] == "awaiting_human"
    for action in ("evidence", "correct"):
        h31.handle(root, action, reason="need evidence")
        h31.handle(root, "pending", reason="wait")
        with pytest.raises(ValueError):
            h31.handle(root, "accept", reason="premature")
        h31.handle(root, "withdraw", reason="resolved by inspection")
    h31.handle(root, "mark", reason="return")
    h31.handle(root, "mark", reason="understood")
    assert h31.handle(root, "accept", reason="calibration")["accepted"]
    assert git(root / "target", "rev-parse", "main") == d["base"]
    metrics = h31.metrics(root)
    assert metrics["autonomous_corrections"] == 1 and metrics["info_requests"] == 1
    assert list(metrics["clock"].values()) == sorted(metrics["clock"].values())
    with pytest.raises(ValueError):
        h31.handle(root, "decline", reason="late")


def test_budget_and_replay(tmp_path):
    root = new(tmp_path)
    d = h31.load(root)
    d["remaining"] = 40999
    save(root / "run.json", d)
    h31.handle(root, "start")
    out = wait(root)
    assert out["state"] == "held" and not out["reports"]
    assert "presupuesto preventivo" in out["exceptions"][0]["error"]
    assert not (root / "dev-1").exists()
    with pytest.raises(ValueError):
        h31.handle(root, "start")


def test_kill_before_completion(tmp_path):
    root = new(tmp_path, scenario="correction")
    h31.handle(root, "start")
    deadline = time.monotonic() + 20
    while not (root / "dev-1").exists():
        assert time.monotonic() < deadline
        time.sleep(0.02)
    pid = h31.load(root, "job")["pid"]
    assert os.getsid(pid) == pid
    os.kill(pid, signal.SIGKILL)
    while h31.handle(root, "status")["state"] == "running":
        assert time.monotonic() < deadline
        time.sleep(0.02)
    d = h31.load(root)
    assert d["state"] == "held" and d["accepted"] is None
    assert "interrumpido" in d["exceptions"][0]["error"]
    assert h31.load(root, "notice")["state"] == "held"
    with pytest.raises(ValueError):
        h31.handle(root, "start")


def test_pair_and_measurement(tmp_path):
    b = new(tmp_path, "B2", 2)
    c = new(tmp_path, "C2", 2)
    assert h31.load(b)["base"] == h31.load(c)["base"]
    h31.handle(b, "start")
    a = wait(b)
    assert a["state"] == "submitted"
    with pytest.raises(ValueError):
        h31.handle(b, "review", sha="wrong")
    h31.handle(b, "review", sha=a["sha"])
    v = wait(b)["reports"][-1]
    h31.handle(b, "decide", reason=v["reason"], decision=v["verdict"])
    assert wait(b)["manual_verdict"] == 1
    h31.handle(c, "start")
    assert wait(c)["tree"] == h31.load(b)["tree"]
    for root in (b, c):
        assert h31.handle(root, "summary")["can_accept"]
        rows = h31.handle(root, "activity")["rows"]
        answer = " ".join(str(sum(n for k, n in rows if k == x)) for x in "AB")
        assert h31.handle(root, "activity", reason=answer) == dict(correct=True, during=False)
        assert answer not in (root / "events.jsonl").read_text()
        h31.handle(root, "accept", reason="simulated")
        with pytest.raises(ValueError):
            h31.handle(root, "measure", reason='{"attention_s":9999}')
        assert h31.metrics(root)["autonomy_pct"] is None
        obs = dict(
            setup_s=1,
            delegation_s=1,
            attention_s=0.2 if root == b else 0.1,
            monitoring_s=0.05,
            continuous_s=[0.5],
            usable_autonomy_s=0.4,
            recovery_s=1,
            inspection_s=2,
            decision_s=1,
            marginal_cost=0,
        )
        m = h31.handle(root, "measure", reason=json.dumps(obs))
        assert m["too_short"] and not m["activity_completed_during"]
        assert m["autonomy_pct"] == pytest.approx(
            100 * (1 - obs["attention_s"] / h31.load(root)["elapsed_s"])
        )
        with pytest.raises(ValueError):
            h31.handle(root, "measure", reason=json.dumps(obs))
    assert h31.compare([b, c])["human_s_saved"]["2"] == pytest.approx(0.1)
    assert not (b / "lab.db").exists()


def test_missing_evidence_and_decline(tmp_path):
    root = new(tmp_path)
    h31.handle(root, "start")
    assert wait(root)["quality"]
    (root / "lab.db").rename(root / "missing.db")
    s = h31.handle(root, "summary")
    assert not s["can_accept"] and s["validation"]["G"] is None and "accept" not in s["options"]
    with pytest.raises(ValueError):
        h31.handle(root, "accept", reason="invalid")
    assert not (root / "lab.db").exists()
    assert h31.handle(root, "decline", reason="absent")["accepted"] is False


def test_no_live_without_gate(tmp_path):
    root = new(tmp_path)
    d = h31.load(root)
    d["engine"] = "claude"
    save(root / "run.json", d)
    with pytest.raises(ValueError):
        h31.handle(root, "start")
    with pytest.raises(ValueError):
        h31.handle(root, "start", live=True)
    assert h31.load(root)["state"] == "ready"
    with pytest.raises(ValueError):
        h31.resolve(tmp_path, "../anything")


def test_result_unavailable_until_dispatch_released(tmp_path):
    root = new(tmp_path)
    with (root / "dispatch").open("a") as lock:
        h31.fcntl.flock(lock, h31.fcntl.LOCK_EX)
        assert h31.handle(root, "status")["state"] == "running"
        assert not h31.handle(root, "summary")["can_accept"]
    assert h31.handle(root, "status")["state"] == "ready"


def test_forecast_keeps_first_delivery_when_review_is_unaffordable(tmp_path, monkeypatch):
    root = new(tmp_path, "B2")
    real = direct.subprocess_role

    def measured(payload):
        assert payload["role"] == "dev" and payload["engine"] == "deterministic"
        report = real(payload)
        report["usage"]["tokens"] = 63500
        return report

    monkeypatch.setattr(direct, "subprocess_role", measured)
    direct.operate(root, "begin", managed=True)
    direct.operate(root, "produce", managed=True)
    sha = h31.load(root)["sha"]
    with pytest.raises(ValueError, match="held"):
        direct.operate(root, "review", sha=sha, managed=True)
    d = h31.load(root)
    assert d["state"] == "held" and d["remaining"] == 16500 and d["forecast"]["minimum"] == 17000
    assert len(d["reports"]) == 1 and d["sha"] == git(root / "target", "rev-parse", "topic")
    assert not (root / "bob-1").exists()


def test_control_does_not_enter_natural_comparison(tmp_path):
    root = new(tmp_path, scenario="correction")
    with pytest.raises(ValueError, match="naturales"):
        h31.compare([root, new(tmp_path, "B2")])
    d = h31.load(root)
    d["contract"][0] = "modified"
    save(root / "run.json", d)
    with pytest.raises(ValueError, match="reglas"):
        h31.handle(root, "start")
