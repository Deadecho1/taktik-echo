"""Captured source/menu replay with explicitly synthetic receipt/Undo outcomes."""

from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_engagement import FEEDBACK, add_receipt

from scripts.eval.facebook_validation import Coverage, feedback_round_trip
from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
    Status,
)
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


@pytest.fixture
def feedback(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    root = etree.fromstring(
        add_receipt(xml("reels").replace("Fixture Creator", "Next Creator")).encode()
    )
    etree.SubElement(
        root[0][0],
        "node",
        package="com.facebook.katana",
        **{
            "class": "android.widget.Button",
            "text": "Undo",
            "clickable": "true",
            "enabled": "true",
            "bounds": "[800,300][1080,400]",
            "drawing-order": "100",
        },
    )
    replay.screens["receipt"] = etree.tostring(root, encoding="unicode")
    replay.transitions["reels", "More options"] = "reel-menu"
    replay.transitions["reel-menu", FEEDBACK] = "receipt"
    replay.transitions["receipt", "Undo"] = "reels"
    return replay, browser, source, Coverage()


def test_public_feedback_undo_retains_three_distinct_occurrences(feedback):
    replay, browser, source, coverage = feedback
    report = feedback_round_trip(browser, source, coverage=coverage)
    assert len({item["identity"] for item in report.values()}) == 3
    assert report["restored"]["source_key"] == source.source_key
    assert report["successor"]["source_key"] != source.source_key
    assert coverage.missing({"feedback_undo"}) == []
    assert replay.taps[-3:] == ["More options", FEEDBACK, "Undo"]
    assert replay.taps.count(FEEDBACK) == replay.taps.count("Undo") == 1


@pytest.mark.parametrize("failure", ["wrong_action", "foreign_menu", "stale_source"])
def test_actual_source_and_native_menu_ownership_refuse_before_feedback(
    feedback, failure
):
    replay, browser, source, coverage = feedback
    if failure == "wrong_action":
        replay.screens["reel-menu"] = xml("reel-menu").replace(FEEDBACK, "Hide this")
    elif failure == "foreign_menu":
        replay.screens["reel-menu"] = xml("reel-menu").replace(
            "com.facebook.katana", "com.other.app"
        )
    else:
        replay.screens["reels"] = xml("reels").replace(
            "Fixture Creator", "Other Creator"
        )
    with pytest.raises((InteractionError, RuntimeError)):
        feedback_round_trip(browser, source, coverage=coverage)
    assert FEEDBACK not in replay.taps
    assert "Undo" not in replay.taps
    assert coverage.missing({"feedback_undo"}) == ["feedback_undo"]


@pytest.mark.parametrize(
    "failure", ["no_undo", "no_receipt", "source_remains", "wrong_return"]
)
def test_synthetic_missing_or_incorrect_outcomes_never_retry_or_credit(
    feedback, failure
):
    replay, browser, source, coverage = feedback
    receipt = replay.screens["receipt"]
    if failure == "no_undo":
        receipt = receipt.replace('text="Undo"', 'text="Unavailable"')
    elif failure == "no_receipt":
        receipt = receipt.replace("Reel hidden", "Other text")
    elif failure == "source_remains":
        receipt = receipt.replace("Next Creator", "Fixture Creator")
    else:
        replay.screens["wrong-return"] = xml("reels").replace(
            "Fixture Creator", "Other Creator"
        )
        replay.transitions["receipt", "Undo"] = "wrong-return"
    replay.screens["receipt"] = receipt
    with pytest.raises(InteractionError) as caught:
        feedback_round_trip(browser, source, coverage=coverage)
    assert replay.taps.count(FEEDBACK) == 1
    assert replay.taps.count("Undo") == (1 if failure == "wrong_return" else 0)
    assert not browser.browsing_valid
    assert coverage.missing({"feedback_undo"}) == ["feedback_undo"]
    if failure != "no_undo":
        assert caught.value.result.status == Status.UNCERTAIN
        assert coverage.events[-1]["outcome"] == "uncertain"


@pytest.mark.parametrize("interruption", [InteractionCancelled, SessionExpired])
@pytest.mark.parametrize("label", [FEEDBACK, "Undo"])
def test_synthetic_post_dispatch_interruption_keeps_type_and_stops(
    feedback, interruption, label
):
    replay, browser, source, coverage = feedback

    def stop():
        raise interruption("Synthetic transport interruption")

    replay.transitions["reel-menu" if label == FEEDBACK else "receipt", label] = stop
    with pytest.raises(interruption):
        feedback_round_trip(browser, source, coverage=coverage)
    assert replay.taps.count(FEEDBACK) == 1
    assert replay.taps.count("Undo") == (1 if label == "Undo" else 0)
    assert not browser.browsing_valid
    assert coverage.missing({"feedback_undo"}) == ["feedback_undo"]


def test_synthetic_reused_occurrence_cannot_credit_restoration(feedback):
    replay, browser, source, coverage = feedback
    observe = browser.observe

    def reused(**kwargs):
        observed = observe(**kwargs)
        if "Undo" in replay.taps:
            return replace(observed, identity=source.identity)
        return observed

    browser.observe = reused
    with pytest.raises(RuntimeError, match="new occurrence"):
        feedback_round_trip(browser, source, coverage=coverage)
    assert coverage.missing({"feedback_undo"}) == ["feedback_undo"]
    assert replay.taps.count("Undo") == 1
