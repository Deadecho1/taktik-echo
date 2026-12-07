"""Native unrelated-card cover through public browsing and the real Phone adapter.

Account startup chrome and frame delivery are simulated.
The captured partial notification proves no new physical inspection or return.
"""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_observation_overlays import captured_sequence

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.constants import PACKAGE
from taktik.core.social_media.facebook.ui.screen import read_screen

BEFORE = "home-unselected-notification-before"
AFTER = "home-unselected-notification-after"
SELECTED = "Fixture Selected Author"


def startup_frame():
    """Pair the native feed with existing synthetic account-startup chrome."""
    root = etree.fromstring(xml(BEFORE).encode())
    facebook = next(node for node in root if node.get("package") == PACKAGE)
    chrome = etree.fromstring(xml("home").encode()).xpath(
        './/*[starts-with(@content-desc,"Home, tab")]/..'
    )[0]
    chrome.set("drawing-order", "99")
    facebook[0].append(chrome)
    return etree.tostring(root, encoding="unicode")


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["home"] = startup_frame()
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    replay.screens["home"] = xml(BEFORE)
    browser.advance()
    source = browser.observe()
    assert source.author_display_name == SELECTED
    replay.taps.clear()
    replay.gestures.clear()
    try:
        yield replay, browser, source
    finally:
        replay.phone.close().require()


def test_native_overlay_preserves_selected_content_and_masks_the_previous_card():
    before = read_screen(xml(BEFORE), (1080, 2340))
    after = read_screen(xml(AFTER), (1080, 2340))
    assert before.posts[1] == after.posts[1]
    assert before.posts[0].observable and not after.posts[0].observable
    assert before.posts[0].content_key != after.posts[0].content_key
    assert (44, 0, 1036, 510) in after.overlays


def test_captured_notification_arrival_and_departure_keep_the_public_occurrence(
    running,
):
    replay, browser, source = running
    captures = [xml(BEFORE), xml(AFTER), xml(AFTER), xml(BEFORE)]
    reads = captured_sequence(replay, captures)
    for _ in captures:
        current = browser.observe(previous=source)
        assert current.identity == source.identity
        assert current.source_key == source.source_key
    assert len(reads) == len(captures)
    assert browser.browsing_valid
    assert not replay.taps and not replay.gestures


def test_public_shared_reading_keeps_embedded_more_unavailable_under_unrelated_cover(
    running,
):
    replay, browser, source = running
    captured_sequence(replay, [xml(BEFORE)] * 3 + [xml(AFTER)])
    report = browser.read_more(source)
    assert report["text"] == "Outer commentary" and report["text_complete"] is True
    embedded = report["shared_post"]
    assert embedded["stop_reason"] == "expansion_unavailable"
    assert embedded["text_complete"] is False and embedded["scrolls"] == 0
    assert browser.observe(previous=source).identity == source.identity
    assert not replay.taps and not replay.gestures


def changed_frame(change):
    root = etree.fromstring(xml(AFTER).encode())
    facebook = next(node for node in root if node.get("package") == PACKAGE)
    overlay = next(node for node in root if node.get("bounds") == "[44,0][1036,510]")
    if change == "selected_obstruction":
        overlay.set("bounds", "[44,1800][1036,2340]")
    elif change == "source_movement":
        menu = next(
            node
            for node in facebook.iter("node")
            if node.get("content-desc") == f"More options for {SELECTED}’s post"
        )
        menu.getparent().getparent().set("bounds", "[0,1855][1080,2340]")
    else:
        if change == "no_overlay":
            root.remove(overlay)
        text, replacement = {
            "selected_caption": ("Outer commentary", "Changed commentary"),
            "selected_metadata": (
                "AI content•Nov 22•Shared with: Public",
                "AI content•Nov 21•Shared with: Public",
            ),
            "unselected_caption": (
                "Earlier captured caption … more",
                "Changed covered caption … more",
            ),
            "no_overlay": (
                "Earlier captured caption … more",
                "Changed uncovered caption … more",
            ),
            "media_kind": ("Photo", "Play video"),
        }[change]
        nodes = [
            node
            for node in facebook.iter("node")
            if (node.get("text") or node.get("content-desc")) == text
        ]
        assert nodes
        for node in nodes:
            for attribute in ("text", "content-desc"):
                if node.get(attribute) == text:
                    node.set(attribute, replacement)
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize(
    "change",
    [
        "selected_obstruction",
        "selected_caption",
        "selected_metadata",
        "unselected_caption",
        "media_kind",
        "source_movement",
        "no_overlay",
    ],
)
def test_selected_obstruction_and_real_content_changes_remain_refused(running, change):
    replay, browser, source = running
    captured_sequence(replay, [changed_frame(change)])
    with pytest.raises(InteractionError):
        browser.observe(previous=source)
    assert not browser.browsing_valid
    assert not replay.taps and not replay.gestures


def test_foreground_loss_still_refuses_before_reading_native_hierarchy(running):
    replay, browser, source = running
    reads = captured_sequence(replay, [xml(AFTER)])
    replay.app_current = lambda: {
        "package": "com.example.other",
        "activity": ".MainActivity",
    }
    with pytest.raises(InteractionError, match="Facebook is not foreground"):
        browser.observe(previous=source)
    assert not reads and not browser.browsing_valid
    assert not replay.taps and not replay.gestures
