"""Pure interpretation of the captured English Facebook shell."""

from dataclasses import dataclass, replace

from taktik.core.shared.phone_interaction._fields import TextField, resolve_field
from taktik.core.shared.phone_interaction._session import InteractionError
from taktik.core.shared.ui.geometry import bounds, intersection, text_of
from taktik.core.social_media.facebook.ui.account import canonical_profile
from taktik.core.social_media.facebook.ui.constants import PACKAGE

from .clipboard import receipt
from .detail_header import detail_header
from .inspection import comments, comments_close_present, profile_actions, profile_name
from .media import photo_sphere, photo_sphere_heading
from .menus.labels import menu_labels
from .menus.surface import menu_bounds
from .menus.tail import tail_clipped
from .models import Control, Screen
from .modules import navigation_modules
from .nodes import controls, parse, spans, status_bar_bounds, visible
from .overlays.system_cover import context_evidence, system_shade
from .playback_prompt import playback_prompt
from .posts import feed_posts, reel_posts, search_reels
from .suggestions import card_exclusions


def _query_input_ready(xml, size):
    try:
        field = resolve_field(xml, size, TextField(PACKAGE, "android:id/content"))
    except InteractionError:
        return False
    return field["focused"]


def read_screen(xml, size):
    size = tuple(size)
    root = parse(xml)
    if root is None:
        return Screen("unsupported", size, reason="malformed hierarchy")
    cover = system_shade(root, size)
    if cover is not None:
        # Excluding this proven shade recovers hidden native fields only for refusal.
        # The resulting posts and controls must never become observable or actionable.
        root.remove(cover)
        native = _read_window(root, size, xml)
        if native.kind not in {"missing_window", "unsupported"}:
            evidence = context_evidence(native)
        elif native.kind == "missing_window":
            evidence = None
        else:
            return native
        return Screen(
            "system_cover",
            size,
            overlays=((0, 0, *size),),
            covered_context=evidence,
            reason="native full-screen System UI shade",
        )
    return _read_window(root, size, xml)


class _Refusal(Exception):
    """The window cannot be read, and the message says why."""


@dataclass(frozen=True)
class _Facts:
    window: object
    size: tuple
    viewport: tuple
    overlays: list
    controls: tuple
    spans: tuple
    labels: set
    targets: set
    tabs: list
    selected: list
    edits: list
    comment_composers: list
    follow_sheet: bool
    post_header: object


@dataclass(frozen=True)
class _Reading:
    kind: str
    viewport: tuple
    controls: tuple
    query: object = None
    tab: object = None
    name: object = None
    profile_url: object = None


def _read_window(root, size, xml):
    windows = [n for n in root if n.get("package") == PACKAGE]
    if not windows:
        return Screen("missing_window", size, reason="missing Facebook window")
    if len(windows) != 1:
        return Screen("unsupported", size, reason="ambiguous Facebook window")
    try:
        return _read_native_window(root, windows[0], size, xml)
    except _Refusal as refusal:
        return Screen("unsupported", size, reason=str(refusal))


def _window_viewport(window, size):
    window_bounds = bounds(window)
    viewport = intersection(window_bounds, (0, 0, *size)) if window_bounds else None
    if viewport is None:
        raise _Refusal("invalid window geometry")
    try:
        status_bar = status_bar_bounds(window)
    except ValueError as error:
        raise _Refusal(str(error)) from error
    left, top, right, bottom = viewport
    if status_bar:
        top = max(top, status_bar[3])
    content_tops = [
        bounds(n)[1]
        for n in window.xpath('.//*[@resource-id="android:id/content"]')
        if bounds(n)
    ]
    if content_tops:
        top = max(top, min(content_tops))
    navigation_tops = [
        bounds(n)[1]
        for n in window.iter("node")
        if n.get("resource-id") == "android:id/navigationBarBackground" and bounds(n)
    ]
    if navigation_tops:
        bottom = min(bottom, *navigation_tops)
    return (left, top, right, bottom)


