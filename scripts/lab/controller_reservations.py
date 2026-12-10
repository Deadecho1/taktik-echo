"""The local device configuration of a pinned capture, and the controller reservation check.

Every platform's capture session (`scripts/lab/pinned_capture.py`) takes a `reservation_check`;
a driver passes `partial(check_reservations, databases=config.reservation_databases)`.

Device-specific values (the serial, the account lock paths, the controller reservation databases
and, for a run that verifies the account, the account's username) come from an ignored local JSON
file, because this repository is public:

    {"serial": "...", "account_locks": ["..."], "reservation_databases": ["..."], "account": "..."}
"""

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

# The controller's schema is not ours: these two queries are the only place that couples to it.
RESERVING_PERSONAS = "SELECT COUNT(*) FROM personas WHERE device=? AND enabled"
QUEUED_JOBS = (
    "SELECT COUNT(*) FROM jobs JOIN personas ON personas.name=jobs.persona "
    "WHERE personas.device=? AND jobs.status IN ('pending','active')"
)


@dataclass(frozen=True)
class LocalConfig:
    """What only the machine that runs the phone knows; never committed."""

    serial: str
    account_locks: tuple[Path, ...]
    reservation_databases: tuple[Path, ...]
    account: str | None = None

    @classmethod
    def load(cls, path):
        values = json.loads(Path(path).read_text(encoding="utf-8"))
        keys = {"serial", "account_locks", "reservation_databases"}
        if not keys <= set(values) <= keys | {"account"}:
            raise ValueError(
                f"The local configuration holds exactly {sorted(keys)}, "
                "and may hold the account."
            )
        if not values["reservation_databases"]:
            raise ValueError(
                "The local configuration names no reservation database, "
                "so the controller check would pass without checking."
            )
        return cls(
            serial=values["serial"],
            account_locks=tuple(map(Path, values["account_locks"])),
            reservation_databases=tuple(map(Path, values["reservation_databases"])),
            account=values.get("account"),
        )


def check_reservations(serial, *, databases):
    """Refuse a phone that a controller has enabled a persona or queued a job for."""
    for database in databases:
        personas, jobs = reservations(serial, database)
        if personas or jobs:
            raise RuntimeError(
                f"The phone is reserved by a controller: {personas} enabled personas, "
                f"{jobs} queued jobs."
            )


def reservations(serial, database):
    """Read-only, so a missing database raises instead of being created empty."""
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        (personas,) = db.execute(RESERVING_PERSONAS, (serial,)).fetchone()
        (jobs,) = db.execute(QUEUED_JOBS, (serial,)).fetchone()
    return personas, jobs
