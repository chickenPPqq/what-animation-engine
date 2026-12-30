"""Stateless controls for acting with a block character. Angles are radians."""
from dataclasses import dataclass, fields, replace
from math import isfinite, pi

import numpy as np

from engine.core import V, lerp, roll, rot, tilt


@dataclass(frozen=True)
class FacePose:
    """Visor dimensions in local units. Positive corners make a smile."""
    eye_height: float = .185
    squint: float = 0.
    brow: float = 0.
    mouth_width: float = .222
    mouth_height: float = .041
    corners: float = 0.

    def speaking(self, opening):
        """Animate a visor mouth while keeping the eyes and eyebrows expressive."""
        if not 0 <= opening <= 1:
            raise ValueError("Expected mouth opening in [0, 1].")
        return replace(self, mouth_height=.035+.136*opening,
                       mouth_width=self.mouth_width*(1-.23*opening),
                       corners=self.corners*(1-.65*opening))

    def blend(self, target, weight):
        """Blend toward a named expression or another pose."""
        if not 0 <= weight <= 1:
            raise ValueError("Expected blend weight in [0, 1].")
        other = expression(target)
        if weight == 0:
            return self
        if weight == 1:
            return other
        return FacePose(*(lerp(getattr(self, f.name), getattr(other, f.name), weight)
                          for f in fields(self)))


_FACES = {
    "neutral": FacePose(),
    "happy": FacePose(corners=.068),
    "focused": FacePose(.10, squint=.34),
    "surprised": FacePose(.225, mouth_width=.128, mouth_height=.128),
    "angry": FacePose(.135, brow=.46, corners=-.054),
    "guilty": FacePose(.16, brow=-.46, corners=-.054),
    "sleepy": FacePose(.048, mouth_width=.14),
}


def expression(value):
    if isinstance(value, FacePose):
        return value
    if value not in _FACES:
        raise ValueError(f"Unknown expression: {value}")
    return _FACES[value]


@dataclass(frozen=True)
class Hand:
    """An attachment frame at the center of a hand."""
    center: np.ndarray
    rotation: np.ndarray

    def point(self, x=0., y=0., z=0.):
        return self.center + self.rotation @ V(x, y, z)


@dataclass(frozen=True)
class ArmPose:
    """Lift forward, bend at the elbow, spread outward and sweep inward."""
    lift: float = 0.
    bend: float = 0.
    spread: float = .12
    sweep: float = 0.

    def __post_init__(self):
        if not all(map(isfinite, (self.lift, self.bend, self.spread, self.sweep))):
            raise ValueError("Use finite arm angles.")
        if not 0 <= self.bend <= pi:
            raise ValueError("Expected elbow bend in [0, pi].")

    def solve(self, shoulder, torso, side):
        if side not in (-1, 1):
            raise ValueError("Expected side -1 or 1.")
        upper = torso @ rot(-side*self.sweep) @ roll(side*self.spread) @ tilt(-self.lift)
        elbow = shoulder + upper @ V(0, -.37, 0)
        lower = upper @ tilt(-self.bend)
        hand = Hand(elbow + lower @ V(0, -.35, 0), lower)
        return upper, elbow, hand
