"""Actual captured source movement through public comments inspection and real Phone."""

import pytest

from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

from ...replay import Replay, with_home_chrome, xml
from ...test_browser import ACCOUNT


@pytest.fixture
def entry(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    before = xml("home-comments-entry-0")
    replay.screens["entry-start"] = with_home_chrome(before)
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "entry-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        replay.screens["entry-start"] = before
        browser.advance()
        source = browser.observe()
        assert source.author_display_name == "Photo Source"
        assert source.media_type == "image"
        replay.taps.clear()
        replay.gestures.clear()
        frames = iter(f"home-comments-entry-{i}" for i in range(1, 5))
        original = replay.swipe_points

        def scroll(points, duration):
            replay.next_scroll = next(frames)
            original(points, duration)

        replay.swipe_points = scroll
        replay.transitions["home-comments-entry-4", "Comment, 220 comments"] = (
            "comments-close-entry"
        )
        replay.transitions["comments-close-entry", "Close"] = "home-comments-entry-4"
        yield replay, browser, source
    finally:
        replay.phone.close().require()


def test_captured_four_scroll_entry_retains_original_public_occurrence(entry):
    replay, browser, source = entry
    report = browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=4)
    assert report["entry_scrolls"] == 4
    assert report["entry_movements"] == [-313.0, -343.0, -323.0, -344.0]
    assert report["scrolls"] == 0 and report["complete"] is False
    assert report["source_key"] == source.source_key
    assert browser.observe(previous=source).identity == source.identity
    assert replay.taps == ["Comment, 220 comments", "Close"]
    assert len(replay.gestures) == 4


@pytest.mark.parametrize("limit", [0, 1, 3])
def test_entry_budget_does_not_change_comment_scroll_budget(entry, limit):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = entry
    with pytest.raises(
        InteractionError, match="missing or ambiguous|entry framing limit"
    ):
        browser.inspect_thread(source, max_scrolls=8, max_entry_scrolls=limit)
    assert len(replay.gestures) == limit and not replay.taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("limit", [True, False, -1, 9, 1.5, "4", None])
def test_invalid_entry_budget_has_no_input(entry, limit):
    replay, browser, source = entry
    with pytest.raises(ValueError, match="entry scrolls"):
        browser.inspect_thread(source, max_entry_scrolls=limit)
    assert not replay.gestures and not replay.taps


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("Photo Source", "Changed Source"),
        ("6d•Shared with: Public", "6d•Shared with: Friends"),
        ("Mountain landscape ....", "A changed caption ...."),
        ("[165,1590][407,1638]", "[165,1591][407,1639]"),
        ("[33,1731][1047,1796]", "[33,1732][1047,1797]"),
        ("[165,1650][267,1689]", "[165,1651][267,1690]"),
        ('content-desc="Photo"', 'content-desc="Play video"'),
    ],
    ids=[
        "source",
        "audience",
        "caption",
        "author_motion",
        "caption_motion",
        "metadata_motion",
        "media_kind",
    ],
)
def test_movement_cannot_replace_or_reflow_the_selected_source(entry, old, new):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = entry
    original = xml("home-comments-entry-1")
    assert old in original
    replay.screens["home-comments-entry-1"] = original.replace(old, new)
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_entry_scrolls=4)
    assert len(replay.gestures) == 1 and not replay.taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("movement", [None, 0, -2, -312, -313.5])
def test_independent_motion_remains_required(entry, monkeypatch, movement):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = entry
    monkeypatch.setattr(
        "taktik.core.social_media.facebook.services.browsing.inspection.motion",
        lambda *_: movement,
    )
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_entry_scrolls=4)
    assert len(replay.gestures) == 1 and not replay.taps


@pytest.mark.parametrize(
    "mode",
    [
        "disabled",
        "ancestor_disabled",
        "hidden",
        "duplicate",
        "clipped",
        "changed_label",
        "moved",
        "changed_header",
    ],
)
def test_fresh_native_entry_control_must_keep_exact_ownership(entry, mode):
    from lxml import etree

    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = entry
    original = replay.dump_hierarchy
    final_reads = 0

    def read():
        nonlocal final_reads
        raw = original()
        if replay.screen != "home-comments-entry-4":
            return raw
        final_reads += 1
        if final_reads == 1:
            return raw
        root = etree.fromstring(raw.encode())
        node = root.xpath('.//*[@content-desc="Comment, 220 comments"]')[0]
        if mode == "disabled":
            node.set("enabled", "false")
        elif mode == "ancestor_disabled":
            node.getparent().set("enabled", "false")
        elif mode == "hidden":
            node.set("visible-to-user", "false")
        elif mode == "duplicate":
            node.getparent().append(etree.fromstring(etree.tostring(node)))
        elif mode == "clipped":
            node.set("bounds", "[222,2230][431,2330]")
        elif mode == "moved":
            node.set("bounds", "[222,2138][431,2258]")
        elif mode == "changed_label":
            node.set("content-desc", "Comment, 221 comments")
        else:
            return raw.replace("6d•Shared with: Public", "5d•Shared with: Public")
        return etree.tostring(root, encoding="unicode")

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_entry_scrolls=4)
    assert len(replay.gestures) == 4 and not replay.taps
    assert not browser.browsing_valid


