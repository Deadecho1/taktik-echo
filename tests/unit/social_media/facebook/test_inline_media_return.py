"""A captured inline return reveals a Photo absent from the initial hierarchy."""

from dataclasses import replace

import pytest
from lxml import etree
from unit.social_media.facebook.replay import Replay, with_home_chrome, xml
from unit.social_media.facebook.test_browser import ACCOUNT

from scripts.eval.facebook_validation import Coverage, check_caption
from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.services.browsing import FacebookBrowser
from taktik.core.social_media.facebook.ui.screen import read_screen


def startup_xml(captured):
    root = etree.fromstring(captured.encode())
    facebook = next(
        node for node in root if node.get("package") == "com.facebook.katana"
    )
    root.remove(facebook)
    root.insert(0, facebook)
    return with_home_chrome(etree.tostring(root, encoding="unicode"))


class InlineMediaReplay(Replay):
    def __init__(self):
        super().__init__()
        self.screens = {
            name: xml("home-inline-media-" + name)
            for name in (
                "initial",
                "advance1",
                "advance2",
                "advance3",
                "collapsed",
                "expanded",
                "framed",
                "returned",
            )
        }
        self.screens["home"] = startup_xml(self.screens["initial"])
        collapsed = read_screen(self.screens["collapsed"], (1080, 2340))
        source = next(
            post
            for post in collapsed.posts
            if post.author_display_name == "Fixture Sports Page"
        )
        target = next(c.label for c in source.controls if c.label.endswith("… more"))
        framed = read_screen(self.screens["framed"], (1080, 2340))
        expanded = next(
            post
            for post in framed.posts
            if post.author_display_name == source.author_display_name
        )
        self.transitions["collapsed", target] = "expanded"
        self.transitions["framed", expanded.navigation_key[2][0]] = "returned"
        self.scrolls = iter(("advance1", "advance2", "advance3", "collapsed", "framed"))

    def swipe_points(self, points, duration):
        if self.screen == "own-settings":
            return super().swipe_points(points, duration)
        self.gestures.append(points)
        self.screen = next(self.scrolls)


@pytest.fixture
def running(monkeypatch, request):
    monkeypatch.setattr("taktik.core.shared.device.facade.time.sleep", lambda _: None)
    replay = InlineMediaReplay()
    if getattr(request, "param", None) == "initial_photo":
        replay.screens["collapsed"] = initial_photo_xml(replay.screens["collapsed"])
    browser = FacebookBrowser(replay.phone, {"home"})
    browser.start(ACCOUNT, "home")
    browser.advance()
    browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Sports Page"
    assert bool(source.post_context["media"]) == (
        getattr(request, "param", None) == "initial_photo"
    )
    replay.taps.clear()
    replay.gestures.clear()
    try:
        yield replay, browser, source
    finally:
        replay.phone.close().require()


def test_framing_revealed_photo_preserves_public_occurrence(running):
    replay, browser, original = running
    coverage = Coverage()
    report = check_caption(browser, original, coverage=coverage, max_scrolls=8)
    current = browser.observe(previous=original)
    assert current.identity == original.identity
    assert current.source_key == original.source_key
    assert current.post_context["native_source_key"] != original.source_key
    assert current.post_context["media"][0]["bounds"] == (0, 2027, 1080, 2340)
    assert current.post_context["text_inspection"] == report
    assert report["text_complete"] and report["scrolls"] == 1
    assert report["reading_viewports"] == 1 and not report["text_exceeds_viewport"]
    assert coverage.missing({"long_caption"}) == ["long_caption"]
    assert len(replay.taps) == 2 and len(replay.gestures) == 1


def source_node(root):
    author = root.xpath('.//*[@text="Fixture Sports Page"]')[0]
    return next(
        node
        for node in author.iterancestors()
        if node.getparent() is not None
        and node.getparent().get("resource-id") == "android:id/list"
    )


