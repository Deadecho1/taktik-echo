"""Native profile toolbar identity and public source-return verification."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_compact_native_profile_visit_and_original_source_return(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["reels"] = xml("reel-plain-profile-source")
    replay.transitions["reels", "Fixture Plain Creator. View profile"] = (
        "profile-compact-toolbar"
    )
    replay.returns["profile-compact-toolbar"] = "reels"
    browser = FacebookBrowser(replay.phone, {"reels"})
    try:
        browser.start(ACCOUNT, "reels")
        source = browser.observe()
        report = browser.visit_profile(source)
        assert report["author_display_name"] == source.author_display_name
        assert report["author_profile_url"] is None
        assert report["complete"] is False
        assert browser.observe(previous=source).identity == source.identity
        profile = read_screen(xml("profile-compact-toolbar"), (1080, 2340))
        assert profile.display_name == "Fixture Plain Creator"
        assert not profile.profile_actions
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize(
    "variant",
    [
        "missing_title",
        "duplicate_title",
        "conflicting_title_fields",
        "title_is_button",
        "clickable_title",
        "hidden_title",
        "disabled_owner",
        "foreign_title",
        "clipped_title",
        "wrong_back",
        "wrong_search",
        "wrong_settings",
        "disabled_back",
        "hidden_search",
        "duplicate_toolbar",
        "wrong_toolbar_role",
        "overlapping_controls",
        "biography_lookalike",
    ],
)
def test_compact_profile_requires_unambiguous_native_toolbar(variant):
    root = etree.fromstring(xml("profile-compact-toolbar").encode())
    title = root.xpath('.//*[@text="Fixture Plain Creator"]')[0]
    bar = next(
        n
        for n in title.iterancestors("node")
        if n.get("class") == "android.widget.LinearLayout"
    )
    if variant in {"missing_title", "biography_lookalike"}:
        title.getparent().remove(title)
        if variant == "biography_lookalike":
            for node in root.xpath('.//*[@text="Fixture creator biography."]'):
                node.set("text", "Fixture Plain Creator")
                node.set("content-desc", "Fixture Plain Creator")
    elif variant == "duplicate_title":
        title.getparent().append(deepcopy(title))
    elif variant == "conflicting_title_fields":
        title.set("content-desc", "Different Creator")
    elif variant == "title_is_button":
        title.set("class", "android.widget.Button")
    elif variant == "clickable_title":
        title.set("clickable", "true")
    elif variant == "hidden_title":
        title.set("visible-to-user", "false")
    elif variant == "disabled_owner":
        bar.set("enabled", "false")
    elif variant == "foreign_title":
        title.set("package", "foreign.overlay")
    elif variant == "clipped_title":
        title.getparent().set("bounds", "[149,180][200,214]")
    elif variant.startswith("wrong_") and variant != "wrong_toolbar_role":
        target = {
            "wrong_back": bar[0],
            "wrong_search": bar[2][0],
            "wrong_settings": bar[2][1],
        }[variant]
        target.set("content-desc", "Unrelated control")
    elif variant == "disabled_back":
        bar[0].set("enabled", "false")
    elif variant == "hidden_search":
        bar[2][0].set("visible-to-user", "false")
    elif variant == "duplicate_toolbar":
        bar.getparent().append(deepcopy(bar))
    elif variant == "wrong_toolbar_role":
        bar.set("class", "android.widget.FrameLayout")
    elif variant == "overlapping_controls":
        bar[0].set("bounds", "[0,136][200,257]")
    assert read_screen(etree.tostring(root), (1080, 2340)).display_name is None


@pytest.mark.parametrize("body_name", ["Fixture Plain Creator", "Different Creator"])
def test_compact_toolbar_does_not_override_conflicting_body_heading(body_name):
    root = etree.fromstring(xml("profile-compact-toolbar").encode())
    biography = root.xpath('.//*[@text="Fixture creator biography."]')[-1]
    heading = etree.SubElement(biography, "node", **dict(biography.attrib))
    heading.set("class", "android.widget.Button")
    heading.set("bounds", "[33,1085][1047,1117]")
    heading.set("text", body_name)
    heading.set("content-desc", body_name)
    biography.set("text", body_name)
    biography.set("content-desc", body_name)
    expected = body_name if body_name == "Fixture Plain Creator" else None
    assert read_screen(etree.tostring(root), (1080, 2340)).display_name == expected


def test_compact_profile_mismatch_refuses_return_credit(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml("reel-plain-profile-source")
    replay.screens["wrong-profile"] = xml("profile-compact-toolbar").replace(
        "Fixture Plain Creator", "Different Creator"
    )
    replay.transitions["reels", "Fixture Plain Creator. View profile"] = "wrong-profile"
    browser = FacebookBrowser(replay.phone, {"reels"})
    try:
        browser.start(ACCOUNT, "reels")
        source = browser.observe()
        with pytest.raises(
            InteractionError, match="does not match the selected author"
        ):
            browser.visit_profile(source)
        assert not browser.browsing_valid
        assert replay.screen == "wrong-profile"
    finally:
        replay.phone.close().require()
