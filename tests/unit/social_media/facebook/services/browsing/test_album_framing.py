"""Native album framing over the public Browser and real Phone/backend path."""

import pytest
from lxml import etree

from scripts.eval.facebook_validation import Coverage, check_media
from taktik.core.shared.phone_interaction import InteractionCancelled, InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen

from ...replay import Replay, with_home_chrome, xml
from ...test_browser import ACCOUNT


@pytest.fixture
def album(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    before = xml("home-album-framing-before")
    replay.screens["album-start"] = with_home_chrome(before)
    replay.screens["album-after"] = xml("home-album-framing-after")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    replay.screens["album-start"] = before
    source = browser.observe()
    assert source.author_display_name == "Album Fixture"
    replay.taps.clear()
    replay.gestures.clear()
    replay.next_scroll = "album-after"
    try:
        yield replay, browser, source
    finally:
        replay.phone.close().require()


def test_one_framing_scroll_preserves_occurrence_for_two_native_indices(album):
    replay, browser, source = album
    report = browser.inspect(source, index=0, max_scrolls=1)
    assert report["framing_scrolls"] == 1
    assert report["framing_movement"] == -330
    assert report["crop"] == (0, 1803, 536, 2274)
    assert report["partial"] is True
    assert report["total"] == 4
    assert browser.observe(previous=source).identity == source.identity
    second = browser.inspect(source, index=1)
    assert second["crop"] == (544, 1803, 1080, 2274)
    assert second["framing_scrolls"] == 0
    assert browser.observe(previous=source).identity == source.identity
    assert len(replay.gestures) == 1
    assert not replay.taps


def test_default_inspection_keeps_original_visible_crop_without_gesture(album):
    replay, browser, source = album
    report = browser.inspect(source, index=0)
    assert report["crop"] == (0, 2133, 536, 2274)
    assert report["framing_scrolls"] == 0
    assert browser.observe(previous=source).identity == source.identity
    assert not replay.gestures


def test_evaluator_uses_refreshed_native_crop_after_public_framing(album):
    replay, browser, source = album
    coverage = Coverage()
    report = check_media(browser, source, coverage=coverage, max_scrolls=1)
    assert report["crop"] == (0, 1803, 536, 2274)
    assert not coverage.missing({"image"})
    assert browser.observe(previous=source).identity == source.identity
    assert len(replay.gestures) == 1


@pytest.mark.parametrize("limit", [-1, 2, True, 1.0, None])
def test_invalid_framing_limit_refuses_before_input(album, limit):
    replay, browser, source = album
    with pytest.raises(ValueError, match="framing scrolls"):
        browser.inspect(source, max_scrolls=limit)
    assert not replay.gestures
    assert not replay.taps


@pytest.mark.parametrize(
    "case",
    [
        "stationary",
        "different_source",
        "different_index",
        "lost_author",
        "header_reflow",
        "ambiguous_geometry",
    ],
)
def test_unverified_framing_never_captures_or_adopts_a_source(album, case):
    replay, browser, source = album
    value = replay.screens["album-after"]
    if case == "stationary":
        value = replay.screens["album-start"]
    elif case == "different_source":
        value = value.replace("Album Fixture", "Different Fixture")
    elif case == "different_index":
        value = value.replace("Photo 1 of 4", "Photo 3 of 4")
    elif case == "lost_author":
        root = etree.fromstring(value.encode())
        for node in root.xpath('.//*[@text="Album Fixture"]'):
            node.set("visible-to-user", "false")
        value = etree.tostring(root, encoding="unicode")
    elif case == "ambiguous_geometry":
        value = value.replace("[544,1803][1080,2336]", "[0,1803][536,2336]")
    else:
        value = value.replace("[165,1597][293,1645]", "[165,1607][293,1655]")
    replay.screens["album-after"] = value
    screenshots = []
    replay.screenshot = lambda: screenshots.append(True)
    with pytest.raises(InteractionError):
        browser.inspect(source, max_scrolls=1)
    assert not browser.browsing_valid
    assert not screenshots
    assert len(replay.gestures) == 1
    assert not replay.taps


def test_no_safe_scroll_region_refuses_before_input(album):
    replay, browser, source = album
    root = etree.fromstring(replay.screens["album-start"].encode())
    for node in root.xpath('.//*[@scrollable="true"]'):
        node.set("scrollable", "false")
    replay.screens["album-start"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError, match="scroll region"):
        browser.inspect(source, max_scrolls=1)
    assert not replay.gestures


def test_cancelled_framing_is_not_retried(album):
    replay, browser, source = album
    original = replay.swipe_points

    def interrupted(*args):
        original(*args)
        raise InteractionCancelled("Synthetic framing cancellation")

    replay.swipe_points = interrupted
    with pytest.raises(InteractionCancelled):
        browser.inspect(source, max_scrolls=1)
    assert not browser.browsing_valid
    assert len(replay.gestures) == 1


def test_version_change_after_framing_prevents_capture(album):
    replay, browser, source = album
    original = replay.swipe_points

    def updated(*args):
        original(*args)
        replay.version_code += 1

    replay.swipe_points = updated
    with pytest.raises(InteractionError):
        browser.inspect(source, max_scrolls=1)
    assert not browser.browsing_valid
    assert len(replay.gestures) == 1


def test_native_pair_still_has_no_actionable_gallery_tiles():
    for name in ("home-album-framing-before", "home-album-framing-after"):
        root = etree.fromstring(xml(name).encode())
        nodes = root.xpath('.//*[contains(@content-desc,"expand photo")]')
        assert len(nodes) == 2
        assert all(node.get("clickable") == "false" for node in nodes)
        screen = read_screen(xml(name), (1080, 2340))
        assert next(
            p for p in screen.posts if p.author_display_name == "Album Fixture"
        ).observable
