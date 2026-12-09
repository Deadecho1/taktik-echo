"""Every Reddit device run goes through one driver, and the foundation run passes only on Home."""

import json
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import pytest
from unit.social_media.reddit.home import ACCOUNT, home_replay
from unit.social_media.reddit.replay import LAUNCHER, MANIFEST, Replay, xml

from scripts.eval import reddit_validation
from scripts.eval.reddit_validation import (
    LocalConfig,
    check_reservations,
    locks_released,
    select_keyboard,
    validate,
)
from taktik.core.shared.phone_interaction import Result, Status
from taktik.core.shared.phone_interaction.locks import exclusive

SERIAL = "fixture-run"
KEYBOARD = "user/.Keyboard"
FOUNDATION = ["stop", "launch", "home", "snapshot"]


class Host:
    """The read-only adb questions, answered by the test."""

    def __init__(self, keyboards=(KEYBOARD, KEYBOARD)):
        self.keyboards = list(keyboards)

    def device(self, serial):
        return {"ro.product.model": "fixture phone", "app_version": "fixture"}

    def keyboard(self, serial):
        return self.keyboards.pop(0)


class Connections(list):
    def __init__(self, replay):
        super().__init__()
        self.replay = replay

    def __call__(self, serial):
        self.append(serial)
        return self.replay.phone


def local(tmp_path, databases=()):
    return LocalConfig(SERIAL, (tmp_path / "account.lock",), tuple(databases))


def run(replay, tmp_path, *, workflow="foundation", config=None, host=None, **options):
    connect = Connections(replay)
    record = validate(
        config or local(tmp_path),
        workflow,
        tmp_path / "run",
        seconds=options.pop("seconds", 300),
        host=host or Host(),
        connect=connect,
        **options,
    )
    return record, connect


def outcomes(record):
    return {step["step"]: step["status"] for step in record["steps"]}


def controller(tmp_path, personas=(), jobs=()):
    path = tmp_path / "control.sqlite3"
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE personas (name TEXT, device TEXT, enabled INTEGER)")
        db.execute("CREATE TABLE jobs (persona TEXT, status TEXT)")
        db.executemany("INSERT INTO personas VALUES (?, ?, ?)", personas)
        db.executemany("INSERT INTO jobs VALUES (?, ?)", jobs)
        db.commit()
    return path


def test_the_foundation_run_passes_with_every_step_logged_and_pictured(tmp_path):
    replay = Replay()
    replay.loading_seconds = 3
    record, _ = run(replay, tmp_path)
    assert record["status"] == "passed", record
    assert outcomes(record) == dict.fromkeys(FOUNDATION, "passed")
    assert all(
        (tmp_path / "run" / step["screenshot"]).is_file() for step in record["steps"]
    )
    assert (
        record["cleanup"] and record["keyboard_restored"] and record["locks_released"]
    )
    assert record["cleanup_result"] == {"status": "success", "detail": ""}
    assert len(record["revision"]) == 40
    assert json.loads((tmp_path / "run" / "run.json").read_text()) == record


def test_the_foundation_run_stops_reddit_and_launches_its_catalog_entry(tmp_path):
    replay = Replay()
    record, _ = run(replay, tmp_path)
    package, activity = MANIFEST["package"], MANIFEST["activity"]
    assert replay.stops == [package]
    assert replay.launches == [(package, activity)]
    assert record["steps"][0]["foreground"] == LAUNCHER
    assert not (replay.taps or replay.gestures)
    assert replay.keys == ["home"]


def test_home_is_waited_for_through_the_loading_screen_and_snapshotted(tmp_path):
    replay = Replay()
    replay.loading_seconds = 3
    record, _ = run(replay, tmp_path)
    home = record["steps"][2]
    assert home["posts"] == 2 and home["polls"] == 3
    assert record["steps"][3]["stem"] == "000-home"
    assert (tmp_path / "run" / "000-home.xml").read_text(encoding="utf-8") == xml(
        "home"
    )


