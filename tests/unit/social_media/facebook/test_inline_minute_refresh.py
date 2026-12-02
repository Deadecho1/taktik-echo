"""Captured minute refresh with explicitly simulated collapse continuations."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_inline_media_return import startup_xml

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


class MinuteReplay(Replay):
    def __init__(self, seed):
        super().__init__(seed=seed)
        collapsed = xml("home-minute-refresh-collapsed")
        self.screens["home"] = startup_xml(collapsed)
        self.screens["expanded"] = etree.tostring(
            etree.fromstring(xml("home-minute-refresh-expanded").encode()),
            encoding="unicode",
        )
        self.screens["returned"] = self.screens["home"].replace(
            "54m•Shared with: Public", "55m•Shared with: Public"
        )
        expanded = next(
            post
            for post in read_screen(self.screens["expanded"], (1080, 2340)).posts
            if post.author_display_name == "Fixture Airport"
        )
        self.body = expanded.navigation_key[2][0]
        self.transitions["home", "more"] = "expanded"
        self.transitions["expanded", self.body] = "returned"


@pytest.fixture
def running(monkeypatch, request):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = MinuteReplay(getattr(request, "param", 1))
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        source = browser.observe()
        if source.author_display_name != "Fixture Airport":
            browser.advance()
            source = browser.observe()
        assert source.author_display_name == "Fixture Airport"
        assert source.caption_type == "truncated"
        replay.taps.clear()
        replay.gestures.clear()
        yield replay, browser, source
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("running", [1, 3], indirect=True)
def test_minute_refresh_keeps_occurrence_after_simulated_collapse(running):
    replay, browser, source = running
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage, max_scrolls=0)
    current = browser.observe(previous=source)
    assert current.identity == source.identity
    assert current.source_key == source.source_key
    assert current.post_context["text_inspection"] == report
    assert report["text_complete"] and report["expanded"]
    assert report["original_text_complete"] is False
    assert report["scrolls"] == 0 and report["reading_viewports"] == 1
    assert report["text_exceeds_viewport"] is False
    assert coverage.missing({"long_caption"}) == ["long_caption"]
    assert replay.taps == ["more", replay.body]
    assert not replay.gestures


@pytest.mark.parametrize("running", [1, 3], indirect=True)
def test_captured_minute_refresh_reaches_collapse_boundary(running):
    class UncapturedCollapse(BaseException):
        pass

    replay, browser, source = running
    original_click = replay.click
    points = []

    def stop_before_uncaptured_input(x, y):
        if replay.screen == "expanded":
            assert 779 <= x < 1047 and 1998 <= y < 2030
            points.append((x, y))
            raise UncapturedCollapse()
        original_click(x, y)

    replay.click = stop_before_uncaptured_input
    with pytest.raises(UncapturedCollapse):
        browser.read_more(source, max_scrolls=0)
    assert len(points) == 1
    assert replay.taps == ["more"]
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("stage", ["expansion", "collapse"])
@pytest.mark.parametrize(
    "header",
    [
        "53m•Shared with: Public",
        "56m•Shared with: Public",
        "1h•Shared with: Public",
        "55d•Shared with: Public",
        "055m•Shared with: Public",
        "60m•Shared with: Public",
        "55m•Shared with: Friends",
        "55m•Edited•Shared with: Public",
    ],
)
def test_minute_refresh_refuses_other_header_changes(running, stage, header):
    replay, browser, source = running
    screen = "expanded" if stage == "expansion" else "returned"
    assert "55m•Shared with: Public" in replay.screens[screen]
    replay.screens[screen] = replay.screens[screen].replace(
        "55m•Shared with: Public", header
    )
    with pytest.raises(InteractionError):
        browser.read_more(source, max_scrolls=0)
    assert len(replay.taps) == (1 if stage == "expansion" else 2)
    assert not replay.gestures
    assert not browser.browsing_valid


def test_collapse_cannot_reverse_to_original_minute(running):
    replay, browser, source = running
    replay.screens["returned"] = replay.screens["returned"].replace(
        "55m•Shared with: Public", "54m•Shared with: Public"
    )
    with pytest.raises(InteractionError, match="restore the selected occurrence"):
        browser.read_more(source, max_scrolls=0)
    assert replay.taps == ["more", replay.body]
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "before,after",
    [
        ("Fixture Airport", "Different Airport"),
        ("A captured short fixture caption", "An unrelated caption"),
    ],
)
def test_clock_increment_cannot_replace_author_or_caption(running, before, after):
    replay, browser, source = running
    replay.screens["expanded"] = replay.screens["expanded"].replace(before, after)
    with pytest.raises(InteractionError, match="Cannot verify native post text"):
        browser.read_more(source, max_scrolls=0)
    assert replay.taps == ["more"]
    assert not browser.browsing_valid


def test_minute_refresh_keeps_native_return_media_guard(running):
    replay, browser, source = running
    root = etree.fromstring(replay.screens["returned"].encode())
    author = root.xpath('.//*[@text="Fixture Airport"]')[0]
    card = next(
        node
        for node in author.iterancestors()
        if node.getparent() is not None
        and node.getparent().get("resource-id") == "android:id/list"
    )
    photo = card.xpath('.//*[@content-desc="Photo"]')[0]
    photo.getparent().remove(photo)
    replay.screens["returned"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError, match="original collapsed caption"):
        browser.read_more(source, max_scrolls=0)
    assert replay.taps == ["more", replay.body]
    assert not browser.browsing_valid
