"""Owned Reddit capture sessions; device-specific orchestration stays local."""

from functools import partial

from scripts.lab.pinned_capture import PinnedApp
from scripts.lab.pinned_capture import capture_session as pinned_session
from taktik.core.social_media.reddit.services.browsing.version import VersionGuard

REDDIT = PinnedApp(
    name="Reddit",
    guard=VersionGuard,
    sources=("taktik/core/social_media/reddit", "scripts/lab/reddit_capture.py"),
)

capture_session = partial(pinned_session, app=REDDIT)
