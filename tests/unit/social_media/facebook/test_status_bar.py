"""Native status-bar decoration cannot authorize premature startup or hide overlays."""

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
from taktik.core.social_media.facebook.services.browsing import (
    FacebookAccount,
    FacebookBrowser,
)
from taktik.core.social_media.facebook.ui.screen import read_screen


def test_captured_status_bar_keeps_home_loading_without_post_credit():
    screen = read_screen(xml("home-startup-status-bar"), (1080, 2340))
    assert screen.kind == "home"
    assert screen.viewport == (0, 279, 1080, 2142)
    assert not screen.posts and not screen.navigation_modules and not screen.empty


def startup(monkeypatch, pending_reads):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    original = replay.dump_hierarchy
    reads = []

    def read():
        if replay.screen == "home":
            reads.append(len(reads) + 1)
            if len(reads) <= pending_reads:
                assert not replay.taps and not replay.gestures
                return xml("home-startup-status-bar")
        return original()

    replay.dump_hierarchy = read
    # Clearing to this separately captured Home fixture is a synthetic ordering.
    return replay, FacebookBrowser(replay.phone, {"home"}), reads


@pytest.mark.parametrize("pending_reads", [1, 3, 5])
def test_public_startup_waits_for_loaded_settled_home(monkeypatch, pending_reads):
    replay, browser, reads = startup(monkeypatch, pending_reads)

    def open_profile():
        assert len(reads) >= pending_reads + 3
        replay.screen = "own-profile"

    replay.transitions["home", "Profile, tab 6 of 6"] = open_profile
    browser.start(ACCOUNT, "home")
    assert browser.browsing_valid
    assert browser.observe().workflow == "home"
    assert "More profile settings" in replay.taps


def test_persistent_captured_loading_stops_without_a_tap(monkeypatch):
    replay, browser, reads = startup(monkeypatch, 99)
    with pytest.raises(InteractionError, match="Home return limit"):
        browser.start(ACCOUNT, "home")
    assert len(reads) == 9
    assert not replay.taps and not replay.gestures
    assert not browser.browsing_valid


def test_status_bar_readiness_still_requires_the_canonical_account(monkeypatch):
    replay, browser, _ = startup(monkeypatch, 3)
    wrong = FacebookAccount("https://www.facebook.com/profile.php?id=100000000000002")
    with pytest.raises(InteractionError, match="canonical own-profile reference"):
        browser.start(wrong, "home")
    assert "More profile settings" in replay.taps
    assert not browser.browsing_valid


def damaged_status_bar(defect):
    root = etree.fromstring(xml("home-startup-status-bar").encode())
    node = root.xpath('.//*[@resource-id="android:id/statusBarBackground"]')[0]
    changes = {
        "clickable": ("clickable", "true"),
        "long_clickable": ("long-clickable", "true"),
        "scrollable": ("scrollable", "true"),
        "focusable": ("focusable", "true"),
        "checkable": ("checkable", "true"),
        "text": ("text", "Unknown overlay"),
        "description": ("content-desc", "Unknown overlay"),
        "class": ("class", "android.widget.FrameLayout"),
        "foreign": ("package", "com.example.foreign"),
        "disabled": ("enabled", "false"),
        "hidden": ("visible-to-user", "false"),
        "inset": ("bounds", "[10,22][1080,158]"),
        "lower": ("bounds", "[0,23][1080,159]"),
        "oversized": ("bounds", "[0,22][1080,1200]"),
        "degenerate": ("bounds", "[0,22][1080,22]"),
        "unknown_id": ("resource-id", "com.example.overlay"),
    }
    if defect in changes:
        node.set(*changes[defect])
    elif defect == "duplicate":
        node.addnext(deepcopy(node))
    elif defect == "nested":
        node.getparent()[0].append(node)
    elif defect == "children":
        node.append(deepcopy(node))
    elif defect == "missing_touch_state":
        del node.attrib["clickable"]
    elif defect == "missing_bounds":
        del node.attrib["bounds"]
    elif defect == "another_overlay":
        overlay = deepcopy(node)
        overlay.set("resource-id", "com.example.overlay")
        overlay.set("bounds", "[0,158][1080,700]")
        node.addnext(overlay)
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize(
    "defect",
    [
        "clickable",
        "long_clickable",
        "scrollable",
        "focusable",
        "checkable",
        "text",
        "description",
        "class",
        "foreign",
        "disabled",
        "hidden",
        "inset",
        "lower",
        "oversized",
        "degenerate",
        "unknown_id",
        "duplicate",
        "nested",
        "children",
        "missing_touch_state",
        "missing_bounds",
        "another_overlay",
    ],
)
def test_status_bar_lookalikes_remain_unsupported(monkeypatch, defect):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    raw = damaged_status_bar(defect)
    assert read_screen(raw, (1080, 2340)).kind == "unsupported"
    replay = Replay()
    replay.screens["home"] = raw
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(
        InteractionError, match="Cannot return to Home from unsupported"
    ):
        browser.start(ACCOUNT, "home")
    assert not replay.taps and not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
def test_status_bar_readiness_preserves_refusals(monkeypatch, interruption):
    replay, browser, reads = startup(monkeypatch, 3)
    original = replay.dump_hierarchy

    def read():
        raw = original()
        if len(reads) == 2:
            if interruption == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif interruption == "deadline":
                replay.phone.configure(deadline=replay.now)
            elif interruption == "foreground":
                replay.app_current = lambda: {
                    "package": "com.android.launcher3",
                    "activity": ".Launcher",
                }
            else:
                replay.version_code += 1
        return raw

    replay.dump_hierarchy = read
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
    }.get(interruption, InteractionError)
    with pytest.raises(expected):
        browser.start(ACCOUNT, "home")
    assert len(reads) >= 2
    assert not replay.taps and not replay.gestures
    assert not browser.browsing_valid
    replay.phone.close().require()
