"""Public browser replay contracts, including failures captured on the phone."""

import pytest
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import (
    FacebookAccount,
    FacebookBrowser,
)

ACCOUNT = FacebookAccount(
    "https://www.facebook.com/profile.php?id=100000000000001", "Fixture Account"
)


@pytest.fixture
def replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    return Replay()


def test_startup_and_stationary_observation_through_phone(replay):
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    first = browser.observe()
    assert first.username == ""
    assert first.author_display_name == "מקור בדיקה"
    assert first.identity == browser.observe().identity
    assert browser.browsing_valid


@pytest.mark.parametrize(
    "field,value",
    [
        ("version_name", "587.0.0.39.56"),
        ("version_code", 707414325),
        ("installed", False),
    ],
)
def test_wrong_build_refuses_before_launch(replay, field, value):
    setattr(replay, field, value)
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError):
        browser.start(ACCOUNT, "home")
    assert not replay.launches
    assert not browser.browsing_valid
    replay.phone.close().require()


def test_wrong_canonical_account_refuses_despite_duplicate_display_name(replay):
    browser = FacebookBrowser(replay.phone, {"home"})
    wrong = FacebookAccount(
        "https://www.facebook.com/profile.php?id=100000000000002", "Fixture Account"
    )
    with pytest.raises(InteractionError, match="reference does not match"):
        browser.start(wrong, "home")
    assert not browser.browsing_valid


def test_collapsed_home_advance_remains_bounded_and_keeps_native_movement(replay):
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) <= 33
    assert not browser.browsing_valid


def test_reel_paging_uses_phone_geometry_and_verifies_successor(replay):
    replay.screens["reel-next"] = (
        xml("reels")
        .replace("Fixture Creator", "Next Creator")
        .replace("outdoor caption", "indoor caption")
    )
    replay.next_scroll = "reel-next"
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    browser.advance()
    current = browser.observe()
    assert current.identity != source.identity
    assert current.author_display_name == "Next Creator"
    assert len(replay.gestures) == 2


def test_image_post_retains_navigation_evidence_after_header_clips(replay):
    replay.screens["home"] = xml("home-image")
    replay.next_scroll = "home-image-advanced"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    browser.advance()
    following = browser.observe()
    assert source.author_display_name == "Image Author"
    assert following.author_display_name == "Next Image Author"
    assert source.identity != following.identity


def test_album_member_appearing_does_not_lose_collapsed_home_context(replay):
    replay.screens["album-start"] = with_home_chrome(xml("home-album"))
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    album = browser.observe()
    assert album.author_display_name == "Album Author"
    replay.next_scroll = "home-album-scrolled"
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) <= 33
