"""Coverage accounting and reversible state assertions for owned Facebook runs."""

from collections import Counter
from dataclasses import dataclass, field

from taktik.core.shared.phone_interaction import InteractionError, Status

REQUIRED = frozenset(
    {
        "home",
        "search_posts",
        "search_reels",
        "reels",
        "read_more",
        "long_caption",
        "image",
        "video",
        "shared_post",
        "comments",
        "profile",
        "like_restored",
        "save_restored",
        "follow_restored",
        "feedback_undo",
        "direct_link",
        "opaque_link",
        "cleanup",
    }
)
OUTCOMES = frozenset(
    {
        "candidate",
        "eligible",
        "attempted",
        "verified",
        "restoration_failed",
        "unavailable",
        "uncertain",
    }
)


@dataclass
class Coverage:
    events: list[dict] = field(default_factory=list)

    def record(self, feature, outcome, **evidence):
        if outcome not in OUTCOMES:
            raise ValueError("Unknown Facebook coverage outcome.")
        if outcome == "verified" and not evidence:
            raise ValueError("Success credit requires native evidence.")
        self.events.append({"feature": feature, "outcome": outcome, **evidence})

    def missing(self, required=REQUIRED):
        verified = {e["feature"] for e in self.events if e["outcome"] == "verified"}
        return sorted(set(required) - verified)

    def summary(self, seconds, *, required=REQUIRED, minimum_seconds=10800):
        failures = [
            e
            for e in self.events
            if e["outcome"] in {"restoration_failed", "uncertain"}
        ]
        return {
            "passed": seconds >= minimum_seconds
            and not self.missing(required)
            and not failures,
            "seconds": seconds,
            "missing": self.missing(required),
            "outcomes": dict(Counter(e["outcome"] for e in self.events)),
            "failures": failures,
        }

    def prioritize(self, features):
        counts = Counter(
            e["feature"] for e in self.events if e["outcome"] == "verified"
        )
        scarce = {"save_restored": 0, "feedback_undo": 1, "follow_restored": 2}
        return sorted(features, key=lambda f: (counts[f], scarce.get(f, 3), f))


def state_round_trip(
    browser, observation, *, feature, initial, setter, state, coverage
):
    """Credit only verified changes and verified restoration to a known state."""
    if not isinstance(initial, bool):
        coverage.record(feature, "unavailable", reason="unknown initial state")
        return
    coverage.record(feature, "eligible", identity=observation.identity)
    coverage.record(feature, "attempted", identity=observation.identity)
    try:
        setter(observation, not initial)
        changed = browser.observe()
        if state(changed) != (not initial):
            raise RuntimeError("Native changed state was not verified.")
        setter(changed, initial)
        restored = browser.observe()
        if restored.identity != observation.identity or state(restored) != initial:
            raise RuntimeError("Native original state was not restored.")
    except InteractionError as error:
        coverage.record(
            feature,
            "uncertain"
            if error.result.status == Status.UNCERTAIN
            else "restoration_failed",
            identity=observation.identity,
            reason=str(error),
        )
        raise
    except BaseException as error:
        coverage.record(
            feature,
            "restoration_failed",
            identity=observation.identity,
            reason=str(error),
        )
        raise
    coverage.record(
        feature, "verified", identity=observation.identity, restored_state=initial
    )
