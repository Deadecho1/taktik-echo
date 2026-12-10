"""Account-verified, read-only browsing of the Reddit Home feed through one owned Phone."""

from contextlib import contextmanager

from taktik.core.shared.device.apps import APPS
from taktik.core.social_media.reddit.services.browsing.version import (
    RedditError,
    VersionGuard,
)
from taktik.core.social_media.reddit.ui.constants import PACKAGE
from taktik.core.social_media.reddit.ui.labels import FOR_YOU, HOME, YOU
from taktik.core.social_media.reddit.ui.screen import (
    OVERLAYS,
    account_name,
    read_screen,
)

APP = APPS["reddit"]
POLLS = 20
POLL_SECONDS = 0.5
INPUT_SECONDS = 0.3
SCROLL_SECONDS = 0.5
MAX_SCROLLS = 8
# Back, Home, For You, and one spare step for a tab that opened slowly.
ROUTE_STEPS = 4
# Hidden bars come back on a downward flick. On the Galaxy A06 a controlled downward scroll right
# after Reddit resumed left them hidden in most tries, and a flick brought them back in each try;
# the spare flicks cover a flick that lands while the feed still settles.
REVEALS = 3
# Shares of the scroll region's height; the phone refuses a scroll above 0.8 of its region.
DEFAULT_TRAVEL = 0.6
MAX_TRAVEL = 0.75
# Shares of the screen: the shortest controlled scroll, the flick that brings hidden bars back, and
# the narrowest strip a scroll may start in.
MIN_TRAVEL = 0.05
REVEAL_TRAVEL = 0.25
NARROWEST_REGION = 0.08


