"""Explicit bounded visits and captures, always rechecking the source on return."""

import io
import re
from dataclasses import replace

from taktik.core.shared.behavior.gesture_primitives import _minimum_controlled_travel
from taktik.core.shared.behavior.tap import free_tap_zone
from taktik.core.shared.ui.geometry import free_regions, intersection
from taktik.core.social_media.facebook.services.browsing.version import FacebookError

from .engagement import source_control, tap_source
from .inline_text import expanded_post, read_inline
from .navigation import feed_top, motion, unsupported
from .text_reading import CaptionReading


def _return(app, source):
    app._back()
    _verify_return(app, source)


def _verify_return(app, source):
    current = app.observe()
    if current is None or current.content_key != source.content_key:
        raise FacebookError(
            "Facebook inspection did not restore its source occurrence."
        )


def _comments_close_header(screen, bounds):
    return (
        bounds[1] == screen.viewport[1] and bounds[3] - bounds[1] < screen.size[0] * 0.1
    )


def _return_from_comments(app, source, close_expected):
    screen = app._snapshot()
    if screen.kind != "comments":
        raise FacebookError("Facebook comment context changed before return.")
    if close_expected or screen.comments_close_present:
        target = screen.control("Close")
        if target is None or not _comments_close_header(screen, target.bounds):
            raise unsupported("Missing or ambiguous native comments Close.")
        app._tap(screen, "Close")
    else:
        app._back()
    _verify_return(app, source)


def revealed_caption_date(source, expanded):
    before = source.context.get("caption_details")
    after = expanded.context.get("caption_details")
    if (
        not before
        or not after
        or before["publication_date"] is not None
        or after["publication_date"] is None
        or before.get("translation") != after.get("translation")
    ):
        return False
    original, current = before["bounds"], after["bounds"]
    return (
        current[0] == original[0]
        and current[2:] == original[2:]
        and current[1] < original[1]
    )


def read_shared_text(app, source, max_scrolls):
    current, scrolls = source, 0
    stop_reason = "scroll_limit"
    while not current.context["shared_post"]["caption_complete"]:
        if current.context["shared_post"]["caption_truncated"]:
            stop_reason = "expansion_unavailable"
            break
        if scrolls == max_scrolls:
            break
        screen = app._screen
        margin = current.author.bounds[1] - feed_top(screen) - 48
        if margin < _minimum_controlled_travel(screen.size[1]):
            stop_reason = "source_header_limit"
            break
        app._gesture(screen, distance_limit=margin)
        after = app._context(app._snapshot(), reference=screen, scrolling=True)
        matches = [
            (index, post)
            for index, post in enumerate(after.posts)
            if post.navigation_key == source.navigation_key
            and post.content_key == source.content_key
            and post.observable
            and post.author is not None
        ]
        if len(matches) != 1 or motion(screen, after) is None:
            raise FacebookError("Shared text framing lost its outer source evidence.")
        app._select(after, matches[0][0])
        current = app.observe()
        scrolls += 1
    _verify_return(app, source)
    shared = current.context["shared_post"]
    return {
        "source_key": source.content_key,
        "text": shared["caption"],
        "text_complete": shared["caption_complete"],
        "original_text_complete": source.context["shared_post"]["caption_complete"],
        "accessibility_text": shared["accessibility_caption"],
        "author_display_name": shared["author_display_name"],
        "destination_display_name": shared["destination_display_name"],
        "metadata": shared["metadata"],
        "disclosures": list(shared["disclosures"]),
        "view": "visible_source",
        "scrolls": scrolls,
        "stop_reason": "complete" if shared["caption_complete"] else stop_reason,
    }


