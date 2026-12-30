import unittest
from pathlib import Path
from runpy import run_path

import numpy as np

from engine.lighting.cinematic import CinematicLighting, Surface
from engine.core import Mesh


class LightingTests(unittest.TestCase):
    def test_surface_ranges(self):
        for bad in (dict(roughness=-.01), dict(metallic=1.1), dict(grain=float("nan")),
                    dict(receive_actors=1)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Surface(**bad)

    def test_material_mapping(self):
        for bad in ({}, {19: Surface()}, {1.5: Surface()}, {101: None}, {2**24: Surface()}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                CinematicLighting(bad)
        materials = {105: Surface(receive_actors=True), 101: Surface(.3, .7)}
        rig = CinematicLighting(materials)
        materials.clear()
        source = rig.material_shader()
        self.assertIn("id == 105", source)
        self.assertIn("id == 101", source)
        self.assertIn("return vec4(-1.0)", source)

    def test_lights(self):
        for bad in (dict(key=(1, 1)), dict(rim=(-1, 0, 1)), dict(fill=(1, float("inf"), 0)),
                    dict(point=(0, 0, float("nan"))), dict(softness=2), dict(halo_radius=-1)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                CinematicLighting({101: Surface()}, **bad)

    def test_same_scene_two_looks(self):
        demo = run_path(str(Path(__file__).resolve().parents[1] / "examples/star-catch/scene.py"))
        original, lit = demo["scene"], demo["cinematic"]
        self.assertIsNone(original.lighting)
        self.assertIs(lit.animate, original.animate)
        # The cinematic set extends the original skyline and roof.
        base, extended = Mesh(), Mesh()
        original.world(base)
        lit.world(extended)
        for before, after in zip(base.pack(), extended.pack()):
            self.assertGreater(len(after), len(before))
            np.testing.assert_array_equal(after[:len(before)], before)
            self.assertTrue(np.isfinite(after).all())
        self.assertIs(lit.shots, original.shots)
        self.assertEqual(lit.frames(), original.frames())
        self.assertTrue(lit.lighting.surfaces[105].receive_actors)
        for frame in (0, 45, 69, 133):
            mesh = lit.geometry(frame/lit.fps, np.array([0., 2., 6.]), lit.shot(frame))
            vertices = mesh.pack()[0]
            star = vertices[vertices[:, 9] == 106, :3]
            self.assertLess(np.linalg.norm(star-mesh.uniforms["burst"], axis=1).max(), .321)
