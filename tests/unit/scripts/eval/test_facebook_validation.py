"""Elapsed time and attempted actions cannot stand in for coverage evidence."""

import pytest

from scripts.eval.facebook_validation import Coverage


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
