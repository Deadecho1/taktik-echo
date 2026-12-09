"""Neither the CLI banner nor the README sends people to a community invite.

The fork offers no community server of its own (owner decision on #96, option C), and an upstream
invite in the banner or the README would read as the fork's: an invite is not shown at all.
"""

from __future__ import annotations

import io
import re

from rich.console import Console

from taktik.cli.support import banner
from unit.paths import CORE

_INVITE = re.compile(r"discord\.(?:com/invite|gg)/([A-Za-z0-9]+)", re.IGNORECASE)


def _banner_markup(monkeypatch) -> str:
    """The banner as written, markup included: the link target as well as the text shown."""

    class _NoUpdate:
        def __init__(self, _version):
            pass

        def check_for_updates(self):
            return False, None

    from taktik.cli.support import version_checker

    monkeypatch.setattr(version_checker, "VersionChecker", _NoUpdate)
    monkeypatch.setattr(banner, "console", Console(file=io.StringIO(), width=200))
    shown = []
    real_fit = banner.Panel.fit

    def _fit(renderable, *args, **kwargs):
        shown.append(renderable)
        return real_fit(renderable, *args, **kwargs)

    monkeypatch.setattr(banner.Panel, "fit", _fit)
    banner.display_banner()
    assert len(shown) == 1
    return shown[0]


def test_no_readme_names_an_invite():
    readmes = sorted(CORE.glob("README*.md"))
    assert readmes
    for readme in readmes:
        assert not _INVITE.findall(readme.read_text(encoding="utf-8")), readme.name


def test_the_banner_names_no_invite(monkeypatch):
    assert not _INVITE.findall(_banner_markup(monkeypatch))
