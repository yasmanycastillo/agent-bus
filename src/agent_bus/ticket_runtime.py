"""Bounded Claude turns and network-free Python checks for local tickets."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import sysconfig
from typing import Any

Data = dict[str, Any]
MODEL = "claude-opus-5-5"
BUDGET = 120_000
LIMIT = 1800


def require(ok: object, message: str) -> None:
    if not ok:
        raise ValueError(message)


def box(cwd: str = "/tmp") -> list[str]:
    require(shutil.which("bwrap"), "Se necesita bubblewrap en Linux.")
    return [
        "bwrap",
        "--unshare-all",
        "--new-session",
        "--die-with-parent",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/bin",
        "/bin",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib64",
        "/lib64",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",
        "--setenv",
        "HOME",
        "/tmp",
        "--chdir",
        cwd,
    ]


def claude_box() -> list[str]:
    cli = shutil.which("claude")
    credentials = Path.home() / ".claude/.credentials.json"
    require(
        cli and credentials.is_file(), "Instala Claude Code e inicia sesión con claude auth login."
    )
    # The client sees no checkout or user settings. No tools, hooks or interactive shell.
    return box() + [
        "--ro-bind",
        os.path.realpath(str(cli)),
        "/cli",
        "--ro-bind",
        str(credentials),
        "/tmp/.claude/.credentials.json",
    ]


def preflight() -> None:
    require(
        (Path(sysconfig.get_path("purelib")) / "pytest").is_dir(),
        "Instala Agent Bus con el extra dev para disponer de pytest.",
    )
    result = subprocess.run(
        claude_box() + ["/cli", "auth", "status", "--json"],
        capture_output=True,
        env={"PATH": os.defpath},
        timeout=15,
    )
    require(result.returncode == 0, "Revisa bubblewrap y la sesión local de Claude Code.")
    info = json.loads(result.stdout)
    require(
        info.get("loggedIn") and info.get("apiProvider") == "firstParty",
        "Se requiere una sesión local de Claude Code con Anthropic.",
    )


def invoke(prompt: str, timeout: int, *, output_limit: int | None = None) -> Data:
    args = claude_box() + ["--share-net"]
    for name in ("resolv.conf", "hosts", "nsswitch.conf", "ssl"):
        args.extend(["--ro-bind", "/etc/" + name, "/etc/" + name])
    args.extend(
        [
            "/cli",
            "-p",
            "--model",
            MODEL,
            "--tools",
            "",
            "--output-format",
            "json",
            "--no-session-persistence",
            "--no-chrome",
            "--strict-mcp-config",
            "--disable-slash-commands",
            "--setting-sources",
            "user",
        ]
    )
    env = {"PATH": os.defpath}
    if output_limit is not None:
        args.extend(["--max-turns", "1"])
        env.update(
            CLAUDE_CODE_MAX_OUTPUT_TOKENS=str(output_limit),
            CLAUDE_CODE_MAX_RETRIES="0",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            CLAUDE_CODE_EFFORT_LEVEL="low",
        )
    result = subprocess.run(
        args,
        input=prompt,
        text=True,
        capture_output=True,
        timeout=timeout,
        env=env,
    )
    require(result.stdout.strip(), "Claude no devolvió telemetría. Verifica sesión y cuota.")
    response: Data = json.loads(result.stdout)
    if result.returncode:
        response["is_error"] = True
    return response


def usage(reply: Data) -> Data:
    counts = {
        k: reply["usage"][k]
        for k in (
            "input_tokens",
            "output_tokens",
            "cache_creation_input_tokens",
            "cache_read_input_tokens",
        )
    }
    require(all(type(n) is int and n >= 0 for n in counts.values()), "Telemetría incompleta")
    return dict(
        **counts,
        tokens=sum(counts.values()),
        usd=reply.get("total_cost_usd"),
        models=list(reply.get("modelUsage", {})),
        turns=reply.get("num_turns"),
    )


def suite(root: Path, tests: list[str], lint: list[str] | None = None) -> Data:
    # -S avoids editable-install hooks that could import the original checkout.
    deps = sysconfig.get_path("purelib")
    script = (
        "import sys; sys.path[:0]=['/work/src','/work','/deps']; "
        "import pytest; sys.exit(pytest.main(sys.argv[1:]))"
    )
    args = ["-q", "--color=no", "-p", "no:cacheprovider", "--disable-warnings", *tests]
    command = box("/work") + [
        "--ro-bind",
        sys.base_prefix,
        "/py",
        "--ro-bind",
        deps,
        "/deps",
        "--ro-bind",
        str(root),
        "/work",
        "--setenv",
        "LD_LIBRARY_PATH",
        "/py/lib",
        "/py/bin/python3",
        "-I",
        "-B",
        "-S",
        "-c",
        script,
        *args,
    ]
    result = subprocess.run(
        command,
        capture_output=True,
        timeout=90,
        env={"PATH": os.defpath, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
    )
    output = result.stdout.decode(errors="replace")
    summary = output.strip().splitlines()[-1:] or [""]
    count = re.search(r"(\d+) passed", summary[0])
    passed = int(count[1]) if count else 0
    ok = (
        result.returncode == 0
        and passed
        and not re.search(r"skipped|xfailed|xpassed|deselected", summary[0])
    )
    report: Data = dict(
        status="passed" if ok else "insufficient",
        exit=result.returncode,
        tests=passed,
        command=["pytest", *args],
        summary=summary[0][:250],
        digest=hashlib.sha256(result.stdout + result.stderr).hexdigest(),
        failures=[
            line[:300] for line in output.splitlines() if line.startswith(("FAILED ", "ERROR "))
        ][:6],
    )

    return with_lint(root, report, lint)


def with_lint(root: Path, report: Data, lint: list[str] | None) -> Data:
    if lint:
        binary = Path(sys.executable).parent / "ruff"
        args = ["check", "--no-cache", "--output-format=concise", "--", *lint]
        check = subprocess.run(
            box("/work")
            + [
                "--ro-bind",
                str(binary),
                "/ruff",
                "--ro-bind",
                str(root),
                "/work",
                "/ruff",
                *args,
            ],
            capture_output=True,
            timeout=30,
            env={"PATH": os.defpath},
        )
        report["ruff"] = dict(
            command=["ruff", *args],
            exit=check.returncode,
            summary=(check.stdout + check.stderr).decode(errors="replace")[:1000],
        )
        if check.returncode:
            report["status"] = "insufficient"
    return report
