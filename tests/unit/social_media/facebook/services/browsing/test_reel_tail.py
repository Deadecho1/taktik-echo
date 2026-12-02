"""Native Reel playback and footer landmarks bridge disappearing Home captions."""

from copy import deepcopy
from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import altered_frame, running

from taktik.core.shared.phone_interaction import InteractionCancelled
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing.navigation import (
    motion,
    retain_module_owners,
    scroll_region,
)
from taktik.core.social_media.facebook.ui.screen import read_screen


def screen(index):
    return read_screen(xml(f"home-reel-tail-{index:02}"), (1080, 2340))


@pytest.mark.parametrize("index,shift", [(8, -49), (9, -53), (10, -53)])
def test_native_tail_bridges_caption_clipping_and_removal(index, shift):
    before, after = screen(index), screen(index + 1)
    assert before.posts == after.posts == ()
    assert motion(before, after) == shift


def test_public_advance_retains_native_tail_until_evidence_ends(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-reel-tail-00"))
    taps = list(replay.taps)
    frames = iter(range(1, 17))

    def scroll(points, duration):
        number = next(frames, None)
        if number is None:
            raise InteractionCancelled("native tail evidence ends before successor")
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-reel-tail-{number:02}")

    replay.swipe_points = scroll
    try:
        with pytest.raises(InteractionCancelled, match="tail evidence ends"):
            browser.advance()
        assert len(replay.gestures) == 16
        assert replay.taps == taps
        assert not browser.browsing_valid
    finally:
        replay.phone.close().require()


def tail(screen):
    return [m for m in screen.navigation_modules if m.key[0] == "reel_tail"]


def native_tail(root):
    share = root.xpath(
        './/*[@content-desc="Share button. Double tap to share the post."]'
    )[0]
    row = next(
        parent
        for parent in share.iterancestors()
        if parent.getparent().get("class")
        == "androidx.recyclerview.widget.RecyclerView"
    )
    media = row.xpath('.//*[@content-desc="Reel"]')[0]
    sound = row.xpath('.//*[@content-desc="Unmute sound"]')[0]
    return row, media, sound, share.getparent()


@pytest.mark.parametrize(
    "defect",
    [
        "missing_media",
        "duplicate_media",
        "missing_sound",
        "duplicate_sound",
        "hidden_sound",
        "disabled_sound",
        "foreign_sound",
        "sound_not_button",
        "sound_not_clickable",
        "sound_covered",
        "sound_reflow",
        "sound_outside_media",
        "missing_geometry",
        "malformed_geometry",
        "media_hidden",
        "media_foreign",
        "media_wrong_class",
        "missing_share",
        "duplicate_share",
        "changed_reaction",
        "changed_comment",
        "changed_count",
        "count_mismatch",
        "count_missing",
        "count_interactive",
        "count_extra_child",
        "footer_reordered",
        "footer_extra",
        "footer_overlap",
        "footer_reflow",
        "footer_hidden",
        "footer_disabled",
        "footer_foreign",
        "footer_covered",
        "footer_wrong_class",
        "wrapper_interactive",
        "wrapper_geometry",
        "wrapper_extra_child",
        "row_interactive",
        "row_hidden",
        "row_foreign",
        "row_ambiguous",
        "surface_detached",
        "surface_gap",
        "unrecognized_caption",
        "extra_content",
        "duplicate_row",
    ],
)
def test_invalid_tail_cannot_bridge_absent_caption(defect):
    def damage(root):
        row, media, sound, footer = native_tail(root)
        wrapper = footer.getparent()
        content = wrapper.getparent().getparent()
        if defect.startswith("missing_") and defect != "missing_geometry":
            target = {
                "missing_media": media,
                "missing_sound": sound,
                "missing_share": footer[2],
            }[defect]
            target.getparent().remove(target)
        elif defect.startswith("duplicate_"):
            target = {
                "duplicate_media": media,
                "duplicate_sound": sound,
                "duplicate_share": footer[2],
                "duplicate_row": row,
            }[defect]
            target.addnext(deepcopy(target))
        elif defect in {
            "hidden_sound",
            "disabled_sound",
            "foreign_sound",
            "sound_not_button",
            "sound_not_clickable",
            "missing_geometry",
            "malformed_geometry",
        }:
            key, value = {
                "hidden_sound": ("visible-to-user", "false"),
                "disabled_sound": ("enabled", "false"),
                "foreign_sound": ("package", "com.example.foreign"),
                "sound_not_button": ("class", "android.view.ViewGroup"),
                "sound_not_clickable": ("clickable", "false"),
                "missing_geometry": ("bounds", ""),
                "malformed_geometry": ("bounds", "invalid"),
            }[defect]
            sound.set(key, value)
        elif defect in {"sound_covered", "footer_covered"}:
            target = sound if defect == "sound_covered" else footer
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{
                    "class": "android.widget.FrameLayout",
                    "bounds": target.get("bounds"),
                    "text": "Synthetic notification",
                },
            )
        elif defect in {"sound_reflow", "sound_outside_media"}:
            sound.set(
                "bounds",
                "[959,1356][1080,1467]"
                if defect == "sound_reflow"
                else "[959,1501][1080,1600]",
            )
        elif defect in {"media_hidden", "media_foreign", "media_wrong_class"}:
            key, value = {
                "media_hidden": ("visible-to-user", "false"),
                "media_foreign": ("package", "com.example.foreign"),
                "media_wrong_class": ("class", "android.widget.ImageView"),
            }[defect]
            media.set(key, value)
        elif defect in {"changed_reaction", "changed_comment"}:
            footer[0 if defect == "changed_reaction" else 1].set(
                "content-desc",
                "Love" if defect == "changed_reaction" else "Comment, 2 comments",
            )
        elif defect in {"changed_count", "count_mismatch"}:
            count = footer[0 if defect == "changed_count" else 1][0]
            count.set("text", "99")
            count.set("content-desc", "99")
        elif defect == "count_missing":
            footer[0].remove(footer[0][0])
        elif defect == "count_interactive":
            footer[0][0].set("clickable", "true")
        elif defect == "count_extra_child":
            footer[0][0].append(deepcopy(footer[1][0]))
        elif defect == "footer_reordered":
            footer.insert(0, footer[2])
        elif defect == "footer_extra":
            footer.append(deepcopy(footer[3]))
        elif defect in {"footer_overlap", "footer_reflow"}:
            footer[1].set(
                "bounds",
                footer[0].get("bounds")
                if defect == "footer_overlap"
                else "[209,1511][378,1622]",
            )
        elif defect in {
            "footer_hidden",
            "footer_disabled",
            "footer_foreign",
            "footer_wrong_class",
        }:
            key, value = {
                "footer_hidden": ("visible-to-user", "false"),
                "footer_disabled": ("enabled", "false"),
                "footer_foreign": ("package", "com.example.foreign"),
                "footer_wrong_class": ("class", "android.view.View"),
            }[defect]
            footer.set(key, value)
        elif defect == "wrapper_interactive":
            wrapper.set("clickable", "false")
        elif defect == "wrapper_geometry":
            wrapper.set("bounds", row.get("bounds"))
        elif defect == "wrapper_extra_child":
            wrapper.append(deepcopy(footer))
        elif defect in {"row_interactive", "row_hidden", "row_foreign"}:
            key, value = {
                "row_interactive": ("clickable", "true"),
                "row_hidden": ("visible-to-user", "false"),
                "row_foreign": ("package", "com.example.foreign"),
            }[defect]
            row.set(key, value)
        elif defect == "row_ambiguous":
            row.append(deepcopy(row[0]))
        elif defect == "surface_detached":
            content.insert(0, content[-2])
        elif defect == "surface_gap":
            media.set("bounds", "[0,150][1080,1490]")
        elif defect == "unrecognized_caption":
            content[0].set("text", "A new unidentified source")
        elif defect == "extra_content":
            content.append(deepcopy(content[0]))
        else:
            raise AssertionError(defect)

    after = read_screen(altered_frame("home-reel-tail-10", damage), (1080, 2340))
    assert motion(screen(9), after) is None


