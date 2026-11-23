"""Read installed-user versions through the public Phone and real backend."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from taktik.core.shared.phone_interaction import (
    AppInfo,
    InteractionCancelled,
    InteractionError,
    Phone,
)
from taktik.core.shared.phone_interaction._device import TaktikDevice

PACKAGE = "com.facebook.katana"
DUMP = """Packages:
  Package [com.facebook.katana] (abcd):
    versionCode=707414324 minSdk=26 targetSdk=35
    versionName=587.0.0.39.55
    User 0: ceDataInode=123 installed=true hidden=false
"""


def make_phone(dump=DUMP, packages="package:" + PACKAGE + "\n"):
    raw = Mock()

    def shell(args, **kwargs):
        values = {"am": "0\n", "pm": packages, "dumpsys": dump}
        return SimpleNamespace(exit_code=0, output=values[args[0]])

    raw.shell.side_effect = shell
    return Phone(TaktikDevice(raw, "fixture")), raw


def test_version_and_current_user_are_read_without_launch_or_second_connection():
    phone, raw = make_phone()
    assert phone.app_info(PACKAGE) == AppInfo(PACKAGE, True, "587.0.0.39.55", 707414324)
    assert raw.shell.call_args_list[1].args[0] == [
        "pm",
        "list",
        "packages",
        "--user",
        "0",
        PACKAGE,
    ]
    raw.app_start.assert_not_called()


@pytest.mark.parametrize(
    "dump,packages",
    [
        (DUMP, ""),
        (DUMP.replace("installed=true", "installed=false"), "package:" + PACKAGE),
    ],
)
def test_missing_for_current_user_is_not_installed(dump, packages):
    phone, _ = make_phone(dump, packages)
    assert phone.app_info(PACKAGE) == AppInfo(PACKAGE, False)


@pytest.mark.parametrize(
    "dump",
    [
        "",
        DUMP.replace("versionName=", "unknown="),
        DUMP.replace("versionCode=707414324", "versionCode=broken"),
        DUMP.replace("User 0:", "User 10:"),
        DUMP + DUMP,
    ],
)
def test_unreadable_metadata_refuses(dump):
    phone, _ = make_phone(dump)
    with pytest.raises(InteractionError):
        phone.app_info(PACKAGE)


def test_cancellation_reaches_read_boundary_and_cleanup_remains_possible():
    phone, raw = make_phone()
    phone.configure(cancelled=lambda: True)
    with pytest.raises(InteractionCancelled):
        phone.app_info(PACKAGE)
    raw.shell.assert_not_called()
    phone.close(home=False).require()
