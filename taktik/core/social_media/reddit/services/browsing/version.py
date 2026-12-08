"""The pinned Reddit build, refused in any other build by capture and navigation alike."""

from taktik.core.shared.phone_interaction._apps import AppInfo
from taktik.core.shared.phone_interaction._session import InteractionError
from taktik.core.shared.phone_interaction.pinned_build import PinnedBuildGuard
from taktik.core.social_media.reddit.ui.constants import (
    PACKAGE,
    VERSION_CODE,
    VERSION_NAME,
)


class RedditError(InteractionError):
    """Reddit could not verify the requested operation."""


class VersionGuard(PinnedBuildGuard):
    display_name = "Reddit"
    build = AppInfo(PACKAGE, True, VERSION_NAME, VERSION_CODE)
    error_type = RedditError
