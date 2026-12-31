"""Run from the repository root with python -m examples.last-slice.render."""
import argparse
from pathlib import Path
from runpy import run_path

import cv2 as cv

from engine.audio.dialogue import Dialogue
from engine.checks import check
from engine.export import render
from engine.renderer import Renderer
from engine.review import grid, sheet


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("stills","draft","preview","check"), default="stills")
    parser.add_argument("--only", choices=("before","after"))
    args = parser.parse_args()
    root = Path(__file__).parent
    scenes = run_path(str(root/"scene.py"))["scene"]
    for name, scene in scenes.items():
        if args.only and name != args.only:
            continue
        quality = "preview" if args.mode == "check" else args.mode
        folder = root/"out"/quality/name
        folder.mkdir(exist_ok=True, parents=True)
        movie = folder/"movie.mp4"
        renderer = Renderer(scene, 1080 if args.mode == "preview" else 540)
        try:
            if args.mode == "stills":
                times = [.05,.6,1.17,1.76,2.47,3.41,3.94,4.48,5.23,5.93,6.47,6.88,7.36,7.99,9.3]
                grid([(str(t),cv.resize(renderer.draw(round(t*30),still=True),
                                         (216,384),interpolation=cv.INTER_AREA)) for t in times],
                     folder/"grid.jpg")
            elif args.mode == "check":
                if not check(renderer,folder,movie)["passed"]:
                    raise SystemExit(f"Check {folder}")
            else:
                render(renderer, Dialogue(scene.length), scene.frames(), movie, folder/".cache",
                       single_sample=True)
                sheet(movie)
        finally:
            renderer.ctx.release()


if __name__ == "__main__":
    main()
