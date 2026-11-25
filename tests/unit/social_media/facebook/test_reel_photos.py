"""Captured single-photo cards in the dedicated Reels pager."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError, Status
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


def running(monkeypatch, name="reel-photo-first"):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml(name)
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    return replay, browser, browser.observe()


@pytest.mark.parametrize("name", ["reel-photo-first", "reel-photo-second"])
def test_captured_photo_startup_and_stationary_observation(monkeypatch, name):
    replay, browser, source = running(monkeypatch, name)
    before = len(replay.taps), len(replay.gestures)
    assert source.media_type == "image"
    assert source.username == ""
    assert source.caption_type == "unknown"
    assert source.post_context["caption_target"] is None
    assert source.post_context["accessibility_caption"]
    assert browser.observe(previous=source).identity == source.identity
    assert before == (len(replay.taps), len(replay.gestures))


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("reels", "reel-photo-first"),
        ("reel-photo-first", "reels"),
        ("reel-photo-first", "reel-photo-second"),
    ],
)
def test_verified_paging_between_photo_and_video_cards(monkeypatch, before, after):
    replay, browser, source = running(monkeypatch, before)
    replay.screens["successor"] = xml(after)
    replay.next_scroll = "successor"
    gestures = len(replay.gestures)
    browser.advance()
    current = browser.observe()
    assert current.identity != source.identity
    assert current.source_key != source.source_key
    assert len(replay.gestures) == gestures + 1
    assert current.media_type == ("reel" if after == "reels" else "image")


def test_photo_caption_expansion_remains_unavailable_without_input(monkeypatch):
    replay, browser, source = running(monkeypatch)
    before = len(replay.taps), len(replay.gestures)
    with pytest.raises(InteractionError) as failure:
        browser.read_more(source)
    assert failure.value.result.status == Status.UNSUPPORTED
    assert before == (len(replay.taps), len(replay.gestures))


@pytest.mark.parametrize("variant", ["no_follow", "liked"])
def test_photo_identity_does_not_depend_on_relationship_or_like_state(variant):
    original = xml("reel-photo-first")
    root = etree.fromstring(original.encode())
    if variant == "no_follow":
        control = root.xpath('.//*[@content-desc="Follow Fixture Photo Creator A"]')[0]
        control.getparent().remove(control)
    else:
        control = root.xpath(
            './/*[@content-desc="Like button. Double tap and hold to react."]'
        )[0]
        control.set(
            "content-desc",
            "Like button, pressed. Double tap and hold to change reaction.",
        )
    before = read_screen(original, (1080, 2340)).posts[0]
    after = read_screen(etree.tostring(root), (1080, 2340)).posts[0]
    assert after.observable
    assert before.content_key == after.content_key
    assert after.context["reaction"] == ("like" if variant == "liked" else "none")


@pytest.mark.parametrize(
    "variant",
    [
        "hidden_photo",
        "foreign_photo",
        "wrong_photo_class",
        "clipped_photo",
        "duplicate_photo",
        "ambiguous_author",
        "mismatched_avatar",
        "gallery_counter",
        "hidden_counter",
        "disabled_counter",
        "foreign_counter",
        "missing_counter",
        "caption_outside_header",
        "duplicate_caption",
        "foreign_ancestor",
        "disabled_ancestor",
        "interactive_photo",
        "covered_photo",
    ],
)
def test_photo_reader_refuses_unproved_layouts(variant):
    root = etree.fromstring(xml("reel-photo-first").encode())
    photo = root.xpath('.//*[@content-desc="Photo"]')[0]
    author = root.xpath('.//*[contains(@content-desc,". View profile")]')[0]
    counter = root.xpath('.//*[@content-desc="New for you • 1 of 1"]')[0]
    caption = root.xpath('.//*[@content-desc="Fixture photo caption"]')[0]
    if variant == "hidden_photo":
        photo.set("visible-to-user", "false")
    elif variant == "foreign_photo":
        photo.set("package", "another.app")
    elif variant == "wrong_photo_class":
        photo.set("class", "android.view.ViewGroup")
    elif variant == "clipped_photo":
        photo.set("bounds", "[0,100][1080,2120]")
    elif variant == "duplicate_photo":
        photo.getparent().append(deepcopy(photo))
    elif variant == "ambiguous_author":
        author.getparent().append(deepcopy(author))
    elif variant == "mismatched_avatar":
        avatar = root.xpath(
            './/*[@content-desc="View Fixture Photo Creator A\'s reels"]'
        )[0]
        avatar.set("content-desc", "View Someone Else's reels")
    elif variant == "gallery_counter":
        counter.set("content-desc", "New for you • 1 of 2")
    elif variant == "hidden_counter":
        counter.set("visible-to-user", "false")
    elif variant == "disabled_counter":
        counter.set("enabled", "false")
    elif variant == "foreign_counter":
        counter.set("package", "another.app")
    elif variant == "missing_counter":
        counter.getparent().remove(counter)
    elif variant == "caption_outside_header":
        group = caption.getparent()
        group.getparent().remove(group)
        photo.getparent().append(group)
    elif variant == "duplicate_caption":
        caption.getparent().getparent().append(deepcopy(caption.getparent()))
    elif variant == "foreign_ancestor":
        photo.getparent().set("package", "another.app")
    elif variant == "disabled_ancestor":
        photo.getparent().set("enabled", "false")
    elif variant == "interactive_photo":
        photo.set("clickable", "true")
    elif variant == "covered_photo":
        layer = deepcopy(photo)
        layer.set("class", "android.widget.FrameLayout")
        layer.set("content-desc", "Unrelated overlay")
        layer.set("drawing-order", "99")
        photo.getparent().append(layer)
    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert not any(post.observable for post in screen.posts)


@pytest.mark.parametrize(
    "variant",
    [
        "captured",
        "gallery",
        "missing_caption",
        "duplicate_photo",
        "unknown_bounds",
        "cropped_photo",
        "reversed_x",
        "reversed_y",
        "empty_width",
        "empty_height",
    ],
)
def test_photo_and_video_cards_cannot_both_own_the_viewport(monkeypatch, variant):
    root = etree.fromstring(xml("reel-photo-first").encode())
    photo = root.xpath('.//*[@content-desc="Photo"]')[0]
    scroller = next(
        n
        for n in photo.iterancestors()
        if n.get("class") == "androidx.recyclerview.widget.RecyclerView"
    )
    video_root = etree.fromstring(xml("reels").encode())
    video = video_root.xpath('.//*[@content-desc="Reels tab details"]')[0]
    video_card = deepcopy(video.getparent())
    for node in video_card.iter("node"):
        rect = node.get("bounds", "")
        node.set("bounds", rect.replace("2121]", "2120]"))
    scroller.append(video_card)
    if variant == "gallery":
        root.xpath('.//*[@content-desc="New for you • 1 of 1"]')[0].set(
            "content-desc", "New for you • 1 of 2"
        )
    elif variant == "missing_caption":
        caption = root.xpath('.//*[@content-desc="Fixture photo caption"]')[0]
        caption.getparent().remove(caption)
    elif variant == "duplicate_photo":
        photo.getparent().append(deepcopy(photo))
    elif variant == "unknown_bounds":
        photo.set("bounds", "unknown")
    elif variant == "cropped_photo":
        photo.set("bounds", "[0,137][970,2120]")
    elif variant in {"reversed_x", "reversed_y", "empty_width", "empty_height"}:
        photo.set(
            "bounds",
            {
                "reversed_x": "[1080,137][0,2120]",
                "reversed_y": "[0,2120][1080,137]",
                "empty_width": "[0,137][0,2120]",
                "empty_height": "[0,137][1080,137]",
            }[variant],
        )
    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert screen.kind == "reels"
    assert not screen.posts
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = etree.tostring(root, encoding="unicode")
    browser = FacebookBrowser(replay.phone, {"reels"})
    with pytest.raises(InteractionError, match="Cannot verify dedicated Reels"):
        browser.start(ACCOUNT, "reels")
    assert not browser.browsing_valid


def test_photo_to_video_with_same_author_and_caption_is_a_new_source(monkeypatch):
    replay, browser, source = running(monkeypatch)
    video = read_screen(xml("reels"), (1080, 2340)).posts[0]
    root = etree.fromstring(xml("reels").encode())
    for node in root.iter("node"):
        for attribute in ("text", "content-desc"):
            value = node.get(attribute, "")
            if value == video.context["accessibility_caption"]:
                value = source.post_context["accessibility_caption"]
            else:
                value = value.replace(
                    video.author_display_name, source.author_display_name
                )
            node.set(attribute, value)
    replay.screens["successor"] = etree.tostring(root, encoding="unicode")
    replay.next_scroll = "successor"
    browser.advance()
    current = browser.observe()
    assert current.author_display_name == source.author_display_name
    assert (
        current.post_context["accessibility_caption"]
        == source.post_context["accessibility_caption"]
    )
    assert current.source_key != source.source_key
    assert current.media_type == "reel"
