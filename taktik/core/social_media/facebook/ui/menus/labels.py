"""Native menu child-label wrappers retained only as readiness evidence."""

from taktik.core.shared.ui.geometry import bounds, intersection, screen_length, text_of

from ..constants import PACKAGE
from ..lengths import SPREAD_ROUNDING, rect_size
from ..models import MenuLabel
from ..nodes import covering_frames, visible

# The pinned native capture clips the equal-size label wrapper by this much.
WRAPPER_CLIP = 0.0028


def inert_label(node):
    return (
        node.get("class") == "android.view.ViewGroup"
        and node.get("selected") == "false"
        and all(
            node.get(attribute) == "false"
            for attribute in (
                "clickable",
                "long-clickable",
                "scrollable",
                "focusable",
                "checkable",
            )
        )
    )


def menu_labels(window, controls, spans, viewport, overlays):
    if overlays:
        return ()
    clip_limit = screen_length(
        rect_size(viewport), WRAPPER_CLIP, at_least=SPREAD_ROUNDING
    )
    result = []
    for node in window.iter("node"):
        wrapper = node.getparent()
        owner = wrapper.getparent() if wrapper is not None else None
        rect, outer = bounds(node), bounds(wrapper) if wrapper is not None else None
        owner_rect = bounds(owner) if owner is not None else None
        if (
            not text_of(node)
            or len(node)
            or not inert_label(node)
            or wrapper is None
            or not inert_label(wrapper)
            or text_of(wrapper)
            or len(wrapper) != 1
            or owner is None
            or owner_rect is None
            or owner.get("class") != "android.widget.Button"
            or text_of(node) != text_of(owner).strip()
            or rect is None
            or outer is None
            or rect[::2] != outer[::2]
            or rect[3] - rect[1] != outer[3] - outer[1]
            or not 0 <= outer[1] - rect[1] <= clip_limit
            or intersection(rect, owner_rect) != rect
            or not visible(wrapper, viewport)
            or covering_frames(node)
            or any(
                ancestor.get("package") != PACKAGE
                or ancestor.get("enabled") != "true"
                or ancestor.get("visible-to-user") != "true"
                for ancestor in (node, *node.iterancestors())
                if ancestor.tag != "hierarchy"
            )
        ):
            continue
        control_indices = [
            index
            for index, control in enumerate(controls)
            if control.label == text_of(owner) and control.bounds == owner_rect
        ]
        span_indices = [
            index
            for index, span in enumerate(spans)
            if span.text == text_of(node) and span.bounds == rect
        ]
        if len(control_indices) == len(span_indices) == 1:
            result.append(MenuLabel(span_indices[0], control_indices[0], outer))
    return tuple(result)
