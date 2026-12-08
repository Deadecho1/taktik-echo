"""The production build boundary, shared by capture and navigation."""

from taktik.core.shared.phone_interaction._apps import AppInfo
from taktik.core.shared.phone_interaction._session import InteractionError
from taktik.core.social_media.facebook.ui.constants import (
    PACKAGE,
    VERSION_CODE,
    VERSION_NAME,
)


class FacebookError(InteractionError):
    """Facebook could not verify the requested operation."""


class VersionGuard:
    def __init__(self, phone):
        self.phone = phone
        self.refused = False

    def check(self):
        if self.refused:
            raise FacebookError(
                "Facebook version verification was lost; close the session."
            )
        try:
            info = self.phone.app_info(PACKAGE)
            expected = AppInfo(PACKAGE, True, VERSION_NAME, VERSION_CODE)
            if info != expected:
                raise FacebookError(
                    f"Facebook requires {VERSION_NAME} ({VERSION_CODE}); received {info!r}."
                )
            return info
        except BaseException:
            self.refused = True
            raise
