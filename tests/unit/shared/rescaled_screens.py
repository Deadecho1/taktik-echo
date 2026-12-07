"""A captured screen laid out on another screen size, geometry only.

Every bound is scaled per axis from the captured size to the target size, so a reader or a driver
can be replayed on sizes and aspect ratios that no test phone has. Text, classes, resource IDs,
flags and nesting stay as captured.

A real phone of that size may arrange the screen differently, for example wrap a title onto
another line; a rescaled capture cannot show that.
"""

import re

from lxml import etree

BOUNDS = re.compile(r"\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]")


def rescale(xml, captured, size):
    """The hierarchy `xml`, captured at `captured` (width, height), as laid out at `size`."""
    root = etree.fromstring(xml.encode("utf-8"))
    for node in root.iter("node"):
        match = BOUNDS.fullmatch(node.get("bounds", ""))
        if match:
            node.set("bounds", _scaled_bounds(match, captured, size))
    return etree.tostring(root, encoding="unicode")


def _scaled_bounds(match, captured, size):
    left, top, right, bottom = map(int, match.groups())
    (captured_width, captured_height), (width, height) = captured, size
    left, right = (_scaled(v, captured_width, width) for v in (left, right))
    top, bottom = (_scaled(v, captured_height, height) for v in (top, bottom))
    return f"[{left},{top}][{right},{bottom}]"


def _scaled(value, captured, target):
    # Integer rounding to nearest keeps the transform monotonic, so edges that touch or line up
    # on the captured screen still touch or line up, and a screen edge maps to the new edge.
    return (2 * value * target + captured) // (2 * captured)
