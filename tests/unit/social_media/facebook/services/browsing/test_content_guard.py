"""An action is gated by the content of the post on screen, not by the occurrence that observed it."""

from dataclasses import replace
from unittest.mock import Mock

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.browsing import ActionResult
from taktik.core.shared.phone_interaction import InteractionError, Status
from taktik.core.shared.platform_browser import PlatformBrowser
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

LIKE = "Like button. Double tap and hold to react."
PRESSED_LIKE = "Like button, pressed. Double tap and hold to change reaction."
ANOTHER_POST = "does not refer to the current post"


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    browser.start(ACCOUNT, "reels")
    yield replay, browser, browser.observe()
    replay.phone.close().require()


def inputs(replay):
    return len(replay.taps), len(replay.gestures), len(replay.launches)


def test_facebook_browser_is_a_platform_browser():
    assert issubclass(FacebookBrowser, PlatformBrowser)


def test_a_decision_from_an_earlier_occurrence_applies_to_the_same_content(running):
    replay, browser, observation = running
    replay.screens["liked"] = xml("reels").replace(LIKE, PRESSED_LIKE)
    replay.transitions["reels", LIKE] = "liked"
    browser.recover()
    assert browser.observe().identity != observation.identity

    browser.set_liked(observation)

    assert replay.taps.count(LIKE) == 1
    assert browser.observe().post_context["reaction"] == "like"


@pytest.mark.parametrize("action", ["like", "skip"])
def test_an_action_checks_the_selected_post_once(running, monkeypatch, action):
    replay, browser, observation = running
    replay.screens["liked"] = xml("reels").replace(LIKE, PRESSED_LIKE)
    replay.transitions["reels", LIKE] = "liked"
    checks = []
    view = browser._view
    monkeypatch.setattr(browser, "_view", lambda: checks.append(action) or view())

    browser.act(action, observation)

    assert checks == [action]


@pytest.mark.parametrize(
    "difference", [{"source_key": "another post"}, {"platform": "x"}]
)
def test_a_decision_about_another_post_is_discarded_and_browsing_stays_valid(
    running, difference
):
    replay, browser, observation = running
    before = inputs(replay)
    with pytest.raises(InteractionError, match=ANOTHER_POST):
        browser.act("like", replace(observation, **difference))
    assert inputs(replay) == before
    assert browser.browsing_valid
    assert browser.act("skip", observation) == ActionResult()


def test_after_advancing_the_old_decision_is_discarded_and_the_new_one_runs(running):
    replay, browser, observation = running
    successor = (
        xml("reels")
        .replace("Fixture Creator", "Next Creator")
        .replace("outdoor caption", "indoor caption")
    )
    replay.screens["reel-next"] = successor
    replay.screens["reel-next-liked"] = successor.replace(LIKE, PRESSED_LIKE)
    replay.transitions["reel-next", LIKE] = "reel-next-liked"
    replay.next_scroll = "reel-next"
    browser.advance()
    before = inputs(replay)
    with pytest.raises(InteractionError, match=ANOTHER_POST):
        browser.set_liked(observation)
    assert inputs(replay) == before
    assert browser.browsing_valid

    browser.set_liked(browser.observe())

    assert replay.taps.count(LIKE) == 1
    assert browser.observe().post_context["reaction"] == "like"


def test_gathering_more_observations_compares_content_not_occurrence(running):
    _, browser, observation = running
    browser.recover()
    again = browser.observe(previous=observation)
    assert again.source_key == observation.source_key
    with pytest.raises(InteractionError, match="changed while gathering"):
        browser.observe(previous=replace(observation, source_key="another post"))
    assert browser.browsing_valid


def test_an_action_outside_the_registry_is_unsupported_and_not_attempted(running):
    replay, browser, observation = running
    before = inputs(replay)
    with pytest.raises(
        InteractionError, match="Unsupported Facebook action: invented"
    ) as refused:
        browser.act("invented", observation)
    assert refused.value.result.status == Status.UNSUPPORTED
    assert inputs(replay) == before
    assert browser.browsing_valid


@pytest.mark.parametrize("requested", [[], ["home", "for_you"]])
def test_no_workflow_or_one_outside_the_registry_is_refused(requested):
    with pytest.raises(ValueError, match="Facebook supports Home, search and Reels."):
        FacebookBrowser(Mock(), requested)
