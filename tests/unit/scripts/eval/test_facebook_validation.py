"""Elapsed time and attempted actions cannot stand in for coverage evidence."""

from io import BytesIO
from types import SimpleNamespace

import pytest
from PIL import Image

from scripts.eval.facebook_validation import (
    Coverage,
    check_caption,
    check_comments,
    check_link,
    check_media,
    check_profile,
)


def test_duration_alone_never_passes():
    assert not Coverage().summary(20000)["passed"]


def test_attempts_and_unavailable_cases_remain_separate_from_success():
    coverage = Coverage()
    for outcome in ["candidate", "eligible", "attempted", "unavailable"]:
        coverage.record("save_restored", outcome)
    assert coverage.missing({"save_restored"}) == ["save_restored"]
    with pytest.raises(ValueError, match="evidence"):
        coverage.record("save_restored", "verified")


def test_restoration_failure_prevents_soak_success_even_with_all_coverage():
    coverage = Coverage()
    coverage.record("like_restored", "verified", identity="fixture")
    assert coverage.summary(10800, required={"like_restored"})["passed"]
    coverage.record("save_restored", "restoration_failed", identity="other")
    assert not coverage.summary(10800, required={"like_restored"})["passed"]


def test_scarce_uncovered_opportunities_get_priority():
    coverage = Coverage()
    coverage.record("home", "verified", identity="fixture")
    assert (
        coverage.prioritize(["home", "profile", "save_restored", "feedback_undo"])[0]
        == "save_restored"
    )


@pytest.fixture
def inspection():
    source = SimpleNamespace(
        identity="occurrence",
        source_key="source",
        author_display_name="Selected author",
        post_context={"media": [{"index": 0, "kind": "image", "bounds": (0, 0, 2, 2)}]},
        post_url="https://www.facebook.com/share/r/Fixture123/",
        native_post_id=None,
    )
    browser = SimpleNamespace(observe=lambda **kwargs: source)
    return browser, source, Coverage()


def test_caption_expansion_does_not_credit_unread_accessibility_text(inspection):
    browser, source, coverage = inspection
    browser.read_more = lambda *a, **kw: {
        "expanded": True,
        "accessibility_text": "A long native description",
        "text_complete": None,
        "original_text_complete": False,
    }
    check_caption(browser, source, coverage=coverage)
    assert not coverage.missing({"read_more"})
    assert coverage.missing({"long_caption"}) == ["long_caption"]


def test_caption_credits_completed_traversal_only_with_readable_text(inspection):
    browser, source, coverage = inspection
    browser.read_more = lambda *a, **kw: {
        "expanded": True,
        "text": "Visible beginning and ending",
        "text_complete": True,
        "original_text_complete": False,
        "scrolls": 2,
        "reading_viewports": 2,
        "text_exceeds_viewport": True,
        "stop_reason": "complete",
    }
    check_caption(browser, source, coverage=coverage)
    assert not coverage.missing({"read_more", "long_caption"})


@pytest.mark.parametrize("viewports", [None, 1])
def test_caption_scrolls_alone_do_not_establish_long_text(inspection, viewports):
    browser, source, coverage = inspection
    browser.read_more = lambda *a, **kw: {
        "expanded": True,
        "text": "A short caption repositioned into view",
        "text_complete": True,
        "original_text_complete": False,
        "scrolls": 2,
        "reading_viewports": viewports,
        "stop_reason": "complete",
    }
    check_caption(browser, source, coverage=coverage)
    assert not coverage.missing({"read_more"})
    assert coverage.missing({"long_caption"}) == ["long_caption"]


@pytest.mark.parametrize("viewports", [True, 0, -1, 4, 2.0, "2"])
def test_invalid_caption_viewports_refuse_success(inspection, viewports):
    browser, source, coverage = inspection
    browser.read_more = lambda *a, **kw: {
        "expanded": True,
        "text": "Visible text",
        "text_complete": True,
        "original_text_complete": False,
        "scrolls": 2,
        "reading_viewports": viewports,
        "stop_reason": "complete",
    }
    with pytest.raises(RuntimeError, match="reading viewports"):
        check_caption(browser, source, coverage=coverage)
    assert coverage.missing({"read_more", "long_caption"}) == [
        "long_caption",
        "read_more",
    ]


@pytest.mark.parametrize(
    "viewports,extent,complete",
    [(1, True, True), (None, True, True), (2, "true", True), (2, True, False)],
)
def test_caption_extent_requires_consistent_reading_evidence(
    inspection, viewports, extent, complete
):
    browser, source, coverage = inspection
    browser.read_more = lambda *a, **kw: {
        "expanded": True,
        "text": "Visible text",
        "text_complete": complete,
        "original_text_complete": False,
        "scrolls": 2,
        "reading_viewports": viewports,
        "text_exceeds_viewport": extent,
        "stop_reason": "complete" if complete else "scroll_limit",
    }
    with pytest.raises(RuntimeError):
        check_caption(browser, source, coverage=coverage)
    assert coverage.missing({"long_caption"}) == ["long_caption"]


@pytest.mark.parametrize("wrong_dimensions", [False, True])
def test_media_requires_real_frames_matching_the_native_crop(
    inspection, wrong_dimensions
):
    browser, source, coverage = inspection
    data = BytesIO()
    Image.new("RGB", (1, 1) if wrong_dimensions else (2, 2)).save(data, format="PNG")
    browser.inspect = lambda *a, **kw: {
        "source_key": source.source_key,
        "index": 0,
        "crop": (0, 0, 2, 2),
        "partial": False,
        "view": "visible_source",
        "frames": [data.getvalue()],
    }
    if wrong_dimensions:
        with pytest.raises(RuntimeError, match="dimensions"):
            check_media(browser, source, coverage=coverage)
        assert coverage.missing({"image"}) == ["image"]
    else:
        check_media(browser, source, coverage=coverage)
        assert not coverage.missing({"image"})
        assert "frames" not in coverage.events[-1]["report"]


