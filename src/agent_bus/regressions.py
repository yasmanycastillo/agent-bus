"""Project-private exact-sum evidence. SQLite events are authoritative, views are derived."""

from __future__ import annotations

from contextlib import closing
import json
import os
from pathlib import Path
import re
import time

from agent_bus import decimal_checks as dec, learning
from agent_bus.procedures import digest
from agent_bus.ticket_runtime import Data, require

CRITERION = "exact-decimal-output"
POLICY = "purchases-exact-v1"
VERIFIER = digest(Path(dec.__file__).read_bytes())


def key(value: object) -> str:
    return digest(json.dumps(value, sort_keys=True, allow_nan=False).encode())


def identity(code: bytes) -> Data:
    return dict(kind="blob", git=dec.blob(code), sha256=digest(code))


class Ledger:
    def __init__(self, repo: Path):
        self.root = learning.home(repo)
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.project = self.root.name
        with closing(learning.database(self.root)) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS regression_events(id TEXT PRIMARY KEY, body TEXT NOT NULL, created REAL NOT NULL)"
            )

    def _append(self, kind: str, **payload: object) -> str:
        body = dict(project=self.project, event=kind, **payload)
        eid = key(body)
        with closing(learning.database(self.root)) as db, db:
            db.execute(
                "INSERT OR IGNORE INTO regression_events VALUES(?,?,?)",
                (eid, json.dumps(body, allow_nan=False), time.time()),
            )
        return eid

    def events(self) -> dict[str, Data]:
        with closing(learning.database(self.root)) as db:
            rows = db.execute("SELECT id,body FROM regression_events ORDER BY rowid").fetchall()
        events = {eid: json.loads(body) for eid, body in rows}
        require(
            all(key(e) == i and e["project"] == self.project for i, e in events.items()),
            "Registro dañado o ajeno",
        )
        return events

    def observe(self, code: bytes, fact: Data, proof: bytes) -> str:
        require(
            fact.get("event") == "finding"
            and fact.get("source") in ("external", "review")
            and fact.get("criterion") == CRITERION
            and fact.get("status") == "contradiction"
            and fact.get("sha") == dec.blob(code)
            and proof
            and fact.get("proof") == digest(proof),
            "Procedencia o versión incorrecta",
        )
        return self._append(
            "observation",
            version=identity(code),
            criterion=CRITERION,
            source=fact["source"],
            proof=digest(proof),
            assertion=fact["status"],
        )

    def withdraw(self, event: str, reason: str) -> str:
        require(
            self.events().get(event, {}).get("event") in ("observation", "verification")
            and reason.strip(),
            "Retirada inválida",
        )
        return self._append("withdrawal", target=event, reason=reason, operator=os.getuid())

    def verify(self, code: bytes, observation: str, rows: dec.Rows, ticket: str) -> str:
        claim = self.events().get(observation)
        require(
            claim and claim["event"] == "observation" and claim["version"] == identity(code),
            "Observación o candidato incorrecto",
        )
        require(0 < len(rows) <= 32 and len(json.dumps(rows)) <= 8192, "Caso no reutilizable")
        expected = dec.oracle(rows)
        result = dec.evaluate(code, [rows])[0]
        require(result["expected"] == expected, "Oráculo incoherente")
        return self._append(
            "verification",
            claim=observation,
            ticket=ticket,
            criterion=CRITERION,
            version=identity(code),
            verifier=VERIFIER,
            policy=POLICY,
            rows=rows,
            expected=expected,
            observed=result["observed"],
            structure=result["structure"],
            outcome="refuted" if result["passed"] else "reproduced",
        )

    def effective(self) -> Data:
        events = self.events()
        revoked = {e["target"] for e in events.values() if e["event"] == "withdrawal"}
        groups: Data = {}
        for eid, e in events.items():
            if e["event"] != "observation":
                continue
            group = groups.setdefault(
                key([self.project, e["version"], e["criterion"]]),
                dict(
                    version=e["version"],
                    criterion=e["criterion"],
                    sources={},
                    evidence=[],
                    status="inconclusive",
                ),
            )
            group["sources"][eid] = e["source"]
        for eid, e in events.items():
            if e["event"] != "verification" or eid in revoked or e["claim"] in revoked:
                continue
            claim = events.get(e["claim"])
            if (
                not claim
                or claim["event"] != "observation"
                or claim["version"] != e["version"]
                or claim["criterion"] != e["criterion"]
            ):
                continue
            group = groups[key([self.project, e["version"], e["criterion"]])]
            if (
                e["policy"] == POLICY
                and e["verifier"] == VERIFIER
                and dec.oracle(e["rows"]) == e["expected"]
                and e["outcome"]
                == (
                    "refuted" if e["structure"] and e["expected"] == e["observed"] else "reproduced"
                )
            ):
                group["evidence"].append(dict(id=eid, **e))
        for group in groups.values():
            rows = group["evidence"]
            outcomes = {e["outcome"] for e in rows}
            if not rows:
                if all(i in revoked for i in group["sources"]):
                    group["status"] = "withdrawn"
                continue
            inconsistent = any(
                len({key([e["observed"], e["structure"]]) for e in rows if key(e["rows"]) == case})
                > 1
                for case in {key(e["rows"]) for e in rows}
            )
            group["status"] = (
                "conflict"
                if inconsistent
                else ("reproduced" if "reproduced" in outcomes else "refuted")
            )
        for issue, group in groups.items():
            proposals = {
                i: e for i, e in events.items() if e["event"] == "proposal" and e["issue"] == issue
            }
            group["proposals"] = proposals
            group["editorial"] = [
                e
                for e in events.values()
                if e["event"] == "editorial" and e["proposal"] in proposals
            ]
        return groups

    def propose(self, issue: str, property_name: str, domain: str) -> str:
        require(
            self.effective()[issue]["status"] == "reproduced"
            and property_name.strip()
            and domain.strip(),
            "Propuesta sin evidencia",
        )
        return self._append("proposal", issue=issue, property=property_name, domain=domain)

    def editorial(
        self,
        proposal: str,
        action: str,
        *,
        authorized: bool = False,
        replacement: str | None = None,
    ) -> str:
        events = self.events()
        require(
            authorized
            and action in ("approve", "withdraw", "replace")
            and events.get(proposal, {}).get("event") == "proposal",
            "Se requiere decisión editorial",
        )
        if action == "replace":
            require(
                replacement
                and replacement != proposal
                and events.get(replacement, {}).get("event") == "proposal",
                "Sustitución inválida",
            )
        if action == "approve":
            require(
                self.effective()[events[proposal]["issue"]]["status"] == "reproduced",
                "Evidencia suspendida",
            )
        previous = next(
            (i for i in reversed(events) if events[i].get("proposal") == proposal), None
        )
        if (
            previous
            and events[previous]["action"] == action
            and events[previous]["replacement"] == replacement
        ):
            return previous
        return self._append(
            "editorial",
            proposal=proposal,
            operator=os.getuid(),
            action=action,
            replacement=replacement,
            previous=previous,
        )

    def select(self, policy: str) -> list[Data]:
        selected: Data = {}
        if policy != POLICY:
            return []
        for issue, group in self.effective().items():
            if group["status"] != "reproduced":
                continue
            for e in group["evidence"]:
                if e["outcome"] != "reproduced":
                    continue
                case = selected.setdefault(
                    key(e["rows"]), dict(rows=e["rows"], expected=e["expected"], origins=[])
                )
                case["origins"].append(dict(issue=issue, verification=e["id"], claim=e["claim"]))
        return list(selected.values())[:8]

    def freeze(
        self, ticket: str, checks: Data, *, policy: str = POLICY, recover: bool = True
    ) -> Data:
        require(re.fullmatch("[a-zA-Z0-9_-]{1,80}", ticket), "ID inválido")
        with closing(learning.database(self.root)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            for (raw,) in db.execute(
                "SELECT body FROM regression_events WHERE json_extract(body,'$.event')='freeze' AND json_extract(body,'$.ticket')=?",
                (ticket,),
            ):
                prior: Data = json.loads(raw)
                require(
                    prior["project"] == self.project
                    and prior["checks"] == checks
                    and prior["policy"] == policy
                    and prior["recover"] == recover,
                    "Mandato distinto",
                )
                return prior
            plan = dict(
                event="freeze",
                project=self.project,
                ticket=ticket,
                checks=checks,
                policy=policy,
                recover=recover,
                cases=self.select(policy) if recover else [],
            )
            db.execute(
                "INSERT INTO regression_events VALUES(?,?,?)",
                (key(plan), json.dumps(plan), time.time()),
            )
            return plan

    def record_result(self, result: Data) -> str:
        return self._append(
            "result",
            ticket=result["ticket"],
            version=result["version"],
            plan=result["plan"],
            status=result["status"],
            independent=result["independent"],
            recovered=result.get("recovered", []),
            properties=result.get("properties"),
        )

    def capture(self, ticket: str, code: bytes, rows: dec.Rows) -> None:
        claims = [
            i
            for i, e in self.events().items()
            if e["event"] == "observation" and e["version"] == identity(code)
        ]
        if not claims:
            proof = json.dumps(
                dict(version=identity(code), ticket=ticket, rows=rows), sort_keys=True
            ).encode()
            d: Data = dict(sha=dec.blob(code))
            learning.finding(d, "external", CRITERION, "contradiction", digest(proof))
            claims = [self.observe(code, next(iter(d["observations"].values())), proof)]
        for claim in claims:
            self.verify(code, claim, rows, ticket)
