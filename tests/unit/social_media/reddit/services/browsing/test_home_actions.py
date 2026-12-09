"""Home is read-only: skip and watch send no input, and every other action is refused unread."""

from dataclasses import replace

import pytest
from unit.social_media.reddit.home import started

from taktik.core.shared.browsing import ACTIONS, ActionResult
from taktik.core.shared.phone_interaction import Status


def error_type():
    from taktik.core.social_media.reddit.services.browsing.version import RedditError

    return RedditError


@pytest.mark.parametrize("action", ["skip", "watch"])
def test_skip_and_watch_on_the_selected_post_send_no_input(action):
    replay, reddit = started()
    observation = reddit.observe()
    before = (list(replay.taps), len(replay.gestures), list(replay.keys))

    assert reddit.act(action, observation) == ActionResult()

    assert (replay.taps, len(replay.gestures), replay.keys) == before


@pytest.mark.parametrize(
    "action", [*sorted(set(ACTIONS) - {"skip", "watch"}), "downvote", "inspect_thread"]
)
def test_any_other_action_is_unsupported_before_the_screen_is_read(action):
    replay, reddit = started()
    observation = reddit.observe()
    replay.screen = "video-player"

    with pytest.raises(error_type()) as refused:
        reddit.act(action, observation)

    assert refused.value.result.status == Status.UNSUPPORTED
    assert reddit.browsing_valid


@pytest.mark.parametrize(
    "difference", [{"source_key": "another post"}, {"platform": "facebook"}]
)
def test_a_decision_about_another_post_is_discarded_and_browsing_stays_valid(
    difference,
):
    replay, reddit = started()
    observation = replace(reddit.observe(), **difference)

    with pytest.raises(error_type(), match="does not refer to the current post"):
        reddit.act("skip", observation)

    assert reddit.browsing_valid
    assert replay.taps == ["You", "Home"]


def test_a_decision_applies_to_the_same_post_seen_again_after_an_advance():
    replay, reddit = started()
    reddit.advance()
    observation = reddit.observe()
    replay.screen = "feed-promoted"

    assert reddit.act("skip", observation) == ActionResult()


def test_after_an_advance_the_earlier_decision_is_discarded():
    _, reddit = started()
    observation = reddit.observe()
    reddit.advance()

    with pytest.raises(error_type(), match="does not refer to the current post"):
        reddit.act("watch", observation)

    assert reddit.browsing_valid
