"""Unverified movement cannot authorize another gesture with stale exclusions."""

import hashlib
import json

import pytest
from lxml import etree
from unit.social_media.facebook.replay import FIXTURES, Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import scroll_region
from taktik.core.social_media.facebook.ui.screen import read_screen

SURVEY_FRAMES = [69, *range(77, 110, 4)]


def survey_frame(index):
    return (FIXTURES / f"home-survey-{index:05d}.xml").read_text()


@pytest.fixture
def replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    return Replay()


def test_unknown_survey_stops_before_reusing_displaced_controls(replay):
    replay.screens["home"] = survey_frame(69)
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    assert browser.observe().author_display_name == "Survey Fixture Author"
    taps = list(replay.taps)
    gestures = len(replay.gestures)
    remaining = iter(SURVEY_FRAMES[1:])
    reached = []

    def scroll(points, duration):
        replay.gestures.append(points)
        index = next(remaining, 109)
        reached.append(index)
        captured = survey_frame(index)
        if index == 109:
            captured = captured.replace("Watch again", "Unknown playback")
        replay.screens["home"] = captured

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="stale scroll geometry"):
        browser.advance()
    assert reached == SURVEY_FRAMES[1:]
    assert len(replay.gestures) - gestures == 9
    assert replay.taps == taps
    assert not browser.browsing_valid


def test_survey_fixture_provenance():
    manifest = json.loads((FIXTURES / "manifest.json").read_text())
    for index in SURVEY_FRAMES:
        path = FIXTURES / f"home-survey-{index:05d}.xml"
        entry = manifest["files"][path.name]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
        assert entry["anonymized"] and entry["synthetic_variant"]


@pytest.mark.parametrize("workflow", ["home", "reels"])
def test_stationary_safe_context_keeps_bounded_retries(replay, workflow):
    browser = FacebookBrowser(replay.phone, {workflow})
    browser.start(ACCOUNT, workflow)
    gestures = len(replay.gestures)
    replay.next_scroll = replay.screen
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) - gestures == 8
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "left, attempts, refusal",
    [(920, 1, "stale scroll geometry"), (960, 8, "advance limit")],
)
def test_reel_retry_requires_current_controls_outside_cached_region(
    replay, left, attempts, refusal
):
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    root = etree.fromstring(xml("reels").encode())
    target = root.xpath(
        './/*[@content-desc="Like button. Double tap and hold to react."]'
    )[0]
    target.set("bounds", f"[{left},1474][1080,1584]")
    for parent in target.iterancestors("node"):
        x, top, right, bottom = bounds(parent)
        if x > left:
            parent.set("bounds", f"[{left},{top}][{right},{bottom}]")
    changed = etree.tostring(root, encoding="unicode")
    before = read_screen(xml("reels"), (1080, 2340))
    after = read_screen(changed, (1080, 2340))
    assert before.posts[0].content_key == after.posts[0].content_key
    assert scroll_region(before) != scroll_region(after)
    assert any(c.label.startswith("Like button") for c in after.posts[0].controls)
    gestures = len(replay.gestures)

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["reels"] = changed

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match=refusal):
        browser.advance()
    assert len(replay.gestures) - gestures == attempts
    assert not browser.browsing_valid
