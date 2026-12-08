"""The app catalog launches Reddit through the launcher entry the capture phone reported."""

from unit.social_media.reddit.replay import MANIFEST

from taktik.core.shared.device import apps


def test_the_catalog_names_the_captured_package_and_launcher_activity():
    assert apps.get_app_config("reddit") == {
        "package": MANIFEST["package"],
        "activity": MANIFEST["activity"],
        "launch_wait": 4,
        "stop_wait": 1,
    }


def test_reddit_has_one_package_and_no_variant():
    assert apps.packages_for_platform("reddit") == [MANIFEST["package"]]
    assert apps.alternatives_for_platform("reddit") == []
