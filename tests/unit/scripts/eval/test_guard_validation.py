"""The device run of the guard passes only when the phone shows the content comparison contract."""

import json

import pytest
from PIL import Image

from scripts.eval.guard_validation import PLATFORMS, GuardRun, Platform, post_key
from taktik.core.shared.browsing import (
    PLATFORM_ACTIONS,
    PLATFORM_WORKFLOWS,
    ActionResult,
    PlatformError,
    PostObservation,
)
from taktik.core.shared.phone_interaction import SessionExpired
from taktik.core.shared.platform_browser import PlatformBrowser

FEED = [f"post {number}" for number in range(1, 9)]


class Screenshots:
    def read(self, what):
        assert what == "screenshot"
        return Image.new("RGB", (4, 4))


@pytest.fixture
def sample(monkeypatch):
    """A registered platform over a short feed whose likes are kept per post."""
    monkeypatch.setitem(PLATFORM_WORKFLOWS, "sample", ["feed"])
    monkeypatch.setitem(PLATFORM_ACTIONS, "sample", ["skip", "like"])

    class SampleBrowser(PlatformBrowser):
        name = "sample"
        display_name = "Sample"
        unavailable_workflows = "Sample supports feed."
        error_type = PlatformError
        recovers_onto = 0
        browsing_valid = True

        def __init__(self, liked=()):
            self.position = 0
            self.occurrence = 0
            self.liked = set(liked)

        def _view(self):
            return FEED[self.position]

        def _same_post(self, view, observation, *, expanded):
            return view == observation.source_key

        def _post_changed_error(self):
            return PlatformError(
                "The sample decision does not refer to the current post."
            )

        def start(self, account, workflow, target=""):
            self.occurrence += 1

        def transition(self, workflow, target=""):
            pass

        def recover(self):
            self.occurrence += 1
            self.position = self.recovers_onto

        def observe(self, frame_count=1, interval=1.0, previous=None):
            post = FEED[self.position]
            return PostObservation(
                "",
                "",
                f"sample:{self.occurrence}:{post}",
                "feed",
                platform=self.name,
                source_key=post,
                post_context={"liked": post in self.liked},
            )

        def act(self, action, observation):
            self._require_action(action)
            self._current(observation)
            if action == "like":
                self.liked.add(observation.source_key)
            return ActionResult()

        def unlike(self, observation):
            self._current(observation)
            self.liked.discard(observation.source_key)

        def advance(self):
            self.position += 1

    return SampleBrowser


PLATFORM = Platform(
    browser="",
    package="",
    liked=lambda observation: observation.post_context["liked"],
    unlike=lambda browser, observation: browser.unlike(observation),
)


def run(browser, tmp_path, phone=None):
    guard_run = GuardRun(browser, phone or Screenshots(), PLATFORM, tmp_path)
    guard_run.run("account", "feed")
    return guard_run


def observation_of(post):
    return PostObservation("", "", "", "", source_key=post)


def outcomes(guard_run):
    return {step["step"]: step["status"] for step in guard_run.steps}


def test_the_contract_passes_with_every_step_logged_and_pictured(sample, tmp_path):
    browser = sample()
    guard_run = run(browser, tmp_path)
    assert guard_run.outcome == "passed" and guard_run.failure is None
    assert list(outcomes(guard_run)) == [
        "start",
        "observe",
        "new_occurrence",
        "earlier_decision",
        "restore",
        "advance",
        "another_post",
        "current_decision",
    ]
    assert set(outcomes(guard_run).values()) == {"passed"}
    assert all((tmp_path / step["screenshot"]).is_file() for step in guard_run.steps)
    assert browser.liked == set() and not guard_run.like_may_remain


def test_the_decision_made_before_recovery_likes_the_same_post(sample, tmp_path):
    guard_run = run(sample(), tmp_path)
    step = guard_run.steps[3]
    assert step["earlier_decision"] == "accepted: the same post is selected"
    assert step["post"] == post_key(observation_of(FEED[0]))


def test_recovery_onto_another_post_discards_the_earlier_decision(sample, tmp_path):
    browser = sample()
    browser.recovers_onto = 1
    guard_run = run(browser, tmp_path)
    assert guard_run.failure is None
    assert guard_run.steps[3]["earlier_decision"] == (
        "discarded: another post is selected"
    )
    assert guard_run.outcome == "incomplete"
    assert browser.liked == set()


def test_an_already_liked_post_is_passed_over(sample, tmp_path):
    browser = sample(liked={FEED[0]})
    guard_run = run(browser, tmp_path)
    assert guard_run.outcome == "passed"
    assert guard_run.steps[1]["passed_over"] == [
        {"post": post_key(observation_of(FEED[0])), "liked": True}
    ]
    assert browser.liked == {FEED[0]}


def test_the_observed_post_is_found_again_past_where_recovery_lands(sample, tmp_path):
    guard_run = run(sample(liked={FEED[0]}), tmp_path)
    assert guard_run.outcome == "passed"
    assert guard_run.steps[2]["advances_after_recovery"] == 1
    assert guard_run.steps[3]["earlier_decision"] == (
        "accepted: the same post is selected"
    )


