"""Captured menu translation must settle before using refreshed action geometry."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running as home_browser
from unit.social_media.facebook.test_links import copied

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.ui.screen import read_screen

FIRST = "home-menu-motion-first"
SETTLED = "home-menu-motion-settled"


@pytest.fixture
def running(monkeypatch):
    replay, browser, _ = home_browser(monkeypatch, xml("home-menu-motion-source-0"))
    scrolls = iter((1, 2))

    def scroll(points, duration):
        replay.gestures.append(points)
        replay.screens["captured-home"] = xml(
            f"home-menu-motion-source-{next(scrolls)}"
        )

    replay.swipe_points = scroll
    browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Menu Author"
    replay.transitions[
        "captured-home", "More options for Fixture Menu Author’s post"
    ] = "moving-menu"
    replay.transitions["moving-menu", "More options "] = "home-expanded-menu"
    replay.transitions["home-expanded-menu", "Copy link "] = "copied-home"
    replay.returns["home-expanded-menu"] = "captured-home"
    root = etree.fromstring(
        copied("https://www.facebook.com/share/p/MenuFixture/").encode()
    )
    root.replace(
        root[0], etree.fromstring(xml("home-menu-motion-source-2").encode())[0]
    )
    replay.screens["copied-home"] = etree.tostring(root, encoding="unicode")
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, source


def menu_frames(replay, values, *, screen="moving-menu"):
    original = replay.dump_hierarchy
    values = iter(values)
    latest = None
    reads = []

    def read():
        nonlocal latest
        if replay.screen == screen:
            latest = next(values, latest)
            reads.append(latest)
            return latest
        value = original()
        if replay.screen == "copied-home":
            replay.screen = "home-expanded-menu"
        return value

    replay.dump_hierarchy = read
    return reads


def test_public_home_copy_waits_for_captured_menu_translation(running, monkeypatch):
    replay, browser, source = running
    reads = menu_frames(replay, [xml(FIRST), xml(SETTLED)])
    original = replay.phone.tap
    tapped = []

    def tap(rect, **kwargs):
        if replay.screen == "moving-menu":
            assert reads[-3:] == [xml(SETTLED)] * 3
        tapped.append(rect)
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    link = browser.copy_link(source)
    assert link.source_key == source.source_key
    assert browser.observe().identity == source.identity
    settled = read_screen(xml(SETTLED), (1080, 2340))
    assert tapped[1] == settled.control("More options ").bounds
    assert replay.taps == [
        "More options for Fixture Menu Author’s post",
        "More options ",
        "Copy link ",
    ]
    assert not replay.gestures


@pytest.mark.parametrize(
    "frames",
    [(FIRST, SETTLED), ("home-menu-reflow-first", "home-menu-reflow-settled")],
)
def test_persistent_menu_motion_is_bounded_without_an_action(running, frames):
    replay, browser, source = running
    reads = menu_frames(replay, [xml(name) for name in frames] * 5)
    with pytest.raises(InteractionError, match="post menu did not settle"):
        browser.copy_link(source)
    assert len(reads) == 8
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


def test_native_feedback_rows_settle_before_copy_link(running, monkeypatch):
    replay, browser, source = running
    first, settled = xml("home-menu-reflow-first"), xml("home-menu-reflow-settled")
    reads = menu_frames(replay, [first, settled])
    original = replay.phone.tap

    def tap(rect, **kwargs):
        if replay.screen == "moving-menu":
            assert reads[-3:] == [settled] * 3
            assert (
                rect
                == read_screen(settled, (1080, 2340)).control("More options ").bounds
            )
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    reference = browser.copy_link(source)
    assert reference.source_key == source.source_key
    assert browser.observe().identity == source.identity
    assert len(replay.taps) == 3
    assert not replay.gestures


@pytest.mark.parametrize(
    "change", ["overlap", "reorder", "horizontal", "resize", "text_detach"]
)
def test_row_reflow_preserves_order_sizes_and_owned_text(running, change):
    from taktik.core.shared.ui.geometry import bounds

    replay, browser, source = running
    root = etree.fromstring(xml("home-menu-reflow-settled").encode())
    row = root.xpath(
        './/*[@class="android.widget.Button" and @content-desc="Not interested "]'
    )[0]
    for node in row.iter("node"):
        left, top, right, bottom = bounds(node)
        if change == "text_detach" and node is row:
            continue
        dy = {"overlap": 100, "reorder": 500, "text_detach": 1}.get(change, 0)
        dx = 1 if change == "horizontal" else 0
        height = 1 if change == "resize" else 0
        node.set(
            "bounds", f"[{left + dx},{top + dy}][{right + dx},{bottom + dy + height}]"
        )
    menu_frames(
        replay,
        [xml("home-menu-reflow-first"), etree.tostring(root, encoding="unicode")],
    )
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "frames",
    [(FIRST, SETTLED), ("home-menu-reflow-first", "home-menu-reflow-settled")],
)
def test_movement_after_stability_still_refuses_before_action(running, frames):
    replay, browser, source = running
    menu_frames(replay, [xml(frames[0])] * 3 + [xml(frames[1])])
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "change",
    ["label", "state", "relative_geometry", "horizontal_shift", "overlay", "text"],
)
def test_menu_change_during_settling_never_reaches_more_options(running, change):
    replay, browser, source = running
    root = etree.fromstring(xml(SETTLED).encode())
    node = root.xpath(
        './/*[@class="android.widget.Button" and @content-desc="More options "]'
    )[0]
    if change == "label":
        node.set("content-desc", "Unknown options ")
    elif change == "state":
        node.set("selected", "true")
    elif change == "relative_geometry":
        node.set("bounds", "[34,2073][1046,2194]")
    elif change == "horizontal_shift":
        node.set("bounds", "[35,2074][1047,2195]")
    elif change == "text":
        child = root.xpath('.//*[@text="AI content"]')[0]
        child.set("text", "Different disclosure")
    else:
        root.append(
            etree.fromstring(
                '<node package="com.example.overlay" bounds="[0,300][1080,900]" />'
            )
        )
    menu_frames(replay, [xml(FIRST), etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
@pytest.mark.parametrize(
    "frames",
    [(FIRST, SETTLED), ("home-menu-reflow-first", "home-menu-reflow-settled")],
)
def test_menu_settling_preserves_lifecycle_before_action(
    running, monkeypatch, interruption, frames
):
    replay, browser, source = running
    reads = menu_frames(replay, [xml(name) for name in frames])
    original = replay.phone.wait

    def wait(*args, **kwargs):
        if reads:
            if interruption == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif interruption == "deadline":
                replay.phone.configure(deadline=replay.now)
            elif interruption == "foreground":
                replay.app_current = lambda: {
                    "package": "com.example.other",
                    "activity": ".MainActivity",
                }
            else:
                replay.version_code += 1
        return original(*args, **kwargs)

    monkeypatch.setattr(replay.phone, "wait", wait)
    expected = {"cancel": InteractionCancelled, "deadline": SessionExpired}.get(
        interruption, InteractionError
    )
    with pytest.raises(expected):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


def test_clipboard_appearing_during_settling_refuses_before_copy(running):
    replay, browser, source = running
    root = etree.fromstring(xml(SETTLED).encode())
    receipt = etree.fromstring(
        copied("https://www.facebook.com/share/p/Stale/").encode()
    )[-1]
    root.append(receipt)
    menu_frames(replay, [xml(FIRST), etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


def translated_menu(raw, distance):
    from taktik.core.shared.ui.geometry import bounds

    root = etree.fromstring(raw.encode())
    for node in root[0][0].iter("node"):
        rect = bounds(node)
        if (
            rect
            and rect[1] > 136
            and not node.get("resource-id", "").startswith("android:id/")
        ):
            left, top, right, bottom = rect
            node.set(
                "bounds", f"[{left},{top + distance}][{right},{bottom + distance}]"
            )
    return etree.tostring(root, encoding="unicode")


def test_expanded_link_menu_also_settles_before_copy(running, monkeypatch):
    replay, browser, source = running
    menu_frames(replay, [xml(SETTLED)])
    expanded = xml("home-expanded-menu")
    shifted = translated_menu(expanded, -5)
    reads = menu_frames(replay, [expanded, shifted], screen="home-expanded-menu")
    original = replay.phone.tap
    tapped = []

    def tap(rect, **kwargs):
        if replay.screen == "home-expanded-menu":
            assert reads[-3:] == [shifted] * 3
        tapped.append(rect)
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    result = browser.copy_link(source)
    assert result.source_key == source.source_key
    assert tapped[-1] == read_screen(shifted, (1080, 2340)).control("Copy link ").bounds
    assert replay.taps.count("Copy link ") == 1
    assert browser.observe().identity == source.identity


@pytest.mark.parametrize("change", ["overlay", "text"])
def test_late_menu_change_is_rechecked_after_stability(running, change):
    replay, browser, source = running
    root = etree.fromstring(xml(SETTLED).encode())
    if change == "overlay":
        root.append(
            etree.fromstring(
                '<node package="com.example.overlay" bounds="[0,300][1080,900]" />'
            )
        )
    else:
        root.xpath('.//*[@text="AI content"]')[0].set("text", "Different disclosure")
    menu_frames(replay, [xml(SETTLED)] * 3 + [etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize("stable_reads", [1, 3])
@pytest.mark.parametrize("change", ["visibility", "text_geometry"])
def test_disclosure_change_never_reaches_a_menu_action(running, stable_reads, change):
    replay, browser, source = running
    root = etree.fromstring(xml(SETTLED).encode())
    disclosure = root.xpath('.//*[@text="AI content"]')[0]
    if change == "visibility":
        disclosure.set("visible-to-user", "false")
    else:
        from taktik.core.shared.ui.geometry import bounds

        left, top, right, bottom = bounds(disclosure)
        disclosure.set("bounds", f"[{left},{top + 1}][{right},{bottom + 1}]")
    menu_frames(
        replay,
        [xml(SETTLED)] * stable_reads + [etree.tostring(root, encoding="unicode")],
    )
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid
