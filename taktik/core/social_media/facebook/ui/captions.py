"""Native Reel caption targets and metadata, independent of text completeness."""

import re

from taktik.core.shared.ui.geometry import bounds, intersection, text_of

from .constants import PACKAGE
from .nodes import visible

PUBLICATION_DATE = re.compile(
    r"(?:January|February|March|April|May|June|July|August|September|October|"
    r"November|December) (?:[1-9]|[12][0-9]|3[01])(?:, [0-9]{4})?"
    r"|[1-9][0-9]* (?:minute|hour|day|week|month|year)s? ago"
)


def _caption_node(card, target):
    if target is None:
        return None
    candidates = [
        node
        for node in card.iter("node")
        if node.get("class") == "android.widget.Button"
        and text_of(node) == target.label
        and bounds(node) == target.bounds
    ]
    return candidates[0] if len(candidates) == 1 else None


def reel_caption_exclusions(window, card, target):
    caption = _caption_node(card, target)
    if caption is None:
        return None
    ancestors = set(caption.iterancestors())
    excluded = []
    for node in window.iter("node"):
        if node is caption or node in ancestors or node.get("clickable") != "true":
            continue
        rect = bounds(node)
        if rect is None:
            return None
        if (
            node.get("class") == "android.widget.FrameLayout"
            and text_of(node) == "Tap to show video controls"
            and rect == bounds(card)
            and not len(node)
            and card in node.iterancestors()
        ):
            continue
        if intersection(rect, target.bounds):
            excluded.append(rect)
    return tuple(excluded)


def reel_caption_details(card, target, viewport, overlays):
    caption = _caption_node(card, target)
    if caption is None:
        return None
    group = caption.getparent()
    if (
        group.get("class") != "android.view.ViewGroup"
        or group.get("package") != PACKAGE
        or group.get("clickable") != "false"
        or group.get("enabled") != "true"
        or text_of(group)
        or any(
            ancestor.get("package") != PACKAGE or ancestor.get("enabled") != "true"
            for ancestor in group.iterancestors("node")
        )
        or not visible(group, viewport, overlays)
        or len(group) not in {1, 2}
        or group[0] is not caption
    ):
        return None
    publication_date = None
    if len(group) == 2:
        date = group[1]
        label = text_of(date)
        if (
            date.get("class") != "android.view.ViewGroup"
            or date.get("package") != PACKAGE
            or date.get("clickable") != "false"
            or date.get("enabled") != "true"
            or len(date)
            or date.get("text") != label
            or date.get("content-desc") != label
            or PUBLICATION_DATE.fullmatch(label) is None
            or not visible(date, viewport, overlays)
            or bounds(date)[1] < target.bounds[3]
        ):
            return None
        publication_date = label
    return {"bounds": bounds(group), "publication_date": publication_date}
