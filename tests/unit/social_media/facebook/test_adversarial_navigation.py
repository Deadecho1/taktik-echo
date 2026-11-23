"""Deliberately synthetic adversaries layered on captured native screens."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


def with_control(value, y):
    root = etree.fromstring(value.encode())
    etree.SubElement(
        root[0][0],
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.Button",
            "text": "Share button. Double tap to share the post.",
            "bounds": f"[50,{y}][500,{y + 50}]",
            "enabled": "true",
            "clickable": "true",
        },
    )
    return etree.tostring(root, encoding="unicode")


def test_generic_control_motion_cannot_prove_a_successor(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["home"] = with_control(xml("home"), 700)
    replay.screens["unrelated"] = with_control(
        xml("home")
        .replace("מקור בדיקה", "Different Source")
        .replace("public science", "unrelated sporting"),
        500,
    )
    replay.next_scroll = "unrelated"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    with pytest.raises(InteractionError, match="advance limit"):
        browser.advance()
    assert not browser.browsing_valid


@pytest.mark.parametrize("during_capture", [False, True])
def test_reel_video_layer_cannot_be_captured_as_the_source(monkeypatch, during_capture):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    root = etree.fromstring(xml("reels").encode())
    card = root.xpath('.//*[@content-desc="Reels tab details"]')[0]
    layer = etree.SubElement(
        card,
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.FrameLayout",
            "bounds": "[0,300][1080,1400]",
            "drawing-order": "99",
        },
    )
    inner = etree.SubElement(
        layer,
        "node",
        package="com.facebook.katana",
        **{"class": "android.widget.LinearLayout", "bounds": "[0,300][1080,1400]"},
    )
    etree.SubElement(
        inner,
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.TextView",
            "text": "Covered video",
            "bounds": "[100,500][900,800]",
        },
    )
    covered = etree.tostring(root, encoding="unicode")
    if during_capture:
        original = replay.screenshot

        def capture():
            replay.screens["reels"] = covered
            return original()

        monkeypatch.setattr(replay, "screenshot", capture)
    else:
        replay.screens["reels"] = covered
    with pytest.raises(InteractionError):
        browser.inspect(source)
    assert not browser.browsing_valid


@pytest.mark.parametrize("parent", ["window", "linear", "content", "reel"])
@pytest.mark.parametrize("label_on_child", [False, True, "wrapped"])
def test_same_window_modal_blocks_social_mutation(monkeypatch, parent, label_on_child):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    observation = browser.observe()
    root = etree.fromstring(xml("reels").encode())
    container = {
        "window": root[0],
        "linear": root[0][0],
        "content": root.xpath('.//*[@resource-id="android:id/content"]')[0],
        "reel": root.xpath('.//*[@content-desc="Reels tab details"]')[0],
    }[parent]
    modal = etree.SubElement(
        container,
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.FrameLayout",
            "content-desc": "Confirm your choice",
            "bounds": "[0,136][1080,2186]",
            "drawing-order": "99",
            "clickable": "true",
            "enabled": "true",
        },
    )
    if label_on_child:
        modal.set("content-desc", "")
        if label_on_child == "wrapped":
            modal.set("clickable", "false")
            modal = etree.SubElement(
                modal,
                "node",
                package="com.facebook.katana",
                **{
                    "class": "android.widget.LinearLayout",
                    "clickable": "false",
                    "bounds": "[0,136][1080,2186]",
                },
            )
            etree.SubElement(
                modal,
                "node",
                package="com.facebook.katana",
                **{
                    "class": "android.widget.Button",
                    "text": "Confirm",
                    "enabled": "true",
                    "clickable": "true",
                    "bounds": "[980,1480][1060,1580]",
                },
            )
        etree.SubElement(
            modal,
            "node",
            package="com.facebook.katana",
            **{
                "class": "android.widget.TextView",
                "text": "Confirm your choice",
                "bounds": "[100,800][900,1200]",
            },
        )
    replay.screens["reels"] = etree.tostring(root, encoding="unicode")
    count = len(replay.taps)
    with pytest.raises(InteractionError):
        browser.set_liked(observation)
    assert len(replay.taps) == count
    assert not browser.browsing_valid


def test_hidden_photo_and_timestamp_cannot_prove_movement():
    from taktik.core.social_media.facebook.services.browsing.navigation import motion
    from taktik.core.social_media.facebook.ui.screen import read_screen

    screens = []
    for name in ["home-image", "home-image-advanced"]:
        root = etree.fromstring(xml(name).encode())
        for n in root.xpath(
            './/*[@text="Photo" or @content-desc="Photo" or contains(@text,"Shared with:") or contains(@content-desc,"Shared with:")]'
        ):
            n.set("visible-to-user", "false")
        screens.append(read_screen(etree.tostring(root), (1080, 2340)))
    assert motion(*screens) is None


def test_same_caption_from_different_search_authors_cannot_prove_movement():
    from taktik.core.shared.ui.geometry import bounds
    from taktik.core.social_media.facebook.services.browsing.navigation import motion
    from taktik.core.social_media.facebook.ui.screen import read_screen

    root = etree.fromstring(xml("search-reels").encode())
    for card in root.xpath('.//*[starts-with(@content-desc,"Reel by ")]'):
        for n in card.iter("node"):
            for field in ["text", "content-desc"]:
                value = n.get(field, "")
                for suffix in "ABCDEF":
                    value = value.replace(
                        "Reel Author " + suffix, "Replacement Author " + suffix
                    )
                n.set(field, value)
            rect = bounds(n)
            if rect:
                n.set(
                    "bounds", f"[{rect[0]},{rect[1] - 200}][{rect[2]},{rect[3] - 200}]"
                )
    assert (
        motion(
            read_screen(xml("search-reels"), (1080, 2340)),
            read_screen(etree.tostring(root), (1080, 2340)),
        )
        is None
    )


def test_paint_layer_cannot_supply_hidden_movement_evidence(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["home"] = xml("home-image")
    root = etree.fromstring(xml("home-image-advanced").encode())
    modal = etree.SubElement(
        root[0][0],
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.FrameLayout",
            "bounds": "[0,136][1080,1693]",
            "drawing-order": "99",
        },
    )
    inner = etree.SubElement(
        modal,
        "node",
        package="com.facebook.katana",
        **{"class": "android.widget.LinearLayout", "bounds": "[0,136][1080,1693]"},
    )
    etree.SubElement(
        inner,
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.TextView",
            "text": "Confirm your choice",
            "bounds": "[20,500][1000,650]",
        },
    )
    replay.screens["covered"] = etree.tostring(root, encoding="unicode")
    replay.next_scroll = "covered"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    with pytest.raises(InteractionError):
        browser.advance()
    assert not browser.browsing_valid


@pytest.mark.parametrize("during_capture", [False, True])
def test_covered_photo_cannot_establish_observability_or_media_capture(
    monkeypatch, during_capture
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["home"] = xml("home-image")
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    root = etree.fromstring(xml("home-image").encode())
    layer = etree.SubElement(
        root[0][0],
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.FrameLayout",
            "bounds": "[0,933][1080,2283]",
            "drawing-order": "99",
        },
    )
    inner = etree.SubElement(
        layer,
        "node",
        package="com.facebook.katana",
        **{"class": "android.widget.LinearLayout", "bounds": "[0,933][1080,2283]"},
    )
    etree.SubElement(
        inner,
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.TextView",
            "text": "Covered photo",
            "bounds": "[100,950][900,1050]",
        },
    )
    covered = etree.tostring(root, encoding="unicode")
    if during_capture:
        original = replay.screenshot

        def capture():
            replay.screens["home"] = covered
            return original()

        monkeypatch.setattr(replay, "screenshot", capture)
    else:
        replay.screens["home"] = covered
    with pytest.raises(InteractionError):
        browser.inspect(source)
    assert not browser.browsing_valid