def test_tail_does_not_replace_caption_or_known_author_continuity():
    before, after = screen(8), screen(9)
    module = tail(after)[0]
    changed = replace(module, owner=("A different source caption", ()))
    after = replace(after, navigation_modules=(changed,))
    assert motion(before, after) is None


def test_tail_retains_known_owner_after_header_and_caption_loss():
    previous = screen(2)
    original = tail(previous)[0].owner
    assert original and original[1]
    for index in range(3, 11):
        previous = retain_module_owners(previous, screen(index))
        assert tail(previous)[0].owner == original


def test_tail_supplies_no_post_media_or_input_surface():
    current = screen(10)
    assert current.posts == ()
    assert tail(current)[0].surfaces == ()
    _, exclusions = scroll_region(current)
    _, sound, _ = tail(current)[0].spans
    assert sound.bounds in exclusions
    assert not any(module.text_anchors for module in tail(current))


def test_still_tail_is_not_movement():
    current = screen(10)
    assert motion(current, current) is None


def test_media_resize_cannot_turn_its_moving_footer_into_scroll_evidence():
    before, after = screen(9), screen(10)
    module = tail(after)[0]
    media, *rest = module.spans
    l, t, r, b = media.bounds
    module = replace(module, spans=(replace(media, bounds=(l, t + 20, r, b)), *rest))
    after = replace(after, navigation_modules=(module,))
    assert motion(before, after) is None


