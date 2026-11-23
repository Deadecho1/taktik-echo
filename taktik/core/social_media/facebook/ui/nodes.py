"""Native node validity and geometry independent of Facebook layout rules."""

from lxml import etree

from taktik.core.shared.ui.geometry import bounds, free_regions, intersection, text_of
from taktik.core.social_media.facebook.ui.constants import PACKAGE

from .models import Control, Span


def parse(xml):
    try:
        root = etree.fromstring(
            xml.encode() if isinstance(xml, str) else xml,
            etree.XMLParser(resolve_entities=False, no_network=True),
        )
    except (etree.XMLSyntaxError, ValueError, TypeError):
        return None
    if root.tag != "hierarchy" or root.getroottree().docinfo.doctype:
        return None
    return root


def visible(node, viewport, overlays=()):
    rect = bounds(node)
    if rect is None or viewport is None or intersection(rect, viewport) != rect:
        return False
    for ancestor in (node, *node.iterancestors()):
        if ancestor.tag == "hierarchy":
            continue
        if ancestor.get("visible-to-user") == "false":
            return False
        outer = bounds(ancestor)
        if outer is None or intersection(rect, outer) != rect:
            return False
    return not any(intersection(rect, cover) for cover in overlays)


def controls(scope, viewport, overlays=()):
    result = []
    for node in scope.iter("node"):
        label = text_of(node)
        if (
            label
            and node.get("clickable") == "true"
            and node.get("enabled") == "true"
            and node.get("package") == PACKAGE
            and bounds(node)
            and visible(node, bounds(node))
        ):
            clipped = intersection(bounds(node), viewport)
            regions = list(free_regions(clipped, overlays, 24)) if clipped else []
            regions = [r for r in regions if r[3] - r[1] >= 24]
            if not regions:
                continue
            rect = max(regions, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
            selected = (
                node.get("selected") == "true"
                if node.get("selected") is not None
                else None
            )
            result.append(Control(label, rect, selected))
    return tuple(result)


def spans(scope, viewport, overlays=()):
    result = []
    for node in scope.iter("node"):
        value = text_of(node)
        if (
            value
            and bounds(node)
            and not any(text_of(child) == value for child in node.iterdescendants())
        ):
            result.append(Span(value, bounds(node), visible(node, viewport, overlays)))
    return tuple(result)
