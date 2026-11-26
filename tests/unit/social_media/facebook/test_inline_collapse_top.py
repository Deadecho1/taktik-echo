"""Native links can receive taps above their declared boxes on lower text rows."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


def startup_chrome(raw):
    """Synthetic startup footer leaves the native source caption uncovered."""
    root = etree.fromstring(raw.encode())
    chrome = etree.fromstring(xml("home").encode()).xpath(
        './/*[starts-with(@content-desc,"Home, tab")]/..'
    )[0]
    chrome.set("drawing-order", "99")
    for node in chrome.iter("node"):
        left, top, right, bottom = bounds(node)
        node.set("bounds", f"[{left},{top + 104}][{right},{min(bottom + 104, 2340)}]")
    next(n for n in root if n.get("package") == "com.facebook.katana")[0].append(chrome)
    return etree.tostring(root, encoding="unicode")


def running(monkeypatch, seed=1):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    for name in ("collapsed", "expanded", "readable", "restored", "search"):
        replay.screens[name] = xml(f"home-collapse-top-{name}")
    raw = replay.screens["collapsed"]
    replay.screens["collapsed"] = startup_chrome(raw)
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "collapsed"
    replay.transitions["collapsed", "more"] = "expanded"
    replay.next_scroll = "readable"
    original_click = replay.click
    points = []

    def click(x, y):
        if replay.screen == "readable":
            points.append((x, y))
            replay.taps.append("collapse")
            # Native top32 probe restored this exact source; the lower-band tap
            # opened Search even though its point was above the hashtag boxes.
            replay.screen = "restored" if 1789 <= y < 1821 else "search"
        else:
            original_click(x, y)

    replay.click = click
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    browser.advance()
    replay.screens["collapsed"] = raw
    source = browser.observe()
    assert source.author_display_name == "Fixture Top Creator"
    replay.taps.clear()
    return replay, browser, source, points


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_native_multiline_leading_caption_collapses_from_top_line(monkeypatch, seed):
    replay, browser, source, points = running(monkeypatch, seed)
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage)
    assert report["expanded"] and report["text_complete"]
    assert report["scrolls"] == 1
    assert browser.observe().identity == source.identity
    assert len(points) == 1 and 1789 <= points[0][1] < 1821
    assert replay.taps == ["more", "collapse"]
    assert coverage.missing({"long_caption"}) == ["long_caption"]


@pytest.mark.parametrize("variant", ["leading_blank_line", "clipped_top"])
def test_unknown_first_text_row_has_no_collapse_target(variant):
    from taktik.core.social_media.facebook.ui.captions import inline_collapse_target

    tree = etree.fromstring(xml("home-collapse-top-readable").encode())
    caption = next(
        n
        for n in tree.iter("node")
        if n.get("text", "").startswith("A fixture caption begins")
    )
    viewport = (0, 136, 1080, 2274)
    if variant == "leading_blank_line":
        for attr in ("text", "content-desc"):
            caption.set(attr, "\n" + caption.get(attr))
    else:
        viewport = (0, 1800, 1080, 2274)
    window = next(n for n in tree if n.get("package") == "com.facebook.katana")
    assert inline_collapse_target(window, caption, viewport, ()) is None
