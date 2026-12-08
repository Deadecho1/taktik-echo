"""Where the desktop app checkout is, for the audits that compare the engine with it.

The app sits next to the engine (`../app`), or wherever `TAKTIK_APP_PATH` points. A lone engine
checkout or a worktree has none: an audit then leaves its app checks out and says so, instead of
reporting the app as broken.
"""

from __future__ import annotations

import os
from pathlib import Path

CORE = Path(__file__).resolve().parents[2]


def app_root(core: Path = CORE) -> Path:
    configured = os.environ.get("TAKTIK_APP_PATH")
    return Path(configured) if configured else core.parent / "app"


APP = app_root()


def app_present(app: Path = APP) -> bool:
    return app.is_dir()
