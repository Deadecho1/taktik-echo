"""Bounded physical run of the content comparison guard: observe, a restored Like, advance.

Every step is logged with its outcome and a screenshot, so a pull request can show the run.
The log holds hashes of post keys, never post text.
Screenshots, and the screen hierarchy of a failed step, show real posts and stay next to it on disk.
"""

import argparse
import json
import shutil
import time
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from importlib import import_module
from pathlib import Path

from taktik.core.shared.browsing import PlatformError
from taktik.core.shared.input import taktik_keyboard as keyboard
from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    Phone,
    SessionExpired,
    Status,
)
from taktik.core.shared.phone_interaction.host import device_details
from taktik.core.shared.phone_interaction.locks import device_lock

# Neither is an Exception, and after one of them every further phone read raises it again.
SESSION_ENDED = (InteractionCancelled, SessionExpired)


class Unexpected(AssertionError):
    """The device did something the guard contract does not allow."""


def expect(condition, message):
    if not condition:
        raise Unexpected(message)


@dataclass(frozen=True)
class Platform:
    browser: str
    package: str
    liked: Callable
    unlike: Callable


def _x_unlike(browser, observation):
    # XBrowser has no public unlike; the navigator acts on the post the guard just confirmed.
    browser._current(observation)
    browser.browser.set_liked(False)


def _facebook_liked(observation):
    # Any other reaction is neither: the run passes over a post it could not restore.
    return {"none": False, "like": True}.get(observation.post_context.get("reaction"))


PLATFORMS = {
    "x": Platform(
        browser="taktik.core.social_media.x.services.browsing:XBrowser",
        package="com.twitter.android",
        liked=lambda observation: observation.post_context["engagement"]["liked"],
        unlike=_x_unlike,
    ),
    "facebook": Platform(
        browser="taktik.core.social_media.facebook.services.browsing:FacebookBrowser",
        package="com.facebook.katana",
        liked=_facebook_liked,
        unlike=lambda browser, observation: browser.set_liked(observation, False),
    ),
}


def post_key(observation):
    return sha256(observation.source_key.encode()).hexdigest()[:12]


