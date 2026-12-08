"""When the Threads UI does not appear, the diagnostic names the app that owns the focused activity."""

from types import SimpleNamespace

from unit.shared.device.window_displays import ANDROID_13, WindowDisplaysPhone

from taktik.core.social_media.threads.workflows._common import _diagnose_missing_anchor


class _PhoneShowingNothing(WindowDisplaysPhone):
    def xpath(self, _selector):
        return SimpleNamespace(all=list)


def test_the_diagnostic_names_the_focused_app():
    lines = []

    _diagnose_missing_anchor(
        _PhoneShowingNothing(ANDROID_13),
        lambda level, message: lines.append((level, message)),
    )

    errors = [message for level, message in lines if level == "error"]
    assert any(
        message.endswith(
            "foreground package='com.facebook.katana' activity='com.facebook.katana.LoginActivity'"
        )
        for message in errors
    )
