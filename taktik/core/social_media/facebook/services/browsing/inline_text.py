"""Read captured in-place Home expansion, then verify native collapse."""

from dataclasses import replace

from taktik.core.shared.ui.geometry import intersection
from taktik.core.social_media.facebook.services.browsing.version import FacebookError

from .navigation import motion, unsupported


def expanded_post(screen, source):
    if screen.kind not in {"home", "feed"} or not source.caption:
        return None
    matches = [
        p
        for p in screen.posts
        if p.author is not None
        and p.navigation_key[:2] == source.navigation_key[:2]
        and len(p.navigation_key[2]) == 1
        and p.navigation_key[2] != source.navigation_key[2]
        and p.navigation_key[2][0].startswith(source.caption)
        and not any(c.label in {"more", "See more"} for c in p.controls)
    ]
    return matches[0] if len(matches) == 1 else None


def read_inline(app, source, screen, max_scrolls):
    main = expanded_post(screen, source)
    if app.workflow != "home" or main.bounds[:2] != source.bounds[:2]:
        raise FacebookError("Inline expansion moved away from its source header.")
    screen = replace(screen, kind="home")
    body, scrolls = main.navigation_key[2][0], 0
    reason = "scroll_limit"
    while main.caption_complete is not True:
        if scrolls == max_scrolls:
            break
        top = max(
            [screen.viewport[1]]
            + [
                r[3]
                for r in screen.overlays
                if r[0] <= screen.viewport[0]
                and r[2] >= screen.viewport[2]
                and r[1] <= screen.viewport[1]
            ]
        )
        limit = main.author.bounds[1] - top - 48
        if limit < screen.size[1] * 0.04:
            reason = "unverified_continuation"
            break
        app._gesture(screen, distance_limit=limit)
        after = app._snapshot()
        scrolls += 1
        candidate = expanded_post(after, source)
        if (
            candidate is None
            or candidate.navigation_key[2] != (body,)
            or motion(screen, after) is None
        ):
            raise FacebookError("Inline text traversal lost its source evidence.")
        screen, main = replace(after, kind="home"), candidate

    complete = main.caption_complete is True
    if complete:
        reason = "complete"
    fresh = app._snapshot()
    current = expanded_post(fresh, source)
    if current != main:
        raise FacebookError("Expanded caption changed before native collapse.")
    controls = [c for c in current.controls if c.label == body]
    if len(controls) != 1:
        raise FacebookError("No unique native expanded-caption collapse target.")
    target = controls[0]
    region = current.context.get("caption_collapse_target")
    if region is None:
        raise unsupported("No safe native expanded-caption collapse target.")
    if intersection(region, target.bounds) != region:
        raise FacebookError("No safe native expanded-caption collapse target.")
    exclusions = [*fresh.overlays]
    exclusions.extend(
        c.bounds
        for c in current.controls
        if c != target and intersection(c.bounds, target.bounds)
    )
    app.guard.check()
    app.phone.tap(region, exclude=exclusions).require()
    app.phone.wait(0.3, purpose="readiness")
    restored = app._wait(
        lambda s: (
            s.kind in {"home", "feed"}
            and any(p.content_key == source.content_key for p in s.posts)
        ),
        "original collapsed caption",
    )
    matches = [
        (i, p)
        for i, p in enumerate(restored.posts)
        if p.content_key == source.content_key
        and p.navigation_key[:2] == source.navigation_key[:2]
        and p.observable
        and p.bounds[:2] == main.bounds[:2]
    ]
    if len(matches) != 1:
        raise FacebookError("Inline collapse did not restore the selected occurrence.")
    app._select(replace(restored, kind="home"), matches[0][0])
    return {
        "text": main.caption if complete else "",
        "accessibility_text": body,
        "text_complete": complete,
        "original_text_complete": source.caption_complete,
        "expanded": True,
        "scrolls": scrolls,
        "reading_viewports": 1 if complete else None,
        "text_exceeds_viewport": False if complete else None,
        "stop_reason": reason,
    }
