"""Refusal, interruption and earlier decisions at public and lower-level boundaries."""

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

LIKE = "Like button. Double tap and hold to react."
PRESSED_LIKE = "Like button, pressed. Double tap and hold to change reaction."


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    browser.start(ACCOUNT, "reels")
    return replay, browser, browser.observe()


@pytest.mark.parametrize(
    "operation",
    [
        "observe",
        "advance",
        "recover",
        "set_liked",
        "set_saved",
        "saved_state",
        "following_state",
        "set_following",
        "read_more",
        "inspect_media",
        "visit_profile",
        "inspect_thread",
        "copy_link",
        "not_interested",
        "undo_feedback",
    ],
)
def test_lower_level_cannot_bypass_a_mid_session_update(running, operation):
    replay, browser, _ = running
    before = len(replay.taps), len(replay.gestures), len(replay.launches)
    replay.version_code += 1
    function = getattr(browser.browser, operation)
    with pytest.raises(InteractionError):
        function(True) if operation == "set_following" else function()
    assert not browser.browsing_valid
    assert before == (len(replay.taps), len(replay.gestures), len(replay.launches))
    replay.version_code -= 1
    with pytest.raises(InteractionError, match="close the session"):
        browser.recover()
    replay.phone.close().require()


@pytest.mark.parametrize(
    "operation",
    [
        "read_more",
        "inspect",
        "visit_profile",
        "inspect_thread",
        "copy_link",
        "set_liked",
        "set_saved",
        "saved_state",
        "following_state",
        "follow",
        "unfollow",
        "not_interested",
        "undo_feedback",
    ],
)
@pytest.mark.parametrize("interruption", ["cancel", "deadline"])
def test_interruption_escapes_operation_families_before_mutation(
    running, operation, interruption
):
    replay, browser, observation = running
    before = len(replay.taps)
    if interruption == "cancel":
        replay.phone.configure(cancelled=lambda: True)
        expected = InteractionCancelled
    else:
        replay.phone.configure(deadline=replay.now)
        expected = SessionExpired
    with pytest.raises(expected):
        getattr(browser, operation)(observation)
    assert len(replay.taps) == before
    assert not browser.browsing_valid
    replay.phone.close().require()


def test_observation_from_another_browser_session_applies_to_the_same_content(
    running,
):
    replay, _browser, observation = running
    other = FacebookBrowser(replay.phone, {"reels"})
    other.start(ACCOUNT, "reels")
    assert other.observe().identity != observation.identity
    replay.screens["liked"] = xml("reels").replace(LIKE, PRESSED_LIKE)
    replay.transitions["reels", LIKE] = "liked"

    other.set_liked(observation)

    assert replay.taps.count(LIKE) == 1
    assert other.observe().post_context["reaction"] == "like"


def test_recovery_rechecks_account_and_creates_a_new_occurrence(running):
    _, browser, observation = running
    browser.recover()
    assert browser.observe().identity != observation.identity


def test_missing_window_during_observation_invalidates_source(running):
    replay, browser, _ = running
    replay.screens["reels"] = '<hierarchy rotation="0" />'
    before = len(replay.taps)
    with pytest.raises(InteractionError):
        browser.observe()
    assert not browser.browsing_valid
    assert len(replay.taps) == before


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_missing_window_startup_preserves_interruption_and_foreground_checks(
    monkeypatch, interruption
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    reads = 0

    def read():
        nonlocal reads
        reads += 1
        if reads == 2:
            if interruption == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif interruption == "deadline":
                replay.phone.configure(deadline=replay.now)
            else:
                replay.app_current = lambda: {
                    "package": "com.android.launcher3",
                    "activity": ".Launcher",
                }
        return '<hierarchy rotation="0" />'

    replay.dump_hierarchy = read
    browser = FacebookBrowser(replay.phone, {"home"})
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
        "foreground": InteractionError,
    }[interruption]
    with pytest.raises(expected):
        browser.start(ACCOUNT, "home")
    assert reads == 2
    assert not replay.taps
    assert not browser.browsing_valid
    replay.phone.close().require()
