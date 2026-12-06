"""Facebook layout lengths as shares of the phone's shorter side, so reading scales with density."""

from taktik.core.shared.ui.geometry import screen_length

BOUNDS_TOLERANCE = 0.0019
TAP_REGION_MINIMUM = 0.0222
# Bounds are whole pixels on every screen, so two of them compared against a shift disagree by
# this much whatever the density: a tolerance grows with the screen and never shrinks below it.
BOUNDS_ROUNDING = 2
SPREAD_ROUNDING = 3


def bounds_tolerance(size):
    """Rounding slack between bounds that native layout keeps in step."""
    return screen_length(size, BOUNDS_TOLERANCE, at_least=BOUNDS_ROUNDING)


def tap_region_minimum(size):
    """Smallest free width and height that still counts as a tappable region."""
    return screen_length(size, TAP_REGION_MINIMUM)


def rect_size(rect):
    # Parsers that only see the app viewport use it as the screen: it spans the shorter side.
    return rect[2] - rect[0], rect[3] - rect[1]
