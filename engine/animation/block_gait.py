"""Distance-driven gait for rigid block characters.

This module is a WHAT? Studio addition to the upstream engine.
"""

from math import pi, sin


def foot_offsets(distance, step_length, clearance, side):
    """Return forward offset and height for a foot in character space.

    During stance the local offset retreats at the same rate as the body
    advances. During swing the foot moves forward and clears the floor.
    Each step length advances the cycle by half a turn.
    """
    if step_length <= 0 or clearance < 0 or side not in (-1, 1):
        raise ValueError("Expected a positive step length, nonnegative clearance and side of -1 or 1.")
    phase = (distance / step_length + (side == 1)) % 2
    fraction = phase % 1
    if phase < 1:
        return step_length * (0.5 - fraction), 0.0
    swing = fraction - sin(2 * pi * fraction) / pi
    return step_length * (-0.5 + swing), clearance * sin(pi * fraction) ** 2
