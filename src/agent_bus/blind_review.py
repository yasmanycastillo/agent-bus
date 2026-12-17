"""One private, advisory experiment. No assignment, verdict application or publication."""

from __future__ import annotations

import json
import os
from pathlib import Path
import secrets
import time
from uuid import uuid4

from agent_bus import pilot, pilot_fixture, procedures, subscription, ticket, ticket_runtime as rt
from agent_bus.ticket_runtime import Data, require

ROOT = Path.home() / "agent-bus-08"
LIVE = ROOT / "private" / "live"
PACKAGE = ROOT / "paquete"


def write(path: Path, value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, indent=2).encode()
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    return procedures.digest(raw)


def digest(path: Path) -> str:
    return procedures.digest(path.read_bytes())


def prepare() -> None:
    ref = json.loads((PACKAGE / "referencia.json").read_text())
    require(ref["checks"] == pilot_fixture.fingerprints("compras"), "Controles distintos")
    scores = json.loads((PACKAGE / "v1.json").read_text())
    labels = ["candidato", "precisión"]
    require(all(scores[k]["status"] == "passed" for k in labels), "Calibración fallida")
    secrets.SystemRandom().shuffle(labels)
    mapping = {uuid4().hex: label for label in labels}
    commitment = write(ROOT / "clave.json", mapping)
    d = dict(
        text=ref["text"],
        base=ref["base"],
        files=["importador.py"],
        tests=["test_importador.py"],
        rules=[],
    )
    pack = procedures.packet(d, "bob", 4000)
    versions = {
        e["name"]: e["version"] for e in procedures.catalogue() if e["name"] in pack["steps"]
    }
    template = (
        (PACKAGE / "plantilla.txt")
        .read_text()
        .replace("[INSERTAR TEXTO LITERAL DEL CONTRATO]", ref["text"])
    )
    base = ticket.prompt_files(PACKAGE / "base", d)
    code = ticket.prompt_files(PACKAGE / "candidato", d)["importador.py"]
    require(code.count('format(total, "f")') == 1, "Fuente distinta")
    prompts = {}
    for ident, label in mapping.items():
        sample = (
            code
            if label == "candidato"
            else code.replace('format(total, "f")', 'format(total, ".2f")')
        )
        message = (
            template
            + "\nIdentificador "
            + ident
            + "\n\nBase común · importador.py\n"
            + base["importador.py"]
            + "\nPrueba visible · test_importador.py\n"
            + base["test_importador.py"]
            + "\nEntrega · importador.py\n"
            + sample
        )
        path = PACKAGE / (ident + ".txt")
        with path.open("x") as stream:
            stream.write(message)
        prompts[ident] = digest(path)
    frozen = dict(
        at=time.time(),
        commitment=commitment,
        prompts=prompts,
        versions=versions,
        model=rt.MODEL,
        tools=[],
        turns=1,
        retries=0,
        max_output=4000,
        seconds=1800,
        timeout=420,
        files={p.name: digest(p) for p in PACKAGE.iterdir() if p.is_file()},
    )
    write(PACKAGE / "freeze.json", frozen)


def validate(raw: str) -> bool:
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        return False
    return (
        isinstance(data, dict)
        and data.get("verdict") in ("approve", "changes_requested", "inconclusive")
        and isinstance(data.get("summary"), str)
        and isinstance(data.get("findings"), list)
        and all(
            isinstance(item, dict)
            and {"criterion", "location", "cause", "input", "expected", "predicted", "blocking"}
            <= item.keys()
            and type(item["blocking"]) is bool
            for item in data["findings"]
        )
    )


def pending(folder: Path, d: Data, messages: dict[str, str]) -> list[str]:
    require(len(messages) == 2, "Se requieren dos muestras")
    ids = list(messages)
    if not d["calls"] and not d.get("after_login"):
        return ids
    require(d.get("after_login") and len(d["calls"]) == 1, "Ensayo iniciado. No repetir.")
    first = d["calls"][0]
    record = json.loads((folder / (ids[0] + ".json")).read_text())
    require(
        first == record["call"]
        and first["id"] == ids[0]
        and first["phase"] == "recibida"
        and first["error"]
        and first["usage"]["tokens"] == 0
        and first["prompt"] == procedures.digest(messages[ids[0]].encode())
        and first["answer"] == procedures.digest(record["response"].encode())
        and record["response"].startswith("Failed to authenticate: OAuth token revoked.")
        and (folder / (ids[0] + ".sent")).exists()
        and not (folder / (ids[1] + ".sent")).exists(),
        "Sin muestra recuperable",
    )
    return ids[1:]


