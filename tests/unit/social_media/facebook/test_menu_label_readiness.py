"""Initial native label clipping must clear before a menu becomes actionable."""

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml
from unit.social_media.facebook.test_home_modules import running
from unit.social_media.facebook.test_links import copied
from unit.social_media.facebook.test_menu_readiness import menu_frames

from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    InteractionError,
    SessionExpired,
)
from taktik.core.social_media.facebook.ui.screen import read_screen

CLIPPED = "home-menu-label-clipped"
CLEAR = "home-menu-label-clear"


@pytest.fixture
def selected(monkeypatch):
    replay, browser, _ = running(monkeypatch, xml("home-menu-label-source"))
    if browser.observe().author_display_name != "Fixture Menu Label ":
        browser.advance()
    source = browser.observe()
    assert source.author_display_name == "Fixture Menu Label "
    label = "More options for Fixture Menu Label ’s post"
    replay.transitions["captured-home", label] = "moving-menu"
    replay.transitions["moving-menu", "More options "] = "home-expanded-menu"
    replay.transitions["home-expanded-menu", "Copy link "] = "copied-home"
    replay.returns["home-expanded-menu"] = "captured-home"
    # Only the clipboard receipt, options continuation, and return order are synthetic.
    root = etree.fromstring(
        copied("https://www.facebook.com/share/p/LabelFixture/").encode()
    )
    root.replace(root[0], etree.fromstring(xml("home-menu-label-source").encode())[0])
    replay.screens["copied-home"] = etree.tostring(root, encoding="unicode")
    replay.taps.clear()
    replay.gestures.clear()
    return replay, browser, source, label


def test_public_copy_waits_for_native_child_label_clearance(selected, monkeypatch):
    replay, browser, source, label = selected
    reads = menu_frames(replay, [xml(CLIPPED), xml(CLEAR)])
    original = replay.phone.tap

    def tap(rect, **kwargs):
        if replay.screen == "moving-menu":
            assert len(reads) == 5  # One clipped, three clear, one final refresh.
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
    assert replay.taps == [label, "More options ", "Copy link "]
    assert not replay.gestures


def test_persistent_child_label_clipping_is_bounded_without_menu_input(selected):
    replay, browser, source, label = selected
    reads = menu_frames(replay, [xml(CLIPPED)])
    with pytest.raises(InteractionError, match="menu did not settle"):
        browser.copy_link(source)
    assert len(reads) == 8
    assert replay.taps == [label]
    assert not browser.browsing_valid


@pytest.mark.parametrize("clear_reads", [1, 3])
def test_clipping_return_after_clearance_refuses_before_action(selected, clear_reads):
    replay, browser, source, label = selected
    menu_frames(replay, [xml(CLIPPED)] + [xml(CLEAR)] * clear_reads + [xml(CLIPPED)])
    with pytest.raises(InteractionError, match="menu changed"):
        browser.copy_link(source)
    assert replay.taps == [label]
    assert not browser.browsing_valid


def test_reader_keeps_clipped_label_invisible():
    screen = read_screen(xml(CLIPPED), (1080, 2340))
    child = next(s for s in screen.spans if s.text == "Not interested")
    assert not child.visible
    assert screen.control("Not interested ") is not None


def test_missing_optional_menu_row_bounds_returns_a_screen():
    root = etree.fromstring(xml(CLEAR).encode())
    owner = root.xpath(
        './/*[@class="android.widget.Button" and @content-desc="AI content "]'
    )[0]
    owner.attrib.pop("bounds")
    screen = read_screen(etree.tostring(root), (1080, 2340))
    assert screen.kind == "post_menu"
    assert screen.control("AI content ") is None
    assert not next(span for span in screen.spans if span.text == "AI content").visible


