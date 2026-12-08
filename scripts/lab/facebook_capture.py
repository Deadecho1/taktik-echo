"""Owned Facebook capture sessions; device-specific orchestration stays local."""

from functools import partial

from scripts.lab.pinned_capture import PinnedApp
from scripts.lab.pinned_capture import capture_session as pinned_session
from taktik.core.social_media.facebook.services.browsing.version import VersionGuard

FACEBOOK = PinnedApp(
    name="Facebook",
    guard=VersionGuard,
    sources=(
        "taktik/core/social_media/facebook",
        "scripts/lab/facebook_capture.py",
        "scripts/eval/facebook_validation.py",
    ),
)

capture_session = partial(pinned_session, app=FACEBOOK)
