"""The audits find the desktop app next to the engine, or where `TAKTIK_APP_PATH` points.

Without it they leave their app checks out and say so; a file missing from a present app names itself.
"""
import sys

import pytest
from unit.paths import CORE

sys.path.insert(0, str(CORE / "scripts/audits"))

import app_checkout  # noqa: E402
import audit_bridge_handler_usage  # noqa: E402
import audit_workflow_registry  # noqa: E402


@pytest.fixture
def no_app(monkeypatch):
    def absent(app=None):
        return False

    monkeypatch.setattr(app_checkout, "app_present", absent)
    monkeypatch.setattr(audit_bridge_handler_usage, "app_present", absent)


def test_the_app_sits_next_to_the_engine_by_default(monkeypatch, tmp_path):
    monkeypatch.delenv("TAKTIK_APP_PATH", raising=False)
    assert app_checkout.app_root(tmp_path / "core") == tmp_path / "app"


def test_the_environment_names_another_app_checkout(monkeypatch, tmp_path):
    monkeypatch.setenv("TAKTIK_APP_PATH", str(tmp_path / "desktop"))
    assert app_checkout.app_root(tmp_path / "core") == tmp_path / "desktop"


def test_a_missing_folder_is_no_app(tmp_path):
    assert not app_checkout.app_present(tmp_path / "app")
    assert app_checkout.app_present(tmp_path)


def test_an_app_file_reads_as_nothing_without_the_app(tmp_path):
    app = tmp_path / "app"
    assert app_checkout.read_app_file(app / "electron/utils/paths.ts", app) is None


def test_an_app_file_reads_from_a_present_app(tmp_path):
    (tmp_path / "paths.ts").write_text("export const A = 1\n", encoding="utf-8")
    assert app_checkout.read_app_file(tmp_path / "paths.ts", tmp_path) == "export const A = 1\n"


def test_a_file_missing_from_a_present_app_is_named(tmp_path):
    with pytest.raises(app_checkout.MissingAppFile, match="paths.ts is missing from the app checkout"):
        app_checkout.read_app_file(tmp_path / "electron/utils/paths.ts", tmp_path)


def test_the_registry_audit_leaves_the_typed_arrays_out_without_the_app(no_app):
    assert audit_workflow_registry.load_ts_arrays() is None


def test_the_handler_audit_says_it_checked_nothing_without_the_app(no_app, capsys):
    assert audit_bridge_handler_usage.main() == 0
    assert "app not found, handlers not checked" in capsys.readouterr().out
