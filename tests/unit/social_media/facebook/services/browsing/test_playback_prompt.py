"""Native playback prompt with explicitly synthetic dismissal continuation."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


def cleared():
    root = etree.fromstring(xml("reel-continue-covered").encode())
    button = root.xpath(
        './/*[@content-desc="Continue watching" and @clickable="true"]'
    )[0]
    layer = button.getparent().getparent()
    layer.getparent().remove(layer)
    return etree.tostring(root, encoding="unicode")


def test_native_playback_prompt_blocks_covered_source():
    screen = read_screen(xml("reel-continue-covered"), (1080, 2340))
    assert screen.kind == "reels"
    assert len(screen.posts) == 1
    assert not screen.posts[0].observable
    assert not any(media.visible for media in screen.posts[0].media)
    assert not screen.posts[0].controls
    assert screen.playback_prompt.control.label == "Continue watching"
    assert screen.playback_prompt.bounds in screen.overlays


@pytest.mark.parametrize("seed", [1, 7, 19])
def test_public_start_dismisses_native_prompt_before_observation(monkeypatch, seed):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    replay.screens["reels"] = xml("reel-continue-covered")
    replay.screens["cleared"] = cleared()
    replay.transitions["reels", "Continue watching"] = "cleared"
    browser = FacebookBrowser(replay.phone, {"reels"})
    try:
        browser.start(ACCOUNT, "reels")
        source = browser.observe()
        assert replay.taps.count("Continue watching") == 1
        assert (
            source.source_key
            == read_screen(cleared(), (1080, 2340)).posts[0].content_key
        )
        assert browser.browsing_valid
    finally:
        replay.phone.close().require()


@pytest.fixture
def active(monkeypatch):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    sessions = []

    def begin():
        replay = Replay()
        sessions.append(replay)
        replay.screens["reels"] = cleared()
        replay.screens["covered"] = xml("reel-continue-covered")
        replay.screens["cleared"] = cleared()
        replay.transitions["covered", "Continue watching"] = "cleared"
        browser = FacebookBrowser(replay.phone, {"reels"})
        browser.start(ACCOUNT, "reels")
        source = browser.observe()
        replay.taps.clear()
        replay.gestures.clear()
        return replay, browser, source

    yield begin
    for replay in sessions:
        replay.phone.close().require()


def test_observation_resumes_same_occurrence_without_advancing(active):
    replay, browser, source = active()
    replay.screen = "covered"
    result = browser.observe(previous=source)
    assert result.identity == source.identity
    assert replay.taps == ["Continue watching"]
    assert not replay.gestures


def test_advance_cannot_credit_covered_successor_before_clearance(active):
    replay, browser, _ = active()
    replay.screens["reels"] = xml("reels")
    browser.recover()
    before = browser.observe()
    replay.taps.clear()
    replay.gestures.clear()
    replay.next_scroll = "covered"
    browser.advance()
    after = browser.observe()
    assert before.identity != after.identity
    assert after.source_key == read_screen(cleared(), (1080, 2340)).posts[0].content_key
    assert replay.taps == ["Continue watching"]
    assert len(replay.gestures) == 1


def test_persistent_prompt_gets_one_tap_and_no_gesture(active):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    replay.screen = "covered"
    replay.transitions["covered", "Continue watching"] = "covered"
    with pytest.raises(InteractionError, match="did not clear after one tap"):
        browser.advance()
    assert replay.taps == ["Continue watching"]
    assert not replay.gestures
    assert not browser.browsing_valid
    with pytest.raises(InteractionError):
        browser.observe()
    assert replay.taps == ["Continue watching"]


def test_prompt_cannot_authorize_a_scroll_region():
    from taktik.core.shared.phone_interaction import InteractionError
    from taktik.core.social_media.facebook.services.browsing.navigation import (
        scroll_region,
    )

    screen = read_screen(xml("reel-continue-covered"), (1080, 2340))
    with pytest.raises(InteractionError, match="playback confirmation"):
        scroll_region(screen)


@pytest.mark.parametrize(
    "attribute,value",
    [
        ("visible-to-user", "false"),
        ("enabled", "false"),
        ("package", "com.example.other"),
        ("bounds", "[0,0][1,1]"),
    ],
)
@pytest.mark.parametrize("depth", [1, 2, 3, 6, 10, 17])
def test_unexposed_prompt_ancestry_never_authorizes_continue(
    active, attribute, value, depth
):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    root = etree.fromstring(xml("reel-continue-covered").encode())
    button = root.xpath(
        './/*[@content-desc="Continue watching" and @clickable="true"]'
    )[0]
    ancestor = list(button.iterancestors("node"))[depth - 1]
    ancestor.set(attribute, value)
    replay.screens["covered"] = etree.tostring(root, encoding="unicode")
    replay.screen = "covered"
    with pytest.raises(InteractionError):
        browser.observe()
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "change",
    [
        "missing_button",
        "duplicate_button",
        "title",
        "hidden_label",
        "overflowing_label",
        "cover",
        "unknown_cover_bounds",
        "unknown_order",
        "equal_order",
        "button_outside",
        "foreign_descendant",
        "extra_action",
        "external_cover",
    ],
)
def test_unproved_prompt_refuses_without_touching_source(active, change):
    from copy import deepcopy

    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    root = etree.fromstring(xml("reel-continue-covered").encode())
    button = root.xpath(
        './/*[@content-desc="Continue watching" and @clickable="true"]'
    )[0]
    panel, layer = button.getparent(), button.getparent().getparent()
    if change == "missing_button":
        panel.remove(button)
    elif change == "duplicate_button":
        panel.append(deepcopy(button))
    elif change == "title":
        panel[0].set("text", "A different prompt")
        panel[0].set("content-desc", "A different prompt")
    elif change == "hidden_label":
        button[0].set("visible-to-user", "false")
    elif change == "overflowing_label":
        button[0].set("bounds", "[0,0][1080,2340]")
    elif change in {"cover", "unknown_cover_bounds", "unknown_order", "equal_order"}:
        owner = layer.getparent()
        cover = deepcopy(panel)
        for child in list(cover):
            cover.remove(child)
        cover.set(
            "drawing-order",
            owner.get("drawing-order") if change == "equal_order" else "99",
        )
        if change == "unknown_cover_bounds":
            cover.attrib.pop("bounds")
        if change == "unknown_order":
            cover.attrib.pop("drawing-order")
        owner.getparent().append(cover)
    elif change == "button_outside":
        button.set("bounds", "[337,2100][744,2200]")
    elif change == "foreign_descendant":
        button[0].set("package", "com.example.other")
    elif change == "extra_action":
        button[0].set("clickable", "true")
    else:
        cover = deepcopy(root[0])
        for child in list(cover):
            cover.remove(child)
        cover.set("package", "com.example.other")
        cover.set("bounds", "[0,0][1080,2340]")
        root.append(cover)
    replay.screens["covered"] = etree.tostring(root, encoding="unicode")
    replay.screen = "covered"
    with pytest.raises(InteractionError):
        browser.observe()
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("stage", ["before", "after"])
@pytest.mark.parametrize("failure", ["cancel", "deadline", "version", "foreground"])
def test_prompt_wait_keeps_lifecycle_guards(active, monkeypatch, stage, failure):
    from taktik.core.shared.phone_interaction import (
        InteractionCancelled,
        InteractionError,
    )

    replay, browser, _ = active()
    replay.screen = "covered"
    original = replay.phone.wait
    interrupted = False

    def wait(*args, **kwargs):
        nonlocal interrupted
        if not interrupted and bool(replay.taps) == (stage == "after"):
            interrupted = True
            if failure == "cancel":
                replay.phone.configure(cancelled=lambda: True)
            elif failure == "deadline":
                replay.phone.configure(deadline=replay.now)
            elif failure == "version":
                replay.version_code += 1
            else:
                replay.app_current = lambda: {
                    "package": "com.example.other",
                    "activity": ".MainActivity",
                }
        return original(*args, **kwargs)

    monkeypatch.setattr(replay.phone, "wait", wait)
    with pytest.raises((InteractionCancelled, InteractionError)):
        browser.observe()
    assert interrupted
    assert replay.taps == (["Continue watching"] if stage == "after" else [])
    assert not replay.gestures
    assert not browser.browsing_valid


def test_uncertain_continue_is_not_repeated(active):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    replay.screen = "covered"
    attempts = []

    def click(*args):
        attempts.append(args)
        raise RuntimeError("Transport acknowledgement lost")

    replay.click = click
    with pytest.raises(InteractionError):
        browser.observe()
    assert len(attempts) == 1
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("stage", ["before", "after"])
def test_changed_reel_cannot_be_resumed_or_credited(active, stage):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    root = etree.fromstring(cleared().encode())
    for node in root.iter():
        for attribute in ("text", "content-desc"):
            if node.get(attribute):
                node.set(
                    attribute,
                    node.get(attribute).replace(
                        "Sample Ocean Creator", "Another Creator"
                    ),
                )
    changed = etree.tostring(root, encoding="unicode")
    if stage == "before":
        replay.screens["covered"] = xml("reel-continue-covered").replace(
            "Sample Ocean Creator", "Another Creator"
        )
    else:
        replay.screens["cleared"] = changed
    replay.screen = "covered"
    with pytest.raises(InteractionError):
        browser.observe()
    assert replay.taps == (["Continue watching"] if stage == "after" else [])
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("read_number", [2, 4])
@pytest.mark.parametrize("change", ["target", "disappear", "source"])
def test_fresh_prompt_change_refuses_before_tap(active, read_number, change):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    replay.screen = "covered"
    root = etree.fromstring(xml("reel-continue-covered").encode())
    if change == "target":
        button = root.xpath(
            './/*[@content-desc="Continue watching" and @clickable="true"]'
        )[0]
        button.set("bounds", "[327,980][754,1079]")
        changed = etree.tostring(root, encoding="unicode")
    elif change == "disappear":
        changed = cleared()
    else:
        changed = xml("reel-continue-covered").replace(
            "Sample Ocean Creator", "Another Creator"
        )
    original = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        reads += 1
        return changed if reads >= read_number else original()

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.observe()
    assert reads == read_number
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid


def test_cleared_source_needs_stable_samples_and_final_refresh(active):
    replay, browser, source = active()
    replay.screen = "covered"
    original = replay.dump_hierarchy
    samples = []

    def read():
        if replay.screen == "cleared":
            samples.append(replay.now)
        return original()

    replay.dump_hierarchy = read
    assert browser.observe(previous=source).identity == source.identity
    assert len(samples) == 4
    assert samples[-1] == samples[-2]
    assert samples[1] > samples[0]
    assert samples[2] > samples[1]


def test_final_clearance_refresh_cannot_change_source(active):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, _ = active()
    replay.screen = "covered"
    original = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        if replay.screen == "cleared":
            reads += 1
            if reads == 4:
                return cleared().replace("Sample Ocean Creator", "Another Creator")
        return original()

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError):
        browser.observe()
    assert reads == 4
    assert replay.taps == ["Continue watching"]
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("change", ["panel", "layer", "owner", "wrapper"])
def test_unexpected_recycler_ancestry_cannot_hide_prompt(active, change):
    from copy import deepcopy

    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, source = active()
    root = etree.fromstring(xml("reel-continue-covered").encode())
    button = root.xpath(
        './/*[@content-desc="Continue watching" and @clickable="true"]'
    )[0]
    panel = button.getparent()
    layer = panel.getparent()
    owner = layer.getparent()
    if change == "wrapper":
        wrapper = deepcopy(owner)
        for child in list(wrapper):
            wrapper.remove(child)
        owner.getparent().replace(owner, wrapper)
        wrapper.append(owner)
        node = wrapper
    else:
        node = {"panel": panel, "layer": layer, "owner": owner}[change]
    node.set("class", "androidx.recyclerview.widget.RecyclerView")
    malformed = etree.tostring(root, encoding="unicode")
    assert read_screen(malformed, (1080, 2340)).kind == "unsupported"
    replay.screens["covered"] = malformed
    replay.screen = "covered"
    with pytest.raises(InteractionError):
        browser.observe(previous=source)
    assert not replay.taps
    assert not replay.gestures
    assert not browser.browsing_valid


@pytest.mark.parametrize("target", ["title", "button", "back", "label"])
@pytest.mark.parametrize("geometry", [None, "bad-bounds", "[0,0][0,0]"])
def test_missing_prompt_geometry_is_unsupported_not_reader_error(target, geometry):
    root = etree.fromstring(xml("reel-continue-covered").encode())
    button = root.xpath(
        './/*[@content-desc="Continue watching" and @clickable="true"]'
    )[0]
    panel = button.getparent()
    node = {"title": panel[0], "button": button, "back": panel[2], "label": button[0]}[
        target
    ]
    if geometry is None:
        node.attrib.pop("bounds")
    else:
        node.set("bounds", geometry)
    assert read_screen(etree.tostring(root), (1080, 2340)).kind == "unsupported"


@pytest.mark.parametrize("caption", ["Are you still watching?", "Continue watching"])
def test_authored_caption_is_not_a_playback_prompt(caption):
    original = "A captured example caption describes a quiet ocean scene and a short moment of reflection during the day."
    screen = read_screen(cleared().replace(original, caption), (1080, 2340))
    assert screen.playback_prompt is None
    assert screen.posts[0].observable
    assert screen.posts[0].context["accessibility_caption"] == caption
