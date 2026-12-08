"""Check bridge registry consistency between Bot and Front.

This is intentionally read-only. The launcher and the build scripts read
`bridges.manifest.json`; this check refuses a hand-written list coming back
in launcher.py and compares the manifest with the Front's `PLATFORM_BRIDGES`
when the app checkout is found (`app_checkout.py`).
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys

from app_checkout import APP, CORE, not_checked, read_app_file

MANIFEST_PATH = CORE / "bridges" / "bridges.manifest.json"
LAUNCHER_PATH = CORE / "bridges" / "launcher.py"
FRONT_PATHS_PATH = APP / "electron" / "utils" / "paths.ts"

if str(CORE) not in sys.path:
    sys.path.insert(0, str(CORE))


def load_manifest() -> dict[str, str]:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8-sig"))
    flattened: dict[str, str] = {}
    for bridges in data.values():
        flattened.update(bridges)
    return flattened


def launcher_hardcodes_its_list() -> bool:
    """True if launcher.py writes the bridge table by hand instead of reading the manifest."""
    tree = ast.parse(LAUNCHER_PATH.read_text(encoding="utf-8-sig"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, ast.Dict):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == "BRIDGE_MODULES" for t in targets):
                return bool(node.value.keys)
    return False


def load_launcher_modules() -> dict[str, str]:
    """The table the launcher actually routes with, as it loads it at start."""
    from bridges import launcher

    return dict(launcher.load_bridge_modules())


def load_front_bridges() -> set[str] | None:
    text = read_app_file(FRONT_PATHS_PATH)
    if text is None:
        return None
    match = re.search(r"export const PLATFORM_BRIDGES = \{(?P<body>.*?)\} as const", text, re.S)
    if not match:
        raise RuntimeError("PLATFORM_BRIDGES not found in paths.ts")
    return set(re.findall(r"'([^']+_bridge|selector_test_bridge|workflow_test_bridge|action_test_bridge|tiktok_action_test_bridge)'", match.group("body")))


def front_differences(manifest_names: set[str], front: set[str]) -> list[str]:
    differences = []
    if manifest_names - front:
        differences.append(f"Missing in front paths.ts: {sorted(manifest_names - front)}")
    if front - manifest_names:
        differences.append(f"Extra in front paths.ts: {sorted(front - manifest_names)}")
    return differences


def main() -> int:
    manifest = load_manifest()
    launcher = load_launcher_modules()
    front = load_front_bridges()

    errors: list[str] = []

    if launcher_hardcodes_its_list():
        errors.append("launcher.py hardcodes BRIDGE_MODULES: it must read bridges.manifest.json")

    if manifest != launcher:
        missing_in_launcher = sorted(set(manifest) - set(launcher))
        extra_in_launcher = sorted(set(launcher) - set(manifest))
        mismatched_modules = sorted(
            name for name in set(manifest) & set(launcher)
            if manifest[name] != launcher[name]
        )
        if missing_in_launcher:
            errors.append(f"Missing in launcher.py: {missing_in_launcher}")
        if extra_in_launcher:
            errors.append(f"Extra in launcher.py: {extra_in_launcher}")
        if mismatched_modules:
            errors.append(f"Module mismatch in launcher.py: {mismatched_modules}")

    if front is not None:
        errors += front_differences(set(manifest), front)

    missing_modules = sorted(
        module_path
        for module_path in set(manifest.values())
        if importlib.util.find_spec(module_path) is None
    )
    if missing_modules:
        errors.append(f"Bridge modules not importable: {missing_modules}")

    if errors:
        print("Bridge manifest check failed:")
        for error in errors:
            print(f" - {error}")
        return 1

    front_note = "" if front is not None else f", {not_checked('front paths.ts')}"
    print(f"Bridge manifest OK ({len(manifest)} bridges{front_note})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
