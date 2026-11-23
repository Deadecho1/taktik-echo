"""Fresh native link receipts followed by a verified source return."""

from dataclasses import dataclass

from taktik.core.shared.post_urls import canonicalize
from taktik.core.social_media.facebook.services.browsing.version import FacebookError

from .engagement import open_menu
from .navigation import ATTEMPTS, unsupported


@dataclass(frozen=True)
class SourceReference:
    source_key: str
    url: str
    native_post_id: str | None = None


def copy_link(app):
    with app._operation():
        source, menu = open_menu(app)
        receipts = {"Link copied", "Link copied to clipboard", "Copied to clipboard"}
        if any(span.text in receipts for span in menu.spans):
            raise FacebookError("A stale copy receipt obscures link freshness.")
        targets = [c.label for c in menu.controls if c.label.strip() == "Copy link"]
        if len(targets) != 1:
            raise unsupported("No unique native Copy link entry.")
        app._tap(menu, targets[0])
        # A successful tap or an old clipboard value cannot establish a copy.
        app._wait(
            lambda s: any(span.visible and span.text in receipts for span in s.spans),
            "fresh copy receipt",
        )
        url, native_id = canonicalize("facebook", app.phone.read("clipboard"))
        restored = False
        for _ in range(ATTEMPTS):
            screen = app._snapshot()
            if screen.kind == menu.kind:
                app._back()
                continue
            if screen.kind == app._screen.kind and not any(
                span.text in receipts for span in screen.spans
            ):
                restored = True
                break
            app.phone.wait(0.4, purpose="readiness")
        if not restored:
            raise FacebookError(
                "Clipboard/menu overlays did not clear within the limit."
            )
        current = app.observe()
        if current.content_key != source.content_key:
            raise FacebookError("Copy link returned to a different Facebook source.")
        return SourceReference(source.content_key, url, native_id)