def read_more(app, *, max_scrolls=4):
    if (
        not isinstance(max_scrolls, int)
        or isinstance(max_scrolls, bool)
        or not 0 <= max_scrolls <= 8
    ):
        raise ValueError("Text inspection requires 0-8 scrolls.")
    with app._operation():
        source = app.observe()
        if source is None:
            raise unsupported("Caption inspection requires a post.")
        if source.caption_complete is True:
            report = {
                "text": source.caption,
                "text_complete": True,
                "original_text_complete": True,
                "reading_viewports": 1,
                "text_exceeds_viewport": False,
            }
            if source.shared_identity:
                report["shared_post"] = read_shared_text(app, source, max_scrolls)
            return report
        if source.shared_identity:
            raise unsupported(
                "Shared-post caption expansion has no captured return layout."
            )
        if source.kind == "reel":
            target = source_control(
                source, lambda label: label == source.context.get("caption_target")
            )
            excluded = source.context.get("caption_exclusions")
            if (
                excluded is None
                or free_tap_zone(target.bounds, (*app._screen.overlays, *excluded))
                is None
            ):
                raise unsupported("The Reel caption has no safe expansion target.")
            tap_source(app, target, exclude=excluded)
            expanded = app._snapshot()
            app._context(expanded)
            matches = [
                (i, p)
                for i, p in enumerate(expanded.posts)
                if p.content_key == source.content_key
            ]
            if len(matches) != 1:
                raise FacebookError("Caption expansion changed the active Reel.")
            after = source_control(matches[0][1], lambda label: label == target.label)
            if after.bounds[3] - after.bounds[1] <= target.bounds[3] - target.bounds[
                1
            ] and not revealed_caption_date(source, matches[0][1]):
                raise FacebookError("Native Reel caption expansion was not verified.")
            app._select(expanded, matches[0][0])
            # Geometry proves expansion, but descriptions alone do not prove all lines rendered.
            return {
                "accessibility_text": source.context.get("accessibility_caption"),
                "text_complete": None,
                "original_text_complete": False,
                "expanded": True,
            }
        if app.workflow == "home" and source.context.get("caption_expansion_blocked"):
            raise unsupported("The Home caption has no safe expansion target.")
        exact = [c for c in source.controls if c.label in {"more", "See more"}]
        target = (
            exact[0]
            if len(exact) == 1
            else source_control(
                source,
                lambda label: (
                    source.caption is not None
                    and label.startswith(source.caption)
                    and label.endswith("… more")
                ),
            )
        )
        if app.workflow == "home" and len(exact) != 1:
            region = source.context.get("caption_expansion_target")
            if region is None or intersection(region, target.bounds) != region:
                raise unsupported("The Home caption has no safe expansion target.")
            target = replace(target, bounds=region)
        tap_source(app, target)
        detail = app._wait(
            lambda s: (
                s.kind == "detail"
                or (app.workflow == "home" and expanded_post(s, source) is not None)
            ),
            "native post text",
        )
        if detail.kind != "detail":
            return read_inline(app, source, detail, max_scrolls)
        if len(detail.posts) == 1:
            candidate = detail.posts[0]
            if (
                len(candidate.navigation_key) == 3
                and candidate.navigation_key[:2] == source.navigation_key[:2]
                and not candidate.navigation_key[2]
                and candidate.context.get("shared_post") is None
            ):
                raise unsupported("Native detail caption is unavailable.")
        candidates = [
            p
            for p in detail.posts
            if p.author_display_name == source.author_display_name
            and source.caption
            and p.navigation_key
            and "\n".join(p.navigation_key[2]).startswith(source.caption)
        ]
        if len(candidates) != 1:
            raise FacebookError("Native detail does not match the selected outer post.")
        main = candidates[0]
        body = main.navigation_key[2]
        reading, scrolls, displacement = CaptionReading(body), 0, 0
        stop_reason = "scroll_limit"
        has_more = any(c.label in {"more", "See more"} for c in main.controls) or any(
            re.search(r"(?:…|\.\.\.)\s*(?:more|See more)$", text) for text in body
        )
        while True:
            reading.observe(detail, main, displacement)
            complete = (
                len(body) == len(set(body))
                and set(body) <= reading.readable
                and not has_more
            )
            if complete:
                stop_reason = "complete"
                break
            if scrolls == max_scrolls:
                break
            app._gesture(detail)
            after = app._snapshot()
            scrolls += 1
            if after.kind != "detail":
                raise FacebookError("Native text inspection lost the detail page.")
            matching = [
                p
                for p in after.posts
                if p.navigation_key
                and p.navigation_key[0] == source.author_display_name
                and p.navigation_key[2] == body
            ]
            movement = motion(detail, after)
            if len(matching) != 1 or movement is None:
                stop_reason = "unverified_continuation"
                break
            displacement += movement
            detail, main = after, matching[0]
        report = {
            "text": "\n".join(text for text in body if text in reading.readable),
            "accessibility_text": "\n".join(body),
            "text_complete": complete,
            "original_text_complete": source.caption_complete,
            "expanded": True,
            "scrolls": scrolls,
            "reading_viewports": reading.viewports if complete else None,
            "text_exceeds_viewport": reading.exceeds_viewport if complete else None,
            "stop_reason": stop_reason,
        }
        _return(app, source)
        return report


def visit_profile(app):
    with app._operation():
        source = app.observe()
        profile = open_profile(app, source)
        report = {
            "author_display_name": profile.display_name,
            "author_profile_url": profile.profile_url,
            "text": [s.text for s in profile.spans if s.visible],
            "complete": False,
        }
        _return(app, source)
        return report


