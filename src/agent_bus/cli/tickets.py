"""One current ticket per Git checkout, with private, durable history."""

from __future__ import annotations

import asyncio
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

import click

from agent_bus import ticket as jobs
from agent_bus import ticket_runtime as runtime
from agent_bus.ticket_runtime import BUDGET, LIMIT, MODEL, Data, require


def location() -> tuple[Path, Path]:
    repo = Path(jobs.git(Path.cwd(), "rev-parse", "--show-toplevel"))
    key = hashlib.sha256(os.fsencode(repo)).hexdigest()
    return repo, Path.home() / ".local/share/agent-bus/tickets" / key


def latest(home: Path) -> Path | None:
    marker = home / "current"
    if marker.exists():
        return home / marker.read_text()
    return None


def acquire(fd: int) -> bool:
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


def launch(home: Path, d: Data) -> None:
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (home / "lock").open("a") as lock:
        require(acquire(lock.fileno()), "Ya hay un encargo activo. Consulta agent-bus ticket.")
        old = latest(home)
        require(
            not old or jobs.load(old)["state"] in ("aceptado", "rechazado"),
            "Hay un ticket pendiente. Consulta agent-bus ticket antes de iniciar otro.",
        )
        jobs.source_ok(d)
        folder = home / uuid4().hex
        folder.mkdir(mode=0o700)
        d["started"] = time.time()
        jobs.save(folder, d)
        (home / "next").write_text(folder.name)
        (home / "next").replace(home / "current")
        env = {
            k: os.environ[k]
            for k in (
                "HOME",
                "PATH",
                "DBUS_SESSION_BUS_ADDRESS",
                "XDG_RUNTIME_DIR",
                "XDG_CONFIG_HOME",
                "DISPLAY",
                "WAYLAND_DISPLAY",
                "LANG",
            )
            if k in os.environ
        }
        subprocess.Popen(
            [sys.executable, "-I", "-B", "-m", "agent_bus.ticket", str(folder)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=folder,
            start_new_session=True,
            pass_fds=(lock.fileno(),),
            env=env,
            umask=0o077,
        )


def show(d: Data) -> None:
    elapsed = d.get("ended", time.time()) - d["started"]
    click.echo(f"{d['state']} · {d['phase'] if 'phase' in d else 'Inicio'} · {elapsed:.0f} s")
    click.echo(d["text"])
    if d.get("verification"):
        click.echo(
            "Verificación registrada · "
            + d["verification"]["result"]["status"]
            + ". La aceptación vuelve a comprobar su vigencia."
        )
    if "error" in d:
        click.echo(d["error"])
    if d.get("uncertain"):
        click.echo("Consumo pendiente de confirmar.")
    costs = [r["usd"] for r in d["reports"]]
    cost = f" · estimación del cliente USD {sum(costs):.4f}" if costs and None not in costs else ""
    click.echo(f"Tokens confirmados {d['spent']:,} de {BUDGET:,}{cost}")
    if d.get("changed"):
        click.echo("Archivos · " + ", ".join(d["changed"]))
    for r in d["reports"]:
        label = "Productor" if r["actor"] == "dev" else "Revisor"
        click.echo(f"{label} · Claude · ronda {r['round']} · {r['tokens']} tokens")
        for key, name in (
            ("cause", "Causa"),
            ("solution", "Solución"),
            ("verdict", "Dictamen"),
            ("reason", "Motivos"),
            ("risks", "Riesgos"),
        ):
            if key in r:
                click.echo(name + " · " + r[key])
    result = d.get("verification", {}).get("result", {})
    for suite, label in (
        (d.get("preview"), "Entrega"),
        (result.get("suite"), "Final"),
        (result.get("original"), "Pruebas originales"),
    ):
        if suite:
            click.echo(label + " · " + " ".join(suite["command"]) + " · " + suite["summary"])
    if d["state"] == "pendiente de decisión":
        click.echo(
            "Consulta agent-bus ticket cambios. Decide con agent-bus ticket aceptar o agent-bus ticket rechazar."
        )
    if d["state"] == "bloqueado":
        click.echo(
            "Sin reintento automático. Revisa el detalle y el consumo antes de cerrar con rechazar."
        )


@click.command()
@click.argument("problema")
@click.option("--archivo", multiple=True, help="Archivo Python editable, relativo a la raíz.")
@click.option("--prueba", multiple=True, help="Prueba pytest del proyecto, relativa a la raíz.")
@click.option("--plan", is_flag=True, help="Solo muestra el alcance. Sin agentes ni consumo.")
@click.option(
    "--autorizar", is_flag=True, help="Autoriza el envío y gasto sin pregunta interactiva."
)
def resolver(
    problema: str, archivo: tuple[str, ...], prueba: tuple[str, ...], plan: bool, autorizar: bool
) -> None:
    """Delega un ticket de Python en este repositorio, sin publicar."""
    try:
        repo, home = location()
        d = jobs.plan(repo, problema, archivo, prueba)
        click.echo(f"{repo} · {d['branch']} · {d['text']}")
        click.echo(
            "Se enviarán a Anthropic el ticket, estos archivos, los cambios y resultados de pruebas."
        )
        click.echo("Modificar · " + ", ".join(d["files"]))
        click.echo("Ejecutar y permitir añadir pruebas · " + ", ".join(d["tests"]))
        click.echo("Instrucciones · " + (", ".join(d["rules"]) or "ninguna detectada"))
        click.echo(
            "Configuración detectada · " + (", ".join(d["config"]) or "pytest predeterminado")
        )
        click.echo(
            f"Claude ({MODEL}) produce y revisa en sesiones separadas de la misma cuenta. "
            "Hasta dos entregas, pruebas en copia aislada sin red y decisión humana sin publicar."
        )
        click.echo(
            f"{BUDGET:,} tokens nominales, hasta cuatro invocaciones y {LIMIT // 60} min. "
            "Una llamada puede exceder el saldo y generar cargos."
        )
        if plan:
            return
        runtime.preflight()
        if not autorizar:
            click.confirm("¿Autorizas el envío y la ejecución?", default=False, abort=True)
        launch(home, d)
        click.echo("Delegado. Puedes cerrar la terminal. Al volver usa agent-bus ticket.")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise click.ClickException(jobs.failure(exc)) from exc


async def validate(folder: Path, d: Data) -> None:
    require((folder / "bus.db").is_file(), "Falta el registro de revisión.")
    async with jobs.channel(folder, d) as bus:
        await jobs.verify(bus, folder, d, False)


@click.command()
@click.argument(
    "accion",
    default="estado",
    type=click.Choice(["estado", "cambios", "detalle", "aceptar", "rechazar"]),
)
def ticket(accion: str) -> None:
    """Consulta o decide el último ticket del repositorio. Nunca publica."""
    try:
        repo, home = location()
        if not home.exists():
            raise ValueError("Aún no hay tickets en este repositorio.")
        with (home / "lock").open("a") as lock:
            free = acquire(lock.fileno())
            folder = latest(home)
            if folder is None:
                raise ValueError("No hay tickets en este repositorio.")
            d = jobs.load(folder)
            require(d["repo"] == str(repo), "El ticket pertenece a otro repositorio.")
            if free and d["state"] in ("iniciando", "en curso"):
                d.update(
                    state="bloqueado",
                    error="Supervisor interrumpido. Conciliar antes de reintentar.",
                    ended=time.time(),
                )
                jobs.save(folder, d)
                jobs.notify(folder, d)
            elif not free and time.time() - d["started"] > LIMIT:
                click.echo("Plazo superado. El supervisor sigue ocupado.")
            if accion == "cambios":
                click.echo(d.get("diff", "Todavía no hay una entrega."))
                return
            if accion == "detalle":
                click.echo(str(folder))
                click.echo(
                    json.dumps(
                        {k: v for k, v in d.items() if k != "diff"}, ensure_ascii=False, indent=2
                    )
                )
                click.echo(d.get("diff", ""))
                return
            if accion != "estado":
                require(free, "Hay una operación en curso.")
                require(
                    d["state"] in ("pendiente de decisión", "bloqueado"),
                    "No hay decisión pendiente.",
                )
                if accion == "aceptar":
                    require(d["state"] == "pendiente de decisión", "Faltan verificaciones.")
                    asyncio.run(validate(folder, d))
                d.update(
                    state="aceptado" if accion == "aceptar" else "rechazado",
                    decided=time.time(),
                    phase="Cerrado",
                )
                jobs.save(folder, d)
                click.echo("Decisión local registrada. No se ha publicado ningún cambio.")
            show(d)
    except Exception as exc:
        raise click.ClickException(jobs.failure(exc)) from exc
