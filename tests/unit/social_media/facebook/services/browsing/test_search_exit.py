"""Native Search exit controls through public startup and the real Phone backend."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
    Status,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


@pytest.fixture
def entry_replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay("search-exit-entry")
    replay.transitions[replay.screen, "Back"] = "home"
    yield replay
    replay.phone.close().require()


@pytest.mark.parametrize("entry", ["search-exit-entry", "search-exit-entry-keyboard"])
def test_search_entry_uses_native_back_before_account_revalidation(monkeypatch, entry):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(entry)
    replay.transitions[entry, "Back"] = "home"
    browser = FacebookBrowser(replay.phone, {"home"})
    original = replay.press
    keys = []

    def press(key):
        if replay.screen == entry and key == "back":
            keys.append(key)
            replay.screen = "home"
            return False
        return original(key)

    replay.press = press
    try:
        browser.start(ACCOUNT, "home")
        assert browser.browsing_valid
        assert browser.observe().workflow == "home"
        assert not keys
        assert replay.taps[:2] == ["Back", "Profile, tab 6 of 6"]
        assert "More profile settings" in replay.taps
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("problem", ["missing", "disabled", "clipped", "duplicate"])
def test_unusable_native_back_does_not_fall_back_to_android_key(entry_replay, problem):
    replay = entry_replay
    root = etree.fromstring(xml(replay.screen).encode())
    button = root.xpath('.//*[@content-desc="Back"]')[0]
    if problem == "missing":
        button.getparent().remove(button)
    elif problem == "disabled":
        button.set("enabled", "false")
    elif problem == "clipped":
        button.set("bounds", "[28,0][127,246]")
    else:
        button.getparent().append(deepcopy(button))
    replay.screens[replay.screen] = etree.tostring(root, encoding="unicode")
    keys = []
    original = replay.press

    def press(key):
        if key == "back":
            keys.append(key)
            return False
        return original(key)

    replay.press = press
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError):
        browser.start(ACCOUNT, "home")
    assert not keys and not replay.taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("applied", [False, True])
def test_uncertain_native_back_stops_without_retry_or_account_input(
    entry_replay, applied
):
    replay = entry_replay
    attempts = []

    def tap(x, y, duration=0):
        attempts.append((x, y))
        if applied:
            replay.screen = "home"
        return False

    replay.long_click = tap
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError) as caught:
        browser.start(ACCOUNT, "home")
    assert caught.value.result.status == Status.UNCERTAIN
    assert len(attempts) == 1 and not replay.taps
    assert not browser.browsing_valid


def test_native_back_requires_home_without_another_exit_input(entry_replay):
    replay = entry_replay
    replay.transitions[replay.screen, "Back"] = lambda: None
    reads = []
    original = replay.dump_hierarchy

    def hierarchy():
        if replay.taps:
            reads.append(replay.screen)
        return original()

    replay.dump_hierarchy = hierarchy
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Cannot verify"):
        browser.start(ACCOUNT, "home")
    assert replay.taps == ["Back"]
    assert len(reads) == 8 and not browser.browsing_valid


def test_transient_home_return_does_not_repeat_native_back(entry_replay):
    replay = entry_replay
    original = replay.dump_hierarchy
    home_reads = 0

    def hierarchy():
        nonlocal home_reads
        if replay.screen == "home" and replay.taps == ["Back"]:
            home_reads += 1
            if home_reads > 1:
                replay.screen = "search-exit-entry"
        return original()

    replay.dump_hierarchy = hierarchy
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Home changed"):
        browser.start(ACCOUNT, "home")
    assert replay.taps == ["Back"]
    assert not browser.browsing_valid


def test_native_back_rechecks_version_before_tapping(entry_replay):
    replay = entry_replay
    original = replay.app_current
    reads = 0

    def app():
        nonlocal reads
        reads += 1
        if reads == 2:
            replay.version_code += 1
        return original()

    replay.app_current = app
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Facebook requires"):
        browser.start(ACCOUNT, "home")
    assert not replay.taps and not browser.browsing_valid


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_native_exit_stops_if_lifecycle_changes_before_account_verification(
    entry_replay, interruption
):
    replay = entry_replay
    stopped = False
    if interruption == "cancel":
        replay.phone.configure(cancelled=lambda: stopped)
    elif interruption == "deadline":
        replay.phone.configure(deadline=50)
    original = replay.app_current

    def app():
        if stopped and interruption == "foreground":
            return {
                "package": "com.google.android.apps.nexuslauncher",
                "activity": ".NexusLauncherActivity",
            }
        return original()

    def exit_search():
        nonlocal stopped
        replay.screen = "home"
        stopped = True
        if interruption == "deadline":
            replay.now = 51

    replay.app_current = app
    replay.transitions[replay.screen, "Back"] = exit_search
    browser = FacebookBrowser(replay.phone, {"home"})
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
        "foreground": InteractionError,
    }[interruption]
    with pytest.raises(expected):
        browser.start(ACCOUNT, "home")
    assert replay.taps == ["Back"]
    assert not browser.browsing_valid
