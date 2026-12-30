import unittest
from math import pi
from pathlib import Path
from runpy import run_path

import numpy as np

from engine.animation.acting import ArmPose, expression
from engine.camera import project
from engine.characters.block import BlockActor
from engine.core import Mesh, V, rot


class ActingTests(unittest.TestCase):
    def test_blend(self):
        a, b = expression("sleepy"), expression("surprised")
        self.assertEqual(a.blend("surprised", 0), a)
        self.assertEqual(a.blend(b, 1), b)
        self.assertAlmostEqual(a.blend(b, .5).eye_height, (a.eye_height+b.eye_height)/2)
        for name in ("happy", "neutral", "focused", "angry", "guilty"):
            self.assertEqual(expression(name).blend(b, 1), b)

    def test_arm_lengths_and_mirror_symmetry(self):
        for bend in np.linspace(0, 2.5, 12):
            pose = ArmPose(lift=.45, bend=bend, sweep=.31)
            arms = []
            for side in (-1, 1):
                shoulder = V(.65*side, 1.78, 0)
                upper, elbow, hand = pose.solve(shoulder, np.eye(3), side)
                self.assertAlmostEqual(np.linalg.norm(elbow-shoulder), .37)
                self.assertAlmostEqual(np.linalg.norm(hand.center-elbow), .35)
                for matrix in (upper, hand.rotation):
                    np.testing.assert_allclose(matrix.T @ matrix, np.eye(3), atol=1e-12)
                arms.append(hand.point(z=.16))
            np.testing.assert_allclose(arms[0], arms[1]*V(-1, 1, 1))

    def test_palm_tracks_torso_and_stays_level(self):
        shoulder = V(.65, 1.78, .23)
        for lift in np.linspace(0, pi/2, 9):
            pose = ArmPose(lift=lift, bend=pi/2-lift, spread=0)
            _, _, hand = pose.solve(shoulder, rot(.31), 1)
            np.testing.assert_allclose(hand.point(z=.16), hand.center+V(0, .16, 0))

    def test_override_one_side_only(self):
        actor = BlockActor()
        origin = V(0, 0, 0)
        original = actor.draw(Mesh(), origin, .3, wave=.9)
        posed = actor.draw(Mesh(), origin, .3, wave=.9, right_arm=ArmPose(bend=1.2))
        np.testing.assert_allclose(posed[1].point(), original[1].point())
        self.assertGreater(np.linalg.norm(posed[-1].point()-original[-1].point()), .1)

    def test_controls(self):
        for kwargs in (dict(gaze=(-2, 0)), dict(blink=1.01), dict(expression="unknown")):
            with self.assertRaises(ValueError):
                BlockActor().draw(Mesh(), V(0, 0, 0), 0, **kwargs)
        with self.assertRaises(ValueError):
            expression("happy").blend("angry", -.01)
        for angle in (-.1, pi+.1, float("nan")):
            with self.assertRaises(ValueError):
                ArmPose(bend=angle)

    def test_star_catch_all_frames(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "star-catch" / "scene.py"
        scene = run_path(str(path))["scene"]
        for frame in scene.frames():
            t = frame/scene.fps
            shot = scene.shot(frame)
            eye, _, _, vp, _ = project(shot.spline(t))
            mesh = scene.geometry(t, eye, shot)
            vertices, indices = mesh.pack()
            self.assertTrue(np.isfinite(vertices).all(), frame)
            self.assertLess(indices.max(), len(vertices))
            star = vertices[vertices[:, 9] == 106]
            clip = star[:, :3] @ vp[:, :3].T + vp[:, 3]
            self.assertTrue(np.all(np.abs(clip[:, :2]) < .95*clip[:, 3:]), frame)
            if frame >= 69:
                # The two bottom star points should rest on the raised gold palm.
                gold = vertices[vertices[:, 9] == 102]
                hand = gold[(gold[:, 0] > 0) & (gold[:, 2] > .3)]
                self.assertAlmostEqual(star[:, 1].min(), hand[:, 1].max(), places=5)
                tips = star[star[:, 1] == star[:, 1].min(), :3]
                # Use the actual palm edges, including the inward wrist turn.
                top = np.unique(hand[hand[:, 1] == hand[:, 1].max(), :3], axis=0)
                edges = top[1:] - top[0]
                axes = sorted(edges, key=np.linalg.norm)[:2]
                for edge in axes:
                    along = (tips-top[0]) @ edge / (edge @ edge)
                    self.assertTrue(np.all((along >= 0) & (along <= 1)), frame)
