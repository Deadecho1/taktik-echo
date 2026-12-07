"""Read the foreground app from the focused activity, through the public Phone."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from taktik.core.shared.phone_interaction import Phone
from taktik.core.shared.phone_interaction._device import TaktikDevice
from taktik.core.shared.phone_interaction._foreground import focused_app

# Focus lines as `dumpsys window displays` prints them on the two layouts seen.
ANDROID_13 = """  mLayoutSeq=1021
  mCurrentFocus=Window{bf4ccc u0 com.facebook.katana/com.facebook.katana.LoginActivity}
  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}
    mFocusedWindow=Window{bf4ccc u0 com.facebook.katana/com.facebook.katana.LoginActivity}
"""
ANDROID_16 = """  mLayoutSeq=388
  mCurrentFocus=Window{3a62399 u0 com.twitter.android/com.twitter.app.main.MainActivity}
  mFocusedApp=ActivityRecord{125749387 u0 com.twitter.android/com.twitter.app.main.MainActivity t117}
    mFocusedWindow=Window{3a62399 u0 com.twitter.android/com.twitter.app.main.MainActivity}
"""
SHADE_OVER_APP = """  mCurrentFocus=Window{71a2c0 u0 NotificationShade}
  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}
"""
SECOND_DISPLAY_FIRST = """  mCurrentFocus=null
  mFocusedApp=null
  mCurrentFocus=Window{bf4ccc u0 com.facebook.katana/com.facebook.katana.LoginActivity}
  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}
"""
NOTHING_FOCUSED = "  mCurrentFocus=null\n  mFocusedApp=null\n"

LAUNCHER = {"package": "example.home", "activity": ".HomeActivity"}


@pytest.mark.parametrize(
    "dump,app",
    [
        (ANDROID_13, {"package": "com.facebook.katana", "activity": ".LoginActivity"}),
        (
            ANDROID_16,
            {
                "package": "com.twitter.android",
                "activity": "com.twitter.app.main.MainActivity",
            },
        ),
        (
            SHADE_OVER_APP,
            {"package": "com.facebook.katana", "activity": ".LoginActivity"},
        ),
        (
            SECOND_DISPLAY_FIRST,
            {"package": "com.facebook.katana", "activity": ".LoginActivity"},
        ),
        (NOTHING_FOCUSED, None),
        ("", None),
    ],
    ids=[
        "android-13",
        "android-16",
        "system-window-over-the-app",
        "display-without-focus-first",
        "nothing-focused",
        "empty-dump",
    ],
)
def test_the_focused_activity_names_the_foreground_app(dump, app):
    assert focused_app(dump) == app


def phone_reporting(dump=None, exit_code=0):
    raw = Mock()
    # Task order, which is what the library reads on Android 13 and later.
    raw.app_current.return_value = LAUNCHER

    def shell(args, **kwargs):
        if dump is None:
            raise OSError("adb transport closed")
        assert args == ["dumpsys", "window", "displays"]
        return SimpleNamespace(output=dump, exit_code=exit_code)

    raw.shell.side_effect = shell
    return Phone(TaktikDevice(raw, "fixture")), raw


def test_the_focused_app_wins_over_an_app_that_is_only_last_in_task_order():
    phone, raw = phone_reporting(ANDROID_13)
    assert phone.read("app") == {
        "package": "com.facebook.katana",
        "activity": ".LoginActivity",
    }
    raw.app_current.assert_not_called()


@pytest.mark.parametrize(
    "dump,exit_code",
    [(NOTHING_FOCUSED, 0), ("", 0), ("Can't find service: window", 1), (None, 0)],
    ids=["nothing-focused", "empty-dump", "command-failed", "transport-error"],
)
def test_without_a_focused_activity_the_library_answer_is_used(dump, exit_code):
    phone, raw = phone_reporting(dump, exit_code)
    assert phone.read("app") == LAUNCHER
    raw.app_current.assert_called_once_with()


def test_a_device_without_a_shell_uses_the_library_answer():
    raw = Mock(spec=["app_current"])
    raw.app_current.return_value = LAUNCHER
    assert Phone(TaktikDevice(raw, "fixture")).read("app") == LAUNCHER
