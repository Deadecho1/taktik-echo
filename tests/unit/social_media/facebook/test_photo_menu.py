"""Native 360-photo quick menus reuse verified Copy link navigation only."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running
from unit.social_media.facebook.test_links import copied

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing.engagement import (
    menu_save_state,
)
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def panorama(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-photo-360-menu-source"))
    browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Panorama "
    label = next(
        c
        for c in source.post_context["available_actions"]
        if c.startswith("More options for ")
    )
    replay.transitions["captured-home", label] = "home-photo-360-quick-menu"
    replay.transitions["home-photo-360-quick-menu", "More options "] = (
        "home-photo-360-expanded-menu"
    )
    replay.transitions["home-photo-360-expanded-menu", "Copy link "] = "copied-panorama"
    replay.returns["home-photo-360-expanded-menu"] = "captured-home"
    # The clipboard receipt and its return ordering are synthetic; both menus are native.
    root = etree.fromstring(
        copied("https://www.facebook.com/share/p/FixturePanorama/").encode()
    )
    root.replace(
        root[0], etree.fromstring(xml("home-photo-360-menu-source").encode())[0]
    )
    replay.screens["copied-panorama"] = etree.tostring(root, encoding="unicode")
    original = replay.dump_hierarchy

    def read():
        raw = original()
        if replay.screen == "copied-panorama":
            replay.screen = "home-photo-360-expanded-menu"
        return raw

    replay.dump_hierarchy = read
    replay.taps.clear()
    return replay, browser, source, label


def test_public_panorama_copy_link_retains_selected_native_source(panorama):
    replay, browser, source, label = panorama
    reference = browser.copy_link(source)
    assert reference.source_key == source.source_key
    assert reference.url == "https://www.facebook.com/share/p/FixturePanorama/"
    assert browser.observe().identity == source.identity
    assert replay.taps == [label, "More options ", "Copy link "]


def test_panorama_menu_supplies_no_new_save_state():
    screen = read_screen(xml("home-photo-360-quick-menu"), (1080, 2340))
    assert screen.kind == "post_menu"
    with pytest.raises(InteractionError, match="Save state"):
        menu_save_state(screen)


@pytest.mark.parametrize(
    "label",
    [
        "Close",
        "Interested",
        "Not interested",
        "Save 360 photo",
        "Report photo",
        "More options",
    ],
)
@pytest.mark.parametrize("defect", ["missing", "hidden", "disabled", "foreign"])
def test_panorama_menu_requires_complete_native_signature(label, defect):
    root = etree.fromstring(xml("home-photo-360-quick-menu").encode())
    node = next(
        n
        for n in root.iter("node")
        if n.get("class") == "android.widget.Button"
        and n.get("content-desc", "").strip() == label
    )
    if defect == "missing":
        node.getparent().remove(node)
    else:
        attr, value = {
            "hidden": ("visible-to-user", "false"),
            "disabled": ("enabled", "false"),
            "foreign": ("package", "com.example.foreign"),
        }[defect]
        node.set(attr, value)
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


def test_changed_panorama_menu_refuses_before_more_options(panorama):
    replay, browser, source, label = panorama
    original = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        raw = original()
        if replay.screen == "home-photo-360-quick-menu":
            reads += 1
            if reads > 1:
                return raw.replace("Save 360 photo", "Save story")
        return raw

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert replay.taps == [label]
    assert not browser.browsing_valid


def test_panorama_copy_refuses_replaced_source_on_return(panorama):
    replay, browser, source, _ = panorama
    original = replay.dump_hierarchy

    def read():
        raw = original()
        if (
            replay.screen == "home-photo-360-expanded-menu"
            and "Copy link " in replay.taps
        ):
            replay.screens["captured-home"] = replay.screens["captured-home"].replace(
                "Fixture Panorama", "Different Fixture"
            )
        return raw

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps.count("Copy link ") == 1
    assert not browser.browsing_valid
