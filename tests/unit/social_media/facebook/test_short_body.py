"""Short native captions require independent media movement after header loss."""

from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def frames():
    return [read_screen(xml(f"home-short-body-{i}"), (1080, 2340)) for i in (0, 1)]


def test_short_caption_and_native_photo_prove_captured_header_loss():
    before, after = frames()
    assert motion(before, after) == -53
    assert after.posts == ()
    assert len(after.navigation_modules) == 1


def test_public_advance_retains_short_body_until_next_captured_boundary(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-short-body-0"))

    def scroll(points, duration):
        if replay.gestures:
            raise KeyboardInterrupt("end of captured evidence")
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml("home-short-body-1")

    replay.swipe_points = scroll
    with pytest.raises(KeyboardInterrupt, match="end of captured evidence"):
        browser.advance()
    assert len(replay.gestures) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize("hidden", ["caption", "photo"])
def test_short_body_needs_two_visible_anchors(hidden):
    before, after = frames()
    assert before.navigation_modules and after.navigation_modules
    module = after.navigation_modules[0]
    spans = tuple(
        replace(span, visible=False)
        if (span.text == "Photo") == (hidden == "photo")
        else span
        for span in module.spans
    )
    after = replace(after, navigation_modules=(replace(module, spans=spans),))
    assert motion(before, after) is None


@pytest.mark.parametrize(
    "defect", ["duplicate", "changed_caption", "changed_owner", "inconsistent_shift"]
)
def test_short_body_refuses_ambiguous_or_conflicting_navigation(defect):
    before, after = frames()
    assert after.navigation_modules
    module = after.navigation_modules[0]
    if defect == "duplicate":
        modules = (module, module)
    elif defect == "changed_caption":
        modules = (replace(module, key=("post_body", "different", "Photo")),)
    elif defect == "changed_owner":
        modules = (
            replace(module, owner=("Other Author", ("3d•Shared with: Public",))),
        )
    else:
        caption, photo = module.spans
        left, top, right, bottom = photo.bounds
        photo = replace(photo, bounds=(left, top - 20, right, bottom - 20))
        modules = (replace(module, spans=(caption, photo)),)
    assert motion(before, replace(after, navigation_modules=modules)) is None


def obscured_short_caption_movement():
    root = etree.fromstring(xml("home-short-body-0").encode())
    photo = root.xpath('.//*[@content-desc="Photo"]')[0]
    card = photo.getparent().getparent()
    for part in list(card)[1:3]:
        for node in part.iter("node"):
            left, top, right, bottom = bounds(node)
            node.set("bounds", f"[{left},{top - 20}][{right},{bottom - 20}]")
    for rect in ("[165,136][814,191]", "[100,500][200,600]"):
        etree.SubElement(
            root,
            "node",
            package="com.android.systemui",
            **{"class": "android.widget.FrameLayout", "bounds": rect},
        )
    return etree.tostring(root, encoding="unicode")


def test_reader_does_not_count_post_and_module_caption_as_two_anchors():
    before = read_screen(xml("home-short-body-0"), (1080, 2340))
    after = read_screen(obscured_short_caption_movement(), (1080, 2340))
    assert after.posts and after.navigation_modules
    assert motion(before, after) is None


def test_public_advance_refuses_duplicated_single_caption_evidence(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-short-body-0"))

    def scroll(points, duration):
        if replay.gestures:
            raise AssertionError("A second drag trusted duplicated caption evidence")
        replay.gestures.append(points)
        replay.screens["captured-home"] = obscured_short_caption_movement()

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="context was lost"):
        browser.advance()
    assert len(replay.gestures) == 1
    assert not browser.browsing_valid


def test_coincident_label_aliases_cannot_supply_two_physical_anchors():
    before, after = frames()

    def aliases(screen):
        module = screen.navigation_modules[0]
        caption = module.spans[0]
        return replace(
            screen,
            posts=(),
            navigation_modules=(
                replace(module, spans=(caption, replace(caption, text="alias"))),
            ),
        )

    assert motion(aliases(before), aliases(after)) is None
