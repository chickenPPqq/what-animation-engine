"""Render a character selection reel with a small animated wardrobe legend."""
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .audio.dialogue import Dialogue
from .core import ease
from .creator import showcase
from .export import _font, render
from .renderer import Renderer
from .review import sheet


@lru_cache(8)
def legend(name, label, colors):
    image = Image.new("RGBA", (960, 163))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((2, 2, 956, 160), 54, fill="#101327", outline="#414463", width=4)
    draw.text((51, 80), name, font=_font(72), fill="white", anchor="lm")
    draw.rounded_rectangle((237, 39, 241, 123), 2, fill="#555876")
    draw.text((285, 80), label, font=_font(44 if len(label)>12 else 50), fill="#deddf0", anchor="lm")
    for i, color in enumerate(colors):
        x = 713+i*66
        draw.ellipse((x, 51, x+58, 109), fill="#"+color, outline="#ffffff", width=3)
    return np.asarray(image)


class WardrobeRenderer(Renderer):
    def __init__(self, scene, width, looks):
        super().__init__(scene, width)
        self.looks = looks

    def draw(self, f, still=False):
        frame = super().draw(f, still)
        t = f/self.scene.fps
        start, look, label = next(row for row in reversed(self.looks) if t >= row[0])
        if t >= 8.6:
            start, name, label = 8.6, "1.1", "Character Creator"
            colors = ("ff991b", "ff678b", "8950ec")
        else:
            name = "Jet" if t < 3.8 else label
            if name in ("Ivy", "Sol"):
                label = "Overalls" if name == "Ivy" else "Hoodie"
            colors = (look.top, look.pants, look.accent)
        w = int(self.w*.84)
        h = round(w*163/960)
        tile = cv2.resize(legend(name, label, colors), (w, h), interpolation=cv2.INTER_AREA)
        y = int(self.h*(.876+.022*(1-ease(0., .16, t-start))))
        x = (self.w-w)//2
        area = frame[y:y+h, x:x+w]
        area[:] = area+tile[:, :, 3:]/255.*(tile[:, :, 2::-1].astype(float)-area)
        return frame


def render_demo(folder, width):
    scene, looks = showcase()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/"Character-Creator.mp4"
    renderer = WardrobeRenderer(scene, width, looks)
    try:
        render(renderer, Dialogue(scene.length), scene.frames(), path, folder/".cache",
               single_sample=width != 2160)
    finally:
        renderer.ctx.release()
    sheet(path)
