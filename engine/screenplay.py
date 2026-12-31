"""Compile a text screenplay to a frame-aligned plan without executing user code."""
from dataclasses import asdict, dataclass
import json
from math import ceil, isfinite
from pathlib import Path
import re

from .animation.acting import expression
from .audio.dialogue import Dialogue

FPS = 30
LINE = re.compile(r"(robot|star)\s*(?:\[(\w+)\])?\s*(?:<([\w.-]+)>)?\s*:\s*(.+)", re.I)
DURATIONS = {"wave": 30, "jump": 21, "catch": 26, "wish": 81}


@dataclass(frozen=True)
class Beat:
    frame: int
    frames: int
    action: str
    speaker: str = ""
    text: str = ""
    clip: str = ""

    @property
    def start(self):
        return self.frame/FPS

    @property
    def end(self):
        return (self.frame+self.frames)/FPS


@dataclass
class Plan:
    beats: list
    cuts: list
    cues: list
    frames: int
    dialogue: Dialogue

    def captions(self):
        # Show complete short lines. Long lines use phrase timing, not word alignment.
        result = []
        for beat in self.beats:
            if not beat.text:
                continue
            groups = []
            for word in beat.text.split():
                if not groups or len(groups[-1])+1+len(word) > 23:
                    groups.append(word)
                else:
                    groups[-1] += " "+word
            for i, phrase in enumerate(groups):
                dt = (beat.end-beat.start)/len(groups)
                result.append(dict(w=phrase, s=beat.start+i*dt, e=beat.start+(i+1)*dt,
                                   hold=0., height=.786, phrase=True))
        return result

    def write(self, folder, scene):
        folder.mkdir(parents=True, exist_ok=True)
        data = dict(fps=FPS, frames=self.frames,
                    shots=[dict(frame=f, camera=kind) for f, kind in self.cuts],
                    sounds=[dict(seconds=round(t, 6), effect=kind) for t, kind in scene.cues],
                    beats=[asdict(b) for b in self.beats])
        (folder/"timeline.json").write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", "utf-8")

        def stamp(t):
            minutes, ms = divmod(round(t*1000), 60000)
            return f"{minutes//60:02}:{minutes%60:02}:{ms//1000:02},{ms%1000:03}"

        srt = "".join(f"{i}\n{stamp(c['s'])} --> {stamp(c['e'])}\n{c['w']}\n\n"
                      for i, c in enumerate(self.captions(), 1))
        (folder/"captions.srt").write_text(srt, "utf-8")


def compile_script(source, voices=None):
    beats, cuts, cues, clips = [], [(0, "wide")], [(0., "wind")], []
    cursor = 0
    caught = False
    if voices is not None:
        voices = Path(voices).resolve(strict=True)
        if not voices.is_dir():
            raise ValueError("--voices must name a folder")

    def camera(name):
        if cuts[-1][0] == cursor:
            cuts[-1] = (cursor, name)
        else:
            cuts.append((cursor, name))

    for number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            if line.startswith("@"):
                name, _, arg = line[1:].lower().partition(" ")
                arg = arg.strip()
                if name == "camera" and arg in ("portrait", "wide", "sky"):
                    camera(arg)
                    continue
                if name == "sound" and arg in ("click", "pass", "wind", "spark", "catch", "chime", "thump"):
                    cues.append((cursor/FPS, arg))
                    continue
                if name == "pause":
                    seconds = float(arg)
                    if not isfinite(seconds) or not 1/FPS <= seconds <= 60:
                        raise ValueError("Pause must be between one frame and 60 seconds")
                    duration = round(seconds*FPS)
                elif name in DURATIONS and not arg:
                    duration = DURATIONS[name]
                    if name == "catch":
                        if caught:
                            raise ValueError("The star is already in hand")
                        caught = True
                        cues.extend([(cursor/FPS+.38, "pass"), (cursor/FPS+.7, "catch"),
                                     (cursor/FPS+.72, "chime")])
                    elif name == "wish":
                        camera("sky")
                        cues.extend([(cursor/FPS+.52, "pass"), (cursor/FPS+1.65, "chime")])
                    elif name == "jump":
                        cues.append((cursor/FPS+.49, "step"))
                else:
                    raise ValueError(f"Unknown direction or arguments: {line}")
                beats.append(Beat(cursor, duration, name))
                cursor += duration
                continue
            match = LINE.fullmatch(line)
            if not match:
                raise ValueError("Expected Robot: text, Star: text or an @direction")
            speaker, mood, clip, text = match.groups()
            speaker, mood = speaker.lower(), (mood or "neutral").lower()
            if speaker == "robot":
                expression(mood)
            elif mood not in ("neutral", "wink"):
                raise ValueError("Star accepts neutral or wink")
            duration = max(24, ceil(FPS*(.23+len(text)/15)))
            if clip:
                if Path(clip).suffix.lower() not in (".wav", ".mp3", ".flac", ".m4a"):
                    raise ValueError("Unsupported audio file")
                if voices is not None:
                    path = (voices/clip).resolve()
                    if path.parent != voices or not path.is_file():
                        raise ValueError(f"Missing or invalid recording {clip}")
                    pcm = Dialogue.decode(path)
                    if not len(pcm):
                        raise ValueError(f"Empty recording {clip}")
                    duration = ceil(len(pcm)*FPS/Dialogue.rate)
                    clips.append((speaker, (cursor+2)/FPS, pcm))
            beats.append(Beat(cursor+2, duration, mood, speaker, text, clip or ""))
            cursor += duration+5
        except ValueError as exc:
            raise ValueError(f"Line {number}: {exc}") from exc
    if not beats:
        raise ValueError("The screenplay needs dialogue or an action")
    if cuts[-1][0] == cursor or any(t >= cursor/FPS for t, _ in cues):
        raise ValueError("Add a line, action or pause after the final direction")
    dialogue = Dialogue(cursor/FPS)
    for speaker, start, pcm in clips:
        dialogue.add(speaker, start, pcm, gain=.62)
    return Plan(beats, cuts, sorted(cues), cursor, dialogue)


def produce(path, voices, quality, width, plan_only, no_captions):
    plan = compile_script(path.read_text(encoding="utf-8-sig"), voices)
    from .rooftop import stage
    scene = stage(plan)
    folder = path.parent/"out"/path.stem/("plan" if plan_only else quality)
    plan.write(folder, scene)
    print(f"{folder} | {plan.frames} frames | {len(plan.cuts)} shots | {len(plan.dialogue.tracks)} voices")
    if plan_only:
        return
    from .export import render
    from .renderer import Renderer
    from .review import sheet

    film = folder/"movie.mp4"
    renderer = Renderer(scene, width, [] if no_captions else plan.captions())
    try:
        render(renderer, plan.dialogue, scene.frames(), film, folder/".cache",
               single_sample=quality != "final")
    finally:
        renderer.ctx.release()
    sheet(film)
