"""Advance selects the next recognized post and scrolls past everything else without touching it.

Promoted posts, interactive app posts, community modules and any item the reader does not
recognize are passed by scrolling, never tapped, and each kind passed is recorded once in the
`navigation_gaps` of the next observation.
"""

import pytest
from lxml import etree
from unit.social_media.reddit.home import SIZES, skipped, started
from unit.social_media.reddit.replay import MANIFEST, xml

from taktik.core.social_media.reddit.services.browsing.version import RedditError

MAX_SCROLLS = 8


def with_dialog(screen):
    """Synthetic variant: `screen` under a second Reddit window, the one of `home-loading`, as a
    dialog or a sheet opens its own window."""
    root = etree.fromstring(xml(screen).encode("utf-8"))
    other = etree.fromstring(xml("home-loading").encode("utf-8"))
    root.append(
        next(n for n in other.iterchildren() if n.get("package") == MANIFEST["package"])
    )
    return etree.tostring(root, encoding="unicode")


def advanced(reddit, times=1):
    for _ in range(times):
        reddit.advance()
    return reddit.observe()


@pytest.mark.parametrize("size", SIZES)
def test_advance_passes_an_interactive_app_post_without_touching_it(size):
    replay, reddit = started(size=size)
    first = reddit.observe()

    observation = advanced(reddit)

    assert observation.community == "fixture_sub_03"
    assert observation.title == "Fed godu Dubekifu dad bobo bid??"
    assert observation.identity != first.identity
    assert observation.post_context["navigation_gaps"] == skipped("app_post")
    assert replay.taps == ["You", "Home"]
    assert replay.gestures


@pytest.mark.parametrize("size", SIZES)
def test_advance_passes_a_promoted_post(size):
    replay, reddit = started(size=size)

    observation = advanced(reddit, 2)

    assert observation.community == "fixture_sub_04"
    assert observation.post_context["navigation_gaps"] == skipped("promoted")
    assert replay.taps == ["You", "Home"]


@pytest.mark.parametrize("size", SIZES)
def test_advance_brings_a_post_cut_at_the_bottom_up_into_view(size):
    """In `feed-app-post` the next post shows only its header and title; one more scroll draws
    the rest of it, as `feed-promoted` shows."""
    replay, reddit = started(size=size)

    observation = advanced(reddit)

    assert replay.screen == "feed-promoted"
    assert len(replay.gestures) == 2
    assert (observation.media_type, observation.caption_type) == ("text", "full")


@pytest.mark.parametrize("size", SIZES)
def test_a_post_one_framing_scroll_leaves_cut_gets_another(size):
    """Synthetic variant: the first framing scroll shows `feed-app-post` again, as a scroll too
    short beside the app post would."""
    replay, reddit = started(size=size)
    replay.variants["feed-app-post-again"] = xml("feed-app-post")
    replay.after_swipe["feed-app-post"] = "feed-app-post-again"
    replay.after_swipe["feed-app-post-again"] = "feed-promoted"

    observation = advanced(reddit)

    assert replay.screen == "feed-promoted"
    assert len(replay.gestures) == 3
    assert (observation.media_type, observation.caption_type) == ("text", "full")


def test_a_post_that_framing_cannot_bring_up_stops_advance_within_its_scroll_budget():
    replay, reddit = started()
    replay.after_swipe["feed-app-post"] = "feed-app-post"

    with pytest.raises(RedditError, match="into view"):
        reddit.advance()

    assert len(replay.gestures) == 1 + MAX_SCROLLS
    assert not reddit.browsing_valid


@pytest.mark.parametrize("size", SIZES)
def test_advance_to_the_next_post_records_no_gap(size):
    _, reddit = started(size=size)

    observation = advanced(reddit, 3)

    assert observation.community == "fixture_sub_03"
    assert observation.caption_type == "truncated"
    assert "navigation_gaps" not in observation.post_context


