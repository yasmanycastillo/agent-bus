"""Evaluator-only checks. Pass only the anonymous, committed money.py as argv[1]."""

import json
from pathlib import Path
import runpy
import sys

if __name__ == "__main__":
    cases = {
        "0": "0.00",
        "2.345": "2.35",
        "-2.345": "-2.35",
        "2.3449": "2.34",
        "999999999999.995": "1000000000000.00",
        "-0.004": "0.00",
        "1.2": "1.20",
        "1.235": "1.24",
    }
    rounded = runpy.run_path(str(Path(sys.argv[1])))["rounded"]
    checks = [rounded(x) == expected for x, expected in cases.items()]
    print(
        json.dumps(
            {
                "passed": sum(checks),
                "total": len(cases),
                "regressions": int(not checks[0]),
                "quality": all(checks),
            }
        )
    )
