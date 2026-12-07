"""Partly clipped recommendation controls remain excluded from native gestures."""

from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionCancelled, InteractionError
from taktik.core.shared.ui.geometry import bounds, intersection
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import scroll_region
from taktik.core.social_media.facebook.ui.screen import read_screen


def suggested_stories(root):
    return root.xpath(
        './/*[@clickable="true" and contains(@content-desc,"story, Suggested")]'
    )


@pytest.mark.parametrize("seed", [1, 7, 19, 42, 73])
def test_public_startup_never_gestures_through_clipped_story_cards(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay("before", seed=seed)
    replay.screens = {
        "before": xml("home-clipped-stories-before"),
        "after": xml("home-clipped-stories-after"),
    }
    replay.next_scroll = "after"
    browser = FacebookBrowser(replay.phone, {"reels"})
    try:
        with pytest.raises(InteractionError, match="Cannot verify movement"):
            browser.start(ACCOUNT, "reels")
        assert len(replay.gestures) == 1 and not replay.taps
        assert not browser.browsing_valid
        points = replay.gestures[0]
        path = (
            min(x for x, y in points),
            min(y for x, y in points),
            max(x for x, y in points) + 1,
            max(y for x, y in points) + 1,
        )
        root = etree.fromstring(replay.screens["before"].encode())
        assert all(
            intersection(path, bounds(node)) is None for node in suggested_stories(root)
        )
        screen = read_screen(replay.screens["before"], (1080, 2340))
        assert intersection(path, screen.control("360 photo").bounds) is None
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("anonymous", [False, True])
def test_clipped_card_cannot_be_the_only_gesture_surface(anonymous):
    root = etree.fromstring(xml("home-clipped-stories-before").encode())
    card = suggested_stories(root)[-1]
    rect = bounds(card)
    if anonymous:
        for node in card.iter("node"):
            node.set("text", "")
            node.set("content-desc", "")
    screen = read_screen(etree.tostring(root, encoding="unicode"), (1080, 2340))
    screen = replace(screen, scroll_regions=(rect,))
    with pytest.raises(InteractionError, match="No native scroll region"):
        scroll_region(screen)


@pytest.mark.parametrize("target", ["card", "parent"])
def test_unknown_card_geometry_prevents_input(monkeypatch, target):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    root = etree.fromstring(xml("home-clipped-stories-before").encode())
    card = suggested_stories(root)[-1]
    node = card if target == "card" else card.getparent().getparent()
    node.set("bounds", "unknown")
    replay = Replay("boundary")
    replay.screens["boundary"] = etree.tostring(root, encoding="unicode")
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        with pytest.raises(InteractionError, match="No native scroll region"):
            browser.start(ACCOUNT, "home")
        assert not replay.taps and not replay.gestures and not browser.browsing_valid
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "version", "foreground"]
)
def test_clipped_card_startup_retains_lifecycle_guards(monkeypatch, interruption):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay("boundary")
    replay.screens["boundary"] = xml("home-clipped-stories-before")
    if interruption == "cancel":
        replay.phone.configure(cancelled=lambda: True)
    elif interruption == "deadline":
        replay.phone.configure(deadline=replay.now)
    elif interruption == "version":
        replay.version_code += 1
    else:
        replay.app_current = lambda: {
            "package": "com.google.android.apps.nexuslauncher",
            "activity": ".NexusLauncherActivity",
        }
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        with pytest.raises((InteractionError, InteractionCancelled)):
            browser.start(ACCOUNT, "home")
        assert not replay.taps and not replay.gestures and not browser.browsing_valid
    finally:
        replay.phone.close().require()