class Reddit:
    """Home browsing: one verified account, one selected post, and what was passed to reach it."""

    def __init__(self, phone):
        self.phone = phone
        self.guard = VersionGuard(phone)
        self.verified_account = None
        self._expected = None
        self._selected = None
        self._passed = (None, ())

    @property
    def browsing_valid(self):
        return self.verified_account is not None and not self.guard.refused

    @contextmanager
    def _operation(self):
        try:
            self.guard.check()
            yield
            self.guard.check()
        except BaseException:
            self.verified_account = None
            raise

    def start(self, account, workflow="home", target=""):
        expected = account_name(account)
        if not expected:
            raise ValueError("Reddit Home needs the account's username.")
        if workflow != "home" or target:
            raise ValueError("Reddit Home takes no target.")
        with self._operation():
            self.verified_account = self._expected = None
            profile = self._own_profile(self._bottom_navigation(self._in_front()))
            if profile.account.casefold() != expected.casefold():
                raise RedditError("The Reddit profile names another account.")
            self._for_you(profile)
            self._enter_feed()
            self.verified_account = self._expected = expected

    def recover(self):
        """Return to a selected For You post after a failure, without reading the account again."""
        if self._expected is None:
            raise RedditError("Start Reddit and verify its account first.")
        with self._operation():
            self.verified_account = None
            self._for_you(self._in_front())
            self._enter_feed()
            self.verified_account = self._expected

    def observe(self):
        """The selected post: the one advance chose while it still starts on screen, else the
        first post that does."""
        with self._operation():
            self._require_valid()
            item = self._selection(self._snapshot())
            if item is None:
                raise RedditError("Reddit shows no selectable Home post.")
            self._selected = item.key
            return item.post

    def passed_before(self, key):
        """The kinds of items the last movement passed to reach the post of `key`."""
        selected, passed = self._passed
        return list(passed) if key == selected else []

    def advance(self):
        with self._operation():
            self._require_valid()
            screen = self._snapshot()
            previous = self._selection(screen)
            if previous is None:
                raise RedditError("Reddit shows no selected Home post to advance from.")
            screen, following, passed = self._scan(screen, previous.key)
            self._frame(screen, following)
            self._select(following, passed)

    def _require_valid(self):
        if self.browsing_valid:
            return
        if self._expected is None:
            raise RedditError("Start Reddit and verify its account first.")
        raise RedditError("Recover Reddit before browsing on.")

    def _selection(self, screen):
        if screen.kind != "feed":
            return None
        posts = screen.posts_within()
        tracked = [post for post in posts if post.key == self._selected]
        return next(iter(tracked or posts), None)

    def _select(self, item, passed):
        self._selected = item.key
        self._passed = (item.key, tuple(dict.fromkeys(passed)))

    def _enter_feed(self):
        screen = self._settled(
            lambda s: s.kind == "feed" and s.items, "the Reddit Home feed"
        )
        item, passed = self._selection(screen), ()
        if item is None:
            _, item, passed = self._scan(screen, None)
        self._select(item, passed)

    def _scan(self, screen, previous):
        """Scroll until a post below `previous` starts on screen: the screen, that post, and the
        kinds of the items passed on the way."""
        passed = screen.passed(previous)
        backed = False
        for _ in range(MAX_SCROLLS):
            before = screen
            self._scroll(screen, previous)
            screen = self._snapshot()
            if screen.kind != "feed" and not backed:
                self._back()
                backed = True
                screen = self._snapshot()
            if screen.kind != "feed":
                raise RedditError(f"Reddit left its Home feed for {screen.kind}.")
            if screen.layout() == before.layout():
                continue
            passed += screen.passed(previous)
            following = screen.next_post(previous)
            if following is not None:
                return screen, following, passed
        raise RedditError(f"No next Reddit post within {MAX_SCROLLS} scrolls.")

    def _frame(self, screen, item):
        """Bring a post that the screen cuts at the bottom up to the top of the viewport, so that
        its body and its media are drawn when it is read."""
        travel = item.description_top - screen.viewport[1]
        if item.whole or travel < screen.size[1] * MIN_TRAVEL:
            return
        region = self._scroll_region(screen)
        self._gesture(
            "scroll", region, "up", min(travel, (region[3] - region[1]) * MAX_TRAVEL)
        )
        framed = self._snapshot()
        if framed.kind != "feed" or item.key not in {
            post.key for post in framed.posts_within()
        }:
            raise RedditError(
                "Reddit lost the selected post while bringing it into view."
            )

    def _in_front(self):
        """The loaded screen, after launching Reddit through its catalog entry if needed."""
        if not self._reddit_in_front():
            self.phone.command("launch", (APP["package"], APP["activity"])).require()
            self.phone.wait(APP["launch_wait"], purpose="readiness")
            self._poll(self._reddit_in_front, "Reddit in front after its launch")
        return self._settled()

    def _bottom_navigation(self, screen):
        """A screen whose bottom navigation offers You, or the own profile itself."""
        backed, reveals = False, 0
        while screen.kind in OVERLAYS or not (
            screen.kind == "profile" or YOU in screen.controls
        ):
            if screen.kind in OVERLAYS and not backed:
                self._back()
                backed = True
            elif screen.kind == "feed" and reveals < REVEALS:
                self._reveal_bars(screen)
                reveals += 1
            else:
                raise RedditError.unsupported(
                    f"Reddit shows no way to its profile from {screen.kind}."
                )
            screen = self._settled()
        return screen

    def _own_profile(self, screen):
        if screen.kind != "profile":
            self._tap(screen, YOU)
        return self._settled(
            lambda s: s.kind == "profile" and s.account, "the own Reddit profile"
        )

    def _for_you(self, screen):
        """Return to the For You feed from another tab, the Following feed or one overlay."""
        backed = False
        for _ in range(ROUTE_STEPS):
            if screen.kind == "feed":
                return screen
            if screen.kind in OVERLAYS and not backed:
                self._back()
                backed = True
            elif screen.kind == "following":
                self._tap(screen, FOR_YOU)
            elif HOME in screen.controls:
                self._tap(screen, HOME)
            else:
                raise RedditError.unsupported(
                    f"Cannot return to the Reddit Home feed from {screen.kind}."
                )
            screen = self._settled()
        raise RedditError("Reddit did not reach its Home feed.")

    def _reddit_in_front(self):
        return self.phone.read("app").package == PACKAGE

    def _snapshot(self):
        if not self._reddit_in_front():
            raise RedditError("Reddit is not in front.")
        screen = read_screen(self.phone.read("hierarchy"), self.phone.read("size"))
        if not self._reddit_in_front():
            raise RedditError("Reddit left the front while being read.")
        return screen

    def _settled(
        self, accept=lambda s: s.kind != "loading", description="Reddit loaded"
    ):
        return self._poll(lambda: self._accepted(accept), description)

    def _accepted(self, accept):
        screen = self._snapshot()
        return screen if accept(screen) else None

    def _poll(self, read, description):
        for attempt in range(POLLS):
            if value := read():
                return value
            if attempt + 1 < POLLS:
                self.phone.wait(POLL_SECONDS, purpose="readiness")
        raise RedditError(f"Cannot verify {description}.")

    def _tap(self, screen, label):
        target = screen.controls.get(label)
        if target is None:
            raise RedditError.unsupported(f"Reddit shows no {label} control.")
        self.guard.check()
        self.phone.tap(target).require()
        self.phone.wait(INPUT_SECONDS, purpose="readiness")

    def _back(self):
        self.guard.check()
        self.phone.command("back").require()
        self.phone.wait(INPUT_SECONDS, purpose="readiness")

    def _scroll(self, screen, previous):
        region = self._scroll_region(screen)
        self._gesture("scroll", region, "up", scroll_travel(screen, region, previous))

    def _reveal_bars(self, screen):
        region = self._scroll_region(screen)
        travel = fitted(screen.size[1] * REVEAL_TRAVEL, region)
        self._gesture("flick", region, "down", travel)

    def _scroll_region(self, screen):
        region = screen.scroll_region(screen.size[0] * NARROWEST_REGION)
        if region is None:
            raise RedditError.unsupported(
                "No part of the Reddit feed is free to scroll."
            )
        return region

    def _gesture(self, intent, region, direction, travel):
        self.guard.check()
        self.phone.gesture(intent, direction, region, distance=travel).require()
        self.phone.wait(SCROLL_SECONDS, purpose="readiness")


def scroll_travel(screen, region, previous):
    """Bring the item below `previous` to the top of the viewport, within what the region allows."""
    top, bottom = screen.viewport[1], screen.viewport[3]
    upcoming = [
        item.bounds[1] for item in screen.after(previous) if item.bounds[1] > top
    ]
    wanted = (
        upcoming[0] - top
        if upcoming and upcoming[0] < bottom
        else (region[3] - region[1]) * DEFAULT_TRAVEL
    )
    return max(screen.size[1] * MIN_TRAVEL, fitted(wanted, region))


def fitted(travel, region):
    """`travel`, shortened to what one gesture may cover in `region`."""
    return min(travel, (region[3] - region[1]) * MAX_TRAVEL)
