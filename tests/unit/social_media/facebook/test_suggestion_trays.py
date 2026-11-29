"""Captured Home recommendation traversal over public Browser and real Phone."""

from copy import deepcopy
from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_home_modules import altered_frame, running

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds, intersection, text_of
from taktik.core.social_media.facebook.services.browsing.navigation import (
    Facebook,
    motion,
    scroll_region,
)
from taktik.core.social_media.facebook.ui.screen import read_screen


def test_public_advance_crosses_pages_and_people_without_social_taps(monkeypatch):
    replay, browser, source = running(monkeypatch, xml("home-suggestions-00"))
    frames = iter(range(1, 30))
    taps = list(replay.taps)

    def scroll(points, duration):
        assert_suggestion_controls_excluded(replay.dump_hierarchy(), points)
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-suggestions-{next(frames):02}")

    replay.swipe_points = scroll
    browser.advance()
    successor = browser.observe()
    assert successor.author_display_name == "Fixture Successor"
    assert successor.identity != source.identity
    assert len(replay.gestures) == 29
    assert replay.taps == taps
    assert browser.browsing_valid


@pytest.mark.parametrize("index", range(8, 29))
def test_suggestion_headers_transfer_visible_movement_without_posts(index):
    before = read_screen(xml(f"home-suggestions-{index:02}"), (1080, 2340))
    after = read_screen(xml(f"home-suggestions-{index + 1:02}"), (1080, 2340))
    assert motion(before, after) is not None
    assert before.kind == after.kind == "feed"
    if index < 27:
        assert not any(post.observable for post in before.posts)


def assert_suggestion_controls_excluded(captured, points, *, exclusions=()):
    root = etree.fromstring(captured.encode())
    path = (
        min(p[0] for p in points),
        min(p[1] for p in points),
        max(p[0] for p in points) + 1,
        max(p[1] for p in points) + 1,
    )
    assert all(intersection(path, excluded) is None for excluded in exclusions)
    for row in root.xpath(
        './/*[@class="androidx.recyclerview.widget.RecyclerView"]/node'
    ):
        labels = {text_of(node) for node in row.iter("node")}
        if not (
            {"Suggested Pages for you", "People you may know"} & labels
            or {"Follow", "Preview"} <= labels
        ):
            continue
        for node in row.iter("node"):
            if node.get("clickable") != "true":
                continue
            if node.get("class") == "android.widget.ImageView" and text_of(
                node
            ).endswith("'s profile picture"):
                continue
            assert intersection(path, bounds(node)) is None, etree.tostring(node)


def tray_row(root, label="Suggested Pages for you"):
    row = root.xpath(".//*[@text=$label]", label=label)[0]
    while row.getparent().get("class") != "androidx.recyclerview.widget.RecyclerView":
        row = row.getparent()
    return row


@pytest.mark.parametrize(
    "defect",
    [
        "missing",
        "hidden",
        "disabled",
        "foreign",
        "duplicate_title",
        "duplicate_row",
        "grid_missing",
        "grid_duplicate",
        "grid_foreign",
        "grid_hidden",
        "grid_disabled",
        "misplaced_hide",
        "misplaced_grid",
        "authored_post",
        "covered",
    ],
)
def test_generic_buttons_do_not_prove_movement_without_unique_native_header(defect):
    def damage(root):
        row = tray_row(root)
        title = row.xpath('.//*[@text="Suggested Pages for you"]')[0]
        grid = row.xpath('.//*[@class="androidx.recyclerview.widget.RecyclerView"]')[0]
        if defect == "missing":
            title.getparent().remove(title)
        elif defect in {"duplicate_title", "duplicate_row", "grid_duplicate"}:
            node = {
                "duplicate_title": title,
                "duplicate_row": row,
                "grid_duplicate": grid,
            }[defect]
            node.addnext(deepcopy(node))
        elif defect == "grid_missing":
            grid.getparent().remove(grid)
        elif defect in {
            "hidden",
            "disabled",
            "foreign",
            "grid_hidden",
            "grid_disabled",
            "grid_foreign",
        }:
            attribute, value = {
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
            }[defect.removeprefix("grid_")]
            (grid if defect.startswith("grid_") else title).set(attribute, value)
        elif defect == "misplaced_grid":
            grid.set("bounds", "[0,136][1080,400]")
        elif defect == "misplaced_hide":
            row.xpath('.//*[@content-desc="Hide"]')[0].set("bounds", "[0,150][80,230]")
        elif defect == "authored_post":
            row.xpath('.//*[@content-desc="More options for this post"]')[0].set(
                "content-desc", "More options for Somebody's post"
            )
        else:
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{"class": "android.widget.FrameLayout", "bounds": row.get("bounds")},
            )

    before = read_screen(xml("home-suggestions-12"), (1080, 2340))
    after = read_screen(altered_frame("home-suggestions-13", damage), (1080, 2340))
    assert motion(replace(before, posts=()), replace(after, posts=())) is None