class GuardRun:
    """One pass over the guard contract on a started phone session."""

    def __init__(self, browser, phone, platform, output, *, candidates=8, seek=4):
        self.browser = browser
        self.phone = phone
        self.platform = platform
        self.output = Path(output)
        self.candidates = candidates
        self.seek = seek
        self.steps = []
        self.like_may_remain = False
        self.earlier_decision_accepted = False
        self.failure = None
        self._detail = {}
        self._began = time.monotonic()

    def run(self, account, workflow, target="", **start_options):
        try:
            self._step(
                "start",
                lambda: self._started(account, workflow, target, start_options),
            )
            source = self._step("observe", self._unliked_post)
            current = self._step("new_occurrence", lambda: self._recovered(source))
            liked = self._step("earlier_decision", lambda: self._like(source, current))
            self._step("restore", lambda: self._restore(liked))
            successor = self._step("advance", lambda: self._successor(liked))
            self._step("another_post", lambda: self._discarded(liked, successor))
            self._step("current_decision", self._skip_current)
        except BaseException as error:  # noqa: BLE001 - the run log must name any stop
            self.failure = f"{type(error).__name__}: {error}"
            self._keep_failure_screen()

    def _started(self, account, workflow, target, start_options):
        """Start; an interrupted start gets the one explicit recovery its browser documents."""
        try:
            self.browser.start(account, workflow, target, **start_options)
        except PlatformError as error:
            self._detail = {"interrupted_start": str(error)}
            self.browser.recover()

    @property
    def outcome(self):
        """`incomplete` when nothing went wrong but the observed post was not found again."""
        if self.failure or self.like_may_remain:
            return "failed"
        return "passed" if self.earlier_decision_accepted else "incomplete"

    def _keep_failure_screen(self):
        try:
            (self.output / "failure.xml").write_text(self.phone.read("hierarchy"))
        except (Exception, *SESSION_ENDED):  # noqa: BLE001 - diagnosis only
            return

    def _step(self, name, operation):
        entry = {"step": name, "elapsed": round(time.monotonic() - self._began, 1)}
        self.steps.append(entry)
        try:
            self._detail = {}
            result = operation()
            entry.update(self._detail, status="passed")
            return result
        except BaseException as error:
            entry.update(
                self._detail, status="failed", error=f"{type(error).__name__}: {error}"
            )
            raise
        finally:
            entry["screenshot"] = self._screenshot(len(self.steps), name)

    def _screenshot(self, number, name):
        filename = f"{number:02}-{name}.png"
        try:
            self.phone.read("screenshot").save(self.output / filename)
        except (Exception, *SESSION_ENDED) as error:  # noqa: BLE001 - never hides the step
            return f"unavailable: {type(error).__name__}"
        return filename

    def _unliked_post(self):
        passed_over = []
        for _ in range(self.candidates):
            observation = self.browser.observe()
            liked = self.platform.liked(observation)
            if liked is False:
                self._detail = {
                    "post": post_key(observation),
                    "liked": False,
                    "passed_over": passed_over,
                }
                return observation
            passed_over.append({"post": post_key(observation), "liked": liked})
            self._detail = {"passed_over": passed_over}
            self.browser.advance()
        raise Unexpected(f"No unliked post within {self.candidates} posts.")

    def _recovered(self, source):
        """Recover, then look for the post observed before recovery in the new occurrence."""
        self.browser.recover()
        current = self.browser.observe()
        expect(current.identity != source.identity, "Recovery kept the occurrence.")
        advances = 0
        while current.source_key != source.source_key and advances < self.seek:
            self.browser.advance()
            current = self.browser.observe()
            advances += 1
        self._detail = {
            "post": post_key(current),
            "same_content": current.source_key == source.source_key,
            "advances_after_recovery": advances,
        }
        return current

    def _like(self, source, current):
        """Like through the decision made before recovery, when its post is still selected."""
        accepted = current.source_key == source.source_key
        if accepted:
            target, outcome = source, "accepted: the same post is selected"
        else:
            self._expect_discarded(source, current)
            target, outcome = (
                self._unliked_post(),
                "discarded: another post is selected",
            )
        # Set first: an uncertain outcome raises after the tap may have landed.
        self.like_may_remain = True
        result = self.browser.act("like", target)
        expect(not result.advanced, "The Like moved the feed.")
        after = self.browser.observe()
        expect(after.source_key == target.source_key, "The Like changed the post.")
        expect(self.platform.liked(after) is True, "The Like is not shown.")
        self.earlier_decision_accepted = accepted
        self._detail = {"post": post_key(target), "earlier_decision": outcome}
        return target

    def _restore(self, liked):
        self.platform.unlike(self.browser, liked)
        after = self.browser.observe()
        expect(after.source_key == liked.source_key, "Restoring changed the post.")
        expect(self.platform.liked(after) is False, "The Like is still shown.")
        self.like_may_remain = False
        self._detail = {"post": post_key(liked), "liked": False}

    def _successor(self, previous):
        self.browser.advance()
        successor = self.browser.observe()
        expect(
            successor.source_key != previous.source_key,
            "Advancing kept the same post.",
        )
        self._detail = {"post": post_key(successor)}
        return successor

    def _discarded(self, stale, current):
        self._expect_discarded(stale, current)
        self._detail = {"decided_on": post_key(stale), "selected": post_key(current)}

    def _expect_discarded(self, stale, current):
        before = self.platform.liked(current)
        may_remain, self.like_may_remain = self.like_may_remain, True
        try:
            self.browser.act("like", stale)
        except PlatformError as error:
            expected = str(self.browser._post_changed_error())
            expect(str(error) == expected, f"Refused for another reason: {error}")
        else:
            raise Unexpected("A decision about another post was performed.")
        # The guard refused before any input, so nothing new can be in place.
        self.like_may_remain = may_remain
        expect(self.browser.browsing_valid, "The discarded decision ended browsing.")
        after = self.browser.observe()
        expect(after.source_key == current.source_key, "The selected post changed.")
        expect(self.platform.liked(after) == before, "The Like state changed.")

    def _skip_current(self):
        observation = self.browser.observe()
        self.browser.act("skip", observation)
        self._detail = {"post": post_key(observation)}


