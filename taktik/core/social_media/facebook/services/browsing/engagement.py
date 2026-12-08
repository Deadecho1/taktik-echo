"""Single-attempt state setters with fresh source and native outcome checks."""

from contextlib import contextmanager
from dataclasses import replace

from taktik.core.shared.browsing import ActionResult
from taktik.core.shared.phone_interaction._session import (
    InteractionError,
    Result,
    Status,
)
from taktik.core.shared.ui.geometry import free_regions, intersection
from taktik.core.social_media.facebook.services.browsing.version import FacebookError
from taktik.core.social_media.facebook.ui.lengths import tap_region_minimum
from taktik.core.social_media.facebook.ui.menus.tail import (
    tail_at_edge,
    translated_tail,
)
from taktik.core.social_media.facebook.ui.posts import LIKE_OFF, LIKE_ON

from .navigation import ATTEMPTS


@contextmanager
def mutation(app):
    app.guard.check()
    try:
        yield
        app.guard.check()
    except Exception as error:
        if (
            isinstance(error, InteractionError)
            and error.result.status == Status.UNCERTAIN
        ):
            raise
        message = "Facebook social outcome is unverified; do not repeat it. " + str(
            error
        )
        raise FacebookError(
            message, result=Result(Status.UNCERTAIN, detail=message)
        ) from error


def source_control(post, predicate):
    matches = [control for control in post.controls if predicate(control.label)]
    if len(matches) != 1:
        raise FacebookError.unsupported(
            "Facebook action is missing or ambiguous on the selected source."
        )
    return matches[0]


def _is_like(label):
    return label in LIKE_OFF or label == LIKE_ON


def _is_menu(label):
    return label == "More options" or label.startswith("More options for ")


def available_actions(post):
    """Engagements whose native entry control is observed on the source.

    Save, follow and feedback state stays unknown until its menu or profile is
    opened, so an offered action can still be a verified no-op or refuse.
    """
    labels = [control.label for control in post.controls]
    actions = []
    if post.context.get("reaction") == "none" and sum(map(_is_like, labels)) == 1:
        actions.append("like")
    if sum(map(_is_menu, labels)) == 1:
        actions += ["save", "not_interested"]
    if post.author is not None:
        actions += ["follow", "unfollow"]
    return actions


def tap_source(app, control, *, exclude=()):
    app.guard.check()
    app.phone.tap(control.bounds, exclude=(*app._screen.overlays, *exclude)).require()
    app.phone.wait(0.3, purpose="readiness")


def set_liked(app, selected=True):
    if not isinstance(selected, bool):
        raise TypeError("Like state must be boolean.")
    with app._operation():
        post = app.observe()
        if post is None or post.context.get("reaction") not in {"none", "like"}:
            raise FacebookError.unsupported(
                "Unknown or non-Like reactions cannot be overwritten."
            )
        if (post.context["reaction"] == "like") == selected:
            return ActionResult()
        control = source_control(post, _is_like)
        with mutation(app):
            tap_source(app, control)
            after = app.observe()
            if after.context.get("reaction") != ("like" if selected else "none"):
                raise FacebookError("Facebook Like state was not verified.")
        return ActionResult()


SAVE = "Save reel Add this to your saved reels."
UNSAVE = "Unsave reel Remove this from your saved reels."


def menu_save_state(menu):
    states = {SAVE: False, UNSAVE: True, "Save post": False, "Unsave post": True}
    matches = [c for c in menu.controls if c.label.strip() in states]
    if len(matches) != 1:
        raise FacebookError.unsupported(
            "No unambiguous native Save state in the source menu."
        )
    return states[matches[0].label.strip()], matches[0]


def return_from_menu(app, source):
    app._back()
    app._wait(app._matches_context, "source after menu dismissal")
    current = app.observe()
    if current is None or current.content_key != source.content_key:
        raise FacebookError("The native menu did not return to its source.")


def get_saved(app):
    with app._operation():
        source, menu = open_menu(app)
        state, _ = menu_save_state(menu)
        return_from_menu(app, source)
        return state


