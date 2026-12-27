"""Render the silent, four-second sample from the repository root."""
import subprocess
from pathlib import Path
from runpy import run_path

from engine.audio import ffmpeg
from engine.renderer import Renderer


def main():
    folder = Path(__file__).parent / "examples" / "block-walk"
    scene = run_path(str(folder / "scene.py"))["scene"]
    output = folder / "out" / "block-walk.mp4"
    output.parent.mkdir(exist_ok=True)
    renderer = Renderer(scene, 540)
    args = [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", "540x960", "-r", str(scene.fps), "-i", "-", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", "-crf", "16", "-movflags", "+faststart", str(output)]
    try:
        with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
            for frame in scene.frames():
                encoder.stdin.write(renderer.draw(frame, still=True).tobytes())
        if encoder.returncode:
            raise RuntimeError("FFmpeg failed to encode the demo")
    finally:
        renderer.ctx.release()
    print(output)


if __name__ == "__main__":
    main()
