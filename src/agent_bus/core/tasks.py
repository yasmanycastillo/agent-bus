from __future__ import annotations

import json
import sqlite3
import time
from datetime import datetime, timezone
from typing import Any

import aiosqlite

from agent_bus.reputation.database import Database
from agent_bus.types import Task, TaskStatus


REVIEW_WAIT = "waiting for the implementations under review"


def _assigned_reviews(connection, status: str) -> list[tuple[str, list[str]]]:
    """Reviews created by assign_work in this status, with the implementations they cover."""
    if not connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'work_assignments'",
    ).fetchone():
        return []
    rows = connection.execute(
        "SELECT t.task_id, t.independent_from FROM tasks t WHERE t.status = ? AND EXISTS"
        " (SELECT 1 FROM work_assignments w WHERE w.task_id = t.task_id AND w.role = 'review')", (status,),
    ).fetchall()
    return [(task_id, json.loads(raw or "[]")) for task_id, raw in rows]


def _approvals(connection, review_id: str, covered: list[str]) -> dict[str, bool]:
    """For each covered implementation this review judged: does its latest verdict approve the latest candidate?"""
    exclusive = connection.execute(
        "SELECT implementation,verdict FROM exclusive_current WHERE review=?", (review_id,),
    ).fetchone()
    if exclusive:
        return {exclusive[0]: exclusive[1] == "approve"}
    latest = {}
    for sha, verdict, evidence in connection.execute(
        "SELECT sha, verdict, evidence FROM reviews WHERE task_id = ? ORDER BY created_at, rowid", (review_id,),
    ).fetchall():
        latest[json.loads(evidence or "{}").get("implementation_task_id")] = (sha, verdict)
    judged = {}
    for implementation in covered:
        if implementation not in latest:
            continue
        candidate = connection.execute(
            "SELECT candidate_sha FROM runtime_attempts WHERE task_id = ? AND state = 'completed'"
            " AND candidate_sha IS NOT NULL ORDER BY updated_at DESC LIMIT 1", (implementation,),
        ).fetchone()
        judged[implementation] = latest[implementation] == (candidate[0] if candidate else None, "approve")
    return judged


def close_approved_review(connection, review_id: str | None, now: str) -> None:
    """Finish an assigned review once it approves the latest candidate of every implementation it covers.

    review_id None checks every in_progress review: the hub start closes reviews approved
    before verdicts closed them, so watchers do not announce already judged work.
    """
    for task_id, covered in _assigned_reviews(connection, "in_progress"):
        if (review_id is not None and task_id != review_id) or not covered:
            continue
        approvals = _approvals(connection, task_id, covered)
        if len(approvals) == len(covered) and all(approvals.values()):
            connection.execute(
                "UPDATE tasks SET status = 'done', blocked_reason = NULL, updated_at = ?"
                " WHERE task_id = ? AND status = 'in_progress'", (now, task_id),
            )


def coordinated_by(connection, task_id: str, agent_id: str) -> bool:
    """Is this task an implementation that agent_id assigned as coordinator of its instruction?"""
    if not connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'work_assignments'",
    ).fetchone():
        return False
    return connection.execute(
        "SELECT 1 FROM work_assignments w JOIN instructions i ON i.instruction_id = w.instruction_id"
        " WHERE w.task_id = ? AND w.role = 'implement' AND i.coordinator_agent_id = ?", (task_id, agent_id),
    ).fetchone() is not None


def approved_candidate(connection, implementation_id: str) -> str | None:
    """The implementation's latest candidate SHA when the latest verdict on that SHA approves it."""
    exclusive = connection.execute(
        "SELECT sha,verdict FROM exclusive_current WHERE implementation=?", (implementation_id,),
    ).fetchone()
    if exclusive:
        return exclusive[0] if exclusive[1] == "approve" else None
    candidate = connection.execute(
        "SELECT candidate_sha FROM runtime_attempts WHERE task_id = ? AND state = 'completed'"
        " AND candidate_sha IS NOT NULL ORDER BY updated_at DESC LIMIT 1", (implementation_id,),
    ).fetchone()
    if candidate is None:
        return None
    verdict = connection.execute(
        "SELECT verdict FROM reviews WHERE sha = ? AND json_extract(evidence, '$.implementation_task_id') = ?"
        " ORDER BY created_at DESC, rowid DESC LIMIT 1", (candidate[0], implementation_id),
    ).fetchone()
    return candidate[0] if verdict is not None and verdict[0] == "approve" else None