def test_uncertain_framing_is_never_repeated(entry):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = entry
    attempts = []

    def uncertain(points, duration):
        attempts.append(points)
        return False

    replay.swipe_points = uncertain
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_entry_scrolls=4)
    assert len(attempts) == 1 and not replay.taps
    assert not browser.browsing_valid


def test_captured_final_header_geometry_and_no_screenshot(entry):
    from taktik.core.social_media.facebook.ui.screen import read_screen

    replay, browser, source = entry
    calls = []
    replay.screenshot = lambda: calls.append("unexpected_capture")
    browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=8)
    after = read_screen(replay.dump_hierarchy(), (1080, 2340))
    post = next(p for p in after.posts if p.content_key == source.source_key)
    assert post.author.bounds == (165, 580, 407, 628)
    assert post.bounds == (0, 545, 1080, 2258)
    assert len(replay.gestures) == 4 and not calls


@pytest.mark.parametrize("mode", ["duplicate_source", "cover", "clipped_header"])
def test_movement_refuses_ambiguous_covered_or_clipped_source(entry, mode):
    from lxml import etree

    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = entry
    root = etree.fromstring(xml("home-comments-entry-1").encode())
    if mode == "cover":
        covered = etree.fromstring(xml("system-shade-only").encode())
        root.append(covered[0])
    elif mode == "duplicate_source":
        node = root.xpath('.//*[@content-desc="More options for Photo Source’s post"]')[
            0
        ]
        card = node.getparent().getparent()
        while card.get("bounds") != "[0,1555][1080,2340]":
            card = card.getparent()
        card.getparent().append(etree.fromstring(etree.tostring(card)))
    else:
        node = root.xpath('.//*[@text="Photo Source"]')[0]
        node.set("bounds", "[165,136][407,170]")
    replay.screens["home-comments-entry-1"] = etree.tostring(root, encoding="unicode")
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_entry_scrolls=4)
    assert len(replay.gestures) == 1 and not replay.taps
    assert not browser.browsing_valid


@pytest.mark.parametrize("mode", ["cancel", "deadline", "pin", "foreground"])
def test_framing_keeps_phone_lifecycle_gates(entry, mode):
    from taktik.core.shared.phone_interaction import (
        InteractionCancelled,
        InteractionError,
    )

    replay, browser, source = entry
    original = replay.swipe_points

    def interrupt(points, duration):
        original(points, duration)
        if mode == "cancel":
            replay.phone.configure(cancelled=lambda: True)
        elif mode == "deadline":
            replay.phone.configure(deadline=0)
        elif mode == "pin":
            replay.version_code += 1
        else:
            replay.app_current = lambda: {
                "package": "com.other",
                "activity": ".MainActivity",
            }

    replay.swipe_points = interrupt
    with pytest.raises((InteractionError, InteractionCancelled)):
        browser.inspect_thread(source, max_entry_scrolls=4)
    assert len(replay.gestures) == 1 and not replay.taps
    assert not browser.browsing_valid


def test_entry_framing_discards_pre_movement_retained_reports(entry):
    replay, browser, source = entry
    browser.read_more(source, max_scrolls=0)
    assert "text_inspection" in browser.observe(previous=source).post_context
    report = browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=4)
    returned = browser.observe(previous=source)
    assert returned.post_context["thread_inspection"] == report
    assert "text_inspection" not in returned.post_context
    assert returned.frames == []
    assert len(replay.gestures) == 4


@pytest.mark.parametrize("role", ["clickable", "checkable", "long-clickable"])
def test_fresh_independent_actionable_sibling_cannot_cover_comment(entry, role):
    from lxml import etree

    from taktik.core.shared.phone_interaction import InteractionError
    from taktik.core.social_media.facebook.ui.screen import read_screen

    replay, browser, source = entry
    original = replay.dump_hierarchy
    final_reads = 0

    def read():
        nonlocal final_reads
        raw = original()
        if replay.screen != "home-comments-entry-4":
            return raw
        final_reads += 1
        if final_reads == 1:
            return raw
        root = etree.fromstring(raw.encode())
        comment = root.xpath('.//*[@content-desc="Comment, 220 comments"]')[0]
        sibling = comment.getparent()[0]
        sibling.set("bounds", comment.get("bounds"))
        for name in ("clickable", "checkable", "long-clickable"):
            sibling.set(name, "true" if name == role else "false")
        changed = etree.tostring(root, encoding="unicode")
        screen = read_screen(changed, (1080, 2340))
        post = next(p for p in screen.posts if p.content_key == source.source_key)
        assert post.observable and post.author_display_name == "Photo Source"
        assert (
            len([c for c in post.controls if c.label == "Comment, 220 comments"]) == 1
        )
        return changed

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError, match="competing native action"):
        browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=4)
    assert len(replay.gestures) == 4 and not replay.taps


