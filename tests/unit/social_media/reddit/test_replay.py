"""The Reddit replay answers what the capture phone answered, through the real Phone."""

import pytest
from lxml import etree
from unit.social_media.reddit.replay import (
    CAPTURED_SIZE,
    LAUNCHER,
    MANIFEST,
    Replay,
    xml,
)

from taktik.core.shared.phone_interaction import AppInfo
from taktik.core.shared.ui.geometry import bounds

SIZES = [CAPTURED_SIZE, (540, 1170), (1440, 3120)]
PINNED = AppInfo(
    MANIFEST["package"], True, MANIFEST["version_name"], MANIFEST["version_code"]
)


def feed(replay):
    root = etree.fromstring(replay.phone.read("hierarchy").encode("utf-8"))
    (column,) = root.xpath('//node[@resource-id="feed_lazy_column"]')
    return bounds(column)


def test_a_capture_is_read_unchanged_at_the_captured_size():
    replay = Replay()
    assert replay.phone.read("hierarchy") == xml("home")
    assert replay.phone.read("size") == CAPTURED_SIZE


def test_the_foreground_app_is_the_captured_launcher_activity():
    assert Replay().phone.read("app") == {
        "package": MANIFEST["package"],
        "activity": MANIFEST["activity"],
    }


def test_the_installed_build_is_the_captured_build():
    replay = Replay()
    assert replay.phone.app_info(MANIFEST["package"]) == PINNED
    assert not replay.launches


@pytest.mark.parametrize(
    "field,value,expected",
    [
        (
            "version_name",
            "2026.48.3",
            AppInfo(PINNED.package, True, "2026.48.3", 2648040),
        ),
        ("version_code", 2648041, AppInfo(PINNED.package, True, "2026.48.2", 2648041)),
        ("installed", False, AppInfo(PINNED.package, False)),
    ],
)
def test_another_build_or_a_missing_app_is_answered_as_such(field, value, expected):
    replay = Replay()
    setattr(replay, field, value)
    assert replay.phone.app_info(MANIFEST["package"]) == expected


@pytest.mark.parametrize("size", SIZES)
def test_a_scroll_over_the_feed_plays_the_capture_it_leads_to(size):
    replay = Replay(size=size)
    replay.phone.gesture("scroll", "up", feed(replay)).require()
    assert len(replay.gestures) == 1
    assert replay.screen == "home-scrolled"


@pytest.mark.parametrize("size", SIZES)
def test_every_read_reports_the_replayed_screen_size(size):
    replay = Replay(size=size)
    root = etree.fromstring(replay.phone.read("hierarchy").encode("utf-8"))
    assert replay.phone.read("size") == size
    assert (0, 0, *size) in [bounds(node) for node in root.iter("node")]
    assert replay.phone.read("screenshot").size == size


def test_a_stop_puts_the_launcher_in_front_and_a_launch_brings_reddit_back():
    replay = Replay()
    replay.phone.command("stop", MANIFEST["package"]).require()
    assert replay.phone.read("app")["package"] == LAUNCHER
    launch = (MANIFEST["package"], MANIFEST["activity"])
    replay.phone.command("launch", launch).require()
    assert replay.phone.read("app") == {
        "package": MANIFEST["package"],
        "activity": MANIFEST["activity"],
    }
    assert replay.phone.read("hierarchy") == xml("home")
    assert (replay.stops, replay.launches) == ([MANIFEST["package"]], [launch])


def test_a_launch_shows_the_loading_capture_for_the_loading_time():
    replay = Replay()
    replay.loading_seconds = 3
    replay.phone.command("launch", MANIFEST["package"]).require()
    assert replay.phone.read("hierarchy") == xml("home-loading")
    replay.sleep(3)
    assert replay.phone.read("hierarchy") == xml("home")


def test_closing_the_session_sends_only_the_home_key():
    replay = Replay()
    replay.phone.close().require()
    assert replay.keys == ["home"]
    assert not (replay.taps or replay.gestures or replay.launches)
