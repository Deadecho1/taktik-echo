"""`requires_app` marks a script test that reads the desktop app checkout: it skips without one."""

import sys

import pytest
from unit.paths import CORE

sys.path.insert(0, str(CORE / "scripts/audits"))

import app_checkout  # noqa: E402

APP_ABSENT = "the desktop app checkout is absent (../app, or TAKTIK_APP_PATH)"


def pytest_configure(config):
    config.addinivalue_line("markers", f"requires_app: skipped when {APP_ABSENT}")


def pytest_collection_modifyitems(items):
    if app_checkout.app_present():
        return
    for item in items:
        if item.get_closest_marker("requires_app"):
            item.add_marker(pytest.mark.skip(reason=APP_ABSENT))
