"""Recover brings a started session back to a selected For You post after its own failure,
verifying the account again on the own profile on the way."""

import pytest
from unit.social_media.reddit.home import SIZES, browser, home_replay, inputs, started
from unit.social_media.reddit.replay import CAPTURED_SIZE, MANIFEST, xml

from taktik.core.social_media.reddit.services.browsing.version import RedditError


def failed(screen, *, home="home-tabs", size=CAPTURED_SIZE):
    """A started session whose advance found Reddit away from its feed, then left on `screen`
    with its Home tab on `home`, where Home on the profile returns."""
    replay, reddit = started(size=size)
    replay.running = False
    with pytest.raises(RedditError):
        reddit.advance()
    replay.running = True
    replay.screen = screen
    replay.transitions["profile", "Home"] = home
    replay.taps.clear()
    return replay, reddit


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize(
    "screen,home,taps,keys,community",
    [
        ("community-menu", "feed-bars", ["You", "Home"], ["back"], "fixture_sub_19"),
        ("video-player", "feed-bars", ["You", "Home"], ["back"], "fixture_sub_19"),
        ("inbox", "feed-bars", ["You", "Home"], [], "fixture_sub_19"),
        ("profile", "home-tabs", ["Home"], [], "fixture_sub_01"),
        ("following", "following", ["You", "Home", "For You"], [], "fixture_sub_19"),
        ("feed-bars", "feed-bars", ["You", "Home"], [], "fixture_sub_19"),
    ],
)
def test_recover_returns_to_a_selected_for_you_post(
    screen, home, taps, keys, community, size
):
    replay, reddit = failed(screen, home=home, size=size)

    reddit.recover()

    assert (replay.taps, replay.keys) == (taps, keys)
    assert reddit.browsing_valid
    assert reddit.observe().community == community


@pytest.mark.parametrize("size", SIZES)
def test_recover_launches_a_reddit_that_is_not_in_front(size):
    replay, reddit = failed("home-tabs", size=size)
    replay.running = False

    reddit.recover()

    assert replay.launches == [(MANIFEST["package"], MANIFEST["activity"])]
    assert reddit.observe().community == "fixture_sub_01"


def test_recover_reads_the_account_again_on_the_own_profile():
    replay, reddit = failed("home-tabs")

    reddit.recover()

    assert replay.taps == ["You", "Home"]
    assert reddit.browsing_valid


def test_recover_on_another_account_stops_on_the_profile():
    replay, reddit = failed("home-tabs")
    replay.variants["profile"] = xml("profile").replace(
        "u/fixture_account", "u/fixture_other"
    )

    with pytest.raises(RedditError, match="another account"):
        reddit.recover()

    assert replay.taps == ["You"]
    assert not reddit.browsing_valid


def test_a_decision_made_before_recovery_applies_to_the_same_post_after_it():
    replay, reddit = started()
    observation = reddit.observe()
    replay.running = False
    with pytest.raises(RedditError):
        reddit.advance()
    replay.running = True

    reddit.recover()

    assert reddit.act("skip", observation).advanced is False


def test_a_screen_recovery_cannot_leave_stops_it_and_browsing_stays_invalid():
    replay, reddit = failed("video-player")
    replay.returns["video-player"] = "video-player"

    with pytest.raises(RedditError):
        reddit.recover()

    assert replay.keys == ["back"]
    assert not reddit.browsing_valid


def test_recover_before_a_start_is_refused_without_input():
    replay = home_replay()

    with pytest.raises(RedditError, match="Start Reddit"):
        browser(replay).recover()

    assert inputs(replay) == {"taps": [], "gestures": 0, "keys": [], "launches": []}


def test_another_build_is_refused_on_recovery_before_any_input():
    replay, reddit = failed("home-tabs")
    replay.version_name = "2026.48.3"

    with pytest.raises(RedditError, match=MANIFEST["version_name"]):
        reddit.recover()

    assert (replay.taps, replay.keys, replay.launches) == ([], [], [])
