import time
import pytest
from agent_bus import returns, ticket_runtime as rt, procedures


def sample():
    return dict(
        return_run=dict(
            mode="target",
            operation="op",
            version=procedures.INDEX,
            limit=65009,
            prior_spent=0,
            targets=dict(dev=25000, bob=22000),
        ),
        hold=dict(
            operation="op",
            usage={},
            next="dev",
            remaining=65009,
            uncertain=False,
            request=dict(contract="recepción"),
            window=dict(
                operation="op", authorized_at=time.time(), started=None, seconds=1800, ceiling=65009
            ),
        ),
        reports=[],
        spent=0,
        model=rt.MODEL,
        base="abc",
        files=[],
        tests=[],
        text="recepción",
        odoo=dict(version="18.0", budget=65009),
    )


def test_target(tmp_path, monkeypatch):
    import json

    def send(d, role):
        packet = procedures.packet(dict(d, round=2, correction=True), role, d["hold"]["remaining"])
        prompt = "test\n" + json.dumps(dict(procedures=packet))
        return returns.call(tmp_path, d, role, prompt, prompt)

    def invoke(*a, **kw):
        return dict(
            modelUsage={rt.MODEL: {}},
            num_turns=1,
            usage=dict(
                input_tokens=1000,
                cache_read_input_tokens=2000,
                cache_creation_input_tokens=2000,
                output_tokens=23000 if kw["output_limit"] == 8000 else 34000,
            ),
        )

    monkeypatch.setattr(rt, "invoke", invoke)
    d = sample()
    send(d, "dev")
    assert d["reports"][0]["deviation"] == 3000 and d["spent"] == 28000
    with pytest.raises(ValueError):
        send(d, "dev")
    d["hold"]["next"] = "bob"
    send(d, "bob")
    assert d["spent"] == 67000 and d["return_run"]["overrun"] == 1991
    d = sample()
    d["return_run"]["limit"] = 30000
    with pytest.raises(ValueError, match="reserva"):
        send(d, "dev")
    assert d["hold"]["window"]["started"] is None
    d = sample()

    def crash(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr(rt, "invoke", crash)
    with pytest.raises(TimeoutError):
        send(d, "dev")
    with pytest.raises(ValueError, match="incierta"):
        send(d, "dev")
    assert d["uncertain"]


def test_replacement():
    source = "def test_a():\n    assert True\n\ndef test_b():\n    assert False\n"
    with pytest.raises(ValueError):
        returns.replace_test(source, "False", "True", "test_a")


def test_authorized_precondition_replacement():
    source = "class Demo:\n    def test_a(self):\n        po = self.create()\n        self.assertTrue(po)\n    def test_b(self):\n        self.assertTrue(1)\n"
    out = returns.replace_test(
        source,
        "po = self.create()",
        "po = self.draft()\n        self.assertFalse(po.linked)",
        "test_a",
    )
    assert "po.linked" in out and "def test_b" in out


def test_transport_is_limited(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(rt, "claude_box", lambda: ["isolated"])

    def capture(args, **options):
        assert args[-2:] == ["--max-turns", "1"] and options["timeout"] == 15
        assert options["env"]["CLAUDE_CODE_MAX_RETRIES"] == "0"
        assert options["env"]["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] == "8000"
        assert args[args.index("--tools") + 1] == ""
        return SimpleNamespace(stdout="{}", returncode=0)

    monkeypatch.setattr(rt.subprocess, "run", capture)
    assert rt.invoke("test", 15, output_limit=8000) == {}


def test_extension_once(tmp_path, monkeypatch):
    import json
    from agent_bus import ticket

    d = sample()
    d["odoo"]["budget"] = 120000
    d.update(state="bloqueado", spent=98024, sha="abc", resolution="resolved")
    d["hold"].update(round=2, next="done")
    req = dict(
        sha="abc",
        resolution="resolved",
        total=160000,
        limit=65000,
        contract="text",
        dev="dev",
        bob="bob",
        counterexample="case",
    )
    original = json.dumps(d)
    (tmp_path / "ticket.json").write_text(original)
    monkeypatch.setattr(returns, "verify_rejected", lambda folder, data: None)
    with pytest.raises(ValueError):
        returns.extend(tmp_path, d, dict(req, sha="other"))
    returns.extend(tmp_path, d, req)
    assert (tmp_path / "original-2.json").read_text() == original
    assert ticket.budget(d) == 160000 and d["hold"]["remaining"] == 61976
    assert d["hold"]["window"]["started"] is None and d["return_run"]["margin"] == 10976
    with pytest.raises(ValueError):
        returns.extend(tmp_path, d, req)


def test_reopen_does_not_recount_old_review():
    from agent_bus import learning

    d = sample()
    d.update(sha="old", revision="handoff", reports=[dict(sha="old", verdict="changes_requested")])
    learning.capture(d)
    d["hold"]["operation"] = "next"
    learning.capture(d)
    events = [e["event"] for e in d["observations"].values()]
    assert events.count("changes-requested") == 1 and events.count("reopened") == 2