def set_saved(app, selected=True):
    if not isinstance(selected, bool):
        raise TypeError("Save state must be boolean.")
    with app._operation():
        source, menu = open_menu(app)
        state, target = menu_save_state(menu)
        if state == selected:
            return_from_menu(app, source)
            return ActionResult()
        refreshed_menu(app, menu)
        with mutation(app):
            app._tap(menu, target.label)
            result = app._wait(
                lambda s: s.kind == "saved_sheet" or app._matches_context(s),
                "Save action return or collection sheet",
            )
            if result.kind == "saved_sheet":
                app._back()
                app._wait(app._matches_context, "source after saving")
            app.observe()
            _, after = open_menu(app)
            if menu_save_state(after)[0] != selected:
                raise FacebookError("Facebook Save state was not verified.")
            return_from_menu(app, source)
        return ActionResult()


def set_following(app, selected):
    from .inspection import _return, open_profile

    if not isinstance(selected, bool):
        raise TypeError("Follow state must be boolean.")
    with app._operation():
        source = app.observe()
        profile = open_profile(app, source)
        state, profile = settled_relationship(app, source, initial=profile)
        if state == selected:
            _return(app, source)
            return ActionResult()
        current = app._snapshot()
        if (
            current.kind != "profile"
            or current.display_name != source.author_display_name
            or profile_following(current) != state
        ):
            raise FacebookError("The author relationship changed before the action.")
        target = "Follow"
        if not selected:
            app._tap(current, "Following")
            current = app._wait(
                lambda s: s.kind in {"follow_settings", "page_follow_settings"},
                "native follow settings",
            )
            current = settled_follow_settings(app, current)
            if (
                current.kind == "follow_settings"
                and current.control("Unfollow").selected is not False
            ):
                raise FacebookError.unsupported(
                    "Unfollow is already selected or its state is unknown."
                )
            target = "Unfollow"
        with mutation(app):
            app._tap(current, target)
            if not selected and current.kind == "follow_settings":
                app._wait(
                    lambda s: (
                        s.kind == "follow_settings"
                        and s.control("Unfollow").selected is True
                    ),
                    "selected Unfollow relationship",
                )
                leave_unfollow_settings(app, source)
            after = app._wait(
                lambda s: (
                    (
                        s.kind == "profile"
                        and s.display_name == source.author_display_name
                    )
                    or (not selected and app._matches_context(s))
                ),
                "same author after follow change",
            )
            if after.kind != "profile":
                app.observe()
                after = open_profile(app, source)
            settled_relationship(app, source, initial=after, expected=selected)
            _return(app, source)
            verify_returned_relationship(app, source, selected)
        return ActionResult()


def leave_unfollow_settings(app, source):
    try:
        app._back()
    except InteractionError as error:
        if error.result.status != Status.UNCERTAIN:
            raise
        screen = app._snapshot()
        if (
            screen.kind != "profile"
            or screen.display_name != source.author_display_name
        ):
            raise
        settled_relationship(app, source, initial=screen, expected=False)


def settled_follow_settings(app, initial):
    screen = initial
    previous, consecutive = None, 0
    for attempt in range(ATTEMPTS):
        target = screen.control("Unfollow")
        if screen.kind != initial.kind or target is None:
            raise FacebookError("The native follow settings changed before Unfollow.")
        state = (screen.controls, screen.overlays, screen.viewport)
        consecutive = consecutive + 1 if state == previous else 1
        if consecutive >= 3:
            return screen
        previous = state
        if attempt + 1 < ATTEMPTS:
            app.phone.wait(0.3, purpose="readiness")
            screen = app._snapshot()
    raise FacebookError("The native Unfollow target did not settle.")


def profile_following(profile):
    off = [c for c in profile.profile_actions if c.label == "Follow"]
    on = [c for c in profile.profile_actions if c.label == "Following"]
    if len(off) + len(on) != 1:
        raise FacebookError.unsupported(
            "No explicit, unambiguous native follow relationship."
        )
    return bool(on)


def settled_relationship(app, source, *, initial, expected=None):
    previous, consecutive = None, 0
    screen = initial
    for attempt in range(ATTEMPTS):
        if (
            screen.kind != "profile"
            or screen.display_name != source.author_display_name
        ):
            raise FacebookError(
                "The selected profile changed during relationship verification."
            )
        state = profile_following(screen)
        consecutive = consecutive + 1 if state == previous else 1
        if consecutive >= 3 and (expected is None or state == expected):
            return state, screen
        previous = state
        if attempt + 1 < ATTEMPTS:
            app.phone.wait(0.5, purpose="readiness")
            screen = app._snapshot()
    raise FacebookError(
        "The native author relationship did not settle to the expected state."
    )


