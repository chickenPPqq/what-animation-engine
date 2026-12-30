"""Render a silent sample from the repository root."""
import argparse
import subprocess
from pathlib import Path
from runpy import run_path

from engine.audio import ffmpeg
from engine.renderer import Renderer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", choices=("block-walk", "block-garden", "star-catch"),
                        default="block-walk")
    parser.add_argument("--width", type=int, choices=(540, 1080, 2160), default=540)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--cinematic", dest="variant", action="store_const", const="cinematic",
                       help="Use the example's cinematic lighting rig")
    modes.add_argument("--physics", dest="variant", action="store_const", const="physics",
                       help="Use cinematic lighting, a spring catch and bouncing sparks")
    options = parser.parse_args()
    width = options.width
    folder = Path(__file__).parent / "examples" / options.example
    variants = run_path(str(folder / "scene.py"))
    if options.variant and options.variant not in variants:
        parser.error(f"{options.example} has no {options.variant} variant")
    scene = variants[options.variant or "scene"]
    suffix = f"-{options.variant}" if options.variant else ""
    output = folder / "out" / f"{options.example}{suffix}.mp4"
    output.parent.mkdir(exist_ok=True)
    renderer = Renderer(scene, width)
    args = [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{width}x{width * 16 // 9}", "-r", str(scene.fps), "-i", "-", "-c:v", "libx264",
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
