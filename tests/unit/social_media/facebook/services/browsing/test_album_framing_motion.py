"""Captured fractional landmark estimates through public album inspection."""

import re

import pytest
from lxml import etree

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen

from ...replay import Replay, xml
from ...test_browser import ACCOUNT


def remap_rows(value, changes):
    return re.sub(
        r",(\d+)\]",
        lambda match: f",{changes.get(int(match[1]), int(match[1]))}]",
        value,
    )


@pytest.fixture
def album(monkeypatch, request):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    before = xml("home-album-framing-motion-before")
    if getattr(request, "param", None) == "low_header_clearance":
        before = remap_rows(
            before,
            {
                value: value - 1546
                for value in (1705, 1736, 1738, 1792, 1804, 1820, 1843, 1848)
            },
        )
    root = etree.fromstring(before.encode())
    chrome = etree.fromstring(xml("home").encode()).xpath(
        './/*[starts-with(@content-desc,"Home, tab")]/..'
    )[0]
    chrome.set("drawing-order", "99")
    root.xpath('./node[@package="com.facebook.katana"]')[0][0].append(chrome)
    replay = Replay()
    replay.screens["album-start"] = etree.tostring(root, encoding="unicode")
    replay.screens["album-after"] = xml("home-album-framing-motion-after")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        replay.screens["album-start"] = before
        source = browser.observe()
        assert source.author_display_name == "אלבום לדוגמה"
        replay.taps.clear()
        replay.gestures.clear()
        replay.next_scroll = "album-after"
        yield replay, browser, source
    finally:
        replay.phone.close().require()


def test_fractional_landmark_estimate_retains_rigid_native_album(album):
    replay, browser, source = album
    before, after = [
        read_screen(replay.screens[name], (1080, 2340))
        for name in ("album-start", "album-after")
    ]
    assert motion(before, after) == -346.75
    assert after.posts[0].author.bounds[1] - before.posts[0].author.bounds[1] == -347
    report = browser.inspect(source, index=0, frame_count=1, interval=0, max_scrolls=1)
    assert report["framing_movement"] == -346.75
    assert report["framing_scrolls"] == 1
    assert report["crop"] == (0, 1747, 536, 2274)
    assert report["total"] == 2 and report["partial"]
    assert len(report["frames"]) == 1
    assert browser.observe(previous=source).identity == source.identity
    assert len(replay.gestures) == 1 and not replay.taps


@pytest.mark.parametrize(
    ("old", "new", "estimate"),
    [
        ("[165,1389][709,1445]", "[165,1390][709,1446]", -346.5),
        ("[165,1389][709,1445]", "[165,1389][709,1446]", -346.75),
        ("[0,1747][536,2340]", "[0,1748][536,2340]", -346.75),
        ("[0,1747][536,2340]", "[1,1747][536,2340]", -346.75),
        ("[73,1551][1014,1658]", "[73,1552][1014,1659]", -346.5),
        ("[73,1551][1014,1658]", "[73,1556][1014,1663]", None),
        ("Photo 1 of 2", "Photo 2 of 2", None),
        ("Photo 1 of 2", "Photo 1 of 3", None),
        ("אלבום לדוגמה", "Different Album", None),
    ],
    ids=[
        "author_only_motion",
        "author_height_reflow",
        "media_only_motion",
        "media_width_change",
        "ambiguous_half_pixel",
        "inconsistent_independent_motion",
        "changed_index",
        "changed_count",
        "changed_source",
    ],
)
def test_fractional_estimate_never_masks_changed_ownership(album, old, new, estimate):
    replay, browser, source = album
    original = replay.screens["album-after"]
    if old == "[165,1389][709,1445]":
        changed = remap_rows(
            original,
            {1389: 1390, 1445: 1446} if new == "[165,1390][709,1446]" else {1445: 1446},
        )
    elif old == "[73,1551][1014,1658]":
        delta = 1 if new == "[73,1552][1014,1659]" else 5
        changed = remap_rows(original, {1551: 1551 + delta, 1658: 1658 + delta})
    else:
        changed = original.replace(old, new)
    assert changed != original
    replay.screens["album-after"] = changed
    if "Photo" not in old and old != "אלבום לדוגמה":
        assert (
            motion(
                read_screen(replay.screens["album-start"], (1080, 2340)),
                read_screen(changed, (1080, 2340)),
            )
            == estimate
        )
    screenshots = []
    replay.screenshot = lambda: screenshots.append(True)
    with pytest.raises(InteractionError):
        browser.inspect(source, max_scrolls=1)
    assert not browser.browsing_valid and not screenshots
    assert len(replay.gestures) == 1 and not replay.taps


@pytest.mark.parametrize("estimate", [None, -347.5, -348, -2, 0])
def test_independent_movement_must_support_native_translation(
    album, monkeypatch, estimate
):
    replay, browser, source = album
    monkeypatch.setattr(
        "taktik.core.social_media.facebook.services.browsing.inspection.motion",
        lambda *_: estimate,
    )
    screenshots = []
    replay.screenshot = lambda: screenshots.append(True)
    with pytest.raises(InteractionError):
        browser.inspect(source, max_scrolls=1)
    assert not browser.browsing_valid and not screenshots
    assert len(replay.gestures) == 1 and not replay.taps


@pytest.mark.parametrize("album", ["low_header_clearance"], indirect=True)
def test_insufficient_author_clearance_refuses_before_input(album):
    replay, browser, source = album
    assert source.post_context["album_count"] == 2
    with pytest.raises(InteractionError, match="retain the source header"):
        browser.inspect(source, max_scrolls=1)
    assert not replay.gestures and not replay.taps
