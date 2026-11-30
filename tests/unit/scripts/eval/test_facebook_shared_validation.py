"""Shared coverage requires an outer-author visit, source return, and successor."""

from copy import deepcopy
from types import SimpleNamespace

import pytest

from scripts.eval.facebook_validation import Coverage, check_shared_post


@pytest.fixture
def scenario():
    source = SimpleNamespace(
        identity="occurrence",
        source_key="source",
        author_display_name="Outer",
        workflow="home",
        caption="Commentary",
        post_context={
            "shared_post": {
                "author_display_name": "Embedded",
                "destination_display_name": "Destination",
                "metadata": "AI content•5d•Shared with: Public",
                "caption": None,
                "caption_complete": False,
                "disclosures": ["AI content"],
            }
        },
    )
    successor = SimpleNamespace(
        identity="next", source_key="next-source", workflow="home"
    )
    browser = SimpleNamespace(browsing_valid=True, observe=lambda **kw: source)
    browser.read_more = lambda *a, **kw: {
        "text": source.caption,
        "text_complete": True,
        "shared_post": {
            "source_key": source.source_key,
            "text": None,
            "text_complete": False,
            "original_text_complete": False,
            "accessibility_text": None,
            "author_display_name": "Embedded",
            "destination_display_name": "Destination",
            "metadata": "AI content•5d•Shared with: Public",
            "disclosures": ["AI content"],
            "view": "visible_source",
            "scrolls": 0,
            "stop_reason": "source_header_limit",
        },
    }
    browser.visit_profile = lambda *a: {"author_display_name": "Outer"}
    browser.advance = lambda: setattr(browser, "observe", lambda **kw: successor)
    return browser, source, successor, Coverage()


def test_shared_coverage_records_partial_embedded_reading_honestly(scenario):
    browser, source, _, coverage = scenario
    report = check_shared_post(browser, source, coverage=coverage)
    assert not coverage.missing({"shared_post_browsing", "profile"})
    assert coverage.missing({"shared_post"}) == ["shared_post"]
    assert report["embedded_inspection_complete"] is False
    assert report["shared_post"]["caption_complete"] is False
    assert report["source_key"] == source.source_key


@pytest.mark.parametrize(
    "defect",
    [
        "missing",
        "false_complete",
        "wrong_profile",
        "changed_return",
        "same_occurrence",
        "lost_context",
        "no_successor",
    ],
)
def test_incomplete_shared_sequence_gets_no_shared_credit(scenario, defect):
    browser, source, successor, coverage = scenario
    if defect == "missing":
        source.post_context["shared_post"] = None
    elif defect == "false_complete":
        source.post_context["shared_post"]["caption_complete"] = True
    elif defect == "wrong_profile":
        browser.visit_profile = lambda *a: {"author_display_name": "Embedded"}
    elif defect == "changed_return":

        def visit(*args):
            changed = deepcopy(source)
            changed.post_context["shared_post"]["metadata"] = "changed"
            browser.observe = lambda **kw: changed
            return {"author_display_name": "Outer"}

        browser.visit_profile = visit
    elif defect == "same_occurrence":
        successor.identity = source.identity
    elif defect == "lost_context":
        successor.workflow = "reels"
    elif defect == "no_successor":
        browser.advance = lambda: None
    with pytest.raises(RuntimeError):
        check_shared_post(browser, source, coverage=coverage)
    assert coverage.missing({"shared_post_browsing"}) == ["shared_post_browsing"]


def test_verified_repeated_content_is_a_distinct_occurrence(scenario):
    browser, source, successor, coverage = scenario
    successor.source_key = source.source_key
    check_shared_post(browser, source, coverage=coverage)
    assert not coverage.missing({"shared_post_browsing"})


def complete_report(browser, source):
    shared = source.post_context["shared_post"]
    shared.update(
        caption="Embedded text",
        accessibility_caption="Embedded text",
        caption_complete=True,
        metadata_complete=True,
        disclosures=["AI content"],
    )
    embedded = {
        "source_key": source.source_key,
        "text": shared["caption"],
        "text_complete": True,
        "original_text_complete": True,
        "stop_reason": "complete",
        "accessibility_text": shared["accessibility_caption"],
        "author_display_name": shared["author_display_name"],
        "destination_display_name": shared["destination_display_name"],
        "metadata": shared["metadata"],
        "disclosures": shared["disclosures"],
        "view": "visible_source",
        "scrolls": 0,
    }
    browser.read_more = lambda *a, **kw: {
        "text": source.caption,
        "text_complete": True,
        "shared_post": embedded,
    }
    return embedded


def test_complete_visible_shared_text_return_and_advance_receive_credit(scenario):
    browser, source, _, coverage = scenario
    complete_report(browser, source)
    report = check_shared_post(browser, source, coverage=coverage)
    assert report["embedded_inspection_complete"] is True
    assert not coverage.missing({"shared_post", "shared_post_browsing", "profile"})


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_key", "different"),
        ("text", "wrong"),
        ("text_complete", False),
        ("accessibility_text", "different"),
        ("author_display_name", "Outer"),
        ("destination_display_name", "Other"),
        ("metadata", "different"),
        ("disclosures", []),
        ("view", "external_page"),
        ("scrolls", 1),
        ("scrolls", False),
    ],
)
def test_shared_text_credit_requires_all_source_evidence(scenario, field, value):
    browser, source, _, coverage = scenario
    report = complete_report(browser, source)
    report[field] = value
    with pytest.raises(RuntimeError):
        check_shared_post(browser, source, coverage=coverage)
    assert coverage.missing({"shared_post"}) == ["shared_post"]


@pytest.mark.parametrize("known_body", [None, "Contradictory earlier body"])
def test_reframing_compares_inspection_to_final_source_without_forgetting_known_body(
    scenario, known_body
):
    browser, source, _, coverage = scenario
    source.post_context["shared_post"]["accessibility_caption"] = known_body
    final = deepcopy(source)
    embedded = complete_report(browser, final)
    embedded["original_text_complete"] = False
    embedded["scrolls"] = 1

    def inspect(*args, **kwargs):
        browser.observe = lambda **kw: final
        return {"text": source.caption, "text_complete": True, "shared_post": embedded}

    browser.read_more = inspect
    if known_body is None:
        report = check_shared_post(browser, source, coverage=coverage)
        assert report["embedded_inspection_complete"] is True
        assert not coverage.missing({"shared_post"})
    else:
        with pytest.raises(
            RuntimeError, match="Shared content changed during text inspection"
        ):
            check_shared_post(browser, source, coverage=coverage)
        assert coverage.missing({"shared_post"}) == ["shared_post"]


@pytest.mark.parametrize("changed", [False, True])
def test_shared_capture_uses_and_rechecks_the_inspected_source(scenario, changed):
    browser, source, _, coverage = scenario
    complete_report(browser, source)
    captured = []

    def capture(current):
        assert current.identity == source.identity
        captured.append(current.source_key)
        if changed:
            updated = deepcopy(current)
            updated.post_context["shared_post"]["caption"] = "Changed during screenshot"
            browser.observe = lambda **kw: updated

    if changed:
        with pytest.raises(
            RuntimeError, match="Shared content changed during inspection capture"
        ):
            check_shared_post(browser, source, coverage=coverage, capture=capture)
        assert coverage.missing({"shared_post"}) == ["shared_post"]
    else:
        check_shared_post(browser, source, coverage=coverage, capture=capture)
        assert not coverage.missing({"shared_post"})
    assert captured == [source.source_key]