def change_return(captured, change):
    from copy import deepcopy

    root = etree.fromstring(captured.encode())
    source = source_node(root)
    photo = source.xpath('.//*[@content-desc="Photo"]')[0]
    author = source.xpath('.//*[@text="Fixture Sports Page"]')[0]
    menu = source.xpath('.//*[starts-with(@content-desc,"More options for")]')[0]
    if change == "author":
        for node in source.iter():
            for field in ("text", "content-desc"):
                node.set(
                    field,
                    node.get(field, "").replace("Fixture Sports Page", "Other Page"),
                )
    elif change == "body":
        for node in source.iter():
            for field in ("text", "content-desc"):
                node.set(
                    field,
                    node.get(field, "").replace(
                        "A short fixture caption", "A different fixture caption"
                    ),
                )
    elif change == "timestamp":
        for node in source.iter():
            for field in ("text", "content-desc"):
                node.set(
                    field,
                    node.get(field, "").replace("1d•Shared with", "2d•Shared with"),
                )
    elif change == "author_geometry":
        author.set("bounds", "[165,1713][759,1769]")
    elif change == "timestamp_geometry":
        stamp = source.xpath('.//*[@text="1d•Shared with: Public"]')[0]
        stamp.set("bounds", "[165,1781][267,1820]")
    elif change == "photo_gap":
        photo.set("bounds", "[0,2028][1080,2340]")
    elif change == "photo_width":
        photo.set("bounds", "[1,2027][1080,2340]")
    elif change == "photo_description":
        photo.set("content-desc", "Photo of a different subject")
    elif change == "photo_absent":
        photo.getparent().remove(photo)
    elif change == "photo_duplicate":
        photo.getparent().append(deepcopy(photo))
    elif change == "source_duplicate":
        source.getparent().append(deepcopy(source))
    elif change == "menu_duplicate":
        menu.getparent().append(deepcopy(menu))
    elif change == "header_competitor":
        competitor = deepcopy(menu)
        competitor.set("content-desc", "Competing action")
        menu.getparent().append(competitor)
    elif change == "overlay":
        etree.SubElement(
            root,
            "node",
            package="com.android.systemui",
            **{
                "class": "android.widget.FrameLayout",
                "bounds": "[0,1681][1080,2340]",
                "visible-to-user": "true",
            },
        )
    else:
        raise AssertionError(change)
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize(
    "change",
    [
        "author",
        "body",
        "timestamp",
        "author_geometry",
        "timestamp_geometry",
        "photo_gap",
        "photo_width",
        "photo_description",
        "photo_absent",
        "photo_duplicate",
        "source_duplicate",
        "menu_duplicate",
        "header_competitor",
        "overlay",
    ],
)
def test_changed_or_ambiguous_collapse_cannot_bind(running, change):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    replay.screens["returned"] = change_return(replay.screens["returned"], change)
    with pytest.raises(InteractionError):
        browser.read_more(original, max_scrolls=8)
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert len(replay.taps) == 2


def test_photo_must_exist_before_collapse(running):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    replay.screens["framed"] = change_return(replay.screens["framed"], "photo_absent")
    with pytest.raises(InteractionError):
        browser.read_more(original, max_scrolls=8)
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert len(replay.taps) == 2


def install_copy_link(replay, source):
    from unit.social_media.facebook.test_links import copied

    menu = next(
        label
        for label in source.post_context["available_actions"]
        if label.startswith("More options for ")
    )
    replay.transitions["returned", menu] = "home-quick-menu"
    replay.transitions["home-quick-menu", "More options "] = "home-expanded-menu"
    replay.transitions["home-expanded-menu", "Copy link "] = "copied-home"
    replay.returns.update(
        {
            "home-expanded-menu": "home-quick-menu",
            "home-quick-menu": "returned",
        }
    )
    root = etree.fromstring(replay.screens["returned"].encode())
    receipt = etree.fromstring(
        copied("https://www.facebook.com/share/p/FixtureReturn/").encode()
    )
    root.append(receipt[-1])
    replay.screens["copied-home"] = etree.tostring(root, encoding="unicode")
    original_read = replay.dump_hierarchy

    def read():
        value = original_read()
        if replay.screen == "copied-home":
            replay.screen = "home-expanded-menu"
        return value

    replay.dump_hierarchy = read


