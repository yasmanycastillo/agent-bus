"""Check isolated Max login and operator evidence before a live pilot."""

from __future__ import annotations

import hashlib
import inspect
import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

import click

from agent_bus import ticket_runtime as rt
from agent_bus.ticket_runtime import Data, require


def access(
    client: str, demo: bool, *, capture: Path | None = None, prior: Data | None = None
) -> Data:
    require(client in ("claude", "codex", "agy"), "Proveedor no admitido.")
    if demo:
        return dict(client=client, account="synthetic", version="double-1", included=True)
    require(
        not any(
            os.getenv(k)
            for k in (
                "ANTHROPIC_API_KEY",
                "ANTHROPIC_AUTH_TOKEN",
                "ANTHROPIC_BASE_URL",
                "CLAUDE_CODE_OAUTH_TOKEN",
                "CLAUDE_CODE_USE_BEDROCK",
                "CLAUDE_CODE_USE_VERTEX",
                "OPENAI_API_KEY",
                "GEMINI_API_KEY",
            )
        ),
        "Retira las credenciales alternativas del proceso.",
    )
    require(shutil.which(client), "Falta el cliente seleccionado.")
    if client != "claude":
        raise ValueError(f"{client}: modalidad de cobro y aislamiento desatendido no acreditados.")
    result = subprocess.run(
        rt.claude_box() + ["/cli", "auth", "status", "--json"],
        env={"PATH": os.defpath},
        capture_output=True,
        timeout=15,
    )
    require(result.returncode == 0, "Sesión no disponible.")
    info = json.loads(result.stdout)
    org = info.get("storedLoginOrganizationUuid")
    require(
        info.get("loggedIn") is True
        and info.get("authMethod") == "claude.ai"
        and info.get("apiProvider") == "firstParty"
        and info.get("subscriptionType") == "max"
        and isinstance(org, str)
        and org.strip(),
        "Autenticación o suscripción no acreditada.",
    )
    # The sandbox exposes the login organization, not the web billing switch.
    account = hashlib.sha256(org.encode()).hexdigest()
    if prior is not None:
        require(
            prior.get("account") == account
            and prior.get("source") == "operator-web"
            and prior.get("credits") == "disabled"
            and prior.get("png_sha256")
            and 0 <= time.time() - prior["at"] <= rt.LIMIT,
            "Cuenta distinta o comprobación de créditos vencida.",
        )
        return prior
    click.echo(f"Claude Max · claude.ai · organización {account[:10]} · cuota desconocida")
    if capture is None:
        raise ValueError(
            "Falta verificar créditos en claude.ai/settings/usage. Usa --acreditar con una captura PNG reciente y recortada."
        )
    with os.fdopen(os.open(capture, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as file:
        meta = os.fstat(file.fileno())
        require(
            stat.S_ISREG(meta.st_mode)
            and meta.st_uid == os.getuid()
            and 0 <= time.time() - meta.st_mtime <= 300
            and 45 < meta.st_size <= 5000000,
            "Usa una captura propia de los últimos cinco minutos, hasta 5 MB.",
        )
        image = file.read(5000001)
    require(
        len(image) == meta.st_size
        and image.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
        and image.endswith(b"IEND\xaeB`\x82"),
        "Se requiere una captura PNG.",
    )
    require(
        sys.stdin.isatty()
        and click.confirm(
            "¿Verificaste en la misma cuenta Max que la captura muestra Créditos de uso DESACTIVADOS y mantendrás ese ajuste durante el piloto?",
            default=False,
        ),
        "Sin confirmación presencial. Sin despacho.",
    )
    require(0 <= time.time() - meta.st_mtime <= 300, "Captura vencida.")
    return dict(
        client=client,
        account=account,
        credits="disabled",
        source="operator-web",
        png_sha256=hashlib.sha256(image).hexdigest(),
        at=time.time(),
    )


def verify(policy: Data) -> None:
    require(
        access(policy["client"], policy["demo"], prior=policy["account"]) == policy["account"],
        "Cuenta o acceso distinto.",
    )


def invoke(d: Data, role: str, prompt: str, timeout: int, folder: Path) -> Data:
    policy = d["pilot"]

    if not policy["demo"]:
        verify(policy)
        timeout = min(timeout, int(d["started"] + rt.LIMIT - time.time()))
        require(timeout > 0, "Plazo agotado.")
        return rt.invoke(prompt, timeout, output_limit=4000)
    scenario = policy["scenario"]
    program = inspect.getsource(double) + "\ndouble()"
    record = dict(
        role=role,
        op=d["calls"][-1]["id"],
        prompt=prompt,
        scenario=scenario,
        model=d["model"],
        name=policy["name"],
        round=d["attempt"],
    )
    with (folder / "processes.jsonl").open("a") as audit:
        run = subprocess.run(
            rt.box()
            + [
                "--ro-bind",
                sys.base_prefix,
                "/py",
                "--setenv",
                "LD_LIBRARY_PATH",
                "/py/lib",
                "/py/bin/python3",
                "-I",
                "-S",
                "-B",
                "-c",
                program,
                "agent-bus-double:" + role,
            ],
            input=json.dumps(record),
            text=True,
            stdout=subprocess.PIPE,
            stderr=audit,
            env={"PATH": os.defpath},
            timeout=timeout,
            check=True,
        )
    if scenario == "lost":
        raise TimeoutError
    parsed: Data = json.loads(run.stdout)
    return parsed


def double() -> None:
    import hashlib
    import json
    import os
    import sys
    import time
    from uuid import uuid4

    d = json.load(sys.stdin)
    role = d["role"]
    scenario = d["scenario"]
    policy = d
    prompt = d["prompt"]
    print(
        json.dumps(
            dict(
                session=uuid4().hex,
                pid=os.getpid(),
                role=role,
                op=d["op"],
                hash=hashlib.sha256(prompt.encode()).hexdigest(),
                time=time.time(),
            )
        ),
        file=sys.stderr,
        flush=True,
    )
    time.sleep(2 if scenario == "slow" else 0.08)
    _, raw = prompt.split("\n", 1)
    data = json.loads(raw)
    current = data["files"]["importador.py"]
    if role == "dev":
        candidate = (
            "def agrupar(lineas):\n    return list(dict.fromkeys(lineas))\n"
            if policy["name"] == "orden"
            else "from decimal import Decimal\n\ndef agrupar(lineas):\n    sums = {}\n    for a,b,n in lineas:\n        sums[a,b] = sums.get((a,b),Decimal(0)) + Decimal(n)\n    return [(a,b,format(n.normalize(),'f')) for (a,b),n in sums.items()]\n"
        )
        if scenario == "bad" or (scenario == "repair" and d["round"] == 1):
            candidate = "def agrupar(lineas):\n    return []\n"
        if scenario == "unchanged":
            candidate = current
        if d["round"] > 1 and scenario in ("reject", "always-reject"):
            candidate += "\n# revised\n"
        answer = dict(
            cause="duplicados",
            solution="Agrupación estable",
            risks="control local",
            edits=[
                dict(
                    path={"outside": "../x", "tests": "test_importador.py"}.get(
                        scenario, "importador.py"
                    ),
                    old=current,
                    new=candidate,
                )
            ],
        )
    else:
        reject = scenario == "always-reject" or (scenario == "reject" and d["round"] == 1)
        answer = dict(
            verdict="changes_requested" if reject else "approve",
            reason="Revisar precisión" if reject else "Criterios revisados",
            risks="doble",
        )
    reply = dict(
        result=json.dumps(answer) if scenario != "malformed" else "{",
        modelUsage={d["model"]: {}},
        num_turns=1,
        usage=dict(
            input_tokens=10,
            output_tokens=20,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
        ),
    )
    print(json.dumps(reply))
