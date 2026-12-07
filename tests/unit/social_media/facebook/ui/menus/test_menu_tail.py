"""Native bottom-row clipping must clear before a post-menu action."""

import pytest
from unit.social_media.facebook import test_menu_readiness
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_menu_readiness import menu_frames

from taktik.core.shared.phone_interaction import InteractionError
from taktik.core.social_media.facebook.ui.screen import read_screen


@pytest.fixture
def running(monkeypatch):
    return test_menu_readiness.running.__wrapped__(monkeypatch)


CLIPPED = "home-menu-tail-clipped"
CLEAR = "home-menu-tail-clear"


def test_native_menu_tail_reveals_matching_label_before_copy(running, monkeypatch):
    replay, browser, source = running
    reads = menu_frames(replay, [xml(CLIPPED), xml(CLEAR)])
    original = replay.phone.tap

    def tap(rect, **kwargs):
        if replay.screen == "moving-menu":
            assert reads[-4:] == [xml(CLEAR)] * 4
            assert (
                rect
                == read_screen(xml(CLEAR), (1080, 2340)).control("More options ").bounds
            )
        return original(rect, **kwargs)

    monkeypatch.setattr(replay.phone, "tap", tap)
    reference = browser.copy_link(source)
    assert reference.source_key == source.source_key
    assert browser.observe().identity == source.identity
    assert len(replay.taps) == 3
    assert not replay.gestures


def test_persistent_native_clipped_tail_is_bounded_without_menu_input(running):
    replay, browser, source = running
    reads = menu_frames(replay, [xml(CLIPPED)])
    with pytest.raises(InteractionError, match="menu did not settle"):
        browser.copy_link(source)
    assert len(reads) == 8
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize("clear_reads", [1, 3])
def test_recurrent_clipping_refuses_before_menu_action(running, clear_reads):
    replay, browser, source = running
    menu_frames(replay, [xml(CLIPPED)] + [xml(CLEAR)] * clear_reads + [xml(CLIPPED)])
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


def altered(name, change):
    from lxml import etree

    root = etree.fromstring(xml(name).encode())
    node = root.xpath('.//*[@content-desc="More options "]')[0]
    change(root, node)
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize("frame", [CLIPPED, CLEAR])
@pytest.mark.parametrize(
    "defect",
    [
        "foreign",
        "disabled",
        "hidden",
        "selected",
        "owner_interactive",
        "owner_class",
        "listing_class",
        "extra_text",
    ],
)
def test_tail_requires_native_owned_evidence(running, frame, defect):
    from lxml import etree

    replay, browser, source = running

    def damage(root, node):
        if defect == "owner_interactive":
            node.getparent().set("clickable", "true")
        elif defect == "owner_class":
            node.getparent().set("class", "android.widget.FrameLayout")
        elif defect == "listing_class":
            node.getparent().getparent().set("class", "android.view.ViewGroup")
        elif defect == "extra_text":
            sibling = etree.SubElement(node.getparent(), "node", **dict(node.attrib))
            sibling.set("clickable", "false")
            sibling.set("text", "Changed menu disclosure")
            sibling.set("content-desc", "Changed menu disclosure")
        else:
            attr, value = {
                "foreign": ("package", "com.example.other"),
                "disabled": ("enabled", "false"),
                "hidden": ("visible-to-user", "false"),
                "selected": ("selected", "true"),
            }[defect]
            node.set(attr, value)

    damaged = altered(frame, damage)
    assert read_screen(damaged, (1080, 2340)).menu_tail_clipped is None
    frames = [damaged] if frame == CLIPPED else [xml(CLIPPED), damaged]
    menu_frames(replay, frames)
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect",
    [
        "child_label",
        "child_hidden",
        "child_foreign",
        "child_disabled",
        "child_interactive",
        "wrapper_interactive",
        "detached_label",
        "row_resize",
        "row_horizontal",
        "prefix_reflow",
        "overlay",
        "clipboard",
    ],
)
def test_clearance_never_hides_changed_menu_evidence(running, defect):
    from lxml import etree
    from unit.social_media.facebook.test_links import copied

    from taktik.core.shared.ui.geometry import bounds

    replay, browser, source = running

    def damage(root, node):
        if defect == "clipboard":
            root.append(
                etree.fromstring(
                    copied("https://www.facebook.com/share/p/Stale/").encode()
                )[-1]
            )
            return
        if defect == "overlay":
            root.append(
                etree.fromstring(
                    '<node package="com.example.other" bounds="[0,1400][1080,1700]" />'
                )
            )
            return
        child = node[0][0]
        if defect == "child_label":
            child.set("text", "Changed options")
            child.set("content-desc", "Changed options")
        elif defect.startswith("child_"):
            attr, value = {
                "child_hidden": ("visible-to-user", "false"),
                "child_foreign": ("package", "com.example.other"),
                "child_disabled": ("enabled", "false"),
                "child_interactive": ("clickable", "true"),
            }[defect]
            child.set(attr, value)
        elif defect == "wrapper_interactive":
            node[0].set("clickable", "true")
        elif defect == "detached_label":
            wrapper = node[0]
            node.remove(wrapper)
            node.addnext(wrapper)
        else:
            target = (
                root.xpath('.//*[@content-desc="Interested "]')[0]
                if defect == "prefix_reflow"
                else node
            )
            for item in target.iter("node"):
                left, top, right, bottom = bounds(item)
                dx = 1 if defect == "row_horizontal" else 0
                dy = 1 if defect == "prefix_reflow" else 0
                grow = 1 if defect == "row_resize" and item is target else 0
                item.set(
                    "bounds",
                    f"[{left + dx},{top + dy}][{right + dx},{bottom + dy + grow}]",
                )

    menu_frames(replay, [xml(CLIPPED), altered(CLEAR, damage)])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
def test_tail_wait_preserves_lifecycle_guards(running, monkeypatch, interruption):
    from taktik.core.shared.phone_interaction import (
        InteractionCancelled,
        SessionExpired,
    )

    replay, browser, source = running
    menu_frames(replay, [xml(CLIPPED), xml(CLEAR)])
    original = replay.phone.wait

    def wait(*args, **kwargs):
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


@pytest.mark.parametrize("clear_reads", [1, 3])
@pytest.mark.parametrize(
    "defect", ["parent_interactive", "child_foreign", "wrapper_interactive"]
)
def test_clear_tail_ownership_remains_required_until_input(
    running, clear_reads, defect
):
    replay, browser, source = running

    def damage(root, node):
        if defect == "parent_interactive":
            node.getparent().set("clickable", "true")
        elif defect == "child_foreign":
            node[0][0].set("package", "com.example.other")
        else:
            node[0].set("clickable", "true")

    menu_frames(
        replay, [xml(CLIPPED)] + [xml(CLEAR)] * clear_reads + [altered(CLEAR, damage)]
    )
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert len(replay.taps) == 1
    assert not browser.browsing_valid
