"""The one driver of every Reddit device run, starting with the foundation run of milestone 1.

A run owns the phone through one capture session of the pinned build
(`scripts/lab/reddit_capture.py`) and plays one workflow as named steps. Every step is logged with
its outcome and a screenshot. The first failed step ends the run as failed: no later step runs,
the Home snapshot included. After the session, the run checks its cleanup, the phone's keyboard
and the released locks, and writes `run.json` next to the capture record.

The log names no account and holds no post text; screenshots and hierarchies show real posts and
stay in the run folder, under ignored local storage.

Device-specific values (the serial, the account lock paths and the controller reservation
databases) come from an ignored local JSON file, because this repository is public:

    {"serial": "...", "account_locks": ["..."], "reservation_databases": ["..."]}

Run from the repository root:

    python -m scripts.eval.reddit_validation --config LOCAL.json --output RUN_FOLDER
"""

import argparse
import json
import shutil
import sqlite3
import time
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from lxml import etree

from scripts.eval.guard_validation import (
    SESSION_ENDED,
    default_keyboard,
    keyboard_restored,
)
from scripts.lab import reddit_capture
from taktik.core.shared.device.apps import get_app_config
from taktik.core.shared.phone_interaction import Phone
from taktik.core.shared.phone_interaction.host import device_details
from taktik.core.shared.phone_interaction.locks import device_lock, exclusive


def catalog_entry(platform):
    entry = get_app_config(platform)
    if entry is None:
        raise LookupError(f"The app catalog has no {platform} entry.")
    return entry


REDDIT = catalog_entry("reddit")
HOME_POLLS = 40
POLL_SECONDS = 1.5
# Until milestone 2 brings the Home reader, Home readiness is read from Reddit's Compose test tags.
HOME_POSTS = (
    '//node[@resource-id="home_screen_surface"]'
    '//node[@resource-id="feed_lazy_column"]'
    '//node[@resource-id="post_unit"]'
)
RESERVING_PERSONAS = "SELECT COUNT(*) FROM personas WHERE device=? AND enabled"
QUEUED_JOBS = (
    "SELECT COUNT(*) FROM jobs JOIN personas ON personas.name=jobs.persona "
    "WHERE personas.device=? AND jobs.status IN ('pending','active')"
)


class RunFailed(AssertionError):
    """The phone did not show what the step expects."""

    def __init__(self, message, **detail):
        super().__init__(message)
        self.detail = detail


def expect(condition, message, **detail):
    if not condition:
        raise RunFailed(message, **detail)


@dataclass(frozen=True)
class LocalConfig:
    """What only the machine that runs the phone knows; never committed."""

    serial: str
    account_locks: tuple[Path, ...]
    reservation_databases: tuple[Path, ...]

    @classmethod
    def load(cls, path):
        values = json.loads(Path(path).read_text(encoding="utf-8"))
        keys = {"serial", "account_locks", "reservation_databases"}
        if set(values) != keys:
            raise ValueError(f"The local configuration holds exactly {sorted(keys)}.")
        if not values["reservation_databases"]:
            raise ValueError(
                "The local configuration names no reservation database, "
                "so the controller check would pass without checking."
            )
        return cls(
            serial=values["serial"],
            account_locks=tuple(map(Path, values["account_locks"])),
            reservation_databases=tuple(map(Path, values["reservation_databases"])),
        )


def check_reservations(serial, databases):
    """Refuse a phone that a controller has enabled a persona or queued a job for."""
    for database in databases:
        uri = Path(database).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            (personas,) = db.execute(RESERVING_PERSONAS, (serial,)).fetchone()
            (jobs,) = db.execute(QUEUED_JOBS, (serial,)).fetchone()
        if personas or jobs:
            raise RuntimeError(
                f"The phone is reserved by a controller: {personas} enabled personas, "
                f"{jobs} queued jobs."
            )


class AdbHost:
    """Read-only adb questions asked outside the session."""

    def __init__(self, adb=None):
        self.adb = adb or shutil.which("adb")

    def device(self, serial):
        properties, app_version = device_details(self.adb, serial, REDDIT["package"])
        return {**properties, "app_version": app_version}

    def keyboard(self, serial):
        return default_keyboard(serial)


class RedditRun:
    """The steps of one workflow on an open capture session."""

    def __init__(self, capture):
        self.capture = capture
        self.phone = capture.phone
        self.steps = []
        self.failure = None
        self._began = time.monotonic()

    def play(self, workflow):
        try:
            if workflow.enters_text:
                self.step("keyboard", lambda: select_keyboard(self.phone))
            workflow.play(self)
        except BaseException as error:  # noqa: BLE001 - the run log must name any stop
            self.failure = f"{type(error).__name__}: {error}"

    def step(self, name, operation):
        """Run one step; its operation returns the detail the log keeps."""
        entry = {"step": name, "elapsed": round(time.monotonic() - self._began, 1)}
        self.steps.append(entry)
        try:
            entry.update(operation() or {}, status="passed")
        except BaseException as error:
            entry.update(
                getattr(error, "detail", {}),
                status="failed",
                error=f"{type(error).__name__}: {error}",
            )
            raise
        finally:
            entry["screenshot"] = self._screenshot(len(self.steps), name)

    def _screenshot(self, number, name):
        filename = f"step-{number:02}-{name}.png"
        try:
            self.phone.read("screenshot").save(self.capture.output / filename)
        except (Exception, *SESSION_ENDED) as error:  # noqa: BLE001 - never hides the step
            return f"unavailable: {type(error).__name__}"
        return filename


