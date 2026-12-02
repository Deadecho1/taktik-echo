"""Continuing in place after a refusal, without repeating account verification."""

import pytest
from lxml import etree
from unit.social_media.x.services.browsing.test_engagement import QUERY, started

from taktik.core.shared.phone_interaction import InteractionError, Status
from taktik.core.social_media.x.services.browsing.browser import XBrowser
from taktik.core.social_media.x.services.browsing.navigation import XError


def refused():
    """Feedback that search does not offer: refused after its menu is closed again."""
    replay, app = started()
    source = app.observe()
    with pytest.raises(XError) as caught:
        app.not_interested()
    assert caught.value.result.status == Status.UNSUPPORTED
    assert app.verified_account is None
    return replay, app, source


def test_resume_keeps_the_account_and_the_selected_post_without_input():
    replay, app, source = refused()
    events = list(replay.events)
    assert app.resume() == source
    assert app.verified_account == "@fixture_owner"
    assert replay.events == events
    assert app.set_liked().changed


def test_resume_refuses_when_the_post_is_no_longer_in_place():
    replay, app, _ = refused()
    replay.xml = replay.xml.replace("@NASA", "@other")
    with pytest.raises(XError):
        app.resume()
    assert app.verified_account is None
    with pytest.raises(XError) as caught:
        app.resume()
    assert caught.value.result.status == Status.UNSUPPORTED


def test_refusal_before_the_tap_can_resume():
    replay, app = started()
    original = replay.xml
    root = etree.fromstring(original.encode())
    root.xpath('.//*[@content-desc="Like"]')[0].getparent().set("enabled", "false")
    replay.xml = etree.tostring(root, encoding="unicode")
    with pytest.raises(XError):
        app.set_liked()
    app.resume()
    assert app.verified_account == "@fixture_owner"
    assert not any(event[0] == "engage" for event in replay.events)


def test_unknown_outcome_cannot_resume():
    replay, app = started()
    replay.engagement_error = OSError("tap response lost")
    with pytest.raises(InteractionError) as caught:
        app.set_liked()
    assert caught.value.result.status == Status.UNCERTAIN
    with pytest.raises(XError) as resumed:
        app.resume()
    assert resumed.value.result.status == Status.UNSUPPORTED
    assert app.verified_account is None
    assert replay.events.count(("engage", "Like")) == 1


def test_valid_browsing_has_nothing_to_resume():
    _, app = started()
    with pytest.raises(XError):
        app.resume()


def test_browser_resume_starts_a_new_occurrence():
    replay, app = started()
    browser = XBrowser(replay.phone, {"search"})
    browser.browser = app
    browser.workflow, browser.target, browser._valid = "search", QUERY, True
    source = browser.observe()
    with pytest.raises(XError):
        browser.act("not_interested", source)
    assert not browser.browsing_valid
    browser.resume()
    assert browser.browsing_valid
    current = browser.observe()
    assert current.source_key == source.source_key
    assert current.identity != source.identity
