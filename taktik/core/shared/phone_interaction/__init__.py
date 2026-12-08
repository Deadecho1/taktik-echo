"""The workspace's phone interface. Platform code supplies targets, never devices."""

from taktik.core.shared.device.app_inspection import ForegroundApp

from ._apps import AppInfo
from ._fields import TextField
from ._session import (
    InteractionCancelled,
    InteractionError,
    Phone,
    Result,
    SessionExpired,
    Status,
)

__all__ = [
    "AppInfo",
    "ForegroundApp",
    "InteractionCancelled",
    "InteractionError",
    "Phone",
    "Result",
    "SessionExpired",
    "Status",
    "TextField",
]
