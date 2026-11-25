"""The native recommendation header carries navigation, never group actions."""

from copy import deepcopy
from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import altered_frame, running

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds, intersection, text_of
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def test_public_header_loss_retains_group_tray_and_refuses_uncaptured_successor(
    monkeypatch,
):
    replay, browser, _ = running(monkeypatch, xml("home-group-tray-0"))
    taps = list(replay.taps)

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml("home-group-tray-1")

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) == 9
    assert replay.taps == taps
    assert not browser.browsing_valid


def test_group_recommendations_prove_movement_without_post_attribution():
    before = read_screen(xml("home-group-tray-0"), (1080, 2340))
    after = read_screen(xml("home-group-tray-1"), (1080, 2340))
    assert motion(before, after) == -49
    assert after.navigation_modules
    assert not after.posts
    assert after.scroll_exclusions


@pytest.mark.parametrize(
    "defect",
    [
        "hidden",
        "foreign",
        "unknown",
        "covered",
        "duplicate",
        "misplaced_hide",
        "missing_grid",
    ],
)
def test_group_header_requires_unique_visible_native_layout(defect):
    def damage(root):
        title = root.xpath('.//*[@text="Suggested for you"]')[0]
        row = title
        while (
            row.getparent().get("class") != "androidx.recyclerview.widget.RecyclerView"
        ):
            row = row.getparent()
        if defect == "hidden":
            title.set("visible-to-user", "false")
        elif defect == "foreign":
            title.set("package", "com.example.foreign")
        elif defect == "unknown":
            for attr in ("text", "content-desc"):
                title.set(attr, "Unrecognized recommendations")
        elif defect == "covered":
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{
                    "class": "android.widget.FrameLayout",
                    "bounds": title.get("bounds"),
                },
            )
        elif defect == "duplicate":
            row.addnext(deepcopy(row))
        elif defect == "misplaced_hide":
            row.xpath('.//*[@content-desc="Hide"]')[0].set("bounds", "[0,200][60,260]")
        else:
            grid = row.xpath(
                './/*[@class="androidx.recyclerview.widget.RecyclerView"]'
            )[0]
            grid.getparent().remove(grid)

    before = read_screen(xml("home-group-tray-0"), (1080, 2340))
    after = read_screen(altered_frame("home-group-tray-1", damage), (1080, 2340))
    assert motion(before, after) == -49
    # The source body can independently move even when the tray is unrecognized.
    before, after = (
        replace(
            screen,
            posts=(),
            navigation_modules=tuple(
                module
                for module in screen.navigation_modules
                if module.key[0] != "post_body"
            ),
        )
        for screen in (before, after)
    )
    assert motion(before, after) is None


def test_public_advance_crosses_group_tray_without_touching_cards_or_join(monkeypatch):
    replay, browser, source = running(monkeypatch, xml("home-group-continuation-00"))
    frames = iter(range(1, 18))
    taps = list(replay.taps)

    def scroll(points, duration):
        root = etree.fromstring(replay.dump_hierarchy().encode())
        path = (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points) + 1,
            max(p[1] for p in points) + 1,
        )
        for title in root.xpath('.//*[@text="Suggested for you"]'):
            row = title
            while (
                row.getparent().get("class")
                != "androidx.recyclerview.widget.RecyclerView"
            ):
                row = row.getparent()
            for node in row.iter("node"):
                if node.get("clickable") == "true":
                    assert intersection(path, bounds(node)) is None, text_of(node)
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(
            f"home-group-continuation-{next(frames):02}"
        )

    replay.swipe_points = scroll
    browser.advance()
    successor = browser.observe()
    assert successor.author_display_name == "Fixture Tray Successor"
    assert successor.identity != source.identity
    assert len(replay.gestures) == 17
    assert replay.taps == taps
    assert browser.browsing_valid


@pytest.mark.parametrize("index", range(9, 17))
def test_native_group_tray_continuation_retains_scoped_movement(index):
    before = read_screen(xml(f"home-group-continuation-{index:02}"), (1080, 2340))
    after = read_screen(xml(f"home-group-continuation-{index + 1:02}"), (1080, 2340))
    assert motion(before, after) is not None
    assert before.kind == after.kind == "feed"
    assert not any(module.surfaces for module in after.navigation_modules)