def test_original_observation_can_copy_link_and_retain_report(running):
    replay, browser, original = running
    report = browser.read_more(original, max_scrolls=8)
    install_copy_link(replay, original)
    reference = browser.copy_link(original)
    current = browser.observe(previous=original)
    assert reference.source_key == original.source_key
    assert current.post_url == reference.url
    assert current.post_context["text_inspection"] == report
    assert current.post_context["native_source_key"] != original.source_key
    assert len(replay.taps) == 5


@pytest.mark.parametrize(
    "change",
    [
        "photo_absent",
        "photo_description",
        "photo_duplicate",
        "source_duplicate",
    ],
)
def test_changed_bound_native_source_refuses_before_next_input(running, change):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    replay.screens["returned"] = change_return(replay.screens["returned"], change)
    with pytest.raises(InteractionError):
        browser.copy_link(original)
    assert len(replay.taps) == 2
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert browser._retained == {}


def test_media_report_uses_current_geometry_and_public_key(running):
    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    replay.screens["returned"] = change_return(replay.screens["returned"], "photo_gap")
    report = browser.inspect(original)
    assert report["source_key"] == original.source_key
    assert report["native_source_key"] != original.source_key
    assert report["crop"] == (0, 2028, 1080, 2274)
    current = browser.observe(previous=original)
    assert current.post_context["media_inspection"]["crop"] == report["crop"]
    assert current.post_context["media"][0]["bounds"] == (0, 2028, 1080, 2340)
    assert len(replay.taps) == 2


def test_media_geometry_change_during_capture_is_refused(running):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    original_capture = replay.screenshot

    def capture():
        result = original_capture()
        replay.screens["returned"] = change_return(
            replay.screens["returned"], "photo_gap"
        )
        return result

    replay.screenshot = capture
    with pytest.raises(InteractionError, match="Media visibility or geometry changed"):
        browser.inspect(original)
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert len(replay.taps) == 2


@pytest.mark.parametrize("action", ["start", "recover", "advance"])
def test_new_context_discards_previous_occurrence_binding(running, action):
    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    if action == "advance":
        replay.screens["next-source"] = successor_xml(replay.screens["returned"])
        replay.scrolls = iter(("next-source",))
        browser.advance()
    else:
        replay.screen = "home"
        if action == "start":
            browser.start(ACCOUNT, "home")
        else:
            browser.recover()
    current = browser.observe()
    assert current.identity != original.identity
    assert "native_source_key" not in current.post_context
    assert "text_inspection" not in current.post_context
    assert browser._source_binding is None


@pytest.mark.parametrize(
    "action", ["bad_index", "bad_workflow", "bad_action", "invalid_context"]
)
def test_failed_operation_discards_binding_and_requires_recovery(running, action):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    with pytest.raises((ValueError, InteractionError)):
        if action == "bad_index":
            browser.inspect(original, index=-1)
        elif action == "bad_workflow":
            browser.start(ACCOUNT, "reels")
        elif action == "bad_action":
            browser.act("invented", original)
        else:
            replay.screen = "own-profile"
            browser.observe()
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert browser._retained == {}
    assert len(replay.taps) == 2


@pytest.mark.parametrize(
    "refuse,message",
    [
        (
            lambda browser, other: browser.act("like", other),
            "does not refer to the current post",
        ),
        (
            lambda browser, other: browser.observe(previous=other),
            "changed while gathering observations",
        ),
    ],
    ids=["decision", "gathering"],
)
def test_a_refusal_about_another_post_keeps_the_binding(running, refuse, message):
    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    binding = browser._source_binding
    assert binding is not None
    taps = len(replay.taps)
    with pytest.raises(InteractionError, match=message):
        refuse(browser, replace(original, source_key="another post"))
    assert browser.browsing_valid
    assert browser._source_binding == binding
    assert len(replay.taps) == taps
    again = browser.observe(previous=original)
    assert again.source_key == original.source_key
    assert "text_inspection" in again.post_context


