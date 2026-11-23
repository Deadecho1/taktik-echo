"""Single-attempt state setters with fresh source and native outcome checks."""

from taktik.core.shared.browsing import ActionResult
from taktik.core.social_media.facebook.services.browsing.version import FacebookError

from .navigation import unsupported


def source_control(post, predicate):
    matches = [control for control in post.controls if predicate(control.label)]
    if len(matches) != 1:
        raise unsupported(
            "Facebook action is missing or ambiguous on the selected source."
        )
    return matches[0]


def tap_source(app, control):
    app.guard.check()
    app.phone.tap(control.bounds, exclude=app._screen.overlays).require()
    app.phone.wait(0.3, purpose="readiness")


def set_liked(app, selected=True):
    if not isinstance(selected, bool):
        raise TypeError("Like state must be boolean.")
    with app._operation():
        post = app.observe()
        if post is None or post.context.get("reaction") not in {"none", "like"}:
            raise unsupported("Unknown or non-Like reactions cannot be overwritten.")
        if (post.context["reaction"] == "like") == selected:
            return ActionResult()
        control = source_control(
            post,
            lambda label: (
                label == "Like button. Double tap and hold to react."
                or label.startswith(("Remove Like", "Like reaction"))
            ),
        )
        tap_source(app, control)
        after = app.observe()
        if after.context.get("reaction") != ("like" if selected else "none"):
            raise FacebookError(
                "Facebook Like outcome is unverified; do not repeat it."
            )
        return ActionResult()


def saved_state(post):
    labels = [c.label for c in post.controls]
    if any(label.startswith("Saved,") or label == "Unsave" for label in labels):
        return True
    if any(label.startswith("Save,") or label == "Save" for label in labels):
        return False
    return None


def set_saved(app, selected=True):
    if not isinstance(selected, bool):
        raise TypeError("Save state must be boolean.")
    with app._operation():
        post = app.observe()
        state = saved_state(post) if post else None
        if state is None:
            raise unsupported("No verified native Save state on this layout.")
        if state == selected:
            return ActionResult()
        target = source_control(
            post,
            lambda label: (
                label.startswith(("Save,", "Saved,")) or label in {"Save", "Unsave"}
            ),
        )
        tap_source(app, target)
        after = app.observe()
        if saved_state(after) != selected:
            raise FacebookError(
                "Facebook Save outcome is unverified; do not repeat it."
            )
        return ActionResult()


def set_following(app, selected):
    if not isinstance(selected, bool):
        raise TypeError("Follow state must be boolean.")
    with app._operation():
        post = app.observe()
        if post is None or post.author is None:
            raise unsupported("No verified outer author to follow.")
        name = post.author_display_name
        labels = {c.label for c in post.controls}
        off = {"Follow " + name}
        on = {"Following " + name, "Unfollow " + name}
        if post.kind != "reel":
            # Bare Follow must be in the native author header, not an embedded card.
            off = set()
            on = set()
        state = True if labels & on else False if labels & off else None
        if state is None:
            raise unsupported("No explicit native follow relationship for this author.")
        if state == selected:
            return ActionResult()
        tap_source(
            app, source_control(post, lambda label: label in (off if selected else on))
        )
        after = app.observe()
        expected = on if selected else off
        if not ({c.label for c in after.controls} & expected):
            raise FacebookError(
                "Facebook follow outcome is unverified; do not repeat it."
            )
        return ActionResult()


def open_menu(app):
    source = app.observe()
    if source is None:
        raise unsupported("A Facebook menu requires a selected source.")
    target = source_control(
        source,
        lambda label: label == "More options" or label.startswith("More options for "),
    )
    tap_source(app, target)
    menu = app._wait(lambda screen: screen.kind == "post_menu", "selected post menu")
    return source, menu


def not_interested(app):
    with app._operation():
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
            raise unsupported("The exact native Not interested action is unavailable.")
        app._tap(menu, targets[0])
        receipt = app._wait(
            lambda s: any(
                span.visible
                and span.text
                in {
                    "Reel hidden",
                    "Post hidden",
                    "We'll show you fewer reels like this.",
                    "We'll show you fewer posts like this.",
                }
                for span in s.spans
            ),
            "Not interested receipt",
        )
        app._context(receipt)
        successors = [
            (i, p)
            for i, p in enumerate(receipt.posts)
            if p.observable and p.content_key != source.content_key
        ]
        if len(successors) != 1:
            raise FacebookError(
                "Feedback removed content without a verified successor."
            )
        app._select(receipt, successors[0][0])
        app.observe()
        return ActionResult(advanced=True)
