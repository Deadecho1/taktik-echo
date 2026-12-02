"""Native wrapped recommendation controls never become authored caption text."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import altered_frame, running

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds, intersection, text_of
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def test_original_public_drag_preserves_caption_and_stops_at_captured_boundary(
    monkeypatch,
):
    replay, browser, source = running(monkeypatch, xml("home-wrapped-prompt-before"))
    taps = list(replay.taps)

    def scroll(points, duration):
        assert_feedback_controls_excluded(replay.dump_hierarchy(), points)
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml("home-wrapped-prompt-clipped")

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) == 9
    assert replay.taps == taps
    assert not browser.browsing_valid
    post = read_screen(xml("home-wrapped-prompt-clipped"), (1080, 2340)).posts[-1]
    assert post.content_key == source.source_key
    assert post.caption == source.caption


def test_public_advance_crosses_wrapped_prompt_without_feedback_taps(monkeypatch):
    replay, browser, source = running(monkeypatch, xml("home-wrapped-prompt-0"))
    taps = list(replay.taps)
    frames = iter(range(1, 6))

    def scroll(points, duration):
        assert_feedback_controls_excluded(replay.dump_hierarchy(), points)
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-wrapped-prompt-{next(frames)}")

    replay.swipe_points = scroll
    browser.advance()
    successor = browser.observe()
    assert successor.author_display_name == "Fixture Prompt Successor"
    assert successor.identity != source.identity
    assert len(replay.gestures) == 5
    assert replay.taps == taps
    assert browser.browsing_valid


@pytest.mark.parametrize("index", range(1, 7))
def test_full_and_clipped_wrapped_prompt_stays_out_of_source_caption(index):
    before = read_screen(xml(f"home-wrapped-prompt-{index - 1}"), (1080, 2340))
    after = read_screen(xml(f"home-wrapped-prompt-{index}"), (1080, 2340))
    source = after.posts[0]
    assert source.caption == "A simple fixture caption"
    assert motion(before, after) is not None


def assert_feedback_controls_excluded(captured, points):
    root = etree.fromstring(captured.encode())
    path = (
        min(p[0] for p in points),
        min(p[1] for p in points),
        max(p[0] for p in points) + 1,
        max(p[1] for p in points) + 1,
    )
    for node in root.iter("node"):
        if node.get("clickable") == "true" and text_of(node) in {
            "Close",
            "Interested",
            "Not interested",
        }:
            assert intersection(path, bounds(node)) is None


def prompt(root):
    title = root.xpath('.//*[@text="Are you interested in this post?"]')[0]
    return title.getparent().getparent()


@pytest.mark.parametrize(
    "target,defect",
    [
        (target, defect)
        for target in ("Close", "Interested", "Not interested")
        for defect in (
            "missing",
            "duplicate",
            "hidden",
            "disabled",
            "foreign",
            "noninteractive",
            "wrong_role",
        )
    ]
    + [
        ("Close", "misplaced"),
        ("Interested", "overlap"),
        ("Interested", "above"),
        ("title", "hidden"),
        ("title", "foreign"),
        ("container", "foreign"),
        ("container", "wrong_role"),
        ("ancestor", "foreign"),
        ("ancestor", "disabled"),
    ],
)
def test_unverified_prompt_structure_does_not_strip_authored_lookalikes(target, defect):
    def damage(root):
        scope = prompt(root)
        if target == "title":
            node = scope[0]
        elif target == "container":
            node = scope
        elif target == "ancestor":
            node = scope.getparent()
        else:
            node = scope.xpath(
                './/*[@clickable="true" and @content-desc=$label]', label=target
            )[0]
        if defect == "missing":
            node.getparent().remove(node)
        elif defect == "duplicate":
            node.addnext(deepcopy(node))
        elif defect in {"misplaced", "above", "overlap"}:
            rect = {
                "misplaced": "[10,100][80,180]",
                "above": "[55,100][529,200]",
                "overlap": scope.xpath(
                    './/*[@clickable="true" and @content-desc="Not interested"]'
                )[0].get("bounds"),
            }[defect]
            node.set("bounds", rect)
        else:
            attr, value = {
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
                "noninteractive": ("clickable", "false"),
                "wrong_role": ("class", "android.widget.TextView"),
            }[defect]
            node.set(attr, value)

    screen = read_screen(altered_frame("home-wrapped-prompt-1", damage), (1080, 2340))
    expected = (
        "Interested"
        if (target, defect) == ("title", "hidden")
        else "Are you interested in this post?"
    )
    assert expected in screen.posts[0].caption


@pytest.mark.parametrize(
    "caption", ["Interested", "Not interested", "Are you interested in this post?"]
)
def test_authored_prompt_words_outside_native_module_remain_caption(caption):
    def change(root):
        authored = root.xpath('.//*[@text="A simple fixture caption"]')[0]
        for attr in ("text", "content-desc"):
            authored.set(attr, caption)

    screen = read_screen(altered_frame("home-wrapped-prompt-1", change), (1080, 2340))
    assert screen.posts[0].caption == caption


@pytest.mark.parametrize("fragment,shift", [("partial", -333), ("empty", -340)])
def test_partial_wrapped_header_preserves_navigation_identity_before_actions_appear(
    fragment, shift
):
    before = read_screen(xml(f"home-{fragment}-wrapped-prompt-0"), (1080, 2340))
    after = read_screen(xml(f"home-{fragment}-wrapped-prompt-1"), (1080, 2340))
    assert before.posts[-1].navigation_key == after.posts[-1].navigation_key
    assert before.posts[-1].content_key == after.posts[-1].content_key
    assert motion(before, after) == shift


@pytest.mark.parametrize("fragment", ["partial", "empty"])
def test_public_partial_header_crossing_never_invents_a_successor(
    monkeypatch, fragment
):
    replay, browser, source = running(
        monkeypatch, xml(f"home-{fragment}-wrapped-prompt-0")
    )
    taps = list(replay.taps)

    def scroll(points, duration):
        assert_feedback_controls_excluded(replay.dump_hierarchy(), points)
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-{fragment}-wrapped-prompt-1")

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert len(replay.gestures) == 9
    assert replay.taps == taps
    assert not browser.browsing_valid
    post = read_screen(xml(f"home-{fragment}-wrapped-prompt-1"), (1080, 2340)).posts[-1]
    assert post.caption == source.caption
    assert post.caption_complete is False


@pytest.mark.parametrize(
    "target,defect",
    [
        (target, defect)
        for target in ("title", "Close", "container", "ancestor")
        for defect in ("hidden", "disabled", "foreign")
    ]
    + [
        ("Close", "missing"),
        ("Close", "duplicate"),
        ("Close", "noninteractive"),
        ("Close", "wrong_role"),
        ("Close", "misplaced"),
        ("title", "duplicate"),
        ("title", "interactive"),
        ("title", "wrong_role"),
        ("container", "wrong_role"),
        ("container", "extra_child"),
        ("container", "unclipped"),
    ],
)
@pytest.mark.parametrize("fragment", ["partial", "empty"])
def test_partial_header_requires_native_structure_and_bottom_clipping(
    target, defect, fragment
):
    def damage(root):
        scope = prompt(root)
        node = {
            "title": scope[0],
            "Close": scope.xpath('.//*[@content-desc="Close"]')[0],
            "container": scope,
            "ancestor": scope.getparent(),
        }[target]
        if defect == "missing":
            node.getparent().remove(node)
        elif defect == "duplicate":
            node.addnext(deepcopy(node))
        elif defect == "extra_child":
            node.append(deepcopy(scope[1]))
        elif defect == "unclipped":
            for child in scope.iter("node"):
                left, top, right, bottom = bounds(child)
                child.set("bounds", f"[{left},{top - 1}][{right},{bottom - 1}]")
        elif defect == "misplaced":
            node.set("bounds", "[55,2306][143,2340]")
        else:
            attr, value = {
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
                "noninteractive": ("clickable", "false"),
                "interactive": ("clickable", "true"),
                "wrong_role": ("class", "android.widget.TextView"),
            }[defect]
            node.set(attr, value)

    screen = read_screen(
        altered_frame(f"home-{fragment}-wrapped-prompt-1", damage), (1080, 2340)
    )
    assert "Are you interested in this post?" in screen.posts[-1].navigation_key[2]


def test_missing_full_prompt_actions_do_not_become_a_clipped_header():
    def damage(root):
        scope = prompt(root)
        for child in list(scope)[2:]:
            scope.remove(child)

    screen = read_screen(altered_frame("home-wrapped-prompt-1", damage), (1080, 2340))
    assert "Are you interested in this post?" in screen.posts[0].caption


@pytest.mark.parametrize("slot_index", [2, 3])
@pytest.mark.parametrize(
    "defect",
    [
        "label",
        "interactive",
        "role",
        "missing_child",
        "extra_child",
        "overlap",
        "above",
    ],
)
def test_empty_action_slots_require_the_captured_noninteractive_structure(
    slot_index, defect
):
    def damage(root):
        scope = prompt(root)
        slot = scope[slot_index]
        if defect == "missing_child":
            slot.remove(slot[0])
        elif defect == "extra_child":
            slot.append(deepcopy(slot[0]))
        elif defect in {"label", "interactive", "role"}:
            attr, value = {
                "label": ("content-desc", "Authored lookalike"),
                "interactive": ("clickable", "true"),
                "role": ("class", "android.widget.TextView"),
            }[defect]
            slot[0].set(attr, value)
        else:
            rect = (
                scope[5 - slot_index].get("bounds")
                if defect == "overlap"
                else "[55,2182][529,2340]"
            )
            slot.set("bounds", rect)
            slot[0].set("bounds", rect)

    screen = read_screen(
        altered_frame("home-empty-wrapped-prompt-1", damage), (1080, 2340)
    )
    assert "Are you interested in this post?" in screen.posts[-1].navigation_key[2]
