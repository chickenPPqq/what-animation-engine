import unittest
from pathlib import Path
from runpy import run_path

import numpy as np

from engine.core import V
from engine.effects import Air
from engine.effects.sparks import SparkBurst
from engine.physics import Ballistic, spring_response


class PhysicsTests(unittest.TestCase):
    def test_first_impact_and_bounce(self):
        path = Ballistic((1, 6, 0), (2, 0, 1), floor=1, gravity=10,
                         restitution=.5, friction=.25, bounces=1)
        self.assertEqual(path.hit_time, 1)
        self.assertEqual(path.impact_speed, 10)
        np.testing.assert_allclose(path.at(-5), path.origin)
        np.testing.assert_allclose(path.at(.5), (2, 4.75, .5))
        np.testing.assert_allclose(path.at(1), (3, 1, 1))
        np.testing.assert_allclose(path.at(1.5), (3.75, 2.25, 1.375))
        np.testing.assert_allclose(path.at(10), (4.5, 1, 1.75))

    def test_floor_launch_and_stop(self):
        path = Ballistic((0, 0, 0), (1, 5, 0), gravity=10, restitution=0)
        self.assertEqual(path.hit_time, 1)
        np.testing.assert_allclose(path.at(5), (1, 0, 0))
        dropped = Ballistic((0, 0, 0), (0, -2, 0), gravity=10, restitution=.5)
        self.assertEqual(dropped.hit_time, 0)
        self.assertAlmostEqual(dropped.at(.1)[1], .05)

    def test_spring_kick_and_decay(self):
        self.assertEqual(spring_response(-1, 2), 0)
        self.assertEqual(spring_response(0, 2), 0)
        self.assertAlmostEqual(spring_response(1e-7, 2)/1e-7, 2, places=5)
        self.assertLess(abs(spring_response(2, 2)), 1e-6)

    def test_invalid_parameters(self):
        for bad in (dict(floor=2), dict(gravity=0), dict(restitution=1.01),
                    dict(friction=-.1), dict(bounces=-1), dict(velocity=(1, 2))):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Ballistic((0, 1, 0), **bad)
        with self.assertRaises(ValueError):
            spring_response(1, 2, damping=1)
        with self.assertRaises(ValueError):
            SparkBurst((0, 1, 0), count=0)

    def test_seed_and_frame_order(self):
        def sample(burst, age):
            air = Air()
            burst.emit(air, age)
            return air.pack()

        a = SparkBurst((0, 1, 0), seed=7, lifetime=2)
        b = SparkBurst((0, 1, 0), seed=7, lifetime=2)
        self.assertIsNone(sample(a, -.02))
        self.assertIsNone(sample(a, 2))
        reference = sample(a, .7)
        sample(a, .04)
        np.testing.assert_array_equal(reference, sample(a, .7))
        np.testing.assert_array_equal(reference, sample(b, .7))
        self.assertTrue(np.all(reference[:, 1] >= 0))
        self.assertTrue(np.all(reference[:, 5] == 4))

    def test_star_transfer_and_floor_contacts(self):
        demo = run_path(str(Path(__file__).resolve().parents[1] / "examples/star-catch/scene.py"))
        scene, t0 = demo["physics"], demo["CONTACT"]
        np.testing.assert_allclose(demo["approach"](t0), demo["mark"])
        np.testing.assert_allclose(demo["approach"](t0-1e-7), demo["mark"], atol=1e-6)
        visible_hits = sum(t0+path.hit_time < min(scene.shots[2].start, t0+life)
                           for path, life, _, _ in demo["sparks"].particles)
        self.assertGreater(visible_hits, len(demo["sparks"].particles)//2)
        for frame in scene.frames():
            t = frame/scene.fps
            mesh = scene.geometry(t, V(0, 2, 6), scene.shot(frame))
            batch = mesh.air.pack()
            self.assertTrue(np.isfinite(batch).all(), frame)
            self.assertGreaterEqual(batch[:, 1].min(), 0, frame)
            if t >= t0:
                verts = mesh.pack()[0]
                star = verts[verts[:, 9] == 106]
                hand = verts[(verts[:, 9] == 102) & (verts[:, 0] > 0) & (verts[:, 2] > .3)]
                self.assertAlmostEqual(star[:, 1].min(), hand[:, 1].max(), places=5)
