"""Seekable shot-local cues, in absolute scene seconds and world units."""
from dataclasses import dataclass
from math import isfinite

import numpy as np
from scipy.interpolate import CubicSpline


@dataclass(frozen=True)
class Move:
    kind: str
    start: float
    duration: float
    value: float | tuple

    def __post_init__(self):
        if not isfinite(self.start) or not .1 <= self.duration <= 60:
            raise ValueError("Use a finite start and a camera duration of 0.1 to 60 seconds")
        if self.kind == "whip":
            point = np.asarray(self.value, dtype=float)
            if point.shape != (3,) or not np.isfinite(point).all():
                raise ValueError("Whip needs a finite world point")
            return
        limits = {"snap": (.25, 5), "shake": (0, 3), "dolly": (-30, 30), "focus": (.1, 900)}
        if self.kind not in limits:
            raise ValueError("Choose snap, dolly, shake, focus or whip")
        lo, hi = limits[self.kind]
        if not isinstance(self.value, (int, float)) or not lo <= self.value <= hi:
            raise ValueError(f"Use a {self.kind} value between {lo} and {hi}")

    def progress(self, t):
        u = np.clip((t-self.start)/self.duration, 0., 1.)
        # Zero velocity, acceleration and jerk at the ends of a dolly.
        if self.kind == "dolly":
            return u**4*(35+u*(-84+u*(70-20*u)))
        return u*u*u*(10+u*(-15+6*u))


def optics(moves, t, distance):
    # Keep the sun projection and shadow anchor independent of the focus plane.
    for move in moves:
        if move.kind == "focus":
            distance += (move.value-distance)*move.progress(t)
    return distance


def direct(base, moves):
    """Bake on the native spline grid so camera metrics see the same derivatives."""
    if not any(move.kind != "focus" for move in moves):
        return base
    times = base.x
    rows = base(times)
    eye, ray = rows[:, :3], rows[:, 3:6]
    ray /= np.linalg.norm(ray, axis=1)[:, None]
    for move in moves:
        v = move.value
        w = move.progress(times)
        if move.kind == "snap":
            rows[:, 7] = np.rad2deg(2*np.arctan(np.tan(np.deg2rad(rows[:, 7]/2))/(1+w*(v-1))))
        elif move.kind == "dolly":
            if np.any(rows[:, 6]-v*w < .1):
                raise ValueError("Dolly would cross the aim point")
            eye += (v*w)[:, None]*ray
            rows[:, 6] -= v*w
        elif move.kind == "whip":
            dest = v-eye
            distance = np.linalg.norm(dest, axis=1)
            if np.any(distance < .1):
                raise ValueError("Whip target is too close to the camera")
            ray += (dest/distance[:, None]-ray)*w[:, None]
            rows[:, 6] += (distance-rows[:, 6])*w
        elif move.kind == "shake":
            age = np.clip(times-move.start, 0, move.duration)
            power = np.deg2rad(v)*np.sin(np.pi*age/move.duration)**2*np.exp(-4*age/move.duration)*3
            right = np.column_stack((-ray[:, 2], np.zeros(len(times)), ray[:, 0]))
            ray += (power*np.sin(24*age))[:, None]*right
            ray[:, 1] += power*np.cos(24*age)
            rows[:, 8] += np.rad2deg(power)*np.sin(18*age)*.55
        if np.any(np.linalg.norm(ray[:, [0, 2]], axis=1) < 1e-5):
            raise ValueError("Camera move crosses the vertical axis")
        ray /= np.linalg.norm(ray, axis=1)[:, None]
    return CubicSpline(times, rows)


def shoulder(near, far, side=1):
    """Return (eye, aim, FOV) for a pair of head centers."""
    a, b = np.asarray(near, float), np.asarray(far, float)
    direction = b-a
    direction[1] = 0
    span = np.linalg.norm(direction)
    if span < .1 or side not in (-1, 1):
        raise ValueError("Use distinct horizontal marks and side -1 or 1")
    direction /= span
    offset = side*np.cross(direction, (0., 1., 0.))
    return a-1.45*direction+1.66*offset, b+.22*offset-(0, .15, 0), 45
