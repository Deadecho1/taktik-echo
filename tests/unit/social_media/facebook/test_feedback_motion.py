"""Scoped native feedback preserves body motion without caption or action credit."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import altered_frame, running

from taktik.core.shared.phone_interaction import InteractionCancelled
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def prompt(root):
    return (
        root.xpath('.//*[@text="Are you interested in this post?"]')[0]
        .getparent()
        .getparent()
    )


def feedback_spans(screen):
    return [
        s
        for m in screen.navigation_modules
        for s in m.spans
        if s.text == "Are you interested in this post?"
    ]


def test_feedback_keeps_motion_when_body_caption_clips_at_status_bar():
    before = read_screen(xml("home-feedback-motion-08"), (1080, 2340))
    after = read_screen(xml("home-feedback-motion-09"), (1080, 2340))
    assert motion(before, after) == -32
    assert feedback_spans(before) and feedback_spans(after)
    assert not any(p.observable for p in after.posts)
    assert not any(
        m.surfaces for m in after.navigation_modules if m.key[0] == "post_body"
    )


def test_public_advance_retains_captured_feedback_boundary_without_input(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-feedback-motion-00"))
    frames = iter(range(1, 10))
    taps = list(replay.taps)

    def scroll(points, duration):
        number = next(frames, None)
        if number is None:
            raise InteractionCancelled(
                "Captured feedback continuation ends before successor"
            )
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-feedback-motion-{number:02}")

    replay.swipe_points = scroll
    with pytest.raises(InteractionCancelled, match="feedback continuation ends"):
        browser.advance()
    assert len(replay.gestures) == 9
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect",
    [
        "title_missing",
        "title_hidden",
        "title_disabled",
        "title_foreign",
        "covered",
        "title_interactive",
        "scope_interactive",
        "row_interactive",
        "close_label",
        "close_not_clickable",
        "actions_reordered",
        "button_disabled",
        "button_foreign",
        "button_extra",
        "label_interactive",
        "label_mismatch",
        "scope_geometry",
        "action_geometry",
        "title_geometry",
        "duplicate_prompt",
        "caption_changed",
    ],
)
def test_unrecognized_feedback_cannot_rescue_clipped_body_motion(defect):
    def damage(root):
        scope = prompt(root)
        title, close, actions = scope
        label = title[0]
        if defect == "title_missing":
            title.remove(label)
        elif defect in {
            "title_hidden",
            "title_disabled",
            "title_foreign",
            "title_interactive",
        }:
            attr, value = {
                "title_hidden": ("visible-to-user", "false"),
                "title_disabled": ("enabled", "false"),
                "title_foreign": ("package", "com.example.foreign"),
                "title_interactive": ("clickable", "true"),
            }[defect]
            label.set(attr, value)
        elif defect == "covered":
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{
                    "class": "android.widget.FrameLayout",
                    "bounds": label.get("bounds"),
                    "text": "Synthetic notification",
                },
            )
        elif defect == "scope_interactive":
            scope.set("clickable", "true")
        elif defect == "row_interactive":
            row = scope
            while (
                row.getparent().get("class")
                != "androidx.recyclerview.widget.RecyclerView"
            ):
                row = row.getparent()
            row.set("clickable", "true")
        elif defect == "close_label":
            close.set("content-desc", "Unrelated control")
        elif defect == "close_not_clickable":
            close.set("clickable", "false")
        elif defect == "actions_reordered":
            actions.insert(0, actions[1])
        elif defect == "button_disabled":
            actions[0].set("enabled", "false")
        elif defect == "button_foreign":
            actions[0].set("package", "com.example.foreign")
        elif defect == "button_extra":
            actions.append(deepcopy(close))
        elif defect == "label_interactive":
            actions[0][0].set("clickable", "true")
        elif defect == "label_mismatch":
            actions[0][0].set("text", "Different state")
            actions[0][0].set("content-desc", "Different state")
        elif defect == "scope_geometry":
            scope.set("bounds", label.get("bounds"))
        elif defect == "action_geometry":
            actions[0].set("bounds", close.get("bounds"))
        elif defect == "title_geometry":
            title.set("bounds", close.get("bounds"))
            label.set("bounds", close.get("bounds"))
        elif defect == "duplicate_prompt":
            scope.addnext(deepcopy(scope))
        else:
            caption = root.xpath('.//*[starts-with(@text,"A native fixture caption")]')[
                0
            ]
            for attr in ("text", "content-desc"):
                caption.set(
                    attr,
                    "A different source caption that cannot retain the previous body identity",
                )

    before = read_screen(xml("home-feedback-motion-08"), (1080, 2340))
    after = read_screen(altered_frame("home-feedback-motion-09", damage), (1080, 2340))
    assert motion(before, after) is None
    if defect != "caption_changed":
        assert not feedback_spans(after)


def test_feedback_stays_out_of_authored_caption_and_action_surfaces():
    screen = read_screen(xml("home-feedback-motion-00"), (1080, 2340))
    post = next(p for p in screen.posts if p.observable)
    assert "interested" not in post.caption
    assert "Are you" not in post.caption
    assert all(
        not m.surfaces for m in screen.navigation_modules if m.key[0] == "post_body"
    )


def test_stationary_feedback_cannot_prove_moving_body():
    before = read_screen(xml("home-feedback-motion-08"), (1080, 2340))
    old = etree.fromstring(xml("home-feedback-motion-08").encode())

    def stationary(root):
        scope = prompt(root)
        scope.getparent().replace(scope, deepcopy(prompt(old)))

    after = read_screen(
        altered_frame("home-feedback-motion-09", stationary), (1080, 2340)
    )
    assert motion(before, after) is None


def test_feedback_reposition_inside_stationary_body_is_not_feed_motion():
    before = read_screen(xml("home-feedback-motion-08"), (1080, 2340))
    moved = etree.fromstring(xml("home-feedback-motion-09").encode())

    def reposition(root):
        scope = prompt(root)
        scope.getparent().replace(scope, deepcopy(prompt(moved)))

    after = read_screen(
        altered_frame("home-feedback-motion-08", reposition), (1080, 2340)
    )
    assert motion(before, after) is None
