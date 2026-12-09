"""A capture refuses a phone a controller reserved, and reads its device values from local JSON."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from scripts.lab.controller_reservations import LocalConfig, check_reservations

SERIAL = "fixture-phone"


def controller(tmp_path, personas=(), jobs=()):
    path = tmp_path / "control.sqlite3"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE personas (name TEXT, device TEXT, enabled INTEGER)")
        db.execute("CREATE TABLE jobs (persona TEXT, status TEXT)")
        db.executemany("INSERT INTO personas VALUES (?, ?, ?)", personas)
        db.executemany("INSERT INTO jobs VALUES (?, ?)", jobs)
        db.commit()
    return path


@pytest.mark.parametrize(
    "personas,jobs",
    [
        ([("persona", SERIAL, 0)], [("persona", "finished")]),
        ([("persona", "another-phone", 1)], [("persona", "active")]),
    ],
)
def test_a_phone_without_an_enabled_persona_or_queued_job_is_free(
    tmp_path, personas, jobs
):
    check_reservations(SERIAL, databases=[controller(tmp_path, personas, jobs)])


@pytest.mark.parametrize(
    "personas,jobs",
    [
        ([("persona", SERIAL, 1)], []),
        ([("persona", SERIAL, 0)], [("persona", "pending")]),
        ([("persona", SERIAL, 0)], [("persona", "active")]),
    ],
)
def test_an_enabled_persona_or_a_queued_job_reserves_the_phone(
    tmp_path, personas, jobs
):
    with pytest.raises(RuntimeError, match="reserved by a controller"):
        check_reservations(SERIAL, databases=[controller(tmp_path, personas, jobs)])


def test_any_reserving_database_refuses_the_phone(tmp_path):
    (tmp_path / "free").mkdir()
    (tmp_path / "reserving").mkdir()
    free = controller(tmp_path / "free", [("persona", SERIAL, 0)])
    reserving = controller(tmp_path / "reserving", [("persona", SERIAL, 1)])
    with pytest.raises(RuntimeError, match="reserved by a controller"):
        check_reservations(SERIAL, databases=[free, reserving])


def test_a_missing_reservation_database_refuses_the_phone(tmp_path):
    missing = tmp_path / "missing.sqlite3"
    with pytest.raises(sqlite3.OperationalError):
        check_reservations(SERIAL, databases=[missing])
    assert not missing.exists()


def test_the_local_configuration_holds_the_device_values_and_maybe_the_account(
    tmp_path,
):
    path = tmp_path / "local.json"
    values = {
        "serial": SERIAL,
        "account_locks": ["account.lock"],
        "reservation_databases": ["control.sqlite3"],
    }
    path.write_text(json.dumps(values))
    assert LocalConfig.load(path) == LocalConfig(
        SERIAL, (Path("account.lock"),), (Path("control.sqlite3"),)
    )
    path.write_text(json.dumps({**values, "account": "someone"}))
    assert LocalConfig.load(path).account == "someone"
    path.write_text(json.dumps({**values, "password": "secret"}))
    with pytest.raises(ValueError, match="holds exactly"):
        LocalConfig.load(path)


def test_a_local_configuration_without_a_reservation_database_is_refused(tmp_path):
    path = tmp_path / "local.json"
    values = {
        "serial": SERIAL,
        "account_locks": ["a.lock"],
        "reservation_databases": [],
    }
    path.write_text(json.dumps(values))
    with pytest.raises(ValueError, match="no reservation database"):
        LocalConfig.load(path)
