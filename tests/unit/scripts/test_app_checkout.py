"""The audits find the desktop app next to the engine, or where `TAKTIK_APP_PATH` points."""
import sys

from unit.paths import CORE

sys.path.insert(0, str(CORE / "scripts/audits"))

import app_checkout  # noqa: E402


def test_the_app_sits_next_to_the_engine_by_default(monkeypatch, tmp_path):
    monkeypatch.delenv("TAKTIK_APP_PATH", raising=False)
    assert app_checkout.app_root(tmp_path / "core") == tmp_path / "app"


def test_the_environment_names_another_app_checkout(monkeypatch, tmp_path):
    monkeypatch.setenv("TAKTIK_APP_PATH", str(tmp_path / "desktop"))
    assert app_checkout.app_root(tmp_path / "core") == tmp_path / "desktop"


def test_a_missing_folder_is_no_app(tmp_path):
    assert not app_checkout.app_present(tmp_path / "app")
    assert app_checkout.app_present(tmp_path)
