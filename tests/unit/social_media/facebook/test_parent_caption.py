"""Home parent-caption taps require safe geometry before native expansion."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running
from unit.social_media.facebook.test_inline_collapse_top import (
    running as linked_caption,
)

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import InteractionError, Status


def test_explicit_more_cannot_bypass_known_unsafe_caption_preflight(monkeypatch):
    replay, browser, _ = running(
        monkeypatch, xml("home-explicit-more-unsafe-collapsed")
    )
    if browser.observe().author_display_name != "Fixture Explicit Creator":
        browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Explicit Creator"
    assert "more" in source.post_context["available_actions"]
    assert source.post_context["caption_expansion_target"] is None
    replay.transitions["captured-home", "more"] = "home-explicit-more-unsafe-expanded"
    replay.taps.clear()
    replay.gestures.clear()
    coverage = Coverage()
    with pytest.raises(
        InteractionError, match="Home caption has no safe expansion target"
    ) as error:
        check_caption(browser, source, coverage=coverage)
    assert error.value.result.status == Status.UNSUPPORTED
    assert not replay.taps and not replay.gestures
    assert replay.screen == "captured-home"
    assert not browser.browsing_valid
    assert coverage.missing({"read_more", "long_caption"}) == [
        "long_caption",
        "read_more",
    ]


def test_captured_unexposed_mentions_refuse_before_parent_expansion(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-parent-mention-collapsed"))
    if browser.observe().author_display_name != "Fixture Creator":
        browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Creator"
    assert source.post_context["caption_collapse_target"] is None
    assert "more" not in source.post_context["available_actions"]
    label = next(
        c for c in source.post_context["available_actions"] if c.endswith("… more")
    )
    replay.transitions["captured-home", label] = "home-parent-mention-expanded"
    replay.taps.clear()
    replay.gestures.clear()
    with pytest.raises(
        InteractionError, match="Home caption has no safe expansion target"
    ) as error:
        browser.read_more(source)
    assert error.value.result.status == Status.UNSUPPORTED
    assert replay.taps == []
    assert replay.gestures == []
    assert replay.screen == "captured-home"
    assert not browser.browsing_valid


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_parent_expansion_stays_above_known_competing_link(monkeypatch, seed):
    replay, browser, _, collapse_points = linked_caption(monkeypatch, seed)
    root = etree.fromstring(replay.screens["collapsed"].encode())
    # Synthetic competing link replaces the exposed more control in the native source.
    more = root.xpath('.//*[@class="android.widget.Button" and @text="more"]')[-1]
    more.set("text", "native")
    more.set("content-desc", "native")
    replay.screens["collapsed"] = etree.tostring(root, encoding="unicode")
    source = browser.observe()
    region = source.post_context["caption_collapse_target"]
    assert region[0] == 33 and region[1] == 2133 and region[3] == 2165
    assert region[2] <= 858  # The native competing control starts in this column.
    assert "more" not in source.post_context["available_actions"]
    label = next(
        c for c in source.post_context["available_actions"] if c.endswith("… more")
    )
    replay.transitions["collapsed", label] = "expanded"
    click = replay.click
    expansion_points = []

    def tap(x, y):
        if replay.screen == "collapsed":
            expansion_points.append((x, y))
        click(x, y)

    replay.click = tap
    report = browser.read_more(source)
    assert report["expanded"] and report["text_complete"]
    assert browser.observe().identity == source.identity
    assert len(expansion_points) == len(collapse_points) == 1
    assert all(33 <= x < 858 and 2133 <= y < 2165 for x, y in expansion_points)
    assert "native" not in replay.taps


def test_owned_more_overhang_is_safe_only_for_expansion():
    from taktik.core.social_media.facebook.ui.screen import read_screen

    screen = read_screen(xml("inline-caption-collapsed"), (1080, 2340))
    source = next(p for p in screen.posts if p.caption == "CAPTURED CAPTION")
    assert source.context["caption_expansion_target"] == (33, 1918, 1047, 1983)
    assert source.context["caption_collapse_target"] is None


@pytest.mark.parametrize(
    "defect",
    [
        "foreign",
        "disabled",
        "hidden",
        "wrong_class",
        "nested_control",
        "duplicate",
        "outside",
        "missing_geometry",
    ],
)
def test_unknown_more_cannot_exempt_invalid_caption_geometry(defect):
    from copy import deepcopy

    from taktik.core.social_media.facebook.ui.screen import read_screen

    root = etree.fromstring(xml("inline-caption-collapsed").encode())
    more = root.xpath('.//*[@class="android.widget.Button" and @text="more"]')[0]
    if defect == "duplicate":
        more.addnext(deepcopy(more))
    elif defect == "nested_control":
        more.append(deepcopy(more))
    else:
        attr, value = {
            "foreign": ("package", "com.example.foreign"),
            "disabled": ("enabled", "false"),
            "hidden": ("visible-to-user", "false"),
            "wrong_class": ("class", "android.view.ViewGroup"),
            "outside": ("bounds", "[390,1800][492,1852]"),
            "missing_geometry": ("bounds", "unknown"),
        }[defect]
        more.set(attr, value)
    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert all(p.context.get("caption_expansion_target") is None for p in screen.posts)
