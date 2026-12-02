"""Native counter-free Photo metadata must not be paged past as an unknown card."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.ui.geometry import intersection
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen

KINDS = ("audio", "plain", "ai", "no-comments")


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("seed", [1, 7])
def test_public_advance_selects_photo_before_another_page(monkeypatch, kind, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["photo"] = xml(f"reel-photo-{kind}-metadata")
    browser = FacebookBrowser(replay.phone, {"reels"})
    try:
        browser.start(ACCOUNT, "reels")
        before = browser.observe()
        pages = len(replay.gestures)
        replay.next_scroll = "photo"
        browser.advance()
        photo = browser.observe()
        assert photo.media_type == "image"
        assert photo.source_key != before.source_key
        assert len(replay.gestures) == pages + 1
        assert photo.author_display_name == f"Fixture {kind.title()} Photo Creator"
        assert photo.caption_type == "unknown"
        assert photo.post_context["caption_target"] is None
        assert photo.post_context["caption_visibility"] == "unverified"
        assert browser.observe(previous=photo).identity == photo.identity
        events = []
        replay.phone.configure(diagnostic=events.append)
        replay.next_scroll = "reels"
        browser.advance()
        assert browser.observe().source_key == before.source_key
        assert browser.observe().identity != before.identity
        assert len(replay.gestures) == pages + 2
        if kind == "no-comments":
            parsed = read_screen(replay.screens["photo"], (1080, 2340)).posts[0]
            likes = [
                control.bounds
                for control in parsed.controls
                if control.label.startswith("Like button")
            ]
            assert len(likes) == 2
            assert not any(
                "comments" in control.label
                for control in parsed.controls
                if control.bounds[0] >= 948
            )
            gestures = [
                event for event in events if event["action"] == "gesture_geometry"
            ]
            assert len(gestures) == 1 and gestures[0]["intent"] == "page"
            assert all(
                intersection(gestures[0]["region"], bounds) is None for bounds in likes
            )
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize(
    "variant",
    [
        "caption_above_avatar",
        "caption_over_metadata",
        "caption_outside_metadata",
        "duplicate_caption",
        "stacked_caption",
        "empty_metadata_slot",
        "foreign_caption",
        "hidden_author",
        "mismatched_avatar",
        "multiple_photos",
        "gallery_counter",
        "hidden_counter",
        "disabled_counter",
    ],
)
def test_counterfree_photo_preserves_native_ownership_and_order(kind, variant):
    root = etree.fromstring(xml(f"reel-photo-{kind}-metadata").encode())
    photo = root.xpath('.//*[@content-desc="Photo"]')[0]
    author = root.xpath('.//*[contains(@content-desc,". View profile")]')[0]
    metadata = author.getparent()
    caption = root.xpath(
        ".//*[@content-desc=$text]", text=f"Fixture {kind} Photo description"
    )[0]
    if variant == "caption_above_avatar":
        caption.set("bounds", "[33,1800][904,1850]")
        caption.getparent().set("bounds", "[33,1800][904,1850]")
    elif variant == "caption_over_metadata":
        caption.set("bounds", "[33,1940][904,2087]")
        caption.getparent().set("bounds", "[33,1940][904,2087]")
    elif variant == "caption_outside_metadata":
        group = caption.getparent()
        metadata.remove(group)
        photo.getparent().append(group)
    elif variant == "duplicate_caption":
        metadata.append(deepcopy(caption.getparent()))
    elif variant == "stacked_caption":
        earlier = deepcopy(caption.getparent())
        earlier.set("bounds", "[33,2020][904,2030]")
        earlier[0].set("bounds", "[33,2020][904,2030]")
        metadata.insert(len(metadata) - 1, earlier)
    elif variant == "empty_metadata_slot":
        empty = deepcopy(caption.getparent())
        empty.remove(empty[0])
        metadata.insert(0, empty)
    elif variant == "foreign_caption":
        caption.set("package", "foreign.app")
    elif variant == "hidden_author":
        author.set("visible-to-user", "false")
    elif variant == "mismatched_avatar":
        avatar = root.xpath('.//*[starts-with(@content-desc,"View Fixture")]')[0]
        avatar.set("content-desc", "View Different Creator's reels")
    elif variant == "multiple_photos":
        photo.getparent().append(deepcopy(photo))
    else:
        counter = deepcopy(author)
        counter.set("text", "")
        counter.set(
            "content-desc",
            "New for you • 1 of 2"
            if variant == "gallery_counter"
            else "New for you • 1 of 1",
        )
        counter.set("bounds", "[155,1990][650,2020]")
        if variant == "hidden_counter":
            counter.set("visible-to-user", "false")
        if variant == "disabled_counter":
            counter.set("enabled", "false")
        metadata.insert(1, counter)
    assert not read_screen(etree.tostring(root), (1080, 2340)).posts


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize(
    "variant",
    [
        "duplicate_comments",
        "duplicate_share",
        "duplicate_more",
        "missing_share",
        "missing_more",
    ],
)
def test_photo_rail_remains_unambiguous(kind, variant):
    root = etree.fromstring(xml(f"reel-photo-{kind}-metadata").encode())
    label = "More options" if variant.endswith("more") else "Share"
    control = next(
        n
        for n in root.iter("node")
        if n.get("class") == "android.widget.Button"
        and n.get("content-desc", "").startswith(label)
    )
    owner = control.getparent()
    if variant.startswith("missing"):
        owner.remove(control)
    elif variant == "duplicate_comments":
        for _ in range(2):
            duplicate = deepcopy(control)
            duplicate.set("text", "")
            duplicate.set("content-desc", "2 comments")
            owner.append(duplicate)
    else:
        owner.append(deepcopy(control))
    assert not read_screen(etree.tostring(root), (1080, 2340)).posts
