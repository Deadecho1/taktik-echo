"""Name the foreground app from Android's focused activity."""

import re
from dataclasses import dataclass

# Every display prints its own focused activity, and Taktik acts on display 0.
# Its section ends at the next display or the next window manager section. Some
# vendors wrap long display lines without indent, so indentation cannot end it.
_DEFAULT_DISPLAY = re.compile(
    r"^[ \t]*Display: mDisplayId=0\b.*?"
    r"(?=^[ \t]*Display: mDisplayId=|^WINDOW MANAGER |\Z)",
    re.MULTILINE | re.DOTALL,
)
# Android 13 closes the record's brace before the task id and Android 16 after
# it, so the activity name ends at whichever comes first.
_FOCUSED_ACTIVITY = re.compile(
    r"^\s*mFocusedApp=ActivityRecord\{\S+ \S+ (?P<package>[^\s/}]+)/(?P<activity>[^\s}]+)",
    re.MULTILINE,
)


@dataclass(frozen=True)
class ForegroundApp:
    """The app in front, as `Phone.read("app")` returns it.

    `activity` is always the fully qualified class name, also when Android prints
    it in the short `.Name` form that is relative to the package.
    """

    package: str
    activity: str

    @classmethod
    def named(cls, package, activity):
        """The app as Android names it, with a short activity name expanded."""
        if activity.startswith("."):
            activity = package + activity
        return cls(package, activity)


def focused_app(window_displays):
    """Display 0's focused activity in `dumpsys window displays`, as a ForegroundApp.

    None when the dump has no display 0 or it prints `mFocusedApp=null`.
    """
    display = _DEFAULT_DISPLAY.search(window_displays)
    focused = display and _FOCUSED_ACTIVITY.search(display.group())
    return ForegroundApp.named(**focused.groupdict()) if focused else None
