"""Captured Android shade recognition and non-actionable continuity evidence."""

from taktik.core.shared.ui.geometry import bounds

from ..constants import PACKAGE
from ..models import CoveredContext, CoveredSource

SYSTEM_UI = "com.android.systemui"
SHADE_LAYERS = {
    "scrim_behind": "android.view.View",
    "scrim_notifications": "android.view.View",
    "light_reveal_scrim": "android.view.View",
    "scrim_in_front": "android.view.View",
    "notification_panel": "android.widget.FrameLayout",
}


def system_shade(root, size):
    windows = [node for node in root if node.get("package") == SYSTEM_UI]
    if len(windows) != 1 or any(
        node.get("package") not in {SYSTEM_UI, PACKAGE} for node in root
    ):
        return None
    window = windows[0]
    if (
        window.get("class") != "android.widget.FrameLayout"
        or not full_layer(window, size)
        or any(node.get("package") != SYSTEM_UI for node in window.iter("node"))
        or window.xpath('.//*[@resource-id="com.android.systemui:id/clipboard_ui"]')
    ):
        return None
    for name, class_name in SHADE_LAYERS.items():
        layers = [
            node
            for node in window
            if node.get("resource-id") == SYSTEM_UI + ":id/" + name
        ]
        if (
            len(layers) != 1
            or layers[0].get("class") != class_name
            or not full_layer(layers[0], size)
        ):
            return None
    return window


def full_layer(node, size):
    return (
        bounds(node) == (0, 0, *size)
        and node.get("enabled") == "true"
        and node.get("visible-to-user") == "true"
    )


def source_evidence(post):
    return CoveredSource(
        post.content_key,
        post.bounds,
        post.author.bounds if post.author is not None else None,
        tuple(media.bounds for media in post.media),
    )


def context_evidence(screen):
    return CoveredContext(
        screen.kind,
        screen.viewport,
        screen.query,
        screen.search_tab,
        tuple(source_evidence(post) for post in screen.posts),
        screen.empty,
    )
