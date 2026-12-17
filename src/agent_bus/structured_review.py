"""Audited, non-binding parsing of advisory reviews."""

from __future__ import annotations
import json
import math
import re
from typing import Any
from agent_bus.procedures import digest
from agent_bus.ticket_runtime import Data, require


def unique(pairs: list[tuple[str, Any]]) -> Data:
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Clave duplicada")
    return obj


def bounded(value: Any, depth: int = 0) -> None:
    require(depth <= 12 and not (type(value) is float and not math.isfinite(value)), "Límite JSON")
    if isinstance(value, (list, dict)):
        for item in value.values() if isinstance(value, dict) else value:
            bounded(item, depth + 1)


def parse(raw: str, mode: str = "strict-v1") -> Data:
    record: Data = dict(
        raw=raw, sha256=digest(raw.encode()), mode=mode, valid=False, status="inconclusive"
    )
    try:
        require(len(raw.encode()) <= 65536 and mode in ("strict-v1", "fenced-v1"), "Modo o tamaño")
        inner = raw.strip()
        record["extraction"] = "json"
        if mode == "fenced-v1" and inner.startswith("```"):
            match = re.fullmatch(r"```json\r?\n(.*?)\r?\n```", inner, re.S)
            if not match or "```" in match[1]:
                raise ValueError("Bloque inválido")
            inner = match[1]
            record["extraction"] = "json-fence"
        record["extracted_sha256"] = digest(inner.encode())
        obj = json.loads(inner, object_pairs_hook=unique)
        bounded(obj)
        require(
            type(obj) is dict
            and set(obj) == {"verdict", "summary", "findings"}
            and obj["verdict"] in ("approve", "changes_requested", "inconclusive")
            and type(obj["summary"]) is str
            and type(obj["findings"]) is list,
            "Esquema",
        )
        blocking = False
        for f in obj["findings"]:
            require(
                type(f) is dict
                and set(f)
                == {"criterion", "location", "cause", "input", "expected", "predicted", "blocking"}
                and type(f["blocking"]) is bool
                and all(
                    type(f[k]) is str and f[k].strip() for k in ("criterion", "location", "cause")
                ),
                "Hallazgo",
            )
            for key in ("input", "expected", "predicted"):
                require(
                    type(f[key]) is list
                    and all(
                        type(row) is list and len(row) == 3 and all(type(x) is str for x in row)
                        for row in f[key]
                    ),
                    "Tuplas inválidas",
                )
            blocking |= f["blocking"]
        require(
            obj["verdict"] == "inconclusive" or (obj["verdict"] == "changes_requested") == blocking,
            "Veredicto contradictorio",
        )
        record.update(valid=True, status=obj["verdict"], value=obj)
    except (ValueError, RecursionError):
        record["error"] = "Respuesta no válida"
    return record
