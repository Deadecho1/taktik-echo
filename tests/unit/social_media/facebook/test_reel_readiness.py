"""A native comment-preview animation cannot authorize a clipped author tap."""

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
from taktik.core.social_media.facebook.ui.screen import read_screen

BEFORE = "reel-before-comment-preview"
PENDING = "reel-comment-preview-clipped-author"


def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml(BEFORE)
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    return replay, browser, browser.observe()


def frames(replay, sequence):
    sequence = iter(sequence)
    last = None
    reads = []

    def read():
        nonlocal last
        last = next(sequence, last)
        reads.append(last)
        return last

    replay.dump_hierarchy = read
    return reads


def test_clipped_author_is_only_pending_evidence():
    before = read_screen(xml(BEFORE), (1080, 2340)).posts[0]
    screen = read_screen(xml(PENDING), (1080, 2340))
    assert len(screen.posts) == 1
    pending = screen.posts[0]
    assert pending.content_key == before.content_key
    assert pending.context["author_layout_pending"]
    assert not pending.observable
    assert pending.author is None
    assert not any("View profile" in c.label for c in pending.controls)
    assert pending.caption is None
    assert "Fixture Commenter" not in pending.context["accessibility_caption"]


@pytest.mark.parametrize("pending_reads", [1, 3, 7])
def test_stationary_observation_waits_without_touch(monkeypatch, pending_reads):
    replay, browser, source = running(monkeypatch)
    taps, gestures = list(replay.taps), list(replay.gestures)
    reads = frames(replay, [xml(PENDING)] * pending_reads + [xml(BEFORE)])
    current = browser.observe(previous=source)
    assert current.identity == source.identity
    assert len(reads) == pending_reads + 1
    assert replay.taps == taps and replay.gestures == gestures
    assert browser.browsing_valid


def test_persistent_clipping_stops_within_eight_reads(monkeypatch):
    replay, browser, source = running(monkeypatch)
    taps, gestures = list(replay.taps), list(replay.gestures)
    reads = frames(replay, [xml(PENDING)])
    with pytest.raises(InteractionError, match="Reel author layout did not settle"):
        browser.observe(previous=source)
    assert len(reads) == 8
    assert replay.taps == taps and replay.gestures == gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "changed", ["Fixture Diving Creator", "A diving fixture caption"]
)
def test_changed_source_during_wait_is_refused(monkeypatch, changed):
    replay, browser, source = running(monkeypatch)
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
    "defect",
    [
        "hidden",
        "disabled",
        "foreign",
        "duplicate",
        "overlay",
        "wrong_wrapper",
        "named_wrapper",
        "invalid_bounds",
    ],
)
def test_malformed_author_cannot_supply_pending_identity(defect):
    root = etree.fromstring(xml(PENDING).encode())
    author = root.xpath(
        './/*[contains(@content-desc,"Privacy setting Public. View profile")]'
    )[0]
    wrapper = list(author.iterancestors())[2]
    if defect == "duplicate":
        author.addnext(deepcopy(author))
    elif defect == "overlay":
        overlay = etree.fromstring(
            '<node package="com.example.overlay" bounds="[0,1600][1080,2100]" />'
        )
        root.append(overlay)
    elif defect in {"wrong_wrapper", "named_wrapper", "invalid_bounds"}:
        attribute, value = {
            "wrong_wrapper": ("class", "android.widget.ScrollView"),
            "named_wrapper": ("content-desc", "Unknown container"),
            "invalid_bounds": ("bounds", "invalid"),
        }[defect]
        wrapper.set(attribute, value)
    else:
        attribute, value = {
            "hidden": ("visible-to-user", "false"),
            "disabled": ("enabled", "false"),
            "foreign": ("package", "com.example.other"),
        }[defect]
        author.set(attribute, value)
    screen = read_screen(etree.tostring(root, encoding="unicode"), (1080, 2340))
    assert not any(p.context.get("author_layout_pending") for p in screen.posts)


def test_initial_reel_layout_settles_before_any_gesture(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    original = replay.dump_hierarchy
    count = 0

    def read():
        nonlocal count
        if replay.screen != "reels":
            return original()
        count += 1
        assert not replay.gestures[:-1]
        return xml(PENDING if count <= 3 else BEFORE)

    replay.dump_hierarchy = read
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    assert browser.observe().author_display_name == "Fixture Diving Creator"
    assert len(replay.gestures) == 1  # Own-profile enrollment scroll only.


def test_reel_pager_waits_for_successor_without_a_second_swipe(monkeypatch):
    replay, browser, source = running(monkeypatch)
    taps, gestures = list(replay.taps), list(replay.gestures)
    successor_pending = xml(PENDING).replace("Fixture Diving Creator", "Next Creator")
    successor_ready = xml(BEFORE).replace("Fixture Diving Creator", "Next Creator")

    def page(points, duration):
        replay.gestures.append(points)
        frames(replay, [successor_pending, successor_pending, successor_ready])

    replay.swipe_points = page
    browser.advance()
    successor = browser.observe()
    assert successor.identity != source.identity
    assert successor.author_display_name == "Next Creator"
    assert replay.taps == taps
    assert len(replay.gestures) == len(gestures) + 1


@pytest.mark.parametrize("change", ["author", "bounds", "caption"])
def test_foreign_pending_occurrence_refuses_without_wait(monkeypatch, change):
    replay, browser, source = running(monkeypatch)
    root = etree.fromstring(xml(PENDING).encode())
    if change == "bounds":
        card = root.xpath('.//*[@content-desc="Reels tab details"]')[0]
        card.set("bounds", "[0,137][1080,2120]")
        raw = etree.tostring(root, encoding="unicode")
    else:
        value = (
            "Fixture Diving Creator"
            if change == "author"
            else "A diving fixture caption"
        )
        raw = xml(PENDING).replace(value, "Different source")
    reads = frames(replay, [raw, xml(BEFORE)])
    with pytest.raises(InteractionError):
        browser.observe(previous=source)
    assert len(reads) == 1
    assert not browser.browsing_valid


def test_pending_identity_never_authorizes_a_gesture():
    from taktik.core.social_media.facebook.services.browsing.navigation import (
        scroll_region,
    )

    with pytest.raises(InteractionError, match="Cannot gesture"):
        scroll_region(read_screen(xml(PENDING), (1080, 2340)))


@pytest.mark.parametrize(
    "interruption", ["version", "foreground", "cancel", "deadline"]
)
def test_readiness_rechecks_safety_boundaries(monkeypatch, interruption):
    replay, browser, source = running(monkeypatch)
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
