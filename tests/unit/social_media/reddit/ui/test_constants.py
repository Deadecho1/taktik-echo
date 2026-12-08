"""The pinned Reddit build is the build the fixtures were captured from."""

from unit.social_media.reddit.replay import MANIFEST


def test_the_pinned_app_and_build_are_the_captured_ones():
    from taktik.core.social_media.reddit.ui import constants

    assert constants.PACKAGE == MANIFEST["package"]
    assert constants.ACTIVITY == MANIFEST["activity"]
    assert constants.VERSION_NAME == MANIFEST["version_name"]
    assert constants.VERSION_CODE == MANIFEST["version_code"]
