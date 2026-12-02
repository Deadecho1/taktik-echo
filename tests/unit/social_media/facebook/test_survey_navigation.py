"""Survey motion requires independent native Reel landmarks and grants no post."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionCancelled
from taktik.core.shared.ui.geometry import text_of
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import (
    motion,
    scroll_region,
)
from taktik.core.social_media.facebook.ui.screen import read_screen

TITLE = "How much does the post above match your interests?"


def captured(index):
    return xml(f"home-survey-navigation-{index:05d}")


def screen(index):
    return read_screen(captured(index), (1080, 2340))


def survey(root):
    title = next(n for n in root.iter("node") if text_of(n) == TITLE and len(n) == 1)
    return title.getparent()


@pytest.mark.parametrize(
    "index, shift",
    [
        (105, -31),
        (109, -52),
        (113, -53),
        (117, -48),
        (121, -34),
        (125, -52),
        (129, -18),
        (133, -17),
    ],
)
def test_survey_requires_rigid_independent_reel_motion(index, shift):
    before, after = screen(index), screen(index + 4)
    assert motion(before, after) == shift
    modules = [m for m in after.navigation_modules if m.key[0] == "survey_tail"]
    assert len(modules) == 1
    assert not modules[0].surfaces and not modules[0].text_anchors
    assert not any(p.observable for p in after.posts)
    assert all(TITLE not in (p.caption or "") for p in after.posts)


def test_public_survey_continues_only_through_captured_boundary(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["home"] = captured(69)
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    assert browser.observe().author_display_name == "Survey Fixture Author"
    initial = len(replay.gestures)
    taps = list(replay.taps)
    frames = iter(range(77, 138, 4))
    last = 69
    original = replay.phone.gesture

    def dispatch(intent, direction, region, **kwargs):
        fresh = read_screen(replay.dump_hierarchy(), (1080, 2340))
        expected, exclusions = scroll_region(fresh)
        assert tuple(region) == expected
        assert tuple(kwargs["exclude"]) == exclusions
        if last >= 85:
            assert kwargs["distance"] <= 75
        return original(intent, direction, region, **kwargs)

    def scroll(points, duration):
        nonlocal last
        current = next(frames, None)
        if current is None:
            raise InteractionCancelled("Captured survey ends before successor")
        replay.gestures.append(points)
        last = current
        replay.screens["home"] = captured(current)

    replay.phone.gesture = dispatch
    replay.swipe_points = scroll
    with pytest.raises(InteractionCancelled, match="ends before successor"):
        browser.advance()
    assert last == 137
    assert len(replay.gestures) - initial == 16
    assert replay.taps == taps
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect",
    [
        "title_hidden",
        "title_disabled",
        "title_foreign",
        "title_interactive",
        "description_changed",
        "scope_interactive",
        "body_gap",
        "button_order",
        "button_missing",
        "button_disabled",
        "button_foreign",
        "button_not_clickable",
        "button_extra",
        "button_long_click",
        "child_mismatch",
        "child_interactive",
        "duplicate_scope",
        "playback_missing",
        "playback_disabled",
        "playback_foreign",
        "playback_order",
        "button_invalid_bounds",
        "footer_count_changed",
        "footer_count_invalid",
        "media_hidden",
        "media_wrong_role",
        "covered_title",
        "caption_changed",
    ],
)
def test_incomplete_or_conflicting_survey_cannot_rescue_motion(defect):
    root = etree.fromstring(captured(109).encode())
    scope = survey(root)
    title, description, *buttons = scope
    playback = next(n for n in root.iter("node") if text_of(n) == "Watch again")
    media = next(n for n in root.iter("node") if text_of(n) == "Reel")
    if defect.startswith("title_"):
        attr, value = {
            "title_hidden": ("visible-to-user", "false"),
            "title_disabled": ("enabled", "false"),
            "title_foreign": ("package", "foreign"),
            "title_interactive": ("clickable", "true"),
        }[defect]
        title[0].set(attr, value)
    elif defect == "description_changed":
        description[0].set("text", "Different description")
    elif defect == "scope_interactive":
        scope.set("clickable", "true")
    elif defect == "body_gap":
        scope.set("bounds", "[0,1660][1080,2340]")
    elif defect == "button_order":
        scope.insert(2, buttons[1])
    elif defect == "button_missing":
        scope.remove(buttons[-1])
    elif defect == "button_extra":
        scope.append(deepcopy(buttons[-1]))
    elif defect == "button_invalid_bounds":
        buttons[0].set("bounds", "invalid")
    elif defect.startswith("button_"):
        attr, value = {
            "button_disabled": ("enabled", "false"),
            "button_foreign": ("package", "foreign"),
            "button_not_clickable": ("clickable", "false"),
            "button_long_click": ("long-clickable", "true"),
        }[defect]
        buttons[0].set(attr, value)
    elif defect == "child_mismatch":
        buttons[0][0].set("text", "Different answer")
    elif defect == "child_interactive":
        buttons[0][0].set("clickable", "true")
    elif defect == "duplicate_scope":
        scope.addnext(deepcopy(scope))
    elif defect == "playback_missing":
        playback.set("text", "Unknown playback")
        playback.set("content-desc", "Unknown playback")
    elif defect in {"playback_disabled", "playback_foreign"}:
        playback.getparent().set(
            "enabled" if defect.endswith("disabled") else "package",
            "false" if defect.endswith("disabled") else "foreign",
        )
    elif defect == "playback_order":
        group = playback.getparent().getparent()
        group.insert(0, group[1])
    elif defect.startswith("footer_count"):
        count = next(n for n in root.iter("node") if text_of(n) == "6.8K")
        count.set("text", "6.9K" if defect.endswith("changed") else "many")
        count.set("content-desc", count.get("text"))
    elif defect == "media_hidden":
        media.set("visible-to-user", "false")
    elif defect == "media_wrong_role":
        media.set("class", "android.view.ViewGroup")
    elif defect == "covered_title":
        etree.SubElement(
            root,
            "node",
            package="com.android.systemui",
            **{
                "class": "android.widget.FrameLayout",
                "bounds": title.get("bounds"),
                "text": "Notification",
            },
        )
    else:
        for node in root.iter("node"):
            for attr in ("text", "content-desc"):
                if "fixture short text" in node.get(attr, ""):
                    node.set(attr, "Different source caption")
    after = read_screen(etree.tostring(root, encoding="unicode"), (1080, 2340))
    assert motion(screen(105), after) is None


@pytest.mark.parametrize("stationary", ["survey", "playback"])
def test_survey_reflow_or_media_resize_is_not_feed_motion(stationary):
    old = etree.fromstring(captured(105).encode())
    root = etree.fromstring(captured(109).encode())
    if stationary == "survey":
        before, after = survey(old)[0], survey(root)[0]
    else:
        before = (
            next(n for n in old.iter("node") if text_of(n) == "Watch again")
            .getparent()
            .getparent()
        )
        after = (
            next(n for n in root.iter("node") if text_of(n) == "Watch again")
            .getparent()
            .getparent()
        )
    after.getparent().replace(after, deepcopy(before))
    changed = read_screen(etree.tostring(root, encoding="unicode"), (1080, 2340))
    assert motion(screen(105), changed) is None


def test_survey_keeps_every_answer_excluded_and_footer_opt_in():
    from taktik.core.shared.ui.geometry import bounds, intersection
    from taktik.core.social_media.facebook.ui.reel_tail import reel_footer_signature

    current = screen(137)
    root = etree.fromstring(captured(137).encode())
    _, exclusions = scroll_region(current)
    for button in list(survey(root))[2:]:
        assert any(
            intersection(bounds(button), exclusion) == bounds(button)
            for exclusion in exclusions
        )
    share = next(
        n
        for n in root.iter("node")
        if text_of(n) == "Share button. Double tap to share the post."
    )
    footer = share.getparent()
    assert reel_footer_signature(footer) is None
    assert reel_footer_signature(footer, compact_reactions=True) is not None
