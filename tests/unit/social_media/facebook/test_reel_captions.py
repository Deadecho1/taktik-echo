"""Native short-caption expansion through the public browser and real Phone."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


def run_caption(monkeypatch, expanded):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml("reel-short-caption-collapsed")
    replay.screens["expanded"] = expanded
    replay.transitions["reels", "Short caption"] = "expanded"
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    return replay, browser, browser.observe()


def test_native_short_caption_expansion_preserves_unknown_completeness(monkeypatch):
    replay, browser, source = run_caption(
        monkeypatch, xml("reel-short-caption-expanded")
    )
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage)
    assert report["expanded"] is True
    assert report["text_complete"] is None
    assert report["accessibility_text"] == "Short caption"
    assert browser.observe().identity == source.identity
    assert replay.taps.count("Short caption") == 1
    assert not coverage.missing({"read_more"})
    assert coverage.missing({"long_caption"}) == ["long_caption"]


@pytest.mark.parametrize(
    "variant",
    [
        "unchanged",
        "shift_only",
        "date_outside_caption",
        "hidden_date",
        "hidden_parent",
        "foreign_ancestor",
        "disabled_ancestor",
        "labeled_parent",
        "foreign_date",
        "disabled_date",
        "clickable_date",
        "covered_date",
        "clipped_date",
        "unknown_label",
        "extra_child",
        "wrong_author",
        "changed_caption",
    ],
)
def test_short_caption_refuses_unverified_expansion(monkeypatch, variant):
    root = etree.fromstring(xml("reel-short-caption-expanded").encode())
    caption = root.xpath(
        './/*[@class="android.widget.Button" and @content-desc="Short caption"]'
    )[0]
    group = caption.getparent()
    date = group[1]
    if variant == "unchanged":
        root = etree.fromstring(xml("reel-short-caption-collapsed").encode())
    elif variant == "shift_only":
        group.remove(date)
    elif variant == "date_outside_caption":
        group.remove(date)
        group.getparent().append(date)
    elif variant == "hidden_date":
        date.set("visible-to-user", "false")
    elif variant == "hidden_parent":
        group.set("visible-to-user", "false")
    elif variant == "foreign_ancestor":
        group.getparent().set("package", "other.app")
    elif variant == "disabled_ancestor":
        group.getparent().set("enabled", "false")
    elif variant == "labeled_parent":
        group.set("content-desc", "Unrelated module")
    elif variant == "foreign_date":
        date.set("package", "other.app")
    elif variant == "disabled_date":
        date.set("enabled", "false")
    elif variant == "clickable_date":
        date.set("clickable", "true")
    elif variant == "covered_date":
        cover = deepcopy(date)
        cover.set("class", "android.widget.FrameLayout")
        cover.set("content-desc", "overlay")
        cover.set("text", "overlay")
        cover.set("drawing-order", "99")
        group.append(cover)
    elif variant == "clipped_date":
        date.set("bounds", "[33,1923][242,2010]")
    elif variant == "unknown_label":
        date.set("text", "Sponsored")
        date.set("content-desc", "Sponsored")
    elif variant == "extra_child":
        group.append(deepcopy(date))
    elif variant in {"wrong_author", "changed_caption"}:
        old, new = (
            ("Fixture Short Creator", "Different Creator")
            if variant == "wrong_author"
            else ("Short caption", "Different caption")
        )
        root = etree.fromstring(
            etree.tostring(root).replace(old.encode(), new.encode())
        )
    replay, browser, source = run_caption(
        monkeypatch, etree.tostring(root, encoding="unicode")
    )
    with pytest.raises(InteractionError):
        browser.read_more(source)
    assert replay.taps.count("Short caption") == 1
    assert not browser.browsing_valid


def test_native_multiline_caption_height_growth_still_verifies(monkeypatch):
    from taktik.core.social_media.facebook.ui.screen import read_screen

    replay, browser, _ = run_caption(monkeypatch, xml("reel-details"))
    replay.screens["reels"] = xml("reels")
    browser.recover()
    source = browser.observe()
    target = read_screen(xml("reels"), (1080, 2340)).posts[0].context["caption_target"]
    replay.transitions["reels", target] = "expanded"
    report = browser.read_more(source)
    assert report["expanded"] is True
    assert report["text_complete"] is None
    assert browser.observe().identity == source.identity
    assert replay.taps.count(target) == 1


def test_existing_date_does_not_credit_more_container_growth(monkeypatch):
    original = xml("reel-short-caption-expanded")
    root = etree.fromstring(original.encode())
    caption = root.xpath(
        './/*[@class="android.widget.Button" and @content-desc="Short caption"]'
    )[0]
    caption.getparent().set("bounds", "[33,1820][904,1984]")
    replay, browser, _ = run_caption(
        monkeypatch, etree.tostring(root, encoding="unicode")
    )
    replay.screens["reels"] = original
    browser.recover()
    source = browser.observe()
    with pytest.raises(InteractionError):
        browser.read_more(source)
    assert replay.taps.count("Short caption") == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize("age", ["1 week ago", "2 days ago"])
def test_relative_publication_age_can_verify_short_caption_expansion(monkeypatch, age):
    # Synthetic short-caption variants of the separately captured relative-age label.
    expanded = xml("reel-short-caption-expanded").replace("September 18", age)
    replay, browser, source = run_caption(monkeypatch, expanded)
    report = browser.read_more(source)
    assert report["expanded"] is True
    assert report["text_complete"] is None
    assert browser.observe().identity == source.identity
    assert replay.taps.count("Short caption") == 1


def test_captured_relative_publication_date_remains_scoped_metadata():
    from taktik.core.social_media.facebook.ui.screen import read_screen

    post = read_screen(xml("reel-caption-relative-date"), (1080, 2340)).posts[0]
    assert post.context["caption_details"]["publication_date"] == "1 week ago"
    assert post.caption_complete is None
    assert "1 week ago" not in post.context["accessibility_caption"]


CAPTION = "Short caption ☺️..✨"


def running(monkeypatch, expanded, *, seed=1):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["reels"] = xml("reel-translated-caption-collapsed")
    replay.screens["expanded"] = expanded
    replay.transitions["reels", CAPTION] = "expanded"
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, browser.observe()


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_native_translation_caption_expands_without_reading_credit(monkeypatch, seed):
    replay, browser, source = running(
        monkeypatch, xml("reel-translated-caption-expanded"), seed=seed
    )
    try:
        coverage = Coverage()
        report = check_caption(browser, source, coverage=coverage)
        assert report["expanded"] is True
        assert report["text_complete"] is None
        assert report["accessibility_text"] == CAPTION
        assert browser.observe().identity == source.identity
        assert replay.taps == [CAPTION]
        assert not replay.gestures
        assert not coverage.missing({"read_more"})
        assert coverage.missing({"long_caption"}) == ["long_caption"]
    finally:
        replay.phone.close().require()


def test_translation_and_date_remain_caption_metadata():
    before, after = [
        read_screen(xml("reel-translated-caption-" + state), (1080, 2340)).posts[0]
        for state in ("collapsed", "expanded")
    ]
    assert before.context["caption_details"]["publication_date"] is None
    assert after.context["caption_details"]["publication_date"] == "2 weeks ago"
    assert before.caption_complete is after.caption_complete is None
    assert before.context["accessibility_caption"] == CAPTION
    assert after.context["accessibility_caption"] == CAPTION


@pytest.mark.parametrize(
    "variant",
    [
        "unchanged",
        "no_date",
        "date_already_present",
        "unknown_translation",
        "unknown_child",
        "extra_child",
        "extra_translation",
        "hidden_translation",
        "disabled_translation",
        "foreign_translation",
        "nonclickable_translation",
        "hidden_child",
        "disabled_child",
        "foreign_child",
        "clickable_child",
        "translation_overlaps_date",
        "child_outside_translation",
        "translation_outside_group",
        "translation_moved",
        "translation_disappeared",
        "date_above_caption",
        "caption_changed",
    ],
)
def test_translated_caption_refuses_ambiguous_expansion(monkeypatch, variant):
    root = etree.fromstring(xml("reel-translated-caption-expanded").encode())
    caption = root.xpath(
        './/*[@class="android.widget.Button" and @content-desc=$label]', label=CAPTION
    )[0]
    group = caption.getparent()
    date, translation = group[1:]
    child = translation[0]
    if variant == "unchanged":
        root = etree.fromstring(xml("reel-translated-caption-collapsed").encode())
    elif variant == "no_date":
        group.remove(date)
    elif variant == "unknown_translation":
        translation.set("content-desc", "See original")
    elif variant == "unknown_child":
        child.set("text", "Unknown translation")
    elif variant == "extra_child":
        translation.append(deepcopy(child))
    elif variant == "extra_translation":
        group.append(deepcopy(translation))
    elif variant in {"hidden_translation", "hidden_child"}:
        (translation if variant.endswith("translation") else child).set(
            "visible-to-user", "false"
        )
    elif variant in {"disabled_translation", "disabled_child"}:
        (translation if variant.endswith("translation") else child).set(
            "enabled", "false"
        )
    elif variant in {"foreign_translation", "foreign_child"}:
        (translation if variant.endswith("translation") else child).set(
            "package", "other.app"
        )
    elif variant == "nonclickable_translation":
        translation.set("clickable", "false")
    elif variant == "clickable_child":
        child.set("clickable", "true")
    elif variant == "translation_overlaps_date":
        translation.set("bounds", "[33,1880][343,1991]")
    elif variant == "child_outside_translation":
        child.set("bounds", "[77,1958][400,1990]")
    elif variant == "translation_outside_group":
        translation.set("bounds", "[33,1958][920,1991]")
    elif variant == "translation_moved":
        translation.set("bounds", "[33,1950][343,1991]")
    elif variant == "translation_disappeared":
        group.remove(translation)
    elif variant == "date_above_caption":
        date.set("bounds", "[33,1780][219,1819]")
    elif variant == "caption_changed":
        caption.set("content-desc", "Different caption")
    replay, browser, source = running(
        monkeypatch, etree.tostring(root, encoding="unicode")
    )
    try:
        if variant == "date_already_present":
            replay.screens["reels"] = xml("reel-translated-caption-expanded")
            browser.recover()
            source = browser.observe()
            replay.taps.clear()
        with pytest.raises(InteractionError):
            browser.read_more(source)
        assert replay.taps == [CAPTION]
        assert not browser.browsing_valid
    finally:
        replay.phone.close().require()
