"""Screen and device reads typed by kind, shared by the Phone and the device behind it."""

from typing import TYPE_CHECKING, Literal, overload

if TYPE_CHECKING:
    from PIL import Image


class ReadsByKind:
    """`read` typed per kind, over the untyped `_read` a subclass implements."""

    @overload
    def read(self, what: Literal["size"]) -> tuple[int, int]: ...
    @overload
    def read(
        self, what: Literal["hierarchy", "screen_reader_hierarchy", "clipboard"]
    ) -> str: ...
    @overload
    def read(self, what: Literal["screenshot"]) -> "Image.Image": ...
    def read(self, what: str) -> object:
        """Read screenshot, hierarchy, screen_reader_hierarchy, size or clipboard."""
        return self._read(what)

    def _read(self, what: str) -> object:
        raise NotImplementedError(f"Unknown phone read: {what}")
