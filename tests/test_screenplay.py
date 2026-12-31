from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import numpy as np
from scipy.io.wavfile import write

from engine.camera import project
from engine.rooftop import stage
from engine.screenplay import compile_script, produce


class ScreenplayTests(unittest.TestCase):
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
        for name in ("one-wish", "hello"):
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
