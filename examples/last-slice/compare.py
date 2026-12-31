"""Build the synchronized review from two completed portrait renders."""
from pathlib import Path
import subprocess

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw

from engine.audio import ffmpeg
from engine.export import _font
from engine.review import sheet


NOTES = [(0, "Rack focus"), (1.4, "Over the shoulder"), (2.1, "Snap zoom"),
         (2.73, "Whip pan"), (3.16, "Snap zoom"), (3.73, "Low angle"),
         (4.46, "Dolly out"), (5.7, "Impact shake"), (6.23, "Snap zoom"),
         (6.77, "Tilt up"), (7.33, "Follow the slice"), (8.52, "Dolly in")]


def board(note):
    canvas = Image.new("RGB", (1440,1440), "#161329")
    draw = ImageDraw.Draw(canvas)
    draw.text((29,40), "THE LAST SLICE", font=_font(53), fill="#ffcf52", anchor="lm")
    draw.text((1410,42), "WHAT Animation Engine   /   v1.5.0",
              font=_font(31), fill="#ddd9fa", anchor="rm")
    for x, name, text, accent in [(12, "BEFORE", "Static wide", "#d5ccef"),
                                  (726, "AFTER", note, "#58efcd")]:
        draw.rounded_rectangle((x+12,1351,x+205,1410), radius=15, fill=accent)
        draw.text((x+108,1378), name, font=_font(35), anchor="mm", fill="#161329")
        draw.text((x+233,1378), text, font=_font(41), fill="white", anchor="lm")
    return cv.cvtColor(np.asarray(canvas), cv.COLOR_RGB2BGR)


def main():
    root = Path(__file__).parent/"out"/"preview"
    movies = [root/name/"movie.mp4" for name in ("before","after")]
    dest = root/"The-Last-Slice-Before-After.mp4"
    caps = [cv.VideoCapture(str(path)) for path in movies]
    try:
        count = round(caps[0].get(cv.CAP_PROP_FRAME_COUNT))
        if not count or any(cap.get(cv.CAP_PROP_FPS) != 30 or
                            cap.get(cv.CAP_PROP_FRAME_COUNT) != count for cap in caps):
            raise ValueError("Expected matching 30 fps renders")
        cmd = [ffmpeg(), "-loglevel","error","-y","-f","rawvideo","-s","1440x1440",
               "-pix_fmt","bgr24","-r","30","-i","-", "-i",str(movies[1]),
               "-map","0:v","-map","1:a","-c:v","libx264","-preset","fast","-crf","16",
               "-vf","scale=out_color_matrix=bt709,format=yuv420p","-colorspace","bt709",
               "-color_primaries","bt709","-color_trc","bt709","-c:a","copy",
               "-movflags","+faststart", str(dest)]
        cards = {round(t*30): board(title) for t,title in NOTES}
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for frame in range(count):
                if frame in cards:
                    canvas = cards[frame]
                for x,cap in zip((12,726),caps):
                    ok,img = cap.read()
                    if not ok:
                        raise ValueError(f"Missing frame {frame}")
                    canvas[84:1332,x:x+702] = cv.resize(img,(702,1248),interpolation=cv.INTER_AREA)
                canvas[-7:,:round(1440*(frame+1)/count)] = (82,207,255)
                if frame == 74:
                    cv.imwrite(str(root/"Comparison.jpg"), cv.resize(canvas,(900,900),interpolation=cv.INTER_AREA))
                pipe.stdin.write(canvas.tobytes())
            pipe.stdin.close()
            if pipe.wait():
                raise RuntimeError("Comparison encoding failed")
        sheet(dest)
    finally:
        for cap in caps:
            cap.release()


if __name__ == "__main__":
    main()
