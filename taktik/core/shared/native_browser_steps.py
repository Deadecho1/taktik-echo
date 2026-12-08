"""Steps the Instagram and TikTok browsers take the same way on the phone."""

import io

from taktik.core.shared.browsing import PlatformError

LAUNCH_READS = 10
FRAME_BOX = (1024, 1024)


def launch(app, package):
    """Open the app, then wait until a snapshot of its screen reads."""
    app.phone.command("launch", package).require()
    for attempt in range(LAUNCH_READS):
        try:
            app.snapshot()
            return
        except PlatformError:
            if attempt == LAUNCH_READS - 1:
                raise
            app.sleep(0.3)


def capture_frames(phone, crop, count, interval):
    """JPEG frames of the `crop` region of the screen, `interval` seconds apart."""
    frames = []
    for index in range(count):
        if index:
            phone.wait(interval, purpose="frame")
        image = phone.read("screenshot").crop(crop).convert("RGB")
        image.thumbnail(FRAME_BOX)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=80)
        frames.append(buffer.getvalue())
    return frames
