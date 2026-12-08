"""Instagram's app checks name the app that owns the focused activity, not the last in task order."""

import types
from unittest.mock import Mock

from unit.shared.device.window_displays import WindowDisplaysPhone

from taktik.core.social_media.instagram.actions.base.base_action import app_management
from taktik.core.social_media.instagram.actions.base.base_action.app_management import (
    AppManagementMixin,
)

INSTAGRAM_IN_FRONT = """  Display: mDisplayId=0
  mFocusedApp=ActivityRecord{ed8f81a u0 com.instagram.android/com.instagram.mainactivity.InstagramMainActivity t12}
"""


def _instagram_actions():
    return types.SimpleNamespace(
        device=WindowDisplaysPhone(INSTAGRAM_IN_FRONT),
        logger=Mock(),
        _method_stats={},
    )


def test_instagram_is_open_when_it_owns_the_focused_activity(monkeypatch):
    monkeypatch.setattr(
        app_management, "get_active_package", lambda: "com.instagram.android"
    )

    assert AppManagementMixin._is_instagram_open(_instagram_actions())


def test_the_screen_debug_names_the_focused_activity():
    actions = _instagram_actions()

    AppManagementMixin._debug_current_screen(actions)

    logged = [call.args[0] for call in actions.logger.debug.call_args_list]
    assert any(
        "com.instagram.mainactivity.InstagramMainActivity" in line for line in logged
    )
    assert actions.device.app_current_calls == 0