@pytest.mark.parametrize("wrong_source", [False, True])
def test_native_link_requires_retention_on_its_original_source(
    inspection, wrong_source
):
    browser, source, coverage = inspection
    browser.copy_link = lambda *a: SimpleNamespace(
        source_key="other" if wrong_source else source.source_key,
        url=source.post_url,
        native_post_id=None,
    )
    if wrong_source:
        with pytest.raises(RuntimeError, match="source reference"):
            check_link(browser, source, coverage=coverage)
        assert coverage.missing({"opaque_link"}) == ["opaque_link"]
    else:
        check_link(browser, source, coverage=coverage)
        assert not coverage.missing({"opaque_link"})
        assert coverage.missing({"direct_link"}) == ["direct_link"]


def test_empty_comment_visit_does_not_close_comment_coverage(inspection):
    browser, source, coverage = inspection
    browser.inspect_thread = lambda *a, **kw: {
        "source_key": source.source_key,
        "comments": [],
        "scrolls": 1,
        "complete": False,
        "stop_reason": "scroll_limit",
    }
    check_comments(browser, source, coverage=coverage)
    assert coverage.missing({"comments"}) == ["comments"]


def test_profile_visit_cannot_credit_a_different_author(inspection):
    browser, source, coverage = inspection
    browser.visit_profile = lambda *a: {"author_display_name": "Suggested author"}
    with pytest.raises(RuntimeError, match="selected author"):
        check_profile(browser, source, coverage=coverage)
    assert coverage.missing({"profile"}) == ["profile"]


@pytest.mark.parametrize("operation", ["caption", "comments"])
def test_inspection_reports_cannot_exceed_requested_scroll_limits(
    inspection, operation
):
    browser, source, coverage = inspection
    browser.read_more = lambda *a, **kw: {
        "expanded": True,
        "text": "Visible ending",
        "text_complete": True,
        "original_text_complete": False,
        "scrolls": 99,
        "stop_reason": "complete",
    }
    browser.inspect_thread = lambda *a, **kw: {
        "source_key": source.source_key,
        "comments": [{"author_display_name": "Commenter", "text": "Native comment"}],
        "scrolls": 99,
        "complete": False,
        "stop_reason": "scroll_limit",
    }
    with pytest.raises(RuntimeError, match="scroll"):
        (check_caption if operation == "caption" else check_comments)(
            browser, source, coverage=coverage, max_scrolls=1
        )
    assert all(event["outcome"] != "verified" for event in coverage.events)


def test_comments_cannot_claim_completeness_at_a_traversal_limit(inspection):
    browser, source, coverage = inspection
    browser.inspect_thread = lambda *a, **kw: {
        "source_key": source.source_key,
        "comments": [{"author_display_name": "Commenter", "text": "Native comment"}],
        "scrolls": 1,
        "complete": True,
        "stop_reason": "scroll_limit",
    }
    with pytest.raises(RuntimeError, match="incomplete"):
        check_comments(browser, source, coverage=coverage)
    assert coverage.missing({"comments"}) == ["comments"]


@pytest.mark.parametrize("limit", [False, True, None, 0.0, 1.0, -1, 2])
def test_media_framing_rejects_invalid_limits_before_inspection(inspection, limit):
    browser, source, coverage = inspection
    with pytest.raises(ValueError, match="framing scrolls"):
        check_media(browser, source, coverage=coverage, max_scrolls=limit)
    assert not coverage.events


@pytest.mark.parametrize(
    "field,value",
    [
        ("framing_requested", None),
        ("framing_requested", True),
        ("framing_requested", 0),
        ("framing_scrolls", None),
        ("framing_scrolls", True),
        ("framing_scrolls", -1),
        ("framing_scrolls", 2),
        ("framing_movement", None),
        ("framing_movement", True),
        ("framing_movement", 0),
        ("framing_movement", -1),
        ("framing_movement", float("nan")),
        ("framing_movement", -float("inf")),
    ],
)
def test_media_framing_requires_bounded_report_before_credit(inspection, field, value):
    browser, source, coverage = inspection
    report = {
        "framing_requested": 1,
        "framing_scrolls": 1,
        "framing_movement": -330,
    }
    report[field] = value
    browser.inspect = lambda *a, **kw: report
    with pytest.raises(RuntimeError, match="framing evidence"):
        check_media(browser, source, coverage=coverage, max_scrolls=1)
    assert coverage.missing({"image"}) == ["image"]


def test_unperformed_framing_cannot_report_movement(inspection):
    browser, source, coverage = inspection
    browser.inspect = lambda *a, **kw: {
        "framing_requested": 1,
        "framing_scrolls": 0,
        "framing_movement": -330,
    }
    with pytest.raises(RuntimeError, match="framing evidence"):
        check_media(browser, source, coverage=coverage, max_scrolls=1)
    assert coverage.missing({"image"}) == ["image"]


def test_default_media_inspection_cannot_credit_an_unrequested_scroll(inspection):
    browser, source, coverage = inspection
    browser.inspect = lambda *a, **kw: {
        "framing_requested": 1,
        "framing_scrolls": 1,
        "framing_movement": -330,
    }
    with pytest.raises(RuntimeError, match="framing evidence"):
        check_media(browser, source, coverage=coverage)
    assert coverage.missing({"image"}) == ["image"]
