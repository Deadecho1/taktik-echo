"""Synthetic Facebook/Android combinations test native clipboard provenance."""

from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import FIXTURES, Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


def copied(url):
    root = etree.fromstring(xml("reels").encode())
    receipt = etree.fromstring(
        (FIXTURES.parents[1] / "x/fixtures/links/copy-stable.xml").read_bytes()
    )
    window = receipt.xpath('./node[@package="com.android.systemui"]')[0]
    window.xpath('.//*[@resource-id="com.android.systemui:id/text_preview"]')[0].set(
        "text", url
    )
    root.append(window)
    return etree.tostring(root, encoding="unicode")


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    replay.transitions["reels", "More options"] = "reel-menu"
    replay.transitions["reel-menu", "Copy link "] = "copied"
    original = replay.dump_hierarchy

    def read():
        value = original()
        if replay.screen == "copied":
            replay.screen = "reels"
        return value

    replay.dump_hierarchy = read
    return replay, browser, browser.observe()


@pytest.mark.parametrize(
    "url,native_id",
    [
        ("https://www.facebook.com/reel/123456789/", "123456789"),
        ("https://www.facebook.com/share/r/AbCdE/", None),
    ],
)
def test_fresh_native_receipt_and_return_preserve_local_identity(
    running, url, native_id
):
    replay, browser, observation = running
    replay.screens["copied"] = copied(url)
    reference = browser.copy_link(observation)
    assert reference.native_post_id == native_id
    assert reference.source_key == observation.source_key
    restored = browser.observe()
    assert restored.identity == observation.identity
    assert restored.post_url == reference.url


def test_discarded_decision_about_another_post_keeps_the_copied_link(running):
    replay, browser, observation = running
    replay.screens["copied"] = copied("https://www.facebook.com/reel/123456789/")
    reference = browser.copy_link(observation)
    with pytest.raises(InteractionError, match="does not refer to the current post"):
        browser.act("like", replace(observation, source_key="another post"))
    assert browser.browsing_valid
    assert browser.observe().post_url == reference.url


def test_stale_receipt_refuses_before_copy(running):
    replay, browser, observation = running
    root = etree.fromstring(xml("reel-menu").encode())
    root.append(
        etree.fromstring(copied("https://www.facebook.com/reel/123456789/").encode())[
            -1
        ]
    )
    replay.screens["reel-menu"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError):
        browser.copy_link(observation)
    assert "Copy link " not in replay.taps


@pytest.mark.parametrize(
    "url",
    [
        "https://facebook.com.evil.test/reel/123456789/",
        "https://www.facebook.com/profile.php?id=123456789",
    ],
)
def test_nonpost_or_wrong_host_receipt_is_not_retained(running, url):
    replay, browser, observation = running
    replay.screens["copied"] = copied(url)
    with pytest.raises((ValueError, InteractionError)):
        browser.copy_link(observation)
    assert not browser.browsing_valid


def test_clipboard_receipt_cannot_hide_source_replacement(running):
    replay, browser, observation = running
    replay.screens["copied"] = copied("https://www.facebook.com/reel/123456789/")
    original = replay.dump_hierarchy

    def read():
        was_copied = replay.screen == "copied"
        value = original()
        if was_copied:
            replay.screens["reels"] = xml("reels").replace(
                "Fixture Creator", "Different Creator"
            )
        return value

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.copy_link(observation)
    assert not browser.browsing_valid


def test_occluded_receipt_cannot_supply_link_evidence(running):
    replay, browser, observation = running
    root = etree.fromstring(copied("https://www.facebook.com/reel/123456789/").encode())
    etree.SubElement(
        root,
        "node",
        package="com.android.systemui",
        **{"class": "android.widget.FrameLayout", "bounds": root[-1].get("bounds")},
    )
    replay.screens["copied"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError):
        browser.copy_link(observation)
    assert not browser.browsing_valid


def test_first_copy_introduction_is_acknowledged_before_fresh_receipt(running):
    replay, browser, observation = running
    replay.transitions["reel-menu", "Copy link "] = "copy-introduction"
    replay.transitions["copy-introduction", "Ok, sounds good"] = "copied"
    replay.screens["copied"] = copied("https://www.facebook.com/share/r/FixtureRef/")
    reference = browser.copy_link(observation)
    assert reference.native_post_id is None
    assert replay.taps.count("Ok, sounds good") == 1


@pytest.mark.parametrize("collapsed", [False, True])
def test_home_link_expands_native_options_and_verifies_source_return(
    monkeypatch, collapsed
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    if collapsed:
        replay.screens["home"] = xml("home-image")
        replay.next_scroll = "home-image-advanced"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    if collapsed:
        browser.advance()
    origin = replay.screen
    source = browser.observe()
    menu = next(
        label
        for label in source.post_context["available_actions"]
        if label.startswith("More options for ")
    )
    replay.transitions[origin, menu] = "home-quick-menu"
    replay.transitions["home-quick-menu", "More options "] = "home-expanded-menu"
    replay.transitions["home-expanded-menu", "Copy link "] = "copied-home"
    replay.returns.update(
        {"home-expanded-menu": "home-quick-menu", "home-quick-menu": origin}
    )
    root = etree.fromstring(
        copied("https://www.facebook.com/share/p/FixtureLink/").encode()
    )
    root.replace(root[0], etree.fromstring(replay.dump_hierarchy().encode())[0])
    replay.screens["copied-home"] = etree.tostring(root, encoding="unicode")
    original = replay.dump_hierarchy

    def read():
        value = original()
        if replay.screen == "copied-home":
            replay.screen = "home-expanded-menu"
        return value

    replay.dump_hierarchy = read
    reference = browser.copy_link(source)
    assert reference.native_post_id is None
    assert browser.observe().identity == source.identity
    assert replay.taps.count("Copy link ") == 1