def _follow_sheet(window):
    return bool(window.xpath('.//*[@text="In your Feed"]')) and all(
        len(
            window.xpath(
                './/*[@content-desc=$label and @class="android.widget.LinearLayout" and @clickable="true"]',
                label=label,
            )
        )
        == 1
        for label in ("Unfollow", "Default", "Favorites")
    )


def _is_search_toolbar(node, viewport, size):
    rect = bounds(node)
    return (
        rect is not None
        and rect[1] == viewport[1]
        and rect[3] - rect[1] < size[0] * 0.25
        and len(node) == 1
        and node[0].get("class") == "android.widget.LinearLayout"
        and any(
            text_of(n) in {"Back", "Close"}
            or n.get("class") == "android.widget.EditText"
            for n in node.iter("node")
        )
    )


def _is_nested_layer(node, viewport, size):
    return (
        node.get("class") == "android.widget.FrameLayout"
        and text_of(node) != "Tap to show video controls"
        and not photo_sphere(node)
        and not photo_sphere_heading(node)
        and not _is_search_toolbar(node, viewport, size)
        and (
            text_of(node)
            or node.get("clickable") == "true"
            or any(c.get("class") == "android.widget.TextView" for c in node)
        )
    )


def _layer_refusal(window, viewport, size, follow_sheet):
    content = [n for n in window if bounds(n) and intersection(bounds(n), viewport)]
    if len(content) != 1 or (
        content[0].get("class") != "android.widget.LinearLayout" and not follow_sheet
    ):
        return "unrecognized same-window overlay"
    if any(
        "dialog" in n.get("class", "").lower() and n.get("visible-to-user") != "false"
        for n in window.iter("node")
    ):
        return "unrecognized native dialog"
    for node in window.iter("node"):
        if node.get("visible-to-user") == "false":
            continue
        if _is_nested_layer(node, viewport, size):
            return "unrecognized nested layer"
        if node.get("resource-id") == "android:id/content" and len(node) != 1:
            return "unrecognized native content layers"
    return None


def _read_external_windows(root, window, size, viewport):
    overlays = []
    clipboard = None
    clipboard_window = None
    for other in root:
        if other is window:
            continue
        try:
            candidate = receipt(other, size)
        except ValueError as error:
            raise _Refusal(str(error)) from error
        if candidate:
            if clipboard is not None:
                raise _Refusal("duplicate clipboard receipts")
            clipboard = candidate
            clipboard_window = other
        rect = bounds(other)
        if rect is None:
            raise _Refusal("unknown external window")
        if intersection(rect, viewport):
            overlays.append(rect)
    if clipboard and any(
        bounds(other) is None or intersection(bounds(other), clipboard[1])
        for other in root
        if other is not window and other is not clipboard_window
    ):
        raise _Refusal("clipboard receipt is obscured")
    return overlays, clipboard


def _plain(kind):
    return lambda facts: _Reading(kind, facts.viewport, facts.controls)


def _is_own_settings(facts):
    return (
        "Profile Settings" in facts.labels
        and "Your profile link" in facts.labels
        and "Activity log" in facts.labels
    )


def _read_own_settings(facts):
    urls = []
    for span in facts.spans:
        if span.visible and span.text.startswith("https://"):
            try:
                urls.append(canonical_profile(span.text))
            except ValueError:
                pass
    profile_url = urls[0] if len(urls) == 1 else None
    return _Reading(
        "own_settings", facts.viewport, facts.controls, profile_url=profile_url
    )


def _is_follow_settings(facts):
    return (
        facts.follow_sheet
        and "In your Feed" in facts.labels
        and {"Unfollow", "Default", "Favorites"} <= facts.targets
    )


def _is_page_follow_settings(facts):
    return (
        "Follow Settings" in facts.labels
        and "They will not be notified you unfollowed." in facts.labels
        and {"Close", "Unfollow"} <= facts.targets
        and any(label.startswith("Feed, ") for label in facts.targets)
    )


def _is_account_menu(facts):
    return "Close menu." in facts.labels and "Open profile switcher" in facts.labels


def _is_own_profile(facts):
    return (
        "More profile settings" in facts.targets
        and "Edit profile" in facts.targets
        and facts.selected == ["Profile"]
    )


def _read_own_profile(facts):
    switchers = facts.window.xpath(
        './/*[@content-desc="Open profile switcher" and @clickable="true"]'
    )
    names = []
    if len(switchers) == 1:
        names = [
            text_of(n)
            for n in switchers[0].getparent().iter("node")
            if n.get("class") == "android.widget.Button"
            and n.get("text")
            and n.get("clickable") == "true"
        ]
    name = names[0] if len(names) == 1 else None
    return _Reading("own_profile", facts.viewport, facts.controls, name=name)


def _is_profile(facts):
    return (
        "More profile settings" in facts.targets
        and "Back" in facts.targets
        and bool({"Message", "Follow", "Following", "Unfollow"} & facts.targets)
    )


def _read_profile(facts):
    name = profile_name(facts.window, facts.viewport, facts.overlays)
    return _Reading("profile", facts.viewport, facts.controls, name=name)


def _is_comments(facts):
    return any(
        "comment button. Double tap and hold" in value for value in facts.labels
    ) and ("Close" in facts.targets or len(facts.comment_composers) == 1)


def _read_comments(facts):
    composer_tops = [
        bounds(n)[1]
        for n in facts.window.iter("node")
        if n.get("class") == "android.widget.AutoCompleteTextView" and bounds(n)
    ]
    viewport = facts.viewport
    if composer_tops:
        viewport = (viewport[0], viewport[1], viewport[2], min(composer_tops))
    return _Reading("comments", viewport, facts.controls)


def _is_copy_introduction(facts):
    return (
        "An easier way to share" in facts.labels
        and "Ok, sounds good" in facts.targets
        and any(
            value.startswith("Links you share are unique to you")
            for value in facts.labels
        )
    )


def _is_saved_sheet(facts):
    return (
        "Close" in facts.targets
        and "Saved, Only me" in facts.targets
        and "Add to a collection" in facts.labels
    )


def _is_post_menu(facts):
    targets = facts.targets
    return (
        "Copy link" in targets
        and (
            "Save reel Add this to your saved reels." in targets
            or any(t.startswith("Not interested ") for t in targets)
            or {"Go back", "Why am I seeing this post?", "Manage your Feed"} <= targets
        )
    ) or (
        {"Close", "Interested", "Not interested", "More options"} <= targets
        and (
            bool({"Save post", "Unsave post"} & targets)
            or (
                "Save reel" in targets
                and bool({"Report reel", "Report post"} & targets)
            )
            or {"Save 360 photo", "Report photo"} <= targets
        )
    )


def _search_categories(window):
    return [
        n
        for n in window.iter("node")
        if n.get("class") == "android.widget.TabWidget"
        and "search results, " in text_of(n)
    ]


def _is_search_results(facts):
    return bool(_search_categories(facts.window))


def _read_search_results(facts):
    categories = _search_categories(facts.window)
    active = [
        text_of(n).split(" search results,", 1)[0].lower()
        for n in categories
        if n.get("selected") == "true"
    ]
    controls = tuple(
        Control(c.label.split(" search results,", 1)[0], c.bounds, c.selected)
        if " search results," in c.label
        else c
        for c in facts.controls
    )
    viewport = (
        facts.viewport[0],
        max(bounds(n)[3] for n in categories),
        facts.viewport[2],
        facts.viewport[3],
    )
    return _Reading(
        "search_results",
        viewport,
        controls,
        query=facts.edits[0].get("text") if len(facts.edits) == 1 else None,
        tab=active[0] if len(active) == 1 else None,
    )


def _is_search_entry(facts):
    return bool(facts.edits)


def _read_search_entry(facts):
    if len(facts.edits) != 1:
        return _Reading("unsupported", facts.viewport, facts.controls)
    return _Reading(
        "search_entry",
        facts.viewport,
        facts.controls,
        query=facts.edits[0].get("text"),
    )


def _is_home(facts):
    return facts.selected == ["Home"]


def _is_reels(facts):
    return facts.selected == ["Reels"] and "Reels" in facts.labels


def _is_detail(facts):
    near_top = facts.viewport[1] + facts.size[0] * 0.25
    return (
        facts.post_header is not None
        or any(c.label == "Close" and c.bounds[1] < near_top for c in facts.controls)
        and any(
            s.visible
            and s.text.endswith("’s post")
            and not s.text.startswith("More options for ")
            and s.bounds[1] < near_top
            for s in facts.spans
        )
    )


def _is_media_viewer(facts):
    return {"Back", "More"} <= facts.targets and "Photo" in facts.labels


def _is_feed(facts):
    return (
        not facts.tabs
        and not facts.edits
        and (
            navigation_modules(facts.window, facts.viewport, facts.overlays)
            or any(value.startswith("More options for ") for value in facts.targets)
            or (
                any(value.startswith("Comment, ") for value in facts.targets)
                and "Share button. Double tap to share the post." in facts.targets
            )
        )
    )


# Order matters: the first matching entry names the screen.
_SCREEN_KINDS = (
    (_is_own_settings, _read_own_settings),
    (_is_follow_settings, _plain("follow_settings")),
    (_is_page_follow_settings, _plain("page_follow_settings")),
    (_is_account_menu, _plain("account_menu")),
    (_is_own_profile, _read_own_profile),
    (_is_profile, _read_profile),
    (_is_comments, _read_comments),
    (_is_copy_introduction, _plain("copy_introduction")),
    (_is_saved_sheet, _plain("saved_sheet")),
    (_is_post_menu, _plain("post_menu")),
    (_is_search_results, _read_search_results),
    (_is_search_entry, _read_search_entry),
    (_is_home, _plain("home")),
    (_is_reels, _plain("reels")),
    (_is_detail, _plain("detail")),
    (_is_media_viewer, _plain("media_viewer")),
    (_is_feed, _plain("feed")),
)


def _read_kind(facts):
    for matches, read in _SCREEN_KINDS:
        if matches(facts):
            return read(facts)
    return _Reading("unsupported", facts.viewport, facts.controls)


def _below_headers(window_tabs, controls, viewport):
    bottom = min((bounds(n)[1] for n in window_tabs if bounds(n)), default=viewport[3])
    headers = [
        c.bounds[3]
        for c in controls
        if c.label in {"Menu", "Search Facebook", "Navigate to your Reels profile"}
    ]
    return (viewport[0], max([viewport[1], *headers]), viewport[2], bottom)


def _posts_for(kind, tab, window, viewport, overlays):
    if kind in {"home", "feed", "detail"} or (
        kind == "search_results" and tab == "posts"
    ):
        return feed_posts(window, viewport, overlays)
    if kind == "reels":
        return reel_posts(window, viewport, overlays)
    if kind == "search_results" and tab == "reels":
        return search_reels(window, viewport, overlays)
    if kind == "comments":
        return comments(window, viewport, overlays)
    return ()


def _read_playback_prompt(window, viewport, overlays):
    try:
        return playback_prompt(window, viewport, overlays)
    except ValueError as error:
        raise _Refusal(str(error)) from error


def _under_prompt(prompt, controls, spans, posts):
    controls = tuple(
        control
        for control in controls
        if control == prompt.control or not intersection(control.bounds, prompt.bounds)
    )
    spans = tuple(
        replace(span, visible=False)
        if intersection(span.bounds, prompt.bounds) and span not in prompt.spans
        else span
        for span in spans
    )
    posts = tuple(
        replace(
            post,
            observable=False,
            author=None,
            controls=(),
            media=tuple(replace(media, visible=False) for media in post.media),
            spans=tuple(replace(span, visible=False) for span in post.spans),
        )
        for post in posts
    )
    return controls, spans, posts


def _read_native_window(root, window, size, xml):
    viewport = _window_viewport(window, size)
    follow_sheet = _follow_sheet(window)
    reason = _layer_refusal(window, viewport, size, follow_sheet)
    if reason:
        raise _Refusal(reason)
    overlays, clipboard = _read_external_windows(root, window, size, viewport)
    all_controls = controls(window, viewport, overlays)
    all_spans = spans(window, viewport, overlays)
    facts = _Facts(
        window=window,
        size=size,
        viewport=viewport,
        overlays=overlays,
        controls=all_controls,
        spans=all_spans,
        labels={s.text.strip() for s in all_spans},
        targets={c.label.strip() for c in all_controls},
        tabs=[
            n
            for n in window.iter("node")
            if n.get("class") == "android.app.ActionBar$Tab"
        ],
        selected=[
            text_of(n).split(",", 1)[0]
            for n in window.iter("node")
            if n.get("class") == "android.app.ActionBar$Tab"
            and n.get("selected") == "true"
        ],
        edits=window.xpath('.//*[@class="android.widget.EditText"]'),
        comment_composers=[
            n
            for n in window.xpath('.//*[@class="android.widget.AutoCompleteTextView"]')
            if text_of(n) == "Write a comment…" and visible(n, viewport, overlays)
        ],
        follow_sheet=follow_sheet,
        post_header=detail_header(window, viewport, overlays),
    )
    reading = _read_kind(facts)
    kind, viewport, all_controls = reading.kind, reading.viewport, reading.controls
    if kind in {"home", "reels"}:
        viewport = _below_headers(facts.tabs, all_controls, viewport)
    regions = tuple(
        bounds(n)
        for n in window.iter("node")
        if n.get("scrollable") == "true"
        and bounds(n)
        and bounds(n)[3] - bounds(n)[1] > size[0] * 0.7
    )
    posts = _posts_for(kind, reading.tab, window, viewport, overlays)
    prompt = (
        _read_playback_prompt(window, viewport, overlays) if kind == "reels" else None
    )
    if prompt is not None:
        overlays.append(prompt.bounds)
        all_controls, all_spans, posts = _under_prompt(
            prompt, all_controls, all_spans, posts
        )
    modules = (
        navigation_modules(window, viewport, overlays)
        if kind in {"home", "feed"}
        else ()
    )
    owned_menu_labels = (
        menu_labels(window, all_controls, all_spans, viewport, overlays)
        if kind == "post_menu"
        else ()
    )
    return Screen(
        kind,
        size,
        viewport,
        posts,
        all_controls,
        all_spans,
        tuple(overlays),
        regions,
        reading.query,
        reading.tab,
        reading.profile_url,
        reading.name,
        playback_prompt=prompt,
        reason="unrecognized native layout" if kind == "unsupported" else "",
        clipboard_text=clipboard[0] if clipboard else None,
        clipboard_bounds=clipboard[1] if clipboard else None,
        profile_actions=profile_actions(window, viewport, overlays)
        if kind == "profile"
        else (),
        navigation_modules=modules,
        scroll_exclusions=card_exclusions(window, viewport, modules)
        + tuple(rect for post in posts for rect in post.embedded_exclusions)
        if kind in {"home", "feed"}
        else (),
        menu_labels=owned_menu_labels,
        menu_tail_clipped=tail_clipped(
            window, all_controls, all_spans, owned_menu_labels, viewport, overlays
        )
        if kind == "post_menu"
        else None,
        query_input_ready=kind == "search_entry" and _query_input_ready(xml, size),
        comments_close_present=kind == "comments"
        and comments_close_present(window, viewport, size),
        menu_bounds=menu_bounds(window, viewport) if kind == "post_menu" else None,
        detail_header=facts.post_header if kind == "detail" else None,
    )