def verify_returned_relationship(app, source, expected):
    from .inspection import _return, open_profile

    for _ in range(ATTEMPTS):
        profile = open_profile(app, source)
        state, _ = settled_relationship(app, source, initial=profile)
        _return(app, source)
        if state == expected:
            return
    raise FacebookError("Reopened profiles did not confirm the changed relationship.")


def get_following(app):
    from .inspection import _return, open_profile

    with app._operation():
        source = app.observe()
        state, _ = settled_relationship(app, source, initial=open_profile(app, source))
        _return(app, source)
        return state


def feedback_receipt(screen):
    return any(
        span.visible
        and span.text
        in {
            "Reel hidden",
            "Post hidden",
            "We'll show you fewer reels like this.",
            "We'll show you fewer posts like this.",
        }
        for span in screen.spans
    )


def refreshed_menu(app, menu):
    current = app._snapshot()
    if current.overlays:
        current = settled_menu(app, current, reference=menu)
    if not same_menu_layout(menu, current) or current.controls != menu.controls:
        raise FacebookError("The selected post menu changed before the action.")
    return current


def same_menu_layout(before, after):
    if (
        before.kind != "post_menu"
        or after.kind != "post_menu"
        or before.size != after.size
        or before.viewport != after.viewport
        or before.overlays != after.overlays
        or before.menu_tail_clipped != after.menu_tail_clipped
        or before.clipboard_text is not None
        or after.clipboard_text is not None
        or [(c.label, c.selected) for c in before.controls]
        != [(c.label, c.selected) for c in after.controls]
        or [(s.text, s.visible) for s in before.spans]
        != [(s.text, s.visible) for s in after.spans]
    ):
        return False
    offsets = {
        tuple(new - old for old, new in zip(left.bounds, right.bounds))
        for left, right in zip(
            (*before.controls, *before.spans), (*after.controls, *after.spans)
        )
    }
    if not all(
        left == right == 0 and top == bottom for left, top, right, bottom in offsets
    ):
        return False
    return len(offsets) == 1 or menu_rows_translate(before, after)


def menu_rows_translate(before, after):
    for screen in (before, after):
        if any(
            left.bounds[3] > right.bounds[1]
            for left, right in zip(screen.controls, screen.controls[1:])
        ):
            return False
    for left, right in zip(before.spans, after.spans):
        owners = [
            (old, new)
            for old, new in zip(before.controls, after.controls)
            if intersection(old.bounds, left.bounds) == left.bounds
        ]
        if len(owners) != 1:
            return False
        old, new = owners[0]
        if (
            intersection(new.bounds, right.bounds) != right.bounds
            or right.bounds[1] - left.bounds[1] != new.bounds[1] - old.bounds[1]
        ):
            return False
    return bool(before.controls)


