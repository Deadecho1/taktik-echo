"""Native panoramic-photo containers are content, with unverified capture support."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import scroll_region
from taktik.core.social_media.facebook.ui.screen import read_screen


def test_reels_to_home_returns_through_captured_photo_sphere(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    browser.start(ACCOUNT, "reels")
    replay.transitions["reels", "Home, tab 1 of 6"] = "home-before-photo-sphere"
    original = replay.swipe_points

    def scroll(points, duration):
        if replay.screen == "own-settings":
            return original(points, duration)
        replay.gestures.append(points)
        replay.screen = (
            "home-photo-sphere"
            if replay.screen == "home-before-photo-sphere"
            else "home"
        )

    replay.swipe_points = scroll
    browser.transition("home")
    assert browser.observe().workflow == "home"
    assert browser.browsing_valid


@pytest.mark.parametrize(
    "fixture,kind",
    [
        ("home-photo-sphere", "feed"),
        ("home-compass-1", "feed"),
        ("home-photo-sphere-inset", "home"),
        ("home-panorama-render-1", "feed"),
    ],
)
def test_photo_sphere_is_not_a_feed_drag_surface_or_capturable_image(fixture, kind):
    screen = read_screen(xml(fixture), (1080, 2340))
    assert screen.kind == kind
    post = screen.posts[-1]
    assert post.author_display_name in {"Science Author", "Fixture Space Author"}
    assert len(post.media) == 1
    assert post.media[0].kind == "image"
    assert post.media[0].description == "360 photo"
    assert post.media[0].visible is False
    _, excluded = scroll_region(screen)
    assert screen.control("360 photo").bounds in excluded


def test_loaded_panorama_heading_retains_native_source_movement():
    from taktik.core.social_media.facebook.services.browsing.navigation import motion

    before = read_screen(xml("home-compass-0"), (1080, 2340))
    after = read_screen(xml("home-compass-1"), (1080, 2340))
    assert before.posts[-1].navigation_key == after.posts[-1].navigation_key
    assert motion(before, after) == -327


def test_panorama_render_layer_preserves_native_movement():
    from taktik.core.social_media.facebook.services.browsing.navigation import motion

    before = read_screen(xml("home-panorama-render-0"), (1080, 2340))
    after = read_screen(xml("home-panorama-render-1"), (1080, 2340))
    assert before.posts[-1].navigation_key == after.posts[-1].navigation_key
    assert motion(before, after) == -350


def test_headerless_panorama_keeps_exclusion_while_tray_proves_motion():
    from taktik.core.social_media.facebook.services.browsing.navigation import motion

    before = read_screen(xml("home-panorama-headerless-8"), (1080, 2340))
    after = read_screen(xml("home-panorama-headerless-9"), (1080, 2340))
    assert after.kind == "feed"
    assert not after.posts
    assert motion(before, after) is not None
    _, excluded = scroll_region(after)
    assert after.control("360 photo").bounds in excluded


@pytest.mark.parametrize("change", ["missing", "foreign", "duplicate", "above_media"])
def test_headerless_panorama_requires_unique_owned_footer(change):
    root = etree.fromstring(xml("home-panorama-headerless-9").encode())
    share = root.xpath(
        './/*[@content-desc="Share button. Double tap to share the post."]'
    )[0]
    if change == "missing":
        share.getparent().remove(share)
    elif change == "foreign":
        share.set("package", "foreign.overlay")
    elif change == "duplicate":
        from copy import deepcopy

        share.addnext(deepcopy(share))
    else:
        share.set("bounds", "[411,150][620,200]")
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


@pytest.mark.parametrize(
    "attribute,value",
    [
        ("package", "foreign.overlay"),
        ("class", "android.view.View"),
        ("clickable", "false"),
        ("enabled", "false"),
        ("visible-to-user", "false"),
    ],
)
def test_rejected_panorama_header_cannot_use_footer_fallback(attribute, value):
    root = etree.fromstring(xml("home-panorama-headerless-0").encode())
    menu = root.xpath('.//*[starts-with(@content-desc,"More options for ")]')[0]
    menu.set(attribute, value)
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


def test_public_panorama_navigation_retains_context_across_header_loss(monkeypatch):
    from unit.social_media.facebook.test_home_modules import running

    replay, browser, _ = running(monkeypatch, xml("home-panorama-headerless-0"))
    frames = iter(range(1, 10))

    def scroll(points, duration):
        index = next(frames, None)
        if index is None:
            raise KeyboardInterrupt("end of captured sequence")
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-panorama-headerless-{index}")

    replay.swipe_points = scroll
    with pytest.raises(KeyboardInterrupt, match="end of captured sequence"):
        browser.advance()
    assert len(replay.gestures) == 9


def test_public_navigation_accepts_loaded_heading_before_next_drag(monkeypatch):
    from unit.social_media.facebook.test_home_modules import running

    replay, browser, _ = running(monkeypatch, xml("home-compass-0"))
    gestures = []

    def scroll(points, duration):
        gestures.append(points)
        if len(gestures) == 2:
            raise KeyboardInterrupt("end of captured sequence")
        replay.screens["captured-home"] = xml("home-compass-1")

    replay.swipe_points = scroll
    browser.advance()
    assert browser.observe().author_display_name == "Fixture Space Author"
    with pytest.raises(KeyboardInterrupt, match="end of captured sequence"):
        browser.advance()
    assert len(gestures) == 2


@pytest.mark.parametrize(
    "change", ["wrong_label", "extra_child", "foreign", "wrong_bounds", "wrong_owner"]
)
def test_unrecognized_panorama_heading_stays_unsupported(change):
    root = etree.fromstring(xml("home-compass-1").encode())
    label = root.xpath('.//*[@content-desc="Heading indicator button"]')[0]
    frame = label.getparent()
    if change == "wrong_label":
        label.set("content-desc", "Unrecognized action")
    elif change == "extra_child":
        etree.SubElement(frame, "node", text="Unrecognized layer")
    elif change == "foreign":
        label.set("package", "foreign.overlay")
    elif change == "wrong_bounds":
        label.set("bounds", "[10,300][100,400]")
    else:
        root[0][0].append(frame)
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


@pytest.mark.parametrize(
    "change", ["label", "clickable", "foreign", "oversized", "offcenter", "nested"]
)
def test_unknown_panorama_inset_stays_unsupported(change):
    root = etree.fromstring(xml("home-photo-sphere-inset").encode())
    inset = root.xpath('.//*[@content-desc="360 photo"]')[0].getparent()[-1]
    if change == "label":
        inset.set("text", "Unrecognized message")
    elif change == "clickable":
        inset.set("clickable", "true")
    elif change == "foreign":
        inset.set("package", "foreign.overlay")
    elif change == "oversized":
        inset.set("bounds", "[0,1900][1080,2340]")
    elif change == "offcenter":
        inset.set("bounds", "[0,2201][242,2340]")
    else:
        etree.SubElement(inset, "node", text="Unrecognized child")
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


@pytest.mark.parametrize(
    "change",
    [
        "extra_layer",
        "wrong_bounds",
        "wrong_owner",
        "foreign_frame",
        "clipped_wrapper",
        "hidden_wrapper",
        "disabled_frame",
    ],
)
def test_unrecognized_frame_variants_remain_unsupported(change):
    root = etree.fromstring(xml("home-photo-sphere").encode())
    label = root.xpath('.//*[@content-desc="360 photo"]')[0]
    frame = label.getparent()
    if change == "extra_layer":
        etree.SubElement(frame, "node", text="Unknown overlay")
    elif change == "wrong_bounds":
        label.set("bounds", "[0,300][1080,1200]")
    elif change == "foreign_frame":
        frame.set("package", "foreign.overlay")
    elif change == "clipped_wrapper":
        frame.getparent().set("bounds", "[0,2240][1080,2340]")
    elif change == "hidden_wrapper":
        frame.getparent().set("visible-to-user", "false")
    elif change == "disabled_frame":
        frame.set("enabled", "false")
    else:
        root[0][0].append(frame)
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


def test_photo_sphere_cannot_authorize_an_unverified_capture(monkeypatch):
    from unit.social_media.facebook.replay import with_home_chrome

    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    root = etree.fromstring(xml("home-photo-sphere").encode())
    # Synthetic isolation and upward shift make the captured caption selectable.
    for options in root.xpath('.//*[starts-with(@content-desc,"More options for ")]'):
        card = options.getparent().getparent()
        if options.get("content-desc") != "More options for Science Author’s post":
            card.getparent().remove(card)
        else:
            while len(card.getparent()) == 1:
                card = card.getparent()
            for node in card.iter("node"):
                left, top, right, bottom = bounds(node)
                node.set("bounds", f"[{left},{top - 1400}][{right},{bottom - 1400}]")
    replay.screens["sphere"] = with_home_chrome(
        etree.tostring(root, encoding="unicode")
    )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "sphere"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    assert source.author_display_name == "Science Author"
    assert source.media_type == "image"
    with pytest.raises(InteractionError, match="not visibly capturable"):
        browser.inspect(source)