def test_clipped_media_resize_with_stationary_promotion_is_not_scroll():
    root = etree.fromstring(xml("home-reel-tail-11").encode())
    before = read_screen(etree.tostring(root), (1080, 2340))
    row, *_ = native_tail(root)
    for node in row.iter("node"):
        l, t, r, b = bounds(node)
        node.set("bounds", f"[{l},{t if t == 136 else t - 30}][{r},{b - 30}]")
    after = read_screen(etree.tostring(root), (1080, 2340))
    assert tail(after)
    assert [m for m in before.navigation_modules if m.key[0] == "facebook_plus"] == [
        m for m in after.navigation_modules if m.key[0] == "facebook_plus"
    ]
    assert motion(before, after) is None


def test_already_clipped_tail_needs_separate_native_movement_evidence():
    before, after = screen(11), screen(12)
    assert motion(before, after) == -31
    before = replace(before, navigation_modules=tuple(tail(before)))
    after = replace(after, navigation_modules=tuple(tail(after)))
    assert motion(before, after) is None


def test_first_media_edge_crossing_needs_independent_promotion_movement():
    before, after = screen(10), screen(11)
    assert motion(before, after) == -53
    before = replace(before, navigation_modules=tuple(tail(before)))
    after = replace(after, navigation_modules=tuple(tail(after)))
    assert motion(before, after) is None


def test_first_edge_media_reflow_with_stationary_following_row_is_not_scroll():
    root = etree.fromstring(xml("home-reel-tail-10").encode())
    before = read_screen(etree.tostring(root), (1080, 2340))
    row, *_ = native_tail(root)
    for node in list(row.iter("node")):
        l, t, r, b = bounds(node)
        if b <= 150:
            node.getparent().remove(node)
        else:
            node.set("bounds", f"[{l},{136 if t <= 150 else t - 53}][{r},{b - 53}]")
    after = read_screen(etree.tostring(root), (1080, 2340))
    assert tail(after)
    assert motion(before, after) is None


def test_partially_visible_plus_title_binds_native_header_without_read_credit():
    before, after = screen(10), screen(11)
    old = [m for m in before.navigation_modules if m.key[0] == "facebook_plus"]
    new = [m for m in after.navigation_modules if m.key[0] == "facebook_plus"]
    assert len(old) == len(new) == 1
    assert old[0].key == new[0].key
    assert not old[0].spans[0].visible
    assert new[0].spans[0].visible
    assert old[0].surfaces == new[0].surfaces == ()
    assert before.posts == after.posts == ()
    assert (
        motion(
            replace(before, navigation_modules=tuple(old)),
            replace(after, navigation_modules=tuple(new)),
        )
        == -53
    )


