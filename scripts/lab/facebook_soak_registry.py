"""Durable candidate ownership for Facebook soak validation workers.

Finding a candidate never validates it. Only its claimed worker may record a
validation result, and ownership survives unsuccessful or incomplete results.
"""

import json
import os
import sqlite3
import tempfile
from contextlib import contextmanager
from pathlib import Path

CASES = (
    "long_caption",
    "shared_post",
    "gallery",
    "reels_photo",
    "search_posts",
    "no_results",
    "sponsored",
)
FINISH_STATUSES = ("validated", "needs_evidence", "failed")


def _check_case(case):
    if case not in CASES:
        raise ValueError(f"Unknown Facebook soak case: {case!r}")


def _check_owner(owner):
    if not isinstance(owner, str) or not owner.strip():
        raise ValueError("A worker owner must be a nonempty string.")


def _encode_record(record):
    if not isinstance(record, dict):
        raise TypeError("Evidence and reports must be JSON object dictionaries.")
    return json.dumps(record, sort_keys=True, ensure_ascii=False, allow_nan=False)


class CaseRegistry:
    """Coordinate one worker per case across processes and runner restarts.

    SQLite is authoritative; ``cases.json`` is an atomic status export. Reopen
    the registry to refresh the export after interruption during a mutation.
    """

    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.database_path = self.directory / "cases.sqlite3"
        self.snapshot_path = self.directory / "cases.json"
        with self._transaction() as connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS cases (
                    case_key TEXT PRIMARY KEY,
                    status TEXT NOT NULL CHECK (status IN (
                        'found', 'in_progress', 'validated', 'needs_evidence', 'failed'
                    )),
                    owner TEXT,
                    report TEXT,
                    CHECK (
                        (status = 'found' AND owner IS NULL AND report IS NULL)
                        OR (status != 'found' AND length(trim(owner)) > 0
                            AND owner IS NOT NULL)
                    )
                )""")
            connection.execute("""CREATE TABLE IF NOT EXISTS evidence (
                    id INTEGER PRIMARY KEY,
                    case_key TEXT NOT NULL REFERENCES cases(case_key),
                    payload TEXT NOT NULL,
                    UNIQUE (case_key, payload)
                )""")
            connection.execute("""CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY,
                    case_key TEXT NOT NULL REFERENCES cases(case_key),
                    status TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    UNIQUE (case_key, status, payload)
                )""")
        self._export()

    @contextmanager
    def _transaction(self):
        connection = sqlite3.connect(self.database_path, timeout=30)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def offer(self, case: str, evidence: dict) -> bool:
        """Retain unique evidence; return true only when first finding a case."""
        _check_case(case)
        payload = _encode_record(evidence)
        with self._transaction() as connection:
            inserted = connection.execute(
                "INSERT OR IGNORE INTO cases (case_key, status) VALUES (?, 'found')",
                (case,),
            ).rowcount
            connection.execute(
                "INSERT OR IGNORE INTO evidence (case_key, payload) VALUES (?, ?)",
                (case, payload),
            )
        self._export()
        return bool(inserted)

    def claim(self, case: str, owner: str) -> bool:
        """Claim once, before dispatching a worker; existing owners never expire."""
        _check_case(case)
        _check_owner(owner)
        with self._transaction() as connection:
            changed = connection.execute(
                """UPDATE cases SET status = 'in_progress', owner = ?
                WHERE case_key = ? AND status = 'found' AND owner IS NULL""",
                (owner, case),
            ).rowcount
        self._export()
        return bool(changed)

    def finish(self, case: str, owner: str, status: str, report: dict) -> bool:
        """Record an owned result without permitting a validated-case downgrade."""
        _check_case(case)
        _check_owner(owner)
        if status not in FINISH_STATUSES:
            raise ValueError(f"Invalid worker result status: {status!r}")
        payload = _encode_record(report)
        with self._transaction() as connection:
            changed = connection.execute(
                """UPDATE cases SET status = ?, report = ?
                WHERE case_key = ? AND owner = ?
                    AND (status != 'validated' OR ? = 'validated')""",
                (status, payload, case, owner, status),
            ).rowcount
            if changed:
                connection.execute(
                    """INSERT OR IGNORE INTO reports (case_key, status, payload)
                    VALUES (?, ?, ?)""",
                    (case, status, payload),
                )
        self._export()
        return bool(changed)

    def release_claim(self, case: str, owner: str) -> bool:
        """Release only after a definite spawn failure, never after dispatch.

        The caller must know no worker started. A result of any kind permanently
        rules out releasing the claim, including incomplete validation results.
        """
        _check_case(case)
        _check_owner(owner)
        with self._transaction() as connection:
            changed = connection.execute(
                """UPDATE cases SET status = 'found', owner = NULL
                WHERE case_key = ? AND owner = ? AND status = 'in_progress'
                    AND NOT EXISTS (
                        SELECT 1 FROM reports WHERE reports.case_key = cases.case_key
                    )""",
                (case, owner),
            ).rowcount
        self._export()
        return bool(changed)

    @staticmethod
    def _snapshot(connection):
        result = {
            case: {
                "status": "not_found",
                "owner": None,
                "evidence": [],
                "report": None,
                "report_history": [],
            }
            for case in CASES
        }
        for row in connection.execute("SELECT * FROM cases"):
            result[row["case_key"]].update(
                status=row["status"],
                owner=row["owner"],
                report=json.loads(row["report"]) if row["report"] else None,
            )
        for row in connection.execute("SELECT * FROM evidence ORDER BY id"):
            result[row["case_key"]]["evidence"].append(json.loads(row["payload"]))
        for row in connection.execute("SELECT * FROM reports ORDER BY id"):
            result[row["case_key"]]["report_history"].append(
                {"status": row["status"], "report": json.loads(row["payload"])}
            )
        return result

    def snapshot(self) -> dict:
        """Read one consistent committed snapshot, including missing cases."""
        with self._transaction() as connection:
            return self._snapshot(connection)

    def all_validated(self) -> bool:
        return all(case["status"] == "validated" for case in self.snapshot().values())

    def _export(self):
        # Hold the database lock through replacement so concurrent exports cannot
        # overwrite newer state with an older snapshot after a writer commits.
        with self._transaction() as connection:
            payload = (
                json.dumps(self._snapshot(connection), indent=2, ensure_ascii=False)
                + "\n"
            )
            temporary_path = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self.directory,
                    prefix=".cases-",
                    suffix=".json",
                    delete=False,
                ) as temporary:
                    temporary_path = Path(temporary.name)
                    temporary.write(payload)
                    temporary.flush()
                    os.fsync(temporary.fileno())
                os.replace(temporary_path, self.snapshot_path)
                directory_fd = os.open(self.directory, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            finally:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)