def release_reviews(connection, now: str) -> None:
    """Start held reviews once every implementation they depend on is in_review or done.

    A review needs submitted work, not merged work: implementations reach done only
    after approval, so the usual done-only depends_on release would deadlock here.
    A closed assigned review whose verdict no longer approves the latest candidate
    (new SHA, or changes requested) is held again first, so it restarts on the handoff.
    """
    for task_id, covered in _assigned_reviews(connection, "done"):
        if not all(_approvals(connection, task_id, covered).values()):
            connection.execute(
                "UPDATE tasks SET status = 'blocked', blocked_reason = ?, updated_at = ?"
                " WHERE task_id = ? AND status = 'done'", (REVIEW_WAIT, now, task_id),
            )
    held = connection.execute(
        "SELECT task_id, depends_on FROM tasks WHERE status = 'blocked' AND blocked_reason = ?", (REVIEW_WAIT,),
    ).fetchall()
    for task_id, raw in held:
        deps = json.loads(raw or "[]")
        if not deps:
            continue
        ready = connection.execute(
            f"SELECT COUNT(*) FROM tasks WHERE task_id IN ({','.join('?' * len(deps))})"
            " AND status IN ('in_review', 'done')", tuple(deps),
        ).fetchone()[0]
        if ready == len(deps):
            connection.execute(
                "UPDATE tasks SET status = 'in_progress', blocked_reason = NULL, updated_at = ?"
                " WHERE task_id = ? AND status = 'blocked'", (now, task_id),
            )


class TaskDependencyError(ValueError):
    """Base exception for task dependency errors."""


class CycleDetectedError(TaskDependencyError):
    """Raised when a dependency cycle is detected."""


class MissingDependencyError(TaskDependencyError):
    """Raised when a task depends on a nonexistent task."""


def _detect_cycles(graph: dict[str, list[str]]) -> list[str] | None:
    """Check for cycles in a directed graph using 3-color DFS.
    
    Returns the cycle path as a list of task IDs if found, or None.
    """
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited
    cycle_path: list[str] = []

    def dfs(node: str, path: list[str]) -> bool:
        state[node] = 1
        path.append(node)
        for neighbor in graph.get(node, []):
            if state.get(neighbor, 0) == 1:
                try:
                    cycle_start = path.index(neighbor)
                    cycle_path.extend(path[cycle_start:] + [neighbor])
                except ValueError:
                    cycle_path.extend(path + [neighbor])
                return True
            elif state.get(neighbor, 0) == 0:
                if dfs(neighbor, path):
                    return True
        path.pop()
        state[node] = 2
        return False

    for node in sorted(graph.keys()):
        if state.get(node, 0) == 0:
            if dfs(node, []):
                return cycle_path
    return None


def _validate_dag_rows(rows: list[Any], new_tasks: list[dict[str, Any]]) -> None:
    """Validate dependencies and cycles from rows owned by the caller transaction."""
    graph: dict[str, list[str]] = {}
    for row in rows:
        t_id = row["task_id"] if hasattr(row, "keys") and not isinstance(row, (tuple, list)) else row[0]
        raw_deps = row["depends_on"] if hasattr(row, "keys") and not isinstance(row, (tuple, list)) else (row[1] if len(row) > 1 else "[]")
        deps = json.loads(raw_deps) if isinstance(raw_deps, str) else (raw_deps or [])
        graph[t_id] = list(deps)

    for t in new_tasks:
        graph[t["task_id"]] = list(t.get("depends_on") or [])

    for t in new_tasks:
        t_id = t["task_id"]
        deps = t.get("depends_on") or []
        for dep in deps:
            if dep == t_id:
                raise CycleDetectedError(f"Task '{t_id}' cannot depend on itself")
            if dep not in graph:
                raise MissingDependencyError(f"Task '{t_id}' depends on non-existent task '{dep}'")

    cycle = _detect_cycles(graph)
    if cycle:
        raise CycleDetectedError(f"Cyclic dependency detected: {' -> '.join(cycle)}")


