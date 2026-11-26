"""Native subscription promotions supply navigation evidence without post credit."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import altered_frame, running

from taktik.core.shared.phone_interaction import InteractionCancelled
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def title(root):
    return root.xpath('.//*[@text="Get a verified badge"]')[0]


def modules(screen):
    return [m for m in screen.navigation_modules if m.key[0] == "meta_verified"]


@pytest.mark.parametrize("index", range(7, 13))
def test_captured_promotion_preserves_native_movement(index):
    before = read_screen(xml(f"home-meta-verified-{index:02}"), (1080, 2340))
    after = read_screen(xml(f"home-meta-verified-{index + 1:02}"), (1080, 2340))
    assert modules(before) and modules(after)
    assert motion(before, after) in {-53, -54}
    assert not after.posts
    assert not any(m.surfaces for m in modules(after))


def test_public_home_crosses_captured_promotion_without_offer_input(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-meta-verified-00"))
    frames = iter(range(1, 16))
    taps = list(replay.taps)

    def scroll(points, duration):
        number = next(frames, None)
        if number is None:
            raise InteractionCancelled("Captured continuation ends before successor")
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-meta-verified-{number:02}")

    replay.swipe_points = scroll
    with pytest.raises(InteractionCancelled, match="continuation ends"):
        browser.advance()
    assert len(replay.gestures) == 15
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect", ["missing", "hidden", "disabled", "foreign", "covered", "authored"]
)
def test_promotion_title_requires_native_visible_nonpost_owner(defect):
    def damage(root):
        node = title(root)
        if defect == "missing":
            node.getparent().remove(node)
        elif defect == "covered":
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{
                    "class": "android.widget.FrameLayout",
                    "bounds": node.get("bounds"),
                    "text": "Synthetic notification",
                },
            )
        elif defect == "authored":
            option = root.xpath('.//*[@content-desc="More options for this post"]')[0]
            option.set("content-desc", "More options for Fixture Author’s post")
        else:
            attr, value = {
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
            }[defect]
            node.set(attr, value)

    before = read_screen(xml("home-meta-verified-07"), (1080, 2340))
    after = read_screen(altered_frame("home-meta-verified-08", damage), (1080, 2340))
    assert not modules(after)
    assert motion(before, after) is None


def test_duplicate_promotion_cannot_supply_unique_movement():
    def duplicate(root):
        row = title(root)
        while (
            row.getparent().get("class") != "androidx.recyclerview.widget.RecyclerView"
        ):
            row = row.getparent()
        row.addnext(deepcopy(row))

    before = read_screen(xml("home-meta-verified-07"), (1080, 2340))
    after = read_screen(altered_frame("home-meta-verified-08", duplicate), (1080, 2340))
    assert motion(before, after) is None


def test_unchanged_promotion_is_not_movement():
    screen = read_screen(xml("home-meta-verified-08"), (1080, 2340))
    assert motion(screen, screen) is None


@pytest.mark.parametrize(
    "defect",
    [
        "container_interactive",
        "row_interactive",
        "title_interactive",
        "description_changed",
        "description_interactive",
        "name_interactive",
        "offer_changed",
        "offer_disabled",
        "offer_above_caption",
        "hide_not_clickable",
        "option_outside_header",
        "details_reordered",
        "unknown_bounds",
    ],
)
def test_unknown_promotion_layout_supplies_no_navigation_evidence(defect):
    def damage(root):
        heading = title(root)
        details = heading.getparent()
        _, _, offer = details.getparent()
        description = details[1]
        option = root.xpath('.//*[@content-desc="See more options for this post"]')[0]
        hide = root.xpath('.//*[@content-desc="Hide"]')[0]
        if defect == "container_interactive":
            details.getparent().set("clickable", "true")
        elif defect == "row_interactive":
            row = heading
            while (
                row.getparent().get("class")
                != "androidx.recyclerview.widget.RecyclerView"
            ):
                row = row.getparent()
            row.set("clickable", "true")
        elif defect == "title_interactive":
            heading.set("clickable", "true")
        elif defect == "description_changed":
            for attr in ("text", "content-desc"):
                description.set(attr, "An unrelated promotion description")
        elif defect == "description_interactive":
            description.set("clickable", "true")
        elif defect == "name_interactive":
            root.xpath('.//*[@text="Fixture Enrolled Account"]')[0].set(
                "clickable", "true"
            )
        elif defect == "offer_changed":
            offer.set("content-desc", "Open unrelated profile")
        elif defect == "offer_disabled":
            offer.set("enabled", "false")
        elif defect == "offer_above_caption":
            offer.set("bounds", heading.get("bounds"))
        elif defect == "hide_not_clickable":
            hide.set("clickable", "false")
        elif defect == "option_outside_header":
            details.getparent().append(option)
        elif defect == "details_reordered":
            details.insert(0, description)
        else:
            offer.set("bounds", "unreadable")

    before = read_screen(xml("home-meta-verified-07"), (1080, 2340))
    after = read_screen(altered_frame("home-meta-verified-08", damage), (1080, 2340))
    assert not modules(after)
    assert motion(before, after) is None


def test_changed_enrolled_name_breaks_promotion_continuity():
    def rename(root):
        name = root.xpath('.//*[@text="Fixture Enrolled Account"]')[0]
        for attr in ("text", "content-desc"):
            name.set(attr, "Different Fixture Account")

    before = read_screen(xml("home-meta-verified-07"), (1080, 2340))
    after = read_screen(altered_frame("home-meta-verified-08", rename), (1080, 2340))
    assert modules(before) and modules(after)
    assert motion(before, after) is None
