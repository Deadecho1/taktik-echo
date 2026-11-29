"""One native playback confirmation with unchanged-source settlement."""

from .version import FacebookError


def resume_reel(app, screen):
    from .navigation import ATTEMPTS

    prompt = screen.playback_prompt
    if prompt is None:
        return screen
    if screen.kind != "reels" or len(screen.posts) != 1:
        raise FacebookError("Ambiguous Reel behind playback confirmation.")
    source = screen.posts[0]
    original_size, original_viewport = screen.size, screen.viewport

    def verify(current):
        if (
            current.kind != "reels"
            or current.size != original_size
            or current.viewport != original_viewport
            or len(current.posts) != 1
            or current.posts[0].content_key != source.content_key
            or current.posts[0].bounds != source.bounds
            or current.clipboard_text is not None
            or current.overlays
            != ((prompt.bounds,) if current.playback_prompt is not None else ())
            or (
                current.playback_prompt is not None
                and current.playback_prompt != prompt
            )
        ):
            raise FacebookError("The Reel changed during playback confirmation.")

    def refresh():
        app.guard.check()
        current = app._snapshot()
        verify(current)
        return current

    verify(screen)
    settled = 1
    for _ in range(ATTEMPTS - 1):
        app.phone.wait(0.3, purpose="readiness")
        current = refresh()
        if current.playback_prompt is None:
            raise FacebookError("Playback confirmation disappeared before input.")
        settled = settled + 1 if current == screen else 1
        screen = current
        if settled == 3:
            break
    else:
        raise FacebookError("Playback confirmation did not settle before input.")
    if refresh() != screen:
        raise FacebookError("Playback confirmation changed before input.")
    exclusions = tuple(
        control.bounds for control in screen.controls if control != prompt.control
    )
    app.guard.check()
    app.phone.tap(prompt.control.bounds, exclude=exclusions).require()
    previous, settled = None, 0
    for _ in range(ATTEMPTS):
        app.phone.wait(0.3, purpose="readiness")
        current = refresh()
        ready = current.playback_prompt is None and current.posts[0].observable
        settled = settled + 1 if ready and current == previous else int(ready)
        if settled == 3:
            if refresh() != current:
                raise FacebookError("The Reel changed after playback confirmation.")
            return current
        previous = current
    raise FacebookError("Playback confirmation did not clear after one tap.")
