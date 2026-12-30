import unittest

import numpy as np

from engine.animation.motion import arrive, jump_height, reaction, start_run
from engine.characters.block import BlockActor
from engine.core import Mesh, V


class MotionTests(unittest.TestCase):
    def test_stop(self):
        self.assertEqual(arrive(1, 3, 1), arrive(2, 3, 1))
        self.assertEqual(arrive(1, 3, 1).distance, 3)
        self.assertEqual(arrive(1, 3, 1).weight, 0)
        self.assertAlmostEqual(arrive(.5, 3, 1).distance, 2.25)

    def test_run(self):
        self.assertEqual(start_run(-1).distance, 0)
        self.assertEqual(start_run(0).weight, 0)
        for t in [.1, .3, .7, 1.5]:
            velocity = (start_run(t+.00001).distance-start_run(t-.00001).distance)/.00002
            self.assertAlmostEqual(velocity, 6*start_run(t).weight)

    def test_gesture(self):
        self.assertEqual([reaction(i, 1, 3, 4, 6) for i in range(8)],
                         [0, 0, .5, 1, 1, .5, 0, 0])

    def test_jump(self):
        self.assertEqual([jump_height(t) for t in [-1, 0, .2, .4, .6]], [0, 0, .3, 0, 0])

    def test_actor(self):
        for mood in ("guilty", "angry", "happy", "focused", "surprised"):
            for i in range(17):
                mesh = Mesh()
                h = jump_height(i/30)
                BlockActor().draw(mesh, V(0, 0, 0), i*.08, movement=i/16, run=1.,
                                  expression=mood, jump=h)
                vertices = mesh.pack()[0]
                self.assertTrue(np.isfinite(vertices).all())
                self.assertAlmostEqual(vertices[:, 1].min(), h, places=5)

    def test_invalid_inputs(self):
        for f, args in [(arrive, (1, 2, 0)), (start_run, (1, -1)),
                        (jump_height, (0, 0)), (reaction, (1, 2, 2, 2, 3))]:
            with self.assertRaises(ValueError):
                f(*args)
