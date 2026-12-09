"""The pinned Facebook build, refused in any other build by capture and navigation alike."""

from taktik.core.shared.phone_interaction._apps import AppInfo
from taktik.core.shared.phone_interaction._session import InteractionError
from taktik.core.shared.phone_interaction.pinned_build import PinnedBuildGuard
from taktik.core.social_media.facebook.ui.constants import (
    PACKAGE,
    VERSION_CODE,
    VERSION_NAME,
)


class FacebookError(InteractionError):
    """Facebook could not verify the requested operation."""


class VersionGuard(PinnedBuildGuard):
    display_name = "Facebook"
    build = AppInfo(
        package=PACKAGE,
        installed=True,
        version_name=VERSION_NAME,
        version_code=VERSION_CODE,
    )
    error_type = FacebookError
