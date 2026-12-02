"""Settled native Home modules permit account verification without post credit."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import (
    FacebookAccount,
    FacebookBrowser,
)
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    value = Replay()
    value.screens["home"] = xml("home-module-startup")
    return value


def test_module_only_home_settles_before_account_check_and_reels_start(replay):
    screen = read_screen(replay.screens["home"], (1080, 2340))
    assert not screen.posts and screen.navigation_modules
    reads = 0
    original = replay.dump_hierarchy

    def read():
        nonlocal reads
        if replay.screen == "home":
            reads += 1
        return original()

    def profile():
        assert reads >= 3
        replay.screen = "own-profile"

    replay.dump_hierarchy = read
    replay.transitions["home", "Profile, tab 6 of 6"] = profile
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    assert browser.browsing_valid
    assert browser.observe().workflow == "reels"
    assert "More profile settings" in replay.taps


def test_module_only_home_still_requires_canonical_account(replay):
    wrong = FacebookAccount("https://www.facebook.com/profile.php?id=100000000000002")
    browser = FacebookBrowser(replay.phone, {"reels"})
    with pytest.raises(InteractionError, match="canonical own-profile reference"):
        browser.start(wrong, "reels")
    assert not browser.browsing_valid
    assert not any(t.startswith("Reels, tab") for t in replay.taps)


def test_module_without_visible_evidence_cannot_authorize_startup(replay):
    root = etree.fromstring(replay.screens["home"].encode())
    for node in root.iter("node"):
        if (node.get("text") or node.get("content-desc")) in {
            "Reels",
            "See more options",
            "Hide",
            "Hide reel 1",
        }:
            node.set("visible-to-user", "false")
    replay.screens["home"] = etree.tostring(root, encoding="unicode")
    screen = read_screen(replay.screens["home"], (1080, 2340))
    assert screen.navigation_modules
    assert not any(s.visible for m in screen.navigation_modules for s in m.spans)
    browser = FacebookBrowser(replay.phone, {"reels"})
    with pytest.raises(InteractionError, match="Home return limit"):
        browser.start(ACCOUNT, "reels")
    assert not replay.taps
    assert not browser.browsing_valid
