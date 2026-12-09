"""Android's permission prompt as captured, its variants, and a phone that shows it over an app.

Capture: Pixel 3a, Android 12 in French, the camera prompt Instagram 410 raises when its story
camera opens. Its "Ne pas autoriser" carries `permission_deny_and_dont_ask_again_button`; the
variants (the first-ask `permission_deny_button`, the Google and Android 9 installer prefixes) are
derived from it, ids only.
"""

from pathlib import Path

from taktik.core.shared.device.ui_dump import iter_widgets, parse_bounds, parse_ui_dump

FIXTURES = Path(__file__).parent / "fixtures"
CAPTURED_PROMPT = (FIXTURES / "android12_fr_permission_camera.xml").read_text(encoding="utf-8")
CAPTURED_OWNER = "com.android.permissioncontroller"
CAPTURED_DENY = "permission_deny_and_dont_ask_again_button"
FIRST_ASK_DENY = "permission_deny_button"


def prompt_variant(*, owner: str = CAPTURED_OWNER, deny: str = CAPTURED_DENY) -> str:
    """The captured prompt with its ids under `owner` and its refusal named `deny`."""
    return CAPTURED_PROMPT.replace(f":id/{CAPTURED_DENY}", f":id/{deny}").replace(
        f"{CAPTURED_OWNER}:id/", f"{owner}:id/"
    )


def resource_id_at(xml: str, x: int, y: int) -> str:
    """The id of the smallest widget under (x, y), the one a finger there presses."""
    hits = []
    for node in iter_widgets(parse_ui_dump(xml)):
        bounds = parse_bounds(node.get("bounds", ""))
        if bounds and bounds[0] <= x < bounds[2] and bounds[1] <= y < bounds[3]:
            area = (bounds[2] - bounds[0]) * (bounds[3] - bounds[1])
            hits.append((area, node.get("resource-id", "")))
    return min(hits)[1] if hits else ""


class PromptOverAppPhone:
    """A uiautomator2 device: `prompt` over `app` until a tap on a refusal closes it.

    `tapped` holds the id under every tap. A prompt that ignores taps (`stuck`) never closes."""

    def __init__(self, prompt: str | None, app: str, *, stuck: bool = False):
        self.prompt = prompt
        self.app = app
        self.stuck = stuck
        self.tapped: list[str] = []

    def dump_hierarchy(self, compressed: bool = False) -> str:
        return self.prompt if self.prompt is not None else self.app

    def click(self, x: int, y: int) -> None:
        tapped = resource_id_at(self.dump_hierarchy(), x, y)
        self.tapped.append(tapped)
        if "permission_deny" in tapped and not self.stuck:
            self.prompt = None
            self.on_prompt_closed()

    def on_prompt_closed(self) -> None:
        """What else changes on the phone once the prompt goes."""