def dispatch_pair(folder: Path, d: Data, messages: dict[str, str]) -> None:
    for ident in pending(folder, d, messages):
        prompt = messages[ident]
        subscription.verify(d["pilot"])
        remaining = int(d["started"] + 1800 - time.time())
        require(0 < remaining <= 1800, "Plazo agotado")
        call: Data = dict(
            id=ident,
            started=time.time(),
            phase="incierta",
            prompt=procedures.digest(prompt.encode()),
        )
        write(folder / (ident + ".sent"), call)
        d["calls"].append(call)
        ticket.save(folder, d)
        reply = subscription.invoke(d, "bob", prompt, min(420, remaining), folder)
        raw = reply.get("result", "")
        require(isinstance(raw, str), "Respuesta no textual")
        usage = rt.usage(reply)
        call.update(
            phase="recibida",
            seconds=time.time() - call["started"],
            usage=usage,
            answer=procedures.digest(raw.encode()),
            valid=validate(raw),
            error=bool(reply.get("is_error")),
        )
        write(folder / (ident + ".json"), dict(call=call, response=raw))
        ticket.save(folder, d)
        require(
            not call["error"]
            and usage["turns"] == 1
            and usage["models"] == [rt.MODEL]
            and usage["output_tokens"] <= 4000,
            "Cliente, límite o modelo no conciliado",
        )
    write(folder / "closed.json", dict(at=time.time(), calls=d["calls"]))
    d["state"] = "cerrado"


def supervise(folder: Path, d: Data) -> None:
    from agent_bus.cli.tickets import acquire

    require(
        folder == LIVE
        and not folder.is_symlink()
        and d["pilot"]["client"] == "claude"
        and not d["pilot"]["demo"],
        "Ruta de ensayo inválida",
    )
    with (pilot.home() / "lock").open("a") as lock:
        require(acquire(lock.fileno()), "Piloto ocupado")
        frozen = PACKAGE / "freeze.json"
        require(digest(frozen) == d["freeze"], "Mandato cambiado")
        plan = json.loads(frozen.read_text())
        require(
            plan["model"] == rt.MODEL == "claude-opus-5-5"
            and digest(ROOT / "clave.json") == plan["commitment"]
            and all(digest(PACKAGE / k) == v for k, v in plan["files"].items()),
            "Evidencia distinta",
        )
        require(0 <= time.time() - d["pilot"]["account"]["at"] <= 300, "Acreditación vencida")
        messages = {k: (PACKAGE / (k + ".txt")).read_text() for k in plan["prompts"]}
        require(
            all(procedures.digest(v.encode()) == plan["prompts"][k] for k, v in messages.items()),
            "Mensaje distinto",
        )
        dispatch_pair(folder, d, messages)


def launch(capture: Path) -> None:
    from agent_bus.cli.tickets import acquire, start

    LIVE.parent.mkdir(mode=0o700, exist_ok=True)
    with (LIVE.parent / "lock").open("a") as lock:
        require(
            acquire(lock.fileno()) and not LIVE.exists(),
            "No repetir. Consulta el expediente privado.",
        )
        account = subscription.access("claude", False, capture=capture)
        original = ticket.load(pilot.home() / "ed3acade8d944e598c99b104c8077940")
        require(
            account["account"] == original["pilot"]["account"]["account"], "Organización distinta"
        )
        LIVE.mkdir(mode=0o700)
        owner = uuid4().hex
        (LIVE / "owner").write_text(owner)
        d = dict(
            blind08=True,
            repo=str(LIVE / "consultivo"),
            owner=owner,
            state="iniciando",
            calls=[],
            freeze=digest(PACKAGE / "freeze.json"),
            pilot=dict(client="claude", demo=False, account=account, id="live"),
        )
        start(LIVE, d, lock.fileno())


def resume_pending(capture: Path) -> None:
    from agent_bus.cli.tickets import acquire, start

    with (LIVE.parent / "lock").open("a") as lock:
        require(acquire(lock.fileno()), "Supervisor activo")
        d = ticket.load(LIVE)
        require(
            d["state"] == "inconcluso"
            and not d.get("after_login")
            and len(d["calls"]) == 1
            and 0 <= time.time() - d["started"] < 1800,
            "Sin continuación autorizada",
        )
        account = subscription.access("claude", False, capture=capture)
        require(account["account"] == d["pilot"]["account"]["account"], "Organización distinta")
        write(LIVE / "before-login.json", d)
        d["pilot"]["account"] = account
        d.update(state="iniciando", after_login=True)
        d.pop("ended", None)
        d.pop("reason", None)
        start(LIVE, d, lock.fileno())


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--pending-after-login", type=Path)
    group.add_argument("--prepare", action="store_true")
    group.add_argument("--authorize-pair", type=Path)
    args = parser.parse_args()
    if args.pending_after_login:
        resume_pending(args.pending_after_login)
    elif args.prepare:
        prepare()
    elif args.authorize_pair:
        launch(args.authorize_pair)
    else:
        print("Sin inferencia. Consulta el paquete de reproducción.")
