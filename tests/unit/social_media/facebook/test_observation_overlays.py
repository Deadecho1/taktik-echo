"""Captured external notifications must clear before an occurrence is observed."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import ATTEMPTS


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml("reel-before-notification")
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    return replay, browser, browser.observe()


def captured_sequence(replay, captures):
    sequence = iter(captures)
    reads = []
    last = captures[-1]

    def read():
        nonlocal last
        last = next(sequence, last)
        reads.append(last)
        return last

    replay.dump_hierarchy = read
    return reads


@pytest.mark.parametrize("covered_reads", [1, 3, ATTEMPTS - 1])
def test_stationary_occurrence_waits_for_native_notification_to_clear(
    running, covered_reads
):
    replay, browser, source = running
    before = len(replay.taps)
    gestures = len(replay.gestures)
    reads = captured_sequence(
        replay,
        [xml("reel-with-notification")] * covered_reads
        + [xml("reel-before-notification")],
    )
    restored = browser.observe()
    assert restored.identity == source.identity
    assert len(reads) == covered_reads + 1
    assert len(replay.taps) == before
    assert len(replay.gestures) == gestures


def test_persistent_notification_refuses_after_bounded_reads(running):
    replay, browser, _ = running
    before = len(replay.taps)
    gestures = len(replay.gestures)
    reads = captured_sequence(replay, [xml("reel-with-notification")])
    with pytest.raises(InteractionError, match="obscured"):
        browser.observe()
    assert len(reads) == ATTEMPTS
    assert len(replay.taps) == before
    assert len(replay.gestures) == gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("when", ["covered", "cleared"])
@pytest.mark.parametrize("change", ["creator", "caption", "position"])
def test_notification_wait_does_not_accept_source_changes(running, when, change):
    replay, browser, _ = running
    screen = xml(
        "reel-with-notification" if when == "covered" else "reel-before-notification"
    )
    old, new = {
        "creator": ("Fixture Notification Creator", "Different Creator"),
        "caption": ("A fixture Reel caption", "A different Reel caption"),
        "position": ("[0,136][1080,2120]", "[0,137][1080,2121]"),
    }[change]
    reads = captured_sequence(
        replay, [xml("reel-with-notification"), screen.replace(old, new)]
    )
    before = len(replay.taps)
    with pytest.raises(InteractionError, match="changed outside navigation"):
        browser.observe()
    assert len(reads) == 2
    assert len(replay.taps) == before
    assert not browser.browsing_valid


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_notification_wait_preserves_interruption_and_foreground_checks(
    running, interruption
):
    replay, browser, _ = running
    reads = []

    def read():
        reads.append(True)
        if interruption == "cancel":
            replay.phone.configure(cancelled=lambda: True)
        elif interruption == "deadline":
            replay.phone.configure(deadline=replay.now)
        else:
            replay.app_current = lambda: {"package": "com.android.launcher3"}
        return xml("reel-with-notification")

    replay.dump_hierarchy = read
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
        "foreground": InteractionError,
    }[interruption]
    with pytest.raises(expected):
        browser.observe()
    assert len(reads) == 1
    assert not browser.browsing_valid


def test_copy_link_waits_for_notification_after_clipboard_receipt(running):
    replay, browser, source = running
    replay.transitions["reels", "More options"] = "reel-menu"
    replay.transitions["reel-menu", "Copy link "] = "receipt"
    original = replay.dump_hierarchy
    sequence = iter(
        [
            xml("reel-link-notification-receipt"),
            xml("reel-before-notification"),
            xml("reel-with-notification"),
            xml("reel-before-notification"),
        ]
    )

    def read():
        if replay.screen == "receipt":
            return next(sequence, xml("reel-before-notification"))
        return original()

    replay.dump_hierarchy = read
    reference = browser.copy_link(source)
    assert reference.source_key == source.source_key
    assert reference.url == "https://www.facebook.com/share/r/FixtureNotification/"
    assert browser.observe().identity == source.identity
    assert replay.taps.count("Copy link ") == 1


def test_observation_does_not_wait_out_a_changed_clipboard_receipt(running):
    replay, browser, source = running
    replay.transitions["reels", "More options"] = "reel-menu"
    replay.transitions["reel-menu", "Copy link "] = "receipt"
    original = replay.dump_hierarchy
    sequence = iter(
        [
            xml("reel-link-notification-receipt"),
            xml("reel-before-notification"),
            xml("reel-link-notification-receipt").replace(
                "FixtureNotification/", "ChangedReceipt/"
            ),
            xml("reel-before-notification"),
        ]
    )

    def read():
        if replay.screen == "receipt":
            return next(sequence, xml("reel-before-notification"))
        return original()

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps.count("Copy link ") == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize("variant", ["missing", "duplicate", "no_overlay"])
def test_observation_refuses_without_unique_occluded_source(running, variant):
    replay, browser, _ = running
    root = etree.fromstring(xml("reel-with-notification").encode())
    card = root.xpath('.//*[@content-desc="Reels tab details"]')[0]
    if variant == "missing":
        card.getparent().remove(card)
    elif variant == "duplicate":
        card.getparent().append(deepcopy(card))
    else:
        root.remove(root[-1])
        player = card.xpath('.//*[@content-desc="Tap to show video controls"]')[0]
        etree.SubElement(player, "node", package="com.facebook.katana")
    reads = captured_sequence(replay, [etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.observe()
    assert len(reads) == 1
    assert not browser.browsing_valid
