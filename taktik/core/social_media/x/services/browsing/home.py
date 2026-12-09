"""Return X to the expanded Home timeline from any recognized screen."""

from .navigation import RESTORE_ATTEMPTS, XError


def reach_home(app, screen):
    for _ in range(RESTORE_ATTEMPTS):
        if _at_expanded_home(screen):
            return screen
        screen = _step_toward_home(app, screen)
    if _at_expanded_home(screen):
        return screen
    raise XError("Cannot reach X Home within the navigation limit.")


def _at_expanded_home(screen):
    return screen.kind == "home" and any(
        target.label == "Show navigation drawer" and target.visibility.unobscured
        for target in screen.controls
    )


def _step_toward_home(app, screen):
    has_home_tab = any(target.label == "Home" for target in screen.controls)
    if screen.kind == "home":
        return _expand_home(app, screen)
    if screen.kind == "drawer":
        return _dismiss_drawer(app, screen)
    if screen.kind in {"post_options", "share"}:
        return _dismiss_sheet(app, screen)
    if screen.kind == "search_results" and screen.collapsed:
        return _expand_search_header(app, screen)
    if screen.kind == "search_results" and not has_home_tab:
        return _leave_search(app, screen)
    if screen.kind in {"profile", "detail", "media"} and not has_home_tab:
        return _leave_inspection(app, screen)
    if screen.kind in {"profile", "detail", "explore", "search_results"}:
        return _tap_home(app, screen)
    if screen.kind == "search_input":
        return _leave_search_input(app)
    raise XError(f"Cannot recover an unrecognized X screen: {screen.reason}.")


def _expand_home(app, screen):
    app._gesture(screen, "down")
    return app._wait_for(lambda s: s.kind == "home", "Home expansion")


def _tap_home(app, screen):
    app._tap(screen, "Home")
    return app._wait_for(lambda s: s.kind == "home", "Home navigation")


def _dismiss_drawer(app, screen):
    app._verify_account(screen)
    app._close_drawer(screen)
    return app._wait_for(
        lambda s: s.kind not in {"drawer", "unsupported"}, "drawer dismissal"
    )


def _dismiss_sheet(app, screen):
    app._tap(screen, "Close sheet")
    return app._wait_for(
        lambda s: s.kind not in {"post_options", "share", "unsupported"},
        "X sheet dismissal",
    )


def _expand_search_header(app, screen):
    app._gesture(screen, "down")
    return app._wait_for(
        lambda s: s.kind == "search_results", "search header expansion"
    )


def _leave_search(app, screen):
    app._tap(screen, "Back")
    return app._wait_for(lambda s: s.kind != "unsupported", "return from X search")


def _leave_inspection(app, screen):
    app._inspection_back(screen)
    return app._wait_for(lambda s: s.kind != "unsupported", "return from X inspection")


def _leave_search_input(app):
    app.phone.command("back").require()
    app.phone.wait(0.3, purpose="readiness")
    return app._snapshot()
