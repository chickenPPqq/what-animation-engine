from dataclasses import replace
import unittest

import numpy as np

from engine.characters.human import CHOICES, PRESETS, Human, Look
from engine.core import Mesh, V
from engine.rooftop import stage
from engine.screenplay import compile_script


class CharacterTests(unittest.TestCase):
    def test_cast_export(self):
        for style in PRESETS.values():
            look = replace(style, height=.93, dye="452ea1", top="ff4400")
            script = look.declaration("Mica")+"\nMica [angry]: Hey!\n@wave Mica"
            plan = compile_script(script)
            self.assertEqual(plan.cast["mica"].look, look)
            self.assertEqual(plan.beats[-1].target, "mica")

    def test_preset_overrides(self):
        source = "@cast May human ivy gear=cap build=broad\n@jump May"
        self.assertEqual(compile_script(source).cast["may"].look,
                         replace(PRESETS["ivy"], gear="cap", build="broad"))

    def test_invalid_looks(self):
        for options in ["fake", "hair=unknown", "top=12345", "skin=1234567",
                        "height=nan", "height=1.2", "gear=none gear=cap", "other=yes"]:
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, "Line 1"):
                compile_script(f"@cast M human {options}\n@jump")
        with self.assertRaisesRegex(ValueError, "Line 4"):
            compile_script("@cast A human\n@cast B robot\n@cast C human\n@cast D human\n@pause 1")

    def test_mesh_options(self):
        for key, choices in CHOICES.items():
            for option in choices:
                mesh = Mesh()
                Human(replace(Look(), **{key: option})).draw(mesh, V(0, 0, 0), yaw=.7)
                v, indices = mesh.pack()
                self.assertTrue(np.isfinite(v).all())
                self.assertLess(indices.max(), len(v))
                self.assertAlmostEqual(v[:, 1].min(), 0, places=5)

    def test_catch_is_continuous_on_both_sides(self):
        for height, build, index in [(.9, "slim", 0), (1.1, "broad", 1)]:
            actors = ["@cast Bee robot", "@cast Star star"]
            actors.insert(index, f"@cast M human height={height} build={build}")
            source = "\n".join(actors+["@catch M", "@location pier", "@wave Bee"])
            scene = stage(compile_script(source))
            def center(t):
                return np.asarray(scene.geometry(t, V(0, 1, 6), scene.shot(int(t*30))).uniforms["burst"])
            self.assertLess(np.linalg.norm(center(.69999)-center(.70001)), .001)
            self.assertTrue(np.isfinite(center(1.42)).all())
