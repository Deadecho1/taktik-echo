"""Caption expansion must not activate embedded native links."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError, Status
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

CAPTION = "#fixturecaptionone #fixturecaptiontwo #fixturecaptionthree"


def caption_node(root):
    return root.xpath(
        './/*[@class="android.widget.Button" and @content-desc=$label]', label=CAPTION
    )[0]


def running(monkeypatch, source=None, seed=6):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["reels"] = source or xml("reel-caption-links")
    replay.screens["caption-search"] = xml("reel-caption-link-search")
    replay.transitions["reels", "#fixturecaptiontwo"] = "caption-search"
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, source


def test_captured_caption_links_refuse_without_tapping(monkeypatch):
    replay, browser, source = running(monkeypatch)
    with pytest.raises(InteractionError) as failure:
        browser.read_more(source)
    assert failure.value.result.status == Status.UNSUPPORTED
    assert not replay.taps
    assert not replay.gestures
    assert replay.screen == "reels"


@pytest.mark.parametrize("seed", [1, 2, 3, 6, 9])
def test_caption_expands_through_free_area_beside_embedded_links(monkeypatch, seed):
    # Synthetic link widths and height growth isolate target selection from native coverage.
    root = etree.fromstring(xml("reel-caption-links").encode())
    caption = caption_node(root)
    caption[0].set("bounds", "[33,2041][318,2087]")
    caption[1].set("bounds", "[328,2041][530,2087]")
    replay, browser, source = running(
        monkeypatch, etree.tostring(root, encoding="unicode"), seed
    )
    caption.set("bounds", "[33,1970][904,2087]")
    caption.getparent().set("bounds", "[33,1970][904,2087]")
    replay.screens["expanded"] = etree.tostring(root, encoding="unicode")
    replay.transitions["reels", CAPTION] = "expanded"
    points = []
    original = replay.click

    def click(x, y):
        points.append((x, y))
        original(x, y)

    replay.click = click
    report = browser.read_more(source)
    assert report["expanded"] is True
    assert report["text_complete"] is None
    assert browser.observe().identity == source.identity
    assert replay.taps == [CAPTION]
    assert len(points) == 1
    assert 530 <= points[0][0] < 904
    assert not replay.gestures


@pytest.mark.parametrize(
    "variant",
    [
        "full_width_link",
        "unlabeled_child",
        "narrow_child",
        "unknown_bounds",
        "overlapping_sibling",
        "outside_card",
        "unlabeled_outside_card",
        "playback_label_on_button",
        "disabled_child",
        "hidden_child",
    ],
)
def test_caption_refuses_unsafe_control_geometry_from_fresh_read(monkeypatch, variant):
    root = etree.fromstring(xml("reel-caption-links").encode())
    caption = caption_node(root)
    # Start with a synthetically usable area, then change it after the observation.
    caption[1].set("bounds", "[428,2041][600,2087]")
    replay, browser, source = running(
        monkeypatch, etree.tostring(root, encoding="unicode")
    )
    child = caption[1]
    if variant == "full_width_link":
        child.set("bounds", caption.get("bounds"))
    elif variant == "unknown_bounds":
        child.set("bounds", "unreadable")
    elif variant == "narrow_child":
        child.set("bounds", "[428,2041][650,2087]")
        narrow = deepcopy(child)
        narrow.set("bounds", "[770,2041][780,2087]")
        caption.append(narrow)
    else:
        child.set("bounds", "[428,2041][904,2087]")
        if variant == "unlabeled_child":
            child.set("text", "")
            child.set("class", "android.view.ViewGroup")
        elif variant == "overlapping_sibling":
            caption.remove(child)
            caption.getparent().append(child)
        elif variant in {"outside_card", "unlabeled_outside_card"}:
            caption.remove(child)
            card = root.xpath('.//*[@content-desc="Reels tab details"]')[0]
            card.getparent().append(child)
            if variant == "unlabeled_outside_card":
                child.set("text", "")
                child.set("class", "android.view.ViewGroup")
        elif variant == "playback_label_on_button":
            child.set("text", "Tap to show video controls")
        elif variant == "disabled_child":
            child.set("enabled", "false")
        elif variant == "hidden_child":
            child.set("visible-to-user", "false")
    replay.screens["reels"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError) as failure:
        browser.read_more(source)
    assert failure.value.result.status == Status.UNSUPPORTED
    assert not replay.taps
    assert not replay.gestures
    assert replay.screen == "reels"


def test_caption_input_failure_is_not_retried(monkeypatch):
    root = etree.fromstring(xml("reel-caption-links").encode())
    caption_node(root)[1].set("bounds", "[428,2041][600,2087]")
    replay, browser, source = running(
        monkeypatch, etree.tostring(root, encoding="unicode")
    )
    calls = []

    def uncertain_input(*args, **kwargs):
        calls.append(args)
        raise OSError("Native input outcome is unknown")

    replay.long_click = uncertain_input
    with pytest.raises(InteractionError, match="Native input outcome is unknown"):
        browser.read_more(source)
    assert len(calls) == 1
    assert not browser.browsing_valid
