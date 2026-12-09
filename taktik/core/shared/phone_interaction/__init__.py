"""The workspace's phone interface. Platform code supplies targets, never devices.

Import from this package: its `_`-prefixed modules are private to it.
"""

from taktik.core.shared.device.app_inspection import ForegroundApp

from ._apps import AppInfo
from ._fields import TextField, resolve_field
from ._session import (
    ExecutionAborted,
    InteractionCancelled,
    InteractionError,
    Phone,
    Result,
    SessionExpired,
    Status,
)

__all__ = [
    "AppInfo",
    "ExecutionAborted",
    "ForegroundApp",
    "InteractionCancelled",
    "InteractionError",
    "Phone",
    "Result",
    "SessionExpired",
    "Status",
    "TextField",
    "resolve_field",
]
