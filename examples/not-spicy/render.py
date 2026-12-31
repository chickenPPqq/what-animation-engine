"""Render the performance and a labeled contact sheet of the native 3D faces."""
import argparse
from dataclasses import replace
from pathlib import Path
from runpy import run_path

import cv2 as cv
from PIL import Image, ImageDraw

from engine.animation.acting import EXPRESSIONS
from engine.checks import check
from engine.creator import fitting_room, pose
from engine.export import _font, render
from engine.renderer import Renderer
from engine.review import grid, sheet


def gallery(demo, out):
    scene = replace(fitting_room(), shots=[demo["close"]("face",0,4.57,2.48)])
    canvas = Image.new("RGB",(1176,1344),"#101025")
    draw = ImageDraw.Draw(canvas)
    font = _font(28)
    renderer = Renderer(scene, 540)
    try:
        for i, name in enumerate(EXPRESSIONS):
            scene.animate = lambda m,t: pose(m,demo["jet"].look,mood=name,t=t,color=0)
            frame = renderer.draw(0,still=True)
            x,y = 12+(i%4)*291, 12+(i//4)*333
            face = Image.fromarray(cv.cvtColor(frame[210:750],cv.COLOR_BGR2RGB))
            canvas.paste(face.resize((279,279),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+139,y+299),name.title(),font=font,anchor="mm",fill="#FFF1CD")
        canvas.save(out/"Expressions.jpg",quality=96)
    finally:
        renderer.ctx.release()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("stills","draft","preview"), default="stills")
    mode = parser.parse_args().mode
    root = Path(__file__).parent
    demo = run_path(str(root/"scene.py"))
    out = root/"out"/mode
    out.mkdir(exist_ok=True,parents=True)
    scene = demo["scene"]
    if mode == "stills":
        gallery(demo,out)
    renderer = Renderer(scene, 1080 if mode == "preview" else 540, demo["words"])
    try:
        if mode == "stills":
            frames = [5,27,49,56,66,91,121,152,176,207,228,253]
            grid([(str(f),cv.resize(renderer.draw(f,still=True),(198,352),
                                    interpolation=cv.INTER_AREA)) for f in frames],out/"grid.jpg",6)
        else:
            movie = out/"Not-Spicy.mp4"
            plan = replace(demo["plan"], locations=[(0, "studio")],
                           cuts=[(round(s.start*scene.fps),s.name) for s in scene.shots],
                           lens=[(round(m.start*scene.fps),m.kind,m.value,m.duration)
                                 for s in scene.shots for m in s.moves])
            plan.write(out,scene,captions=demo["words"])
            render(renderer,demo["plan"].dialogue,scene.frames(),movie,out/".cache",single_sample=True)
            sheet(movie)
            if not check(renderer,out,movie)["passed"]:
                raise SystemExit(f"Review checks in {out}")
    finally:
        renderer.ctx.release()


if __name__ == "__main__":
    main()
