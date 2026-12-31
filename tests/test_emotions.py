import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from engine.animation.acting import EXPRESSIONS, expression
from engine.animation.emotions import Emotion, emotion_at
from engine.characters.human import Human
from engine.core import V
from engine.rooftop import stage
from engine.screenplay import compile_script


class EmotionTests(unittest.TestCase):
    def test_character_creator_round_trip(self):
        from engine.characters.human import PRESETS
        try:
            from engine.creator_ui import preview_script, read_character, saved_mood
        except ImportError as exc:
            if exc.name not in ("tkinter", "_tkinter"):
                raise
            self.skipTest("Optional Tk support unavailable")
        source = preview_script("Jet", PRESETS["jet"], "embarrassed")
        self.assertEqual(read_character(source), ("Jet", PRESETS["jet"]))
        self.assertEqual(saved_mood(source, "Jet"), "embarrassed")
        self.assertEqual(compile_script(source).emotions["jet"][0].name, "embarrassed")

    def test_distinct_poses_and_lip_sync(self):
        self.assertEqual(len(set(map(expression, EXPRESSIONS))), 16)
        for name in EXPRESSIONS:
            mood = expression(name)
            mouth = mood.speaking(.93)
            for attribute in ("brow", "asymmetry", "wink", "tears", "sweat", "blush"):
                self.assertEqual(getattr(mouth, attribute), getattr(mood, attribute))

    def test_interrupt_fade_and_seek_back(self):
        track = [Emotion("a",0,"angry",1), Emotion("a",.5,"laughing",1)]
        half = expression("neutral").blend("angry",.5)
        self.assertEqual(emotion_at(track,2), expression("laughing"))
        self.assertEqual(emotion_at(track,.5),half)
        self.assertEqual(emotion_at(track,1),half.blend("laughing",.5))
        self.assertEqual(emotion_at(track,-.5), expression("neutral"))

    def test_per_actor_strength_cuts_reset_and_timeline(self):
        source = ("@cast Jet human jet\n@cast Ivy human ivy\n@emotion Jet wink 0\n"
                  "@emotion Jet crying 0 0.6\n@emotion Ivy suspicious .2\n"
                  "@pause 1\n@camera Ivy\n@pause 1\n@emotion Jet reset .4\n@pause 1")
        plan = compile_script(source)
        self.assertEqual(plan.frames,90)
        jet = plan.emotions["jet"]
        self.assertEqual(len(jet),2)
        self.assertAlmostEqual(emotion_at(jet,1.6).tears,.6)
        self.assertEqual(emotion_at(jet,2.9,"happy"), expression("happy"))
        self.assertEqual(emotion_at(plan.emotions["ivy"],2.9),expression("suspicious"))
        with TemporaryDirectory() as folder:
            plan.write(Path(folder),stage(plan))
            data = json.loads((Path(folder)/"timeline.json").read_text())
            self.assertEqual(data["emotions"]["jet"][1]["start"],2.)

    def test_listener_mouth_and_recorded_line(self):
        script = ("@cast Jet human jet\n@cast Ivy human ivy\n@emotion Jet terrified 0\n"
                  "Ivy: Oops.\nJet: Help!")
        pcm = np.sin(np.arange(24000)*.1)
        plan = compile_script(script, recordings=[pcm,pcm])
        scene = stage(plan)
        original = Human.draw
        poses = []
        def capture(actor, *args, **kwargs):
            poses.append(kwargs["expression"])
            return original(actor,*args,**kwargs)
        with patch.object(Human,"draw",capture):
            for beat in plan.beats:
                scene.geometry(beat.start+.25,V(0,2,5),scene.shots[0])
        self.assertEqual(poses[0],expression("terrified"))
        self.assertNotEqual(poses[2].mouth_height,poses[0].mouth_height)
        self.assertEqual(poses[2].sweat,poses[0].sweat)

    def test_bad_cues_are_rejected(self):
        for arg in ("Jet missing","Jet angry nan","Jet angry -1","Jet nervous .1 inf",
                    "Jet sad 2 2","Jet reset .1 .5","Ivy smug","Jet","Jet wink .1 0 2"):
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                compile_script("@cast Jet human jet\n@emotion "+arg+"\n@pause 1")
        with self.assertRaises(ValueError):
            compile_script("@pause 1\n@emotion Robot smug")
