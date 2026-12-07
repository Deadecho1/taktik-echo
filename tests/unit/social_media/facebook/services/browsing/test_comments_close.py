"""Native comments Close through public inspection and the real Phone backend."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
    Status,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


@pytest.fixture
def comments_running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml("comments-close-source")
    replay.transitions["reels", "4 comments"] = "comments-close-entry"
    for name in ("comments-close-entry", "comments-close-scrolled"):
        replay.transitions[name, "Close"] = "comments-close-returned"
    replay.next_scroll = "comments-close-scrolled"
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    replay.taps.clear()
    replay.gestures.clear()
    yield replay, browser, source
    replay.phone.close().require()


@pytest.mark.parametrize("scrolls", [0, 1])
def test_comments_use_native_close_and_preserve_the_original_occurrence(
    comments_running, scrolls
):
    replay, browser, source = comments_running
    keys = []
    original_press = replay.press

    def back(key):
        if key == "back":
            keys.append(key)
            replay.screen = "comments-close-returned"
            return False
        return original_press(key)

    replay.press = back
    report = browser.inspect_thread(source, max_posts=8, max_scrolls=scrolls)
    assert report["comments"] and report["main_author"] == source.author_display_name
    assert report["scrolls"] == scrolls and not report["complete"]
    assert replay.taps == ["4 comments", "Close"] and not keys
    assert browser.observe(previous=source).identity == source.identity


@pytest.mark.parametrize(
    "problem", ["missing", "disabled", "clipped", "duplicate", "authored_close"]
)
def test_close_must_remain_usable_without_key_fallback(comments_running, problem):
    replay, browser, source = comments_running
    root = etree.fromstring(xml("comments-close-entry").encode())
    button = root.xpath('.//*[@content-desc="Close"]')[0]
    if problem in {"missing", "authored_close"}:
        button.getparent().remove(button)
        if problem == "authored_close":
            body = root.xpath('.//*[@text="A fixture comment about the audio."]')[0]
            body.set("text", "Close")
    elif problem == "disabled":
        button.set("enabled", "false")
    elif problem == "clipped":
        button.set("bounds", "[485,610][595,625]")
    else:
        duplicate = deepcopy(button)
        duplicate.set("bounds", "[650,630][760,663]")
        button.getparent().append(duplicate)
    changed = etree.tostring(root, encoding="unicode")
    original = replay.dump_hierarchy
    reads = 0

    def hierarchy():
        nonlocal reads
        if replay.screen == "comments-close-entry":
            reads += 1
            if reads > 1:
                return changed
        return original()

    replay.dump_hierarchy = hierarchy
    keys = []
    original_press = replay.press
    replay.press = lambda key: (
        (keys.append(key) or False) if key == "back" else original_press(key)
    )
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert not keys and replay.taps == ["4 comments"]
    assert not browser.browsing_valid


@pytest.mark.parametrize("applied", [False, True])
def test_uncertain_close_stops_without_retry_or_report(comments_running, applied):
    replay, browser, source = comments_running
    original = replay.long_click
    attempts = []

    def tap(x, y, duration=0):
        if replay.screen == "comments-close-entry":
            attempts.append((x, y))
            if applied:
                replay.screen = "comments-close-returned"
            return False
        return original(x, y, duration)

    replay.long_click = tap
    with pytest.raises(InteractionError) as caught:
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert caught.value.result.status == Status.UNCERTAIN
    assert len(attempts) == 1 and replay.taps == ["4 comments"]
    assert not browser.browsing_valid


@pytest.mark.parametrize("destination", ["comments-close-entry", "different-reel"])
def test_close_requires_original_source_return(comments_running, destination):
    replay, browser, source = comments_running
    if destination == "different-reel":
        replay.screens[destination] = xml("reels")
    replay.transitions["comments-close-entry", "Close"] = destination
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert replay.taps == ["4 comments", "Close"]
    assert not browser.browsing_valid


def test_changed_context_before_close_stops_without_input(comments_running):
    replay, browser, source = comments_running
    original = replay.dump_hierarchy
    reads = 0

    def hierarchy():
        nonlocal reads
        if replay.screen == "comments-close-entry":
            reads += 1
            if reads > 1:
                replay.screen = "comments-close-returned"
        return original()

    replay.dump_hierarchy = hierarchy
    keys = []
    original_press = replay.press
    replay.press = lambda key: (
        (keys.append(key) or False) if key == "back" else original_press(key)
    )
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert not keys and replay.taps == ["4 comments"]
    assert not browser.browsing_valid


def test_close_rechecks_version_before_input(comments_running):
    replay, browser, source = comments_running
    original = replay.app_current
    reads = 0

    def app():
        nonlocal reads
        if replay.screen == "comments-close-entry":
            reads += 1
            if reads == 2:
                replay.version_code += 1
        return original()

    replay.app_current = app
    with pytest.raises(InteractionError, match="Facebook requires"):
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert replay.taps == ["4 comments"] and not browser.browsing_valid


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_close_return_preserves_lifecycle_guards(comments_running, interruption):
    replay, browser, source = comments_running
    stopped = False
    deadline = replay.now + 50
    if interruption == "cancel":
        replay.phone.configure(cancelled=lambda: stopped)
    elif interruption == "deadline":
        replay.phone.configure(deadline=deadline)
    original = replay.app_current

    def app():
        if stopped and interruption == "foreground":
            return {
                "package": "com.google.android.apps.nexuslauncher",
                "activity": ".NexusLauncherActivity",
            }
        return original()

    def close():
        nonlocal stopped
        replay.screen = "comments-close-returned"
        stopped = True
        if interruption == "deadline":
            replay.now = deadline + 1

    replay.app_current = app
    replay.transitions["comments-close-entry", "Close"] = close
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
        "foreground": InteractionError,
    }[interruption]
    with pytest.raises(expected):
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert replay.taps == ["4 comments", "Close"]
    assert not browser.browsing_valid


def test_authored_close_in_a_sheet_without_header_retains_checked_back(
    comments_running,
):
    replay, browser, source = comments_running
    root = etree.fromstring(xml("comments-close-entry").encode())
    button = root.xpath('.//*[@content-desc="Close"]')[0]
    button.getparent().remove(button)
    body = root.xpath('.//*[@text="A fixture comment about the audio."]')[0]
    body.set("text", "Close")
    replay.screens["comments-close-entry"] = etree.tostring(root, encoding="unicode")
    replay.returns["comments-close-entry"] = "comments-close-returned"
    report = browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert report["comments"] and replay.taps == ["4 comments"]
    assert browser.observe(previous=source).identity == source.identity


@pytest.mark.parametrize("problem", ["clipped", "disabled", "hidden", "duplicate"])
def test_initially_unusable_native_close_does_not_fall_back_to_back(
    comments_running, problem
):
    replay, browser, source = comments_running
    root = etree.fromstring(xml("comments-close-entry").encode())
    button = root.xpath('.//*[@content-desc="Close"]')[0]
    if problem == "clipped":
        button.set("bounds", "[485,610][595,625]")
    elif problem == "disabled":
        button.set("enabled", "false")
    elif problem == "hidden":
        button.set("visible-to-user", "false")
    else:
        duplicate = deepcopy(button)
        duplicate.set("bounds", "[650,630][760,663]")
        button.getparent().append(duplicate)
    replay.screens["comments-close-entry"] = etree.tostring(root, encoding="unicode")
    keys = []
    original = replay.press

    def press(key):
        if key == "back":
            keys.append(key)
            return False
        return original(key)

    replay.press = press
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_posts=8, max_scrolls=0)
    assert not keys and replay.taps == ["4 comments"]
    assert not browser.browsing_valid