def test_owning_native_ancestor_is_not_an_independent_competitor(entry):
    from lxml import etree

    replay, browser, source = entry
    root = etree.fromstring(xml("home-comments-entry-4").encode())
    comment = root.xpath('.//*[@content-desc="Comment, 220 comments"]')[0]
    comment.getparent().set("clickable", "true")
    replay.screens["home-comments-entry-4"] = etree.tostring(root, encoding="unicode")
    report = browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=4)
    assert report["entry_scrolls"] == 4
    assert replay.taps == ["Comment, 220 comments", "Close"]
    assert browser.observe(previous=source).identity == source.identity


def partial_footer_frame():
    """Simulated intermediate position derived from the captured final source card."""
    import re

    from lxml import etree

    root = etree.fromstring(xml("home-comments-entry-4").encode())
    card = root.xpath('.//*[@bounds="[0,545][1080,2258]"]')[0]
    while card.getparent().get("class") != "androidx.recyclerview.widget.RecyclerView":
        card = card.getparent()
    for node in card.iter("node"):
        rect = node.get("bounds")
        if rect:
            node.set(
                "bounds", re.sub(r",(\d+)\]", lambda m: f",{int(m[1]) + 60}]", rect)
            )
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize("limit", [4, 5])
def test_partial_footer_continues_until_comment_is_fully_exposed(entry, limit):
    from taktik.core.social_media.facebook.services.browsing.navigation import motion
    from taktik.core.social_media.facebook.ui.screen import read_screen

    replay, browser, source = entry
    partial = partial_footer_frame()
    before, middle, after = [
        read_screen(raw, (1080, 2340))
        for raw in (xml("home-comments-entry-3"), partial, xml("home-comments-entry-4"))
    ]
    assert motion(before, middle) == -284.0
    assert motion(middle, after) == -60.0
    post = next(p for p in middle.posts if p.content_key == source.source_key)
    assert post.observable and post.author.bounds == (165, 640, 407, 688)
    assert [c.bounds for c in post.controls if c.label == "Comment, 220 comments"] == [
        (222, 2197, 431, 2274)
    ]
    assert [
        (s.bounds, s.visible) for s in post.spans if s.text == "Comment, 220 comments"
    ] == [((222, 2197, 431, 2318), False)]
    replay.screens["partial-footer"] = partial
    frames = iter(
        [
            "home-comments-entry-1",
            "home-comments-entry-2",
            "home-comments-entry-3",
            "partial-footer",
            "home-comments-entry-4",
        ]
    )

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screen = next(frames)

    replay.swipe_points = scroll
    if limit == 4:
        from taktik.core.shared.phone_interaction import InteractionError

        with pytest.raises(InteractionError, match="entry framing limit"):
            browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=limit)
        assert len(replay.gestures) == 4 and not replay.taps
        return
    report = browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=limit)
    assert report["entry_scrolls"] == 5
    assert report["entry_movements"] == [-313.0, -343.0, -323.0, -284.0, -60.0]
    assert replay.taps == ["Comment, 220 comments", "Close"]
    assert browser.observe(previous=source).identity == source.identity


@pytest.mark.parametrize("mode", ["duplicate_control", "ambiguous_span", "covered"])
def test_partial_footer_never_converts_ambiguity_or_cover_into_framing(entry, mode):
    from lxml import etree

    from taktik.core.shared.phone_interaction import InteractionError
    from taktik.core.social_media.facebook.ui.screen import read_screen

    replay, browser, source = entry
    root = etree.fromstring(partial_footer_frame().encode())
    comment = root.xpath('.//*[@content-desc="Comment, 220 comments"]')[0]
    extra = etree.fromstring(etree.tostring(comment))
    if mode == "ambiguous_span":
        extra.set("clickable", "false")
    elif mode == "covered":
        extra.set("class", "android.widget.FrameLayout")
        extra.set("content-desc", "Independent overlay")
        extra.set("bounds", "[320,2197][431,2318]")
        for child in list(extra):
            extra.remove(child)
    extra.set("drawing-order", "99")
    comment.getparent().append(extra)
    raw = etree.tostring(root, encoding="unicode")
    parsed = read_screen(raw, (1080, 2340))
    if mode == "covered":
        assert parsed.kind == "unsupported" and "layer" in parsed.reason
    else:
        assert any(
            p.observable and p.content_key == source.source_key for p in parsed.posts
        )
    replay.screens["home-comments-entry-4"] = raw
    with pytest.raises(InteractionError):
        browser.inspect_thread(source, max_scrolls=0, max_entry_scrolls=5)
    assert len(replay.gestures) == 4 and not replay.taps
