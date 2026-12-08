"""The production build boundary of a platform, shared by its capture and navigation."""

from ._apps import AppInfo
from ._session import InteractionError, Phone

_PLATFORM_ATTRIBUTES = ("display_name", "build", "error_type")


class PinnedBuildGuard:
    """Checks the installed build against the platform's pinned one; one failed check refuses
    every later one.

    A platform subclass names itself (`display_name`), pins its `build` and raises its own
    `error_type`.
    """

    display_name: str
    build: AppInfo
    error_type: type[InteractionError]

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        missing = [name for name in _PLATFORM_ATTRIBUTES if not hasattr(cls, name)]
        if missing:
            raise TypeError(f"{cls.__name__} must set " + " and ".join(missing) + ".")

    def __init__(self, phone: Phone):
        self.phone = phone
        self.refused = False

    def check(self) -> AppInfo:
        if self.refused:
            raise self.error_type(
                f"{self.display_name} version verification was lost; close the session."
            )
        try:
            return self._pinned_build()
        except BaseException:
            # An interrupted or failed read proves nothing about the build either.
            self.refused = True
            raise

    def _pinned_build(self) -> AppInfo:
        info = self.phone.app_info(self.build.package)
        if info != self.build:
            raise self.error_type(
                f"{self.display_name} requires {self.build.version_name} "
                f"({self.build.version_code}); received {info!r}."
            )
        return self.build
