"""Recognize identity evidence while a native Reel author row is clipped."""

import re

from taktik.core.shared.ui.geometry import bounds, intersection, text_of

from .constants import PACKAGE
from .nodes import covering_frames, exposed, visible


def occluded_reel_author(card, viewport, overlays):
    if not overlays:
        return None
    authors = [
        (
            node,
            re.fullmatch(r"(.+), Privacy setting (.+)\. View profile", text_of(node)),
        )
        for node in card.iter("node")
    ]
    authors = [(node, match) for node, match in authors if match]
    if len(authors) != 1:
        return None
    author, match = authors[0]
    if (
        author.get("class") != "android.widget.Button"
        or author.get("clickable") != "true"
        or not visible(author, viewport)
        or any(
            node.get("package") != PACKAGE or node.get("enabled") != "true"
            for node in (author, *author.iterancestors("node"))
        )
        or not any(intersection(bounds(author), overlay) for overlay in overlays)
    ):
        return None
    return match


def clipped_reel_author(card, targets, viewport, overlays):
    description = text_of(card.getparent())
    if (
        overlays
        or not exposed(card)
        or not description
        or sum(c.label == description for c in targets) != 1
    ):
        return None
    authors = [
        (
            node,
            re.fullmatch(r"(.+), Privacy setting (.+)\. View profile", text_of(node)),
        )
        for node in card.iter("node")
    ]
    authors = [(node, match) for node, match in authors if match]
    if len(authors) != 1:
        return None
    author, match = authors[0]
    rect = bounds(author)
    if (
        author.get("class") != "android.widget.Button"
        or author.get("clickable") != "true"
        or rect is None
        or intersection(rect, viewport) != rect
        or intersection(rect, bounds(card)) != rect
        or covering_frames(author)
    ):
        return None
    ancestors = [author, *author.iterancestors()]
    clipped = []
    for index, node in enumerate(ancestors):
        if node.tag == "hierarchy":
            continue
        outer = bounds(node)
        if (
            node.get("package") != PACKAGE
            or node.get("visible-to-user") != "true"
            or node.get("enabled") != "true"
            or outer is None
        ):
            return None
        if intersection(rect, outer) == rect:
            continue
        if (
            node.get("class") != "android.view.ViewGroup"
            or text_of(node)
            or node.get("clickable") != "false"
            or node.get("scrollable") != "false"
            or not outer[0] <= rect[0] < rect[2] <= outer[2]
            or not rect[1] < outer[1] < outer[3]
            or rect[3] > outer[3]
            or outer[1] - rect[1] > (viewport[2] - viewport[0]) * 0.25
        ):
            return None
        clipped.append((index, outer))
    if (
        len(clipped) != 2
        or clipped[1][0] != clipped[0][0] + 1
        or clipped[0][1] != clipped[1][1]
    ):
        return None
    return match