def test_a_feed_without_an_unliked_post_fails_and_logs_the_posts_passed_over(
    sample, tmp_path
):
    guard_run = run(sample(liked=set(FEED)), tmp_path)
    assert guard_run.failure == "StepFailed: No unliked post within 8 posts."
    observe = guard_run.steps[1]
    assert observe["status"] == "failed"
    assert observe["passed_over"] == [
        {"post": post_key(observation_of(post)), "liked": True} for post in FEED
    ]
    assert observe["screenshot"] == "step-02-observe.png"


def test_a_guard_that_refuses_an_earlier_occurrence_fails_the_run(sample, tmp_path):
    class OccurrenceGuard(sample):
        def _same_post(self, view, observation, *, expanded):
            return observation.identity == self.observe().identity

    guard_run = run(OccurrenceGuard(), tmp_path)
    assert guard_run.outcome == "failed"
    assert outcomes(guard_run)["earlier_decision"] == "failed"
    assert "does not refer to the current post" in guard_run.failure


def test_a_guard_that_acts_on_another_post_fails_the_run(sample, tmp_path):
    class NoGuard(sample):
        def _same_post(self, view, observation, *, expanded):
            return True

    guard_run = run(NoGuard(), tmp_path)
    assert guard_run.outcome == "failed"
    assert outcomes(guard_run)["another_post"] == "failed"
    assert guard_run.like_may_remain


def test_a_discarded_decision_that_ends_browsing_fails_the_run(sample, tmp_path):
    class Invalidating(sample):
        def _post_changed_error(self):
            self.browsing_valid = False
            return super()._post_changed_error()

    guard_run = run(Invalidating(), tmp_path)
    assert guard_run.outcome == "failed"
    assert guard_run.failure == "StepFailed: The discarded decision ended browsing."


def test_a_like_that_cannot_be_restored_is_reported_as_left_in_place(sample, tmp_path):
    class Sticky(sample):
        def unlike(self, observation):
            raise PlatformError("Unlike was refused.")

    guard_run = run(Sticky(), tmp_path)
    assert guard_run.outcome == "failed"
    assert outcomes(guard_run)["restore"] == "failed"
    assert guard_run.like_may_remain


def test_a_like_with_an_uncertain_outcome_is_reported_as_possibly_in_place(
    sample, tmp_path
):
    class Uncertain(sample):
        def act(self, action, observation):
            super().act(action, observation)
            if action == "like":
                raise PlatformError("The Like outcome is unknown.")
            return ActionResult()

    guard_run = run(Uncertain(), tmp_path)
    assert outcomes(guard_run)["earlier_decision"] == "failed"
    assert guard_run.like_may_remain and guard_run.outcome == "failed"


def test_a_session_that_ends_mid_run_still_leaves_its_log(sample, tmp_path):
    class Expired:
        def read(self, what):
            raise SessionExpired("Phone session deadline reached.")

    class Expiring(sample):
        def recover(self):
            raise SessionExpired("Phone session deadline reached.")

    guard_run = run(Expiring(), tmp_path, phone=Expired())
    assert guard_run.failure == "SessionExpired: Phone session deadline reached."
    assert outcomes(guard_run) == {
        "start": "passed",
        "observe": "passed",
        "new_occurrence": "failed",
    }
    assert guard_run.steps[2]["screenshot"] == "unavailable: SessionExpired"


def test_a_failed_start_fails_the_run_without_recovering(sample, tmp_path):
    browser = sample()
    recoveries = []

    def refuse(*args, **options):
        raise PlatformError("The app lost the foreground while reading.")

    browser.start = refuse
    browser.recover = lambda: recoveries.append("recover")
    guard_run = run(browser, tmp_path)
    assert guard_run.outcome == "failed"
    assert outcomes(guard_run) == {"start": "failed"}
    assert recoveries == []


def reacted(reaction):
    return PostObservation(
        "", "", "", "", platform="facebook", source_key="post", post_context=reaction
    )


@pytest.mark.parametrize(
    "context,liked",
    [
        ({"reaction": "none"}, False),
        ({"reaction": "like"}, True),
        ({"reaction": "love"}, None),
        ({"reaction": None}, None),
        ({}, None),
    ],
)
def test_facebook_reads_a_like_only_from_no_reaction_or_a_like(context, liked):
    assert PLATFORMS["facebook"].liked(reacted(context)) is liked


def test_facebook_removes_the_like_through_the_guarded_public_setter():
    calls = []

    class Browser:
        def set_liked(self, observation, selected):
            calls.append((observation, selected))

    observation = reacted({"reaction": "like"})
    PLATFORMS["facebook"].unlike(Browser(), observation)
    assert calls == [(observation, False)]


def test_the_log_names_posts_by_hash_only(sample, tmp_path):
    guard_run = run(sample(), tmp_path)
    assert not any(post in json.dumps(guard_run.steps) for post in FEED)
