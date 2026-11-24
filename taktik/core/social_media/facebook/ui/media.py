"""Recognize native media surfaces without treating arbitrary paint layers as content."""

import re

from taktik.core.shared.ui.geometry import bounds, intersection, text_of
from taktik.core.social_media.facebook.ui.constants import PACKAGE


def photo_sphere(node):
    if (
        node.get("class") != "android.widget.FrameLayout"
        or node.get("package") != PACKAGE
        or node.get("clickable") != "true"
        or node.get("enabled") != "true"
        or text_of(node)
        or bounds(node) is None
    ):
        return False
    rect = bounds(node)
    for owner in (node, *node.iterancestors()):
        if owner.tag == "hierarchy":
            continue
        outer = bounds(owner)
        if (
            owner.get("package") != PACKAGE
            or owner.get("visible-to-user") == "false"
            or outer is None
            or intersection(rect, outer) != rect
        ):
            return False
    signature = [
        ("android.view.View", "360 photo"),
        ("android.widget.ImageView", ""),
        ("android.widget.FrameLayout", ""),
        ("android.widget.RelativeLayout", ""),
    ]
    if [(child.get("class"), text_of(child)) for child in node] != signature:
        return False
    if any(
        len(child)
        or child.get("package") != PACKAGE
        or child.get("visible-to-user") == "false"
        or child.get("clickable") != "false"
        or bounds(child) != bounds(node)
        for child in node
    ):
        return False
    wrapper = node.getparent()
    card = wrapper.getparent() if wrapper is not None else None
    if (
        wrapper is None
        or wrapper.get("class") != "android.view.ViewGroup"
        or len(wrapper) != 1
        or card is None
        or len(card) < 2
        or card[0] is wrapper
        or bounds(card[0]) is None
        or bounds(node)[1] < bounds(card[0])[3]
    ):
        return False
    options = [
        child
        for child in card[0].iter("node")
        if child.get("class") == "android.widget.Button"
        and child.get("package") == PACKAGE
        and child.get("clickable") == "true"
        and re.fullmatch(r"More options for (.+)[’']s post", text_of(child))
    ]
    return len(options) == 1
