"""Public bounded inspection and source return over captured native screens."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_inline_collapse_top import startup_chrome

from scripts.eval.facebook_validation import Coverage, check_caption, check_media
from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def running(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    browser.start(ACCOUNT, "home")
    return replay, browser, browser.observe()


def test_native_detail_read_and_return_retains_outer_source(running):
    replay, browser, source = running
    replay.transitions["home", "more"] = "home-expanded"
    replay.returns["home-expanded"] = "home"
    report = browser.read_more(source)
    assert report["text_complete"] is True
    assert report["original_text_complete"] is False
    assert report["reading_viewports"] == 1
    current = browser.observe()
    assert current.identity == source.identity
    assert current.post_context["text_inspection"] == report


@pytest.mark.parametrize("max_scrolls", [0, 1])
@pytest.mark.parametrize("changed_header", [False, True, "age"])
def test_inline_caption_expands_reads_and_collapses_to_original_occurrence(
    monkeypatch, max_scrolls, changed_header
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "inline-caption-collapsed"
    replay.transitions["inline-caption-collapsed", "more"] = "inline-caption-expanded"
    replay.transitions["inline-caption-collapsed", "CAPTURED CAPTION… more"] = (
        "inline-caption-expanded"
    )
    replay.next_scroll = "inline-caption-readable"
    root = etree.fromstring(xml("inline-caption-expanded").encode())
    body = root.xpath('.//*[starts-with(@text,"CAPTURED CAPTION")]')[0].get("text")
    replay.transitions["inline-caption-expanded", body] = "inline-caption-collapsed"
    replay.transitions["inline-caption-readable", body] = (
        "inline-caption-collapsed-scrolled"
    )
    browser = FacebookBrowser(replay.phone, {"home"})
    if changed_header == "age":
        for name in (
            "inline-caption-collapsed",
            "inline-caption-expanded",
            "inline-caption-readable",
            "inline-caption-collapsed-scrolled",
        ):
            replay.screens[name] = xml(name).replace(
                "6d•Shared with: Public",
                ("13h" if name == "inline-caption-collapsed" else "14h")
                + "•Shared with: Public",
            )
        replay.screens["refreshed-collapse"] = replay.screens[
            "inline-caption-collapsed"
        ].replace("13h•Shared with: Public", "14h•Shared with: Public")
        replay.transitions["inline-caption-expanded", body] = "refreshed-collapse"
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    if changed_header is True:
        target = (
            "inline-caption-collapsed-scrolled"
            if max_scrolls
            else "inline-caption-collapsed"
        )
        expanded = (
            "inline-caption-readable" if max_scrolls else "inline-caption-expanded"
        )
        replay.screens["changed-header"] = xml(target).replace(
            "6d•Shared with: Public", "1h•Shared with: Friends"
        )
        replay.transitions[expanded, body] = "changed-header"
        with pytest.raises(InteractionError, match="restore the selected occurrence"):
            browser.read_more(source, max_scrolls=max_scrolls)
        assert not browser.browsing_valid
        return
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage, max_scrolls=max_scrolls)
    assert report["expanded"]
    assert report["scrolls"] == max_scrolls
    assert report["text_complete"] is bool(max_scrolls)
    assert report["reading_viewports"] == (1 if max_scrolls else None)
    assert browser.observe().identity == source.identity
    assert browser.observe().caption == "CAPTURED CAPTION"
    assert coverage.missing({"long_caption"}) == ["long_caption"]


@pytest.mark.parametrize("stage", ["expansion", "collapse"])
@pytest.mark.parametrize(
    "header",
    [
        "12h•Shared with: Public",
        "15h•Shared with: Public",
        "14h•Shared with: Friends",
        "14d•Shared with: Public",
        "November 27•Shared with: Public",
        "14h•Edited•Shared with: Public",
    ],
)
def test_hour_refresh_does_not_accept_other_header_changes(monkeypatch, stage, header):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    for name, age in (
        ("inline-caption-collapsed", "13h"),
        ("inline-caption-expanded", "14h"),
    ):
        replay.screens[name] = xml(name).replace(
            "6d•Shared with: Public", age + "•Shared with: Public"
        )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "inline-caption-collapsed"
    replay.transitions["inline-caption-collapsed", "CAPTURED CAPTION… more"] = (
        "inline-caption-expanded"
    )
    body = (
        read_screen(replay.screens["inline-caption-expanded"], (1080, 2340))
        .posts[0]
        .navigation_key[2][0]
    )
    replay.screens["returned"] = xml("inline-caption-collapsed").replace(
        "6d•Shared with: Public", header
    )
    replay.transitions["inline-caption-expanded", body] = "returned"
    if stage == "expansion":
        replay.screens["inline-caption-expanded"] = xml(
            "inline-caption-expanded"
        ).replace("6d•Shared with: Public", header)
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        source = browser.observe()
        replay.taps.clear()
        replay.gestures.clear()
        with pytest.raises(InteractionError):
            browser.read_more(source, max_scrolls=0)
        assert len(replay.taps) == (1 if stage == "expansion" else 2)
        assert not replay.gestures
        assert not browser.browsing_valid
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("stage", ["traversal", "collapse"])
def test_hour_refresh_cannot_reverse_to_original_time(monkeypatch, stage):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    for name, age in (
        ("inline-caption-collapsed", "13h"),
        ("inline-caption-expanded", "14h"),
        ("inline-caption-readable", "13h"),
    ):
        replay.screens[name] = xml(name).replace(
            "6d•Shared with: Public", age + "•Shared with: Public"
        )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "inline-caption-collapsed"
    replay.transitions["inline-caption-collapsed", "CAPTURED CAPTION… more"] = (
        "inline-caption-expanded"
    )
    body = (
        read_screen(replay.screens["inline-caption-expanded"], (1080, 2340))
        .posts[0]
        .navigation_key[2][0]
    )
    replay.transitions["inline-caption-expanded", body] = "inline-caption-collapsed"
    replay.next_scroll = "inline-caption-readable"
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        source = browser.observe()
        replay.taps.clear()
        replay.gestures.clear()
        with pytest.raises(
            InteractionError, match="source evidence|restore the selected occurrence"
        ):
            browser.read_more(source, max_scrolls=int(stage == "traversal"))
        assert len(replay.taps) == (1 if stage == "traversal" else 2)
        assert len(replay.gestures) == int(stage == "traversal")
        assert not browser.browsing_valid
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_native_hour_refresh_reaches_bounded_caption_traversal(monkeypatch, seed):
    class NativeTraversalReached(BaseException):
        pass

    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    raw = xml("home-age-refresh-collapsed")
    replay.screens["captured"] = startup_chrome(raw)
    replay.screens["expanded"] = xml("home-age-refresh-expanded")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "captured"
    target = next(
        c.label
        for c in read_screen(raw, (1080, 2340)).posts[-1].controls
        if c.label.endswith("… more")
    )
    replay.transitions["captured", target] = "expanded"
    replay.transitions["captured", "more"] = "expanded"
    browser = FacebookBrowser(replay.phone, {"home"})
    try:
        browser.start(ACCOUNT, "home")
        replay.screens["captured"] = raw
        browser.advance()
        source = browser.observe()
        replay.taps.clear()
        replay.gestures.clear()

        def stop_before_uncaptured_scroll(points, duration):
            raise NativeTraversalReached()

        replay.swipe_points = stop_before_uncaptured_scroll
        with pytest.raises(NativeTraversalReached):
            browser.read_more(source)
        assert len(replay.taps) == 1 and replay.taps[0] in {target, "more"}
        assert not replay.gestures
        assert not browser.browsing_valid
    finally:
        replay.phone.close().require()


def test_profile_visit_return_preserves_source(running):
    replay, browser, source = running
    replay.transitions["home", source.author_display_name] = "author-profile"
    replay.returns["author-profile"] = "home"
    report = browser.visit_profile(source)
    assert report["author_display_name"] == source.author_display_name
    assert browser.observe().identity == source.identity


@pytest.mark.parametrize("seed", [8, 10, 13, 14])
def test_reel_profile_tap_excludes_overlapping_native_metadata(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["reels"] = xml("reel-author-overlap")
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    original = replay.click
    metadata_taps = []

    def click(x, y):
        if replay.screen == "reels" and 155 <= x < 595 and 1828 <= y < 1894:
            metadata_taps.append((x, y))
            replay.screen = "reel-metadata-sheet"
        else:
            original(x, y)

    replay.click = click
    author = "Fixture Creator, Privacy setting Public. View profile"
    replay.transitions["reels", author] = "creator-following"
    replay.returns["creator-following"] = "reels"
    report = browser.visit_profile(source)
    assert report["author_display_name"] == source.author_display_name
    assert not metadata_taps
    assert browser.observe().identity == source.identity


def test_fully_covered_reel_author_refuses_without_tapping(running):
    replay, browser, _ = running
    captured = xml("reel-author-overlap").replace(
        "[155,1828][595,1894]", "[155,1796][595,1844]"
    )
    replay.screens["reels"] = captured
    browser.transition("reels")
    source = browser.observe()
    before = len(replay.taps)
    with pytest.raises(InteractionError, match="covered by other controls"):
        browser.visit_profile(source)
    assert len(replay.taps) == before
    assert not browser.browsing_valid


def test_wrong_profile_return_invalidates_browsing(running):
    replay, browser, source = running
    replay.transitions["home", source.author_display_name] = "author-profile"
    replay.returns["author-profile"] = "reels"
    with pytest.raises(InteractionError):
        browser.visit_profile(source)
    assert not browser.browsing_valid


def test_comments_remain_bounded_and_separately_attributed(running):
    replay, browser, source = running
    # This added control is synthetic; the comment screen itself is captured.
    root = etree.fromstring(xml("home").encode())
    card = (
        root.xpath('.//*[starts-with(@content-desc,"More options for ")]')[0]
        .getparent()
        .getparent()
    )
    etree.SubElement(
        card,
        "node",
        package="com.facebook.katana",
        **{
            "text": "Comment, 12 comments",
            "class": "android.widget.Button",
            "enabled": "true",
            "clickable": "true",
            "bounds": "[700,1600][1000,1690]",
        },
    )
    replay.screens["home"] = etree.tostring(root, encoding="unicode")
    replay.transitions["home", "Comment, 12 comments"] = "comments"
    replay.transitions["comments", "Close"] = "home"
    report = browser.inspect_thread(source, max_posts=1, max_scrolls=0)
    assert len(report["comments"]) == 1
    assert report["main_author"] == source.author_display_name
    assert report["comments"][0]["author_display_name"] != source.author_display_name
    assert not report["complete"]
    assert browser.observe().identity == source.identity


def test_explicit_frame_capture_invalidates_on_new_occurrence(running):
    replay, browser, _ = running
    browser.transition("reels")
    source = browser.observe()
    report = browser.inspect(source, frame_count=2, interval=0)
    assert len(report["frames"]) == 2
    assert report["view"] == "visible_source"
    assert len(browser.observe().frames) == 2
    replay.screens["next"] = xml("reels").replace("Fixture Creator", "Next Creator")
    replay.next_scroll = "next"
    browser.advance()
    assert not browser.observe().frames


@pytest.mark.parametrize("first_member", ["absent", "unindexed"])
def test_album_capture_uses_native_index_when_earlier_member_is_absent(
    monkeypatch, first_member
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    root = etree.fromstring(xml("home-album").encode())
    first = root.xpath('.//*[@content-desc="Photo 1 of 21, expand photo"]')[0]
    if first_member == "absent":
        first.getparent().remove(first)
    else:
        first.set("content-desc", "Photo")
    replay.screens["album-start"] = with_home_chrome(
        etree.tostring(root, encoding="unicode")
    )
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    assert source.media_type == "album"
    assert source.post_context["media"][0]["index"] == 1
    report = check_media(browser, source, coverage=Coverage(), index=1)
    assert report["index"] == 1
    assert report["total"] == 21
    assert report["crop"][0] == 544
    assert browser.observe().identity == source.identity
    with pytest.raises(InteractionError, match="index is unavailable"):
        browser.inspect(source, index=0)


def test_conflicting_album_evidence_does_not_reclassify_unknown_photo(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    captured = (
        xml("home-album-scrolled")
        .replace("Photo 1 of 21, expand photo", "Photo")
        .replace("Photo 3 of 21, expand photo", "Photo 3 of 22, expand photo")
    )
    replay.screens["album-start"] = with_home_chrome(captured)
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "album-start"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    source = browser.observe()
    with pytest.raises(InteractionError, match="index is unavailable"):
        browser.inspect(source, index=0)


def test_reel_comment_entry_uses_count_label_and_returns_to_reel(running):
    replay, browser, _ = running
    replay.screens["reels"] = xml("reel-unliked")
    browser.transition("reels")
    source = browser.observe()
    label = next(
        c for c in source.post_context["available_actions"] if c.endswith(" comments")
    )
    replay.transitions["reels", label] = "comments"
    replay.transitions["comments", "Close"] = "reels"
    report = browser.inspect_thread(source, max_posts=1, max_scrolls=0)
    assert len(report["comments"]) == 1
    assert browser.observe().identity == source.identity


def test_reel_comment_sheet_without_close_reads_authors_and_returns_via_back(running):
    replay, browser, _ = running
    replay.screens["reels"] = xml("reel-unliked")
    browser.transition("reels")
    source = browser.observe()
    label = next(
        c for c in source.post_context["available_actions"] if c.endswith(" comments")
    )
    replay.transitions["reels", label] = "reel-comments"
    replay.returns["reel-comments"] = "reels"
    report = browser.inspect_thread(source, max_posts=3, max_scrolls=0)
    assert [c["author_display_name"] for c in report["comments"]] == [
        "Comment Author A",
        "Comment Author B",
        "Comment Author C",
    ]
    assert report["main_author"] == source.author_display_name
    assert not report["complete"]
    assert report["scrolls"] == 0
    assert browser.observe().identity == source.identity


def test_long_native_description_does_not_claim_complete_visible_text(running):
    replay, browser, source = running
    root = etree.fromstring(xml("home-expanded").encode())
    caption = root.xpath(
        './/*[@class="android.view.ViewGroup" and starts-with(@text,"A synthetic caption")]'
    )[0]
    caption.set("bounds", "[33,1000][1047,2274]")
    replay.screens["long-detail"] = etree.tostring(root, encoding="unicode")
    replay.transitions["home", "more"] = "long-detail"
    replay.returns["long-detail"] = "home"
    replay.next_scroll = "long-detail"
    report = browser.read_more(source, max_scrolls=1)
    assert report["text_complete"] is False
    assert report["accessibility_text"].startswith(source.caption)
    assert report["scrolls"] <= 1
    assert browser.observe().identity == source.identity
