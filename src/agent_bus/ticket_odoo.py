"""Local Odoo 18 inventory pilot. Only the operator selects this profile."""

import hashlib
import os
from pathlib import Path
import pwd
import re
import subprocess
import tempfile

from agent_bus.ticket_runtime import Data, require

MODULE = "sync_inventory_adjustment"
SOURCE = MODULE + "/models/inventory_import_wizard.py"
TEST = MODULE + "/tests/test_inventory_import_match.py"
BASE = "bfa6455b17f7ae3571f3d4364f9a3adc524ae7f0"
CORE = "4261775dbea1789feb0b57b7505b40a3852733ad"

# The database, filestore and logs live only in the private mount namespace.
SCRIPT = r"""
umask 077
mkdir /tmp/{socket,home,data}
initdb --no-locale -E UTF8 -D /tmp/pg --auth-local=peer --auth-host=reject >/dev/null
pg_ctl -D /tmp/pg -o "-h '' -k /tmp/socket -p 54182 -c unix_socket_permissions=0700" -l /tmp/pg.log -w -t 20 start
trap 'pg_ctl -D /tmp/pg -m fast -w -t 15 stop' EXIT
export PGHOST=/tmp/socket PGPORT=54182 PGCONNECT_TIMEOUT=5
createdb -T template0 -E UTF8 codec_preparacion

args=(-c /dev/null --db_host=/tmp/socket --db_port=54182 --db_user="$USER" --data-dir=/tmp/data
      --no-http --max-cron-threads=0 --without-demo=all --logfile=/tmp/odoo.log)
odoo() { /venv/bin/python -B /core/odoo-bin "${args[@]}" "$@"; }
common=/core/odoo/addons,/core/addons
mod=sync_inventory_adjustment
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
        grep -E 'FAIL:|ERROR:|odoo.tests.result' /tmp/odoo.log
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


def report(code: int, output: bytes) -> Data:
    text = output.decode(errors="replace")
    counts = [
        int(n)
        for n in re.findall(r"odoo.tests.result: 0 failed, 0 error\(s\) of (\d+) tests", text)
    ]
    ok = (
        code == 0
        and len(counts) == 2
        and counts[0] == counts[1] >= 52
        and "ORM exact and spaced conflicts blocked" in text
        and text.strip().endswith("Private cluster stopped")
    )
    return dict(
        status="passed" if ok else "insufficient",
        exit=code,
        tests=sum(counts),
        command=["odoo-bin", "--test-tags", "/" + MODULE],
        summary=f"Odoo instalación y actualización {counts} · Excel y cierre "
        + ("OK" if ok else "sin validar"),
        digest=hashlib.sha256(output).hexdigest(),
        community=CORE,
        base=BASE,
        failures=[
            line[:240]
            for line in text.splitlines()
            if "FAIL:" in line or "Error:" in line or "error:" in line
        ][:4],
    )


def check_environment(repo: Path) -> Path:
    from agent_bus.ticket import git

    core = Path.home() / "src/odoo/core"
    require(
        git(repo, "rev-parse", "HEAD") == BASE
        and git(core, "rev-parse", "HEAD") == CORE
        and not git(core, "status", "--porcelain", "--untracked-files=no"),
        "El piloto necesita las revisiones preparadas de inventario y Community.",
    )
    return core


def suite(root: Path, repo: Path) -> Data:
    from agent_bus.ticket import git

    core = check_environment(repo)
    with tempfile.TemporaryDirectory() as tmp:
        git(Path(tmp), "clone", "--no-local", "--no-checkout", "--", str(repo), "base")
        base = Path(tmp) / "base"
        git(base, "checkout", BASE, "--", MODULE)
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
            (root / MODULE, "/custom/" + MODULE),
            (base / MODULE, "/base/" + MODULE),
            (core / "odoo", "/core/odoo"),
            (core / "addons", "/core/addons"),
            (core / "odoo-bin", "/core/odoo-bin"),
        ]:
            command.extend(["--ro-bind", str(path), dest])
        result = subprocess.run(
            [*command, "--chdir", "/tmp", "/bin/bash", "-se"],
            input=SCRIPT.encode(),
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
    return report(result.returncode, result.stdout)
