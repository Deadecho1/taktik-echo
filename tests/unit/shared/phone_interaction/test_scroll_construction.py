"""Rejected in-memory construction never retries an injected scroll."""

import pytest
from unit.shared.phone_interaction.test_gestures import recording_session

from taktik.core.shared.behavior import gesture_primitives
from taktik.core.shared.phone_interaction import (
    InteractionCancelled,
    SessionExpired,
    Status,
)

ZONE = (127, 136, 1080, 279)
DISTANCE = 78.65
GOOD = [[620, 81], [612, 2]]
SHORT = [[620, 81], [612, 7]]


@pytest.mark.parametrize("bad", [SHORT, [[-128, 81], [-128, 2]], [[620, 90], [612, 2]]])
def test_rejected_construction_can_sample_once_more_before_one_input(monkeypatch, bad):
    phone, raw, _ = recording_session()
    paths = iter((bad, GOOD))
    monkeypatch.setattr(
        gesture_primitives, "sample_swipe", lambda *a, **k: (next(paths), 0.04)
    )
    phone.gesture("scroll", "up", ZONE, distance=DISTANCE).require()
    raw.swipe_points.assert_called_once()
    path = raw.swipe_points.call_args.args[0]
    assert abs(path[-1][1] - path[0][1]) == 79
    assert all(127 <= x < 1080 and 136 <= y < 279 for x, y in path)


def test_persistently_invalid_construction_exhausts_without_input(monkeypatch):
    phone, raw, _ = recording_session()
    samples = []

    def sample(*args, **kwargs):
        samples.append(1)
        return SHORT, 0.04

    monkeypatch.setattr(gesture_primitives, "sample_swipe", sample)
    result = phone.gesture("scroll", "up", ZONE, distance=DISTANCE)
    assert result.status == Status.FAILED
    assert result.detail == "Sampled gesture cannot satisfy the requested reach."
    assert len(samples) == 3
    raw.swipe_points.assert_not_called()


def test_transport_uncertainty_after_rejected_sample_is_not_retried(monkeypatch):
    phone, raw, _ = recording_session()
    samples = []

    def sample(*args, **kwargs):
        assert raw.swipe_points.call_count == 0
        samples.append(1)
        return (SHORT if len(samples) == 1 else GOOD), 0.04

    monkeypatch.setattr(gesture_primitives, "sample_swipe", sample)
    raw.swipe_points.side_effect = OSError("injected, reply lost")
    result = phone.gesture("scroll", "up", ZONE, distance=DISTANCE)
    assert result.status == Status.UNCERTAIN
    assert "injected, reply lost" in result.detail
    raw.swipe_points.assert_called_once()
    assert len(samples) == 2


@pytest.mark.parametrize("stop", ["cancel", "deadline"])
def test_session_stop_between_samples_prevents_input(monkeypatch, stop):
    phone, raw, clock = recording_session()
    samples = []
    phone.configure(cancelled=lambda: stop == "cancel" and bool(samples), deadline=10)

    def sample(*args, **kwargs):
        samples.append(1)
        if stop == "deadline":
            clock.now = 11
        return SHORT, 0.04

    monkeypatch.setattr(gesture_primitives, "sample_swipe", sample)
    with pytest.raises(InteractionCancelled if stop == "cancel" else SessionExpired):
        phone.gesture("scroll", "up", ZONE, distance=DISTANCE)
    assert len(samples) == 1
    raw.swipe_points.assert_not_called()


@pytest.mark.parametrize("intent", ["page", "flick"])
def test_other_intents_do_not_gain_construction_retries(monkeypatch, intent):
    phone, raw, _ = recording_session()
    samples = []

    def sample(*args, **kwargs):
        samples.append(1)
        return [[620, 81], [612, 81]], 0.04

    monkeypatch.setattr(gesture_primitives, "sample_swipe", sample)
    assert phone.gesture(intent, "up", ZONE, distance=DISTANCE).status == Status.FAILED
    assert len(samples) == 1
    raw.swipe.assert_not_called()


def test_sampler_failure_outside_path_validation_is_not_retried(monkeypatch):
    phone, raw, _ = recording_session()
    samples = []

    def sample(*args, **kwargs):
        samples.append(1)
        raise ValueError("sampler unavailable")

    monkeypatch.setattr(gesture_primitives, "sample_swipe", sample)
    assert (
        phone.gesture("scroll", "up", ZONE, distance=DISTANCE).status == Status.FAILED
    )
    assert len(samples) == 1
    raw.swipe_points.assert_not_called()


def test_recorded_narrow_region_keeps_actual_guarded_reach_across_seeds():
    for seed in range(128):
        phone, raw, _ = recording_session(seed)
        phone.gesture("scroll", "up", ZONE, distance=DISTANCE).require()
        raw.swipe_points.assert_called_once()
        path = raw.swipe_points.call_args.args[0]
        assert 75 <= abs(path[-1][1] - path[0][1]) <= DISTANCE + 2
        assert all(127 <= x < 1080 and 136 <= y < 279 for x, y in path)
