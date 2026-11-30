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
            }
        },
    )
    successor = SimpleNamespace(
        identity="next", source_key="next-source", workflow="home"
    )
    browser = SimpleNamespace(browsing_valid=True, observe=lambda **kw: source)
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
