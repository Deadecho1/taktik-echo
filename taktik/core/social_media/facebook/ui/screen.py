"""Pure interpretation of the captured English Facebook shell."""

from dataclasses import replace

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


def _read_window(root, size, xml):
    windows = [n for n in root if n.get("package") == PACKAGE]
    if not windows:
        return Screen("missing_window", size, reason="missing Facebook window")
    if len(windows) != 1:
        return Screen("unsupported", size, reason="ambiguous Facebook window")
    window = windows[0]
    viewport = intersection(bounds(window), (0, 0, *size)) if bounds(window) else None
    if viewport is None:
        return Screen("unsupported", size, reason="invalid window geometry")
    try:
        status_bar = status_bar_bounds(window)
    except ValueError as error:
        return Screen("unsupported", size, reason=str(error))
    if status_bar:
        viewport = (
            viewport[0],
            max(viewport[1], status_bar[3]),
            viewport[2],
            viewport[3],
        )
    content_bounds = [
        bounds(n)
        for n in window.xpath('.//*[@resource-id="android:id/content"]')
        if bounds(n)
    ]
    if content_bounds:
        viewport = (
            viewport[0],
            max(viewport[1], min(r[1] for r in content_bounds)),
            viewport[2],
            viewport[3],
        )
    navigation = [
        bounds(n)
        for n in window.iter("node")
        if n.get("resource-id") == "android:id/navigationBarBackground" and bounds(n)
    ]
    if navigation:
        viewport = (
            viewport[0],
            viewport[1],
            viewport[2],
            min(viewport[3], *(r[1] for r in navigation)),
        )
    content = [n for n in window if bounds(n) and intersection(bounds(n), viewport)]
    follow_sheet = bool(window.xpath('.//*[@text="In your Feed"]')) and all(
        len(
            window.xpath(
                './/*[@content-desc=$label and @class="android.widget.LinearLayout" and @clickable="true"]',
                label=label,
            )
        )
        == 1
        for label in ("Unfollow", "Default", "Favorites")
    )
    if len(content) != 1 or (
        content[0].get("class") != "android.widget.LinearLayout" and not follow_sheet
    ):
        return Screen("unsupported", size, reason="unrecognized same-window overlay")
    if any(
        "dialog" in n.get("class", "").lower() and n.get("visible-to-user") != "false"
        for n in window.iter("node")
    ):
        return Screen("unsupported", size, reason="unrecognized native dialog")
    for node in window.iter("node"):
        if node.get("visible-to-user") == "false":
            continue
        rect = bounds(node)
        toolbar = (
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
        if (
            node.get("class") == "android.widget.FrameLayout"
            and text_of(node) != "Tap to show video controls"
            and not photo_sphere(node)
            and not photo_sphere_heading(node)
            and not toolbar
            and (
                text_of(node)
                or node.get("clickable") == "true"
                or any(c.get("class") == "android.widget.TextView" for c in node)
            )
        ):
            return Screen("unsupported", size, reason="unrecognized nested layer")
        if node.get("resource-id") == "android:id/content" and len(node) != 1:
            return Screen(
                "unsupported", size, reason="unrecognized native content layers"
            )
    overlays = []
    clipboard = None
    clipboard_window = None
    for other in root:
        if other is window:
            continue
        try:
            candidate = receipt(other, size)
        except ValueError as error:
            return Screen("unsupported", size, reason=str(error))
        if candidate:
            if clipboard is not None:
                return Screen(
                    "unsupported", size, reason="duplicate clipboard receipts"
                )
            clipboard = candidate
            clipboard_window = other
        rect = bounds(other)
        if rect is None:
            return Screen("unsupported", size, reason="unknown external window")
        if intersection(rect, viewport):
            overlays.append(rect)
    if clipboard and any(
        bounds(other) is None or intersection(bounds(other), clipboard[1])
        for other in root
        if other is not window and other is not clipboard_window
    ):
        return Screen("unsupported", size, reason="clipboard receipt is obscured")
    all_controls = controls(window, viewport, overlays)
    all_spans = spans(window, viewport, overlays)
    labels = {s.text.strip() for s in all_spans}
    targets = {c.label.strip() for c in all_controls}
    modules = navigation_modules(window, viewport, overlays)
    post_header = detail_header(window, viewport, overlays)
    kind, query, tab, name, profile_url = "unsupported", None, None, None, None
    tabs = [
        n for n in window.iter("node") if n.get("class") == "android.app.ActionBar$Tab"
    ]
    selected = [
        text_of(n).split(",", 1)[0] for n in tabs if n.get("selected") == "true"
    ]
    edits = window.xpath('.//*[@class="android.widget.EditText"]')
    comment_composers = [
        n
        for n in window.xpath('.//*[@class="android.widget.AutoCompleteTextView"]')
        if text_of(n) == "Write a comment…" and visible(n, viewport, overlays)
    ]
    if (
        "Profile Settings" in labels
        and "Your profile link" in labels
        and "Activity log" in labels
    ):
        kind = "own_settings"
        urls = []
        for span in all_spans:
            if span.visible and span.text.startswith("https://"):
                try:
                    urls.append(canonical_profile(span.text))
                except ValueError:
                    pass
        if len(urls) == 1:
            profile_url = urls[0]
    elif (
        follow_sheet
        and "In your Feed" in labels
        and {"Unfollow", "Default", "Favorites"} <= targets
    ):
        kind = "follow_settings"
    elif (
        "Follow Settings" in labels
        and "They will not be notified you unfollowed." in labels
        and {"Close", "Unfollow"} <= targets
        and any(label.startswith("Feed, ") for label in targets)
    ):
        kind = "page_follow_settings"
    elif "Close menu." in labels and "Open profile switcher" in labels:
        kind = "account_menu"
    elif (
        "More profile settings" in targets
        and "Edit profile" in targets
        and selected == ["Profile"]
    ):
        kind = "own_profile"
        switchers = window.xpath(
            './/*[@content-desc="Open profile switcher" and @clickable="true"]'
        )
        if len(switchers) == 1:
            names = [
                text_of(n)
                for n in switchers[0].getparent().iter("node")
                if n.get("class") == "android.widget.Button"
                and n.get("text")
                and n.get("clickable") == "true"
            ]
            if len(names) == 1:
                name = names[0]
    elif (
        "More profile settings" in targets
        and "Back" in targets
        and bool({"Message", "Follow", "Following", "Unfollow"} & targets)
    ):
        kind = "profile"
        name = profile_name(window, viewport, overlays)
    elif any("comment button. Double tap and hold" in value for value in labels) and (
        "Close" in targets or len(comment_composers) == 1
    ):
        kind = "comments"
        composers = [
            bounds(n)
            for n in window.iter("node")
            if n.get("class") == "android.widget.AutoCompleteTextView" and bounds(n)
        ]
        if composers:
            viewport = (
                viewport[0],
                viewport[1],
                viewport[2],
                min(r[1] for r in composers),
            )
    elif (
        "An easier way to share" in labels
        and "Ok, sounds good" in targets
        and any(
            value.startswith("Links you share are unique to you") for value in labels
        )
    ):
        kind = "copy_introduction"
    elif (
        "Close" in targets
        and "Saved, Only me" in targets
        and "Add to a collection" in labels
    ):
        kind = "saved_sheet"
    elif (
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
    ):
        kind = "post_menu"
    elif any(
        "search results, " in text_of(n)
        and n.get("class") == "android.widget.TabWidget"
        for n in window.iter("node")
    ):
        kind = "search_results"
        query = edits[0].get("text") if len(edits) == 1 else None
        categories = [
            n
            for n in window.iter("node")
            if n.get("class") == "android.widget.TabWidget"
            and "search results, " in text_of(n)
        ]
        active = [
            text_of(n).split(" search results,", 1)[0].lower()
            for n in categories
            if n.get("selected") == "true"
        ]
        tab = active[0] if len(active) == 1 else None
        all_controls = tuple(
            Control(c.label.split(" search results,", 1)[0], c.bounds, c.selected)
            if " search results," in c.label
            else c
            for c in all_controls
        )
        viewport = (
            viewport[0],
            max(bounds(n)[3] for n in categories),
            viewport[2],
            viewport[3],
        )
    elif edits:
        kind = "search_entry" if len(edits) == 1 else "unsupported"
        query = edits[0].get("text") if len(edits) == 1 else None
    elif selected == ["Home"]:
        kind = "home"
    elif selected == ["Reels"] and "Reels" in labels:
        kind = "reels"
    elif (
        post_header is not None
        or any(
            c.label == "Close" and c.bounds[1] < viewport[1] + size[0] * 0.25
            for c in all_controls
        )
        and any(
            s.visible
            and s.text.endswith("’s post")
            and not s.text.startswith("More options for ")
            and s.bounds[1] < viewport[1] + size[0] * 0.25
            for s in all_spans
        )
    ):
        kind = "detail"
    elif {"Back", "More"} <= targets and "Photo" in labels:
        kind = "media_viewer"
    elif (
        not tabs
        and not edits
        and (
            modules
            or any(value.startswith("More options for ") for value in targets)
            or (
                any(value.startswith("Comment, ") for value in targets)
                and "Share button. Double tap to share the post." in targets
            )
        )
    ):
        kind = "feed"
    if kind in {"home", "reels"}:
        bottom = min((bounds(n)[1] for n in tabs if bounds(n)), default=viewport[3])
        headers = [
            c.bounds[3]
            for c in all_controls
            if c.label in {"Menu", "Search Facebook", "Navigate to your Reels profile"}
        ]
        viewport = (viewport[0], max([viewport[1], *headers]), viewport[2], bottom)
    regions = tuple(
        bounds(n)
        for n in window.iter("node")
        if n.get("scrollable") == "true"
        and bounds(n)
        and bounds(n)[3] - bounds(n)[1] > size[0] * 0.7
    )
    posts = ()
    if kind in {"home", "feed", "detail"} or (
        kind == "search_results" and tab == "posts"
    ):
        posts = feed_posts(window, viewport, overlays)
    elif kind == "reels":
        posts = reel_posts(window, viewport, overlays)
    elif kind == "search_results" and tab == "reels":
        posts = search_reels(window, viewport, overlays)
    elif kind == "comments":
        posts = comments(window, viewport, overlays)
    prompt = None
    if kind == "reels":
        try:
            prompt = playback_prompt(window, viewport, overlays)
        except ValueError as error:
            return Screen("unsupported", size, reason=str(error))
    if prompt is not None:
        overlays.append(prompt.bounds)
        all_controls = tuple(
            control
            for control in all_controls
            if control == prompt.control
            or not intersection(control.bounds, prompt.bounds)
        )
        all_spans = tuple(
            replace(span, visible=False)
            if intersection(span.bounds, prompt.bounds) and span not in prompt.spans
            else span
            for span in all_spans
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
        query,
        tab,
        profile_url,
        name,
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
        detail_header=post_header if kind == "detail" else None,
    )
