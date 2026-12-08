"""Evidence capture reads the clipboard, which some Android versions refuse to share."""

from types import SimpleNamespace

import pytest

from taktik.core.shared.browsing_evidence import clipboard
from taktik.core.shared.phone_interaction._session import (
    InteractionError,
    Result,
    Status,
)


def app_whose_clipboard_read(outcome):
    def read(what):
        assert what == "clipboard"
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    return SimpleNamespace(phone=SimpleNamespace(read=read))


def refused(status):
    return InteractionError("clipboard", result=Result(status, detail="clipboard"))


def test_the_clipboard_text_is_read_stripped():
    assert clipboard(app_whose_clipboard_read(" https://example.com/p/1 \n")) == "https://example.com/p/1"


def test_a_device_that_denies_the_clipboard_reads_as_empty():
    assert clipboard(app_whose_clipboard_read(refused(Status.UNSUPPORTED))) == ""


@pytest.mark.parametrize("status", [Status.FAILED, Status.UNCERTAIN])
def test_any_other_failed_read_is_raised(status):
    with pytest.raises(InteractionError):
        clipboard(app_whose_clipboard_read(refused(status)))
