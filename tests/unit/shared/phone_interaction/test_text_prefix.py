"""Opt-in text continuation retains native scope and exact prefix checks."""

import pytest
from unit.shared.test_phone_interaction_session import (
    keyboard_transport,  # noqa: F401
    scoped_session,
)

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    SessionExpired,
    Status,
)


def broadcasts(raw):
    return [
        call.args[0]
        for call in raw.shell.call_args_list
        if call.args[0][:2] == ["am", "broadcast"]
    ]


@pytest.mark.parametrize(
    "prefix,text", [("a", "astronomy"), ("חל", "חלל and étoiles 🪐"), ("a", "a")]
)
def test_scoped_continuation_keeps_prefix_without_clear_or_typos(prefix, text):
    phone, raw, _, _, _, locator = scoped_session()
    raw.info["text"] = prefix
    phone.enter_text(
        locator, text, expected_prefix=prefix, typos=False, submit="enter"
    ).require()
    assert raw.info["text"] == text
    assert not any("ADB_CLEAR_TEXT" in args for args in broadcasts(raw))
    assert not any(
        call.args[0][:2] == ["input", "keyevent"] for call in raw.shell.call_args_list
    )
    raw.press.assert_called_once_with("enter")
    phone.close(home=False).require()
    assert raw.ime == "user/.Keyboard"


@pytest.mark.parametrize("prefix", ["", "wrong", 3, ["a"]])
def test_invalid_prefix_refuses_before_keyboard_preparation(prefix):
    phone, raw, _, _, _, locator = scoped_session()
    result = phone.enter_text(locator, "astronomy", expected_prefix=prefix)
    assert result.status == Status.FAILED
    raw.long_click.assert_not_called()
    assert not broadcasts(raw) and raw.ime == "user/.Keyboard"
    phone.close(home=False).require()


def test_continuation_requires_native_scope():
    phone, raw, _, _, _, _ = scoped_session()
    result = phone.enter_text("resource-id", "astronomy", expected_prefix="a")
    assert result.status == Status.FAILED
    raw.long_click.assert_not_called()
    assert not broadcasts(raw)
    phone.close(home=False).require()


@pytest.mark.parametrize("timing", ["before", "focus", "next_chunk"])
def test_changed_prefix_prevents_additional_text_and_submission(timing):
    phone, raw, clock, _, _, locator = scoped_session()
    raw.info["text"] = "changed" if timing == "before" else "a"
    if timing == "focus":
        raw.long_click.side_effect = lambda *_: raw.info.update(
            text="changed", focused=True
        )
    if timing == "next_chunk":
        original = clock.sleep

        def sleep(seconds):
            original(seconds)
            if raw.info["text"] == "astronomy":
                raw.info["text"] = "changed"

        clock.sleep = sleep
    result = phone.enter_text(
        locator,
        "astronomy science history",
        expected_prefix="a",
        typos=False,
        submit="enter",
    )
    assert result.status == Status.FAILED
    assert "Retained text changed" in result.detail
    assert len(broadcasts(raw)) == (1 if timing == "next_chunk" else 0)
    raw.press.assert_not_called()
    phone.close(home=False).require()
    assert raw.ime == "user/.Keyboard"


@pytest.mark.parametrize("interruption", ["cancel", "deadline", "foreground"])
def test_refocus_preserves_lifecycle_guards(interruption):
    phone, raw, clock, _, _, locator = scoped_session()
    raw.info["text"] = "a"

    def click(*_):
        raw.info["focused"] = True
        if interruption == "cancel":
            phone.configure(cancelled=lambda: True)
        elif interruption == "deadline":
            phone.configure(deadline=clock())
        else:
            raw.app_current.return_value = {
                "package": "other.app",
                "activity": ".MainActivity",
            }

    raw.long_click.side_effect = click
    if interruption == "foreground":
        result = phone.enter_text(
            locator, "astronomy", expected_prefix="a", typos=False, submit="enter"
        )
        assert result.status == Status.FAILED
    else:
        error = InteractionCancelled if interruption == "cancel" else SessionExpired
        with pytest.raises(error):
            phone.enter_text(
                locator, "astronomy", expected_prefix="a", typos=False, submit="enter"
            )
    assert not broadcasts(raw)
    raw.press.assert_not_called()
    phone.close(home=False).require()
    assert raw.ime == "user/.Keyboard"
