"""Calibration only. No model, participant workspace, or live bus required."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import human
import pilot


@pytest.fixture
def block(tmp_path, monkeypatch):
    root = tmp_path / "block"
    monkeypatch.setenv("AGENT_BUS_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.delenv("AGENT_BUS_E4_WITNESS", raising=False)
    monkeypatch.setenv("AGENT_BUS_ALLOW_UNSIGNED", "0")
    monkeypatch.setenv("AGENT_BUS_E4_VERIFY_ROOT", "")
    human.prepare(root)
    return root


def read(f):
    return json.loads((f / "run.json").read_text())


def fake(monkeypatch, f, role):
    def stub(args, **kw):
        assert (
            args[0] == "claude" and "--strict-mcp-config" in args and args[-2:] == ["--tools", ""]
        )
        assert not list(Path(kw["cwd"]).iterdir())
        assert "pilot_eval" not in kw["input"] and pilot.FIX not in kw["input"]
        return SimpleNamespace(
            returncode=0,
            stdout=json.dumps(
                dict(
                    usage=dict.fromkeys(human.FIELDS, 3),
                    result="calibration",
                    modelUsage={"stub": {}},
                )
            ),
        )

    with monkeypatch.context() as m:
        m.setattr("builtins.input", lambda x: "ENVIAR")
        m.setattr(human.subprocess, "check_output", lambda *a, **kw: "stub")
        m.setattr(human.subprocess, "run", stub)
        human.run(f, "ask", role)


def test_clean_and_meter(block, monkeypatch):
    f = block / "interrupt/A"
    assert len(list(block.glob("*/*/run.json"))) == 6
    for path in block.glob("*/*/run.json"):
        assert "started" not in read(path.parent)
        assert not list(path.parent.rglob("pilot*.py"))
    human.run(f, "start")
    fake(monkeypatch, f, "assistant")
    human.run(f, "event", "cut")
    human.run(f, "event", "useful")
    human.run(f, "event", "transfers")
    human.run(f, "abandon")
    d = read(f)
    assert human.used(d) == 12 and d["transfers"] == 1 and d["recovery_tokens"] == 0
    assert d["accepted"] is False and "calibration" not in str(d)
    assert human.used({"usage": [{}]}) is None


def test_c1_contract(block, monkeypatch):
    f = block / "ordinary/C"
    human.run(f, "start")
    dev = f / "dev"
    # A calibration specimen that passes public examples but fails independent evaluation.
    (dev / "money.py").write_text("def rounded(text): return '0.00' if text=='0' else '1.24'\n")
    pilot.git(dev, "commit", "-qam", "calibration")
    human.run(f, "deliver")
    with pytest.raises(ValueError, match="reviewer"):
        human.run(f, "approve", "absent")
    fake(monkeypatch, f, "reviewer")
    human.run(f, "approve", "visible checks only")
    d = read(f)
    human.check_chain(f, d)
    assert d["reviews"][0]["receipt"]["reason"] == "visible checks only"
    assert json.loads(d["evidence"]["context"]["criteria"]) == human.CRITERIA
    human.run(f, "finish")
    assert read(f)["quality"] is False
    with pytest.raises(ValueError, match="quality"):
        human.run(f, "accept", "invalid")
    human.run(f, "decline", "independent check failed")
    assert read(f)["accepted"] is False


def test_human_decision_separate(block, monkeypatch):
    f = block / "ordinary/A"
    human.run(f, "start")
    fake(monkeypatch, f, "assistant")
    dev = f / "dev"
    (dev / "money.py").write_text("# control\n" + pilot.START)
    pilot.git(dev, "commit", "-qam", "control")
    human.run(f, "deliver")
    human.run(f, "approve", "test decision")
    # Isolate decision recording from the independently tested quality gate.
    monkeypatch.setattr(pilot, "evaluate", lambda *_: dict(quality=True))
    human.run(f, "finish")
    assert read(f)["accepted"] is None
    (dev / "money.py").write_text("# changed\n")
    with pytest.raises(ValueError, match="changed"):
        human.run(f, "accept", "stale")
    (dev / "money.py").write_text("# control\n" + pilot.START)
    human.run(f, "accept", "control only")
    assert read(f)["human"]["sha"] == read(f)["deliveries"][0]
    with pytest.raises(ValueError, match="open run"):
        human.run(f, "decline", "late")
