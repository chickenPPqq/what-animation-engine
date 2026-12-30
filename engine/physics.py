"""Random-access motion under gravity. Y points up, time is in seconds."""
from dataclasses import dataclass
from math import exp, isfinite, pi, sin, sqrt

from .core import V


@dataclass(frozen=True)
class Ballistic:
    """A point mass bouncing on a horizontal plane. Floor is the minimum center Y."""

    origin: tuple
    velocity: tuple = (0., 0., 0.)
    floor: float = 0.
    gravity: float = 9.81
    restitution: float = .45
    friction: float = .22
    bounces: int = 3

    def __post_init__(self):
        for name in ("origin", "velocity"):
            xyz = tuple(map(float, getattr(self, name)))
            if len(xyz) != 3 or not all(map(isfinite, xyz)):
                raise ValueError(f"{name} needs three finite components.")
            object.__setattr__(self, name, xyz)
        if not isfinite(self.floor) or self.origin[1] < self.floor:
            raise ValueError("Start at or above a finite floor.")
        if not isfinite(self.gravity) or self.gravity <= 0:
            raise ValueError("Gravity must be finite and positive.")
        if not (0 <= self.restitution <= 1 and 0 <= self.friction <= 1):
            raise ValueError("Restitution and friction must be in [0, 1].")
        if type(self.bounces) is not int or not 0 <= self.bounces <= 64:
            raise ValueError("Choose an integer bounce limit from 0 to 64.")

    @property
    def impact_speed(self):
        """Downward speed at the first contact."""
        return sqrt(self.velocity[1]**2 + 2*self.gravity*(self.origin[1]-self.floor))

    @property
    def hit_time(self):
        vy = self.velocity[1]
        if vy < 0:
            return 2*(self.origin[1]-self.floor)/(self.impact_speed-vy)
        return (vy+self.impact_speed)/self.gravity

    def at(self, age):
        """Sample exact arcs without stepping through previous frames."""
        if not isfinite(age):
            raise ValueError("Age must be finite.")
        if age <= 0:
            return V(*self.origin)
        x, y, z = self.origin
        vx, vy, vz = self.velocity
        duration = self.hit_time
        for hop in range(self.bounces+1):
            if age < duration:
                height = y + age*(vy - .5*self.gravity*age)
                return V(x+age*vx, max(self.floor, height), z+age*vz)
            x += duration*vx
            z += duration*vz
            age -= duration
            y = self.floor
            vy = (self.impact_speed if hop == 0 else vy)*self.restitution
            if vy == 0:
                break
            vx *= 1-self.friction
            vz *= 1-self.friction
            duration = 2*vy/self.gravity
        return V(x, self.floor, z)


def spring_response(age, speed, frequency=2.5, damping=.55):
    """Displacement of an underdamped spring given a kick from rest at age zero."""
    if not all(map(isfinite, (age, speed, frequency, damping))) or frequency <= 0 or not 0 <= damping < 1:
        raise ValueError("Use finite values, positive frequency in Hz and a damping ratio in [0, 1).")
    if age <= 0:
        return 0.
    omega = 2*pi*frequency
    damped = omega*sqrt(1-damping**2)
    return speed*exp(-damping*omega*age)*sin(damped*age)/damped
