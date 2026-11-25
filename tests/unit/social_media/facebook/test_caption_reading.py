"""Separate native text extent from the number of sampled detail viewports."""

from copy import deepcopy
from types import SimpleNamespace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.text_reading import (
    CaptionReading,
)
from taktik.core.social_media.facebook.ui.models import Span


def detail_pages(long_text):
    """Synthetic paragraphs in captured detail ancestry, without timestamp metadata."""
    root = etree.fromstring(xml("home-expanded").encode())
    for node in root.iter("node"):
        if "Shared with:" in node.get("text", "") or "Shared with:" in node.get(
            "content-desc", ""
        ):
            node.set("text", "")
            node.set("content-desc", "")
    caption = root.xpath('.//*[starts-with(@text,"A synthetic caption")]')[0]
    parent = caption.getparent()
    texts = [
        caption.get("text"),
        "A separately visible middle paragraph provides native traversal evidence. "
        * 3,
        "The final paragraph ends this captured source.",
    ]
    rectangles = (
        [(73, 450, 1014, 700), (73, 1250, 1014, 1550), (73, 2250, 1014, 2600)]
        if long_text
        else [(73, 600, 1014, 850), (73, 1250, 1014, 1550), (73, 2000, 1014, 2270)]
    )
    for child in list(parent):
        parent.remove(child)
    for text, (left, top, right, bottom) in zip(texts, rectangles):
        node = deepcopy(caption)
        for child in list(node):
            node.remove(child)
        node.set("text", text)
        node.set("content-desc", text)
        node.set("bounds", f"[{left},{top}][{right},{bottom}]")
        parent.append(node)
    for node in (parent, *parent.iterancestors("node")):
        if node.get("class") == "androidx.recyclerview.widget.RecyclerView":
            break
        left, top, right, _ = bounds(node)
        bottom = max(2274, rectangles[-1][3])
        node.set("bounds", f"[{left},{min(top, 450)}][{right},{bottom}]")
    first = etree.tostring(root, encoding="unicode")
    card = root.xpath('.//*[starts-with(@content-desc,"More options for ")]')[
        0
    ].getparent()
    for node in card.iter("node"):
        rect = bounds(node)
        if rect:
            left, top, right, bottom = rect
            node.set("bounds", f"[{left},{top - 800}][{right},{bottom - 800}]")
    return first, etree.tostring(root, encoding="unicode"), "\n".join(texts)


@pytest.mark.parametrize("long_text", [False, True])
@pytest.mark.parametrize("max_scrolls", [0, 1])
def test_public_detail_coverage_requires_reading_and_native_extent(
    monkeypatch, long_text, max_scrolls
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    first, second, text = detail_pages(long_text)
    replay = Replay()
    replay.screens.update(first=first, second=second)
    replay.transitions["home", "more"] = "first"
    replay.returns.update(first="home", second="home")
    replay.next_scroll = "second"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage, max_scrolls=max_scrolls)
    assert report["reading_viewports"] == (2 if max_scrolls else None)
    assert report["text_exceeds_viewport"] == (long_text if max_scrolls else None)
    assert report["text_complete"] is bool(max_scrolls)
    if max_scrolls:
        assert report["text"] == text
    expected_missing = [] if long_text and max_scrolls else ["long_caption"]
    assert coverage.missing({"long_caption"}) == expected_missing
    assert browser.observe().identity == source.identity


def sample(reading, parts, displacement=0, viewport=(0, 0, 100, 100)):
    reading.observe(
        SimpleNamespace(viewport=viewport),
        SimpleNamespace(spans=tuple(Span(text, rect, True) for text, rect in parts)),
        displacement,
    )


def test_final_complete_view_does_not_count_earlier_repositioning():
    reading = CaptionReading(("beginning", "ending"))
    sample(reading, [("beginning", (0, 70, 100, 80))])
    sample(
        reading, [("beginning", (0, 10, 100, 20)), ("ending", (0, 40, 100, 50))], -60
    )
    assert reading.viewports == 1
    assert not reading.exceeds_viewport


def test_minimum_cover_ignores_redundant_partial_views():
    reading = CaptionReading(("a", "b", "c"))
    a, b, c = ("a", (0, 10, 100, 20)), ("b", (0, 30, 100, 40)), ("c", (0, 50, 100, 60))
    sample(reading, [a])
    assert reading.viewports is None
    assert not reading.exceeds_viewport
    sample(reading, [a, b])
    sample(reading, [b, c])
    assert reading.viewports == 2


@pytest.mark.parametrize("change", ["geometry", "viewport"])
def test_inconsistent_geometry_never_proves_long_text(change):
    reading = CaptionReading(("beginning", "middle", "ending"))
    sample(reading, [("beginning", (0, 10, 100, 20)), ("middle", (0, 80, 100, 90))])
    sample(
        reading,
        [
            ("middle", (0, 9 if change == "geometry" else 10, 100, 20)),
            ("ending", (0, 80, 100, 90)),
        ],
        -70,
        (0, 0, 100, 99) if change == "viewport" else (0, 0, 100, 100),
    )
    assert reading.viewports == 2
    assert not reading.exceeds_viewport
