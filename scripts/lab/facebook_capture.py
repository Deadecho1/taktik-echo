"""Owned Facebook capture sessions; device-specific orchestration stays local."""

import hashlib
import json
import math
import re
import subprocess
import time
from contextlib import ExitStack, contextmanager
from dataclasses import asdict
from pathlib import Path

from taktik.core.shared.phone_interaction import Phone, Status
from taktik.core.shared.phone_interaction.locks import device_lock, exclusive
from taktik.core.social_media.facebook.services.browsing.version import VersionGuard


class Capture:
    def __init__(self, phone, output):
        self.phone = phone
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=False)
        self.guard = VersionGuard(phone)
        root = Path(__file__).resolve().parents[2]
        sources = list((root / "taktik/core/social_media/facebook").rglob("*.py"))
        sources.extend((root / "taktik/core/shared/phone_interaction").rglob("*.py"))
        sources.extend(
            root / "taktik/core/shared" / name
            for name in ("browsing.py", "post_urls.py", "device/apps.py")
        )
        sources.extend(
            root / "scripts" / name
            for name in ("lab/facebook_capture.py", "eval/facebook_validation.py")
        )
        self.record = {
            "revision": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], text=True
            ).strip(),
            "steps": [],
            "events": [],
            "reads": [],
            "visual_review": "pending",
            "cleanup": None,
            "source_sha256": {
                str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(sources)
            },
        }
        self._read = phone.read
        phone.read = self.read

    def read(self, what):
        value = self._read(what)
        entry = {"kind": what}
        if what in {"hierarchy", "screen_reader_hierarchy"}:
            name = f"read-{len(self.record['reads']):05}-{what}.xml"
            (self.output / name).write_text(value, encoding="utf-8")
            entry["file"] = name
        elif what == "app":
            entry["value"] = asdict(value)
        elif what == "size":
            entry["value"] = value
        self.record["reads"].append(entry)
        self.save()
        return value

    def save(self):
        (self.output / "result.json").write_text(
            json.dumps(self.record, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    def diagnostic(self, event):
        self.record["events"].append({"at": time.monotonic(), **event})
        self.save()

    def snapshot(self, label, *, native=False):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", label):
            raise ValueError("Capture labels must be plain file stems.")
        info = self.guard.check()
        size = self.phone.read("size")
        xml = self.phone.read("screen_reader_hierarchy" if native else "hierarchy")
        stem = f"{len(self.record['steps']):03}-{label}"
        (self.output / (stem + ".xml")).write_text(xml, encoding="utf-8")
        self.phone.read("screenshot").save(self.output / (stem + ".png"))
        self.record["steps"].append(
            {
                "label": label,
                "stem": stem,
                "size": size,
                "app": asdict(info),
                "native": native,
            }
        )
        self.save()
        return xml


@contextmanager
def capture_session(
    serial,
    output,
    *,
    account_locks,
    reservation_check,
    seconds,
    cancelled=lambda: False,
    connect=Phone.connect,
):
    """Keep locks until checked cleanup, including on cancellation and refusal."""
    if not math.isfinite(seconds) or seconds <= 0 or not account_locks:
        raise ValueError(
            "A capture requires a deadline and existing account coordination."
        )
    with ExitStack() as locks:
        for path in account_locks:
            locks.enter_context(exclusive(path, "Facebook validation account"))
        locks.enter_context(device_lock(serial))
        reservation_check(serial)
        phone = connect(serial)
        capture = None
        failure = None
        try:
            capture = Capture(phone, output)
            phone.configure(
                deadline=time.monotonic() + seconds,
                cancelled=cancelled,
                diagnostic=capture.diagnostic,
            )
            capture.guard.check()
            yield capture
        except BaseException as error:
            failure = error
            if capture:
                capture.record["error"] = f"{type(error).__name__}: {error}"
            raise
        finally:
            cleanup = phone.close()
            if capture:
                capture.record["cleanup"] = {
                    "status": str(cleanup.status),
                    "detail": cleanup.detail,
                }
                capture.save()
            if cleanup.status != Status.SUCCESS:
                if failure is None:
                    cleanup.require()
                failure.cleanup_result = cleanup
