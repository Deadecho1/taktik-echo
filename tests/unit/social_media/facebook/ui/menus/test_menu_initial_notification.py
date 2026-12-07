"""Native disjoint notification; synthetic clearance, receipt, and return."""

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


def menu(*, clear=False):
    root = etree.fromstring(xml("home-menu-top-notification").encode())
    if clear:
        root.remove(root.xpath('./node[@bounds="[44,0][1036,484]"]')[0])
    return etree.tostring(root, encoding="unicode")


def running(monkeypatch, frames, *, seed=1):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    label = next(
        value
        for value in source.post_context["available_actions"]
        if value.startswith("More options for ")
    )
    replay.transitions["home", label] = "home-quick-menu"
    replay.transitions["home-quick-menu", "More options "] = "expanded"
    replay.transitions["expanded", "Copy link "] = "copied-home"
    receipt = etree.fromstring(
        copied("https://www.facebook.com/share/p/TopCover/").encode()
    )
    receipt.replace(receipt[0], etree.fromstring(xml("home").encode())[0])
    replay.screens["copied-home"] = etree.tostring(receipt, encoding="unicode")
    original = replay.dump_hierarchy
    pending = iter(frames)
    reads = []
    reading_for_tap = False
    click = replay.click

    def tap(x, y):
        nonlocal reading_for_tap
        reading_for_tap = True
        try:
            return click(x, y)
        finally:
            reading_for_tap = False

    def read():
        if replay.screen == "expanded" and not reading_for_tap:
            reads.append(next(pending, reads[-1] if reads else None))
            replay.screens["expanded"] = reads[-1]
        value = original()
        if replay.screen == "copied-home":
            replay.screen = "home"
        return value

    replay.click = tap
    replay.dump_hierarchy = read
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, source, reads, [label, "More options "]


@pytest.mark.parametrize("seed", [1, 7, 19])
def test_initial_notification_above_menu_waits_before_copy(monkeypatch, seed):
    covered, clear = menu(), menu(clear=True)
    replay, browser, source, reads, taps = running(
        monkeypatch, [covered, covered, clear], seed=seed
    )
    original = replay.phone.tap

    def tap(rect, **kwargs):
        if replay.screen == "expanded":
            assert reads[-4:] == [clear] * 4
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    result = browser.copy_link(source)
    assert result.source_key == source.source_key
    assert browser.observe().identity == source.identity
    assert replay.taps == taps + ["Copy link "]
    assert not replay.gestures


def test_initial_disjoint_notification_must_clear_within_read_budget(monkeypatch):
    replay, browser, source, reads, taps = running(monkeypatch, [menu()])
    with pytest.raises(InteractionError, match="did not settle"):
        browser.copy_link(source)
    assert len(reads) == 8
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
def test_initial_notification_wait_keeps_lifecycle_guards(monkeypatch, interruption):
    replay, browser, source, reads, taps = running(
        monkeypatch, [menu(), menu(clear=True)]
    )
    original = replay.phone.wait
    interrupted = False

    def wait(*args, **kwargs):
        nonlocal interrupted
        if reads:
            interrupted = True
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
    assert interrupted
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "change",
    [
        "overlap",
        "missing_close",
        "hidden_sheet",
        "disabled_ancestor",
        "foreign_ancestor",
        "unknown_ancestor_visibility",
        "extra_layer",
        "bad_close_geometry",
        "outside_text",
        "clipboard",
    ],
)
def test_initial_cover_needs_complete_native_menu_surface(monkeypatch, change):
    root = etree.fromstring(menu().encode())
    close = root.xpath('.//*[@content-desc="Close"]')[0]
    sheet = close.getparent()
    shell = sheet.getparent()
    if change == "overlap":
        root.xpath('./node[@bounds="[44,0][1036,484]"]')[0].set(
            "bounds", "[44,0][1036,1600]"
        )
    elif change == "missing_close":
        sheet.remove(close)
    elif change == "hidden_sheet":
        sheet.set("visible-to-user", "false")
    elif change in {
        "disabled_ancestor",
        "foreign_ancestor",
        "unknown_ancestor_visibility",
    }:
        attribute, value = {
            "disabled_ancestor": ("enabled", "false"),
            "foreign_ancestor": ("package", "com.example.other"),
            "unknown_ancestor_visibility": ("visible-to-user", ""),
        }[change]
        shell.getparent().set(attribute, value)
    elif change == "extra_layer":
        from copy import deepcopy

        extra = deepcopy(shell)
        extra.clear()
        extra.set("class", "android.widget.FrameLayout")
        extra.set("bounds", "[0,136][1080,1500]")
        shell.getparent().append(extra)
    elif change == "bad_close_geometry":
        close.set("bounds", "[0,1547][1080,1579]")
    elif change == "outside_text":
        shell.getparent().set("content-desc", "Unowned menu disclosure")
    else:
        root.append(
            etree.fromstring(
                copied("https://www.facebook.com/share/p/Stale/").encode()
            )[-1]
        )
    frames = [etree.tostring(root)]
    if change != "hidden_sheet":
        frames.append(menu(clear=True))
    replay, browser, source, _, taps = running(monkeypatch, frames)
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "change",
    ["label", "selection", "text", "geometry", "remove", "surface", "viewport"],
)
def test_initial_notification_clearance_cannot_hide_menu_changes(monkeypatch, change):
    root = etree.fromstring(menu(clear=True).encode())
    copy = root.xpath('.//*[@content-desc="Copy link "]')[0]
    if change == "label":
        copy.set("content-desc", "Changed action")
    elif change == "selection":
        copy.set("selected", "true")
    elif change == "text":
        root.xpath('.//*[@text="Copy link"]')[0].set("text", "Changed disclosure")
    elif change == "geometry":
        copy.set("bounds", "[34,1987][1045,2108]")
    elif change == "remove":
        copy.getparent().remove(copy)
    elif change == "surface":
        root.xpath('.//*[@content-desc="Close"]')[0].getparent().set(
            "bounds", "[0,1545][1080,2274]"
        )
    else:
        root.xpath('.//*[@resource-id="android:id/content"]')[0].set(
            "bounds", "[0,140][1080,2274]"
        )
    replay, browser, source, _, taps = running(
        monkeypatch, [menu(), etree.tostring(root)]
    )
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps == taps
    assert not browser.browsing_valid


def test_recurring_notification_restarts_clear_menu_samples(monkeypatch):
    covered, clear = menu(), menu(clear=True)
    replay, browser, source, reads, taps = running(
        monkeypatch, [covered, clear, clear, covered, clear]
    )
    result = browser.copy_link(source)
    assert result.source_key == source.source_key
    assert reads[-4:] == [clear] * 4
    assert len(reads) == 8
    assert replay.taps == taps + ["Copy link "]