def open_profile(app, source):
    if source is None or source.author is None:
        raise unsupported("No safe author control; story avatars are excluded.")
    current = app.observe()
    if current is None or current.content_key != source.content_key:
        raise FacebookError("The source changed before opening its author profile.")
    if current.author is None:
        raise unsupported("The selected author control is no longer available.")
    excluded = [
        control.bounds
        for control in current.controls
        if (control.label, control.bounds)
        != (current.author.label, current.author.bounds)
        and control.label not in {"Reels tab details", "Tap to show video controls"}
    ]
    if not list(
        free_regions(current.author.bounds, (*app._screen.overlays, *excluded), 24)
    ):
        raise unsupported("The selected author control is covered by other controls.")
    tap_source(app, current.author, exclude=excluded)
    profile = app._wait(lambda s: s.kind == "profile", "author profile")
    if profile.display_name != source.author_display_name:
        raise FacebookError("Native profile header does not match the selected author.")
    return profile


def inspect_media(app, *, index=0, frame_count=1, interval=1.0):
    if (
        not isinstance(index, int)
        or isinstance(index, bool)
        or index < 0
        or not isinstance(frame_count, int)
        or isinstance(frame_count, bool)
        or not 1 <= frame_count <= 8
        or not 0 <= interval <= 30
    ):
        raise ValueError(
            "Media inspection requires an index, 1-8 frames and a 0-30 second interval."
        )
    with app._operation():
        source = app.observe()
        matches = (
            [
                m
                for i, m in enumerate(source.media)
                if (m.index if m.index is not None else i) == index
            ]
            if source is not None
            else []
        )
        if len(matches) != 1:
            raise unsupported("The requested native media index is unavailable.")
        media = matches[0]
        if len(source.media) > 1 and any(
            a.bounds == b.bounds
            for i, a in enumerate(source.media)
            for b in source.media[i + 1 :]
        ):
            raise unsupported("Album media geometry is ambiguous.")
        crop = intersection(media.bounds, app._screen.viewport)
        if not media.visible or crop is None:
            raise unsupported("The media is not visibly capturable.")

        def verify_media():
            current = app.observe()
            if (
                current.media != source.media
                or intersection(media.bounds, app._screen.viewport) != crop
            ):
                raise FacebookError(
                    "Media visibility or geometry changed during capture."
                )

        frames = []
        for number in range(frame_count):
            if number:
                app.phone.wait(interval, purpose="frame")
            verify_media()
            screenshot = app.phone.read("screenshot")
            verify_media()
            if screenshot.size != app._screen.size:
                raise FacebookError("Screenshot dimensions changed during capture.")
            buffer = io.BytesIO()
            screenshot.crop(crop).save(buffer, format="PNG")
            frames.append(buffer.getvalue())
        return {
            "source_key": source.content_key,
            "index": index,
            "frames": frames,
            "crop": crop,
            "partial": crop != media.bounds,
            "total": media.total,
            "view": "visible_source",
        }


def inspect_thread(app, *, max_posts=10, max_scrolls=4):
    if (
        not isinstance(max_posts, int)
        or isinstance(max_posts, bool)
        or not 1 <= max_posts <= 100
        or not isinstance(max_scrolls, int)
        or isinstance(max_scrolls, bool)
        or not 0 <= max_scrolls <= 8
    ):
        raise ValueError("Comment inspection requires 1-100 posts and 0-8 scrolls.")
    with app._operation():
        source = app.observe()
        if source is None:
            raise unsupported("No selected post to inspect.")
        target = source_control(
            source,
            lambda label: (
                label.startswith("Comment, ")
                or (
                    source.kind == "reel"
                    and re.fullmatch(r"[\d.,KMB]+ comments", label)
                )
            ),
        )
        tap_source(app, target)
        screen = app._wait(lambda s: s.kind == "comments", "selected post comments")
        close_expected = screen.comments_close_present
        posts, seen, scrolls = [], set(), 0
        stop_reason = "scroll_limit"
        while True:
            for post in screen.posts:
                if post.content_key not in seen:
                    seen.add(post.content_key)
                    posts.append(
                        {
                            "author_display_name": post.author_display_name,
                            "text": post.caption,
                            "text_complete": post.caption_complete,
                        }
                    )
                if len(posts) == max_posts:
                    stop_reason = "post_limit"
                    break
            if len(posts) == max_posts or scrolls == max_scrolls:
                break
            app._gesture(screen)
            after = app._snapshot()
            scrolls += 1
            if after.kind != "comments":
                raise FacebookError(
                    "Facebook comment context changed during inspection."
                )
            close_expected = close_expected or after.comments_close_present
            if motion(screen, after) is None:
                stop_reason = "no_progress"
                break
            screen = after
        _return_from_comments(app, source, close_expected)
        return {
            "source_key": source.content_key,
            "comments": posts,
            "scrolls": scrolls,
            "complete": False,
            "stop_reason": stop_reason,
            "main_author": source.author_display_name,
        }