@pytest.mark.parametrize("size", SIZES)
def test_advance_passes_a_suggested_communities_module(size):
    replay, reddit = started(size=size)
    replay.screen = "feed-before-communities"
    assert reddit.observe().community == "fixture_sub_09"

    observation = advanced(reddit)

    assert observation.community == "fixture_sub_05"
    assert observation.post_context["navigation_gaps"] == skipped("communities")
    assert replay.taps == ["You", "Home"]


@pytest.mark.parametrize("size", SIZES)
def test_advance_passes_an_item_it_does_not_recognize(size):
    """Synthetic variant: the promoted post is renamed into a module no reader knows."""
    replay, reddit = started(size=size)
    for screen in ["feed-promoted", "feed-after-promoted"]:
        replay.variants[screen] = (
            xml(screen)
            .replace('resource-id="promoted_post_unit"', 'resource-id="fixture_module"')
            .replace("From fixture_brand_01, Promoted post, ", "Fixture module, ")
        )
    replay.screen = "feed-promoted"
    assert reddit.observe().community == "fixture_sub_03"

    observation = advanced(reddit)

    assert observation.community == "fixture_sub_04"
    assert observation.post_context["navigation_gaps"] == skipped("unknown")
    assert replay.taps == ["You", "Home"]


def test_a_feed_that_does_not_move_stops_advance_within_its_scroll_budget():
    replay, reddit = started()
    replay.screen = "feed-body"
    reddit.observe()
    before = len(replay.gestures)

    with pytest.raises(RedditError):
        reddit.advance()

    assert 1 <= len(replay.gestures) - before <= MAX_SCROLLS
    assert not reddit.browsing_valid


@pytest.mark.parametrize("size", SIZES)
def test_an_overlay_after_a_scroll_gets_one_back_and_browsing_continues(size):
    replay, reddit = started(size=size)
    replay.after_swipe["home-tabs"] = "community-menu"

    observation = advanced(reddit)

    assert replay.keys == ["back"]
    assert observation.community == "fixture_sub_19"
    assert reddit.browsing_valid


@pytest.mark.parametrize("size", SIZES)
def test_an_overlay_after_a_framing_scroll_gets_one_back_and_browsing_continues(size):
    replay, reddit = started(size=size)
    replay.after_swipe["feed-app-post"] = "community-menu"
    replay.returns["community-menu"] = "feed-promoted"

    observation = advanced(reddit)

    assert replay.keys == ["back"]
    assert observation.community == "fixture_sub_03"
    assert reddit.browsing_valid


@pytest.mark.parametrize("size", SIZES)
def test_a_dialog_window_over_home_after_a_scroll_gets_one_back(size):
    """Synthetic variant: a second Reddit window, as a dialog or a sheet opens, covers
    `feed-promoted`."""
    replay, reddit = started(size=size)
    replay.variants["dialog"] = with_dialog("feed-promoted")
    replay.after_swipe["home-tabs"] = "dialog"
    replay.returns["dialog"] = "feed-promoted"

    observation = advanced(reddit)

    assert replay.keys == ["back"]
    assert observation.community == "fixture_sub_03"
    assert reddit.browsing_valid


def test_a_screen_that_one_back_does_not_return_to_the_feed_stops_advance():
    replay, reddit = started()
    replay.after_swipe["home-tabs"] = "video-player"
    replay.returns["video-player"] = "inbox"

    with pytest.raises(RedditError):
        reddit.advance()

    assert replay.keys == ["back"]
    assert replay.taps == ["You", "Home"]
    assert not reddit.browsing_valid


def test_reddit_not_in_front_stops_advance_before_any_gesture():
    replay, reddit = started()
    replay.running = False

    with pytest.raises(RedditError, match="not in front"):
        reddit.advance()

    assert not replay.gestures
    assert not reddit.browsing_valid


def test_advance_and_observe_are_refused_until_recovery():
    replay, reddit = started()
    replay.running = False
    with pytest.raises(RedditError):
        reddit.advance()
    replay.running = True

    for operation in (reddit.advance, reddit.observe):
        with pytest.raises(RedditError, match="Recover Reddit"):
            operation()

    assert not replay.gestures
