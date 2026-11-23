"""Bounded profile and comment evidence, separate from feed post attribution."""

import re

from taktik.core.shared.ui.geometry import bounds, text_of

from .models import Post
from .nodes import spans, visible


def comments(window, viewport, overlays):
    result = []
    for avatar in window.iter("node"):
        label = text_of(avatar)
        if avatar.get("class") != "android.widget.ImageView" or not label.endswith(
            " profile picture"
        ):
            continue
        name = label.removesuffix(" profile picture")
        group = avatar.getparent()
        authors = [
            n
            for n in group
            if n.get("class") == "android.widget.Button" and text_of(n) == name
        ]
        bodies = [
            n
            for n in group.iterdescendants()
            if n.get("class") == "android.widget.Button"
            and n.get("clickable") == "false"
            and text_of(n)
            and n not in authors
        ]
        if len(authors) != 1 or len(bodies) != 1 or not bounds(group):
            continue
        body = bodies[0]
        if (
            not visible(authors[0], viewport, overlays)
            or not visible(body, viewport, overlays)
            or bounds(group)[3] >= viewport[3]
        ):
            continue
        result.append(
            Post(
                name,
                text_of(body),
                bounds(group),
                spans=spans(group, viewport, overlays),
                caption_complete=None,
                observable=True,
                kind="comment",
            )
        )
    return tuple(result)


def profile_name(window, viewport, overlays):
    candidates = []
    for node in window.iter("node"):
        if (
            node.get("class") != "android.widget.Button"
            or not node.get("text")
            or not visible(node, viewport, overlays)
        ):
            continue
        parent = node.getparent()
        if (
            re.fullmatch(re.escape(node.get("text")) + r"\s*", text_of(parent))
            and len(node.get("text").strip()) > 1
        ):
            candidates.append(node.get("text"))
    return candidates[0] if len(candidates) == 1 else None
