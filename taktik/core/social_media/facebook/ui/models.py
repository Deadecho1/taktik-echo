"""Separate visible evidence, content identity, and navigation context."""

import hashlib
import json
from dataclasses import dataclass, field

Rect = tuple[int, int, int, int]


@dataclass(frozen=True)
class Control:
    label: str
    bounds: Rect
    selected: bool | None = None


@dataclass(frozen=True)
class Span:
    text: str
    bounds: Rect
    visible: bool


@dataclass(frozen=True)
class PlaybackPrompt:
    bounds: Rect
    control: Control
    spans: tuple[Span, ...]


@dataclass(frozen=True)
class DetailHeader:
    title: str
    bounds: Rect | None
    close: Control | None = None


@dataclass(frozen=True)
class MenuLabel:
    span_index: int
    control_index: int
    wrapper: Rect


@dataclass(frozen=True)
class Media:
    kind: str
    bounds: Rect
    description: str = ""
    visible: bool = False
    index: int | None = None
    total: int | None = None


@dataclass(frozen=True)
class NavigationModule:
    key: tuple
    spans: tuple[Span, ...]
    surfaces: tuple[Control, ...] = ()
    text_anchors: tuple[str, ...] = ()
    owner: tuple[str, tuple[str, ...]] | None = None


@dataclass(frozen=True)
class Post:
    author_display_name: str | None
    caption: str | None
    bounds: Rect
    author: Control | None = None
    controls: tuple[Control, ...] = ()
    media: tuple[Media, ...] = ()
    spans: tuple[Span, ...] = ()
    caption_complete: bool | None = None
    observable: bool = False
    kind: str = "post"
    context: dict = field(default_factory=dict)
    navigation_key: tuple = ()
    navigation_spans: tuple[Span, ...] = ()
    scroll_surface: Control | None = None
    shared_identity: tuple = ()
    embedded_bounds: Rect | None = None
    embedded_exclusions: tuple[Rect, ...] = ()
    shared_scroll_bounds: Rect | None = None

    @property
    def content_key(self):
        value = [
            self.author_display_name,
            self.caption,
            self.kind,
            ("album", self.context["album_count"])
            if self.context.get("album_count")
            else [(m.kind, m.description) for m in self.media],
            self.shared_identity or self.context.get("shared_post"),
        ]
        return hashlib.sha256(
            json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
        ).hexdigest()


@dataclass(frozen=True)
class CoveredSource:
    content_key: str
    bounds: Rect
    author_bounds: Rect | None
    media_bounds: tuple[Rect, ...]


@dataclass(frozen=True)
class CoveredContext:
    """Native continuity beneath a shade; never visibility or input evidence."""

    kind: str
    viewport: Rect | None
    query: str | None
    search_tab: str | None
    sources: tuple[CoveredSource, ...]
    empty: bool


@dataclass(frozen=True)
class Screen:
    kind: str
    size: tuple[int, int]
    viewport: Rect | None = None
    posts: tuple[Post, ...] = ()
    controls: tuple[Control, ...] = ()
    spans: tuple[Span, ...] = ()
    overlays: tuple[Rect, ...] = ()
    scroll_regions: tuple[Rect, ...] = ()
    query: str | None = None
    search_tab: str | None = None
    profile_url: str | None = None
    display_name: str | None = None
    empty: bool = False
    reason: str = ""
    clipboard_text: str | None = None
    clipboard_bounds: Rect | None = None
    profile_actions: tuple[Control, ...] = ()
    navigation_modules: tuple[NavigationModule, ...] = ()
    scroll_exclusions: tuple[Rect, ...] = ()
    menu_labels: tuple[MenuLabel, ...] = ()
    menu_tail_clipped: bool | None = None
    query_input_ready: bool = False
    comments_close_present: bool = False
    menu_bounds: Rect | None = None
    playback_prompt: PlaybackPrompt | None = None
    detail_header: DetailHeader | None = None
    covered_context: CoveredContext | None = None

    def control(self, label):
        if not label:
            return None
        targets = [control for control in self.controls if control.label == label]
        return targets[0] if len(targets) == 1 else None
