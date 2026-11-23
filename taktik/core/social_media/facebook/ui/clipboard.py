"""Android's native clipboard receipt, distinct from arbitrary screen text."""

from taktik.core.shared.ui.geometry import bounds

from .nodes import visible

SYSTEM_UI = "com.android.systemui"


def receipt(window, size):
    if window.get("package") != SYSTEM_UI:
        return None
    roots = window.xpath('.//*[@resource-id="com.android.systemui:id/clipboard_ui"]')
    if not roots:
        return None
    if len(roots) != 1 or any(
        n.get("package") != SYSTEM_UI for n in window.iter("node")
    ):
        raise ValueError("Ambiguous clipboard receipt.")
    root = roots[0]
    previews = root.xpath('.//*[@resource-id="com.android.systemui:id/text_preview"]')
    if len(previews) != 1:
        raise ValueError("Missing or ambiguous clipboard preview.")
    preview = previews[0]
    parent = preview.getparent()
    if (
        root.get("content-desc") != "Clipboard"
        or parent.get("resource-id") != SYSTEM_UI + ":id/clipboard_preview"
        or parent.get("clickable") != "true"
        or preview.get("class") != "android.widget.TextView"
        or not preview.get("text")
        or not visible(root, (0, 0, *size))
        or not visible(preview, (0, 0, *size))
    ):
        raise ValueError("Unrecognized or obscured clipboard receipt.")
    return preview.get("text"), bounds(root)
