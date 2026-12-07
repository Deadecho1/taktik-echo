"""Standalone search results retain query, tabs, Back, and safe viewport evidence."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.paths import CORE

from taktik.core.social_media.x.services.browsing.navigation import scroll_region
from taktik.core.social_media.x.ui.screen import PACKAGE, read_screen

FIXTURE = CORE / "tests/unit/social_media/x/fixtures/search/results-standalone.xml"
SIZE = (1080, 2340)


def test_captured_standalone_results_have_observable_posts_and_a_bounded_viewport():
    screen = read_screen(FIXTURE.read_text(), SIZE)
    assert screen.kind == "search_results", screen.reason
    assert screen.query == "astronomy" and screen.tab == "Top"
    assert screen.content_viewport == (0, 444, 1080, 2230)
    assert screen.observable_posts
    controls = {c.label for c in screen.controls}
    assert {"Search", "Back", "Latest"} <= controls
    assert "Home" not in controls
    region, _, exclusions = scroll_region(screen)
    assert 444 <= region[1] < region[3] <= 2230
    assert (0, 2230, 1080, 2340) in exclusions


@pytest.mark.parametrize(
    "mutation", ["composer", "back", "covered_back", "duplicate_marker"]
)
def test_standalone_result_shell_requires_captured_navigation_evidence(mutation):
    root = etree.parse(str(FIXTURE)).getroot()
    if mutation in {"composer", "back"}:
        node = root.xpath(
            ".//*[@content-desc=$label]",
            label="Post" if mutation == "composer" else "Back",
        )[0]
        node.getparent().remove(node)
    elif mutation == "covered_back":
        back = root.xpath('.//*[@content-desc="Back"]')[0]
        back.getparent().set("bounds", "[0,0][132,136]")
    else:
        scope = root.xpath('.//*[@resource-id="Search"]')[0]
        scope.getparent().set("resource-id", "SearchQuery")
    assert read_screen(etree.tostring(root), SIZE).kind == "unsupported"


PASSAGE_FIXTURE = (
    CORE
    / "tests/unit/social_media/x/fixtures/coverage/pending-search-hidden-header.xml"
)


@pytest.mark.parametrize(
    "mutation",
    [
        "visible_header",
        "visible_control",
        "unknown_badge",
        "partial_handle",
        "interactive_name",
        "nested_name",
        "extra_content",
        "hidden_body",
        "interactive_body",
        "incomplete_translation",
        "unknown_control",
        "nonclipped_body",
        "wrapper_text",
        "wrapper_description",
    ],
)
def test_ambiguous_passage_never_enters_pending(mutation):
    root = etree.parse(str(PASSAGE_FIXTURE))
    header = root.xpath('//*[@resource-id="timeline_post"]')[0]
    container = header.getparent()
    body = container[-1]
    if mutation == "visible_header":
        header.set("bounds", "[176,301][876,350]")
    elif mutation == "visible_control":
        container[3].set("bounds", "[959,268][1080,392]")
    elif mutation == "unknown_badge":
        header[1].set("content-desc", "Unknown")
    elif mutation == "partial_handle":
        header[2].set("text", "@Sai600…")
    elif mutation == "interactive_name":
        header[0].set("clickable", "true")
    elif mutation == "nested_name":
        header[0].append(deepcopy(header[0]))
    elif mutation == "extra_content":
        container.append(deepcopy(body))
    elif mutation == "hidden_body":
        body.set("visible-to-user", "false")
    elif mutation == "interactive_body":
        body.set("clickable", "true")
    elif mutation == "incomplete_translation":
        container[5].set("text", "Translate")
    elif mutation == "unknown_control":
        container[3].set("content-desc", "Another action")
    elif mutation == "nonclipped_body":
        body.set("bounds", "[176,400][1047,2000]")
    elif mutation in {"wrapper_text", "wrapper_description"}:
        container.set(
            "text" if mutation == "wrapper_text" else "content-desc",
            "Unrecognized content",
        )

    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert not screen.fragments and not screen.posts
    assert screen.rejected_posts


LOADING = CORE / "tests/unit/social_media/x/fixtures/search/results-loading.xml"
LOADING_SIZE = (720, 1600)


def test_captured_blank_results_page_reports_its_query_as_still_loading():
    screen = read_screen(LOADING.read_text(), LOADING_SIZE)
    assert screen.kind == "unsupported"
    assert screen.waiting_for == "search_results"
    assert screen.query == "from:NASA -filter:replies"
    assert not screen.controls and not screen.posts


@pytest.mark.parametrize("mutation", ["back", "composer", "query", "list"])
def test_blank_results_page_needs_the_full_captured_shell_to_count_as_loading(mutation):
    root = etree.parse(str(LOADING)).getroot()
    scope = root.xpath('.//*[@resource-id="Search"]')[0]
    if mutation == "list":
        etree.SubElement(scope, "node", scrollable="true", bounds="[0,163][720,1375]")
    else:
        node = (
            scope.xpath(".//*[@text!='']")[0]
            if mutation == "query"
            else scope.xpath(".//*[@content-desc=$label]", label={"back": "Back", "composer": "Post"}[mutation])[0]
        )
        node.getparent().remove(node)
    screen = read_screen(etree.tostring(root), LOADING_SIZE)
    assert screen.kind == "unsupported" and screen.waiting_for is None


OFFLINE_FIXTURE = CORE / "tests/unit/social_media/x/fixtures/search/results-offline.xml"
OFFLINE_SIZE = (720, 1600)
HOME_FIXTURE = CORE / "tests/unit/social_media/x/fixtures/search/for-you.xml"


def _offline_bar():
    root = etree.parse(str(OFFLINE_FIXTURE)).getroot()
    return root.xpath('.//*[@resource-id="ConnectivityStatusBar"]')[0]


def _without_offline_bar():
    root = etree.parse(str(OFFLINE_FIXTURE)).getroot()
    bar = root.xpath('.//*[@resource-id="ConnectivityStatusBar"]')[0]
    bar.getparent().remove(bar)
    return root


def test_captured_no_connection_bar_reads_as_offline():
    screen = read_screen(OFFLINE_FIXTURE.read_text(), OFFLINE_SIZE)
    assert screen.kind == "unsupported"
    assert screen.waiting_for == "network_connection"
    assert screen.reason == "X has no network connection."


def test_results_without_the_bar_read_as_before():
    screen = read_screen(etree.tostring(_without_offline_bar()), OFFLINE_SIZE)
    assert screen.waiting_for is None
    assert screen.reason == "Expected one floating composer; found 0."


def test_no_connection_bar_over_home_reads_as_offline():
    root = etree.parse(str(HOME_FIXTURE)).getroot()
    window = root.xpath(f'./node[@package="{PACKAGE}"]')[0]
    window.append(deepcopy(_offline_bar()))
    screen = read_screen(etree.tostring(root), SIZE)
    assert screen.waiting_for == "network_connection"


@pytest.mark.parametrize("mutation", ["other_label", "hidden", "plain_text"])
def test_only_a_visible_no_connection_bar_means_offline(mutation):
    root = etree.parse(str(OFFLINE_FIXTURE)).getroot()
    bar = root.xpath('.//*[@resource-id="ConnectivityStatusBar"]')[0]
    if mutation == "other_label":
        bar[0].set("text", "Back online")
    elif mutation == "hidden":
        bar.set("visible-to-user", "false")
    else:
        bar.set("resource-id", "")
    screen = read_screen(etree.tostring(root), OFFLINE_SIZE)
    assert screen.waiting_for is None
    assert screen.reason == "Expected one floating composer; found 0."
