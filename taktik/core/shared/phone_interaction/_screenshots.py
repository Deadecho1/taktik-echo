"""Native screenshots must come from decoded capture data, never a placeholder."""

import base64
import binascii
from io import BytesIO

from adbutils import AdbError
from PIL import Image


def screenshot(device, phone):
    for attempt in range(3):
        phone._check()
        try:
            encoded = device.jsonrpc.takeScreenshot(1, 80)
            if encoded:
                if isinstance(encoded, str):
                    encoded = encoded.encode("ascii")
                encoded = b"".join(encoded.split())
                captured = Image.open(BytesIO(base64.b64decode(encoded, validate=True)))
            else:
                phone._check()
                captured = device.adb_device.screenshot(error_ok=False)
            captured.load()
            phone._check()
            return captured
        except (AdbError, OSError, binascii.Error, ValueError) as error:
            if attempt == 2:
                raise
            phone._emit(
                "screenshot_retry", attempt=attempt + 1, reason=type(error).__name__
            )
            phone.wait(0.2, purpose="backoff")
