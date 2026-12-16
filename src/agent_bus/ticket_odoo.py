"""Local Odoo 18 inventory pilot. Only the operator selects this profile."""

import hashlib
import os
from pathlib import Path
import pwd
import re
import subprocess
import tempfile

from agent_bus.ticket_runtime import Data, require

BRIEF = (
    "Resuelve nombres en la importación de inventario aplicando la misma _normalize_loose al Excel y a todos los "
    "productos activos visibles. No pierdas coincidencias por prefiltrar. Respeta permisos, empresa e idioma. "
    "Incluye apóstrofos, comillas mezcladas, Unicode y comodines literales. Si código y nombre únicos discrepan, "
    "bloquea y explica fila, código y nombre. Sin código o con código desconocido o compartido, no elijas entre "
    "varias coincidencias normalizadas. Conserva el código único ante un nombre ambiguo y las reglas de archivados, "
    "sin nuevas reactivaciones implícitas. Evita releer el catálogo por fila. Si usas una tabla, limítala al encargo "
    "e invalida tras reactivar. Ambos modos XLSX. Añade regresiones sin modificar pruebas existentes. "
    "No cambies plantillas, esquema ni dependencias. Una sola entrega con revisión Odoo y Ruff."
)
MODULE = "sync_inventory_adjustment"
SOURCE = MODULE + "/models/inventory_import_wizard.py"
TEST = MODULE + "/tests/test_inventory_import_match.py"
BASE = "bfa6455b17f7ae3571f3d4364f9a3adc524ae7f0"
PARENT = "345a17708d03a92451025825e6a3695c931567ed"
BLOCKED = "5ffb9cb3d0395148efc8098fc500604bbc974a94"
CORRECTED_TREE = "65ef9fd774f3535184cc72b8bef38f4055663b21"
CONTINUATION = "Resolver colisiones de referencia compartida en ambos modos Excel sin alterar precedencias, cantidades válidas ni permisos. Bloquear toda identificación no resuelta y conservar la incidencia."
CORE = "4261775dbea1789feb0b57b7505b40a3852733ad"

# The database, filestore and logs live only in the private mount namespace.
START = r"""
umask 077
mkdir /tmp/{socket,home,data}
initdb --no-locale -E UTF8 -D /tmp/pg --auth-local=peer --auth-host=reject >/dev/null
pg_ctl -D /tmp/pg -o "-h '' -k /tmp/socket -p 54182 -c unix_socket_permissions=0700" -l /tmp/pg.log -w -t 20 start
trap 'pg_ctl -D /tmp/pg -m fast -w -t 15 stop' EXIT
export PGHOST=/tmp/socket PGPORT=54182 PGCONNECT_TIMEOUT=5
createdb -T template0 -E UTF8 codec_preparacion

args=(-c /dev/null --db_host=/tmp/socket --db_port=54182 --db_user="$USER" --data-dir=/tmp/data
      --no-http --max-cron-threads=0 --without-demo=all --logfile=/tmp/odoo.log)
show_errors() {
    awk '
        /^[0-9][0-9][0-9][0-9]-/ { capture = / ERROR | CRITICAL |FAIL:|ERROR:/ }
        /odoo.tests.result/ { print; next }
        capture && (/ ERROR | CRITICAL |FAIL:|ERROR:|^  File "\/custom\/|^[[:alnum:]_.]+(Error|Exception):/) { print }
    ' /tmp/odoo.log | tail -50
}
odoo() { /venv/bin/python -B /core/odoo-bin "${args[@]}" "$@"; }
common=/core/odoo/addons,/core/addons
"""
SCRIPT = (
    START
    + r"""mod=sync_inventory_adjustment
odoo -d codec_preparacion --addons-path="$common" -i stock_account,mail,barcodes --stop-after-init
/venv/bin/python -B /core/odoo-bin shell "${args[@]}" -d codec_preparacion --addons-path="$common" <<'PY'
loc=env['stock.warehouse'].search([('company_id','=',env.company.id)],limit=1).lot_stock_id
assert loc
other=env['stock.location'].search_count([('usage','=','internal'),('company_id','=',env.company.id),('id','!=',loc.id)])
print('other internal locations before fixture',other)
if not other:
    env['stock.location'].create(dict(name='Codec secundaria',usage='internal',location_id=loc.location_id.id,company_id=env.company.id))
    env.cr.commit()
PY
createdb -T codec_preparacion upgrade
cp -a /tmp/data/filestore/codec_preparacion /tmp/data/filestore/upgrade
odoo -d upgrade --addons-path="$common,/base" -i "$mod" --stop-after-init
for db in codec_preparacion upgrade; do
    mode=-i
    if [[ "$db" = upgrade ]]; then mode=-u; fi
    : > /tmp/odoo.log
    odoo -d "$db" --addons-path="$common,/custom" "$mode" "$mod" --test-tags "/$mod" --stop-after-init || {
        show_errors
        exit 1
    }
    grep 'odoo.tests.result' /tmp/odoo.log
done
/venv/bin/python -B /core/odoo-bin shell "${args[@]}" -d upgrade --addons-path="$common,/custom" <<'PY'
import base64, io, xlsxwriter
loc = env['stock.warehouse'].search([('company_id','=',env.company.id)],limit=1).lot_stock_id
a,b = env['product.product'].create([dict(name='Prueba Codec '+x,default_code='CODEC-'+x,is_storable=True) for x in 'AB'])
def check(name, *, conflict=False):
    inv=env['stock.inventory'].create(dict(name='Ajuste ficticio',location_id=loc.id,filter='partial',company_id=env.company.id))
    stream=io.BytesIO()
    with xlsxwriter.Workbook(stream,{'in_memory':True}) as book:
        sheet=book.add_worksheet('Conteo')
        sheet.write_row(0,0,['Ubicacion','Codigo','Producto','Marca','Costo','Sistema','Fisico'])
        sheet.write_row(1,0,[loc.complete_name,a.default_code,name,'',0,0,17])
    wiz=env['stock.inventory.import.wizard'].create(dict(inventory_id=inv.id,location_id=loc.id,file_name='conteo.xlsx',file=base64.b64encode(stream.getvalue())))
    action=wiz.action_import()
    lines=[(l.product_id.default_code,l.product_qty) for l in inv.line_ids]
    if conflict:
        assert not lines, f"Conflicting row imported: {name!r} -> {lines!r}"
        assert action.get('params',{}).get('type') == 'warning'
        message = ' '.join(str(inv.message_ids[:1].body).split())
        assert 'CODEC-A' in message and b.name in message and 'fila 2' in message.lower()
    return lines
assert check(a.name)==[('CODEC-A',17)]
assert check('Prueba  Codec A')==[('CODEC-A',17)]
check(b.name, conflict=True)
check('Prueba  Codec B', conflict=True)
env.cr.rollback()
print('ORM exact and spaced conflicts blocked')
PY
pg_ctl -D /tmp/pg -m fast -w -t 15 stop
trap - EXIT
test ! -e /tmp/socket/.s.PGSQL.54182 && test ! -f /tmp/pg/postmaster.pid && echo 'Private cluster stopped'
"""
)


