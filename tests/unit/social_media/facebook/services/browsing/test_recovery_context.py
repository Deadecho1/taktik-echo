"""Public recovery must describe the newly verified account and browsing context."""

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT
from unit.social_media.facebook.test_search import search as search_fixture

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.services.browsing import (
    FacebookAccount,
    FacebookBrowser,
)


@pytest.fixture
def browser_replay(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    yield replay, browser
    replay.phone.close().require()


@pytest.fixture
def search_replay(monkeypatch):
    replay, browser = search_fixture.__wrapped__(monkeypatch)
    yield replay, browser
    replay.phone.close().require()


def interrupt_account_return(replay, monkeypatch):
    """Replay one captured foreground gap after a checked Profile Settings Back."""
    click, current = replay.click, replay.app_current
    returned = False
    checks = 0

    def tap(x, y):
        nonlocal returned
        leaving = replay.screen == "own-settings-link"
        click(x, y)
        if leaving and replay.screen == "own-profile":
            returned = True

    def app():
        nonlocal checks
        if returned:
            checks += 1
            if checks == 2:
                return {
                    "package": "com.google.android.apps.nexuslauncher",
                    "activity": ".NexusLauncherActivity",
                }
        return current()

    monkeypatch.setattr(replay, "click", tap)
    monkeypatch.setattr(replay, "app_current", app)


@pytest.mark.parametrize("workflow", ["home", "reels"])
def test_recovery_after_interrupted_initial_start_sets_public_context(
    browser_replay, monkeypatch, workflow
):
    replay, browser = browser_replay
    interrupt_account_return(replay, monkeypatch)
    with pytest.raises(InteractionError, match="lost foreground while reading"):
        browser.start(ACCOUNT, workflow)
    assert not browser.browsing_valid
    assert replay.taps[-1] == "Back"
    settings_visits = replay.taps.count("More profile settings")

    browser.recover()

    assert replay.taps.count("More profile settings") == settings_visits + 1
    assert browser.browsing_valid
    assert browser.observe().workflow == workflow
    assert browser.workflow == workflow
    following = "reels" if workflow == "home" else "home"
    browser.transition(following)
    assert browser.observe().workflow == following


@pytest.mark.parametrize("workflow", ["home", "reels"])
def test_recovery_after_interrupted_transition_commits_the_verified_destination(
    browser_replay, monkeypatch, workflow
):
    replay, browser = browser_replay
    previous_workflow = "reels" if workflow == "home" else "home"
    browser.start(ACCOUNT, previous_workflow)
    previous = browser.observe()
    interrupt_account_return(replay, monkeypatch)
    with pytest.raises(InteractionError, match="lost foreground while reading"):
        browser.transition(workflow)
    assert not browser.browsing_valid

    browser.recover()

    recovered = browser.observe()
    assert browser.browsing_valid
    assert recovered.workflow == workflow
    assert recovered.identity != previous.identity
    inputs = len(replay.taps), len(replay.gestures), len(replay.launches)
    browser.transition(workflow)
    assert inputs == (len(replay.taps), len(replay.gestures), len(replay.launches))
    with pytest.raises(InteractionError, match="does not refer to the current post"):
        browser.copy_link(previous)
    assert inputs == (len(replay.taps), len(replay.gestures), len(replay.launches))
    assert browser.browsing_valid


@pytest.mark.parametrize("previous_query", [None, "astronomy"])
def test_recovery_commits_search_query_and_tab_after_interrupted_start(
    search_replay, monkeypatch, previous_query
):
    replay, browser = search_replay
    if previous_query is not None:
        browser.start(ACCOUNT, "search", previous_query, search_tab="reels")
    interrupt_account_return(replay, monkeypatch)
    query = "חלל and étoiles 🪐"
    with pytest.raises(InteractionError, match="lost foreground while reading"):
        browser.start(ACCOUNT, "search", query, search_tab="reels")
    submitted = list(replay.submissions)

    browser.recover()

    observation = browser.observe()
    assert observation.workflow == "search"
    assert observation.post_context["search_query"] == query
    assert observation.post_context["search_tab"] == "reels"
    assert replay.submissions == [*submitted, query]
    assert browser.target == query and browser.search_tab == "reels"
    inputs = len(replay.taps), len(replay.gestures), len(replay.launches)
    browser.transition("search", query, search_tab="reels")
    assert inputs == (len(replay.taps), len(replay.gestures), len(replay.launches))


def test_recovery_to_home_removes_the_previous_search_context(
    search_replay, monkeypatch
):
    replay, browser = search_replay
    browser.start(ACCOUNT, "search", "astronomy", search_tab="reels")
    interrupt_account_return(replay, monkeypatch)
    with pytest.raises(InteractionError, match="lost foreground while reading"):
        browser.transition("home")

    browser.recover()

    observation = browser.observe()
    assert observation.workflow == "home"
    assert "search_query" not in observation.post_context
    assert "search_tab" not in observation.post_context
    assert browser.target == "" and browser.search_tab == "posts"


@pytest.mark.parametrize(
    "account,target,tab,error",
    [
        (None, "", "posts", TypeError),
        (ACCOUNT, "unexpected", "posts", ValueError),
        (ACCOUNT, "", "unknown", ValueError),
    ],
)
def test_rejected_start_arguments_cannot_replace_recovery_context(
    browser_replay, account, target, tab, error
):
    _, browser = browser_replay
    browser.start(ACCOUNT, "reels")
    with pytest.raises(error):
        browser.start(account, "home", target, search_tab=tab)

    browser.recover()

    assert browser.observe().workflow == "reels"
    assert browser.target == "" and browser.search_tab == "posts"


def test_recovery_reverifies_a_requested_account_with_the_same_display_name(
    browser_replay,
):
    replay, browser = browser_replay
    browser.start(ACCOUNT, "home")
    requested = FacebookAccount(
        "https://www.facebook.com/profile.php?id=100000000000002",
        ACCOUNT.display_name,
    )
    with pytest.raises(InteractionError, match="canonical own-profile reference"):
        browser.start(requested, "reels")
    with pytest.raises(InteractionError, match="canonical own-profile reference"):
        browser.recover()
    assert not browser.browsing_valid
    replay.screens["own-settings-link"] = xml("own-settings-link").replace(
        "100000000000001", "100000000000002"
    )

    browser.recover()

    assert browser.observe().workflow == "reels"
    browser.transition("home")
    assert browser.observe().workflow == "home"
    assert browser.browser.verified_account == requested


@pytest.mark.parametrize("failure", ["cancel", "deadline", "version", "foreground"])
def test_failed_recovery_does_not_commit_the_pending_public_context(
    browser_replay, monkeypatch, failure
):
    replay, browser = browser_replay
    browser.start(ACCOUNT, "reels")
    interrupt_account_return(replay, monkeypatch)
    with pytest.raises(InteractionError, match="lost foreground while reading"):
        browser.transition("home")
    if failure == "cancel":
        replay.phone.configure(cancelled=lambda: True)
    elif failure == "deadline":
        replay.phone.configure(deadline=replay.now)
    elif failure == "version":
        replay.version_code += 1
    else:
        monkeypatch.setattr(
            replay,
            "app_current",
            lambda: {"package": "com.example.other", "activity": ".MainActivity"},
        )
    expected = {
        "cancel": InteractionCancelled,
        "deadline": SessionExpired,
    }.get(failure, InteractionError)
    before = len(replay.taps), len(replay.gestures)

    with pytest.raises(expected):
        browser.recover()

    assert not browser.browsing_valid
    assert browser.workflow == "reels"
    assert before == (len(replay.taps), len(replay.gestures))


def test_same_workflow_recovery_keeps_the_earlier_decision_usable(
    browser_replay, monkeypatch
):
    replay, browser = browser_replay
    browser.start(ACCOUNT, "home")
    previous = browser.observe()
    interrupt_account_return(replay, monkeypatch)
    with pytest.raises(InteractionError, match="lost foreground while reading"):
        browser.start(ACCOUNT, "home")

    browser.recover()

    recovered = browser.observe()
    assert recovered.source_key == previous.source_key
    assert recovered.identity != previous.identity
    menu = next(
        label
        for label in previous.post_context["available_actions"]
        if label.startswith("More options for ")
    )
    replay.screens["saved-quick-menu"] = xml("home-saved-quick-menu")
    replay.transitions["home", menu] = "home-quick-menu"

    def save():
        replay.transitions["home", menu] = "saved-quick-menu"
        replay.screen = "saved-sheet"

    replay.transitions["home-quick-menu", "Save post "] = save
    replay.returns.update(
        {"home-quick-menu": "home", "saved-quick-menu": "home", "saved-sheet": "home"}
    )

    browser.set_saved(previous, True)

    assert replay.taps.count("Save post ") == 1
    assert browser.saved_state(browser.observe()) is True
