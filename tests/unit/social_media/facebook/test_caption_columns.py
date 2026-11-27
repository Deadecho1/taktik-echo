"""Native hashtag Search was opened above a link's declared rectangle."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_inline_collapse_top import startup_chrome

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.ui.geometry import intersection
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.captions import inline_collapse_target
from taktik.core.social_media.facebook.ui.screen import read_screen


def test_collapse_target_excludes_the_native_failed_tap():
    screen = read_screen(xml("home-collapse-column-readable"), (1080, 2340))
    assert len(screen.posts) == 1
    post = screen.posts[0]
    assert post.observable and post.caption_complete
    region = post.context.get("caption_collapse_target")
    x, y = 290, 1769
    assert region is None or not (
        region[0] <= x < region[2] and region[1] <= y < region[3]
    )


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_native_diagnostic_caption_returns_outside_link_columns(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    raw = xml("home-collapse-column-probe-collapsed")
    replay.screens["captured-home"] = startup_chrome(raw)
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "captured-home"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    replay.screens["captured-home"] = raw
    browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Column Creator"
    replay.screens["expanded"] = xml("home-collapse-column-probe-expanded")
    replay.screens["restored"] = xml("home-collapse-column-probe-restored")
    replay.transitions["captured-home", "more"] = "expanded"
    original_click = replay.click
    points = []

    def click(x, y):
        if replay.screen == "expanded":
            points.append((x, y))
            # Captured diagnostic narrowed to this column and returned the source.
            assert 856 <= x < 1047 and 2058 <= y < 2090
            replay.screen = "restored"
        else:
            original_click(x, y)

    replay.click = click
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage)
    assert report["expanded"] and report["text_complete"]
    assert report["scrolls"] == 0 and len(points) == 1
    assert browser.observe().identity == source.identity


@pytest.mark.parametrize("variant", ["full_width", "narrow_gap", "overlay"])
def test_no_collapse_column_when_native_links_or_overlay_fill_it(variant):
    root = etree.fromstring(xml("home-collapse-column-readable").encode())
    caption = next(
        n
        for n in root.iter("node")
        if n.get("text", "").startswith("A fixture leading sentence")
    )
    if variant != "overlay":
        caption[0].set(
            "bounds", f"[33,1799][{1047 if variant == 'full_width' else 1030},1858]"
        )
    window = next(n for n in root if n.get("package") == "com.facebook.katana")
    overlays = [(399, 1752, 1047, 1784)] if variant == "overlay" else []
    target = inline_collapse_target(window, caption, (0, 136, 1080, 2274), overlays)
    assert target is None


def test_all_native_link_columns_are_excluded_from_collapse():
    screen = read_screen(xml("home-collapse-column-readable"), (1080, 2340))
    post = screen.posts[0]
    region = post.context["caption_collapse_target"]
    assert region is not None
    links = [c for c in post.controls if c.label.startswith("#")]
    assert len(links) == 3
    for link in links:
        assert (
            intersection(region, (link.bounds[0], region[1], link.bounds[2], region[3]))
            is None
        )
