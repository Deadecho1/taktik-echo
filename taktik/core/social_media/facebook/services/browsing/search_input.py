"""Complete a native Search prefix only after one verified refocus."""

from taktik.core.shared.phone_interaction._fields import TextField
from taktik.core.shared.phone_interaction._session import Status
from taktik.core.social_media.facebook.services.browsing.version import (
    PACKAGE,
    FacebookError,
)


def enter_query(browser, query):
    field = TextField(PACKAGE, "android:id/content")

    def submit():
        browser.guard.check()
        screen = browser._snapshot()
        if (
            screen.kind != "search_entry"
            or screen.query != query
            or not screen.query_input_ready
        ):
            raise FacebookError("Native Search changed before submission.")
        browser.guard.check()
        return browser.phone.command("enter")

    browser.guard.check()
    result = browser.phone.enter_text(field, query, submit=submit, typos=False)
    if result.status == Status.SUCCESS:
        return
    if result.status != Status.FAILED or result.detail != (
        "Text focus changed; nothing submitted."
    ):
        result.require()
    browser.guard.check()
    screen = browser._snapshot()
    prefix = screen.query
    if (
        screen.kind != "search_entry"
        or not prefix
        or not query.startswith(prefix)
        or screen.control("Clear text") is None
    ):
        result.require()
    browser.guard.check()
    browser.phone.enter_text(
        field, query, submit=submit, expected_prefix=prefix, typos=False
    ).require()
