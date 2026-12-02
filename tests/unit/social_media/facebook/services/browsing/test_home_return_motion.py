"""A native Home return with inconsistent layout shifts cannot prove movement."""

import pytest
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_captured_home_return_refuses_unverified_movement(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    for name in ("reels", "before", "after"):
        replay.screens[name] = xml("home-return-motion-" + name)
    replay.transitions["reels", "Home, tab 1 of 6"] = "before"
    replay.next_scroll = "after"
    browser = FacebookBrowser(replay.phone, {"home", "reels"})
    try:
        browser.start(ACCOUNT, "reels")
        replay.taps.clear()
        replay.gestures.clear()
        with pytest.raises(
            InteractionError, match="Cannot verify movement toward the Home toolbar"
        ):
            browser.transition("home")
        assert replay.taps == ["Home, tab 1 of 6"]
        assert len(replay.gestures) == 1
        assert not browser.browsing_valid
        with pytest.raises(InteractionError, match="Recover Facebook before"):
            browser.transition("home")
        assert replay.taps == ["Home, tab 1 of 6"]
        assert len(replay.gestures) == 1
    finally:
        replay.phone.close().require()
