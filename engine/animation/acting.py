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
    brow_lift: float = 0.
    asymmetry: float = 0.
    wink: float = 0.
    smirk: float = 0.
    blush: float = 0.
    sweat: float = 0.
    tears: float = 0.
    grin: float = 0.
    glance: float = 0.
    bank: float = 0.
    tremble: float = 0.

    def speaking(self, opening):
        """Animate a visor mouth while keeping the eyes and eyebrows expressive."""
        if not 0 <= opening <= 1:
            raise ValueError("Expected mouth opening in [0, 1].")
        return replace(self, mouth_height=.035+.136*opening,
                       mouth_width=self.mouth_width*(1-.23*opening),
                       corners=self.corners*(1-.65*opening),
                       grin=self.grin*(1-opening))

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
    "smug": FacePose(.112, .13, .22, .262, .044, .046,
                     asymmetry=.037, smirk=.046, glance=.55, bank=.11),
    "suspicious": FacePose(.102, .17, .33, .16, .037, -.009,
                           asymmetry=-.049, smirk=-.018, glance=-.87, bank=-.13),
    "nervous": FacePose(.173, 0., -.39, .236, .058, .032,
                        asymmetry=.019, sweat=1., glance=.68, tremble=.54),
    "terrified": FacePose(.247, 0., -.35, .205, .187, -.033,
                          brow_lift=.027, sweat=.72, tremble=1.),
    "embarrassed": FacePose(.092, 0., -.25, .174, .045, .032,
                            blush=1., smirk=.018, glance=-.79, bank=.12),
    "sad": FacePose(.142, 0., -.58, .204, .043, -.056, bank=-.09),
    "crying": FacePose(.056, -.39, -.61, .263, .149, -.051,
                       tears=1., blush=.47, tremble=.78),
    "laughing": FacePose(.041, .25, -.11, .34, .161, .069,
                         grin=1., blush=.44, bank=.11),
    "wink": FacePose(.177, .12, 0., .255, .047, .065, wink=1., bank=-.12),
}

EXPRESSIONS = tuple(_FACES)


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
