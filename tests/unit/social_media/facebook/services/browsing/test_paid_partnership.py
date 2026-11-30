"""Captured paid-partnership attribution through public Browser and Phone."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.ui.geometry import bounds, intersection, text_of
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

DISCLOSURE = "Paid partnership with Fixture Partner"


@pytest.fixture(params=[3, 19])
def running(monkeypatch, request):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=request.param)
    replay.screens["reels"] = xml("reel-paid-partnership")
    browser = FacebookBrowser(replay.phone, {"reels"})
    try:
        browser.start(ACCOUNT, "reels")
        yield replay, browser, browser.observe()
    finally:
        replay.phone.close().require()


def test_disclosure_and_preview_never_supply_creator_or_authored_text(running):
    replay, browser, source = running
    before = list(replay.taps), list(replay.gestures)
    assert source.author_display_name == "Fixture Creator"
    assert source.username == ""
    assert source.author_profile_url is None and source.author_native_id is None
    assert source.post_url is None and source.native_post_id is None
    assert source.caption == "" and source.caption_type == "unknown"
    assert source.post_context["accessibility_caption"] == (
        "Fixture caption mentions @fixturepartner ...."
    )
    assert source.post_context["caption_complete"] is None
    assert source.post_context["advertising"] == [DISCLOSURE]
    current = browser.observe(previous=source)
    assert (current.identity, current.source_key) == (
        source.identity,
        source.source_key,
    )
    assert current.post_context["advertising"] == [DISCLOSURE]
    assert (replay.taps, replay.gestures) == before


def test_public_pager_avoids_disclosure_caption_preview_and_action_controls(running):
    replay, browser, source = running
    events = []
    replay.phone.configure(diagnostic=events.append)
    before_taps, before_gestures = list(replay.taps), len(replay.gestures)
    # The successor is a separate capture in an explicitly synthetic order.
    replay.next_scroll = "synthetic-successor"
    replay.screens["synthetic-successor"] = xml("reels")
    browser.advance()
    successor = browser.observe()
    assert successor.identity != source.identity
    assert successor.source_key != source.source_key
    assert successor.post_context["advertising"] == []
    assert successor.post_context.get("organic") is None
    assert replay.taps == before_taps
    assert len(replay.gestures) == before_gestures + 1
    gestures = [event for event in events if event["action"] == "gesture_geometry"]
    assert len(gestures) == 1 and gestures[0]["intent"] == "page"
    controls = etree.fromstring(xml("reel-paid-partnership").encode()).xpath(
        './/*[@clickable="true"]'
    )
    unsafe = [
        node
        for node in controls
        if node.get("class") in {"android.widget.Button", "android.app.ActionBar$Tab"}
        or text_of(node) == DISCLOSURE
    ]
    assert any(text_of(node) == DISCLOSURE for node in unsafe)
    assert any(text_of(node).startswith("Fixture Preview A.") for node in unsafe)
    for node in unsafe:
        assert not intersection(gestures[0]["region"], bounds(node))


def test_absent_native_label_does_not_establish_organic_content(running):
    replay, browser, source = running
    root = etree.fromstring(replay.screens["reels"].encode())
    disclosure = root.xpath(
        './/*[@clickable="true" and @content-desc="Paid partnership with Fixture Partner"]'
    )[0]
    disclosure.getparent().remove(disclosure)
    replay.screens["reels"] = etree.tostring(root, encoding="unicode")
    current = browser.observe(previous=source)
    assert current.identity == source.identity
    assert current.post_context["advertising"] == []
    assert current.post_context.get("organic") is None
    assert current.author_display_name == source.author_display_name
