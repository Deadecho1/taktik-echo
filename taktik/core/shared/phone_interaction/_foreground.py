"""Name the foreground app from Android's focused activity."""

import re

# Android 13 closes the record's brace before the task id and Android 16 after
# it, so the activity name ends at whichever comes first.
_FOCUSED_ACTIVITY = re.compile(
    r"^\s*mFocusedApp=ActivityRecord\{\S+ \S+ (?P<package>[^\s/}]+)/(?P<activity>[^\s}]+)",
    re.MULTILINE,
)


def focused_app(window_displays):
    """Package and activity of the focused activity in `dumpsys window displays`.

    A display without a focused activity prints `mFocusedApp=null` and is passed over.
    """
    focused = _FOCUSED_ACTIVITY.search(window_displays)
    return focused.groupdict() if focused else None
