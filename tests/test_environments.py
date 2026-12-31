import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from engine.core import Mesh
from engine.environments.layout import DEFAULTS, ITEMS, Item, Layout, furniture
from engine.rooftop import stage
from engine.screenplay import compile_script


class EnvironmentTests(unittest.TestCase):
    def test_declaration_round_trip(self):
        for layout in DEFAULTS.values():
            plan = compile_script(layout.lines("room")+"\n@location room\n@pause 1")
            self.assertEqual(plan.layouts["room"], layout)
            self.assertEqual(plan.location_at(0), "room")

    def test_custom_sets_and_revisit(self):
        source = """@set lab classroom day empty
@place lab lamp 1.25 -2 90
@set other classroom night
@location lab
@camera establish
@pause 1
@location other
@pause 1
@location lab
@pause 1"""
        plan = compile_script(source)
        scene = stage(plan)
        self.assertEqual(plan.layouts["lab"].items, (Item("lamp",1.25,-2,90),))
        self.assertEqual(plan.layouts["other"].items, DEFAULTS["classroom"].items)
        for f,mode in ((0,0.),(31,2.),(60,0.)):
            mesh = scene.geometry(f/30,(0,1,6),scene.shot(f))
            self.assertEqual(mesh.uniforms["setTime"],mode)
        with TemporaryDirectory() as tmp:
            plan.write(Path(tmp),scene)
            data = json.loads((Path(tmp)/"timeline.json").read_text("utf-8"))
            self.assertEqual(data["sets"]["lab"]["items"][0]["angle"],90)
            self.assertEqual([s["location"] for s in data["shots"]],["lab","other","lab"])

    def test_template_mesh_and_rotation(self):
        for key,layout in DEFAULTS.items():
            scene = stage(compile_script(f"@location {key}\n@pause 1"))
            mesh = Mesh()
            scene.locations[key](mesh)
            vertices, indices = mesh.pack()
            self.assertTrue(np.isfinite(vertices).all())
            self.assertLess(indices.max(),len(vertices))
        for key in ITEMS:
            a,b = Mesh(),Mesh()
            furniture(a,Item(key,0,0))
            furniture(b,Item(key,1,2,90))
            p,q = a.pack()[0],b.pack()[0]
            np.testing.assert_allclose(q[:,0],1+p[:,2],atol=1.e-5)
            np.testing.assert_allclose(q[:,2],2-p[:,0],atol=1.e-5)

    def test_bad_layout(self):
        for line in ["@set room hall day", "@set pier home day", "@set room home noon",
                     "@place room desk 0 0", "@pause 1\n@set a home sunset",
                     "@set a home day\n@place a lamp nan -1",
                     "@set a street day\n@place a bench 1 1 40",
                     "@set a home day\n@place a desk 9 -3",
                     "@set a street night\n@place a vehicle 0 0",
                     "@set a street night empty"+"\n@place a cone 1 1"*65]:
            with self.subTest(line=line), self.assertRaisesRegex(ValueError,"Line"):
                compile_script(line+"\n@pause 1")

    def test_script(self):
        path = Path(__file__).resolve().parents[1]/"examples/scripts/after-school.txt"
        plan = compile_script(path.read_text("utf-8"))
        self.assertEqual([p.theme for p in plan.layouts.values()],["classroom","street","home"])
        self.assertEqual(len(plan.cuts),6)
        self.assertEqual(plan.frames,269)
