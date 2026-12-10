"""What a Reddit hierarchy shows: which screen, its controls, and the items of its Home feed."""

from dataclasses import dataclass, field, replace

from lxml import etree

from taktik.core.shared.ui.geometry import (
    bounds,
    free_regions,
    intersection,
    required_bounds,
)
from taktik.core.social_media.reddit.ui.constants import PACKAGE
from taktik.core.social_media.reddit.ui.labels import ACCOUNT_PREFIX, YOU
from taktik.core.social_media.reddit.ui.posts import APP_POST, read_item

# Kinds that browsing leaves with one Back: they cover the feed instead of replacing a tab.
OVERLAYS = {"community_menu", "media_viewer", "unknown"}
SYSTEM_NAVIGATION = "com.android.systemui:id/navigation_bar_frame"
COMMUNITY_MENU = "com.reddit.frontpage:id/community_drawer_container"
TOP_BAR = "home_revamp_m1_app_bar"
BOTTOM_BAR = "bottom_nav"
NAV_BUTTON = "bottom_nav_button"
NAV_LABEL = "bottom_nav_button_label"
TABS = ("home_tab_home", "home_tab_following")


@dataclass(frozen=True)
class Screen:
    """`kind` is `feed` (the For You feed), `loading`, `following`, `profile` (the own profile),
    `inbox`, `community_menu`, `media_viewer` or `unknown`.

    `controls` maps the label of each clickable bottom navigation button and Home tab to its
    bounds. `viewport` is the part of the feed that no bar covers, and `interactive` the bounds of
    the posts that take their own touches.
    """

    kind: str
    size: tuple
    controls: dict = field(default_factory=dict)
    account: str | None = None
    items: tuple = ()
    viewport: tuple | None = None
    interactive: tuple = ()

    @property
    def feed_viewport(self):
        """The viewport of a feed screen, which every feed reading needs."""
        if self.viewport is None:
            raise ValueError(f"A Reddit {self.kind} screen has no feed viewport.")
        return self.viewport

    def posts_within(self, items=None):
        """The posts whose header the viewport shows, in feed order."""
        top, bottom = self.feed_viewport[1], self.feed_viewport[3]
        return [
            item
            for item in (self.items if items is None else items)
            if item.kind == "post" and item.starts_within(top, bottom)
        ]

    def after(self, key):
        """The items below the post of `key`, or every item when the feed does not hold it.

        Only posts have a key, so `None` names no item and gives every item.
        """
        keys = [item.key for item in self.items]
        if key is None or key not in keys:
            return self.items
        return self.items[keys.index(key) + 1 :]

    def next_post(self, key):
        """The first post below the post of `key` whose header the viewport shows."""
        return next(iter(self.posts_within(self.after(key))), None)

    def passed(self, key):
        """The kinds of the items between the post of `key` and the next post that does not start
        above the viewport."""
        top, bottom = self.feed_viewport[1], self.feed_viewport[3]
        kinds = []
        for item in self.after(key):
            if item.kind != "post":
                kinds.append(item.kind)
            elif not item.starts_above(top, bottom):
                break
        return kinds

    def layout(self):
        """What changes when the feed moves."""
        return tuple((item.kind, item.key, item.bounds) for item in self.items)

    def scroll_region(self, narrowest):
        """The tallest part of the viewport that no interactive post covers, at least `narrowest`
        wide."""
        regions = free_regions(self.feed_viewport, self.interactive, narrowest)
        return max(regions, key=lambda r: (r[3] - r[1], r[2] - r[0]), default=None)


def account_name(text):
    """A username without its `u/` prefix."""
    name = text.strip()
    if name[: len(ACCOUNT_PREFIX)].casefold() == ACCOUNT_PREFIX:
        name = name[len(ACCOUNT_PREFIX) :]
    return name


def read_screen(xml, size):
    root = etree.fromstring(xml.encode("utf-8"))
    ids = {node.get("resource-id"): node for node in root.iter("node")}
    kind = screen_kind(root, ids)
    screen = Screen(kind, tuple(size), controls(root, ids))
    if kind == "profile":
        name = account_name(ids["profile_username_text"].get("text", ""))
        return replace(screen, account=name or None)
    if kind != "feed":
        return screen
    return replace(
        screen,
        items=feed_items(ids["feed_lazy_column"]),
        viewport=viewport(ids, size),
        interactive=tuple(
            bounds(n) for n in root.iter("node") if n.get("resource-id") == APP_POST
        ),
    )


def screen_kind(root, ids):
    if dialog_shown(root):
        return "unknown"
    if shown(ids.get(COMMUNITY_MENU)):
        return "community_menu"
    if "fbp_screen" in ids:
        return "media_viewer"
    if "profile_username_text" in ids:
        return "profile" if own_profile(ids) else "unknown"
    if "inbox_screen" in ids:
        return "inbox"
    following = ids.get("home_tab_following")
    if "following_screen_surface" in ids or (
        following is not None and following.get("selected") == "true"
    ):
        return "following"
    if "home_screen_surface" in ids:
        return "feed" if "feed_lazy_column" in ids else "loading"
    return "unknown"


def dialog_shown(root):
    """Whether a second Reddit window, such as a dialog or a sheet, covers the first."""
    windows = [n for n in root.iterchildren("node") if n.get("package") == PACKAGE]
    return len(windows) > 1


def own_profile(ids):
    """Whether the profile shown is the own one: the bottom navigation has You selected."""
    return any(
        button.get("selected") == "true" and label_of(button, NAV_LABEL) == YOU
        for button in navigation_buttons(ids)
    )


def shown(node):
    rect = bounds(node) if node is not None else None
    return rect is not None and rect[0] < rect[2] and rect[1] < rect[3]


def controls(root, ids):
    found = {}
    for button in navigation_buttons(ids):
        add_control(found, button, label_of(button, NAV_LABEL))
    for tab in (ids.get(name) for name in TABS):
        if tab is not None:
            add_control(found, tab, label_of(tab))
    return found


def navigation_buttons(ids):
    bar = ids.get(BOTTOM_BAR)
    nodes = bar.iter("node") if bar is not None else ()
    return [node for node in nodes if node.get("resource-id") == NAV_BUTTON]


def add_control(found, node, label):
    if label and node.get("clickable") == "true" and shown(node):
        found[label] = bounds(node)


def label_of(node, resource_id=None):
    for child in node.iter("node"):
        if resource_id in (None, child.get("resource-id")) and child.get("text"):
            return child.get("text")
    return None


def feed_items(column):
    return tuple(
        item for child in column.iterchildren("node") if (item := read_item(child))
    )


def viewport(ids, size):
    """The part of the feed that no bar covers."""
    screen = (0, 0, *size)
    feed = intersection(required_bounds(ids["feed_lazy_column"]), screen)
    if feed is None:
        raise ValueError("The Reddit feed column is off the screen.")
    left, top, right, bottom = feed
    if shown(ids.get(TOP_BAR)):
        top = max(top, required_bounds(ids[TOP_BAR])[3])
    for lower in (BOTTOM_BAR, SYSTEM_NAVIGATION):
        if shown(ids.get(lower)):
            bottom = min(bottom, required_bounds(ids[lower])[1])
    return left, top, right, bottom
