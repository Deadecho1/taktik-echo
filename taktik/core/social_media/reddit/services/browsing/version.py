"""The production build boundary, shared by capture and navigation."""

from taktik.core.shared.phone_interaction._apps import AppInfo
from taktik.core.shared.phone_interaction._session import InteractionError
from taktik.core.social_media.reddit.ui.constants import (
    PACKAGE,
    VERSION_CODE,
    VERSION_NAME,
)


class RedditError(InteractionError):
    """Reddit could not verify the requested operation."""


class VersionGuard:
    """Checks the installed Reddit build; one failed check refuses every later one."""

    def __init__(self, phone):
        self.phone = phone
        self.refused = False

    def check(self):
        if self.refused:
            raise RedditError(
                "Reddit version verification was lost; close the session."
            )
        try:
            return self._pinned_build()
        except BaseException:
            # An interrupted or failed read proves nothing about the build either.
            self.refused = True
            raise

    def _pinned_build(self):
        info = self.phone.app_info(PACKAGE)
        if info != AppInfo(PACKAGE, True, VERSION_NAME, VERSION_CODE):
            raise RedditError(
                f"Reddit requires {VERSION_NAME} ({VERSION_CODE}); received {info!r}."
            )
        return info
