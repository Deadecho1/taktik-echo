"""Native creator roles preserve unknown metadata and explicit ownership."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


def author_tree(kind):
    root = etree.fromstring(xml(f"reel-{kind}-author").encode())
    name = f"Fixture {kind.title()} Creator"
    author = root.xpath('.//*[contains(@content-desc,". View profile")]')[0]
    avatar = root.xpath(".//*[@content-desc=$label]", label=f"View {name}'s reels")[0]
    return root, author, avatar


def replace_label(node, label):
    for attribute in ("text", "content-desc"):
        if node.get(attribute):
            node.set(attribute, label)


@pytest.mark.parametrize("seed", [1, 3, 6])
@pytest.mark.parametrize("transition", [False, True])
@pytest.mark.parametrize("kind", ["verified", "plain"])
def test_native_author_start_and_transition(monkeypatch, seed, transition, kind):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["reels"] = xml(f"reel-{kind}-author")
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    try:
        browser.start(ACCOUNT, "home" if transition else "reels")
        if transition:
            browser.transition("reels")
        source = browser.observe()
        assert source.author_display_name == f"Fixture {kind.title()} Creator"
        assert not source.username and source.native_post_id is None
        assert source.author_native_id is None and source.author_profile_url is None
        assert source.post_context["audience"] is None
        assert source.post_context.get("author_verified") is (
            True if kind == "verified" else None
        )
        assert source.media_type == "reel"
        replay.screens["reels"] = xml(f"reel-{kind}-author-settled")
        assert browser.observe(previous=source).identity == source.identity
        replay.screens["successor"] = xml("reels")
        replay.next_scroll = "successor"
        browser.advance()
        assert browser.observe().identity != source.identity
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize(
    "variant",
    [
        "missing",
        "disabled",
        "hidden",
        "foreign",
        "duplicate",
        "missing_avatar",
        "wrong_avatar",
        "disabled_avatar",
        "hidden_avatar",
        "foreign_avatar",
        "wrong_role",
        "wrong_owner",
        "labelled_owner",
        "avatar_below_profile",
    ],
)
@pytest.mark.parametrize("kind", ["verified", "plain"])
def test_author_requires_unique_native_profile_owner(variant, kind):
    root, author, avatar = author_tree(kind)
    if variant == "missing":
        author.getparent().remove(author)
    elif variant == "duplicate":
        author.getparent().append(deepcopy(author))
    elif variant == "missing_avatar":
        avatar.getparent().remove(avatar)
    elif variant == "wrong_avatar":
        replace_label(avatar, "View Different Creator's reels")
    elif variant.endswith("_avatar"):
        attr, value = {
            "disabled_avatar": ("enabled", "false"),
            "hidden_avatar": ("visible-to-user", "false"),
            "foreign_avatar": ("package", "foreign.overlay"),
        }[variant]
        avatar.set(attr, value)
    elif variant == "wrong_role":
        author.set("class", "android.view.View")
    elif variant == "wrong_owner":
        author.getparent().set("class", "android.widget.FrameLayout")
    elif variant == "labelled_owner":
        author.getparent().set("content-desc", "Authored caption")
    elif variant == "avatar_below_profile":
        avatar.set("bounds", "[33,2000][132,2088]")
    else:
        attr, value = {
            "disabled": ("enabled", "false"),
            "hidden": ("visible-to-user", "false"),
            "foreign": ("package", "foreign.overlay"),
        }[variant]
        author.set(attr, value)
    assert not read_screen(etree.tostring(root), (1080, 2340)).posts


@pytest.mark.parametrize("matching_creator", [True, False])
@pytest.mark.parametrize("kind", ["verified", "plain"])
def test_caption_cannot_supply_an_author_role(matching_creator, kind):
    root, author, _ = author_tree(kind)
    label = author.get("content-desc")
    if not matching_creator:
        label = label.replace(f"Fixture {kind.title()} Creator", "Different Creator")
    author.getparent().remove(author)
    caption = root.xpath(
        './/*[@class="android.widget.Button" and starts-with(@content-desc,"A fixture")]'
    )[0]
    replace_label(caption, label)
    assert not read_screen(etree.tostring(root), (1080, 2340)).posts


@pytest.mark.parametrize(
    "label",
    [
        "Fixture Verified Creator, verified. View profile",
        "Fixture Verified Creator, Verified View profile",
        " , Verified. View profile",
        "Fixture Verified Creator, Moderator. View profile",
    ],
)
def test_unknown_verified_profile_wording_remains_unavailable(label):
    raw = xml("reel-verified-author").replace(
        "Fixture Verified Creator, Verified. View profile", label
    )
    assert not read_screen(raw, (1080, 2340)).posts


@pytest.mark.parametrize("kind", ["verified", "plain"])
def test_external_cover_retains_only_creator_identity(kind):
    raw = xml(f"reel-{kind}-author")
    source = read_screen(raw, (1080, 2340)).posts[0]
    root = etree.fromstring(raw.encode())
    cover = etree.fromstring(xml("reel-empty-system-cover").encode())[-1]
    root.append(deepcopy(cover))
    covered = read_screen(etree.tostring(root), (1080, 2340)).posts[0]
    assert covered.content_key == source.content_key
    assert covered.context.get("author_verified") is (
        True if kind == "verified" else None
    )
    assert covered.context["audience"] is None
    assert not covered.observable and covered.author is None
    assert not covered.controls and not any(m.visible for m in covered.media)
