"""Native non-post Home modules must retain movement proof without attribution."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.services.browsing.navigation import motion
from taktik.core.social_media.facebook.ui.screen import read_screen


def startup(captured):
    root = etree.fromstring(captured.encode())
    for window in list(root):
        if window.get("package") != "com.facebook.katana":
            root.remove(window)
    captured = etree.tostring(root, encoding="unicode")
    return (
        captured
        if root.xpath('.//*[starts-with(@content-desc,"Home, tab ")]')
        else with_home_chrome(captured)
    )


def running(monkeypatch, captured):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay()
    replay.screens["captured-home"] = startup(captured)
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "captured-home"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    replay.screens["captured-home"] = captured
    source = browser.observe()
    replay.gestures.clear()
    return replay, browser, source


def test_public_home_advance_crosses_native_meta_ai_without_prompt_taps(monkeypatch):
    replay, browser, source = running(monkeypatch, xml("home-meta-ai-00"))
    frames = iter(range(1, 19))
    taps = list(replay.taps)

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"home-meta-ai-{next(frames):02}")

    replay.swipe_points = scroll
    browser.advance()
    successor = browser.observe()
    assert successor.author_display_name == "Fixture Successor"
    assert successor.identity != source.identity
    assert browser.browsing_valid
    assert len(replay.gestures) == 18
    assert replay.taps == taps


@pytest.mark.parametrize("index", range(3, 16))
def test_native_meta_ai_transfers_visible_movement_evidence(index):
    before = read_screen(xml(f"home-meta-ai-{index:02}"), (1080, 2340))
    after = read_screen(xml(f"home-meta-ai-{index + 1:02}"), (1080, 2340))
    assert motion(before, after) is not None
    if index >= 4:
        assert not any(post.observable for post in before.posts)


@pytest.mark.parametrize("prefix,last_safe", [("home-body", 3), ("home-video", 5)])
def test_caption_body_retains_small_drag_after_author_header_is_clipped(
    monkeypatch, prefix, last_safe
):
    replay, browser, _ = running(monkeypatch, xml(f"{prefix}-retention-0"))
    frames = iter(range(1, last_safe + 1))
    distances = []

    def scroll(points, duration):
        distances.append(points[0][1] - points[-1][1])
        if len(distances) == last_safe + 1:
            raise KeyboardInterrupt("stop before the captured unsafe jump")
        replay.screens["captured-home"] = xml(f"{prefix}-retention-{next(frames)}")

    replay.swipe_points = scroll
    with pytest.raises(KeyboardInterrupt):
        browser.advance()
    assert len(distances) == last_safe + 1
    assert distances[-1] == 75


@pytest.mark.parametrize("prefix,last_frame", [("home-body", 4), ("home-video", 6)])
def test_original_jump_that_loses_native_evidence_still_refuses(
    monkeypatch, prefix, last_frame
):
    replay, browser, _ = running(monkeypatch, xml(f"{prefix}-retention-0"))
    frames = iter(range(1, last_frame + 1))

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(f"{prefix}-retention-{next(frames)}")

    replay.swipe_points = scroll
    with pytest.raises(InteractionError):
        browser.advance()
    assert not browser.browsing_valid


def altered_frame(name, change):
    root = etree.fromstring(xml(name).encode())
    change(root)
    return etree.tostring(root, encoding="unicode")


def meta_title(root):
    return root.xpath('.//*[@text="Do more with Meta AI"]')[0]


@pytest.mark.parametrize(
    "defect", ["missing", "hidden", "disabled", "foreign", "covered"]
)
def test_generic_module_buttons_cannot_replace_visible_native_title(defect):
    def damage(root):
        title = meta_title(root)
        if defect == "missing":
            title.getparent().remove(title)
        elif defect == "covered":
            etree.SubElement(
                root,
                "node",
                package="com.android.systemui",
                **{
                    "class": "android.widget.FrameLayout",
                    "bounds": title.get("bounds"),
                    "text": "Synthetic notification",
                },
            )
        else:
            attribute, value = {
                "hidden": ("visible-to-user", "false"),
                "disabled": ("enabled", "false"),
                "foreign": ("package", "com.example.foreign"),
            }[defect]
            title.set(attribute, value)

    before = read_screen(xml("home-meta-ai-04"), (1080, 2340))
    after = read_screen(altered_frame("home-meta-ai-05", damage), (1080, 2340))
    assert motion(before, after) is None


def test_duplicate_native_modules_cannot_prove_movement():
    def duplicate(root):
        row = meta_title(root)
        while (
            row.getparent().get("class") != "androidx.recyclerview.widget.RecyclerView"
        ):
            row = row.getparent()
        row.addnext(deepcopy(row))

    before = read_screen(xml("home-meta-ai-04"), (1080, 2340))
    after = read_screen(altered_frame("home-meta-ai-05", duplicate), (1080, 2340))
    assert motion(before, after) is None


def test_unchanged_native_module_is_not_movement():
    screen = read_screen(xml("home-meta-ai-04"), (1080, 2340))
    assert motion(screen, screen) is None


def test_module_only_home_frame_never_supplies_a_post():
    screen = read_screen(xml("home-meta-ai-05"), (1080, 2340))
    assert screen.navigation_modules
    assert not screen.posts


def without_post_menu(root):
    for node in root.xpath('.//*[starts-with(@content-desc,"More options for ")]'):
        node.getparent().remove(node)


def test_native_video_body_with_translation_retains_movement_without_header():
    before = read_screen(xml("home-video-retention-4"), (1080, 2340))
    after = read_screen(
        altered_frame("home-video-retention-5", without_post_menu), (1080, 2340)
    )
    assert motion(before, after) == -33
    assert not after.posts


@pytest.mark.parametrize("defect", ["missing", "foreign", "misplaced"])
def test_video_body_requires_the_captured_translation_layout(defect):
    def damage(root):
        without_post_menu(root)
        node = root.xpath('.//*[@text="See translation"]')[0]
        if defect == "missing":
            node.getparent().remove(node)
        elif defect == "foreign":
            node.set("package", "com.example.foreign")
        else:
            node.set("bounds", "[33,137][305,185]")

    before = read_screen(xml("home-video-retention-4"), (1080, 2340))
    after = read_screen(altered_frame("home-video-retention-5", damage), (1080, 2340))
    assert motion(before, after) is None


@pytest.mark.parametrize("index", range(1, 7))
def test_native_visible_plus_module_transfers_movement_without_attribution(index):
    before = read_screen(xml(f"home-plus-{index:02}"), (1080, 2340))
    after = read_screen(xml(f"home-plus-{index + 1:02}"), (1080, 2340))
    assert motion(before, after) is not None
    assert not before.posts and not after.posts


def test_covered_plus_title_cannot_supply_generic_movement_proof():
    def cover(root):
        title = root.xpath('.//*[contains(@text,"upgrade to Facebook Plus")]')[0]
        etree.SubElement(
            root,
            "node",
            package="com.android.systemui",
            **{
                "class": "android.widget.FrameLayout",
                "bounds": title.get("bounds"),
                "text": "Synthetic notification",
            },
        )

    before = read_screen(xml("home-plus-01"), (1080, 2340))
    after = read_screen(altered_frame("home-plus-02", cover), (1080, 2340))
    assert motion(before, after) is None


def test_body_owner_survives_header_loss_and_rejects_changed_author(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-body-retention-0"))
    frames = iter(
        [
            altered_frame("home-body-retention-1", without_post_menu),
            xml("home-body-retention-2").replace("Fixture Long Author", "Other Author"),
        ]
    )

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = next(frames)

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="context was lost"):
        browser.advance()
    assert len(replay.gestures) == 2
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "old,new",
    [("Shared with: Public", "Shared with: Friends"), ("1d•Shared", "9h•Shared")],
)
def test_body_cannot_override_changed_native_header_context(monkeypatch, old, new):
    replay, browser, _ = running(monkeypatch, xml("home-body-retention-0"))

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml("home-body-retention-1").replace(old, new)

    replay.swipe_points = scroll
    with pytest.raises(InteractionError, match="context was lost"):
        browser.advance()
    assert len(replay.gestures) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect", ["hidden", "foreign", "duplicate", "different_caption"]
)
def test_unowned_photo_bodies_require_unique_visible_native_content(defect):
    def damage(root):
        without_post_menu(root)
        caption = root.xpath('.//*[starts-with(@text,"A fixture image caption")]')[0]
        if defect == "duplicate":
            row = caption
            while (
                row.getparent().get("class")
                != "androidx.recyclerview.widget.RecyclerView"
            ):
                row = row.getparent()
            row.addnext(deepcopy(row))
        elif defect == "different_caption":
            for attribute in ("text", "content-desc"):
                caption.set(
                    attribute, "A different caption with enough text to identify it"
                )
        else:
            attribute, value = {
                "hidden": ("visible-to-user", "false"),
                "foreign": ("package", "com.example.foreign"),
            }[defect]
            caption.set(attribute, value)

    before = read_screen(xml("home-body-retention-0"), (1080, 2340))
    after = read_screen(altered_frame("home-body-retention-1", damage), (1080, 2340))
    assert motion(before, after) is None
