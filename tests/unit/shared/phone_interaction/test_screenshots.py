"""Real uiautomator2/adbutils capture semantics over simulated transports."""

import base64
from io import BytesIO
from unittest.mock import Mock

import pytest
import uiautomator2 as u2
from adbutils import WindowSize
from adbutils.screenshot import ScreenshotExtesion
from PIL import Image

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    Phone,
    SessionExpired,
)
from taktik.core.shared.phone_interaction._device import TaktikDevice


def png(color):
    output = BytesIO()
    Image.new("RGB", (40, 60), color).save(output, format="PNG")
    return output.getvalue()


class AdbScreenshots(ScreenshotExtesion):
    def __init__(self, payloads):
        self.payloads = iter(payloads)
        self.calls = 0

    def shell(self, cmd, encoding=None):
        assert cmd == ["screencap", "-p"]
        self.calls += 1
        return next(self.payloads)

    def window_size(self):
        return WindowSize(40, 60)

    @property
    def sync(self):
        raise AssertionError("Unexpected file transfer")

    def framebuffer(self):
        raise AssertionError("Unexpected framebuffer fallback")


def native_phone(payloads, *, rpc=None):
    raw = object.__new__(u2.Device)
    raw._dev = AdbScreenshots(payloads)
    raw.jsonrpc_call = Mock(return_value=rpc)
    phone = Phone(TaktikDevice(raw, "screenshot-fixture"), sleep=lambda _: None)
    return phone, raw


def test_exhausted_native_capture_cannot_return_fabricated_black_frame():
    phone, raw = native_phone([b"capture failed"] * 3)
    with pytest.raises(InteractionError):
        phone.read("screenshot")
    assert raw.adb_device.calls == 3


def test_transient_capture_failure_retries_read_without_fabricated_frame():
    phone, raw = native_phone([b"capture failed", png((21, 42, 63))])
    captured = phone.read("screenshot")
    assert captured.getpixel((0, 0)) == (21, 42, 63)
    assert raw.adb_device.calls == 2


@pytest.mark.parametrize("color", [(0, 0, 0), (21, 42, 63)])
def test_valid_adb_capture_including_real_black_is_preserved(color):
    phone, raw = native_phone([png(color)])
    assert phone.read("screenshot").getpixel((0, 0)) == color
    assert raw.adb_device.calls == 1


@pytest.mark.parametrize("wrapped", [False, True])
def test_native_rpc_capture_does_not_use_adb_fallback(wrapped):
    encoded = base64.encodebytes if wrapped else base64.b64encode
    phone, raw = native_phone([], rpc=encoded(png((21, 42, 63))).decode())
    assert phone.read("screenshot").getpixel((0, 0)) == (21, 42, 63)
    assert raw.adb_device.calls == 0


@pytest.mark.parametrize(
    "payload",
    [
        "invalid-base64",
        base64.b64encode(b"not an image").decode(),
        base64.b64encode(png(0)[:40]).decode(),
    ],
)
def test_malformed_rpc_capture_fails_after_bounded_reads(payload):
    phone, raw = native_phone([], rpc=payload)
    with pytest.raises(InteractionError):
        phone.read("screenshot")
    assert raw.jsonrpc_call.call_count == 3
    assert raw.adb_device.calls == 0


@pytest.mark.parametrize("interruption", ["cancel", "deadline"])
def test_interruption_between_rpc_and_adb_preserves_type_and_stops_reads(interruption):
    phone, raw = native_phone([])

    def interrupt(*args, **kwargs):
        if interruption == "cancel":
            phone.configure(cancelled=lambda: True)
        else:
            phone.configure(deadline=0)

    raw.jsonrpc_call.side_effect = interrupt
    with pytest.raises(
        InteractionCancelled if interruption == "cancel" else SessionExpired
    ):
        phone.read("screenshot")
    assert raw.adb_device.calls == 0
    assert raw.jsonrpc_call.call_count == 1


def test_deadline_during_retry_wait_prevents_another_capture():
    phone, raw = native_phone([b"capture failed"] * 3)
    now = 0.0

    def advance(seconds):
        nonlocal now
        now += seconds

    phone._clock = lambda: now
    phone._sleep = advance
    phone.configure(deadline=0.1)
    with pytest.raises(SessionExpired):
        phone.read("screenshot")
    assert raw.adb_device.calls == 1
    assert raw.jsonrpc_call.call_count == 1
