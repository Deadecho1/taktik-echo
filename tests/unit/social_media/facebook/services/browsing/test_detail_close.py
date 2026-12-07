"""Captured detail recovery with an explicitly synthetic Close continuation."""

import pytest
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running
from unit.social_media.facebook.ui.test_detail_header import UNSAFE, altered_detail

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
    Status,
)


@pytest.fixture
def detail_running(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("detail-close-source"))
    browser.advance()
    source = browser.observe()
    replay.screens["detail-entry"] = xml("detail-close-entry")
    replay.screens["detail-recovery"] = xml("detail-close-recovery")
    replay.screens["detail-returned"] = xml("detail-close-returned")
    replay.transitions["captured-home", "more"] = "detail-entry"
    replay.transitions["detail-recovery", "Close"] = "detail-returned"
    replay.next_scroll = "home"
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "home"
    replay.taps.clear()
    replay.gestures.clear()
    yield replay, browser, source
    replay.phone.close().require()


def test_public_empty_detail_recovers_with_close_and_reverifies_account(detail_running):
    replay, browser, source = detail_running
    with pytest.raises(InteractionError) as caught:
        browser.read_more(source)
    assert caught.value.result.status == Status.UNSUPPORTED
    assert str(caught.value) == "Native detail caption is unavailable."
    assert not browser.browsing_valid
    replay.screen = "detail-recovery"
    keys = []
    press = replay.press

    def rejected(key):
        if key == "back":
            keys.append(key)
            return False
        return press(key)

    replay.press = rejected
    browser.recover()
    assert not keys
    assert replay.taps[:2] == ["more", "Close"]
    assert replay.taps[2:] == [
        "Profile, tab 6 of 6",
        "More profile settings",
        "Back",
        "Home, tab 1 of 6",
    ]
    assert browser.browsing_valid
    assert browser.observe().identity != source.identity
    with pytest.raises(InteractionError, match="does not refer to the current post"):
        browser.copy_link(source)
    assert browser.browsing_valid


@pytest.mark.parametrize("change", UNSAFE)
def test_unsafe_close_stops_public_recovery_without_input(detail_running, change):
    replay, browser, _ = detail_running
    replay.screens["detail-recovery"] = altered_detail(change)
    replay.screen = "detail-recovery"
    with pytest.raises(InteractionError):
        browser.recover()
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("applied", [False, True])
def test_uncertain_close_never_retries_or_credits_recovery(detail_running, applied):
    replay, browser, _ = detail_running
    replay.screen = "detail-recovery"
    attempts = []

    def rejected(x, y, duration=0):
        attempts.append((x, y))
        if applied:
            replay.click(x, y)
        return False

    replay.long_click = rejected
    with pytest.raises(InteractionError) as caught:
        browser.recover()
    assert caught.value.result.status == Status.UNCERTAIN
    assert len(attempts) == 1
    assert replay.taps == (["Close"] if applied else [])
    assert not replay.gestures
    assert not browser.browsing_valid
    with pytest.raises(InteractionError):
        browser.observe()
    assert len(attempts) == 1


@pytest.mark.parametrize("outcome", ["detail-recovery", "reels"])
def test_unverified_close_return_stops_after_one_tap(detail_running, outcome):
    replay, browser, _ = detail_running
    replay.screen = "detail-recovery"
    replay.transitions["detail-recovery", "Close"] = outcome
    with pytest.raises(InteractionError, match="parent context after detail Close"):
        browser.recover()
    assert replay.taps == ["Close"]
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("change", ["hidden_close", "wrong_title", "context"])
def test_final_detail_refresh_must_preserve_the_header(detail_running, change):
    replay, browser, _ = detail_running
    replay.screen = "detail-recovery"
    read = replay.dump_hierarchy
    reads = []

    def refresh():
        reads.append(replay.screen)
        if len(reads) == 2:
            return xml("reels") if change == "context" else altered_detail(change)
        return read()

    replay.dump_hierarchy = refresh
    with pytest.raises(InteractionError, match="header changed"):
        browser.recover()
    assert len(reads) == 2
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("stage", ["before", "after"])
@pytest.mark.parametrize("failure", ["cancel", "deadline", "version", "foreground"])
def test_close_recovery_preserves_lifecycle_guards(
    detail_running, monkeypatch, stage, failure
):
    replay, browser, _ = detail_running
    replay.screen = "detail-recovery"
    wait = replay.phone.wait

    def interrupted(*args, **kwargs):
        if ("Close" in replay.taps) == (stage == "after"):
            if failure == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif failure == "deadline":
                replay.phone.configure(deadline=replay.now)
            elif failure == "version":
                replay.version_code += 1
            else:
                replay.app_current = lambda: {
                    "package": "com.example.other",
                    "activity": ".MainActivity",
                }
        return wait(*args, **kwargs)

    monkeypatch.setattr(replay.phone, "wait", interrupted)
    expected = {"cancel": InteractionCancelled, "deadline": SessionExpired}.get(
        failure, InteractionError
    )
    with pytest.raises(expected):
        browser.recover()
    assert replay.taps == (["Close"] if stage == "after" else [])
    assert not replay.gestures
    assert not browser.browsing_valid


def test_close_does_not_bypass_wrong_account_rejection(detail_running):
    replay, browser, _ = detail_running
    replay.screen = "detail-recovery"
    replay.screens["own-settings-link"] = xml("own-settings-link").replace(
        "100000000000001", "100000000000002"
    )
    with pytest.raises(InteractionError, match="canonical own-profile reference"):
        browser.recover()
    assert replay.taps == ["Close", "Profile, tab 6 of 6", "More profile settings"]
    assert not browser.browsing_valid


def test_detail_recurrence_after_one_home_frame_never_repeats_close(detail_running):
    replay, browser, _ = detail_running
    replay.screen = "detail-recovery"
    replay.transitions["detail-recovery", "Close"] = "home"
    read = replay.dump_hierarchy
    home_reads = []

    def bounce():
        if replay.screen == "home" and replay.taps.count("Close") == 1:
            home_reads.append(replay.screen)
            if len(home_reads) == 2:
                replay.screen = "detail-recovery"
        return read()

    replay.dump_hierarchy = bounce
    with pytest.raises(InteractionError, match="reappeared"):
        browser.recover()
    assert len(home_reads) == 2
    assert replay.taps == ["Close"]
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "container",
    [
        "android.widget.ScrollView",
        "android.widget.ListView",
        "androidx.viewpager.widget.ViewPager",
        "android.view.ViewGroup",
    ],
)
@pytest.mark.parametrize("scrollable", ["false", "true"])
def test_content_container_cannot_own_recovery_close(
    detail_running, container, scrollable
):
    from lxml import etree

    replay, browser, _ = detail_running
    root = etree.fromstring(xml("detail-close-recovery").encode())
    close = root.xpath('.//*[@content-desc="Close"]')[0]
    owner = close.getparent().getparent().getparent().getparent().getparent()
    owner.set("class", container)
    owner.set("scrollable", scrollable)
    replay.screens["detail-recovery"] = etree.tostring(root, encoding="unicode")
    replay.screen = "detail-recovery"
    with pytest.raises(InteractionError):
        browser.recover()
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid
