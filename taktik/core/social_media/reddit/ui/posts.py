"""The items of the Home feed: posts, read from their one merged description, and the items that
browsing passes by default."""

import hashlib
import re
from dataclasses import dataclass
from typing import NamedTuple

from taktik.core.shared.ui.geometry import required_bounds
from taktik.core.social_media.reddit.ui.labels import DESCRIBED_MEDIA, POST_DESCRIPTION

POST = "post_unit"
PROMOTED = "promoted_post_unit"
APP_POST = "post_dev_platform_custom_post"
COMMUNITIES = "communities_grid"
BODY = "post_preview_text"
FOOTER = "post_footer"
MEDIA_NODES = {"post_image_gallery": "album", "post_self_image": "image"}

# The description holds at most this many UTF-16 units of the body, so a body of exactly this
# length was cut by the feed.
BODY_PREVIEW_UNITS = 300
SEPARATOR = ", "


@dataclass(frozen=True)
class Post:
    key: str
    community: str
    title: str
    body: str
    caption_type: str
    split_ambiguous: bool
    media_type: str
    score: int
    score_label: str
    age: str
    comment_count: int
    repost_count: int
    translation_available: bool

    @property
    def content_known(self):
        """Whether enough of the post is drawn to tell its body and its media."""
        return "unknown" not in (self.caption_type, self.media_type)


class Split(NamedTuple):
    title: str
    body: str
    caption_type: str
    ambiguous: bool


@dataclass(frozen=True)
class FeedItem:
    """One item of the feed: `post`, `promoted`, `app_post`, `communities` or `unknown`.

    A post also holds `description_top`, the top of its merged description, and `header_top`, the
    top of the node drawn after it.
    """

    kind: str
    bounds: tuple
    post: Post | None = None
    description_top: int | None = None
    header_top: int | None = None

    @property
    def key(self):
        return self.post.key if self.post else None

    def starts_within(self, top, bottom):
        """Whether the post's header is drawn between `top` and `bottom`.

        A post cut by the top edge keeps its description, but its next node then starts at the
        description's own top.
        """
        if self.header_top is None or self.description_top is None:
            return False
        return top <= self.description_top < self.header_top < bottom

    def starts_above(self, top, bottom):
        """Whether the post starts above `top` with its header hidden: the feed is past its start."""
        return self.bounds[1] < top and not self.starts_within(top, bottom)


def read_item(node):
    """The feed item a child of the feed column holds, or None for a spacer without content."""
    ids = resource_ids(node)
    kind = passed_kind(ids)
    if kind is None:
        unit = next(n for n in node.iter("node") if n.get("resource-id") == POST)
        post = read_post(unit, required_bounds(node))
        if post is not None:
            return post
        kind = "unknown"
    if kind == "unknown" and not has_content(node):
        return None
    return FeedItem(kind, required_bounds(node))


def passed_kind(ids):
    """The kind of an item that browsing passes, or None for a post to read."""
    if PROMOTED in ids:
        return "promoted"
    if COMMUNITIES in ids:
        return "communities"
    if APP_POST in ids:
        return "app_post"
    return None if POST in ids else "unknown"


def has_content(node):
    return any(
        n.get("text") or n.get("content-desc") or n.get("resource-id")
        for n in node.iter("node")
    )


def resource_ids(node):
    return {n.get("resource-id") for n in node.iter("node")}


def read_post(unit, rect):
    children = list(unit.iterchildren("node"))
    described = next((c for c in children if c.get("content-desc")), None)
    if described is None:
        return None
    match = POST_DESCRIPTION.fullmatch(described.get("content-desc"))
    if match is None:
        return None
    following = children[children.index(described) + 1 :]
    header_top = required_bounds(following[0])[1] if following else None
    ids = resource_ids(unit)
    post = post_of(match, ids, body_evidence(following, ids))
    return FeedItem("post", rect, post, required_bounds(described)[1], header_top)


def body_evidence(following, ids):
    """`shown` when the body preview is drawn, `absent` when the node drawn below the header and
    the title is something else, `unseen` when nothing below the title is drawn yet."""
    if BODY in ids:
        return "shown"
    # The nodes after the description are the header, the title, then the body or what follows.
    return "absent" if len(following) > 2 else "unseen"


def post_of(match, ids, evidence):
    text = match["text"]
    split = split_title(text, evidence)
    return Post(
        key=content_key(match["community"], text),
        community=match["community"],
        title=split.title,
        body=split.body,
        caption_type=split.caption_type,
        split_ambiguous=split.ambiguous,
        media_type=media_type(match["media"], ids),
        score=int(match["score"]),
        score_label=match["score_label"],
        age=match["age"],
        comment_count=int(match["comments"]),
        repost_count=int(match["reposts"] or 0),
        translation_available=bool(match["translated"]),
    )


def content_key(community, text):
    """The same post keeps its key while its counts and its age change."""
    digest = hashlib.sha256(f"{community}\n{text}".encode()).hexdigest()
    return digest[:32]


def media_type(described, ids):
    if described:
        return DESCRIBED_MEDIA[described]
    for node, kind in MEDIA_NODES.items():
        if node in ids:
            return kind
    # Media sits above the footer, so without the footer the media may still be off screen.
    return "text" if FOOTER in ids else "unknown"


def split_title(text, evidence):
    """The title and the body of `text`, for the body `evidence` that `body_evidence` gives.

    An unseen body leaves the whole text as the title: the body, if any, is in it.
    """
    if evidence != "shown":
        return Split(text, "", "full" if evidence == "absent" else "unknown", False)
    cut = cut_body(text)
    if cut is not None:
        return Split(*cut, "truncated", False)
    separators = [m.start() for m in re.finditer(SEPARATOR, text)]
    before_capital = [i for i in separators if text[i + len(SEPARATOR) :][:1].isupper()]
    for candidates in (before_capital, separators):
        if len(candidates) == 1:
            return Split(*split_at(text, candidates[0]), "full", False)
    if not separators:
        return Split(text, "", "full", True)
    return Split(*split_at(text, separators[0]), "full", True)


def cut_body(text):
    """(title, body) when the text ends with a body of exactly the preview length."""
    units = text.encode("utf-16-le")
    width = 2 * BODY_PREVIEW_UNITS
    if len(units) <= width:
        return None
    try:
        head, body = (
            units[:-width].decode("utf-16-le"),
            units[-width:].decode("utf-16-le"),
        )
    except UnicodeDecodeError:
        return None
    if not head.endswith(SEPARATOR):
        return None
    return head.removesuffix(SEPARATOR), body


def split_at(text, index):
    return text[:index], text[index + len(SEPARATOR) :]
