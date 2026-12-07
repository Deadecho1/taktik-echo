"""Native linked caption rows are not safe collapse targets, including whitespace."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
    Status,
)
from taktik.core.shared.ui.geometry import bounds
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser


def caption_node(root):
    return next(
        n
        for n in root.iter("node")
        if n.get("clickable") == "true"
        and n.get("class") == "android.view.ViewGroup"
        and n.get("text", "").startswith(("A fixture caption", "“A fixture leading"))
    )


def shifted_collapse():
    """Synthetic restoration of the original source after its captured 329px scroll."""
    root = etree.fromstring(xml("home-collapse-linked-collapsed").encode())
    card = (
        root.xpath(
            './/*[@content-desc="More options for Fixture Linked Creator’s post"]'
        )[0]
        .getparent()
        .getparent()
    )
    for node in card.iter("node"):
        left, top, right, bottom = bounds(node)
        node.set("bounds", f"[{left},{top - 329}][{right},{bottom - 329}]")
    for parent in card.iterancestors("node"):
        left, top, right, bottom = bounds(parent)
        parent.set("bounds", f"[{left},{min(top, 1483)}][{right},{bottom}]")
    return etree.tostring(root, encoding="unicode")


def running(monkeypatch, layout="leading", seed=1, expanded=None, collapsed=None):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = Replay(seed=seed)
    collapsed = collapsed or xml(f"home-collapse-{layout}-collapsed")
    replay.screens["collapsed"] = (
        with_home_chrome(collapsed) if layout == "linked" else collapsed
    )
    replay.screens["expanded"] = expanded or xml(f"home-collapse-{layout}-expanded")
    replay.screens["readable"] = xml("home-collapse-linked-readable")
    replay.screens["restored"] = (
        shifted_collapse()
        if layout == "linked"
        else xml("home-collapse-leading-restored")
    )
    replay.screens["search"] = xml("reel-caption-link-search")
    replay.transitions["own-profile", "Home, tab 1 of 6"] = "collapsed"
    replay.transitions["collapsed", "more"] = "expanded"
    replay.next_scroll = "readable"
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    replay.screens["collapsed"] = collapsed
    if layout == "linked":
        browser.advance()
    source = browser.observe()
    replay.taps.clear()
    replay.gestures.clear()
    points = []
    original_click = replay.click

    def click(x, y):
        if replay.screen in {"expanded", "readable"}:
            points.append((x, y))
            replay.taps.append("collapse")
            tree = etree.fromstring(replay.dump_hierarchy().encode())
            caption = caption_node(tree)
            body = bounds(caption)
            first_link = min(
                bounds(n)[1] for n in caption if n.get("clickable") == "true"
            )
            # The failed native tap opened Search outside the reported hashtag box.
            replay.screen = (
                "restored"
                if body[0] <= x < body[2] and body[1] <= y < first_link
                else "search"
            )
        else:
            original_click(x, y)

    replay.click = click
    return replay, browser, source, points


@pytest.mark.parametrize("seed", [1, 3, 6])
def test_linked_inline_caption_collapses_through_plain_leading_line(monkeypatch, seed):
    replay, browser, source, points = running(monkeypatch, "leading", seed)
    coverage = Coverage()
    report = check_caption(browser, source, coverage=coverage)
    assert report["expanded"] and report["text_complete"]
    assert report["scrolls"] == 0
    assert browser.observe().identity == source.identity
    assert browser.observe().caption == source.caption
    assert len(points) == 1
    assert replay.taps == ["more", "collapse"]
    assert coverage.missing({"long_caption"}) == ["long_caption"]


def test_full_width_native_link_refuses_collapse_without_input(monkeypatch):
    replay, browser, source, points = running(monkeypatch, "linked")
    coverage = Coverage()
    with pytest.raises(
        InteractionError, match="No safe native expanded-caption collapse target"
    ):
        check_caption(browser, source, coverage=coverage)
    assert replay.taps == ["more"] and not points
    assert len(replay.gestures) == 1
    assert not browser.browsing_valid
    assert coverage.missing({"read_more"}) == ["read_more"]


@pytest.mark.parametrize(
    "variant",
    [
        "unknown_bounds",
        "unlabeled",
        "hidden",
        "disabled",
        "outside_card",
        "outside_unknown",
        "outside_caption",
        "narrow_leading_line",
        "link_at_start",
    ],
)
def test_unsafe_native_leading_line_refuses_collapse_without_tapping(
    monkeypatch, variant
):
    root = etree.fromstring(xml("home-collapse-leading-expanded").encode())
    caption = caption_node(root)
    child = caption[0]
    if variant == "unknown_bounds":
        child.set("bounds", "unreadable")
    elif variant == "unlabeled":
        child.set("text", "")
        child.set("class", "android.view.ViewGroup")
        child.set("bounds", caption.get("bounds"))
    elif variant in {"hidden", "disabled"}:
        child.set("visible-to-user" if variant == "hidden" else "enabled", "false")
    elif variant in {"outside_card", "outside_unknown"}:
        extra = deepcopy(child)
        extra.set("text", "Unrelated input target")
        extra.set(
            "bounds",
            "unreadable" if variant == "outside_unknown" else caption.get("bounds"),
        )
        next(
            n for n in caption.iterancestors() if n.get("scrollable") == "true"
        ).append(extra)
    elif variant == "outside_caption":
        for node in caption.iterdescendants("node"):
            if node.get("clickable") == "true":
                node.set("bounds", "[1100,1700][1200,1800]")
    elif variant == "narrow_leading_line":
        left, _top, right, bottom = bounds(child)
        child.set("bounds", f"[{left},{bounds(caption)[1] + 12}][{right},{bottom}]")
    else:
        # An interactive native child starts at the body's first character.
        child.set("text", caption.get("text").splitlines()[0])
    replay, browser, source, points = running(
        monkeypatch, expanded=etree.tostring(root, encoding="unicode")
    )
    with pytest.raises(InteractionError):
        browser.read_more(source)
    assert replay.taps == ["more"]
    assert not points
    assert not browser.browsing_valid


def test_known_blank_padding_before_a_link_refuses_before_expansion(monkeypatch):
    changed = []
    for name in ("collapsed", "expanded"):
        root = etree.fromstring(xml(f"home-collapse-leading-{name}").encode())
        caption = caption_node(root)
        first_line = caption.get("text").splitlines()[0]
        for attr in ("text", "content-desc"):
            caption.set(attr, caption.get(attr).replace(first_line, " \n ", 1))
        changed.append(etree.tostring(root, encoding="unicode"))
    replay, browser, source, points = running(
        monkeypatch, collapsed=changed[0], expanded=changed[1]
    )
    with pytest.raises(
        InteractionError, match="Home caption has no safe expansion target"
    ) as error:
        browser.read_more(source)
    assert error.value.result.status == Status.UNSUPPORTED
    assert replay.taps == []
    assert not points


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
def test_inline_collapse_retains_lifecycle_guards(monkeypatch, interruption):
    replay, browser, source, points = running(monkeypatch)
    original_read = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        if replay.screen == "expanded":
            reads += 1
            if reads == 2:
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
        return original_read()

    replay.dump_hierarchy = read
    expected = {"cancel": InteractionCancelled, "deadline": SessionExpired}.get(
        interruption, InteractionError
    )
    with pytest.raises(expected):
        browser.read_more(source)
    assert replay.taps == ["more"]
    assert not points
    assert not browser.browsing_valid


def test_new_competing_target_invalidates_final_collapse_geometry(monkeypatch):
    replay, browser, source, points = running(monkeypatch)
    root = etree.fromstring(replay.screens["expanded"].encode())
    caption = caption_node(root)
    extra = deepcopy(caption[0])
    extra.set("text", "New unrelated control")
    extra.set("bounds", caption.get("bounds"))
    next(n for n in caption.iterancestors() if n.get("scrollable") == "true").append(
        extra
    )
    changed = etree.tostring(root, encoding="unicode")
    original_read = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        if replay.screen == "expanded":
            reads += 1
            if reads > 1:
                return changed
        return original_read()

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError, match="changed before native collapse"):
        browser.read_more(source)
    assert replay.taps == ["more"]
    assert not points


def test_uncertain_collapse_is_not_repeated(monkeypatch):
    replay, browser, source, points = running(monkeypatch)
    original_click = replay.long_click
    attempted = []

    def click(x, y, duration=0):
        if replay.screen == "expanded":
            attempted.append((x, y))
            raise OSError("Collapse transport outcome is unknown")
        return original_click(x, y, duration)

    replay.long_click = click
    with pytest.raises(InteractionError, match="Collapse transport outcome is unknown"):
        browser.read_more(source)
    assert len(attempted) == 1
    assert replay.taps == ["more"]
    assert not points
    assert not browser.browsing_valid


def test_changed_expanded_caption_refuses_before_collapse(monkeypatch):
    replay, browser, source, points = running(monkeypatch)
    root = etree.fromstring(replay.screens["expanded"].encode())
    caption = caption_node(root)
    for attr in ("text", "content-desc"):
        caption.set(attr, caption.get(attr) + " Changed disclosure")
    changed = etree.tostring(root, encoding="unicode")
    original_read = replay.dump_hierarchy
    reads = 0

    def read():
        nonlocal reads
        if replay.screen == "expanded":
            reads += 1
            if reads > 1:
                return changed
        return original_read()

    replay.dump_hierarchy = read
    with pytest.raises(InteractionError, match="changed before native collapse"):
        browser.read_more(source)
    assert replay.taps == ["more"]
    assert not points
