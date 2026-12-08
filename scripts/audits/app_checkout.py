"""Where the desktop app checkout is, for the audits that compare the engine with it.

The app sits next to the engine (`../app`), or wherever `TAKTIK_APP_PATH` points. A lone engine
checkout or a worktree has none: an audit then leaves its app checks out and says so with
`not_checked`, instead of reporting the app as broken. A file missing from a present checkout is
another matter: the app moved it under the audit, so `read_app_file` raises, naming it.
"""

from __future__ import annotations

import os
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]


def app_root(core: Path = CORE) -> Path:
    configured = os.environ.get("TAKTIK_APP_PATH")
    return Path(configured) if configured else core.parent / "app"


APP = app_root()


class MissingAppFile(FileNotFoundError):
    """A file an audit reads is missing from the app checkout; the message names it."""


def app_present(app: Path = APP) -> bool:
    return app.is_dir()


def read_app_file(path: Path, app: Path = APP) -> str | None:
    """The text of an app file, or None without the app checkout."""
    if not app_present(app):
        return None
    if not path.is_file():
        raise MissingAppFile(f"{path} is missing from the app checkout at {app}")
    return path.read_text(encoding="utf-8-sig")


def not_checked(what: str) -> str:
    return f"app not found, {what} not checked"
