import argparse
import importlib
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path


def doctor():
    ok = True

    def report(item, success, detail, optional=False):
        nonlocal ok
        if not optional:
            ok &= success
        print(f"{item:<22} {'PASS' if success else 'WARN' if optional else 'FAIL':<5} {detail}")

    report("Python >= 3.10", sys.version_info >= (3, 10), sys.version.split()[0])
    for name in ("moderngl", "numpy", "scipy", "cv2", "PIL", "imageio_ffmpeg", "dotenv"):
        try:
            report(name, True, getattr(importlib.import_module(name), "__version__", "imported"))
        except Exception as e:
            report(name, False, e)
    try:
        import moderngl

        ctx = moderngl.create_standalone_context(require=330)
        report("OpenGL >= 3.3", True, ctx.info["GL_VERSION"] + " | " + ctx.info["GL_RENDERER"])
        ctx.release()
    except Exception as e:
        report("OpenGL >= 3.3", False, e)
    try:
        from .audio import ffmpeg

        exe = ffmpeg()
        subprocess.run([exe, "-version"], stdout=subprocess.DEVNULL, check=True)
        report("FFmpeg", True, exe)
    except Exception as e:
        report("FFmpeg", False, e)
    try:
        from .voice import key

        found = bool(key())
        report("ELEVENLABS_API_KEY", found, "present" if found else "optional for bundled examples", True)
    except ImportError as e:
        report("ELEVENLABS_API_KEY", False, e, True)
    return int(not ok)