def test_a_home_that_never_loads_fails_the_run_without_a_snapshot(tmp_path):
    replay = Replay()
    replay.loading_seconds = float("inf")
    record, _ = run(replay, tmp_path)
    assert record["status"] == "failed"
    assert outcomes(record) == {
        "stop": "passed",
        "launch": "passed",
        "home": "failed",
    }
    home = record["steps"][2]
    assert home["posts"] == 0 and home["polls"] == reddit_validation.HOME_POLLS
    assert "Home showed no post" in record["failure"]
    capture = json.loads((tmp_path / "run" / "result.json").read_text())
    assert capture["error"] == record["failure"]
    assert not list((tmp_path / "run").glob("000-*"))
    assert record["cleanup"] and record["locks_released"]


def test_reddit_that_does_not_come_to_the_front_fails_the_home_wait(tmp_path):
    replay = Replay()
    replay.app_start = lambda package, activity=None: None
    record, _ = run(replay, tmp_path)
    assert outcomes(record)["home"] == "failed"
    assert record["steps"][2]["foreground"] == LAUNCHER
    assert "snapshot" not in outcomes(record)


def test_reddit_in_front_on_another_activity_is_not_home(tmp_path):
    replay = Replay()
    replay.activity = "com.reddit.frontpage.PostDetailActivity"
    record, _ = run(replay, tmp_path)
    home = record["steps"][2]
    assert home["status"] == "failed" and home["posts"] == 0
    assert "snapshot" not in outcomes(record)
    assert not list((tmp_path / "run").glob("000-*"))


def test_reddit_still_in_front_after_the_stop_fails_the_run_before_the_launch(tmp_path):
    replay = Replay()
    replay.app_stop = lambda package: None
    record, _ = run(replay, tmp_path)
    assert outcomes(record) == {"stop": "failed"}
    assert record["failure"] == "StepFailed: Reddit is still in front after the stop."
    assert not replay.launches


def test_a_session_that_ends_mid_run_still_leaves_its_log(tmp_path):
    replay = Replay()
    replay.loading_seconds = float("inf")
    replay.now = time.monotonic()
    record, _ = run(replay, tmp_path, seconds=10)
    assert outcomes(record)["home"] == "failed"
    assert record["failure"] == "SessionExpired: Phone session deadline reached."
    assert record["steps"][2]["screenshot"] == "unavailable: SessionExpired"
    assert record["cleanup"] and record["status"] == "failed"


def test_a_wrong_build_refuses_the_session_and_the_log_names_it(tmp_path):
    replay = Replay()
    replay.version_name = "2026.48.3"
    record, _ = run(replay, tmp_path)
    assert record["status"] == "failed" and record["steps"] == []
    assert "requires 2026.48.2" in record["failure"]
    assert record["cleanup"] and record["locks_released"]
    assert not (replay.stops or replay.launches)


def test_a_reserved_phone_is_refused_before_connecting(tmp_path):
    database = controller(tmp_path, personas=[("persona", SERIAL, 1)])
    record, connect = run(Replay(), tmp_path, config=local(tmp_path, [database]))
    assert not connect
    assert record["status"] == "failed" and record["cleanup_result"] is None
    assert "reserved by a controller" in record["failure"]
    assert (tmp_path / "run" / "run.json").is_file()


def test_a_busy_account_lock_refuses_the_run_before_connecting(tmp_path):
    with exclusive(tmp_path / "account.lock", "another run"):
        record, connect = run(Replay(), tmp_path)
    assert not connect
    assert "already in use" in record["failure"]


def test_a_cleanup_that_did_not_succeed_fails_a_run_whose_steps_passed(tmp_path):
    replay = Replay()
    replay.phone.close = lambda: Result(Status.UNCERTAIN, detail="fixture home failed")
    record, _ = run(replay, tmp_path)
    assert set(outcomes(record).values()) == {"passed"}
    assert record["cleanup_result"]["status"] == "uncertain"
    assert "fixture home failed" in record["failure"]
    assert not record["cleanup"] and record["status"] == "failed"


def test_a_lock_still_held_after_the_session_is_reported(tmp_path):
    config = local(tmp_path)
    assert locks_released(config)
    with exclusive(config.account_locks[0], "a lock the session kept"):
        assert not locks_released(config)


def test_a_keyboard_not_given_back_fails_a_run_whose_steps_passed(tmp_path):
    host = Host(keyboards=(KEYBOARD, "com.example/.OtherKeyboard"))
    record, _ = run(Replay(), tmp_path, host=host)
    assert set(outcomes(record).values()) == {"passed"}
    assert not record["keyboard_restored"] and record["status"] == "failed"