# Run the initial module tests unchanged against the new code as well as the
# predecessor tests that the Git verifier restores when a candidate adds tests.
ORIGINAL_TESTS = r"""
mkdir /tmp/original
cp -R /custom/"$mod" /tmp/original/
cp -R /base/"$mod"/tests/. /tmp/original/"$mod"/tests/
: > /tmp/odoo.log
echo 'Checking original suite'
odoo -d upgrade --addons-path="$common,/tmp/original" -u "$mod" --test-tags "/$mod" --stop-after-init || {
    show_errors
    exit 1
}
grep -Fq 'odoo.tests.result: 0 failed, 0 error(s) of 52 tests' /tmp/odoo.log
echo 'Original inventory tests passed'
"""


def report(code: int, output: bytes, *, module: str | None = None) -> Data:
    text = output.decode(errors="replace")
    stages: list[Data] = []
    for match in re.finditer(
        r"odoo\.tests\.result: (\d+) failed, (\d+) error\(s\) of (\d+) tests", text
    ):
        failed, errors, count = map(int, match.groups())
        stage = ("instalación", "actualización", "originales")[min(len(stages), 2)]
        stages.append(dict(stage=stage, tests=count, failed=failed, errors=errors))
    ok = (
        code == 0
        and len(stages) == 2
        and all(not r["failed"] and not r["errors"] for r in stages)
        and stages[0]["tests"] == stages[1]["tests"] >= (1 if module else 52)
        and (module is not None or "ORM exact and spaced conflicts blocked" in text)
        and text.strip().endswith("Private cluster stopped")
    )
    summary = []
    for row in stages:
        detail = f"{row['stage']} {row['tests']} pruebas"
        if row["tests"] == 1:
            detail = f"{row['stage']} 1 prueba"
        if row["failed"] or row["errors"]:
            for key, singular, plural in (
                ("failed", "fallo", "fallos"),
                ("errors", "error", "errores"),
            ):
                count = row[key]
                detail += f", {count} {singular if count == 1 else plural}"
        summary.append(detail)
    if not stages:
        summary.append("sin recuento de pruebas")
    elif len(stages) == 1:
        summary.append("actualización sin recuento")
    causes = []
    lines = text.splitlines()
    # Odoo also logs stacks for warnings. Ignore these before the first failure.
    start = next((i for i, line in enumerate(lines) if "FAIL:" in line or "ERROR:" in line), 0)
    for line in lines[start:]:
        if re.search(
            r"FAIL:|ERROR:| CRITICAL |^  File \"/custom/|^[\w.]+(?:Error|Exception):|error:", line
        ):
            line = re.sub(r"^.*? (ERROR:|FAIL:) ", r"\1 ", line)
            causes.append("".join(c for c in line.strip() if c.isprintable())[:300])
    return dict(
        status="passed" if ok else "insufficient",
        exit=code,
        tests=sum(r["tests"] for r in stages),
        stages=stages,
        command=["odoo-bin", "--test-tags", "/" + (module or MODULE)],
        summary="Odoo · "
        + " · ".join(summary)
        + (" · cierre " if module else " · Excel y cierre ")
        + ("OK" if ok else "sin validar"),
        digest=hashlib.sha256(output).hexdigest(),
        community=CORE,
        base=BASE,
        failures=causes[:8],
    )


