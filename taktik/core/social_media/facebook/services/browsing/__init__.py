"""Public Facebook browsing interface."""

from taktik.core.social_media.facebook.ui.account import FacebookAccount

from .browser import FacebookBrowser
from .navigation import Facebook

__all__ = ["Facebook", "FacebookAccount", "FacebookBrowser"]