def main():
    parser = argparse.ArgumentParser(prog="python -m engine")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("builder", help="Open the local 3D environment editor")
    sub.add_parser("voices")
    sub.add_parser("sheet").add_argument("video", type=Path)
    sizes = {"draft": 540, "preview": 1080, "final": 2160}
    eleven = sub.add_parser("eleven", help="Estimate, generate or reuse ElevenLabs audio for a screenplay")
    eleven.add_argument("file", type=Path)
    eleven.add_argument("--config", required=True, type=Path, help="Voice and sound effect mapping JSON")
    eleven.add_argument("--clips", type=Path, help="Reuse matching local recordings and effect files")
    eleven.add_argument("--generate", action="store_true", help="Allow paid requests for missing assets")
    eleven.add_argument("--max-credits", type=int, help="Reject batches above this estimated cost")
    output = eleven.add_mutually_exclusive_group()
    output.add_argument("--mix", action="store_true", help="Write a local stereo WAV for listening")
    output.add_argument("--render", choices=sizes, help="Render a movie with the resulting tracks")
    creator = sub.add_parser("creator", help="Open the local 3D character editor")
    creator.add_argument("--demo", type=Path, help="Render a showcase into this directory instead")
    creator.add_argument("--quality", choices=sizes, default="draft")
    script = sub.add_parser("script", help="Turn a screenplay into a portrait movie")
    script.add_argument("file", type=Path)
    script.add_argument("--voices", type=Path, help="Directory of local audio clips")
    script.add_argument("--quality", choices=sizes, default="draft")
    script.add_argument("--plan", action="store_true", help="Write timeline and subtitles only")
    script.add_argument("--no-captions", action="store_true")
    for cmd in ("new", "voice", "still", "render", "check"):
        p = sub.add_parser(cmd)
        p.add_argument("dir", type=Path)
        if cmd == "new":
            p.add_argument(
                "--from",
                dest="template",
                default="quick-test",
                choices=["quick-test", "character-swap", "avalanche"],
            )
        elif cmd == "voice":
            p.add_argument("--text", type=Path)
            p.add_argument("--audio", type=Path, help="Send a recording to ElevenLabs for word times")
            p.add_argument("--voice", default="TX3LPaxmHKxFdv7VOQHJ")
            p.add_argument("--model", default="eleven_multilingual_v2")
            p.add_argument("--speed", type=float, default=1.0)
        elif cmd == "still":
            p.add_argument("--at", required=True, nargs="+", type=float)
        elif cmd == "render":
            p.add_argument("--quality", choices=sizes, default="draft")
            p.add_argument("--shot")
        else:
            p.add_argument("--video", type=Path)
    args = parser.parse_args()
    cmd = args.command
    if cmd == "doctor":
        return doctor()
    if cmd == "eleven":
        from .eleven import prepare
        prepare(args.file, args.config, clips=args.clips, generate=args.generate,
                limit=args.max_credits, mix_only=args.mix, quality=args.render,
                width=sizes.get(args.render))
        return 0
    if cmd == "builder":
        from .builder_ui import open_editor
        open_editor()
        return 0
    if cmd == "creator":
        if args.demo:
            from .creator_demo import render_demo
            render_demo(args.demo, sizes[args.quality])
        else:
            from .creator_ui import open_editor
            open_editor()
        return 0
    if cmd == "script":
        from .screenplay import produce
        produce(args.file, args.voices, args.quality, sizes[args.quality], args.plan, args.no_captions)
        return 0
    from .review import grid, save, sheet
    from .voice import _validate, synthesize, transcribe, voices

    if cmd == "voices":
        for ident, name in voices():
            print(ident, name)
        return 0
    if cmd == "sheet":
        sheet(args.video)
        return 0
    folder = args.dir
    if cmd == "new":
        src = Path(__file__).resolve().parents[1] / "examples" / args.template
        folder.mkdir(parents=True, exist_ok=True)
        if (folder / "scene.py").exists():
            raise ValueError("Destination already has a scene.py")
        has_voice = any((folder / f).exists() for f in ("voice.mp3", "words.json"))
        for f in src.iterdir():
            include = (
                f.name in ("scene.py", "story.md", "brief.md")
                or f.suffix == ".glsl"
                or (not has_voice and f.name in ("voice.mp3", "words.json"))
            )
            if include and not (folder / f.name).exists():
                shutil.copyfile(f, folder / f.name)
        print(folder)
        return 0
    if cmd == "voice":
        text = args.text.read_text(encoding="utf-8-sig") if args.text else None
        if args.audio:
            transcribe(folder, args.audio, text)
        elif text:
            synthesize(folder, text, args.voice, args.model, args.speed)
        else:
            parser.error("voice needs --text or --audio")
        return 0
    import cv2 as cv

    from .export import render
    from .renderer import Renderer

    scene = runpy.run_path(str(folder / "scene.py"))["scene"]
    scenes = scene if isinstance(scene, dict) else {"": scene}
    if not scenes or any(name and not re.fullmatch(r"[\w-]+", name) for name in scenes):
        raise ValueError("Invalid variant names")
    words = _validate(json.loads((folder / "words.json").read_text(encoding="utf-8-sig")))
    out = folder / "out"
    cache = Path(os.environ.get("ENGINE_CACHE") or folder / ".cache")
    items = []
    results = {}
    for name, scene in scenes.items():
        dest = out / name
        dest.mkdir(exist_ok=True, parents=True)
        if cmd == "render":
            frames = scene.frames(args.shot)
        renderer = Renderer(scene, sizes[args.quality] if cmd == "render" else 540, words)
        try:
            if cmd == "still":
                for t in args.at:
                    if not 0 <= t <= scene.length:
                        raise ValueError(f"Time {t:g} outside [0,{scene.length:g}]")
                    f = min(round(t * scene.fps), scene.frames()[-1])
                    im = renderer.draw(f, still=True)
                    save(dest / f"frame-{f:05}.png", im)
                    items.append(
                        (f"{name} {t:g}s".strip(), cv.resize(im, (360, 640), interpolation=cv.INTER_AREA))
                    )
            elif cmd == "render":
                render(renderer, folder / "voice.mp3", frames, dest / (args.quality + ".mp4"), cache)
            else:
                from .checks import check

                video = args.video
                if video and len(scenes) > 1:
                    video = video.parent.parent / name / video.name
                results[name] = check(renderer, dest, video)
        finally:
            renderer.ctx.release()
    if items:
        if len(scenes) > 1:
            items = [item for i in range(len(args.at)) for item in items[i :: len(args.at)]]
        grid(items, out / "grid.jpg", len(scenes) if len(scenes) > 1 else 5)
    if results:
        from .checks import summarize

        return summarize(results, out)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError, KeyError) as exc:
        print(f"engine: {exc}", file=sys.stderr)
        sys.exit(1)
