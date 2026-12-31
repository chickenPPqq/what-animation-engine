from pathlib import Path
import unittest

import numpy as np

from engine.animation.performance import body_at, stride
from engine.animation.props import Props
from engine.core import V
from engine.rooftop import stage
from engine.screenplay import compile_script


class MotionTests(unittest.TestCase):
    def test_planted_feet_and_flight(self):
        for run in (True, False):
            for count in (2, 3, 8, 15, 16):
                for height in (.9, 1.1):
                    previous = [None, None]
                    flight = False
                    for phase in np.linspace(0., count, count*50+1):
                        body = stride(count, phase, run, height)
                        flight |= all(f.lift > .001 for f in body.feet)
                        for i, foot in enumerate(body.feet):
                            z = foot.forward+body.z
                            if not foot.lift and previous[i] is not None:
                                self.assertAlmostEqual(previous[i], z)
                            previous[i] = z if not foot.lift else None
                    self.assertEqual(flight, run)
                    for foot in body.feet:
                        self.assertAlmostEqual(foot.forward, 0)
                        self.assertEqual(foot.lift, 0)

    def test_sit_and_travel(self):
        plan = compile_script("@cast A human\n@walk A 3\n@sit A\n@pause 1\n@stand A\n@run A 4")
        pose = lambda t: body_at(plan.beats, "a", t, 1.)
        self.assertEqual(pose(plan.beats[2].start+.5).seat, 1.)
        self.assertEqual(pose(20).seat, 0.)
        self.assertAlmostEqual(pose(20).z, 0.)
        for beat in plan.beats:
            self.assertAlmostEqual(pose(beat.end-1e-6).z, pose(beat.end+1e-6).z)

    def test_invalid_actions(self):
        for action in ("@sit A\n@jump A", "@sit A\n@run A 4", "@stand A", "@give A B",
                       "@walk A 1", "@run A 17", "@pickup B\n@open A", "@pickup B\n@pickup A",
                       "@pickup A\n@open A\n@open A", "@walk R 4", "@pickup B\n@give B A\n@run A 5"):
            with self.subTest(action=action), self.assertRaisesRegex(ValueError, "Line"):
                compile_script("@cast A human\n@cast B human\n@cast R robot\n"+action)

    def test_handoff_and_random_access(self):
        source = Path(__file__).resolve().parents[1]/"examples/scripts/special-delivery.txt"
        plan = compile_script(source.read_text("utf-8"))
        scene = stage(plan)
        event = next(b for b in plan.beats if b.action == "give")
        props = Props(plan, {"jet": -.995, "ivy": .995})
        meshes = []
        for phase in (.51, 1.2, .51):
            t = event.start+(event.end-event.start)*phase
            mesh = scene.geometry(t, V(0,2,7), scene.shot(int(t*30)))
            meshes.append(mesh.pack()[0])
            bodies = {key: body_at(plan.beats, key, t, role.look.height)
                      for key, role in plan.cast.items()}
            grips = props.draw(mesh, t, bodies, event)
            if phase < 1:
                self.assertEqual(grips["jet"][2], 1.)
                self.assertEqual(grips["ivy"][2], 1.)
                self.assertTrue(np.allclose(grips["ivy"][1]-grips["jet"][1], [.312, 0, 0]))
            else:
                self.assertEqual(list(grips), ["ivy"])
        np.testing.assert_array_equal(meshes[0], meshes[2])
        self.assertEqual(sum(cue in ("shoe", "sprint") for _, cue in scene.cues), 13)
