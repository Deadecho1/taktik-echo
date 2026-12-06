"""Continuing in place after a refusal, without repeating account verification."""

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError, Status
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser

LIKE = "Like button. Double tap and hold to react."
LOVE = "Love button, pressed. Double tap and hold to change reaction."
SAVE = "Save reel Add this to your saved reels."


@pytest.fixture
def refused(monkeypatch):
    """A Like refused before input, because another reaction cannot be overwritten."""
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["reels"] = xml("reels").replace(LIKE, LOVE)
    browser = FacebookBrowser(replay.phone, {"reels", "home"})
    browser.start(ACCOUNT, "reels")
    source = browser.observe()
    with pytest.raises(InteractionError) as caught:
        browser.set_liked(source)
    assert caught.value.result.status == Status.UNSUPPORTED
    assert not browser.browsing_valid
    return replay, browser, source


def test_resume_keeps_the_account_and_the_decision_made_before_the_refusal(refused):
    replay, browser, source = refused
    launches, taps = len(replay.launches), len(replay.taps)
    browser.resume()
    assert browser.browsing_valid
    assert (len(replay.launches), len(replay.taps)) == (launches, taps)
    current = browser.observe()
    assert current.source_key == source.source_key
    assert current.identity != source.identity
    replay.screens["saved-source"] = replay.screens["reels"]
    replay.transitions["reels", "More options"] = "reel-menu"
    replay.transitions["reel-menu", SAVE] = "saved-sheet"
    replay.returns["saved-sheet"] = "saved-source"
    replay.transitions["saved-source", "More options"] = "saved-menu"
    replay.returns["saved-menu"] = "saved-source"

    browser.set_saved(source, True)

    assert replay.taps.count(SAVE) == 1
    assert browser.saved_state(browser.observe()) is True
    assert len(replay.launches) == launches


def test_resumed_browsing_advances_past_the_refused_post(refused):
    replay, browser, source = refused
    replay.screens["reel-next"] = (
        xml("reels")
        .replace("Fixture Creator", "Next Creator")
        .replace("outdoor caption", "indoor caption")
    )
    replay.next_scroll = "reel-next"
    browser.resume()
    browser.advance()
    assert browser.observe().source_key != source.source_key


def test_resume_refuses_when_the_post_is_no_longer_in_place(refused):
    replay, browser, _ = refused
    replay.screens["reels"] = xml("reels").replace("Fixture Creator", "Other Creator")
    with pytest.raises(InteractionError):
        browser.resume()
    assert not browser.browsing_valid
    with pytest.raises(InteractionError) as caught:
        browser.resume()
    assert caught.value.result.status == Status.UNSUPPORTED
    browser.recover()
    assert browser.browsing_valid


def test_unknown_outcome_cannot_resume(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    with pytest.raises(InteractionError) as caught:
        browser.set_liked(browser.observe())
    assert caught.value.result.status == Status.UNCERTAIN
    reads = len(replay.taps)
    with pytest.raises(InteractionError) as refused:
        browser.resume()
    assert refused.value.result.status == Status.UNSUPPORTED
    assert len(replay.taps) == reads and not browser.browsing_valid


def test_valid_browsing_has_nothing_to_resume(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"reels"})
    with pytest.raises(InteractionError):
        browser.resume()
    browser.start(ACCOUNT, "reels")
    with pytest.raises(InteractionError):
        browser.resume()