def same_obscured_menu(before, after):
    controls = []
    minimum = tap_region_minimum(after.size)
    for control in before.controls:
        regions = [
            region
            for region in free_regions(control.bounds, after.overlays, minimum)
            if region[3] - region[1] >= minimum
        ]
        if regions:
            rect = max(regions, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
            controls.append(replace(control, bounds=rect))
    spans = tuple(
        replace(
            span,
            visible=span.visible
            and not any(intersection(span.bounds, cover) for cover in after.overlays),
        )
        for span in before.spans
    )
    return tuple(controls) == after.controls and spans == after.spans


def menu_labels_pending(menu):
    return tail_at_edge(menu) or any(not span.visible for span in menu.spans)


def same_settling_menu(before, after):
    if tail_at_edge(before):
        pair = translated_tail(before, after)
        return pair is not None and same_menu_layout(*pair)
    if not menu_labels_pending(before):
        return same_menu_layout(before, after)
    pending = {index for index, span in enumerate(before.spans) if not span.visible}
    normalized = []
    owners = []
    for menu in (before, after):
        labels = {label.span_index: label for label in menu.menu_labels}
        if not pending <= labels.keys() or any(
            not span.visible and index not in pending
            for index, span in enumerate(menu.spans)
        ):
            return False
        owners.append({index: labels[index].control_index for index in pending})
        # These virtual spans compare wrapper geometry only; visibility stays native.
        spans = tuple(
            replace(span, bounds=labels[index].wrapper, visible=True)
            if index in pending
            else span
            for index, span in enumerate(menu.spans)
        )
        normalized.append(replace(menu, spans=spans))
    return owners[0] == owners[1] and same_menu_layout(*normalized)


def settled_menu(app, menu, *, reference=None):
    previous = reference or menu
    disjoint_initial_cover = (
        reference is None
        and bool(menu.overlays)
        and menu.menu_bounds is not None
        and not menu_labels_pending(menu)
        and not any(intersection(menu.menu_bounds, cover) for cover in menu.overlays)
    )
    if disjoint_initial_cover:
        # Native sheet bounds prove the initial cover hides no menu evidence.
        previous = replace(menu, overlays=())
    if previous.overlays or previous.clipboard_text is not None:
        raise FacebookError("An uncovered post menu is required before waiting.")
    stable = 0
    for attempt in range(ATTEMPTS):
        if (
            menu.kind != "post_menu"
            or menu.size != previous.size
            or menu.viewport != previous.viewport
            or menu.clipboard_text is not None
            or (disjoint_initial_cover and menu.menu_bounds != previous.menu_bounds)
        ):
            raise FacebookError("The selected post menu changed before the action.")
        if menu.overlays:
            # Occlusion hides controls; keep the last uncovered menu as evidence.
            if menu_labels_pending(previous) or not same_obscured_menu(previous, menu):
                raise FacebookError("The selected post menu changed under an overlay.")
            stable = 0
        else:
            if not same_settling_menu(previous, menu):
                raise FacebookError("The selected post menu changed before the action.")
            if menu_labels_pending(menu):
                stable = 0
            else:
                stable = stable + 1 if menu.controls == previous.controls else 1
            if stable == 3:
                return menu
            previous = menu
        if attempt + 1 < ATTEMPTS:
            app.phone.wait(0.3, purpose="readiness")
            app.guard.check()
            menu = app._snapshot()
    raise FacebookError("The selected post menu did not settle.")


def open_menu(app):
    source = app.observe()
    if source is None:
        raise FacebookError.unsupported("A Facebook menu requires a selected source.")
    target = source_control(source, _is_menu)
    tap_source(app, target)
    menu = app._wait(lambda screen: screen.kind == "post_menu", "selected post menu")
    return source, settled_menu(app, menu)


def not_interested(app):
    with app._operation():
        app.observe()
        if feedback_receipt(app._screen):
            raise FacebookError("A prior feedback receipt prevents a fresh action.")
        source, menu = open_menu(app)
        targets = [
            c.label
            for c in menu.controls
            if c.label
            in {
                "Not interested",
                "Not interested Less of your reels will be like this.",
            }
        ]
        if len(targets) != 1:
            raise FacebookError.unsupported(
                "The exact native Not interested action is unavailable."
            )
        if feedback_receipt(menu) or feedback_receipt(refreshed_menu(app, menu)):
            raise FacebookError("A prior feedback receipt prevents a fresh action.")
        with mutation(app):
            app._tap(menu, targets[0])
            receipt = app._wait(feedback_receipt, "Not interested receipt")
            receipt = app._context(receipt)
            if any(
                p.content_key == source.content_key or not p.observable
                for p in receipt.posts
            ) or (
                source.author is not None
                and any(span.text == source.author.label for span in receipt.spans)
            ):
                raise FacebookError("Feedback did not remove the selected source.")
            successors = [(i, p) for i, p in enumerate(receipt.posts) if p.observable]
            if len(successors) != 1:
                raise FacebookError("Feedback has no unambiguous verified successor.")
            app._select(receipt, successors[0][0])
            app.observe()
            app._feedback = (source, successors[0][1].content_key)
        return ActionResult(advanced=True)


def undo_feedback(app):
    with app._operation():
        current = app.observe()
        pending = app._feedback
        if pending is None or current is None or current.content_key != pending[1]:
            raise FacebookError.unsupported(
                "No retained feedback action on the selected successor."
            )
        if not feedback_receipt(app._screen) or app._screen.control("Undo") is None:
            raise FacebookError.unsupported(
                "The native feedback Undo receipt is no longer available."
            )
        source = pending[0]
        app._feedback = None
        with mutation(app):
            app._tap(app._screen, "Undo")
            restored = app._wait(
                lambda s: (
                    not feedback_receipt(s)
                    and any(
                        p.observable and p.content_key == source.content_key
                        for p in s.posts
                    )
                ),
                "restored feedback source",
            )
            restored = app._context(restored)
            matches = [
                (i, p)
                for i, p in enumerate(restored.posts)
                if p.observable and p.content_key == source.content_key
            ]
            if len(matches) != 1:
                raise FacebookError("Feedback Undo restored an ambiguous source.")
            app._select(restored, matches[0][0])
            app.observe()
        return ActionResult()