def select_keyboard(phone):
    # Selected before any field is focused; the session's cleanup gives the phone its own back.
    phone.select_keyboard().require()


def stop_reddit(phone):
    phone.command("stop", REDDIT["package"]).require()
    phone.wait(REDDIT["stop_wait"], purpose="readiness")
    foreground = phone.read("app").get("package")
    expect(
        foreground != REDDIT["package"],
        "Reddit is still in front after the stop.",
        foreground=foreground,
    )
    return {"foreground": foreground}


def launch_reddit(phone):
    phone.command("launch", (REDDIT["package"], REDDIT["activity"])).require()
    return {"activity": REDDIT["activity"]}


def home_posts(hierarchy):
    return len(etree.fromstring(hierarchy.encode("utf-8")).xpath(HOME_POSTS))


def home_state(phone):
    app = phone.read("app")
    in_front = (app.get("package"), app.get("activity")) == (
        REDDIT["package"],
        REDDIT["activity"],
    )
    posts = home_posts(phone.read("hierarchy")) if in_front else 0
    return {"foreground": app.get("package"), "posts": posts}


def wait_for_home(phone, polls=HOME_POLLS):
    """Home is ready once Reddit's launcher activity is in front and its feed shows a post."""
    state, made = home_state(phone), 1
    while not state["posts"] and made < polls:
        phone.wait(POLL_SECONDS, purpose="readiness")
        state, made = home_state(phone), made + 1
    state["polls"] = made
    expect(state["posts"], f"Home showed no post within {polls} polls.", **state)
    return state


def snapshot_home(capture):
    capture.snapshot("home")
    return {"stem": capture.record["steps"][-1]["stem"]}


def foundation(run):
    """From a stopped app to the Home feed, read-only: no tap, no gesture, no text."""
    run.step("stop", lambda: stop_reddit(run.phone))
    run.step("launch", lambda: launch_reddit(run.phone))
    run.step("home", lambda: wait_for_home(run.phone))
    run.step("snapshot", lambda: snapshot_home(run.capture))


@dataclass(frozen=True)
class Workflow:
    play: Callable
    enters_text: bool


WORKFLOWS = {"foundation": Workflow(foundation, enters_text=False)}


def locks_released(config):
    try:
        with device_lock(config.serial):
            for path in config.account_locks:
                with exclusive(path, "Reddit validation account"):
                    pass
    except RuntimeError:
        return False
    return True


def play_session(config, workflow, output, *, seconds, connect):
    """The run, and the error that ended the session, if any."""
    run, error = None, None
    try:
        with reddit_capture.capture_session(
            config.serial,
            output,
            account_locks=config.account_locks,
            reservation_check=lambda serial: check_reservations(
                serial, config.reservation_databases
            ),
            seconds=seconds,
            connect=connect,
        ) as capture:
            run = RedditRun(capture)
            run.play(workflow)
    except (Exception, KeyboardInterrupt) as stop:  # noqa: BLE001 - the log names it
        error = f"{type(stop).__name__}: {stop}"
    return run, error


def capture_record(output):
    """The record the session saved after its cleanup; none when it ended before connecting."""
    path = output / "result.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def session_checks(config, host, keyboard_before, cleanup):
    """What must hold once the session is over, whatever its steps did."""
    return {
        "cleanup": bool(cleanup) and cleanup["status"] == "success",
        "keyboard_restored": keyboard_restored(
            keyboard_before, host.keyboard(config.serial)
        ),
        "locks_released": locks_released(config),
    }


def validate(
    config, workflow_name, output, *, seconds, host=None, connect=Phone.connect
):
    output = Path(output)
    if output.exists():
        raise FileExistsError(f"{output} holds an earlier run; name a new run folder.")
    host = host or AdbHost()
    began = time.monotonic()
    record = {"workflow": workflow_name, "device": host.device(config.serial)}
    keyboard_before = host.keyboard(config.serial)
    run, session_error = play_session(
        config, WORKFLOWS[workflow_name], output, seconds=seconds, connect=connect
    )
    capture = capture_record(output)
    cleanup = capture["cleanup"] if capture else None
    checks = session_checks(config, host, keyboard_before, cleanup)
    passed = run is not None and run.failure is None and not session_error
    record.update(
        revision=capture["revision"] if capture else None,
        seconds=round(time.monotonic() - began, 1),
        steps=run.steps if run else [],
        failure=run.failure if run else None,
        session_error=session_error,
        cleanup_result=cleanup,
        **checks,
        status="passed" if passed and all(checks.values()) else "failed",
    )
    output.mkdir(parents=True, exist_ok=True)
    (output / "run.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--config", required=True, help="The ignored local JSON file.")
    parser.add_argument("--workflow", choices=sorted(WORKFLOWS), default="foundation")
    parser.add_argument(
        "--output",
        required=True,
        help="A new run folder, such as tests/smoke/reddit-plan/1-foundation/run-05.",
    )
    parser.add_argument("--seconds", type=int, default=300)
    args = parser.parse_args()
    record = validate(
        LocalConfig.load(args.config),
        args.workflow,
        args.output,
        seconds=args.seconds,
    )
    for step in record["steps"]:
        print(step["status"], step["step"], step.get("error", ""))
    if record["session_error"]:
        print(record["session_error"])
    print(record["status"])
    raise SystemExit(record["status"] != "passed")


if __name__ == "__main__":
    main()
