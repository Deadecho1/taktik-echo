"""Public browser replay contracts, including failures captured on the phone."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import (
    FacebookAccount,
    FacebookBrowser,
)
from taktik.core.social_media.facebook.ui.screen import read_screen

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


@pytest.mark.parametrize("loading_reads", [3, 5, 6])
def test_startup_waits_for_settled_home_before_own_profile_tap(replay, loading_reads):
    original = replay.dump_hierarchy
    reads = 0
    premature = []

    def read():
        nonlocal reads
        if replay.screen == "home":
            reads += 1
            if reads < loading_reads:
                return xml("home-startup-loading")
        return original()

    def open_profile():
        if reads < loading_reads:
            premature.append(reads)
            replay.screen = "reels"
        else:
            replay.screen = "own-profile"

    replay.dump_hierarchy = read
    replay.transitions["home", "Profile, tab 6 of 6"] = open_profile
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    assert not premature
    assert browser.observe().author_display_name == "מקור בדיקה"


def test_startup_refuses_persistent_home_loading_without_tapping(replay):
    replay.screens["home"] = xml("home-startup-loading")
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Home return limit"):
        browser.start(ACCOUNT, "home")
    assert not replay.taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("missing_reads", [1, 3])
def test_startup_waits_for_missing_native_window_without_tapping(replay, missing_reads):
    root = etree.fromstring(xml("home").encode())
    for window in list(root):
        if window.get("package") == "com.facebook.katana":
            root.remove(window)
    missing = etree.tostring(root, encoding="unicode")
    original = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        reads += 1
        if reads <= missing_reads:
            assert not replay.taps
            return missing
        return original()

    replay.dump_hierarchy = read
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    assert browser.browsing_valid
    assert browser.observe().author_display_name == "מקור בדיקה"


def test_startup_refuses_persistent_missing_window_without_tapping(replay):
    reads = 0

    def read():
        nonlocal reads
        reads += 1
        assert reads <= 9
        return '<hierarchy rotation="0" />'

    replay.dump_hierarchy = read
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Home return limit"):
        browser.start(ACCOUNT, "home")
    assert not replay.taps
    assert not browser.browsing_valid


def test_startup_refuses_ambiguous_windows_without_tapping(replay):
    from copy import deepcopy

    root = etree.fromstring(xml("home").encode())
    window = next(n for n in root if n.get("package") == "com.facebook.katana")
    root.append(deepcopy(window))
    replay.screens["home"] = etree.tostring(root, encoding="unicode")
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(InteractionError, match="Cannot return to Home"):
        browser.start(ACCOUNT, "home")
    assert not replay.taps
    assert not browser.browsing_valid


def test_startup_returns_from_native_photo_viewer_before_account_check(replay):
    replay.screen = "photo-viewer"
    replay.returns["photo-viewer"] = "home"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    assert browser.observe().author_display_name == "מקור בדיקה"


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


def test_home_carries_movement_through_reel_tray_without_observing_it(replay):
    replay.screens["tray-start"] = with_home_chrome(xml("home-before-reel-tray"))
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "tray-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    assert source.author_display_name == "Image Author"
    replay.next_scroll = "home-reel-tray"
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) <= 33


def test_hidden_reel_creators_cannot_authorize_movement_from_generic_tray_controls(
    replay,
):
    for name in ("home-before-reel-tray", "home-reel-tray"):
        root = etree.fromstring(xml(name).encode())
        for tile in root.xpath('.//*[starts-with(@content-desc,"View reel by ")]'):
            tile.set("visible-to-user", "false")
        captured = etree.tostring(root, encoding="unicode")
        replay.screens[name] = (
            with_home_chrome(captured) if name == "home-before-reel-tray" else captured
        )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "home-before-reel-tray"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    replay.next_scroll = "home-reel-tray"
    with pytest.raises(InteractionError, match="context was lost"):
        browser.advance()


def test_native_album_tiles_allow_feed_drag_while_nested_controls_stay_excluded(replay):
    replay.screens["album-start"] = with_home_chrome(xml("home-album-traversal"))
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    browser.advance()
    assert browser.observe().author_display_name == "Next Image Author"
    replay.next_scroll = "album-start"
    replay.gestures.clear()
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert replay.gestures
    assert all(
        not (959 <= x < 1047 and 1601 <= y < 1689)
        for gesture in replay.gestures
        for x, y in gesture
    )


def test_inline_interest_prompt_does_not_become_post_text_or_detail_context(replay):
    replay.screens["prompt-start"] = with_home_chrome(
        xml("home-before-interest-prompt")
    )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "prompt-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    replay.next_scroll = "home-interest-prompt"
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert "Interested" not in replay.taps
    assert "Not interested" not in replay.taps
    post = read_screen(xml("home-interest-prompt"), (1080, 2340)).posts[0]
    assert post.content_key == source.source_key


def test_clipped_interest_prompt_keeps_home_movement_and_stops_without_successor(
    replay,
):
    replay.screens["prompt-start"] = with_home_chrome(
        xml("home-before-clipped-interest-prompt")
    )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "prompt-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    replay.gestures.clear()
    replay.next_scroll = "home-clipped-interest-prompt"
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert 1 < len(replay.gestures) <= 32
    assert not browser.browsing_valid
    assert not {"Close", "Interested", "Not interested"}.intersection(replay.taps)
    post = read_screen(xml("home-clipped-interest-prompt"), (1080, 2340)).posts[0]
    assert post.content_key == source.source_key
    assert post.caption == source.caption
    assert post.caption_complete


def test_inline_reel_end_controls_do_not_change_selected_post(replay):
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "home-inline-reel"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    replay.screen = "home-inline-reel-ended"
    ended = browser.observe()
    assert ended.identity == source.identity
    assert ended.caption == source.caption
    assert "Watch again" in ended.post_context["available_actions"]


def test_unlabeled_native_playback_button_still_excludes_gestures(replay):
    root = etree.fromstring(xml("home-inline-reel-ended").encode())
    root.xpath('.//*[@text="Watch again"]')[0].set("visible-to-user", "false")
    replay.screens["ended"] = etree.tostring(root, encoding="unicode")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "ended"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    assert "Watch again" not in source.post_context["available_actions"]
    replay.next_scroll = "ended"
    replay.gestures.clear()
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert replay.gestures
    assert all(
        not (411 <= x < 670 and 1679 <= y < 1910)
        for gesture in replay.gestures
        for x, y in gesture
    )
