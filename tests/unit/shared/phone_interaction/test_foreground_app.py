"""`Phone.read("app")` names the app that owns the focused activity."""

from unittest.mock import Mock

import pytest
from unit.shared.device.window_displays import (
    ANDROID_13,
    FACEBOOK_LOGIN,
    LAUNCHER,
    NOTHING_FOCUSED,
    WindowDisplaysPhone,
)
from unit.shared.phone_interaction.focused_activity import FocusedShell, focused_dump

from taktik.core.shared.device.app_inspection import focused_app
from taktik.core.shared.phone_interaction import InteractionError, Phone, Status
from taktik.core.shared.phone_interaction._device import TaktikDevice


def test_the_focused_app_wins_over_an_app_that_is_only_last_in_task_order():
    raw = WindowDisplaysPhone(ANDROID_13)

    assert Phone(TaktikDevice(raw, "fixture")).read("app") == FACEBOOK_LOGIN
    assert raw.app_current_calls == 0


@pytest.mark.parametrize(
    "dump", [NOTHING_FOCUSED, None], ids=["nothing-focused", "transport-error"]
)
def test_without_a_focused_activity_the_library_answer_is_used(dump):
    raw = WindowDisplaysPhone(dump)

    assert Phone(TaktikDevice(raw, "fixture")).read("app") == LAUNCHER
    assert raw.app_current_calls == 1


def test_a_device_without_an_app_read_answers_from_the_dump():
    raw = Mock(spec=["shell"])
    raw.shell.side_effect = WindowDisplaysPhone(ANDROID_13).shell

    assert Phone(TaktikDevice(raw, "fixture")).read("app") == FACEBOOK_LOGIN


def test_a_library_failure_is_an_uncertain_read():
    raw = WindowDisplaysPhone(NOTHING_FOCUSED)
    raw.app_current = Mock(side_effect=RuntimeError("Couldn't get focused app"))

    with pytest.raises(InteractionError) as raised:
        Phone(TaktikDevice(raw, "fixture")).read("app")

    assert raised.value.result.status == Status.UNCERTAIN


def test_a_device_without_an_app_read_or_a_focused_activity_is_unsupported():
    raw = Mock(spec=["shell"])
    raw.shell.side_effect = WindowDisplaysPhone(NOTHING_FOCUSED).shell

    with pytest.raises(InteractionError) as raised:
        Phone(TaktikDevice(raw, "fixture")).read("app")

    assert raised.value.result.status == Status.UNSUPPORTED


def test_the_fake_phones_focus_answer_names_its_package():
    assert focused_app(focused_dump("com.example.app")) == {
        "package": "com.example.app",
        "activity": "com.example.app.MainActivity",
    }


class FocusedOnly(FocusedShell):
    def foreground(self):
        return "com.example.app"


def test_the_fake_phones_shell_fails_the_test_on_any_other_command():
    device = TaktikDevice(FocusedOnly(), "fixture")
    assert Phone(device).read("app")["package"] == "com.example.app"
    with pytest.raises(pytest.fail.Exception, match="Unexpected Android command"):
        device.shell(["input", "keyevent", "BACK"])
