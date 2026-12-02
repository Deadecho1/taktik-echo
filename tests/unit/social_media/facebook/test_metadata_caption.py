"""Nearby native audience metadata cannot become a second body caption."""

from copy import deepcopy

import pytest
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import altered_frame, running
from unit.social_media.facebook.test_wrapped_prompt import (
    assert_feedback_controls_excluded,
)

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def bodies(screen):
    return [m for m in screen.navigation_modules if m.key[0] == "post_body"]


def test_body_retains_two_anchors_when_header_leaves_nearby_metadata():
    before = read_screen(xml("home-metadata-caption-3"), (1080, 2340))
    after = read_screen(xml("home-metadata-caption-4"), (1080, 2340))
    assert motion(before, after) == -52
    assert len(bodies(before)) == len(bodies(after)) == 1
    assert bodies(before)[0].owner is not None
    assert bodies(after)[0].owner is None
    assert bodies(after)[0].key == ("post_body", "A short nature caption.", "Photo")
    assert len(bodies(after)[0].spans) == 2
    assert not any(p.observable for p in after.posts)


def test_public_header_loss_keeps_context_without_inventing_a_successor(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-metadata-caption-0"))
    taps = list(replay.taps)

    def scroll(points, duration):
        assert_feedback_controls_excluded(replay.dump_hierarchy(), points)
        replay.gestures.append(points)
        frame = min(len(replay.gestures), 4)
        replay.screens["captured-home"] = xml(f"home-metadata-caption-{frame}")

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) == 12
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("caption", ["15h•Shared with: Public", "Interested"])
def test_authored_metadata_or_feedback_words_remain_the_body_caption(caption):
    def change(root):
        node = root.xpath('.//*[@text="A short nature caption."]')[0]
        for attr in ("text", "content-desc"):
            node.set(attr, caption)

    screen = read_screen(altered_frame("home-metadata-caption-3", change), (1080, 2340))
    assert bodies(screen)[0].key[1] == caption
    assert screen.posts[0].caption == caption


@pytest.mark.parametrize(
    "defect",
    ["noninteractive", "missing_role", "hidden", "disabled", "foreign", "duplicate"],
)
def test_unverified_caption_role_cannot_retain_body_navigation(defect):
    def damage(root):
        node = root.xpath('.//*[@text="A short nature caption."]')[0]
        if defect == "duplicate":
            node.addnext(deepcopy(node))
        elif defect == "missing_role":
            node.attrib.pop("clickable")
        else:
            attr, value = {
                "noninteractive": ("clickable", "false"),
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
            }[defect]
            node.set(attr, value)

    screen = read_screen(altered_frame("home-metadata-caption-4", damage), (1080, 2340))
    assert not bodies(screen)


def test_another_interactive_candidate_remains_ambiguous():
    def damage(root):
        root.xpath('.//*[@text="15h•Shared with: Public"]')[0].set("clickable", "true")

    screen = read_screen(altered_frame("home-metadata-caption-4", damage), (1080, 2340))
    assert not bodies(screen)


def test_empty_caption_cannot_supply_body_navigation():
    def damage(root):
        node = root.xpath('.//*[@text="A short nature caption."]')[0]
        for attr in ("text", "content-desc"):
            node.set(attr, "")

    screen = read_screen(altered_frame("home-metadata-caption-4", damage), (1080, 2340))
    assert not bodies(screen)