def default_keyboard(serial):
    return keyboard.run_adb_shell(
        serial, ["settings", "get", "secure", "default_input_method"]
    ).strip()


@contextmanager
def taktik_keyboard(serial):
    """Select Taktik Keyboard before any field is focused; the phone gets its own back."""
    if not keyboard.activate_taktik_keyboard(serial):
        raise RuntimeError("Taktik Keyboard could not be selected.")
    try:
        yield
    finally:
        keyboard.restore_original_keyboard(serial)


def keyboard_restored(initial, final):
    expected = keyboard.GBOARD_IME if initial in keyboard.ADB_IMES else initial
    return final == expected


def browser_class(platform):
    module, name = platform.browser.split(":")
    return getattr(import_module(module), name)


def device_record(args, platform):
    device, app_version = device_details(
        shutil.which("adb"), args.serial, platform.package
    )
    return {
        "platform": args.platform,
        "workflow": args.workflow,
        "search_tab": args.search_tab,
        "device": device,
        "app_version": app_version,
    }


def run_on_phone(args, platform, output):
    """The finished run, the screen size, and whether the session closed clean."""
    phone = Phone.connect(args.serial)
    try:
        phone.configure(deadline=time.monotonic() + args.seconds)
        size = list(phone.read("size"))
        browser = browser_class(platform)(phone, {args.workflow})
        run = GuardRun(
            browser,
            phone,
            platform,
            output,
            candidates=args.candidates,
            seek=args.seek,
        )
        options = {"search_tab": args.search_tab} if args.search_tab else {}
        run.run(args.account, args.workflow, args.target, **options)
    finally:
        closed = phone.close().status == Status.SUCCESS
    return run, size, closed


def validate(args):
    platform = PLATFORMS[args.platform]
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    record = device_record(args, platform)
    initial_keyboard = default_keyboard(args.serial)
    with device_lock(args.serial), taktik_keyboard(args.serial):
        if args.fresh_app:
            keyboard.run_adb_shell(args.serial, ["am", "force-stop", platform.package])
        run, size, closed = run_on_phone(args, platform, output)
    restored = keyboard_restored(initial_keyboard, default_keyboard(args.serial))
    record.update(
        fresh_app=args.fresh_app,
        size=size,
        steps=run.steps,
        failure=run.failure,
        like_may_remain=run.like_may_remain,
        cleanup=closed,
        keyboard_restored=restored,
        status=run.outcome if closed and restored else "failed",
    )
    (output / "run.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", choices=sorted(PLATFORMS), required=True)
    parser.add_argument("--serial", required=True)
    parser.add_argument("--account", required=True)
    parser.add_argument("--workflow", required=True)
    parser.add_argument("--target", default="")
    parser.add_argument(
        "--search-tab",
        help="A result tab in stable order, so recovery lands on the observed post.",
    )
    parser.add_argument("--output", required=True)
    parser.add_argument("--seconds", type=int, default=600)
    parser.add_argument(
        "--candidates",
        type=int,
        default=8,
        help="Posts to try for one whose Like state is readable and off.",
    )
    parser.add_argument(
        "--seek",
        type=int,
        default=4,
        help="Advances after recovery to find the observed post again.",
    )
    parser.add_argument(
        "--fresh-app",
        action="store_true",
        help="Force-stop the app first, so the run does not inherit a scrolled feed.",
    )
    record = validate(parser.parse_args())
    for step in record["steps"]:
        print(step["status"], step["step"], step.get("error", ""))
    print(record["status"])
    raise SystemExit(record["status"] != "passed")


if __name__ == "__main__":
    main()
