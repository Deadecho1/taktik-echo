"""A pinned-build guard drives only its platform's pinned build, and a refusal lasts."""

import pytest

from taktik.core.shared.phone_interaction import (
    AppInfo,
    InteractionCancelled,
    InteractionError,
)
from taktik.core.shared.phone_interaction.pinned_build import PinnedBuildGuard

PINNED = AppInfo("com.example.app", True, "1.2.3", 123)


class ExampleError(InteractionError):
    pass


class ExampleGuard(PinnedBuildGuard):
    display_name = "Example"
    build = PINNED
    error_type = ExampleError


class FakePhone:
    def __init__(self, installed=PINNED):
        self.installed = installed
        self.packages = []

    def app_info(self, package):
        self.packages.append(package)
        if isinstance(self.installed, BaseException):
            raise self.installed
        return self.installed


def test_the_pinned_build_is_returned_from_the_pinned_package():
    phone = FakePhone()
    guard = ExampleGuard(phone)
    assert guard.check() == PINNED
    assert phone.packages == [PINNED.package]
    assert not guard.refused


@pytest.mark.parametrize(
    "installed",
    [
        AppInfo(PINNED.package, True, "1.2.4", 123),
        AppInfo(PINNED.package, True, "1.2.3", 124),
        AppInfo(PINNED.package, False),
    ],
)
def test_another_build_is_refused_with_the_platform_error_and_the_required_build(
    installed,
):
    guard = ExampleGuard(FakePhone(installed))
    with pytest.raises(ExampleError) as caught:
        guard.check()
    assert str(caught.value) == (
        f"Example requires 1.2.3 (123); received {installed!r}."
    )
    assert guard.refused


@pytest.mark.parametrize(
    "failure", [InteractionCancelled("fixture"), KeyboardInterrupt()]
)
def test_a_failed_read_refuses_every_later_check(failure):
    phone = FakePhone(failure)
    guard = ExampleGuard(phone)
    with pytest.raises(type(failure)):
        guard.check()
    phone.installed = PINNED
    for _ in range(2):
        with pytest.raises(
            ExampleError,
            match=r"^Example version verification was lost; close the session\.$",
        ):
            guard.check()
    assert phone.packages == [PINNED.package]


@pytest.mark.parametrize("missing", ["display_name", "build", "error_type"])
def test_a_platform_guard_must_name_its_platform_build_and_error(missing):
    attributes = {
        "display_name": "Example",
        "build": PINNED,
        "error_type": ExampleError,
    }
    del attributes[missing]
    with pytest.raises(TypeError, match=missing):
        type("IncompleteGuard", (PinnedBuildGuard,), attributes)
