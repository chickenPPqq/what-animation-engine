"""Seeded bursts for the renderer's instanced particle pass."""
from math import cos, isfinite, sin, tau
from random import Random

import numpy as np

from ..physics import Ballistic


class SparkBurst:
    """Create once per impact. Emit samples in any frame order, including subframes."""

    def __init__(self, origin, *, count=56, seed=0, speed=3., lifetime=1.4,
                 floor=0., gravity=9.81, restitution=.48):
        if type(count) is not int or count <= 0:
            raise ValueError("Use a positive integer particle count.")
        if not all(isfinite(v) and v > 0 for v in (speed, lifetime)):
            raise ValueError("Speed and lifetime must be positive and finite.")
        rng = Random(seed)
        self.particles = []
        for i in range(count):
            angle = tau*(i+rng.random())/count
            radial = speed*rng.uniform(.24, 1.)
            velocity = (radial*cos(angle), speed*rng.uniform(-.53, .91), radial*sin(angle))
            path = Ballistic(origin, velocity, floor=floor, gravity=gravity,
                             restitution=restitution, friction=.34)
            self.particles.append((path, lifetime*rng.uniform(.62, 1.),
                                   rng.uniform(.044, .116), rng.random()))

    def emit(self, air, age):
        if not isfinite(age):
            raise ValueError("Age must be finite.")
        if age < 0:
            return
        rows = []
        # Spread before reaching full brightness, keeping the source visible.
        spread = min(1., age/.23)
        for path, life, radius, tint in self.particles:
            if age >= life:
                continue
            fade = min(1., (life-age)/(.39*life))
            for i in range(6):
                t = age-i*.007
                if t < 0:
                    break
                point = path.at(t)
                size = radius*(1.-.14*i)*(.54+.46*fade)*(.44+.56*spread)
                alpha = fade*(1.-.18*i)*(.18+.82*spread)
                rows.append((*point, size, alpha, tint))
                if point[1] == path.floor:
                    break
        if rows:
            batch = np.asarray(rows)
            air.emit(batch[:, :3], batch[:, 3], batch[:, 4], 4, batch[:, 5])
