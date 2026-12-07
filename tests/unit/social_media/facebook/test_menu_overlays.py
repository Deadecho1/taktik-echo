"""Captured notification occlusion must clear before a source menu action."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_links import copied

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

BEFORE = "reel-menu-notification-before"
COVERED = "reel-menu-notification-covered"
CLEARED = "reel-menu-notification-cleared"


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml("reel-menu-notification-source")
    replay.transitions["reels", "More options"] = "menu"
    replay.transitions["menu", "Copy link "] = "copied"
    receipt = etree.fromstring(
        copied("https://www.facebook.com/share/r/MenuOverlay/").encode()
    )
    source = etree.fromstring(replay.screens["reels"].encode())
    receipt.replace(
        receipt[0], next(w for w in source if w.get("package") == "com.facebook.katana")
    )
    replay.screens["copied"] = etree.tostring(receipt, encoding="unicode")
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, browser.observe()


def frames(replay, values):
    original = replay.dump_hierarchy
    values = iter(values)
    latest = None
    reads = []

    def read():
        nonlocal latest
        if replay.screen == "menu":
            latest = next(values, latest)
            reads.append(latest)
            return latest
        value = original()
        if replay.screen == "copied":
            replay.screen = "reels"
        return value

    replay.dump_hierarchy = read
    return reads


@pytest.mark.parametrize("initial_reads", [1, 3])
def test_copy_waits_for_notification_clearance_and_stable_menu(
    running, monkeypatch, initial_reads
):
    replay, browser, source = running
    reads = frames(replay, [xml(BEFORE)] * initial_reads + [xml(COVERED), xml(CLEARED)])
    original = replay.phone.tap

    def tap(rect, **kwargs):
        if replay.screen == "menu":
            assert reads[-3:] == [xml(CLEARED)] * 3
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    result = browser.copy_link(source)
    assert result.source_key == source.source_key
    assert browser.observe().identity == source.identity
    assert replay.taps == ["More options", "Copy link "]
    assert not replay.gestures


@pytest.mark.parametrize("initial_reads,maximum_reads", [(1, 8), (3, 11)])
def test_persistent_notification_cannot_receive_a_menu_action(
    running, initial_reads, maximum_reads
):
    replay, browser, source = running
    reads = frames(replay, [xml(BEFORE)] * initial_reads + [xml(COVERED)])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(reads) == maximum_reads
    assert replay.taps == ["More options"]
    assert not browser.browsing_valid


@pytest.mark.parametrize("change", ["label", "selection", "viewport"])
def test_notification_clearance_cannot_hide_a_changed_menu(running, change):
    replay, browser, source = running
    root = etree.fromstring(xml(CLEARED).encode())
    if change == "viewport":
        root.xpath('.//*[@resource-id="android:id/content"]')[0].set(
            "bounds", "[0,140][1080,2274]"
        )
    else:
        control = root.xpath('.//*[@content-desc="Copy link "]')[0]
        attribute, value = (
            ("content-desc", "Changed action")
            if change == "label"
            else ("selected", "true")
        )
        control.set(attribute, value)
    frames(replay, [xml(BEFORE), xml(COVERED), etree.tostring(root)])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps == ["More options"]
    assert not browser.browsing_valid


def test_initially_obscured_menu_has_no_uncovered_reference(running):
    replay, browser, source = running
    frames(replay, [xml(COVERED), xml(CLEARED)])
    with pytest.raises(InteractionError, match="uncovered post menu"):
        browser.copy_link(source)
    assert replay.taps == ["More options"]


@pytest.mark.parametrize("initial_reads", [1, 3])
@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
def test_waiting_for_notification_retains_lifecycle_guards(
    running, monkeypatch, initial_reads, interruption
):
    replay, browser, source = running
    reads = frames(replay, [xml(BEFORE)] * initial_reads + [xml(COVERED), xml(CLEARED)])
    original = replay.phone.wait

    def wait(*args, **kwargs):
        if reads and reads[-1] == xml(COVERED):
            if interruption == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif interruption == "deadline":
                replay.phone.configure(deadline=replay.now)
            elif interruption == "foreground":
                replay.app_current = lambda: {
                    "package": "com.example.other",
                    "activity": ".MainActivity",
                }
            else:
                replay.version_code += 1
        return original(*args, **kwargs)

    monkeypatch.setattr(replay.phone, "wait", wait)
    expected = {"cancel": InteractionCancelled, "deadline": SessionExpired}.get(
        interruption, InteractionError
    )
    with pytest.raises(expected):
        browser.copy_link(source)
    assert replay.taps == ["More options"]
    assert not browser.browsing_valid


@pytest.mark.parametrize("initial_reads", [1, 3])
def test_stale_receipt_is_not_waited_away_with_notification(running, initial_reads):
    replay, browser, source = running
    root = etree.fromstring(xml(COVERED).encode())
    root.append(
        etree.fromstring(copied("https://www.facebook.com/share/r/Stale/").encode())[-1]
    )
    reads = frames(
        replay,
        [xml(BEFORE)] * initial_reads + [etree.tostring(root), xml(CLEARED)],
    )
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(reads) == initial_reads + 1
    assert replay.taps == ["More options"]


def test_final_refresh_does_not_tap_old_geometry_after_clearance(running):
    from unit.social_media.facebook.test_menu_readiness import translated_menu

    replay, browser, source = running
    root = etree.fromstring(xml(CLEARED).encode())
    app = next(w for w in root if w.get("package") == "com.facebook.katana")
    root.remove(app)
    root.insert(0, app)
    shifted = translated_menu(etree.tostring(root, encoding="unicode"), -5)
    reads = frames(replay, [xml(BEFORE)] * 3 + [xml(COVERED), shifted])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(reads) == 7
    assert replay.taps == ["More options"]


@pytest.mark.parametrize("initial_reads", [1, 3])
def test_returning_notification_restarts_stable_sample_count(
    running, monkeypatch, initial_reads
):
    replay, browser, source = running
    reads = frames(
        replay,
        [xml(BEFORE)] * initial_reads
        + [xml(COVERED), xml(CLEARED), xml(COVERED), xml(CLEARED)],
    )
    original = replay.phone.tap

    def tap(rect, **kwargs):
        if replay.screen == "menu":
            assert reads[-3:] == [xml(CLEARED)] * 3
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    result = browser.copy_link(source)
    assert result.source_key == source.source_key
    assert browser.observe().identity == source.identity
    assert replay.taps == ["More options", "Copy link "]


@pytest.mark.parametrize("initial_reads", [1, 3])
@pytest.mark.parametrize(
    "change",
    ["selection", "label", "text", "remove", "geometry", "extra", "hidden_text"],
)
def test_notification_cannot_hide_observed_menu_changes(running, initial_reads, change):
    from copy import deepcopy

    replay, browser, source = running
    root = etree.fromstring(xml(COVERED).encode())
    control = root.xpath('.//*[@content-desc="Copy link "]')[0]
    if change == "selection":
        control.set("selected", "true")
    elif change == "label":
        control.set("content-desc", "Changed action")
    elif change == "text":
        root.xpath('.//*[@text="Copy link"]')[0].set("text", "Different disclosure")
    elif change == "remove":
        control.getparent().remove(control)
    elif change == "geometry":
        control.set("bounds", "[34,1852][1045,1973]")
    elif change == "extra":
        extra = deepcopy(control)
        extra.set("content-desc", "Unexpected action")
        control.getparent().append(extra)
    else:
        root.xpath('.//*[@text="More of your reels will be like this."]')[0].set(
            "text", "Different hidden disclosure"
        )
    reads = frames(
        replay,
        [xml(BEFORE)] * initial_reads + [etree.tostring(root), xml(CLEARED)],
    )
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(reads) == initial_reads + 1
    assert replay.taps == ["More options"]
    assert not browser.browsing_valid
