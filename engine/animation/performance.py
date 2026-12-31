"""Seekable footfalls, seated poses and two-bone reach targets for block humans."""
from dataclasses import dataclass
from math import cos, pi, sin, sqrt

import numpy as np

from ..core import V, ease, unit
from .acting import ArmPose, Hand


@dataclass(frozen=True)
class Foot:
    forward: float
    lift: float
    plant: int


@dataclass(frozen=True)
class Body:
    z: float = 0.
    bob: float = 0.
    lean: float = 0.
    swing: float = 0.
    run: float = 0.
    seat: float = 0.
    feet: tuple = (Foot(0., 0., 0), Foot(0., 0., 0))

    def arm(self, side):
        swing = -side*self.swing
        return ArmPose(.14+swing*(.61+.32*self.run)+.32*self.seat,
                       .27+.68*self.run+.15*swing+.44*self.seat, .14+.04*self.run)


def stride(steps, phase, running, height):
    """First and last steps close the stance. Feet follow fixed world marks."""
    phase = min(steps, max(0., phase))
    length = (.69 if running else .48)*height
    # Continuous root velocity, with acceleration at both ends.
    distance = phase-.5
    if phase < 1:
        distance = phase**2/2
    elif phase > steps-1:
        distance = steps-1-(steps-phase)**2/2
    z = distance*length
    feet = []
    for offset in (0, 1):
        # Overlap swing intervals for a short flight phase when running.
        margin = .14 if running else 0.
        index = int((phase+margin-offset)//2)*2+offset
        if index >= steps:
            index -= 2
        if index < 0:
            feet.append(Foot(-z, 0., 0))
            continue
        start = max(index-margin, 0.)
        end = min(index+1+margin, steps)
        u = min(1., (phase-start)/(end-start))
        a, b = max(0, index-1), min(steps-1, index+1)
        advance = a+(b-a)*ease(0., 1., u)
        lift = (.30 if running else .145)*sin(pi*u)**2 if 0 < u < 1 else 0.
        feet.append(Foot(advance*length-z, lift, index+1))
    power = min(ease(0, .87, phase), ease(0, .87, steps-phase))
    bob = ((.086*cos(phase*2*pi)-.032) if running else -.069*cos(phase*pi)**2)*power
    return Body(z, bob, (.225 if running else .067)*power, cos(pi*phase)*power,
                power*running, feet=tuple(feet))


def body_at(beats, name, t, height):
    """End the last travel beat on the original blocking mark at z=0."""
    z = seat = 0.
    body = Body()
    for beat in beats:
        if beat.target != name:
            continue
        u = (t-beat.start)/(beat.end-beat.start)
        if beat.action in ("walk", "run") and u < 1:
            running = beat.action == "run"
            z -= (beat.steps-1)*(.69 if running else .48)*height
            if u >= 0:
                body = stride(beat.steps, beat.steps*u, running, height)
        elif beat.action in ("sit", "stand"):
            seat += ease(.04, .94, u)*(1 if beat.action == "sit" else -1)
    return Body(body.z+z, body.bob, body.lean+.29*sin(pi*seat), body.swing,
                body.run, seat, body.feet)


def joint(start, end, first, second, pole):
    """Bend toward pole in the plane perpendicular to the endpoint axis."""
    axis = unit(end-start)
    d = max(float(np.linalg.norm(end-start)), 1.e-6)
    along = (d*d+first*first-second*second)/(2*d)
    normal = unit(pole-axis*np.dot(axis, pole))
    return start+along*axis+sqrt(max(0., first*first-along*along))*normal


def bone(a, b):
    y = unit(a-b)
    z = unit(np.cross(V(1, 0, 0), y))
    return np.column_stack((np.cross(y, z), y, z))


@dataclass(frozen=True)
class Reach:
    rest: ArmPose
    point: np.ndarray
    weight: float

    def solve(self, shoulder, torso, side):
        upper, elbow, hand = self.rest.solve(shoulder, torso, side)
        if self.weight <= 0:
            return upper, elbow, hand
        wrist = hand.center*(1-self.weight)+self.point*self.weight
        elbow = joint(shoulder, wrist, .37, .35, V(side*.21, -1., -.32))
        return bone(shoulder, elbow), elbow, Hand(wrist, bone(elbow, wrist))
