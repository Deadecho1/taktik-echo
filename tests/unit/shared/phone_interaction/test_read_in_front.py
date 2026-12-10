"""`read_in_front` proves an app stayed in front for a whole screen read."""

import pytest

from taktik.core.shared.phone_interaction import (
    ForegroundApp,
    InteractionError,
    NotInFront,
    Phone,
    read_in_front,
)

PACKAGE = "example.app"
SIZE = (1080, 2400)
# Opaque: the helper passes the dump through without parsing it.
HIERARCHY = "hierarchy dump"


class Backend:
    """Answers each foreground read from `apps` in turn and records every read."""

    def __init__(self, *apps):
        self.apps = list(apps)
        self.reads = []

    def bind(self, phone):
        pass

    def command(self, name, value):
        pass

    def close(self):
        pass

    def foreground_app(self):
        self.reads.append("app")
        return ForegroundApp(self.apps.pop(0), ".MainActivity")

    def read(self, what):
        self.reads.append(what)
        return {"hierarchy": HIERARCHY, "size": SIZE}[what]


def test_the_hierarchy_and_size_are_read_between_two_foreground_reads():
    backend = Backend(PACKAGE, PACKAGE)

    assert read_in_front(Phone(backend), PACKAGE) == (HIERARCHY, SIZE)
    assert backend.reads == ["app", "hierarchy", "size", "app"]


def test_an_app_that_is_not_in_front_is_refused_before_any_screen_read():
    backend = Backend("other.app")

    with pytest.raises(NotInFront, match=f"{PACKAGE} is not in front") as raised:
        read_in_front(Phone(backend), PACKAGE)

    assert not raised.value.left
    assert backend.reads == ["app"]


def test_an_app_that_leaves_during_the_read_is_refused():
    backend = Backend(PACKAGE, "other.app")

    with pytest.raises(NotInFront, match="left the front") as raised:
        read_in_front(Phone(backend), PACKAGE)

    assert raised.value.left
    assert isinstance(raised.value, InteractionError)


def test_a_custom_read_runs_between_the_two_foreground_reads():
    backend = Backend(PACKAGE, PACKAGE)
    phone = Phone(backend)

    assert read_in_front(phone, PACKAGE, lambda: phone.read("size")) == SIZE
    assert backend.reads == ["app", "size", "app"]


def test_the_backend_alone_is_a_reader_too():
    backend = Backend(PACKAGE, PACKAGE)
    Phone(backend)

    assert read_in_front(backend, PACKAGE) == (HIERARCHY, SIZE)


def test_the_foreground_read_is_a_reported_phone_step():
    events = []
    phone = Phone(Backend(PACKAGE))
    phone.configure(diagnostic=events.append)

    assert phone.foreground_app().package == PACKAGE
    assert [(e["action"], str(e["status"])) for e in events] == [
        ("read_app", "success")
    ]


def test_a_closed_session_refuses_the_foreground_read():
    phone = Phone(Backend(PACKAGE))
    phone.close().require()

    with pytest.raises(InteractionError, match="closed"):
        phone.foreground_app()
