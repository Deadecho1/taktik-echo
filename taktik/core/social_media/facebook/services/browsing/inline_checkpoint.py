"""Explicit diagnostic boundary; this exception never represents completed reading."""

from .version import FacebookError


class InlineCaptionLimit(FacebookError):
    """A verified Home expansion paused before its normal collapse and return."""

    def __init__(
        self, app, source, current, screen, scrolls, displacement, max_scrolls
    ):
        super().__init__(
            "Home inline reading paused at its verified continuation limit."
        )
        self.public_identity = None
        self.public_source_key = None
        self.phone = app.phone
        self.account = app.verified_account
        self.source = source
        self.current = current
        self.screen = screen
        self.scrolls = scrolls
        self.displacement = displacement
        self.max_scrolls = max_scrolls
