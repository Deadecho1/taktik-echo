"""Only the pinned Reddit build is driven, and a refusal lasts until the session closes."""

import pytest
from unit.social_media.reddit.replay import MANIFEST, Replay

from taktik.core.shared.phone_interaction import (
    AppInfo,
    InteractionCancelled,
    InteractionError,
)

PINNED = AppInfo(
    MANIFEST["package"], True, MANIFEST["version_name"], MANIFEST["version_code"]
)
OTHER_BUILDS = [
    ("version_name", "2026.48.3"),
    ("version_code", MANIFEST["version_code"] + 1),
    ("installed", False),
]


def version():
    from taktik.core.social_media.reddit.services.browsing import version

    return version


def test_a_reddit_error_is_an_interaction_error():
    assert issubclass(version().RedditError, InteractionError)


def test_the_pinned_build_is_accepted_without_any_input():
    replay = Replay()
    guard = version().VersionGuard(replay.phone)
    assert guard.check() == PINNED
    assert not guard.refused
    assert not (replay.launches or replay.taps or replay.gestures or replay.keys)


@pytest.mark.parametrize("field,value", OTHER_BUILDS)
def test_another_build_or_a_missing_app_is_refused_with_the_required_build(
    field, value
):
    replay = Replay()
    setattr(replay, field, value)
    guard = version().VersionGuard(replay.phone)
    with pytest.raises(
        version().RedditError, match=r"Reddit requires 2026\.48\.2 \(2648040\)"
    ):
        guard.check()
    assert guard.refused
    assert not (replay.launches or replay.taps or replay.gestures or replay.keys)


@pytest.mark.parametrize("field,value", OTHER_BUILDS)
def test_a_refusal_lasts_after_the_pinned_build_is_back(field, value):
    replay = Replay()
    guard = version().VersionGuard(replay.phone)
    original = getattr(replay, field)
    setattr(replay, field, value)
    with pytest.raises(version().RedditError):
        guard.check()
    setattr(replay, field, original)
    for _ in range(2):
        with pytest.raises(version().RedditError, match="close the session"):
            guard.check()


def test_an_interrupted_check_also_ends_verification():
    replay = Replay()
    guard = version().VersionGuard(replay.phone)
    interrupted = True
    replay.phone.configure(cancelled=lambda: interrupted)
    with pytest.raises(InteractionCancelled):
        guard.check()
    interrupted = False
    with pytest.raises(version().RedditError, match="close the session"):
        guard.check()


def test_a_new_guard_checks_the_build_again():
    replay = Replay()
    replay.version_code += 1
    with pytest.raises(version().RedditError):
        version().VersionGuard(replay.phone).check()
    replay.version_code -= 1
    assert version().VersionGuard(replay.phone).check() == PINNED
