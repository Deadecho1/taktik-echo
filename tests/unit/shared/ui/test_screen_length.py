"""A length in pixels that keeps its share of the screen on any phone."""

import pytest

from taktik.core.shared.ui.geometry import screen_length


@pytest.mark.parametrize(
    "size, expected", [((1080, 2340), 48), ((720, 1600), 32), ((1440, 3120), 64)]
)
def test_a_length_scales_with_the_shorter_side_of_the_screen(size, expected):
    assert screen_length(size, 0.0444) == expected


def test_the_shorter_side_decides_in_either_orientation():
    assert screen_length((2340, 1080), 0.0444) == screen_length((1080, 2340), 0.0444)


def test_a_length_never_shrinks_to_nothing():
    assert screen_length((240, 320), 0.0019) == 1
