"""No test here uses an external provider or an enterprise checkout."""

import json
import time

import pytest

from agent_bus import correction as c, ticket as jobs, ticket_runtime as rt
from agent_bus.cli import tickets
from agent_bus.cli.main import app
from click.testing import CliRunner


def reply(text, cap, timeout):
    assert 0 < timeout <= 1800
    assert text and cap in (30000, 25000)
    return dict(
        modelUsage={rt.MODEL: {}},
        num_turns=1,
        usage=dict(
            input_tokens=10,
            output_tokens=20,
            cache_creation_input_tokens=4,
            cache_read_input_tokens=6,
        ),
    )


def plan():
    return dict(
        remaining=65009,
        caps=dict(dev=30000, bob=25000),
        started=time.time(),
        usage={},
        uncertain=False,
        next="dev",
    )


def test_budget():
    d = plan()
    states = []

    def save():
        states.append(d["uncertain"])

    c.bounded_call(d, "dev", "input", reply, save)
    assert states == [True, False] and d["remaining"] == 64969
    with pytest.raises(ValueError, match="repetida"):
        c.bounded_call(d, "dev", "again", reply, save)
    d["next"] = "bob"
    c.bounded_call(d, "bob", "review", reply, save)
    assert d["remaining"] == 64929 and d["next"] == "done"
    for change in (dict(remaining=54999), dict(uncertain=True), dict(started=0)):
        with pytest.raises(ValueError):
            c.bounded_call(dict(plan(), **change), "dev", "x", lambda *_: pytest.fail("sent"), save)
    with pytest.raises(ValueError, match="estricto"):
        c.bounded_call(plan(), "dev", "x", None, save)
    d = plan()

    def interrupted(*_):
        raise TimeoutError

    with pytest.raises(TimeoutError):
        c.bounded_call(d, "dev", "x", interrupted, save)
    assert d["uncertain"]


def test_correction_transport(tmp_path, monkeypatch):
    root = tmp_path / "review-1"
    root.mkdir()
    (root / "calc.py").write_text("x = 2")
    monkeypatch.setattr(jobs, "git", lambda _, cmd, *args: "b" * 40 if cmd == "rev-parse" else "")
    request = dict(
        contract="Recepción, factura, QWeb, pivot y formulario",
        dev="probar transición",
        bob="criterio exacto",
        counterexample="cambio tras emisión",
    )
    hold = dict(plan(), source="b" * 40, request=request, operation="demo")
    d = dict(
        hold=hold,
        base="a" * 40,
        changed=["calc.py"],
        preview={"summary": "ok"},
        files=["calc.py"],
        rules=[],
        tests=[],
        odoo=dict(module="demo", version="18.0", depends=[], budget=120000),
        text="SUSTITUIR MARCADOR",
        reports=[dict(solution="secreto")],
    )
    report = c.rehearsal(tmp_path, d)
    assert report["reserve_ok"] and report["margin"] == 10009
    assert not report["strict_token_cap"]
    packets = c.messages(
        tmp_path, d, dict(sha="c" * 40, diff="-x = 2\n+x = 3", preview={"status": "passed"})
    )

    def capture(prompt, cap, timeout):
        obj = json.loads(prompt.split("\n", 1)[1])
        assert "secreto" not in prompt and "SUSTITUIR MARCADOR" not in prompt
        assert (
            "Comprueba por separado generación" in prompt
            and "Comprueba qué hace cada auxiliar" in prompt
        )
        assert (
            obj["files"]["calc.py"] == "x = 2"
            and obj["procedures"]["context"]["base"] == hold["source"]
        )
        if "diff" in obj:
            assert obj["candidate"] == "c" * 40 and "+x = 3" in obj["diff"]
            assert "criterio exacto" in prompt and "probar transición" not in prompt
        return reply(prompt, cap, timeout)

    c.bounded_call(hold, "dev", packets["dev"], capture, lambda: None)
    hold["next"] = "bob"
    c.bounded_call(
        hold,
        "bob",
        c.messages(tmp_path, d, dict(sha="c" * 40, diff="+x = 3", preview={"status": "passed"}))[
            "bob"
        ],
        capture,
        lambda: None,
    )


def test_hold_preserves_history_and_blocks_acceptance(tmp_path, monkeypatch):
    home = tmp_path / "home"
    folder = home / "one"
    folder.mkdir(parents=True)
    (home / "current").write_text("one")
    monkeypatch.setattr(tickets, "location", lambda: (tmp_path, home))
    monkeypatch.setattr(c, "reconcile", lambda *_: None)
    monkeypatch.setattr(c, "balance", lambda _: 65009)
    d = dict(
        sha="b" * 40,
        repo=str(tmp_path),
        state="pendiente de decisión",
        started=5,
        resolution="old",
        verification={"result": {"status": "passed"}},
    )
    jobs.save(folder, d)
    request = dict(
        sha=d["sha"],
        contract="contract",
        dev="fix",
        bob="test",
        limit=65009,
        counterexample="pending",
    )
    first = c.prepare(folder, d, request)
    assert c.prepare(folder, jobs.load(folder), request) == first
    assert json.loads((folder / "original-1.json").read_text())["state"] == "pendiente de decisión"
    assert jobs.load(folder)["state"] == "bloqueado"
    with pytest.raises(ValueError):
        c.prepare(folder, d, dict(request, limit=99999))
    result = CliRunner().invoke(app, ["ticket", "aceptar"])
    assert result.exit_code != 0 and "objeción" in result.output


def test_window_waits_for_cap_and_cannot_restart(tmp_path, monkeypatch):
    now = [5000.0]
    monkeypatch.setattr(c.time, "time", lambda: now[0])
    hold = dict(plan(), started=10, operation="op", request={})
    d = dict(hold=hold, started=10)
    monkeypatch.setattr(c, "prepare", lambda *_: hold)
    with pytest.raises(ValueError, match="distinta"):
        c.authorize_window(tmp_path, d, "other")
    window = c.authorize_window(tmp_path, d, "op")
    assert window["ceiling"] == 65009 and window["started"] is None
    now[0] += 2000
    with pytest.raises(ValueError, match="estricto"):
        c.bounded_call(hold, "dev", "x", None, lambda: None)
    assert window["started"] is None and hold["remaining"] == 65009
    c.bounded_call(hold, "dev", "x", reply, lambda: jobs.save(tmp_path, d))
    assert window["started"] == 7000 and hold["started"] == d["started"] == 10
    now[0] += 1801
    assert c.authorize_window(tmp_path, d, "op") == window
    hold["next"] = "bob"
    with pytest.raises(ValueError, match="agotado"):
        c.bounded_call(hold, "bob", "x", reply, lambda: None)
    assert hold["remaining"] == 64969 and jobs.load(tmp_path)["hold"]["window"]["started"] == 7000
    hold["remaining"] += 1
    with pytest.raises(ValueError, match="alterado"):
        c.seconds_left(hold)
