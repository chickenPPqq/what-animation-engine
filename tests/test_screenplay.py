from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import numpy as np
from scipy.io.wavfile import write

from engine.camera import project
from engine.core import Mesh
from engine.rooftop import stage
from engine.screenplay import compile_script, produce


class ScreenplayTests(unittest.TestCase):
    def test_named_cast_location_changes_and_return(self):
        script = """@cast A robot
@cast B robot coral
@cast C robot violet
@cast Light star
@location garden
@camera A
A: Go!
@location pier
@camera group
@catch C
@wave B
@location garden
@flash
@camera Light
Light [wink]: Hi!"""
        plan = compile_script(script)
        scene = stage(plan)
        self.assertEqual([s.location for s in scene.shots], ["garden", "pier", "garden"])
        self.assertEqual([name for f, name in plan.cuts], ["a", "group", "light"])
        self.assertEqual(plan.beats[1].target, "c")
        self.assertEqual(plan.beats[2].target, "b")
        self.assertEqual(plan.flashes, [plan.cuts[-1][0]])
        for location, material in [("garden", 203), ("pier", 213), ("rooftop", 105)]:
            m = Mesh()
            scene.locations[location](m)
            verts, _ = m.pack()
            self.assertIn(material, verts[:, 9])
            self.assertTrue(np.isfinite(verts).all())
        for frame in [plan.cuts[1][0]-1, plan.cuts[1][0], plan.frames-1]:
            shot = scene.shot(frame)
            self.assertEqual(plan.location_at(frame), shot.location)
            mesh = scene.geometry(frame/30, project(shot.spline(frame/30))[0], shot)
            verts, _ = mesh.pack()
            self.assertTrue({101, 121, 122, 106}.issubset(set(verts[:, 9])))
            # C is the rightmost robot. The star stays in C's inner hand.
            self.assertGreater(mesh.uniforms["burst"][0], 1.)

    def test_named_voice_isolation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root/"line.wav", 24000, np.full(12000, 2200, dtype=np.int16))
            plan = compile_script("@cast Pip robot\n@cast Ruby robot\n@cast Nova star\n"
                                  "Pip <line.wav>: Hey\nRuby <line.wav>: Hi\nNova <line.wav>: Bye", root)
            for beat in plan.beats:
                for name in plan.cast:
                    value = plan.dialogue.opening(name, beat.start+.21)
                    self.assertEqual(value > .9, name == beat.speaker)

    def test_partial_cast(self):
        for script, present, absent in [("@cast Ada robot\n@wave", 101, 106),
                                        ("@cast Skyler star\n@wish", 106, 101)]:
            scene = stage(compile_script(script))
            vertices, _ = scene.geometry(.1, (0, 1, 6), scene.shots[0]).pack()
            self.assertIn(present, vertices[:, 9])
            self.assertNotIn(absent, vertices[:, 9])

    def test_invalid_cast_and_sets(self):
        for bad in ["@location moon", "@cast A robot\n@cast a star", "@cast wide robot",
                    "@cast Bob robot blue", "@cast Bob robot\n@catch", "@cast A star\n@jump A",
                    "@cast A robot\n@cast B robot\n@jump", "Robot: Hi\n@cast A robot",
                    "@cast A star\n@cast B star", "@cast A robot\n@flash", "@wave Nobody"]:
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Line"):
                compile_script(bad+"\n@pause 1")

    def test_edit_and_retime(self):
        script = "Robot [happy]: Hey!\n@camera portrait\nStar [wink]: Hi!"
        plan = compile_script(script)
        longer = compile_script(script.replace("Hey!", "Can I tell you a secret?"))
        self.assertLess(plan.frames, longer.frames)
        self.assertLess(plan.cuts[1][0], longer.cuts[1][0])
        self.assertEqual(plan.captions()[0]["w"], "Hey!")
        self.assertEqual(plan.beats[1].action, "wink")
        self.assertFalse(plan.dialogue.tracks)

    def test_clip_drives_cut_and_mouth(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root/"talk.wav", 24000, np.full(12000, 2200, dtype=np.int16))
            source = "Robot <talk.wav>: Hello!\n@camera portrait\n@pause 1"
            plan = compile_script(source, root)
            self.assertEqual(plan.beats[0].frames, 15)
            self.assertEqual(plan.cuts[1], (20, "portrait"))
            self.assertEqual(plan.frames, 50)
            self.assertGreater(plan.dialogue.opening("robot", .25), .9)
            self.assertEqual(plan.dialogue.opening("star", .25), 0)
            with self.assertRaisesRegex(ValueError, "Line 1"):
                compile_script("Star <missing.wav>: Hi", root)

    def test_errors(self):
        for bad in ["@unknown", "@pause -2", "@pause nan", "@camera sideways",
                    "Star [sad]: Hi", "Robot [dizzy]: Yo", "Robot <../a.wav>: Hey",
                    "Robot: ", "Nobody: Hello!", "@catch\n@catch"]:
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Line"):
                compile_script(bad)
        with self.assertRaises(ValueError):
            compile_script("# no scene")

    def test_plan_only(self):
        with TemporaryDirectory() as tmp:
            script = Path(tmp)/"sample.txt"
            script.write_text("@camera portrait\nStar: Hi!\n@catch\n@wish", encoding="utf-8")
            produce(script, None, "draft", 540, True, False)
            folder = Path(tmp)/"out/sample/plan"
            data = json.loads((folder/"timeline.json").read_text())
            self.assertEqual(data["shots"][-1]["camera"], "sky")
            self.assertIn("spark", [item["effect"] for item in data["sounds"]])
            self.assertIn("00:00:00,067", (folder/"captions.srt").read_text())
            self.assertFalse((folder/"movie.mp4").exists())

    def test_stage_geometry(self):
        for name in ("one-wish", "hello", "wish-trip"):
            script = Path(__file__).resolve().parents[1]/"examples/scripts"/(name+".txt")
            plan = compile_script(script.read_text("utf-8"))
            scene = stage(plan)
            self.assertEqual(len(scene.frames()), plan.frames)
            for frame in list(scene.frames()[::5])+[plan.frames-1]:
                shot = scene.shot(frame)
                t = frame/scene.fps
                eye, _, _, vp, _ = project(shot.spline(t))
                mesh = scene.geometry(t, eye, shot)
                vertices, _ = mesh.pack()
                self.assertTrue(np.isfinite(vertices).all())
                star = vertices[vertices[:, 9] == 106, :3]
                clip = star @ vp[:, :3].T + vp[:, 3]
                self.assertTrue(np.all(abs(clip[:, :2]) < clip[:, 3:]), (name, frame))
