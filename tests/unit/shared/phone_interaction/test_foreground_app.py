"""Read the foreground app from the focused activity, through the public Phone."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from unit.shared.phone_interaction.focused_activity import (
    DISPLAY_0,
    HEADER,
    FocusedShell,
    focused_dump,
)

from taktik.core.shared.phone_interaction import ForegroundApp, InteractionError, Phone
from taktik.core.shared.phone_interaction._device import TaktikDevice
from taktik.core.shared.phone_interaction._foreground import focused_app

# Focus lines as `dumpsys window displays` prints them on the two layouts seen.
ANDROID_13 = (
    HEADER
    + DISPLAY_0
    + """  mLayoutSeq=1021
  mCurrentFocus=Window{bf4ccc u0 com.facebook.katana/com.facebook.katana.LoginActivity}
  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}
    mFocusedWindow=Window{bf4ccc u0 com.facebook.katana/com.facebook.katana.LoginActivity}
"""
)
ANDROID_16 = (
    HEADER
    + DISPLAY_0
    + """  mLayoutSeq=388
  mCurrentFocus=Window{3a62399 u0 com.twitter.android/com.twitter.app.main.MainActivity}
  mFocusedApp=ActivityRecord{125749387 u0 com.twitter.android/com.twitter.app.main.MainActivity t117}
    mFocusedWindow=Window{3a62399 u0 com.twitter.android/com.twitter.app.main.MainActivity}
"""
)
UNINDENTED_WRAP = (
    "---- TIME 07/12/2026 12:48:28 ----\n"
    + HEADER
    + DISPLAY_0
    + """    init=1440x3216 480dpi base=1440x3216 640dpi
mIsDensityForced=true
  mFocusedApp=ActivityRecord{169631791 u0 com.android.launcher/.Launcher t5}
"""
)
SHADE_OVER_APP = (
    DISPLAY_0
    + """  mCurrentFocus=Window{71a2c0 u0 NotificationShade}
  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}
"""
)
SECONDARY_DISPLAY_FIRST = (
    HEADER
    + """  Display: mDisplayId=2
  mCurrentFocus=Window{9c1d2e u0 com.android.launcher3/com.android.launcher3.SecondaryDisplayLauncher}
  mFocusedApp=ActivityRecord{4b7e0a1 u0 com.android.launcher3/.SecondaryDisplayLauncher t3}
"""
    + DISPLAY_0
    + """  mCurrentFocus=Window{bf4ccc u0 com.facebook.katana/com.facebook.katana.LoginActivity}
  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}
"""
)
SECONDARY_DISPLAY_ONLY_FOCUSED = (
    DISPLAY_0
    + """  mCurrentFocus=null
  mFocusedApp=null
  Display: mDisplayId=2
  mFocusedApp=ActivityRecord{4b7e0a1 u0 com.android.launcher3/.SecondaryDisplayLauncher t3}
"""
)
EXTRA_SECTION_AFTER_DISPLAY_0 = (
    DISPLAY_0
    + """  mFocusedApp=null
WINDOW MANAGER DISPLAY CONTENTS (EXT)
  mFocusedApp=ActivityRecord{4b7e0a1 u0 com.android.launcher3/.SecondaryDisplayLauncher t3}
"""
)
NOTHING_FOCUSED = DISPLAY_0 + "  mCurrentFocus=null\n  mFocusedApp=null\n"
NO_DISPLAY_HEADER = "  mFocusedApp=ActivityRecord{ed8f81a u0 com.facebook.katana/.LoginActivity} t249}\n"

# What the library's `app_current()` returns: Android's short activity form plus a pid.
LAUNCHER = {"package": "example.home", "activity": ".HomeActivity", "pid": 1203}
FACEBOOK = ForegroundApp("com.facebook.katana", "com.facebook.katana.LoginActivity")


@pytest.mark.parametrize(
    "dump,app",
    [
        (ANDROID_13, FACEBOOK),
        (
            ANDROID_16,
            ForegroundApp("com.twitter.android", "com.twitter.app.main.MainActivity"),
        ),
        (
            UNINDENTED_WRAP,
            ForegroundApp("com.android.launcher", "com.android.launcher.Launcher"),
        ),
        (SHADE_OVER_APP, FACEBOOK),
        (SECONDARY_DISPLAY_FIRST, FACEBOOK),
        (SECONDARY_DISPLAY_ONLY_FOCUSED, None),
        (EXTRA_SECTION_AFTER_DISPLAY_0, None),
        (NOTHING_FOCUSED, None),
        (NO_DISPLAY_HEADER, None),
        ("", None),
    ],
    ids=[
        "android-13",
        "android-16",
        "unindented-wrapped-display-line",
        "system-window-over-the-app",
        "secondary-display-first",
        "only-a-secondary-display-focused",
        "section-after-display-0",
        "nothing-focused",
        "no-display-0",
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
    assert phone.read("app") == FACEBOOK
    raw.app_current.assert_not_called()


@pytest.mark.parametrize(
    "dump,exit_code",
    [
        (NOTHING_FOCUSED, 0),
        (SECONDARY_DISPLAY_ONLY_FOCUSED, 0),
        ("", 0),
        ("Can't find service: window", 1),
        (None, 0),
    ],
    ids=[
        "nothing-focused",
        "only-a-secondary-display-focused",
        "empty-dump",
        "command-failed",
        "transport-error",
    ],
)
def test_without_a_focused_activity_the_library_answer_is_used(dump, exit_code):
    phone, raw = phone_reporting(dump, exit_code)
    assert phone.read("app") == ForegroundApp(
        "example.home", "example.home.HomeActivity"
    )
    raw.app_current.assert_called_once_with()


def test_a_library_answer_that_names_no_activity_is_an_interaction_error():
    phone, raw = phone_reporting(NOTHING_FOCUSED)
    raw.app_current.return_value = {"package": "example.home"}
    with pytest.raises(InteractionError, match="foreground app"):
        phone.read("app")


@pytest.mark.parametrize(
    "activity",
    ["com.twitter.app.main.MainActivity", "example.other.Activity"],
    ids=["same-package", "another-package"],
)
def test_a_fully_qualified_activity_is_kept_as_android_printed_it(activity):
    assert ForegroundApp("com.twitter.android", activity).activity == activity


def test_a_short_activity_name_is_expanded_against_the_package():
    assert ForegroundApp("com.facebook.katana", ".LoginActivity") == FACEBOOK


def test_the_fake_phones_focus_answer_names_its_package():
    assert focused_app(focused_dump("com.example.app")) == ForegroundApp(
        "com.example.app", "com.example.app.MainActivity"
    )


class FocusedOnly(FocusedShell):
    def foreground(self):
        return "com.example.app"


def test_the_fake_phones_shell_fails_the_test_on_any_other_command():
    device = TaktikDevice(FocusedOnly(), "fixture")
    assert Phone(device).read("app").package == "com.example.app"
    with pytest.raises(pytest.fail.Exception, match="Unexpected Android command"):
        device.shell(["input", "keyevent", "BACK"])
