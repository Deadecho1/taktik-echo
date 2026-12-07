"""Native account-settings return through public startup and real Phone execution."""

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
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def settings_replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["own-settings"] = xml("settings-exit-canonical")
    replay.transitions["own-settings", "Back"] = "settings-exit-profile"
    original_click = replay.click

    def click(x, y):
        if replay.screen == "settings-exit-profile":
            # The captured profile has offscreen descendants beneath its native tabs.
            screen = read_screen(replay.dump_hierarchy(), replay.window_size())
            target = screen.control("Home, tab 1 of 6")
            assert target is not None
            assert target.bounds[0] <= x < target.bounds[2]
            assert target.bounds[1] <= y < target.bounds[3]
            replay.taps.append(target.label)
            replay.screen = "home"
            return
        original_click(x, y)

    replay.click = click
    original_press = replay.press
    keys = []

    def press(key):
        if key == "back" and replay.screen == "own-settings":
            keys.append(key)
            replay.screen = "launcher"
            return True
        return original_press(key)

    replay.press = press
    replay.app_current = lambda: (
        {
            "package": "com.google.android.apps.nexuslauncher",
            "activity": ".NexusLauncherActivity",
        }
        if replay.screen == "launcher"
        else {"package": "com.facebook.katana", "activity": ".LoginActivity"}
    )
    yield replay, keys
    replay.phone.close().require()


def test_account_verification_uses_native_settings_back(settings_replay):
    replay, keys = settings_replay
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    assert not keys
    assert replay.taps == [
        "Profile, tab 6 of 6",
        "More profile settings",
        "Back",
        "Home, tab 1 of 6",
    ]
    assert browser.browsing_valid and browser.browser.verified_account == ACCOUNT
    assert browser.observe().workflow == "home"


@pytest.mark.parametrize("problem", ["missing", "disabled", "clipped", "duplicate"])
def test_settings_back_requires_a_unique_usable_control(settings_replay, problem):
    replay, keys = settings_replay
    root = etree.fromstring(xml("settings-exit-canonical").encode())
    button = root.xpath('.//*[@content-desc="Back"]')[0]
    if problem == "missing":
        button.getparent().remove(button)
    elif problem == "disabled":
        button.set("enabled", "false")
    elif problem == "clipped":
        button.set("bounds", "[28,0][127,120]")
    else:
        button.getparent().append(deepcopy(button))
    replay.screens["own-settings"] = etree.tostring(root, encoding="unicode")
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError):
        browser.start(ACCOUNT, "home")
    assert not keys and "Back" not in replay.taps
    assert browser.browser.verified_account is None and not browser.browsing_valid


@pytest.mark.parametrize("applied", [False, True])
def test_uncertain_native_settings_back_stops_without_retry(settings_replay, applied):
    replay, keys = settings_replay
    original = replay.long_click
    attempts = []

    def tap(x, y, duration=0):
        if replay.screen == "own-settings":
            attempts.append((x, y))
            if applied:
                replay.screen = "settings-exit-profile"
            return False
        return original(x, y, duration)

    replay.long_click = tap
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError) as caught:
        browser.start(ACCOUNT, "home")
    assert caught.value.result.status == Status.UNCERTAIN
    assert len(attempts) == 1 and not keys
    assert "Home, tab 1 of 6" not in replay.taps
    assert browser.browser.verified_account is None and not browser.browsing_valid


def test_settings_exit_requires_own_profile_before_home_input(settings_replay):
    replay, keys = settings_replay
    replay.transitions["own-settings", "Back"] = lambda: None
    original = replay.dump_hierarchy
    returned_reads = []

    def hierarchy():
        if "Back" in replay.taps:
            returned_reads.append(replay.screen)
        return original()

    replay.dump_hierarchy = hierarchy
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError):
        browser.start(ACCOUNT, "home")
    assert len(returned_reads) == 8 and not keys
    assert replay.taps.count("Back") == 1
    assert "Home, tab 1 of 6" not in replay.taps
    assert browser.browser.verified_account is None and not browser.browsing_valid


def test_settings_return_checks_own_profile_name(settings_replay):
    replay, keys = settings_replay
    replay.screens["settings-exit-profile"] = xml("settings-exit-profile").replace(
        "Fixture Account", "Different Account"
    )
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="display name"):
        browser.start(ACCOUNT, "home")
    assert not keys and replay.taps.count("Back") == 1
    assert "Home, tab 1 of 6" not in replay.taps
    assert browser.browser.verified_account is None and not browser.browsing_valid


def test_settings_context_reversal_does_not_send_another_back(settings_replay):
    replay, keys = settings_replay
    original = replay.dump_hierarchy
    profile_reads = 0

    def hierarchy():
        nonlocal profile_reads
        if replay.screen == "settings-exit-profile":
            profile_reads += 1
            if profile_reads > 1:
                replay.screen = "own-settings"
        return original()

    replay.dump_hierarchy = hierarchy
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError):
        browser.start(ACCOUNT, "home")
    assert not keys and replay.taps.count("Back") == 1
    assert browser.browser.verified_account is None and not browser.browsing_valid


def test_settings_return_rechecks_profile_name_before_home_input(settings_replay):
    replay, keys = settings_replay
    original = replay.dump_hierarchy
    profile_reads = 0

    def hierarchy():
        nonlocal profile_reads
        captured = original()
        if replay.screen == "settings-exit-profile":
            profile_reads += 1
            if profile_reads > 1:
                return captured.replace("Fixture Account", "Different Account")
        return captured

    replay.dump_hierarchy = hierarchy
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="display name"):
        browser.start(ACCOUNT, "home")
    assert not keys and replay.taps.count("Back") == 1
    assert "Home, tab 1 of 6" not in replay.taps
    assert browser.browser.verified_account is None and not browser.browsing_valid


def test_native_settings_back_rechecks_version(settings_replay):
    replay, keys = settings_replay
    original = replay.app_current
    reads = 0

    def app():
        nonlocal reads
        if replay.screen == "own-settings":
            reads += 1
            if reads == 2:
                replay.version_code += 1
        return original()

    replay.app_current = app
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Facebook requires"):
        browser.start(ACCOUNT, "home")
    assert not keys and "Back" not in replay.taps
    assert browser.browser.verified_account is None and not browser.browsing_valid


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_settings_return_preserves_lifecycle_guards(settings_replay, interruption):
    replay, keys = settings_replay
    stopped = False
    if interruption == "cancel":
        replay.phone.configure(cancelled=lambda: stopped)
    elif interruption == "deadline":
        replay.phone.configure(deadline=50)

    def exit_settings():
        nonlocal stopped
        replay.screen = (
            "launcher" if interruption == "foreground" else "settings-exit-profile"
        )
        stopped = True
        if interruption == "deadline":
            replay.now = 51

    replay.transitions["own-settings", "Back"] = exit_settings
    browser = FacebookBrowser(replay.phone, {"home"})
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
        "foreground": InteractionError,
    }[interruption]
    with pytest.raises(expected):
        browser.start(ACCOUNT, "home")
    assert not keys and replay.taps.count("Back") == 1
    assert browser.browser.verified_account is None and not browser.browsing_valid
