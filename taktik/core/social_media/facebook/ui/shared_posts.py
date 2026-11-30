"""Separate the captured inset share from its outer post and action owner."""

import re
from dataclasses import dataclass

from taktik.core.shared.ui.geometry import bounds, text_of

from .models import Span
from .nodes import native, visible


@dataclass(frozen=True)
class SharedPost:
    scope: object
    author: str
    destination: str
    metadata: str
    caption_nodes: tuple
    viewport: tuple
    overlays: tuple

    @property
    def identity(self):
        return self.author, self.destination, self.metadata

    @property
    def body(self):
        return tuple(text_of(node) for node in self.caption_nodes)

    @property
    def context(self):
        readable = tuple(
            node
            for node in self.caption_nodes
            if visible(node, self.viewport, self.overlays)
            and self.viewport[1] < bounds(node)[1]
            and bounds(node)[3] < self.viewport[3]
        )
        truncated = any(
            re.search(r"(?:…|\.\.\.)\s*(?:more|See more)$", text) for text in self.body
        ) or any(
            text_of(node) in {"more", "See more"} for node in self.scope.iter("node")
        )
        return {
            "author_display_name": self.author,
            "author_profile_url": None,
            "destination_display_name": self.destination,
            "destination_url": None,
            "native_post_id": None,
            "post_url": None,
            "metadata": self.metadata,
            "metadata_complete": all(
                visible(node, self.viewport, self.overlays)
                and bounds(node)[3] < self.viewport[3]
                for node in self.scope[0]
                if text_of(node) == self.metadata
            ),
            "audience": self.metadata.split("Shared with: ", 1)[1],
            "disclosures": ["AI content"]
            if self.metadata.startswith("AI content•")
            else [],
            "accessibility_caption": "\n".join(self.body) or None,
            "caption": "\n".join(text_of(node) for node in readable) or None,
            "caption_complete": bool(self.caption_nodes)
            and len(readable) == len(self.caption_nodes)
            and not truncated
            and bounds(self.scope)[3] < self.viewport[3],
        }


def attribution(header):
    """The native profile control disambiguates author from destination."""
    pictures = [
        node
        for node in header
        if node.get("class") == "android.widget.ImageView"
        and text_of(node).endswith(" profile picture")
    ]
    rows = [
        node
        for node in header
        if len(node) == 2
        and all(child.get("class") == "android.widget.Button" for child in node)
    ]
    metadata = [node for node in header if "Shared with: " in text_of(node)]
    if len(pictures) != 1 or len(rows) != 1 or len(metadata) != 1:
        raise ValueError("ambiguous shared-post attribution")
    picture, row, meta = pictures[0], rows[0], metadata[0]
    author, destination = row
    if (
        header.get("class") != "android.view.ViewGroup"
        or header.get("clickable") != "true"
        or text_of(header)
        or row.get("class") != "android.view.ViewGroup"
        or row.get("clickable") != "false"
        or meta.get("class") != "android.view.ViewGroup"
        or meta.get("clickable") != "false"
        or not all(
            native(node) for node in (header, picture, row, author, destination, meta)
        )
        or any(
            node.get("clickable") != "true" for node in (picture, author, destination)
        )
        or text_of(picture) != text_of(author) + " profile picture"
        or not text_of(author)
        or not text_of(destination)
        or bounds(picture)[2] > bounds(author)[0]
        or bounds(author)[2] >= bounds(destination)[0]
        or bounds(author)[1::2] != bounds(destination)[1::2]
        or bounds(meta)[1] < bounds(row)[3]
        or bounds(meta)[0] != bounds(author)[0]
    ):
        raise ValueError("unverified shared-post attribution geometry")
    return author, destination, meta


def shared_layout(card, header, viewport, overlays):
    candidates = [
        node
        for node in card.iter("node")
        if node is not header
        and header not in node.iterancestors()
        and (
            any(text_of(child).endswith(" profile picture") for child in node)
            or (
                any("Shared with: " in text_of(child) for child in node)
                and any(
                    grandchild.get("class") == "android.widget.Button"
                    for child in node
                    for grandchild in child
                )
            )
        )
    ]
    if not candidates:
        return None
    if len(candidates) != 1:
        raise ValueError("ambiguous nested shared owners")
    inner_header = candidates[0]
    inset = inner_header.getparent()
    wrapper = inset.getparent()
    if (
        wrapper.getparent() is not card
        or len(wrapper) != 1
        or inset[0] is not inner_header
        or len(inner_header) != 3
        or any(
            node.get("class") != "android.view.ViewGroup"
            or node.get("clickable") != "false"
            or not native(node)
            for node in (card, wrapper, inset)
        )
        or not bounds(card)[0] < bounds(inset)[0] < bounds(inset)[2] < bounds(card)[2]
        or bounds(wrapper)[1] != bounds(inset)[1]
        or bounds(inset)[1] != bounds(inner_header)[1]
        or bounds(wrapper)[1] < bounds(header)[3]
    ):
        raise ValueError("unverified nested shared ownership")
    outer_author, _, _ = attribution(header)
    author, destination, metadata = attribution(inner_header)
    options = [node for node in header if text_of(node).startswith("More options for ")]
    if (
        len(options) != 1
        or text_of(options[0])
        not in {
            f"More options for {text_of(outer_author)}’s post",
            f"More options for {text_of(outer_author)}'s post",
        }
        or not native(options[0])
    ):
        raise ValueError("unverified outer shared-post owner")
    body = tuple(
        node
        for part in list(inset)[1:]
        for node in part.iter("node")
        if node.get("class") == "android.view.ViewGroup"
        and node.get("clickable") == "true"
        and node.get("text") == node.get("content-desc")
        and text_of(node)
        and not any(text_of(child) == text_of(node) for child in node.iterdescendants())
    )
    if any(not native(node) for node in body):
        raise ValueError("unverified embedded shared text")
    return SharedPost(
        inset,
        text_of(author),
        text_of(destination),
        text_of(metadata),
        body,
        viewport,
        tuple(overlays),
    )


def shared_evidence(shared):
    return tuple(
        Span(
            text_of(node), bounds(node), visible(node, shared.viewport, shared.overlays)
        )
        for node in shared.scope[0].iter("node")
        if node.get("class") == "android.widget.Button" and native(node)
    )


def compatible_shared(previous, current, *, scrolling=False):
    before, after = (
        previous.context.get("shared_post"),
        current.context.get("shared_post"),
    )
    if before is None or after is None:
        return before is after
    old, new = before.get("accessibility_caption"), after.get("accessibility_caption")
    return old == new or (scrolling and old is None and new is not None)
