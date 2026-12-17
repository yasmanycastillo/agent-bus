import json
import time

import pytest

from agent_bus import blind_review as br


@pytest.mark.parametrize("scenario", ["invalid", "interrupted", "wrong-model", "valid"])
def test_no_repeat(tmp_path, monkeypatch, scenario):
    calls = []
    d = dict(
        started=time.time(), calls=[], repo=str(tmp_path / "source"), pilot=dict(id=tmp_path.name)
    )
    messages = {"a": "first", "b": "second"}

    def fake(state, role, prompt, timeout, folder):
        assert role == "bob" and 0 < timeout <= 420
        calls.append(prompt)
        assert len(br.ticket.load(folder)["calls"]) == len(calls)
        if scenario == "interrupted":
            raise TimeoutError
        return dict(
            result="invalid"
            if scenario == "invalid"
            else json.dumps(dict(verdict="approve", summary="ok", findings=[])),
            modelUsage={"other" if scenario == "wrong-model" else br.rt.MODEL: {}},
            num_turns=1,
            usage=dict(
                input_tokens=1,
                output_tokens=1,
                cache_creation_input_tokens=0,
                cache_read_input_tokens=0,
            ),
        )

    monkeypatch.setattr(br.subscription, "verify", lambda _: None)
    monkeypatch.setattr(br.subscription, "invoke", fake)
    if scenario in ("interrupted", "wrong-model"):
        with pytest.raises(TimeoutError if scenario == "interrupted" else ValueError):
            br.dispatch_pair(tmp_path, d, messages)
        assert calls == ["first"] and not (tmp_path / "closed.json").exists()
    else:
        br.dispatch_pair(tmp_path, d, messages)
        assert calls == ["first", "second"]
        assert all(c["valid"] == (scenario == "valid") for c in d["calls"])
        assert (tmp_path / "closed.json").exists()
    with pytest.raises(ValueError):
        br.dispatch_pair(tmp_path, br.ticket.load(tmp_path), messages)
    with pytest.raises(FileExistsError):
        br.dispatch_pair(tmp_path, dict(d, calls=[]), messages)
    assert len(calls) == len(d["calls"])


def test_only_unsent_after_login(tmp_path, monkeypatch):
    calls = []
    messages = {"a": "first", "b": "second"}
    d = dict(
        started=time.time(), calls=[], repo=str(tmp_path / "repo"), pilot=dict(id=tmp_path.name)
    )

    def fake(state, role, prompt, timeout, folder):
        calls.append(prompt)
        fail = prompt == "first"
        return dict(
            is_error=fail,
            result="Failed to authenticate: OAuth token revoked."
            if fail
            else '{"verdict":"approve","summary":"ok","findings":[]}',
            modelUsage={} if fail else {br.rt.MODEL: {}},
            num_turns=1,
            usage=dict(
                input_tokens=0,
                output_tokens=int(not fail),
                cache_creation_input_tokens=0,
                cache_read_input_tokens=0,
            ),
        )

    monkeypatch.setattr(br.subscription, "verify", lambda _: None)
    monkeypatch.setattr(br.subscription, "invoke", fake)
    with pytest.raises(ValueError):
        br.dispatch_pair(tmp_path, d, messages)
    d = br.ticket.load(tmp_path)
    d["after_login"] = True
    br.dispatch_pair(tmp_path, d, messages)
    with pytest.raises(ValueError):
        br.dispatch_pair(tmp_path, d, messages)
    assert calls == ["first", "second"]


def test_precision_checks_are_versioned(tmp_path):
    pf = br.pilot_fixture
    original = pf.fingerprints("compras")
    updated = pf.fingerprints("compras", version=2)
    assert (
        original["reserved"] == "1d7cb9c16ee731176b2175e5b6e1cd6189ea62ad79ea5011a7965a04dedf2913"
    )
    assert [k for k in original if original[k] != updated[k]] == ["reserved"]
    assert pf.fixture("compras", version=2)[-1][:4] == pf.fixture("compras")[-1]
    for invalid in [0, True, 3]:
        with pytest.raises(ValueError):
            pf.fingerprints("compras", version=invalid)
    with pytest.raises(ValueError):
        pf.fingerprints("orden", version=2)
    (tmp_path / "test_importador.py").write_text(pf.VISIBLE)
    broken = pf.CONTROL.replace("format(n, 'f')", "format(n, '.2f')")
    (tmp_path / "importador.py").write_text(broken)
    d = dict(tests=["test_importador.py"], pilot=dict(name="compras", checks=original))
    assert pf.check(tmp_path, d)["status"] == "passed"
    d["pilot"]["checks_version"] = 2
    with pytest.raises(ValueError, match="Verificador"):
        pf.check(tmp_path, d)
    d["pilot"]["checks"] = updated
    assert pf.check(tmp_path, d)["independent"]["failed"] == [4, 5]
    (tmp_path / "importador.py").write_text(pf.CONTROL)
    assert pf.check(tmp_path, d)["status"] == "passed"