def role_brief(actor: str) -> str:
    name, digest = {
        "dev": ("productor", "c3a548352d6df50c9e94504e28e44397da975ee2f10f1e7d5f9e0f677af11fae"),
        "bob": ("revisor", "86f0d972295e6f6fad373ea9d983a689172e769aa4d6456a69a02f0c4ac2523e"),
    }[actor]
    data = (Path(__file__).resolve().parents[2] / "docs" / f"odoo-{name}.md").read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, "Cambió el contexto autorizado.")
    return data.decode()


def corrected_base(repo: Path) -> bool:
    from agent_bus.ticket import git

    return git(repo, "show", "-s", "--format=%P %T", "HEAD") == f"{BLOCKED} {CORRECTED_TREE}"


def fix_reactivation_test(repo: Path) -> None:
    from agent_bus.ticket import git

    require(git(repo, "rev-parse", "HEAD") == BLOCKED, "Base de corrección inesperada.")
    path = repo / TEST
    source = (
        path.read_text()
        .replace(
            "product_id, error, warnings = self.wizard._find_product(",
            "product_id, error = self.wizard._find_product(",
        )
        .replace(
            "        self.assertEqual(product_id, archived.id)\n        self.assertEqual(index.lookup",
            "        self.assertFalse(error)\n        self.assertEqual(product_id, archived.id)\n        self.assertEqual(index.lookup",
        )
    )
    path.write_text(source)
    git(
        repo, "commit", "-qm", "Corregir el desempaquetado de la prueba de reactivación", "--", TEST
    )
    require(corrected_base(repo), "La corrección no coincide con el árbol ensayado.")


def check_environment(repo: Path, *, successor: bool = False) -> Path:
    from agent_bus.ticket import git

    core = Path.home() / "src/odoo/core"
    require(
        (
            git(repo, "rev-parse", "HEAD") == (PARENT if successor else BASE)
            or (successor and corrected_base(repo))
        )
        and git(core, "rev-parse", "HEAD") == CORE
        and not git(core, "status", "--porcelain", "--untracked-files=no"),
        "El piloto necesita las revisiones preparadas de inventario y Community.",
    )
    return core


def suite(root: Path, repo: Path, *, successor: bool = False) -> Data:
    from agent_bus.ticket import git

    core = check_environment(repo, successor=successor)
    script = SCRIPT
    if successor:
        checks = Path(__file__).with_name("inventory_checks.py").read_text()
        marker = '/venv/bin/python -B /core/odoo-bin shell "${args[@]}" -d upgrade'
        require(SCRIPT.count(marker) == 1, "No se localizó la verificación independiente.")
        script = SCRIPT.replace(marker, ORIGINAL_TESTS + marker).replace(
            "env.cr.rollback()", "env.cr.rollback()\n" + checks + "\nrun(env)"
        )

    with tempfile.TemporaryDirectory() as tmp:
        git(Path(tmp), "clone", "--no-local", "--no-checkout", "--", str(repo), "base")
        base = Path(tmp) / "base"
        git(base, "checkout", BASE, "--", MODULE)
        result = isolated(
            core, script, [(root / MODULE, "/custom/" + MODULE), (base / MODULE, "/base/" + MODULE)]
        )
    data = report(result.returncode, result.stdout)
    if successor:
        data["original_52"] = b"Original inventory tests passed" in result.stdout
        data["independent"] = b"Independent inventory checks passed" in result.stdout
        data["checks_sha256"] = hashlib.sha256(script.encode()).hexdigest()
        if not data["independent"] or not data["original_52"] or data["tests"] < 110:
            data["status"] = "insufficient"
        data["summary"] += " · base 52 " + ("OK" if data["original_52"] else "sin validar")
        data["summary"] += " · nombres " + ("OK" if data["independent"] else "sin validar")
    return data


def isolated(
    core: Path, script: str, mounts: list[tuple[Path, str]]
) -> subprocess.CompletedProcess[bytes]:
    command = [
        "bwrap",
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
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
    ]
    for name in ("passwd", "group", "alternatives", "ssl/certs"):
        command.extend(["--ro-bind", "/etc/" + name, "/etc/" + name])
    for path, dest in [
        (Path.home() / ".virtualenvs/v18", "/venv"),
        *mounts,
        (core / "odoo", "/core/odoo"),
        (core / "addons", "/core/addons"),
        (core / "odoo-bin", "/core/odoo-bin"),
    ]:
        command.extend(["--ro-bind", str(path), dest])
    result = subprocess.run(
        [*command, "--chdir", "/tmp", "/bin/bash", "-se"],
        input=script.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=240,
        env={
            "USER": pwd.getpwuid(os.getuid()).pw_name,
            "HOME": "/tmp/home",
            "LANG": "C.UTF-8",
            "PATH": "/usr/lib/postgresql/16/bin:/usr/bin:/bin",
        },
    )
    return result
