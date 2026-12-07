"""One clipped native parent retains identity only for bounded no-input readiness."""

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_reel_readiness import frames

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen

BEFORE = "reel-single-parent-before"
PENDING = "reel-single-parent-pending"


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml(BEFORE)
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    try:
        yield replay, browser, browser.observe()
    finally:
        replay.phone.close().require()


def test_single_parent_keeps_only_pending_creator_identity():
    before = read_screen(xml(BEFORE), (1080, 2340)).posts[0]
    screen = read_screen(xml(PENDING), (1080, 2340))
    assert len(screen.posts) == 1
    pending = screen.posts[0]
    assert pending.content_key == before.content_key
    assert pending.context["author_layout_pending"]
    assert not pending.observable and pending.author is None
    assert not any("View profile" in c.label for c in pending.controls)
    assert pending.caption is None
    assert "Fixture preview comment" not in pending.context["accessibility_caption"]


@pytest.mark.parametrize("pending_reads", [1, 3, 7])
def test_single_parent_clearance_preserves_occurrence_without_input(
    running, pending_reads
):
    replay, browser, source = running
    taps, gestures = list(replay.taps), list(replay.gestures)
    reads = frames(replay, [xml(PENDING)] * pending_reads + [xml(BEFORE)])
    current = browser.observe(previous=source)
    assert current.identity == source.identity
    assert len(reads) == pending_reads + 1
    assert replay.taps == taps and replay.gestures == gestures


def test_persistent_single_parent_clipping_stops_after_eight_reads(running):
    replay, browser, source = running
    taps, gestures = list(replay.taps), list(replay.gestures)
    reads = frames(replay, [xml(PENDING)])
    with pytest.raises(InteractionError, match="Reel author layout did not settle"):
        browser.observe(previous=source)
    assert len(reads) == 8
    assert replay.taps == taps and replay.gestures == gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect",
    [
        "hidden",
        "disabled",
        "foreign",
        "interactive",
        "scrollable",
        "named",
        "class",
        "bounds",
        "three_parents",
        "separated_parents",
        "unequal_parents",
    ],
)
def test_single_clipping_preserves_strict_native_parent_requirements(defect):
    from lxml import etree

    root = etree.fromstring(xml(PENDING).encode())
    author = root.xpath(
        './/*[contains(@content-desc,"Privacy setting Public. View profile")]'
    )[0]
    ancestors = list(author.iterancestors("node"))
    wrapper = ancestors[2]
    attributes = {
        "hidden": ("visible-to-user", "false"),
        "disabled": ("enabled", "false"),
        "foreign": ("package", "com.example.other"),
        "interactive": ("clickable", "true"),
        "scrollable": ("scrollable", "true"),
        "named": ("content-desc", "Unknown container"),
        "class": ("class", "android.widget.ScrollView"),
        "bounds": ("bounds", "invalid"),
    }
    if defect in attributes:
        wrapper.set(*attributes[defect])
    elif defect == "three_parents":
        for node in ancestors[:2]:
            node.set("bounds", wrapper.get("bounds"))
    elif defect == "separated_parents":
        ancestors[0].set("bounds", wrapper.get("bounds"))
    else:
        ancestors[1].set("bounds", "[0,1878][948,2088]")
    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert not any(p.context.get("author_layout_pending") for p in screen.posts)


@pytest.mark.parametrize(
    "changed", ["Fixture Return Creator", "Fixture return caption."]
)
def test_single_parent_wait_rejects_changed_source(running, changed):
    replay, browser, source = running
    taps, gestures = list(replay.taps), list(replay.gestures)
    reads = frames(
        replay, [xml(PENDING), xml(BEFORE).replace(changed, "Different source")]
    )
    with pytest.raises(InteractionError):
        browser.observe(previous=source)
    assert len(reads) == 2
    assert replay.taps == taps and replay.gestures == gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "interruption", ["version", "foreground", "cancel", "deadline"]
)
def test_single_parent_wait_keeps_lifecycle_guards(running, monkeypatch, interruption):
    from taktik.core.shared.phone_interaction import (
        InteractionCancelled,
        SessionExpired,
    )

    replay, browser, source = running
    taps, gestures = list(replay.taps), list(replay.gestures)
    original = replay.phone.wait

    def wait(*args, **kwargs):
        if interruption == "version":
            replay.version_code += 1
        elif interruption == "foreground":
            replay.app_current = lambda: {
                "package": "com.example.other",
                "activity": ".MainActivity",
            }
        elif interruption == "cancel":
            replay.phone.configure(cancelled=lambda: True)
        else:
            replay.phone.configure(deadline=replay.now)
        return original(*args, **kwargs)

    monkeypatch.setattr(replay.phone, "wait", wait)
    frames(replay, [xml(PENDING)])
    expected = {"cancel": InteractionCancelled, "deadline": SessionExpired}.get(
        interruption, InteractionError
    )
    with pytest.raises(expected):
        browser.observe(previous=source)
    assert replay.taps == taps and replay.gestures == gestures
    assert not browser.browsing_valid


def test_pending_single_parent_cannot_supply_a_gesture():
    from taktik.core.social_media.facebook.services.browsing.navigation import (
        scroll_region,
    )

    with pytest.raises(InteractionError, match="Cannot gesture"):
        scroll_region(read_screen(xml(PENDING), (1080, 2340)))
