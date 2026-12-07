"""A captured panorama corridor must fit a guarded drag without implying movement."""

from dataclasses import replace

import pytest
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.behavior.gesture_primitives import _minimum_controlled_travel
from taktik.core.shared.phone_interaction import InteractionCancelled, InteractionError
from taktik.core.shared.ui.geometry import intersection
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import scroll_region
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def panorama_boundary(monkeypatch, request):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=getattr(request, "param", 1))
    browser = FacebookBrowser(replay.phone, {"home"})
    before = xml("home-short-scroll-before")
    after = xml("home-short-scroll-after")
    replay.screens.update(before=with_home_chrome(before), boundary=after)
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "before"
    original = replay.swipe_points

    def scroll(points, duration):
        if replay.screen == "before":
            replay.gestures.append(points)
            replay.screen = "boundary"
        else:
            return original(points, duration)

    replay.swipe_points = scroll
    try:
        browser.start(ACCOUNT, "home")
        replay.screens["before"] = before
        browser.observe()
        replay.taps.clear()
        replay.gestures.clear()
        browser.advance()
        source = browser.observe()
        native = read_screen(after, (1080, 2340))
        assert source.source_key == native.posts[-1].content_key
        assert len(replay.gestures) == 1
        replay.gestures.clear()
        yield replay, browser, native
    finally:
        replay.phone.close().require()


@pytest.mark.parametrize("panorama_boundary", [1, 7, 19, 42, 73], indirect=True)
def test_public_advance_prepares_short_path_clear_of_panorama_and_controls(
    panorama_boundary,
):
    replay, browser, native = panorama_boundary
    prepared = []

    def stop_before_uncaptured_gesture(points, duration):
        prepared.append(points)
        raise InteractionCancelled("native evidence ends before this gesture")

    replay.swipe_points = stop_before_uncaptured_gesture
    occurrence = browser._occurrence
    with pytest.raises(InteractionCancelled, match="native evidence ends"):
        browser.advance()

    region, exclusions = scroll_region(native)
    assert region[3] - region[1] == 182
    assert native.control("360 photo").bounds in exclusions
    assert all(intersection(region, excluded) is None for excluded in exclusions)
    assert len(prepared) == 1
    assert all(
        region[0] <= x < region[2] and region[1] <= y < region[3]
        for x, y in prepared[0]
    )
    assert abs(prepared[0][-1][1] - prepared[0][0][1]) >= _minimum_controlled_travel(
        native.size[1]
    )
    assert not replay.gestures and not replay.taps
    assert not browser.browsing_valid and browser._occurrence == occurrence


def test_short_scroll_without_native_movement_never_credits_a_successor(
    panorama_boundary,
):
    replay, browser, _ = panorama_boundary
    occurrence = browser._occurrence
    replay.swipe_points = lambda points, duration: replay.gestures.append(points)

    with pytest.raises(InteractionError, match="Cannot verify a successor"):
        browser.advance()

    assert len(replay.gestures) == 8 and not replay.taps
    assert not browser.browsing_valid and browser._occurrence == occurrence


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "version", "foreground"]
)
def test_short_scroll_retains_pre_input_lifecycle_guards(
    panorama_boundary, interruption
):
    replay, browser, _ = panorama_boundary
    if interruption == "cancel":
        replay.phone.configure(cancelled=lambda: True)
    elif interruption == "deadline":
        replay.phone.configure(deadline=replay.now)
    elif interruption == "version":
        replay.version_code += 1
    else:
        replay.app_current = lambda: {
            "package": "com.google.android.apps.nexuslauncher",
            "activity": ".NexusLauncherActivity",
        }

    with pytest.raises((InteractionError, InteractionCancelled)):
        browser.advance()

    assert not replay.gestures and not replay.taps and not browser.browsing_valid


@pytest.mark.parametrize("obstruction", ["short", "narrow", "panorama", "covered"])
def test_short_scroll_still_requires_a_usable_control_free_region(obstruction):
    native = read_screen(xml("home-short-scroll-after"), (1080, 2340))
    regions = {
        "short": (618, 1822, 836, 1942),
        "narrow": (696, 1822, 752, 2004),
        "panorama": native.control("360 photo").bounds,
        "covered": (618, 1822, 836, 2004),
    }
    native = replace(native, scroll_regions=(regions[obstruction],))
    if obstruction == "covered":
        native = replace(native, overlays=(*native.overlays, regions[obstruction]))

    with pytest.raises(InteractionError, match="No native scroll region"):
        scroll_region(native)
