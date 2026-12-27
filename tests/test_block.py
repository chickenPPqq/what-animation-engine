import unittest

from engine.animation.block_gait import foot_offsets
from engine.characters.block import BlockActor
from engine.core import Mesh, V


class BlockTests(unittest.TestCase):
    def test_supporting_foot_stays_planted(self):
        for distance in (0, .1, .28, .56, .64):
            z, height = foot_offsets(distance, .64, .15, -1)
            self.assertAlmostEqual(distance + z, .32)
            self.assertAlmostEqual(height, 0)

    def test_feet_alternate(self):
        for side in (-1, 1):
            self.assertAlmostEqual(foot_offsets(.32, .64, .15, side)[1],
                                   foot_offsets(.96, .64, .15, -side)[1])

    def test_soles_clear_the_ground(self):
        actor = BlockActor()
        for step in range(17):
            mesh = Mesh()
            actor.draw(mesh, V(0, 0, 0), step * .08, wave=.7)
            self.assertAlmostEqual(float(mesh.pack()[0][:, 1].min()), 0, places=5)

    def test_invalid_stride(self):
        with self.assertRaises(ValueError):
            BlockActor(stride=0)