class TaskManager:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def create(
        self,
        task_id: str,
        title: str,
        description: str | None = None,
        owner: str = "free",
        acceptance_criteria: list[str] | None = None,
        test_cmd: list[str] | None = None,
        depends_on: list[str] | None = None,
        requirements: list[str] | None = None,
        independent_from: list[str] | None = None,
        operation_key: str | None = None,
    ) -> Task:
        task_dict = {
            "task_id": task_id,
            "title": title,
            "description": description,
            "owner": owner,
            "acceptance_criteria": acceptance_criteria or [],
            "test_cmd": test_cmd,
            "depends_on": depends_on or [],
            "requirements": requirements or [],
            "independent_from": independent_from or [],
            "operation_key": operation_key,
        }
        res = await self.create_batch([task_dict], operation_key=operation_key, _return_existing=True)
        return res[0]

    async def create_batch(
        self,
        tasks: list[dict[str, Any]],
        operation_key: str | None = None,
        _return_existing: bool = False,
    ) -> list[Task]:
        """_return_existing (create() only): an existing task_id is returned as stored, unvalidated."""
        if not tasks:
            return []

        batch_ids = [t["task_id"] for t in tasks]
        if len(batch_ids) != len(set(batch_ids)):
            raise ValueError("Duplicate task_id within batch")

        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> Any:
            if operation_key:
                existing = connection.execute(
                    "SELECT * FROM tasks WHERE operation_key = ? ORDER BY rowid",
                    (operation_key,),
                ).fetchall()
                if existing:
                    return existing
            if _return_existing:
                stored = connection.execute(
                    "SELECT * FROM tasks WHERE task_id = ?", (tasks[0]["task_id"],),
                ).fetchall()
                if stored:
                    return stored

            existing_rows = connection.execute(
                "SELECT task_id, depends_on FROM tasks"
            ).fetchall()
            _validate_dag_rows(existing_rows, tasks)

            all_deps = {
                dependency
                for task in tasks
                for dependency in (task.get("depends_on") or [])
            }
            done_task_ids: set[str] = set()
            if all_deps:
                placeholders = ",".join("?" * len(all_deps))
                rows = connection.execute(
                    f"SELECT task_id FROM tasks WHERE task_id IN ({placeholders}) "
                    "AND status = 'done'",
                    tuple(all_deps),
                ).fetchall()
                done_task_ids = {row["task_id"] for row in rows}

            for t in tasks:
                task_id = t["task_id"]
                title = t["title"]
                description = t.get("description")
                owner = t.get("owner", "free")
                acceptance_criteria = t.get("acceptance_criteria") or []
                test_cmd = t.get("test_cmd")
                depends_on = t.get("depends_on") or []
                requirements = t.get("requirements") or []
                independent_from = t.get("independent_from") or []
                op_key = operation_key or t.get("operation_key")

                deps_satisfied = all(dep in done_task_ids for dep in depends_on)
                if owner == "free":
                    initial_status = "pending" if (not depends_on or deps_satisfied) else "blocked"
                else:
                    initial_status = "in_progress"

                test_cmd_json = json.dumps(test_cmd) if test_cmd is not None else None

                connection.execute(
                    """INSERT OR IGNORE INTO tasks
                       (task_id, title, description, owner, status, locked_files, created_at, updated_at,
                        acceptance_criteria, test_cmd, depends_on, operation_key, requirements, independent_from)
                       VALUES (?, ?, ?, ?, ?, '[]', ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        task_id,
                        title,
                        description,
                        owner,
                        initial_status,
                        now,
                        now,
                        json.dumps(acceptance_criteria),
                        test_cmd_json,
                        json.dumps(depends_on),
                        op_key,
                        json.dumps(requirements),
                        json.dumps(independent_from),
                    ),
                )
            return [
                connection.execute(
                    "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
                ).fetchone()
                for task_id in batch_ids
            ]

        rows = await self._db.transaction(transaction)
        return [self._row_to_task(row) for row in rows if row is not None]

    async def get(self, task_id: str) -> Task | None:
        cursor = await self._db.conn.execute_fetchall(
            "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
        )
        if not cursor:
            return None
        return self._row_to_task(cursor[0])

    async def list_all(
        self,
        status: TaskStatus | None = None,
        owner: str | None = None,
        ready_only: bool = False,
    ) -> list[Task]:
        query = "SELECT * FROM tasks WHERE 1=1"
        params: list[str] = []
        if status:
            query += " AND status = ?"
            params.append(status.value)
        if owner:
            query += " AND owner = ?"
            params.append(owner)
        query += " ORDER BY task_id"
        cursor = await self._db.conn.execute_fetchall(query, params)
        tasks = [self._row_to_task(row) for row in cursor]

        if ready_only:
            all_dep_ids: set[str] = set()
            for t in tasks:
                all_dep_ids.update(t.depends_on)
            done_map: set[str] = set()
            if all_dep_ids:
                placeholders = ",".join("?" * len(all_dep_ids))
                rows = await self._db.conn.execute_fetchall(
                    f"SELECT task_id FROM tasks WHERE task_id IN ({placeholders}) AND status = 'done'",
                    tuple(all_dep_ids),
                )
                done_map = {r["task_id"] if hasattr(r, "keys") and not isinstance(r, (tuple, list)) else r[0] for r in rows}
            tasks = [t for t in tasks if t.status != TaskStatus.BLOCKED and all(d in done_map for d in t.depends_on)]

        return tasks

    async def claim(self, task_id: str, agent_id: str) -> Task | None:
        """Claim a free pending task once; retries, competing claims, and unmet dependencies conflict."""
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> Any:
            row = connection.execute(
                "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
            if row is None or row["owner"] != "free" or row["status"] != "pending":
                return None
            dependencies = json.loads(row["depends_on"] or "[]")
            if dependencies:
                placeholders = ",".join("?" * len(dependencies))
                done_count = connection.execute(
                    f"SELECT COUNT(*) FROM tasks WHERE task_id IN ({placeholders}) "
                    "AND status = 'done'",
                    tuple(dependencies),
                ).fetchone()[0]
                if done_count < len(dependencies):
                    return None
            return connection.execute(
                """UPDATE tasks SET owner = ?, status = 'in_progress', updated_at = ?
                   WHERE task_id = ? AND owner = 'free' AND status = 'pending'
                   RETURNING *""",
                (agent_id, now, task_id),
            ).fetchone()

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def reassign(self, task_id: str, new_owner: str) -> Task | None:
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> Any:
            row = connection.execute(
                "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
            if row is None:
                return None
            if new_owner == "free":
                dependencies = json.loads(row["depends_on"] or "[]")
                is_blocked = False
                if dependencies:
                    placeholders = ",".join("?" * len(dependencies))
                    done_count = connection.execute(
                        f"SELECT COUNT(*) FROM tasks WHERE task_id IN ({placeholders}) "
                        "AND status = 'done'",
                        tuple(dependencies),
                    ).fetchone()[0]
                    is_blocked = done_count < len(dependencies)
                status = "blocked" if is_blocked else "pending"
            else:
                status = "in_progress"
            return connection.execute(
                "UPDATE tasks SET owner = ?, status = ?, updated_at = ? "
                "WHERE task_id = ? RETURNING *",
                (new_owner, status, now, task_id),
            ).fetchone()

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def complete(
        self,
        task_id: str,
        actor: str | None = None,
        evidence: dict[str, Any] | None = None,
        session_id: str | None = None,
        as_coordinator: bool = False,
    ) -> Task | None:
        """as_coordinator: actor coordinates the instruction of this in_review implementation and
        closes it after integrating it outside the integrator; its latest candidate needs a current approve."""
        now = datetime.now(timezone.utc).isoformat()
        def transaction(connection: sqlite3.Connection) -> Any:
            current = connection.execute("SELECT owner FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
            if current is None:
                return None
            if actor and not as_coordinator and connection.execute(
                "SELECT 1 FROM exclusive_mandates WHERE implementation=?", (task_id,),
            ).fetchone():
                return None
            evidence_json = json.dumps(evidence) if evidence is not None else None
            condition = " AND owner = ? AND status IN ('in_progress', 'in_review')" if actor else " AND status != 'done'"
            params: tuple[Any, ...] = (now, task_id, actor) if actor else (now, task_id)
            if as_coordinator:
                approved = approved_candidate(connection, task_id) if coordinated_by(connection, task_id, actor) else None
                if approved is None:
                    return None
                condition, params = " AND status = 'in_review'", (now, task_id)
                evidence_json = json.dumps({**(evidence or {}), "approved_sha": approved})
            row = connection.execute(
                "UPDATE tasks SET status = 'done', blocked_reason = NULL, updated_at = ? WHERE task_id = ?"
                + condition + " RETURNING *",
                params,
            ).fetchone()
            if row is None:
                return None
            if evidence_json is not None:
                connection.execute(
                    """INSERT INTO audit_log
                    (action, task_id, actor_agent_id, actor_session_id, previous_owner, new_owner, evidence, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    ("complete_with_evidence", task_id, actor or "unknown", session_id or "",
                     current["owner"], "done", evidence_json, now),
                )
            release_reviews(connection, now)
            # Unblock tasks whose dependencies are now all done; reviews wait for release_reviews.
            for blocked in connection.execute(
                "SELECT task_id, depends_on FROM tasks WHERE status = 'blocked' AND blocked_reason IS NOT ? "
                "AND NOT EXISTS (SELECT 1 FROM exclusive_git WHERE integration=tasks.task_id)",
                (REVIEW_WAIT,),
            ).fetchall():
                dependencies = json.loads(blocked["depends_on"] or "[]")
                if dependencies:
                    placeholders = ",".join("?" * len(dependencies))
                    done_count = connection.execute(
                        f"SELECT COUNT(*) FROM tasks WHERE task_id IN ({placeholders}) AND status = 'done'",
                        tuple(dependencies),
                    ).fetchone()[0]
                    if done_count != len(dependencies):
                        continue
                connection.execute(
                    "UPDATE tasks SET status = 'pending', blocked_reason = NULL, updated_at = ? "
                    "WHERE task_id = ? AND status = 'blocked'",
                    (now, blocked["task_id"]),
                )
            return row

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def release_if_idle(self, task_id: str) -> bool:
        """Free the task when its latest attempt is not still running."""
        rows = await self._db.conn.execute_fetchall(
            "SELECT state FROM runtime_attempts WHERE task_id = ? ORDER BY updated_at DESC LIMIT 1",
            (task_id,),
        )
        if rows and rows[0]["state"] == "started":
            return False
        await self.release(task_id)
        return True

    async def abandoned_claims(self, cutoff: datetime) -> list[tuple[str, str, str]]:
        """(task_id, owner, updated_at) of claims untouched since cutoff whose owner holds no live lock."""
        rows = await self._db.conn.execute_fetchall(
            """SELECT task_id, owner, updated_at FROM tasks t
               WHERE status = 'in_progress' AND owner != 'free' AND updated_at < ?
               AND NOT EXISTS (SELECT 1 FROM locks l WHERE l.locked_by = t.owner AND l.expires_at > ?)""",
            (cutoff.isoformat(), time.time()),
        )
        return [(row["task_id"], row["owner"], row["updated_at"]) for row in rows]

    async def expire_claim(self, task_id: str, owner: str, updated_at: str) -> bool:
        """Free an abandoned claim unless it changed meanwhile or an attempt is still running."""
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> bool:
            latest = connection.execute(
                "SELECT state FROM runtime_attempts WHERE task_id = ? ORDER BY updated_at DESC LIMIT 1",
                (task_id,),
            ).fetchone()
            if latest is not None and latest["state"] == "started":
                return False
            audit = connection.execute(
                """INSERT INTO audit_log
                   (action, task_id, actor_agent_id, actor_session_id, previous_owner, new_owner, created_at)
                   SELECT 'claim_expired', task_id, 'hub', 'hub', owner, 'free', ? FROM tasks
                   WHERE task_id = ? AND owner = ? AND status = 'in_progress' AND updated_at = ?""",
                (now, task_id, owner, updated_at),
            )
            if audit.rowcount == 0:
                return False
            # A claim requires every dependency done, so the task is ready again.
            connection.execute(
                "UPDATE tasks SET owner = 'free', status = 'pending', updated_at = ? WHERE task_id = ?",
                (now, task_id),
            )
            return True

        return bool(await self._db.transaction(transaction))

    async def release(self, task_id: str) -> None:
        """Return an in-progress task to the free pool after a launch that did not finish."""
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> None:
            connection.execute(
                """UPDATE tasks SET status = 'pending', owner = 'free', updated_at = ?
                   WHERE task_id = ? AND status = 'in_progress'""",
                (now, task_id),
            )

        await self._db.transaction(transaction)

    async def finish_integration(self, task_id: str) -> Task | None:
        """Mark a merged integration done from any status other than done."""
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> Any:
            return connection.execute(
                """UPDATE tasks SET status = 'done', blocked_reason = NULL, updated_at = ?
                   WHERE task_id = ? AND status != 'done' RETURNING *""",
                (now, task_id),
            ).fetchone()

        row = await self._db.transaction(transaction)
        if row is not None:
            return self._row_to_task(row)
        return await self.get(task_id)

    async def get_evidence(self, task_id: str) -> list[dict[str, Any]]:
        rows = await self._db.conn.execute_fetchall(
            """SELECT action, actor_agent_id, actor_session_id, previous_owner, new_owner, evidence, created_at
               FROM audit_log
               WHERE task_id = ? AND evidence IS NOT NULL AND action NOT IN ('exclusive_verdict', 'exclusive_replay')
               ORDER BY audit_id DESC""",
            (task_id,),
        )
        results = []
        for r in rows:
            raw_ev = r["evidence"] if hasattr(r, "keys") else r[5]
            parsed = json.loads(raw_ev) if isinstance(raw_ev, str) else raw_ev
            results.append({
                "action": r["action"] if hasattr(r, "keys") else r[0],
                "actor_agent_id": r["actor_agent_id"] if hasattr(r, "keys") else r[1],
                "actor_session_id": r["actor_session_id"] if hasattr(r, "keys") else r[2],
                "previous_owner": r["previous_owner"] if hasattr(r, "keys") else r[3],
                "new_owner": r["new_owner"] if hasattr(r, "keys") else r[4],
                "evidence": parsed,
                "created_at": r["created_at"] if hasattr(r, "keys") else r[6],
            })
        return results

    async def submit_review(self, task_id: str, actor: str | None = None) -> Task | None:
        """Move owned work to the serialized integration queue."""
        now = datetime.now(timezone.utc).isoformat()
        condition = " AND owner = ?" if actor else ""
        params = (now, task_id, actor) if actor else (now, task_id)
        def transaction(connection: sqlite3.Connection) -> Any:
            row = connection.execute(
                "UPDATE tasks SET status = 'in_review', updated_at = ? "
                "WHERE task_id = ? AND status = 'in_progress'"
                + condition + " RETURNING *",
                params,
            ).fetchone()
            if row is not None:
                release_reviews(connection, now)
            return row

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def hold_for_review(self, task_id: str, implementation_ids: list[str]) -> None:
        """Make a review depend on these implementations and wait until all are submitted."""
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> None:
            row = connection.execute(
                "SELECT depends_on, independent_from FROM tasks WHERE task_id = ?", (task_id,),
            ).fetchone()
            if row is None:
                return
            depends = json.loads(row[0] or "[]")
            independent = json.loads(row[1] or "[]")
            depends += [i for i in implementation_ids if i not in depends]
            independent += [i for i in implementation_ids if i not in independent]
            # Reviews already submitted or done, or blocked for another reason, keep their state.
            connection.execute(
                "UPDATE tasks SET depends_on = ?, independent_from = ?, updated_at = ?,"
                " status = CASE WHEN status IN ('in_progress', 'pending') THEN 'blocked' ELSE status END,"
                " blocked_reason = CASE WHEN status IN ('in_progress', 'pending') THEN ? ELSE blocked_reason END"
                " WHERE task_id = ?",
                (json.dumps(depends), json.dumps(independent), now, REVIEW_WAIT, task_id),
            )
            release_reviews(connection, now)

        await self._db.transaction(transaction)

    async def block(self, task_id: str, reason: str | None = None, actor: str | None = None) -> Task | None:
        """Mark a task as blocked. A named actor must own it; admins pass no actor."""
        now = datetime.now(timezone.utc).isoformat()
        condition = " AND owner = ?" if actor else ""
        params = (reason, now, task_id, actor) if actor else (reason, now, task_id)

        def transaction(connection: sqlite3.Connection) -> Any:
            return connection.execute(
                "UPDATE tasks SET status = 'blocked', blocked_reason = ?, updated_at = ? "
                "WHERE task_id = ? AND status != 'done'"
                + condition + " RETURNING *",
                params,
            ).fetchone()

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def lock_files(self, task_id: str, paths: list[str], actor: str | None = None) -> Task | None:
        now = datetime.now(timezone.utc).isoformat()
        condition = " AND owner = ? AND status != 'done'" if actor else ""
        params = (json.dumps(paths), now, task_id)
        if actor:
            params += (actor,)
        def transaction(connection: sqlite3.Connection) -> Any:
            return connection.execute(
                "UPDATE tasks SET locked_files = ?, updated_at = ? WHERE task_id = ?"
                + condition + " RETURNING *",
                params,
            ).fetchone()

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def transfer(
        self, task_id: str, new_owner: str, *, actor: str, session_id: str,
        require_owner: bool = False,
    ) -> Task | None:
        """Transfer a nonterminal task and audit it in one SQLite transaction.

        Mutation and audit commit together on a dedicated connection.
        """
        now = datetime.now(timezone.utc).isoformat()
        condition = "task_id = ? AND status != 'done'"
        params = (task_id,)
        if require_owner:
            condition += " AND owner = ?"
            params += (actor,)
        action = "handoff" if require_owner else "reassign"

        def transaction(connection: sqlite3.Connection) -> Any:
            exclusive_review = connection.execute(
                "SELECT 1 FROM exclusive_mandates WHERE review=?", (task_id,),
            ).fetchone()
            if exclusive_review:
                if require_owner or new_owner == "free" or not connection.execute(
                    "SELECT 1 FROM sessions WHERE session_id=? AND agent_id=? AND role='admin' "
                    "AND revoked=0 AND expires_at>?", (session_id, actor, time.time()),
                ).fetchone():
                    return None
            audit = connection.execute(
                """INSERT INTO audit_log
                (action, task_id, actor_agent_id, actor_session_id, previous_owner, new_owner, created_at)
                SELECT ?, task_id, ?, ?, owner, ?, ? FROM tasks WHERE """ + condition,
                (action, actor, session_id, new_owner, now) + params,
            )
            if audit.rowcount == 0:
                return None

            if exclusive_review:
                status = ""
            elif new_owner == "free":
                dep_rows = connection.execute("SELECT depends_on FROM tasks WHERE task_id = ?", (task_id,)).fetchall()
                is_blocked = False
                if dep_rows and dep_rows[0][0]:
                    deps = json.loads(dep_rows[0][0])
                    if deps:
                        placeholders = ",".join("?" * len(deps))
                        c = connection.execute(
                            f"SELECT COUNT(*) FROM tasks WHERE task_id IN ({placeholders}) AND status = 'done'",
                            tuple(deps),
                        ).fetchone()[0]
                        if c < len(deps):
                            is_blocked = True
                status = ", status = 'blocked'" if is_blocked else ", status = 'pending'"
            else:
                status = ", status = 'in_progress'"

            rows = connection.execute(
                "UPDATE tasks SET owner = ?, updated_at = ?" + status
                + " WHERE " + condition + " RETURNING *",
                (new_owner, now) + params,
            ).fetchall()
            return rows[0]

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    async def unlock_files(self, task_id: str) -> Task | None:
        now = datetime.now(timezone.utc).isoformat()

        def transaction(connection: sqlite3.Connection) -> Any:
            return connection.execute(
                """UPDATE tasks SET locked_files = '[]', updated_at = ?
                   WHERE task_id = ? RETURNING *""",
                (now, task_id),
            ).fetchone()

        row = await self._db.transaction(transaction)
        return self._row_to_task(row) if row is not None else None

    @staticmethod
    def _row_to_task(row: tuple | aiosqlite.Row | dict) -> Task:
        if hasattr(row, "keys") and not isinstance(row, (tuple, list)):
            keys = row.keys()
            task_id = row["task_id"]
            title = row["title"]
            description = row["description"]
            owner = row["owner"]
            status = row["status"]
            locked_files = row["locked_files"]
            created_at = row["created_at"]
            updated_at = row["updated_at"]
            acceptance_raw = row["acceptance_criteria"] if "acceptance_criteria" in keys else "[]"
            test_cmd_raw = row["test_cmd"] if "test_cmd" in keys else None
            depends_on_raw = row["depends_on"] if "depends_on" in keys else "[]"
            operation_key = row["operation_key"] if "operation_key" in keys else None
            requirements_raw = row["requirements"] if "requirements" in keys else "[]"
            independent_raw = row["independent_from"] if "independent_from" in keys else "[]"
            blocked_reason = row["blocked_reason"] if "blocked_reason" in keys else None
        else:
            task_id = row[0]
            title = row[1]
            description = row[2]
            owner = row[3]
            status = row[4]
            locked_files = row[5]
            created_at = row[6]
            updated_at = row[7]
            acceptance_raw = row[8] if len(row) > 8 else "[]"
            test_cmd_raw = row[9] if len(row) > 9 else None
            depends_on_raw = row[10] if len(row) > 10 else "[]"
            operation_key = row[11] if len(row) > 11 else None
            requirements_raw = row[12] if len(row) > 12 else "[]"
            independent_raw = row[13] if len(row) > 13 else "[]"
            blocked_reason = None

        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        if isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)

        acceptance_criteria = json.loads(acceptance_raw) if isinstance(acceptance_raw, str) else (acceptance_raw or [])
        if isinstance(test_cmd_raw, str):
            try:
                parsed = json.loads(test_cmd_raw)
                test_cmd = parsed if isinstance(parsed, list) else [str(parsed)]
            except Exception:
                test_cmd = [test_cmd_raw]
        else:
            test_cmd = test_cmd_raw

        depends_on = json.loads(depends_on_raw) if isinstance(depends_on_raw, str) else (depends_on_raw or [])
        requirements = json.loads(requirements_raw) if isinstance(requirements_raw, str) else (requirements_raw or [])
        independent_from = json.loads(independent_raw) if isinstance(independent_raw, str) else (independent_raw or [])
        locked = json.loads(locked_files) if isinstance(locked_files, str) else (locked_files or [])

        return Task(
            task_id=task_id,
            title=title,
            description=description,
            owner=owner,
            status=TaskStatus(status),
            locked_files=locked,
            acceptance_criteria=acceptance_criteria,
            test_cmd=test_cmd,
            depends_on=depends_on,
            requirements=requirements,
            independent_from=independent_from,
            blocked_reason=blocked_reason,
            operation_key=operation_key,
            created_at=created_at,
            updated_at=updated_at,
        )
