"""Captured Home inline-Reel quick menu and native Copy link continuation."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_home_modules import running as start_home
from unit.social_media.facebook.test_links import copied

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.engagement import (
    menu_save_state,
)
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture(params=["reel", "post"])
def running(monkeypatch, request):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    origin = "home"
    if request.param == "post":
        replay, browser, _ = start_home(
            monkeypatch, xml("home-reel-report-post-before")
        )
        replay.next_scroll = "home-reel-report-post-source"
        replay.screens[replay.next_scroll] = xml(replay.next_scroll)
        browser.advance()
        origin = replay.screen
        replay.screens["home-inline-reel-quick-menu"] = xml(
            "home-reel-report-post-menu"
        )
        replay.screens["home-inline-reel-expanded-menu"] = xml(
            "home-reel-report-post-expanded"
        )
    else:
        replay = Replay()
        replay.screens["home"] = xml("home-inline-reel-menu-source")
        browser = FacebookBrowser(replay.phone, {"home"})
        browser.start(ACCOUNT, "home")
    source = browser.observe()
    label = next(
        c
        for c in source.post_context["available_actions"]
        if c.startswith("More options for ")
    )
    replay.transitions[origin, label] = "home-inline-reel-quick-menu"
    replay.transitions["home-inline-reel-quick-menu", "More options "] = (
        "home-inline-reel-expanded-menu"
    )
    replay.transitions["home-inline-reel-expanded-menu", "Copy link "] = "copied-home"
    replay.returns["home-inline-reel-expanded-menu"] = origin
    # The clipboard receipt and return ordering are synthetic; source and menus are native.
    root = etree.fromstring(
        copied("https://www.facebook.com/share/r/FixtureInline/").encode()
    )
    source_window = next(
        window
        for window in etree.fromstring(replay.dump_hierarchy().encode())
        if window.get("package") == "com.facebook.katana"
    )
    root.replace(root[0], source_window)
    replay.screens["copied-home"] = etree.tostring(root, encoding="unicode")
    original = replay.dump_hierarchy

    def read():
        value = original()
        if replay.screen == "copied-home":
            replay.screen = "home-inline-reel-expanded-menu"
        return value

    replay.dump_hierarchy = read
    replay.taps.clear()
    return replay, browser, source


def test_public_inline_reel_copy_link_expands_menu_and_retains_source(running):
    replay, browser, source = running
    reference = browser.copy_link(source)
    assert reference.source_key == source.source_key
    assert reference.native_post_id is None
    assert reference.url == "https://www.facebook.com/share/r/FixtureInline/"
    assert browser.observe().identity == source.identity
    assert replay.taps == [
        f"More options for {source.author_display_name}’s post",
        "More options ",
        "Copy link ",
    ]


@pytest.mark.parametrize(
    "label",
    [
        "Close",
        "Interested",
        "Not interested",
        "Save reel",
        "Report reel",
        "More options",
    ],
)
@pytest.mark.parametrize("change", ["missing", "hidden", "foreign", "disabled"])
@pytest.mark.parametrize("report", ["reel", "post"])
def test_inline_reel_menu_requires_exposed_native_signature(label, change, report):
    fixture = "home-inline-reel-quick-menu"
    if report == "post":
        fixture = "home-reel-report-post-menu"
        label = label.replace("Report reel", "Report post")
    root = etree.fromstring(xml(fixture).encode())
    node = next(
        n
        for n in root.iter("node")
        if n.get("class") == "android.widget.Button"
        and n.get("content-desc", "").strip() == label
    )
    if change == "missing":
        node.getparent().remove(node)
    else:
        attribute, value = {
            "hidden": ("visible-to-user", "false"),
            "foreign": ("package", "foreign.overlay"),
            "disabled": ("enabled", "false"),
        }[change]
        node.set(attribute, value)
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


def test_changed_inline_reel_menu_refuses_before_more_options(running):
    replay, browser, source = running
    original = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        raw = original()
        if replay.screen == "home-inline-reel-quick-menu":
            reads += 1
            if reads > 1:
                return raw.replace("Save reel", "Save story")
        return raw

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


def test_inline_reel_copy_refuses_a_replaced_source_on_return(running):
    replay, browser, source = running
    original = replay.dump_hierarchy

    def read():
        raw = original()
        if (
            replay.screen == "home-inline-reel-expanded-menu"
            and "Copy link " in replay.taps
        ):
            origin = replay.returns["home-inline-reel-expanded-menu"]
            replay.screens[origin] = replay.screens[origin].replace(
                source.author_display_name, "Other Author"
            )
        return raw

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps.count("Copy link ") == 1
    assert not browser.browsing_valid


def test_reel_report_post_menu_does_not_establish_save_state():
    screen = read_screen(xml("home-reel-report-post-menu"), (1080, 2340))
    assert screen.kind == "post_menu"
    with pytest.raises(InteractionError, match="Save state"):
        menu_save_state(screen)