@pytest.mark.parametrize("index", range(20, 27))
def test_remaining_anonymous_page_controls_stay_excluded_after_header_clips(index):
    captured = xml(f"home-suggestions-{index:02}")
    screen = read_screen(captured, (1080, 2340))
    region, _ = scroll_region(screen)
    assert_suggestion_controls_excluded(
        captured, (region[:2], (region[2] - 1, region[3] - 1))
    )


@pytest.mark.parametrize(
    "defect", ["name", "hidden", "foreign", "disabled", "small", "duplicate"]
)
def test_portrait_gesture_surface_requires_native_scoped_picture(defect):
    def damage(root):
        row = tray_row(root, "People you may know")
        picture = row.xpath(
            './/*[@content-desc="Fixture Person A\'s profile picture"]'
        )[0]
        if defect == "name":
            picture.set("content-desc", "Somebody Else's profile picture")
        elif defect == "duplicate":
            picture.addnext(deepcopy(picture))
        else:
            attribute, value = {
                "hidden": ("visible-to-user", "false"),
                "foreign": ("package", "com.example.foreign"),
                "disabled": ("enabled", "false"),
                "small": ("bounds", "[31,1400][80,1500]"),
            }[defect]
            picture.set(attribute, value)

    after = read_screen(altered_frame("home-suggestions-26", damage), (1080, 2340))
    assert not any(module.surfaces for module in after.navigation_modules)


def test_stationary_suggestions_cannot_complete_public_advance(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-suggestions-00"))
    frames = iter(range(1, 14))
    taps = list(replay.taps)

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-suggestions-{next(frames, 13):02}")

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert not browser.browsing_valid
    assert len(replay.gestures) == 21
    assert replay.taps == taps


@pytest.mark.parametrize(
    "index,label", [(12, "Suggested Pages for you"), (26, "People you may know")]
)
def test_covered_title_cannot_leave_generic_buttons_as_movement_proof(index, label):
    def cover(root):
        title = root.xpath(".//*[@text=$label]", label=label)[0]
        etree.SubElement(
            root,
            "node",
            package="com.android.systemui",
            **{"class": "android.widget.FrameLayout", "bounds": title.get("bounds")},
        )

    before = read_screen(xml(f"home-suggestions-{index:02}"), (1080, 2340))
    after = read_screen(
        altered_frame(f"home-suggestions-{index + 1:02}", cover), (1080, 2340)
    )
    assert motion(replace(before, posts=()), replace(after, posts=())) is None
    assert after.scroll_exclusions


@pytest.mark.parametrize("defect,index", [("page_actions", 23), ("people_title", 29)])
@pytest.mark.parametrize("seed", [2, 3])
def test_missing_labels_never_expose_anonymous_card_controls(
    monkeypatch, defect, index, seed
):
    def damage(root):
        if defect == "people_title":
            title = root.xpath('.//*[@text="People you may know"]')[0]
            title.getparent().remove(title)
        else:
            for node in root.iter("node"):
                if text_of(node) in {"Follow", "Preview"}:
                    node.set("visible-to-user", "false")

    original = xml(f"home-suggestions-{index:02}")
    captured = altered_frame(f"home-suggestions-{index:02}", damage)
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["home"] = captured
    screen = read_screen(captured, (1080, 2340))
    _, exclusions = scroll_region(screen)

    def scroll(points, duration):
        replay.gestures.append(points)
        assert_suggestion_controls_excluded(original, points, exclusions=exclusions)

    replay.swipe_points = scroll
    app = Facebook(replay.phone)
    try:
        app._gesture(screen)
        assert replay.gestures
        if defect == "people_title":
            row = tray_row(etree.fromstring(original.encode()), "People you may know")
            portraits = [
                node
                for node in row.xpath('.//*[@class="android.widget.ImageView"]')
                if text_of(node).endswith("'s profile picture")
            ]
            assert len(portraits) == 2
            before = len(replay.gestures)
            for portrait in portraits:
                assert bounds(portrait) in exclusions
                blocked = replace(screen, scroll_regions=(bounds(portrait),))
                with pytest.raises(InteractionError, match="No native scroll region"):
                    app._gesture(blocked)
                assert len(replay.gestures) == before
        assert not replay.taps
    finally:
        replay.phone.close().require()
