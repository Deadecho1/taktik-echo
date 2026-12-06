"""Native hashtag Search was opened above a link's declared rectangle."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_inline_collapse_top import startup_chrome

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import InteractionError, Status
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


@pytest.mark.parametrize("seed", [1, 3, 6])
@pytest.mark.parametrize("changed_source", [False, True])
def test_new_full_width_link_requires_recovery_without_caption_credit(
    monkeypatch, seed, changed_source
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    raw = xml("home-full-width-link-collapsed")
    replay.screens["captured"] = startup_chrome(raw)
    replay.screens["expanded"] = xml("home-full-width-link-expanded")
    replay.screens["readable"] = xml("home-full-width-link-readable")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "captured"
    replay.transitions["captured", "more"] = "expanded"
    replay.next_scroll = "readable"
    original_read = replay.dump_hierarchy
    readable_reads = 0

    def read():
        nonlocal readable_reads
        raw = original_read()
        if replay.screen == "readable":
            readable_reads += 1
            if changed_source and readable_reads > 1:
                raw = raw.replace("Fixture Caption Creator", "Different Creator")
        return raw

    replay.dump_hierarchy = read
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        replay.screens["captured"] = raw
        browser.advance()
        source = browser.observe()
        assert source.author_display_name == "Fixture Caption Creator"
        replay.taps.clear()
        replay.gestures.clear()
        coverage = Coverage()
        with pytest.raises(InteractionError) as error:
            check_caption(browser, source, coverage=coverage)
        assert error.value.result.status == (
            Status.FAILED if changed_source else Status.UNSUPPORTED
        )
        assert str(error.value) == (
            "Expanded caption changed before native collapse."
            if changed_source
            else "No safe native expanded-caption collapse target."
        )
        assert replay.taps == ["more"] and len(replay.gestures) == 1
        assert not browser.browsing_valid
        assert coverage.missing({"read_more", "long_caption"}) == [
            "long_caption",
            "read_more",
        ]
        with pytest.raises(InteractionError):
            browser.observe(previous=source)
        assert replay.taps == ["more"]
        # Recovery startup is synthetic; it grants a new occurrence, not source return.
        replay.screen = "home"
        del replay.transitions["own-profile", "Home, tab 1 of 6"]
        browser.recover()
        current = browser.observe()
        assert browser.browsing_valid and current.identity != source.identity
        assert "text_inspection" not in current.post_context
        assert "More profile settings" in replay.taps
        with pytest.raises(
            InteractionError, match="does not refer to the current post"
        ):
            browser.read_more(source)
        assert browser.browsing_valid
    finally:
        replay.phone.close().require()
