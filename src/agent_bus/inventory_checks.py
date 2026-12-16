"""Independent successor oracle executed inside the disposable Odoo shell only."""

import base64
import io
from typing import Any


def canonical(name: str) -> str:
    return "".join(name.replace("''", '"').replace("`", "'").replace("’", "'").split()).upper()


def run(env: Any) -> None:
    import xlsxwriter

    products = env["product.product"]
    wizard = env["stock.inventory.import.wizard"]
    errors = []

    def expect(ok: object, label: str) -> None:
        if not ok:
            errors.append(label)

    def product(code: str, name: str, **values: Any) -> Any:
        return products.create(dict(default_code=code, name=name, is_storable=True, **values))

    def lookup(w: Any, code: str | None, name: str) -> Any:
        return w._find_product(code, name, warnings=[])

    def matches(w: Any, name: str) -> set[int]:
        visible = w.env["product.product"].search([("active", "=", True)])
        return {p.id for p in visible if canonical(p.name) == canonical(name)}

    anchor = product("ANCHOR", "Ancla principal")
    pairs = [
        ("D'Art", "D’Art"),
        ("D’Art", "D'Art"),
        ("D'Art", "D`Art"),
        ("D`Art", "D'Art"),
        ("Straße", "STRASSE"),
        ("STRASSE", "Straße"),
        ("Riel 3'' y 4\"", "Riel 3\" y 4''"),
        ("Pieza%_A", "Pieza%_A"),
        ("Pieza doble", "Pieza  doble"),
        ("Pieza doble", "Piezadoble"),
        ("Pieza especial", "  Pieza\u00a0especial  "),
    ]
    for i, (stored, given) in enumerate(pairs):
        prefix = f"Control {i} "
        b = product(f"B{i}", prefix + stored)
        name = prefix + given
        assert matches(wizard, name) == {b.id}
        for code in (None, "ABSENT"):
            pid, issue = lookup(wizard, code, name)
            expect(pid == b.id and not issue, f"unique-{i}-{code}")
        pid, issue = lookup(wizard, anchor.default_code, name)
        expect(not pid and issue, f"conflict-{i}")

    product("ACCENT", "Tubo árido")
    for text in ("Tubo arido", "Control 7 PiezaXYA"):
        assert not matches(wizard, text)
        pid, issue = lookup(wizard, None, text)
        expect(not pid and issue, "non-equivalent")
    left = product("SHARED", "Clave D'Art")
    right = product("SHARED", "Clave D’Art")
    for text in (left.name, right.name):
        assert matches(wizard, text) == {left.id, right.id}
        for code in (None, "ABSENT", "SHARED"):
            pid, issue = lookup(wizard, code, text)
            expect(not pid and issue, f"collision-{code}")
    for i, (a, b) in enumerate((("D’Art", "D'Art"), ("X Y", "XY"), ("XY", "X Y"), ("Z", "Z"))):
        code = f"PAIR-{i}"
        x, y = (product(code, f"Par {i} {suffix}") for suffix in (a, b))
        for label in (x.name, y.name):
            assert matches(wizard, label) == {x.id, y.id}
            pid, issue = lookup(wizard, code, label)
            expect(not pid and issue, f"ambiguous-{i}")
    first = product("DUAL", "Dual primero")
    product("DUAL", "Dual segundo")
    expect(lookup(wizard, "DUAL", "Dual  primero")[0] == first.id, "shared-code")

    archived = product("OLD-SAFE", "Retirado D'Art")
    archived.active = False
    pid, issue = lookup(wizard, None, "Retirado D’Art")
    expect(not pid and issue and not archived.active, "no-new-reactivation")
    company = env["res.company"].create({"name": "Control externo"})
    hidden = product("PRIVATE", "Privado ficticio", company_id=company.id)
    user = env["res.users"].create(
        dict(
            name="Control local",
            login="test-local-inventory",
            company_id=env.company.id,
            company_ids=[(6, 0, [env.company.id])],
            groups_id=[(4, env.ref("stock.group_stock_user").id)],
        )
    )
    limited = wizard.with_user(user).with_context(allowed_company_ids=[env.company.id])
    assert not limited.env.su and not matches(limited, hidden.name)
    expect(not lookup(limited, None, hidden.name)[0], "company-invisible")
    expect(lookup(limited, None, anchor.name)[0] == anchor.id, "company-visible")
    env["res.lang"]._activate_lang("es_ES")
    local = product("LANG", "Test valve")
    local.with_context(lang="es_ES").name = "Válvula local"
    for lang, label in (("es_ES", "Válvula local"), ("en_US", "Test valve")):
        w = wizard.with_context(lang=lang)
        assert matches(w, label) == {local.id}
        expect(lookup(w, None, label)[0] == local.id, "translation-" + lang)

    loc = env["stock.warehouse"].search([("company_id", "=", env.company.id)], limit=1).lot_stock_id
    inventory = env["stock.inventory"]
    for mode, extra in (
        ("single", False),
        ("multiple", False),
        ("single", True),
        ("multiple", True),
    ):
        case = mode + ("-extra" if extra else "")
        retired = product("OLD-" + case, "Reactivado " + case)
        retired.active = False
        inv = inventory.create(dict(name="Prueba " + mode, location_id=loc.id, filter="partial"))
        stream = io.BytesIO()
        with xlsxwriter.Workbook(stream, {"in_memory": True}) as book:
            sheet = book.add_worksheet("Conteo")
            sheet.write_row(
                0, 0, ["Ubicacion", "Codigo", "Producto", "Marca", "Costo", "Sistema", "Fisico"]
            )
            rows = [
                (None, first.name, 3),
                (anchor.default_code, "Control 0 D’Art", 17),
                (retired.default_code, retired.name, 5),
                (anchor.default_code, retired.name, 9),
            ]
            if extra:
                rows += [
                    ("SHARED", left.name, 11),
                    ("SHARED", right.name, 13),
                    (first.default_code, first.name, 4),
                ]
            for number, (code, name, qty) in enumerate(rows, 1):
                sheet.write_row(number, 0, [loc.complete_name, code, name, "", 0, 0, qty])
        wiz = wizard.create(
            dict(
                inventory_id=inv.id,
                location_id=loc.id,
                import_option=mode,
                file_name="conteo.xlsx",
                file=base64.b64encode(stream.getvalue()),
            )
        )
        tracked = left | right | first | anchor | retired
        before = [(p.id, p.qty_available) for p in tracked]
        action = wiz.action_import()
        tracked.invalidate_recordset(["qty_available"])
        expect(before == [(p.id, p.qty_available) for p in tracked], "stock-" + mode)
        dest = inv if mode == "single" else inventory.search([("id", ">", inv.id)])
        lines = sorted((line.product_id.id, line.product_qty) for line in dest.line_ids)
        expect(
            action.get("type") == "ir.actions.act_window_close"
            and len(dest) == 1
            and retired.active
            and lines == sorted([(first.id, 7 if extra else 3), (retired.id, 5)]),
            "mixed-" + case,
        )
        message = str(inv.message_ids[:1].body).lower()
        expect(
            all(t in message for t in ("fila 3", "fila 5", "anchor", "control 0", "reactivado")),
            "messages-" + mode,
        )

    env.cr.rollback()
    if errors:
        print("Independent failures", len(errors), flush=True)
        raise AssertionError("Independent checks: " + ", ".join(errors))
    print("Independent inventory checks passed")
