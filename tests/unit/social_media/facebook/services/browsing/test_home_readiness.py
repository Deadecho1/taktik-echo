"""Home selection waits without acting on a rejected native transition frame."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def reels(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    browser.start(ACCOUNT, "reels")
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser


def home_return(replay, pending, count):
    original = replay.dump_hierarchy
    reads = []

    def read():
        if replay.screen != "return-home":
            return original()
        reads.append(len(reads) + 1)
        if len(reads) <= count:
            assert replay.taps == ["Home, tab 1 of 6"]
            assert not replay.gestures
            return pending
        return xml("home-panorama-settled")

    replay.dump_hierarchy = read
    replay.transitions["reels", "Home, tab 1 of 6"] = "return-home"
    return reads


@pytest.mark.parametrize("pending_reads", [1, 3, 7])
def test_public_home_return_waits_for_valid_native_panorama(reels, pending_reads):
    replay, browser = reels
    # These two native frames are from separate runs; their clearing order is synthetic.
    reads = home_return(replay, xml("home-panorama-unsettled"), pending_reads)
    browser.transition("home")
    assert len(reads) >= pending_reads + 3
    assert browser.observe().workflow == "home"
    assert browser.browsing_valid
    assert replay.taps.count("Home, tab 1 of 6") == 2  # Includes own-profile return.


def test_unsettled_panorama_stays_unsupported():
    screen = read_screen(xml("home-panorama-unsettled"), (1080, 2340))
    assert screen.kind == "unsupported"
    assert not screen.posts
    assert not screen.controls


def test_public_home_return_does_not_repeat_home_tap_on_stale_reels(reels):
    replay, browser = reels
    home_return(replay, xml("reels"), 3)
    browser.transition("home")
    assert browser.observe().workflow == "home"
    assert replay.taps.count("Home, tab 1 of 6") == 2


@pytest.mark.parametrize("rejection", ["panorama", "ambiguous", "malformed"])
def test_persistent_rejected_home_return_stops_without_another_action(reels, rejection):
    replay, browser = reels
    pending = xml("home-panorama-unsettled")
    if rejection == "ambiguous":
        root = etree.fromstring(xml("home").encode())
        root.append(deepcopy(root[0]))
        pending = etree.tostring(root, encoding="unicode")
    elif rejection == "malformed":
        pending = "not XML"
    reads = home_return(replay, pending, 99)
    with pytest.raises(
        InteractionError, match="Cannot verify Home after tab selection"
    ):
        browser.transition("home")
    assert len(reads) == 8
    assert replay.taps == ["Home, tab 1 of 6"]
    assert not replay.gestures
    assert not browser.browsing_valid


def test_unsupported_initial_home_still_refuses_without_waiting_or_tapping(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["home"] = xml("home-panorama-unsettled")
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(
        InteractionError, match="Cannot return to Home from unsupported"
    ):
        browser.start(ACCOUNT, "home")
    assert not replay.taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_home_return_readiness_preserves_interruptions(reels, interruption):
    replay, browser = reels
    reads = home_return(replay, xml("home-panorama-unsettled"), 99)
    original = replay.dump_hierarchy

    def read():
        raw = original()
        if len(reads) == 2:
            if interruption == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif interruption == "deadline":
                replay.phone.configure(deadline=replay.now)
            else:
                replay.app_current = lambda: {
                    "package": "com.android.launcher3",
                    "activity": ".Launcher",
                }
        return raw

    replay.dump_hierarchy = read
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
        "foreground": InteractionError,
    }[interruption]
    with pytest.raises(expected):
        browser.transition("home")
    assert len(reads) == 2
    assert replay.taps == ["Home, tab 1 of 6"]
    assert not replay.gestures
    assert not browser.browsing_valid
    replay.phone.close().require()
