"""Summarize matched blocks, with no implicit price for missing measurements."""

import argparse
from collections import defaultdict
import json
from math import ceil
from pathlib import Path
from statistics import median
from typing import Any

Data = dict[str, Any]


def unit(values: list[float | None], accepted: int | None) -> float | None:
    if not accepted or None in values:
        return None
    return sum(v for v in values if v is not None) / accepted


def summarize(rows: list[Data], rates: Data) -> Data:
    durations = [d["elapsed_s"] for d in rows]
    hours = []
    costs: list[float | None] = []
    for d in rows:
        if d["accepted"] and not d["quality"]:
            raise ValueError("Cannot count an unqualified delivery")
        active = d.get("active_s")
        hours.append(sum(active.values()) / 3600 if active else None)
        variable = [d[k] for k in ("ai_cost", "infra_cost", "other_cost")]
        if (
            active
            and all(k in rates for k in active)
            and None not in variable
            and all(d.get(k) for k in ("currency", "price_source", "price_date", "assumptions"))
        ):
            costs.append(sum(active[k] * rates[k] / 3600 for k in active) + sum(variable))
        else:
            costs.append(None)
    n = None if any(d["accepted"] is None for d in rows) else sum(d["accepted"] for d in rows)
    return dict(
        runs=len(rows),
        qualified=sum(d["quality"] for d in rows),
        accepted=n,
        acceptance_rate=n / len(rows) if n is not None else None,
        critical=[d["critical_defects"] for d in rows],
        seconds=durations,
        median_s=median(durations),
        range_s=[min(durations), max(durations)],
        hours=hours,
        costs=costs,
        hours_per_accepted=unit(hours, n),
        cost_per_accepted=unit(costs, n),
    )


def compare(a: Data, b: Data, initial: float | None) -> Data:
    out: Data = {"delta_median_s": b["median_s"] - a["median_s"]}
    for name in ("hours_per_accepted", "cost_per_accepted"):
        x, y = a[name], b[name]
        out[name + "_saving_pct"] = 100 * (x - y) / x if x and x > 0 and y is not None else None
    x, y = a["cost_per_accepted"], b["cost_per_accepted"]
    if x is not None and y is not None:
        out["unit_saving"] = x - y
        out["break_even"] = ceil(initial / (x - y)) if initial is not None and x > y else None
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--rates", type=json.loads, default={})
    parser.add_argument("--initial", type=float)
    args = parser.parse_args()
    groups: dict[tuple[Any, ...], dict[str, list[Data]]] = defaultdict(lambda: defaultdict(list))
    for line in args.file.read_text().splitlines():
        d = json.loads(line)
        key = tuple(
            d[k] for k in ("source", "case", "base", "evaluator", "currency", "python", "git")
        )
        groups[key][d["mode"]].append(d)
    for key, group in groups.items():
        blocks = [sorted(d["block"] for d in group[m]) for m in "ABC"]
        if (
            not blocks[0]
            or blocks[0] != blocks[1]
            or blocks[1] != blocks[2]
            or len(set(blocks[0])) != len(blocks[0])
        ):
            raise ValueError("Incomplete or duplicate block. Retain abandoned runs")
        result = {m: summarize(group[m], args.rates) for m in "ABC"}
        pairs = {
            a + b: compare(result[a], result[b], args.initial if b == "C" else None)
            for a, b in ("AB", "BC", "AC")
        }
        print(json.dumps(dict(group=key, runs=result, pairs=pairs)))


if __name__ == "__main__":
    main()