@pytest.mark.parametrize(
    "defect",
    [
        "missing",
        "extra",
        "hidden",
        "horizontal",
        "footer_only",
        "sound_only",
        "viewport",
        "overlays",
        "size",
        "off_edge",
        "changed_owner",
        "duplicate",
    ],
)
def test_tail_motion_requires_complete_consistent_landmarks(defect):
    before, after = screen(10), screen(11)
    previous, current = tail(before)[0], tail(after)[0]
    media, sound, footer = current.spans
    if defect == "missing":
        current = replace(current, spans=(sound, footer))
    elif defect == "extra":
        current = replace(current, spans=(*current.spans, footer))
    elif defect == "hidden":
        current = replace(current, spans=(replace(media, visible=False), sound, footer))
    elif defect == "horizontal":
        l, t, r, b = media.bounds
        current = replace(
            current, spans=(replace(media, bounds=(l + 1, t, r, b)), sound, footer)
        )
    elif defect == "footer_only":
        current = replace(current, spans=(*previous.spans[:2], footer))
    elif defect == "sound_only":
        current = replace(current, spans=(previous.spans[0], sound, previous.spans[2]))
    elif defect == "viewport":
        after = replace(after, viewport=(0, 0, 1080, 2273))
    elif defect == "overlays":
        after = replace(after, overlays=((0, 0, 1080, 135),))
    elif defect == "size":
        after = replace(after, size=(1080, 2341))
    elif defect == "off_edge":
        l, t, r, b = media.bounds
        current = replace(
            current, spans=(replace(media, bounds=(l, t + 1, r, b)), sound, footer)
        )
    elif defect == "changed_owner":
        previous = replace(previous, owner=("Same caption", ("Fixture Author",)))
        current = replace(current, owner=("Same caption", ("Another Author",)))
    before = replace(before, navigation_modules=(previous,))
    after = replace(
        after,
        navigation_modules=(current, current) if defect == "duplicate" else (current,),
    )
    assert motion(before, after) is None


@pytest.mark.parametrize(
    "defect",
    [
        "missing",
        "hidden",
        "disabled",
        "foreign",
        "duplicate",
        "class",
        "label",
        "ancestor_hidden",
        "ancestor_foreign",
        "covered",
        "below",
        "side",
        "top",
        "missing_bounds",
        "header_hidden",
        "header_displaced",
    ],
)
def test_partial_promotion_requires_native_visible_identification_and_header(defect):
    def damage(root):
        title = root.xpath('.//*[@text="Fixture Account, upgrade to Facebook Plus"]')[0]
        if defect == "missing":
            title.getparent().remove(title)
        elif defect == "duplicate":
            title.addnext(deepcopy(title))
        elif defect in {
            "hidden",
            "disabled",
            "foreign",
            "class",
            "below",
            "side",
            "top",
            "missing_bounds",
        }:
            key, value = {
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
                "class": ("class", "android.widget.Button"),
                "below": ("bounds", "[225,2274][854,2329]"),
                "side": ("bounds", "[-1,2241][854,2296]"),
                "top": ("bounds", "[225,-1][854,2296]"),
                "missing_bounds": ("bounds", ""),
            }[defect]
            title.set(key, value)
        elif defect == "label":
            for attr in ("text", "content-desc"):
                title.set(attr, "Another account, upgrade to Facebook Plus")
        elif defect.startswith("ancestor"):
            title.getparent().set(
                "visible-to-user" if defect.endswith("hidden") else "package",
                "false" if defect.endswith("hidden") else "com.example.foreign",
            )
        elif defect == "covered":
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{
                    "class": "android.widget.FrameLayout",
                    "bounds": "[225,2241][854,2274]",
                    "text": "Synthetic notification",
                },
            )
        else:
            option = root.xpath('.//*[@content-desc="See more options for this post"]')[
                0
            ]
            if defect == "header_hidden":
                option.set("visible-to-user", "false")
            else:
                option.set("bounds", "[852,1638][962,1738]")

    before = read_screen(altered_frame("home-reel-tail-10", damage), (1080, 2340))
    assert motion(before, screen(11)) is None
