"""Explicit Taktik backend. Raw device access never leaves this package."""

from types import SimpleNamespace

import uiautomator2 as u2

from taktik.core.shared.behavior.tap import (
    free_tap_zone,
    sample_tap_point,
)
from taktik.core.shared.device.app_inspection import (
    WINDOW_DISPLAYS_COMMAND,
    ForegroundApp,
    focused_app,
)
from taktik.core.shared.device.facade import BaseDeviceFacade

from ._session import InteractionError, Result, Status, _ExecutionAborted


def _launch_target(value):
    """A package, or exactly a (package, activity) pair."""
    if isinstance(value, str):
        return (value,)
    package, activity = value
    return package, activity


class TaktikDevice:
    def __init__(self, device, serial, selector_platforms=()):
        self._raw, self.serial = device, serial
        self.selector_platforms = tuple(selector_platforms)
        self._keyboard = None
        self._transport_instance = None
        self._facade_instance = None

    @classmethod
    def connect(cls, serial, *, selector_platforms):
        selector_platforms = tuple(selector_platforms)
        from ._keyboard import Keyboard

        Keyboard.require_installed(serial)

        from taktik.core.shared.device.manager import DeviceManager

        manager = DeviceManager(serial)
        try:
            connected = manager.connect(selector_platforms=selector_platforms)
        except Exception as error:
            raise InteractionError(
                f"Could not connect to the configured Android device: {error}"
            ) from error
        if not connected:
            raise InteractionError(
                "Could not connect to the configured Android device."
            )
        return cls(manager.device, serial, selector_platforms)

    def bind(self, phone):
        from ._gestures import Gestures

        self.phone = phone
        self._gestures = Gestures(self)

    def _call(self, method, *args, **kwargs):
        self.phone._check()
        function = getattr(self._raw, method, None)
        if not callable(function):
            raise NotImplementedError(f"Device does not support {method}.")
        try:
            value = function(*args, **kwargs)
            if value is False:
                raise RuntimeError("Device rejected the operation.")
            return value
        except Exception as error:
            raise InteractionError(
                f"{method} execution is uncertain: {error}",
                result=Result(Status.UNCERTAIN, detail=f"{method}: {error}"),
            ) from error

    def read(self, what):
        if what == "size":
            return self._call("window_size")
        if what == "hierarchy":
            return self._call("dump_hierarchy")
        if what == "screen_reader_hierarchy":
            from ._accessibility import read_hierarchy

            return read_hierarchy(self)
        if what == "screenshot":
            if isinstance(self._raw, u2.Device):
                from ._screenshots import screenshot

                return screenshot(self._raw, self.phone)
            return self._call("screenshot")
        if what == "app":
            return self._foreground_app()
        if what == "clipboard":
            try:
                return self._raw.clipboard or ""
            except Exception as error:
                raise NotImplementedError(
                    "Android clipboard read is unavailable."
                ) from error
        raise NotImplementedError(f"Unknown phone read: {what}")

    def _foreground_app(self):
        return focused_app(self._window_displays()) or self._library_app()

    def _library_app(self):
        answer = self._call("app_current")
        try:
            return ForegroundApp(answer["package"], answer["activity"])
        except (KeyError, TypeError) as error:
            raise InteractionError(
                f"The library named no foreground app: {answer!r}"
            ) from error

    def _window_displays(self):
        try:
            return self.shell(WINDOW_DISPLAYS_COMMAND)
        except InteractionError:
            # A refused or failed dump leaves the library read to answer; an ended
            # session still surfaces, because that read raises again.
            return ""

    def command(self, name, value):
        if name == "home":
            return self._press_home()
        if name == "back":
            return self._facade().press_back()
        if name == "enter":
            return self._call("press", name)
        if name == "launch":
            return self._call("app_start", *_launch_target(value))
        if name == "stop":
            return self._call("app_stop", value)
        if name == "open_url":
            package, url = value
            return self.shell(
                [
                    "am",
                    "start",
                    "-W",
                    "-a",
                    "android.intent.action.VIEW",
                    "-d",
                    url,
                    package,
                ]
            )
        raise NotImplementedError(f"Unknown Android command: {name}")

    def _press_home(self):
        try:
            self._facade().press_home()
        except _ExecutionAborted:
            # uiautomator rejects a Home press that changes no window, which is
            # what happens when the launcher is already in front.
            if not self._home_app_in_front():
                raise

    def _home_app_in_front(self):
        home_activity = self.shell(
            [
                "cmd",
                "package",
                "resolve-activity",
                "--brief",
                "-a",
                "android.intent.action.MAIN",
                "-c",
                "android.intent.category.HOME",
            ]
        )
        home_package = home_activity.strip().splitlines()[-1].split("/")[0]
        return self.read("app").package == home_package

    def app_info(self, package):
        from ._apps import app_info

        return app_info(self, package)

    def shell(self, args):
        reply = self._call("shell", args, timeout=10)
        if reply.exit_code != 0:
            raise InteractionError("Android command failed: " + reply.output.strip())
        return reply.output

    def zone(self, bounds, exclude=()):
        w, h = self.read("size")
        l, t, r, b = bounds
        clipped = (max(0, int(l)), max(0, int(t)), min(w, int(r)), min(h, int(b)))
        if clipped[0] >= clipped[2] or clipped[1] >= clipped[3]:
            raise InteractionError("Target has no usable on-screen area.")
        zone = free_tap_zone(clipped, exclude)
        if zone is None:
            raise InteractionError("Excluded controls leave no usable touch region.")
        return zone

    def beat(self, gesture):
        return self.phone._behavior.plan_directional_gesture(
            context="phone_" + gesture, gesture=gesture
        )

    def tap(self, target, exclude, kind):
        zone = self.zone(target, exclude)
        self.beat(kind)
        if kind in {"tap", "immediate"}:
            if kind == "tap" and not callable(getattr(self._raw, "long_click", None)):
                raise NotImplementedError(
                    "Variable-contact taps require long_click support."
                )
            point = self._facade().human_tap(
                zone, rng=self.phone._rng, quick=kind == "immediate"
            )
        elif kind == "long_press":
            point = sample_tap_point(zone, rng=self.phone._rng)
            self._facade().long_click(*point)
        elif kind == "double_tap":
            point = self._facade().human_double_tap(zone, rng=self.phone._rng)
        else:
            raise NotImplementedError("Unknown tap intent: " + kind)
        if point is None:
            raise InteractionError("Taktik could not execute the requested tap.")
        self.phone._emit(kind + "_geometry", point=point, bounds=zone)
        return point

    def _transport(self):
        if self._transport_instance is not None:
            return self._transport_instance
        backend = self

        class Transport:
            def get_screen_size(self):
                return backend.read("size")

            def __getattr__(self, name):
                if name not in {
                    "long_click",
                    "click",
                    "double_click",
                    "press",
                    "swipe",
                    "swipe_points",
                    "window_size",
                }:
                    raise AttributeError(name)

                def invoke(*args, **kwargs):
                    try:
                        return backend._call(name, *args, **kwargs)
                    except InteractionError as error:
                        raise _ExecutionAborted(error) from error
                    except NotImplementedError as error:
                        raise _ExecutionAborted(
                            InteractionError.unsupported(str(error))
                        ) from error

                return invoke

        self._transport_instance = Transport()
        return self._transport_instance

    def _facade(self):
        if self._facade_instance is None:
            self._facade_instance = BaseDeviceFacade(self._transport())
        return self._facade_instance

    def gesture(self, intent, direction, region, distance, exclude):
        region = self.zone(region)
        if distance is None:
            distance = (
                (region[2] - region[0]) * 0.65
                if intent == "horizontal"
                else (region[3] - region[1]) * (0.6 if intent == "page" else 0.4)
            )
        return self._gestures.perform(
            intent, direction, self.zone(region, exclude), distance
        )

    def drag(self, start, end, region):
        return self._gestures.drag(start, end, self.zone(region))

    def keyboard(self):
        from ._keyboard import Keyboard

        if self._keyboard is None:
            self._keyboard = Keyboard(self)
        return self._keyboard

    def select_keyboard(self):
        self.keyboard().prepare()

    def enter_text(self, field, text, submit, **options):
        return self.keyboard().enter(field, text, submit, **options)

    def field(self, resource_id):
        from ._fields import TextField, resolve_field

        self.phone._check()
        if isinstance(resource_id, TextField):
            if self.read("app").package != resource_id.package:
                raise InteractionError("The text field app is not foreground.")
            size = self.read("size")
            info = resolve_field(self.read("hierarchy"), size, resource_id)
            if self.read("app").package != resource_id.package:
                raise InteractionError(
                    "The foreground app changed while reading the field."
                )
            return info
        if not isinstance(resource_id, str) or not resource_id:
            raise InteractionError("Text entry requires a resource ID or TextField.")
        query = self._raw(resourceId=resource_id)
        if query.count != 1:
            raise InteractionError("The text field is missing or ambiguous.")
        return query.info

    def close(self):
        if self._keyboard:
            self._keyboard.restore()

    def gesture_host(self):
        from loguru import logger

        from taktik.core.shared.behavior.gesture_primitives import GestureMixin

        host = GestureMixin()
        host.device = SimpleNamespace(_device=self._transport())
        host.screen_width, host.screen_height = self.read("size")
        host.logger = logger
        host._interaction_rng = self.phone._rng
        host._interaction_clock = self.phone._clock
        host._interaction_sleep = lambda seconds: self.phone.wait(
            seconds, purpose="pacing"
        )
        return host
