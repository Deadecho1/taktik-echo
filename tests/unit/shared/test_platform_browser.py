"""The contract every platform browser inherits: its operations, its capability checks, its guard.

The guard is content comparison: an action runs when the post on screen has the content of the
observation it was decided on, however the feed got there, and is discarded otherwise without
ending the browsing session.
"""

from unittest.mock import Mock

import pytest

from taktik.core.shared.browsing import (
    PLATFORM_ACTIONS,
    PLATFORM_WORKFLOWS,
    ActionResult,
    PlatformError,
    PostObservation,
)
from taktik.core.shared.phone_interaction import InteractionError, Phone, Status


@pytest.fixture
def platform_browser():
    from taktik.core.shared import platform_browser

    return platform_browser.PlatformBrowser


@pytest.fixture
def sample(platform_browser, monkeypatch):
    """A registered platform whose feed shows one named post at a time."""
    monkeypatch.setitem(PLATFORM_WORKFLOWS, "sample", ["feed", "search"])
    monkeypatch.setitem(PLATFORM_ACTIONS, "sample", ["skip", "like"])

    class SampleBrowser(platform_browser):
        name = "sample"
        unavailable_workflows = "Sample supports feed and search."

        def __init__(self, phone, enabled_workflows):
            self.phone = phone
            self.enabled = self.checked_workflows(enabled_workflows)
            self.on_screen = "first post"
            self.performed = []

        def _view(self):
            return self.on_screen

        def _shows(self, view, observation, *, expanded):
            if expanded:
                return view.startswith(observation.source_key)
            return view == observation.source_key

        def _post_changed(self):
            return PlatformError("The sample post changed.")

        def start(self, account, workflow, target=""):
            pass

        def transition(self, workflow, target=""):
            pass

        def observe(self, frame_count=1, interval=1.0, previous=None):
            return PostObservation(
                "", "", "", "feed", platform=self.name, source_key=self.on_screen
            )

        def act(self, action, observation):
            self._require_action(action)
            self._current(observation)
            self.performed.append(action)
            return ActionResult()

        def read_expanded(self, observation):
            return self._current(observation, expanded=True)

        def advance(self):
            pass

    return SampleBrowser


@pytest.mark.parametrize(
    "missing", ["start", "transition", "observe", "act", "advance"]
)
def test_a_browser_without_one_of_the_shared_operations_cannot_be_built(
    platform_browser, sample, missing
):
    undefined = getattr(platform_browser, missing)
    incomplete = type("Incomplete", (sample,), {missing: undefined})
    with pytest.raises(TypeError, match=missing):
        incomplete(Mock(), {"feed"})


def test_enabled_workflows_are_kept_as_a_set(sample):
    assert sample(Mock(), ["feed", "search", "feed"]).enabled == {"feed", "search"}


@pytest.mark.parametrize("requested", [[], ["feed", "reels"], ["home"]])
def test_no_workflow_or_one_outside_the_registry_is_refused(sample, requested):
    with pytest.raises(ValueError, match="Sample supports feed and search."):
        sample(Mock(), requested)


def test_connect_opens_the_phone_and_enables_the_workflows(sample, monkeypatch):
    phone = Mock()
    monkeypatch.setattr(Phone, "connect", Mock(return_value=phone))
    browser = sample.connect("serial-1", ["search"])
    Phone.connect.assert_called_once_with("serial-1")
    assert browser.phone is phone
    assert browser.enabled == {"search"}


def test_connect_refuses_unavailable_workflows_before_opening_the_phone(
    sample, monkeypatch
):
    monkeypatch.setattr(Phone, "connect", Mock())
    with pytest.raises(ValueError, match="Sample supports feed and search."):
        sample.connect("serial-1", ["reels"])
    Phone.connect.assert_not_called()


def test_an_action_on_the_observed_post_runs(sample):
    browser = sample(Mock(), {"feed"})
    observation = browser.observe()
    assert browser.act("like", observation) == ActionResult()
    assert browser.performed == ["like"]


def test_an_action_outside_the_registry_is_unsupported_and_not_performed(sample):
    browser = sample(Mock(), {"feed"})
    with pytest.raises(InteractionError, match="downvote") as refused:
        browser.act("downvote", browser.observe())
    assert refused.value.result.status == Status.UNSUPPORTED
    assert browser.performed == []


def test_an_action_on_another_post_is_discarded_with_the_platform_error(sample):
    browser = sample(Mock(), {"feed"})
    observation = browser.observe()
    browser.on_screen = "second post"
    with pytest.raises(PlatformError, match="The sample post changed."):
        browser.act("like", observation)
    assert browser.performed == []


def test_a_discarded_action_leaves_browsing_usable(sample):
    browser = sample(Mock(), {"feed"})
    stale = browser.observe()
    browser.on_screen = "second post"
    with pytest.raises(PlatformError):
        browser.act("like", stale)
    browser.act("like", browser.observe())
    assert browser.performed == ["like"]


def test_an_earlier_decision_applies_once_its_post_is_back_on_screen(sample):
    browser = sample(Mock(), {"feed"})
    observation = browser.observe()
    browser.on_screen = "second post"
    browser.on_screen = "first post"
    browser.act("like", observation)
    assert browser.performed == ["like"]


def test_the_expanded_allowance_reaches_the_platform_comparison(sample):
    browser = sample(Mock(), {"feed"})
    observation = browser.observe()
    browser.on_screen = "first post, read in full"
    with pytest.raises(PlatformError):
        browser.act("like", observation)
    assert browser.read_expanded(observation) == "first post, read in full"