@pytest.mark.parametrize(
    "change",
    [
        "text",
        "state",
        "hidden",
        "foreign",
        "disabled",
        "wrapper",
        "horizontal",
        "disclosure",
        "ownership",
    ],
)
def test_clearance_does_not_hide_unrelated_changes(selected, change):
    replay, browser, source, label = selected
    root = etree.fromstring(xml(CLEAR).encode())
    child = root.xpath('.//*[@text="Not interested"]')[0]
    row = child.getparent().getparent()
    if change == "state":
        row.set("selected", "true")
    elif change == "wrapper":
        child.getparent().set("clickable", "true")
    elif change == "ownership":
        wrapper = child.getparent()
        row.remove(wrapper)
        row.addnext(wrapper)
    elif change == "horizontal":
        child.set("bounds", "[167,1530][1014,1564]")
    elif change == "disclosure":
        root.xpath('.//*[@text="AI content"]')[0].set("visible-to-user", "false")
    else:
        attr, value = {
            "text": ("text", "Different label"),
            "hidden": ("visible-to-user", "false"),
            "foreign": ("package", "com.example.foreign"),
            "disabled": ("enabled", "false"),
        }[change]
        child.set(attr, value)
        if change == "text":
            child.set("content-desc", value)
    menu_frames(replay, [xml(CLIPPED), etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps == [label]
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "defect",
    [
        "too_far",
        "resized",
        "hidden",
        "foreign",
        "disabled",
        "selected",
        "focusable",
        "wrapper_hidden",
        "wrapper_foreign",
        "wrapper_disabled",
        "wrapper_clickable",
        "wrong_owner",
        "extra_child",
        "owner_bounds",
    ],
)
def test_unknown_initial_clipping_cannot_become_actionable(selected, defect):
    replay, browser, source, label = selected
    root = etree.fromstring(xml(CLIPPED).encode())
    child = root.xpath('.//*[@text="Not interested"]')[0]
    wrapper = child.getparent()
    owner = wrapper.getparent()
    if defect == "too_far":
        child.set("bounds", "[166,1531][1013,1565]")
    elif defect == "resized":
        child.set("bounds", "[166,1532][1013,1565]")
    elif defect == "wrong_owner":
        owner.remove(wrapper)
        owner.addnext(wrapper)
    elif defect == "extra_child":
        etree.SubElement(wrapper, "node", bounds="[166,1535][1013,1569]")
    elif defect == "owner_bounds":
        owner.attrib.pop("bounds")
    else:
        node = wrapper if defect.startswith("wrapper_") else child
        attribute, value = {
            "hidden": ("visible-to-user", "false"),
            "foreign": ("package", "com.example.foreign"),
            "disabled": ("enabled", "false"),
            "selected": ("selected", "true"),
            "focusable": ("focusable", "true"),
            "clickable": ("clickable", "true"),
        }[defect.removeprefix("wrapper_")]
        node.set(attribute, value)
    menu_frames(replay, [etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps == [label]
    assert not browser.browsing_valid


@pytest.mark.parametrize(
    "interruption", ["cancel", "deadline", "foreground", "version"]
)
def test_pending_label_preserves_lifecycle(selected, monkeypatch, interruption):
    replay, browser, source, label = selected
    reads = menu_frames(replay, [xml(CLIPPED), xml(CLEAR)])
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
    assert replay.taps == [label]
    assert not browser.browsing_valid


@pytest.mark.parametrize("cover", ["notification", "clipboard"])
def test_cover_during_initial_clipping_refuses_without_menu_input(selected, cover):
    replay, browser, source, label = selected
    root = etree.fromstring(xml(CLIPPED).encode())
    if cover == "clipboard":
        root.append(
            etree.fromstring(
                copied("https://www.facebook.com/share/p/Stale/").encode()
            )[-1]
        )
    else:
        etree.SubElement(
            root,
            "node",
            package="com.example.notification",
            bounds="[0,1300][1080,1500]",
        )
    menu_frames(replay, [xml(CLIPPED), etree.tostring(root, encoding="unicode")])
    with pytest.raises(InteractionError):
        browser.copy_link(source)
    assert replay.taps == [label]
    assert not browser.browsing_valid
