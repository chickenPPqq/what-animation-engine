"""Optional lighting for custom scene materials. All colors are RGB multipliers."""
from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True)
class Surface:
    roughness: float = .5
    metallic: float = 0.
    grain: float = 0.
    receive_actors: bool = False

    def __post_init__(self):
        if not all(0 <= x <= 1 for x in (self.roughness, self.metallic, self.grain)):
            raise ValueError("Surface parameters must lie in [0, 1].")
        if not isinstance(self.receive_actors, bool):
            raise ValueError("receive_actors must be a boolean.")


@dataclass(frozen=True)
class CinematicLighting:
    """Use the shot's sun, a sky fill, a rim and an optional moving point source."""
    surfaces: Mapping[int, Surface]
    key: tuple = (1., .85, .70)
    fill: tuple = (.42, .51, .70)
    rim: tuple = (.18, .32, .53)
    point: tuple = (0., 0., 0.)
    softness: float = .07
    halo_radius: float = 0.

    def __post_init__(self):
        surfaces = dict(self.surfaces)
        if not surfaces or not all(type(k) is int and 20 <= k <= 16777215 and
                                   isinstance(s, Surface) for k, s in surfaces.items()):
            raise ValueError("Map one or more integer custom material IDs (20..16777215) to Surface.")
        object.__setattr__(self, "surfaces", MappingProxyType(surfaces))
        for name in ("key", "fill", "rim", "point"):
            rgb = tuple(map(float, getattr(self, name)))
            if len(rgb) != 3 or not all(isfinite(x) and x >= 0 for x in rgb):
                raise ValueError(f"Expected three finite, nonnegative {name} components.")
            object.__setattr__(self, name, rgb)
        if not 0 <= self.softness <= 1:
            raise ValueError("Use a shadow radius in [0, 1] scene units.")
        if not isfinite(self.halo_radius) or self.halo_radius < 0:
            raise ValueError("Use a finite, nonnegative halo radius.")

    def material_shader(self):
        """Specialize the fragment shader once, including only declared material IDs."""
        lines = ["vec4 waSurface(int id) {"]
        for k, s in sorted(self.surfaces.items()):
            params = (s.roughness, s.metallic, s.grain, s.receive_actors)
            values = ", ".join(str(float(x)) for x in params)
            lines.append(f"    if (id == {k}) return vec4({values});")
        lines.append("    return vec4(-1.0);\n}")
        return "\n".join(lines)