def test_a_workflow_that_enters_text_selects_the_keyboard_first(tmp_path, monkeypatch):
    replay = Replay()
    selected = []
    replay.phone.select_keyboard = lambda: (
        selected.append(True) or Result(Status.SUCCESS)
    )

    def typing(run):
        select_keyboard(run)
        run.step("type", lambda: {"selected": bool(selected)})

    monkeypatch.setitem(reddit_validation.WORKFLOWS, "typing", typing)
    record, _ = run(replay, tmp_path, workflow="typing")
    assert [step["step"] for step in record["steps"]] == ["keyboard", "type"]
    assert record["steps"][1]["selected"] and record["status"] == "passed"


def test_an_earlier_run_folder_is_never_overwritten(tmp_path):
    (tmp_path / "run").mkdir()
    with pytest.raises(FileExistsError):
        run(Replay(), tmp_path, host=Host(keyboards=()))
    assert list((tmp_path / "run").iterdir()) == []


def test_the_log_names_no_account_and_no_post_text(tmp_path):
    record, _ = run(Replay(), tmp_path)
    log = json.dumps(record)
    assert "fixture_account" not in log and "fixture_sub" not in log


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
    check_reservations(SERIAL, [controller(tmp_path, personas, jobs)])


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
        check_reservations(SERIAL, [controller(tmp_path, personas, jobs)])


def test_a_missing_reservation_database_refuses_the_phone(tmp_path):
    with pytest.raises(sqlite3.OperationalError):
        check_reservations(SERIAL, [tmp_path / "missing.sqlite3"])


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


HOME = ["start", "observe", "advance-1", "advance-2", "advance-3", "leave", "recover"]


def home_run(tmp_path, replay=None, *, account=ACCOUNT):
    config = LocalConfig(SERIAL, (tmp_path / "account.lock",), (), account)
    return run(
        replay or home_replay(),
        tmp_path,
        workflow="home",
        config=config,
        advances=3,
    )


def test_the_home_run_starts_observes_advances_leaves_and_recovers(tmp_path):
    replay = home_replay()
    record, _ = home_run(tmp_path, replay)

    assert record["status"] == "passed", record
    assert outcomes(record) == dict.fromkeys(HOME, "passed")
    assert replay.taps == ["You", "Home"]
    assert replay.launches == [(MANIFEST["package"], MANIFEST["activity"])]
    assert record["steps"][HOME.index("leave")]["foreground"] == LAUNCHER
    assert all(
        (tmp_path / "run" / step["screenshot"]).is_file() for step in record["steps"]
    )


def test_each_observed_post_is_logged_by_a_hash_of_its_key_with_its_skips(tmp_path):
    record, _ = home_run(tmp_path)
    steps = {step["step"]: step for step in record["steps"]}

    posts = [steps[name]["post"] for name in HOME if "post" in steps[name]]
    assert len(posts) == 5 and all(re.fullmatch(r"[0-9a-f]{12}", p) for p in posts)
    assert len(set(posts[:4])) == 4
    assert steps["observe"]["media_type"] == "image"
    assert steps["advance-1"]["skipped"] == ["app_post"]
    assert steps["advance-2"]["skipped"] == ["promoted"]
    assert steps["advance-3"]["skipped"] == []


def test_the_home_log_names_no_account_and_no_post_text(tmp_path):
    record, _ = home_run(tmp_path)
    log = json.dumps(record)

    assert "fixture_account" not in log and "fixture_sub" not in log
    assert "Fidag" not in log


def test_a_home_run_without_an_account_is_refused_before_connecting(tmp_path):
    record, connect = home_run(tmp_path, account=None)

    assert not connect and record["status"] == "failed"
    assert "account" in record["failure"]


def test_a_start_on_another_account_fails_the_run_and_nothing_more_runs(tmp_path):
    replay = home_replay()
    record, _ = home_run(tmp_path, replay, account="fixture_other")

    assert outcomes(record) == {"start": "failed"}
    assert replay.taps == ["You"]
    assert record["cleanup"] and record["locks_released"]
