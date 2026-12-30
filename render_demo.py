"""Render a sample from the repository root, optionally with local dialogue."""
import argparse
import subprocess
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

from engine.audio import ffmpeg, mix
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
    modes.add_argument("--dialogue", type=Path, metavar="DIR",
                       help="Use the voiced physics scene and local WAV clips from DIR")
    options = parser.parse_args()
    width = options.width
    folder = Path(__file__).parent / "examples" / options.example
    variants = run_path(str(folder / "scene.py"))
    if options.variant and options.variant not in variants:
        parser.error(f"{options.example} has no {options.variant} variant")
    with TemporaryDirectory() as scratch:
        soundtrack = None
        if options.dialogue is not None:
            if "dialogue_scene" not in variants:
                parser.error(f"{options.example} has no dialogue scene")
            scene, lines = variants["dialogue_scene"](options.dialogue)
            soundtrack = Path(scratch) / "mix.wav"
            mix(scene, lines, scene.frames(), soundtrack)
            suffix = "-dialogue"
        else:
            scene = variants[options.variant or "scene"]
            suffix = f"-{options.variant}" if options.variant else ""
        output = folder / "out" / f"{options.example}{suffix}.mp4"
        output.parent.mkdir(exist_ok=True)
        render(scene, width, output, soundtrack)
        print(output)


def render(scene, width, output, soundtrack=None):
    renderer = Renderer(scene, width)
    args = [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{width}x{width * 16 // 9}", "-r", str(scene.fps), "-i", "-"]
    if soundtrack is not None:
        args.extend(["-i", str(soundtrack), "-c:a", "aac", "-b:a", "192k"])
    args.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                 "-movflags", "+faststart", str(output)])
    try:
        with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
            for frame in scene.frames():
                encoder.stdin.write(renderer.draw(frame, still=True).tobytes())
        if encoder.returncode:
            raise RuntimeError("FFmpeg failed to encode the demo")
    finally:
        renderer.ctx.release()


if __name__ == "__main__":
    main()
