"""Shared coverage requires an outer-author visit, source return, and successor."""

from copy import deepcopy
from types import SimpleNamespace

import pytest
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from scripts.eval.facebook_validation import Coverage, check_shared_post
from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


class CapturedProfileReturn(Replay):
    def swipe_points(self, points, duration):
        if self.screen == "returned":
            raise RuntimeError("No captured successor after profile return")
        super().swipe_points(points, duration)


@pytest.mark.parametrize("seed", [1, 2])
def test_public_captured_profile_return_preserves_incomplete_visibility(
    monkeypatch, seed
):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = CapturedProfileReturn(seed=seed)
    for stage in ["before", "profile", "returned"]:
        replay.screens[stage] = xml(f"home-shared-profile-{stage}")
    replay.screens["home"] = with_home_chrome(replay.screens["before"])
    replay.transitions["before", "Fixture Outer Author"] = "profile"
    replay.returns["profile"] = "returned"
    replay.next_scroll = "home"
    browser = FacebookBrowser(replay.phone, {"home"})
    coverage = Coverage()
    try:
        browser.start(ACCOUNT, "home")
        browser.advance()
        source = browser.observe()
        # Startup chrome is synthetic; inspection uses the captured viewport.
        replay.screen = "before"
        source = browser.observe(previous=source)
        shared = source.post_context["shared_post"]
        assert shared["metadata_complete"] is True
        assert shared["caption_complete"] is False
        visit_profile = browser.visit_profile

        def visit_and_check_return(current):
            report = visit_profile(current)
            returned = browser.observe(previous=source)
            assert returned.identity == source.identity
            assert returned.source_key == source.source_key
            assert returned.post_context["shared_post"] == {
                **shared,
                "metadata_complete": False,
            }
            assert browser.browsing_valid
            assert not replay.gestures
            return report

        browser.visit_profile = visit_and_check_return
        replay.taps.clear()
        replay.gestures.clear()
        with pytest.raises(InteractionError, match="No captured successor"):
            check_shared_post(browser, source, coverage=coverage)
        assert not coverage.missing({"profile"})
        assert coverage.missing({"shared_post", "shared_post_browsing"}) == [
            "shared_post",
            "shared_post_browsing",
        ]
        assert replay.taps == ["Fixture Outer Author"]
        assert not replay.gestures
    finally:
        replay.phone.close().require()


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
                "metadata_complete": False,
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
    "inspected_complete,returned_complete", [(True, False), (False, True)]
)
def test_profile_return_reports_current_visibility_separately_from_inspection(
    scenario, inspected_complete, returned_complete
):
    browser, source, _, coverage = scenario
    embedded = complete_report(browser, source)
    source.post_context["shared_post"]["metadata_complete"] = inspected_complete
    returned = deepcopy(source)
    returned.post_context["shared_post"]["metadata_complete"] = returned_complete

    def visit(*args):
        browser.observe = lambda **kw: returned
        return {"author_display_name": "Outer"}

    browser.visit_profile = visit
    captures = []
    report = check_shared_post(
        browser,
        source,
        coverage=coverage,
        capture=lambda current: captures.append(current),
    )
    assert captures == [source]
    assert report["shared_post"]["metadata_complete"] is inspected_complete
    assert report["restored_shared_post"]["metadata_complete"] is returned_complete
    assert report["text_inspection"]["shared_post"] == embedded
    assert report["embedded_inspection_complete"] is inspected_complete
    assert bool(coverage.missing({"shared_post"})) is not inspected_complete


@pytest.mark.parametrize(
    "field,value",
    [
        ("caption", "Changed body"),
        ("accessibility_caption", "Changed known body"),
        ("caption_complete", False),
        ("author_display_name", "Other author"),
        ("destination_display_name", "Other destination"),
        ("metadata", "Changed metadata"),
        ("audience", "Friends"),
        ("disclosures", []),
        ("post_url", "https://www.facebook.com/share/other/"),
        ("native_post_id", "different"),
        ("author_profile_url", "https://www.facebook.com/other"),
        ("destination_url", "https://www.facebook.com/other"),
        ("unknown_future_field", "changed"),
        ("metadata_complete", None),
        ("metadata_complete", 0),
        ("metadata_complete", 1),
        ("metadata_complete", "false"),
    ],
)
def test_profile_visibility_change_never_masks_content_or_shape_changes(
    scenario, field, value
):
    browser, source, _, coverage = scenario
    complete_report(browser, source)
    returned = deepcopy(source)
    returned.post_context["shared_post"].update(metadata_complete=False)
    returned.post_context["shared_post"][field] = value

    def visit(*args):
        browser.observe = lambda **kw: returned
        return {"author_display_name": "Outer"}

    browser.visit_profile = visit
    with pytest.raises(
        RuntimeError, match="Shared content changed during the outer-profile visit"
    ):
        check_shared_post(browser, source, coverage=coverage)
    assert coverage.missing({"shared_post_browsing", "shared_post"}) == [
        "shared_post",
        "shared_post_browsing",
    ]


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
