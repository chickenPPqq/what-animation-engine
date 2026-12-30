"""Analytic motion curves. Time is in seconds, distances in scene units."""
from dataclasses import dataclass
from math import exp, isfinite


@dataclass(frozen=True)
class Travel:
    distance: float
    weight: float


def start_run(seconds, speed=6., ramp=.16):
    """Integrate an exponential acceleration from rest."""
    if speed < 0 or ramp <= 0 or not all(map(isfinite, (seconds, speed, ramp))):
        raise ValueError("Expected finite time, nonnegative speed and positive ramp.")
    t = max(0., seconds)
    weight = 1 - exp(-t/ramp) if speed else 0.
    return Travel(speed * (t - ramp*weight), weight)


def arrive(seconds, distance, duration):
    """Brake linearly to a stop at a specified mark."""
    if distance < 0 or duration <= 0 or not all(map(isfinite, (seconds, distance, duration))):
        raise ValueError("Expected finite time, nonnegative distance and positive duration.")
    u = min(1., max(0., seconds/duration))
    return Travel(distance*u*(2-u), 1-u if distance else 0.)


def jump_height(seconds, duration=.4, height=.3):
    """Ballistic arc relative to the ground. Zero outside the jump."""
    if duration <= 0 or height < 0 or not all(map(isfinite, (seconds, duration, height))):
        raise ValueError("Expected finite time, positive duration and nonnegative height.")
    u = min(1., max(0., seconds/duration))
    return height * 4*u*(1-u)


def reaction(t, start, peak, release, end):
    """Smooth attack, hold and release for a gesture or facial expression."""
    if not start < peak <= release < end:
        raise ValueError("Expected start < peak <= release < end.")
    u = max(0., min(1., (t-start)/(peak-start), (end-t)/(end-release)))
    return u*u*(3-2*u)
