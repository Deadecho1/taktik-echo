"""The steps every browser of a native Android app shares: launch, screen reads, taps and frames."""

import io

import pytest
from PIL import Image
from unit.shared.captured_screen_phone import CapturedScreenPhone

from taktik.core.shared.browsing import (
    PLATFORM_ACTIONS,
    PLATFORM_WORKFLOWS,
    PlatformError,
)
from taktik.core.shared.native_app_browser import (
    FRAME_BOX,
    LAUNCH_READS,
    NativeAppBrowser,
)
from taktik.core.shared.phone_interaction import InteractionError

PACKAGE = "com.example.sample"
SIZE = (1080, 2400)


def screen(package, app_bounds):
    return (
        '<?xml version="1.0" encoding="UTF-8"?><hierarchy rotation="0">'
        f'<node index="0" text="" resource-id="" class="android.widget.FrameLayout" package="{package}" '
        f'bounds="{app_bounds}" selected="false" />'
        "</hierarchy>"
    )


SCREENS = {
    "app": screen(PACKAGE, "[0,0][1080,2400]"),
    "pip": screen(PACKAGE, "[0,0][540,1200]"),
    "launcher": screen("com.example.launcher", "[0,0][1080,2400]"),
    "unreadable": "<hierarchy",
}


class LaunchingPhone(CapturedScreenPhone):
    def app_start(self, package, activity=None):
        self.inputs.append(("launch", package))


class SampleError(InteractionError):
    """The sample app's refusals."""


class SampleApp(NativeAppBrowser):
    name = "sample"
    display_name = "Sample"
    package = PACKAGE
    unavailable_workflows = "Sample supports feed."
    error_type = SampleError

    def __init__(self, phone):
        super().__init__(phone)
        self.tabs = []

    def go_tab(self, name):
        self.tabs.append(name)

    def _profile_handle(self):
        return "sample.user"

    def start(self, account, workflow, target=""):
        pass

    def transition(self, workflow, target=""):
        pass

    def observe(self, frame_count=1, interval=1.0, previous=None):
        pass

    def act(self, action, observation):
        pass

    def advance(self):
        pass


@pytest.fixture
def device(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    monkeypatch.setitem(PLATFORM_WORKFLOWS, "sample", ["feed"])
    monkeypatch.setitem(PLATFORM_ACTIONS, "sample", ["skip"])
    return LaunchingPhone(SCREENS, "app", size=SIZE, package=PACKAGE)


@pytest.fixture
def app(device):
    return SampleApp(device.phone)


def test_a_new_browser_knows_the_screen_size_and_starts_with_the_caption_closed(app):
    assert (app.width, app.height) == SIZE
    assert not app.expanded
    assert not app.caption_open


def app_node(root):
    return next(node for node in root.iter() if node.get("package"))


def test_the_screen_reads_while_the_app_covers_at_least_half_of_it(app):
    assert app_node(app.snapshot()).get("package") == PACKAGE


@pytest.mark.parametrize("shown", ["pip", "launcher"])
def test_the_screen_is_refused_while_the_app_covers_less_than_half_of_it(
    device, app, shown
):
    device.screen = shown
    with pytest.raises(PlatformError, match="Sample is not the foreground app."):
        app.snapshot()


def test_an_unreadable_screen_is_refused_with_the_app_s_name(device, app):
    device.screen = "unreadable"
    with pytest.raises(PlatformError, match="Cannot read Sample's screen"):
        app.snapshot()


def test_launch_returns_once_the_app_s_screen_reads(device, app):
    app.launch()
    assert device.inputs == [("launch", PACKAGE)]
    assert device.reads == 1


def test_launch_gives_up_after_its_reads_when_the_app_never_shows(device, app):
    device.screen = "launcher"
    with pytest.raises(PlatformError, match="Sample is not the foreground app."):
        app.launch()
    assert device.reads == LAUNCH_READS


def test_the_current_account_is_read_from_the_profile_tab(device, app):
    assert app.start_current_account() == "sample.user"
    assert device.inputs == [("launch", PACKAGE)]
    assert app.tabs == ["profile_tab"]


def test_a_tap_lands_on_the_node(device, app):
    app.tap(app_node(app.snapshot()))
    assert [step[0] for step in device.inputs] == ["tap"]


def test_frames_are_jpeg_crops_no_larger_than_the_frame_box(app):
    frames = app.capture_frames((0, 0, 1080, 2400), 3, 0.5)
    assert len(frames) == 3
    for frame in frames:
        image = Image.open(io.BytesIO(frame))
        assert image.format == "JPEG"
        assert image.width <= FRAME_BOX[0] and image.height <= FRAME_BOX[1]
