from types import SimpleNamespace
from typing import ClassVar

import pytest
from uiautomator2.abstract import ShellResponse
from unit.shared.device.window_displays import (
    DISPLAY_0,
    HEADER,
    LAUNCHER,
    WindowDisplaysPhone,
)

from taktik.core.shared.device import app_inspection
from taktik.core.social_media.youtube.workflows.account.account_workflow import (
    YouTubeAccountWorkflow,
)

YOUTUBE_INSTALLED = "package:com.google.android.youtube\n"

YOUTUBE_FOCUSED = (
    HEADER
    + DISPLAY_0
    + """  mCurrentFocus=Window{4c1a2e u0 com.google.android.youtube/com.google.android.apps.youtube.app.watchwhile.MainActivity}
  mFocusedApp=ActivityRecord{125749387 u0 com.google.android.youtube/com.google.android.apps.youtube.app.watchwhile.MainActivity t118}
"""
)
SHADE_OVER_YOUTUBE = (
    HEADER
    + DISPLAY_0
    + """  mCurrentFocus=Window{71a2c0 u0 NotificationShade}
  mFocusedApp=ActivityRecord{125749387 u0 com.google.android.youtube/com.google.android.apps.youtube.app.watchwhile.MainActivity t118}
"""
)
NOTIFICATION_PROMPT_OVER_YOUTUBE = (
    HEADER
    + DISPLAY_0
    + """  mCurrentFocus=Window{8e3b51f u0 com.google.android.permissioncontroller/com.android.permissioncontroller.permission.ui.GrantPermissionsActivity}
  mFocusedApp=ActivityRecord{230887113 u0 com.google.android.permissioncontroller/com.android.permissioncontroller.permission.ui.GrantPermissionsActivity t118}
"""
)
DENY_BUTTON = "com.android.permissioncontroller:id/permission_deny_button"
GOOGLE_DENY_BUTTON = "com.google.android.permissioncontroller:id/permission_deny_button"
SECOND_ASK_DENY_BUTTON = (
    "com.android.permissioncontroller:id/permission_deny_and_dont_ask_again_button"
)
YOUTUBE_ON_SECONDARY_DISPLAY = (
    HEADER
    + DISPLAY_0
    + """  mFocusedApp=ActivityRecord{169631791 u0 example.home/.HomeActivity t5}
  Display: mDisplayId=2
  mFocusedApp=ActivityRecord{4b7e0a1 u0 com.google.android.youtube/com.google.android.apps.youtube.app.watchwhile.MainActivity t9}
"""
)


@pytest.fixture(autouse=True)
def installed_packages(monkeypatch):
    """What `pm list packages` prints on the phone; a test sets `listing` to change it."""
    packages = SimpleNamespace(listing=YOUTUBE_INSTALLED)
    monkeypatch.setattr(
        app_inspection,
        "run_adb_shell_process",
        lambda _device_id, _args, **_kwargs: SimpleNamespace(stdout=packages.listing),
    )
    return packages


class FakeElement:
    def __init__(self, exists=False):
        self._exists = exists
        self.clicked = False

    def exists(self, timeout=0):
        return self._exists

    def click(self):
        self.clicked = True


class FakeDevice(WindowDisplaysPhone):
    """Records the launches and the workflow's own shell commands."""

    def __init__(self, dump=YOUTUBE_FOCUSED):
        super().__init__(dump)
        self.app_starts = []
        self.shell_calls = []
        self.query_calls = []

    def app_start(self, package_name, activity=None):
        self.app_starts.append((package_name, activity))

    def shell(self, command, timeout=60):
        if isinstance(command, list):
            return super().shell(command, timeout)
        self.shell_calls.append(command)
        return ShellResponse("", 0)

    def dump_hierarchy(self, compressed=False):
        return "<hierarchy />"

    def __call__(self, *args, **kwargs):
        self.query_calls.append((args, kwargs))
        return FakeElement(False)


class NotificationPromptPhone(FakeDevice):
    """Opens YouTube behind Android's notification prompt; tapping `deny_button` closes it."""

    def __init__(self, deny_button=DENY_BUTTON, *, closes_on_tap=True):
        super().__init__(NOTIFICATION_PROMPT_OVER_YOUTUBE)
        self.deny_button = deny_button
        self.closes_on_tap = closes_on_tap
        self.prompt_shown = True
        self.tapped = []

    def xpath(self, query):
        return PromptButton(self, query)

    def tap_deny(self):
        self.tapped.append(self.deny_button)
        if self.closes_on_tap:
            self.prompt_shown = False
            self.dump = YOUTUBE_FOCUSED


class PromptButton:
    """An xpath query answered against the deny button's id, the way the hierarchy would."""

    def __init__(self, phone, query):
        self.phone = phone
        self.query = query

    def wait(self, timeout=None):
        owner, token = self.phone.deny_button.split(":id/")
        return (
            self.phone.prompt_shown
            and f'="{token}"' in self.query
            and f'"{owner}:id/"' in self.query
        )

    def click(self):
        self.phone.tap_deny()


