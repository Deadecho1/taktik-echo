"""Home scenarios over the Reddit replay: the feed order of the captures and the native routes.

The For You captures of 2026-12-09 follow each other in feed order, one upward swipe apart:

- `home-tabs`: Home right after opening, with its tabs; an image post, then an interactive app
  post.
- `feed-app-post`: the app post starts on screen, and a short text post starts below it.
- `feed-promoted`: that text post starts on screen, with a promoted post below it.
- `feed-after-promoted`: the promoted post starts on screen, and a text post below it.
- `feed-body`: that text post starts on screen, and a post with a cut body below it.

A second run of captures passes a Suggested communities module:
`feed-before-communities` (a video post starts on screen, the module below it), then
`feed-communities` (the module, then an image post), then `feed-after-communities`.

From any screen that shows the bottom navigation, You opens the own profile. Home on the profile
returns to the Home screen the scenario started on, or to `feed-bars` when it started elsewhere,
as Home on the inbox does. On the Following tab, For You returns to `feed-bars`. Back closes the
community menu onto `feed-bars`, and the full-screen video player onto `feed-after-back`, where a
downward swipe brings the bars back as `feed-bars`.
"""

from itertools import pairwise

from unit.social_media.reddit.replay import CAPTURED_SIZE, Replay

from taktik.core.social_media.reddit.services.browsing import RedditBrowser

ACCOUNT = "fixture_account"
SIZES = [CAPTURED_SIZE, (540, 1170), (1440, 3120)]
FEED_ORDER = [
    "home-tabs",
    "feed-app-post",
    "feed-promoted",
    "feed-after-promoted",
    "feed-body",
]
COMMUNITIES_ORDER = [
    "feed-before-communities",
    "feed-communities",
    "feed-after-communities",
]
WITH_BOTTOM_NAVIGATION = {"home", "home-tabs", "feed-bars", "following", "inbox"}


def home_replay(screen="home-tabs", *, size=CAPTURED_SIZE):
    replay = Replay(screen, size=size)
    replay.after_swipe = {
        **dict(pairwise(FEED_ORDER)),
        **dict(pairwise(COMMUNITIES_ORDER)),
    }
    replay.after_reveal = {"feed-after-back": "feed-bars"}
    replay.returns = {
        "community-menu": "feed-bars",
        "video-player": "feed-after-back",
    }
    replay.transitions = {
        ("following", "For You"): "feed-bars",
        ("inbox", "Home"): "feed-bars",
    }
    for shown in WITH_BOTTOM_NAVIGATION:
        replay.transitions[shown, "You"] = "profile"
    # Home keeps its own place: the profile returns to the Home screen the session started on.
    replay.transitions["profile", "Home"] = (
        screen if screen in WITH_BOTTOM_NAVIGATION - {"inbox"} else "feed-bars"
    )
    return replay


def browser(replay, workflows=("home",)):
    return RedditBrowser(replay.phone, set(workflows))


def started(screen="home-tabs", *, size=CAPTURED_SIZE):
    """A browser that verified the fixture account and selected a Home post."""
    replay = home_replay(screen, size=size)
    reddit = browser(replay)
    reddit.start(ACCOUNT, "home")
    return replay, reddit


def skipped(*kinds):
    """The `navigation_gaps` of an observation reached by passing items of `kinds`."""
    return [{"basis": "skipped", "item": kind} for kind in kinds]


def inputs(replay):
    return {
        "taps": list(replay.taps),
        "gestures": len(replay.gestures),
        "keys": list(replay.keys),
        "launches": list(replay.launches),
    }
