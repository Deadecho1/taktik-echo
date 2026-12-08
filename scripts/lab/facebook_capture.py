"""Owned Facebook capture sessions; device-specific orchestration stays local."""

from functools import partial

from scripts.lab import pinned_capture
from taktik.core.social_media.facebook.services.browsing.version import VersionGuard

FACEBOOK = pinned_capture.PinnedApp(
    name="Facebook",
    guard=VersionGuard,
    sources=(
        "taktik/core/social_media/facebook",
        "scripts/lab/facebook_capture.py",
        "scripts/eval/facebook_validation.py",
    ),
)

Capture = partial(pinned_capture.Capture, app=FACEBOOK)
capture_session = partial(pinned_capture.capture_session, app=FACEBOOK)
