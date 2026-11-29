"""Native detail toolbar evidence and explicitly altered unsafe variants."""

from copy import deepcopy

import pytest
from lxml import etree
from unit.social_media.facebook.replay import xml

from taktik.core.social_media.facebook.ui.screen import read_screen

UNSAFE = [
    "missing_close",
    "duplicate_close",
    "hidden_close",
    "disabled_close",
    "foreign_close",
    "clipped_close",
    "missing_geometry",
    "missing_search",
    "duplicate_title",
    "wrong_title",
    "hidden_title",
    "foreign_child",
    "extra_action",
    "wrong_ancestry",
    "hidden_ancestor",
    "disabled_ancestor",
    "foreign_ancestor",
    "clipped_ancestor",
    "duplicate_header",
    "covered_header",
    "external_cover",
]


def altered_detail(change):
    root = etree.fromstring(xml("detail-close-recovery").encode())
    close = root.xpath('.//*[@content-desc="Close"]')[0]
    header = close.getparent()
    title, search = header[1:]
    shell = header.getparent().getparent().getparent()
    if change == "missing_close":
        header.remove(close)
    elif change == "duplicate_close":
        header.append(deepcopy(close))
    elif change in {"hidden_close", "disabled_close", "foreign_close", "clipped_close"}:
        attribute, value = {
            "hidden_close": ("visible-to-user", "false"),
            "disabled_close": ("enabled", "false"),
            "foreign_close": ("package", "com.example.other"),
            "clipped_close": ("bounds", "[28,120][127,246]"),
        }[change]
        close.set(attribute, value)
    elif change == "missing_geometry":
        close.attrib.pop("bounds")
    elif change == "missing_search":
        header.remove(search)
    elif change == "duplicate_title":
        header.append(deepcopy(title))
    elif change == "wrong_title":
        title[0].set("text", "Different creator")
        title[0].set("content-desc", "Different creator")
    elif change == "hidden_title":
        title.set("visible-to-user", "false")
    elif change == "foreign_child":
        close[0].set("package", "com.example.other")
    elif change == "extra_action":
        close[0].set("clickable", "true")
    elif change == "wrong_ancestry":
        shell.set("class", "android.view.ViewGroup")
    elif change in {
        "hidden_ancestor",
        "disabled_ancestor",
        "foreign_ancestor",
        "clipped_ancestor",
    }:
        attribute, value = {
            "hidden_ancestor": ("visible-to-user", "false"),
            "disabled_ancestor": ("enabled", "false"),
            "foreign_ancestor": ("package", "com.example.other"),
            "clipped_ancestor": ("bounds", "[0,180][1080,257]"),
        }[change]
        shell.set(attribute, value)
    elif change == "duplicate_header":
        shell.addnext(deepcopy(shell))
    elif change == "covered_header":
        cover = deepcopy(shell)
        cover.set("drawing-order", "99")
        shell.addnext(cover)
    elif change == "external_cover":
        cover = deepcopy(root[0])
        for child in list(cover):
            cover.remove(child)
        cover.set("package", "com.example.other")
        cover.set("bounds", "[0,136][1080,257]")
        root.append(cover)
    else:
        raise AssertionError(change)
    return etree.tostring(root, encoding="unicode")


@pytest.mark.parametrize("name", ["detail-close-entry", "detail-close-recovery"])
def test_native_header_retains_the_exact_close_control(name):
    screen = read_screen(xml(name), (1080, 2340))
    assert screen.kind == "detail"
    assert screen.detail_header.title == "מקור בדיקה’s post"
    assert screen.detail_header.close == screen.control("Close")
    assert screen.detail_header.close.bounds == (28, 147, 127, 246)


@pytest.mark.parametrize("change", UNSAFE)
def test_unsafe_detail_header_cannot_become_feed_or_authorize_close(change):
    screen = read_screen(altered_detail(change), (1080, 2340))
    assert screen.kind in {"detail", "unsupported"}
    assert screen.detail_header is None or screen.detail_header.close is None


def test_authored_toolbar_in_a_feed_card_cannot_authorize_detail_close():
    root = etree.fromstring(xml("detail-close-source").encode())
    detail = etree.fromstring(xml("detail-close-recovery").encode())
    close = detail.xpath('.//*[@content-desc="Close"]')[0]
    toolbar = close.getparent().getparent().getparent().getparent()
    feed = root.xpath('.//*[@class="androidx.recyclerview.widget.RecyclerView"]')[0]
    feed.append(toolbar)
    screen = read_screen(etree.tostring(root, encoding="unicode"), (1080, 2340))
    assert screen.detail_header is None
