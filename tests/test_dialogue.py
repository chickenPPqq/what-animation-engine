import unittest
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io.wavfile import read, write

from engine.animation.acting import expression
from engine.audio import mix
from engine.audio.dialogue import Dialogue
from engine.core import V


def tone(rate, seconds):
    t = np.arange(round(rate*seconds))/rate
    return .25*np.sin(2*np.pi*340*t)


class DialogueTests(unittest.TestCase):
    def test_independent_speakers_and_silence(self):
        lines = Dialogue(1.)
        lines.add("one", .1, tone(lines.rate, .2))
        lines.add("two", .6, tone(lines.rate, .2))
        self.assertGreater(lines.opening("one", .21), .9)
        self.assertEqual(lines.opening("two", .21), 0)
        self.assertGreater(lines.opening("two", .71), .9)
        for t in [-1., 0., .45, .71, 1., 2.]:
            self.assertEqual(lines.opening("one", t), 0)
        self.assertEqual(lines.opening("other", .2), 0)

    def test_offsets_overlap_and_cache(self):
        lines = Dialogue(.93)
        lines.add("a", .1, np.ones(2400), gain=.2)
        self.assertEqual(lines.opening("a", .5), 0)
        lines.add("a", .45, np.ones(4800), gain=.3)
        lines.add("b", .45, np.ones(4800), gain=.2)
        self.assertGreater(lines.opening("a", .5), .9)
        mono = lines.mono()
        self.assertEqual(mono[4799], 0.)
        self.assertAlmostEqual(mono[4800], .2)
        self.assertAlmostEqual(mono[21600], .5)
        self.assertEqual(mono[26400], 0.)

    def test_invalid_tracks(self):
        lines = Dialogue(1.)
        for start, samples in [(-1., [1]), (1., [1]), (0., []), (0., [np.nan]), (0., [[1, 2]])]:
            with self.subTest(start=start), self.assertRaises(ValueError):
                lines.add("a", start, samples)
        lines.add("a", 0., np.zeros(48000))
        self.assertEqual(lines.opening("a", .25), 0.)

    def test_speaking_preserves_brows(self):
        face = expression("guilty")
        self.assertEqual(face.speaking(.9).brow, face.brow)
        self.assertGreater(face.speaking(.9).mouth_height, face.speaking(.2).mouth_height)
        with self.assertRaises(ValueError):
            face.speaking(1.1)

    def test_demo_decode_mix_and_pose(self):
        demo = run_path(str(Path(__file__).resolve().parents[1] / "examples/star-catch/scene.py"))
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("catch", "wait", "gotcha", "wish"):
                wave = tone(24000, .34)
                write(folder / f"{name}.wav", 24000, (wave*32767).astype("int16"))
            scene, lines = demo["dialogue_scene"](folder)
            self.assertEqual(scene.frames(), demo["physics"].frames())
            self.assertGreater(lines.opening("robot", 1.), .9)
            self.assertEqual(lines.opening("star", 1.), 0.)
            self.assertEqual(lines.opening("robot", demo["CONTACT"]), 0.)
            for frame in (5, 30, 69, 82, 110):
                geom = scene.geometry(frame/scene.fps, V(0, 2, 6), scene.shot(frame))
                self.assertTrue(np.isfinite(geom.pack()[0]).all())
            mix(scene, lines, scene.frames(), folder / "mix.wav")
            sr, pcm = read(folder / "mix.wav")
            self.assertEqual(sr, 48000)
            self.assertEqual(pcm.shape, (240000, 2))
            self.assertLess(np.abs(pcm.astype(float)).max(), 32767)
            # The impact remains audible during a gap in both voice tracks.
            self.assertGreater(np.max(np.abs(pcm[109440:111840])), 1000)