def successor_xml(captured):
    from copy import deepcopy

    from taktik.core.shared.ui.geometry import bounds

    root = etree.fromstring(captured.encode())
    source = source_node(root)
    successor = deepcopy(source)
    for node in source.getparent().iterdescendants():
        rect = bounds(node)
        if rect:
            left, top, right, bottom = rect
            node.set("bounds", f"[{left},{top - 750}][{right},{bottom - 750}]")
    for node in successor.iter():
        for field in ("text", "content-desc"):
            node.set(
                field,
                node.get(field, "").replace("Fixture Sports Page", "Successor Page"),
            )
    source.getparent().append(successor)
    return etree.tostring(root, encoding="unicode")


def initial_photo_xml(captured):
    from copy import deepcopy

    root = etree.fromstring(captured.encode())
    photo = deepcopy(
        source_node(etree.fromstring(xml("home-inline-media-returned").encode())).xpath(
            './/*[@content-desc="Photo"]'
        )[0]
    )
    photo.set("bounds", "[0,2266][1080,2340]")
    card_node(root).append(photo)
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize("running", ["initial_photo"], indirect=True)
def test_initially_present_photo_keeps_normal_native_identity(running):
    replay, browser, original = running
    report = browser.read_more(original, max_scrolls=8)
    current = browser.observe(previous=original)
    assert report["text_complete"]
    assert "source_continuity" not in report
    assert "native_source_key" not in current.post_context
    assert current.source_key == original.source_key
    assert len(replay.taps) == 2


@pytest.mark.parametrize("running", ["initial_photo"], indirect=True)
def test_initially_present_photo_cannot_use_new_binding_to_hide_replacement(running):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    replay.screens["returned"] = change_return(
        replay.screens["returned"], "photo_description"
    )
    with pytest.raises(InteractionError):
        browser.read_more(original, max_scrolls=8)
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert len(replay.taps) == 2


def test_original_observation_can_inspect_comments_and_retain_public_key(running):
    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    root = etree.fromstring(replay.screens["returned"].encode())
    etree.SubElement(
        card_node(root),
        "node",
        package="com.facebook.katana",
        **{
            "text": "Comment, 12 comments",
            "class": "android.widget.Button",
            "enabled": "true",
            "clickable": "true",
            "bounds": "[700,2100][1000,2190]",
        },
    )
    replay.screens["returned"] = etree.tostring(root, encoding="unicode")
    replay.transitions["returned", "Comment, 12 comments"] = "comments"
    replay.transitions["comments", "Close"] = "returned"
    report = browser.inspect_thread(original, max_posts=1, max_scrolls=0)
    current = browser.observe(previous=original)
    assert report["source_key"] == original.source_key
    assert report["native_source_key"] != original.source_key
    assert len(report["comments"]) == 1 and not report["complete"]
    assert current.post_context["thread_inspection"] == report
    assert len(replay.taps) == 4


@pytest.mark.parametrize("reported_key", [None, "different-source"])
def test_inspection_cannot_relabel_an_unbound_report(
    running, monkeypatch, reported_key
):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    report = {} if reported_key is None else {"source_key": reported_key}
    monkeypatch.setattr(browser.browser, "frame_media", lambda **_: report)
    with pytest.raises(InteractionError, match="bound native Facebook source changed"):
        browser.frame_media(original)
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert len(replay.taps) == 2


def test_transition_guard_failure_discards_binding(running):
    from taktik.core.shared.phone_interaction import InteractionError

    replay, browser, original = running
    browser.read_more(original, max_scrolls=8)
    replay.version_name = "unsupported"
    with pytest.raises(InteractionError):
        browser.transition("home")
    assert not browser.browsing_valid
    assert browser._source_binding is None
    assert browser._retained == {}
    assert len(replay.taps) == 2


def card_node(root):
    menu = source_node(root).xpath(
        './/*[starts-with(@content-desc,"More options for")]'
    )[0]
    return menu.getparent().getparent()
