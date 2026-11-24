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


def test_photo_sphere_is_not_a_feed_drag_surface_or_capturable_image():
    screen = read_screen(xml("home-photo-sphere"), (1080, 2340))
    assert screen.kind == "feed"
    post = screen.posts[-1]
    assert post.author_display_name == "Science Author"
    assert len(post.media) == 1
    assert post.media[0].kind == "image"
    assert post.media[0].description == "360 photo"
    assert post.media[0].visible is False
    _, excluded = scroll_region(screen)
    assert screen.control("360 photo").bounds in excluded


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
