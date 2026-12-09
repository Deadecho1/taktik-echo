"""Recover brings a started session back to a selected For You post after its own failure."""

import pytest
from unit.social_media.reddit.home import browser, home_replay, inputs, started
from unit.social_media.reddit.replay import MANIFEST


def error_type():
    from taktik.core.social_media.reddit.services.browsing.version import RedditError

    return RedditError


def failed(screen):
    """A started session whose advance found Reddit away from its feed, then left on `screen`."""
    replay, reddit = started()
    replay.running = False
    with pytest.raises(error_type()):
        reddit.advance()
    replay.running = True
    replay.screen = screen
    replay.taps.clear()
    return replay, reddit


@pytest.mark.parametrize(
    "screen,taps,keys,community",
    [
        ("community-menu", [], ["back"], "fixture_sub_19"),
        ("video-player", [], ["back"], "fixture_sub_19"),
        ("inbox", ["Home"], [], "fixture_sub_19"),
        ("profile", ["Home"], [], "fixture_sub_01"),
        ("following", ["For You"], [], "fixture_sub_19"),
        ("feed-body", [], [], "fixture_sub_04"),
    ],
)
def test_recover_returns_to_a_selected_for_you_post(screen, taps, keys, community):
    replay, reddit = failed(screen)

    reddit.recover()

    assert (replay.taps, replay.keys) == (taps, keys)
    assert reddit.browsing_valid
    assert reddit.observe().community == community


def test_recover_launches_a_reddit_that_is_not_in_front():
    replay, reddit = failed("home-tabs")
    replay.running = False

    reddit.recover()

    assert replay.launches == [(MANIFEST["package"], MANIFEST["activity"])]
    assert reddit.observe().community == "fixture_sub_01"


def test_recover_does_not_read_the_account_again():
    replay, reddit = failed("home-tabs")

    reddit.recover()

    assert "You" not in replay.taps


def test_a_decision_made_before_recovery_applies_to_the_same_post_after_it():
    replay, reddit = started()
    observation = reddit.observe()
    replay.running = False
    with pytest.raises(error_type()):
        reddit.advance()
    replay.running = True

    reddit.recover()

    assert reddit.act("skip", observation).advanced is False


def test_a_screen_recovery_cannot_leave_stops_it_and_browsing_stays_invalid():
    replay, reddit = failed("video-player")
    replay.returns["video-player"] = "video-player"

    with pytest.raises(error_type()):
        reddit.recover()

    assert replay.keys == ["back"]
    assert not reddit.browsing_valid


def test_recover_before_a_start_is_refused_without_input():
    replay = home_replay()

    with pytest.raises(error_type(), match="Start Reddit"):
        browser(replay).recover()

    assert inputs(replay) == {"taps": [], "gestures": 0, "keys": [], "launches": []}


def test_another_build_is_refused_on_recovery_before_any_input():
    replay, reddit = failed("home-tabs")
    replay.version_name = "2026.48.3"

    with pytest.raises(error_type(), match=MANIFEST["version_name"]):
        reddit.recover()

    assert (replay.taps, replay.keys, replay.launches) == ([], [], [])
