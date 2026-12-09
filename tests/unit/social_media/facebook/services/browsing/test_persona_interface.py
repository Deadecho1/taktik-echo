"""The adapter contract persona sessions use: connection, account reference, availability."""

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import Phone
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


@pytest.fixture
def replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    return Replay()


def test_connect_validates_workflows_before_reaching_the_device(monkeypatch):
    connected = []
    monkeypatch.setattr(
        Phone,
        "connect",
        lambda serial, selector_platforms: connected.append(
            (serial, selector_platforms)
        ),
    )
    with pytest.raises(ValueError, match="Home, search and Reels"):
        FacebookBrowser.connect("serial", ["for_you"])
    assert not connected
    browser = FacebookBrowser.connect("serial", ["home", "search"])
    assert connected == [("serial", ())]
    assert browser.enabled == {"home", "search"}


def test_start_accepts_the_canonical_profile_url_as_account_reference(replay):
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT.profile_url, "home")
    assert browser.browsing_valid
    assert browser.observe().platform == "facebook"


@pytest.mark.parametrize(
    "reference,error",
    [
        ("Fixture Account", ValueError),
        ("https://www.facebook.com/share/abc", ValueError),
        (None, TypeError),
    ],
)
def test_start_refuses_references_that_cannot_identify_an_account(
    replay, reference, error
):
    browser = FacebookBrowser(replay.phone, {"home"})
    with pytest.raises(error):
        browser.start(reference, "home")
    assert not replay.launches


def test_reel_exposes_like_save_and_author_engagement_entries(replay):
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    assert browser.observe().post_context["available_engagement_actions"] == [
        "like",
        "save",
        "not_interested",
        "follow",
        "unfollow",
    ]


def test_existing_like_is_not_offered_again(replay):
    replay.screens["reels"] = xml("reels").replace(
        "Like button. Double tap and hold to react.",
        "Like button, pressed. Double tap and hold to change reaction.",
    )
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    actions = browser.observe().post_context["available_engagement_actions"]
    assert "like" not in actions
    assert "save" in actions


def test_other_reaction_never_offers_like(replay):
    replay.screens["reels"] = xml("reels").replace(
        "Like button. Double tap and hold to react.",
        "Love button, pressed. Double tap and hold to change reaction.",
    )
    browser = FacebookBrowser(replay.phone, {"reels"})
    browser.start(ACCOUNT, "reels")
    assert "like" not in browser.observe().post_context["available_engagement_actions"]
