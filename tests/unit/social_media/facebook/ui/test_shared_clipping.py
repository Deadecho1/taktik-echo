"""Captured owner clipping accepts motion without inventing a later successor."""

from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def captured_boundary():
    return tuple(
        read_screen(xml(f"home-shared-clipping-{stage}"), (1080, 2340))
        for stage in ("before", "after")
    )


class ClippingBoundary(Replay):
    boundary_started = False
    boundary_consumed = False

    def swipe_points(self, points, duration):
        if self.boundary_started:
            if self.boundary_consumed:
                raise RuntimeError("No captured post-clipping successor")
            self.boundary_consumed = True
        super().swipe_points(points, duration)


def test_native_clipping_preserves_independent_motion():
    before, after = captured_boundary()
    assert before.posts[0].content_key == after.posts[0].content_key
    assert (
        before.posts[0].context["shared_post"] == after.posts[0].context["shared_post"]
    )
    assert motion(before, after) == -121


def test_synthetic_shifted_boundary_uses_native_container_geometry():
    screens = []
    for stage in ("before", "after"):
        root = etree.fromstring(xml(f"home-shared-clipping-{stage}").encode())
        for node in root.iter("node"):
            left, top, right, bottom = bounds(node)
            node.set("bounds", f"[{left},{top + 40}][{right},{bottom + 40}]")
        screens.append(read_screen(etree.tostring(root), (1080, 2380)))
    assert screens[0].posts[0].shared_scroll_bounds[1] == 176
    assert motion(*screens) == -121


@pytest.mark.parametrize(
    "attribute,value", [("scrollable", "false"), ("class", "android.view.ViewGroup")]
)
def test_synthetic_unverified_scroll_owner_cannot_explain_clipping(attribute, value):
    screens = []
    for stage in ("before", "after"):
        root = etree.fromstring(xml(f"home-shared-clipping-{stage}").encode())
        for node in root.xpath(
            './/*[@class="androidx.recyclerview.widget.RecyclerView"]'
        ):
            node.set(attribute, value)
        screens.append(read_screen(etree.tostring(root), (1080, 2340)))
    assert screens[0].posts[0].shared_scroll_bounds is None
    assert motion(*screens) is None


@pytest.mark.parametrize("change", ["viewport", "overlay", "size", "scroll_regions"])
def test_synthetic_changed_environment_does_not_explain_clipping(change):
    before, after = captured_boundary()
    changes = {
        "viewport": (0, 1, 1080, 2340),
        "overlay": (*after.overlays, (0, 2300, 1080, 2340)),
        "size": (1080, 2400),
        "scroll_regions": (*after.scroll_regions, (0, 140, 1080, 2340)),
    }
    attribute = "overlays" if change == "overlay" else change
    assert motion(before, replace(after, **{attribute: changes[change]})) is None


@pytest.mark.parametrize(
    "change",
    ["author_top", "author_bottom", "card_bottom", "inset_bottom", "container", "body"],
)
def test_synthetic_clipping_contradictions_still_refuse(change):
    before, after = captured_boundary()
    post = after.posts[0]
    if change.startswith("author"):
        rect = list(post.author.bounds)
        rect[1 if change == "author_top" else 3] += 3
        post = replace(post, author=replace(post.author, bounds=tuple(rect)))
    elif change == "card_bottom":
        post = replace(post, bounds=(*post.bounds[:3], post.bounds[3] + 3))
    elif change == "inset_bottom":
        post = replace(
            post,
            embedded_bounds=(*post.embedded_bounds[:3], post.embedded_bounds[3] + 3),
        )
    elif change == "container":
        post = replace(post, shared_scroll_bounds=None)
    else:
        shared = dict(
            post.context["shared_post"], accessibility_caption="Changed known body"
        )
        post = replace(post, context=dict(post.context, shared_post=shared))
    assert motion(before, replace(after, posts=(post, *after.posts[1:]))) is None


def test_clipping_requires_independent_movement_and_refuses_unchanged_screen():
    before, after = captured_boundary()
    assert motion(before, before) is None
    without_anchors = [
        replace(
            screen,
            posts=tuple(replace(post, navigation_spans=()) for post in screen.posts),
        )
        for screen in (before, after)
    ]
    assert motion(*without_anchors) is None


@pytest.mark.parametrize("seed", [1, 2])
def test_public_clipping_boundary_reaches_uncaptured_successor_limit(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = ClippingBoundary(seed=seed)
    # Account enrollment and the earlier-frame jump are synthetic setup only.
    replay.screens["home"] = with_home_chrome(xml("home-shared-profile-before"))
    replay.screens["before"] = xml("home-shared-clipping-before")
    replay.screens["after"] = xml("home-shared-clipping-after")
    replay.next_scroll = "before"
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        browser.advance()
        browser.advance()
        source = browser.observe()
        assert source.author_display_name == "Fixture Successor Author"
        replay.boundary_started = True
        replay.next_scroll = "after"
        replay.taps.clear()
        replay.gestures.clear()
        with pytest.raises(
            InteractionError, match="No captured post-clipping successor"
        ):
            browser.advance()
        assert replay.boundary_consumed
        assert len(replay.gestures) == 1
        assert not replay.taps and not browser.browsing_valid
    finally:
        replay.phone.close().require()
