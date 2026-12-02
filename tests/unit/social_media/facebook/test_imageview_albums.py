"""Captured actionable indexed ImageViews remain media on their public Home source."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.mark.parametrize("seed", [1, 7])
def test_public_home_retains_actionable_imageview_album(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["album"] = xml("home-actionable-imageview-album")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album"
    replay.screenshot = lambda: pytest.fail("Album recognition must not capture images")
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        source = browser.observe()
        assert source.author_display_name == "Fixture Gallery Creator"
        assert source.media_type == "album"
        media = source.post_context["media"]
        assert [item["index"] for item in media] == [0, 1, 2]
        assert {item["total"] for item in media} == {3}
        assert all(item["bounds"] for item in media)
        assert browser.observe(previous=source).identity == source.identity
        assert not any(label.startswith("Photo ") for label in replay.taps)
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize(
    "variant", ["text", "disabled", "foreign", "hidden", "nonclickable", "nested"]
)
def test_new_imageview_member_requires_native_actionable_leaf(variant):
    root = etree.fromstring(xml("home-actionable-imageview-album").encode())
    tile = root.xpath('.//*[@content-desc="Photo 1 of 3, expand photo"]')[0]
    if variant == "text":
        tile.set("class", "android.widget.TextView")
    elif variant == "nested":
        etree.SubElement(tile, "node", **dict(tile.attrib))
    else:
        attribute, value = {
            "disabled": ("enabled", "false"),
            "foreign": ("package", "foreign.app"),
            "hidden": ("visible-to-user", "false"),
            "nonclickable": ("clickable", "false"),
        }[variant]
        tile.set(attribute, value)
    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert not any(media.index == 0 for post in screen.posts for media in post.media)


@pytest.mark.parametrize("conflict", ["duplicate_index", "conflicting_total"])
def test_imageview_album_keeps_index_ambiguity_unavailable(conflict):
    root = etree.fromstring(xml("home-actionable-imageview-album").encode())
    tile = root.xpath('.//*[@content-desc="Photo 1 of 3, expand photo"]')[0]
    if conflict == "duplicate_index":
        tile.getparent().append(deepcopy(tile))
    else:
        tile.set("content-desc", "Photo 1 of 4, expand photo")
    assert all(
        not post.media for post in read_screen(etree.tostring(root), (1080, 2340)).posts
    )
