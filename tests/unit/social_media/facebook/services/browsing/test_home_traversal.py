"""Captured unsafe jumps and explicitly synthetic intermediate drag geometry."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


def feed_row(node):
    while node.getparent().get("class") != "androidx.recyclerview.widget.RecyclerView":
        node = node.getparent()
    return node


def trajectory():
    before = etree.fromstring(xml("home-before-anchor-loss").encode())
    after = etree.fromstring(xml("home-after-anchor-loss").encode())
    selector = './/*[starts-with(@content-desc,"More options for ")]'
    pending = feed_row(before.xpath(selector)[-1])
    revealed = deepcopy(feed_row(after.xpath(selector)[0]))
    shift = bounds(pending)[1] - bounds(revealed)[1]
    for node in revealed.iter("node"):
        left, top, right, bottom = bounds(node)
        node.set("bounds", f"[{left},{top + shift}][{right},{bottom + shift}]")
    pending.getparent().replace(pending, revealed)

    def frame(offset):
        root = deepcopy(before)
        for row in [feed_row(n) for n in root.xpath(selector)]:
            for node in list(row.iter("node")):
                left, top, right, bottom = bounds(node)
                top, bottom = top - offset, bottom - offset
                if bottom <= 136 or top >= 2340:
                    node.getparent().remove(node)
                else:
                    node.set(
                        "bounds",
                        f"[{left},{max(136, top)}][{right},{min(2340, bottom)}]",
                    )
        return etree.tostring(root, encoding="unicode")

    return frame


@pytest.mark.parametrize("seed", [1, 5, 8, 13])
@pytest.mark.parametrize("toolbar", [False, True])
def test_home_transfers_movement_anchors_before_source_header_leaves(
    monkeypatch, seed, toolbar
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    frame = trajectory()
    replay.screens["start"] = with_home_chrome(frame(0))
    if toolbar:
        root = etree.fromstring(replay.screens["start"].encode())
        header = (
            etree.fromstring(xml("home").encode())
            .xpath('.//*[@content-desc="Search Facebook"]')[0]
            .getparent()
        )
        header.set("drawing-order", "99")
        root[0][0].append(header)
        replay.screens["start"] = etree.tostring(root, encoding="unicode")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "start"
    original = replay.swipe_points
    offset = 0

    def scroll(points, duration):
        nonlocal offset
        if replay.screen == "own-settings":
            return original(points, duration)
        distance = points[0][1] - points[-1][1]
        replay.gestures.append(points)
        # Native Home retained its toolbar and content across eight 75-pixel drags.
        if toolbar and replay.screen == "start" and distance == 75:
            return
        offset += distance
        replay.screens["moved"] = frame(offset)
        replay.screen = "moved"

    replay.swipe_points = scroll
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    replay.gestures.clear()
    browser.advance()
    successor = browser.observe()
    assert successor.author_display_name == "Successor Author"
    assert successor.identity != source.identity
    assert browser.browsing_valid
    assert 1 < len(replay.gestures) <= 32
    assert not {"Interested", "Not interested", "Close"}.intersection(replay.taps)


def test_captured_jump_without_shared_visible_anchors_still_refuses(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["start"] = with_home_chrome(xml("home-before-anchor-loss"))
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "start"
    replay.next_scroll = "home-after-anchor-loss"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    with pytest.raises(InteractionError, match="context was lost"):
        browser.advance()
    assert not browser.browsing_valid