class FakeNotifier:
    def __init__(self):
        self.statuses = []
        self.logs = []

    def status(self, status, message):
        self.statuses.append((status, message))

    def log(self, level, message):
        self.logs.append((level, message))


class FakeGmailWorkflow:
    calls: ClassVar[list] = []

    def __init__(self, device, device_id, notifier=None):
        self.device = device
        self.device_id = device_id
        self.notifier = notifier

    def ensure_account_added(self, email, password):
        self.calls.append((self.device, self.device_id, self.notifier, email, password))
        return {"success": True, "message": "ok"}


class FakeRepository:
    def __init__(self):
        self.upserts = []

    def upsert(self, email, device_id):
        self.upserts.append((email, device_id))
        return True


def test_youtube_account_login_ensures_google_account_and_persists():
    FakeGmailWorkflow.calls = []
    device = FakeDevice()
    notifier = FakeNotifier()
    repository = FakeRepository()
    workflow = YouTubeAccountWorkflow(
        device,
        "device-1",
        notifier=notifier,
        gmail_workflow_factory=FakeGmailWorkflow,
        account_repository=repository,
        sleeper=lambda _seconds: None,
    )

    result = workflow.login(email=" user@example.com ", password=" secret ")

    assert result["success"] is True
    assert result["workflow"] == "login"
    assert FakeGmailWorkflow.calls == [
        (device, "device-1", notifier, "user@example.com", "secret")
    ]
    assert repository.upserts == [("user@example.com", "device-1")]
    assert device.app_starts == [
        ("com.google.android.youtube", ".app.honeycomb.Shell$HomeActivity")
    ]


def test_youtube_account_login_rejects_missing_email_without_device_effects():
    device = FakeDevice()
    repository = FakeRepository()
    workflow = YouTubeAccountWorkflow(
        device,
        "device-1",
        account_repository=repository,
        sleeper=lambda _seconds: None,
    )

    result = workflow.login(email="   ")

    assert result == {
        "success": False,
        "message": "email is required for YouTube login",
        "error_type": "validation",
    }
    assert device.shell_calls == []
    assert device.app_starts == []
    assert repository.upserts == []


def test_youtube_account_login_reports_missing_youtube(installed_packages):
    installed_packages.listing = "package:com.google.android.youtube.tv\n"
    device = FakeDevice()

    result, _sleeps = _login(device)

    assert result["success"] is False
    assert result["error_type"] == "app_not_installed"
    assert device.app_starts == []


def test_youtube_account_logout_opens_android_account_settings():
    device = FakeDevice()
    workflow = YouTubeAccountWorkflow(device, "device-1", sleeper=lambda _seconds: None)

    result = workflow.logout(email="user@example.com")

    assert result == {
        "success": True,
        "workflow": "logout",
        "email": "user@example.com",
        "message": "Manage your account in Android Settings",
    }
    assert "am start -a android.settings.ACCOUNT_SYNC_SETTINGS" in device.shell_calls


def _login(device):
    sleeps = []
    workflow = YouTubeAccountWorkflow(
        device,
        "device-1",
        account_repository=FakeRepository(),
        sleeper=sleeps.append,
    )
    return workflow.login(email="user@example.com"), sleeps


def test_youtube_opens_when_display_0_focuses_it_while_app_current_names_the_launcher():
    device = FakeDevice(YOUTUBE_FOCUSED)
    assert device.app_current() == LAUNCHER

    result, _sleeps = _login(device)

    assert result["success"] is True


def test_youtube_opens_under_the_notification_shade():
    result, _sleeps = _login(FakeDevice(SHADE_OVER_YOUTUBE))

    assert result["success"] is True


def test_youtube_on_another_display_is_not_open_after_six_one_second_reads():
    result, sleeps = _login(FakeDevice(YOUTUBE_ON_SECONDARY_DISPLAY))

    assert result["success"] is False
    assert result["error_type"] == "launch_failed"
    assert result["message"].startswith("YouTube did not open")
    assert sleeps.count(1) == 6


@pytest.mark.parametrize(
    "deny_button", [DENY_BUTTON, GOOGLE_DENY_BUTTON, SECOND_ASK_DENY_BUTTON]
)
def test_youtube_opens_after_declining_the_notification_prompt_in_front_of_it(deny_button):
    device = NotificationPromptPhone(deny_button)

    result, sleeps = _login(device)

    assert result["success"] is True
    assert device.tapped == [deny_button]
    assert sleeps.count(1) == 1


def test_youtube_is_not_open_while_the_notification_prompt_stays_in_front():
    device = NotificationPromptPhone(closes_on_tap=False)

    result, sleeps = _login(device)

    assert result["error_type"] == "launch_failed"
    assert result["message"].startswith("YouTube did not open")
    assert device.tapped == [DENY_BUTTON] * 6
    assert sleeps.count(1) == 6
