import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from engine.camera import Move, Shot, metrics, project, shoulder
from engine.rooftop import stage
from engine.screenplay import compile_script


def rig(*moves):
    view = ((0, 2, 6), (0, 2, 0), 50)
    return Shot("test", 0, [(0, *view), (2, *view)], moves=moves)


class CinematicCameraTests(unittest.TestCase):
    def test_snap_changes_magnification_and_dolly_changes_parallax(self):
        shot = rig(Move("snap", .2, .4, 2), Move("dolly", .8, .5, 2))
        a, b, c = [project(shot.spline(t)) for t in (0., .7, 1.5)]
        np.testing.assert_allclose(a[0], b[0])
        self.assertAlmostEqual(a[2], 2*b[2])
        self.assertAlmostEqual(c[2], b[2])
        np.testing.assert_allclose(c[0], [0, 2, 4])
        self.assertAlmostEqual(c[4], 4)
        self.assertAlmostEqual(metrics(shot, np.arange(60)/30)["distance_H"], 2)

    def test_focus_does_not_move_the_camera_or_shadow_anchor(self):
        shot = rig(Move("focus", .5, 1., 2))
        np.testing.assert_array_equal(shot.spline(.83), rig().spline(.83))
        self.assertEqual([shot.focus_at(t, 6.) for t in [0, 1, 2]], [6, 4, 2])

    def test_whip_and_shake_are_seekable_and_settle(self):
        shot = rig(Move("whip", .3, .5, (2, 2, 0)), Move("shake", .9, .6, 1.))
        a = shot.spline(1.06)
        np.testing.assert_allclose(shot.spline([1.9, .1, 1.06])[2], a)
        self.assertGreater(abs(a[4]), .001)
        end = shot.spline(2)
        np.testing.assert_allclose(end[:3]+end[3:6]*end[6], [2, 2, 0], atol=1e-7)
        self.assertAlmostEqual(end[8], 0.)

    def test_screenplay_cuts_reset_lens_and_keep_timing(self):
        script = "@cast Jet human jet\n@cast Ivy human ivy\n@shoulder Jet Ivy\n@pause 1\n"
        plan = compile_script(script+"@camera Jet\n@lens snap 1.5 .3\n@lens whip Ivy .4\n"
                             "@pause 1\n@camera group\n@pause 1")
        scene = stage(plan)
        a, b, c = scene.shots
        self.assertEqual(plan.frames, 90)
        self.assertEqual(a.moves, ())
        self.assertGreater(a.aperture, 1.)
        self.assertEqual([x.start for x in b.moves], [1., 1.])
        self.assertEqual(c.moves, ())
        with TemporaryDirectory() as tmp:
            plan.write(Path(tmp), scene)
            data = json.loads((Path(tmp)/"timeline.json").read_text())
            self.assertEqual(data["lens"][1], [30,"whip","ivy",.4])

    def test_reject_invalid_directions_before_render(self):
        for cmd in ("@lens zoom 1 .4", "@lens focus nan .5", "@lens snap 0 .5",
                    "@lens shake 4 .4", "@lens whip Star .2", "@lens dolly 1 .01",
                    "@shoulder Robot Robot", "@shoulder Robot Star"):
            with self.subTest(cmd=cmd), self.assertRaises(ValueError):
                compile_script(cmd+"\n@pause 1")
        with self.assertRaises(ValueError):
            rig(Move("dolly", 0, .4, 6.))
        with self.assertRaises(ValueError):
            shoulder((0,0,0),(0,1,0))
