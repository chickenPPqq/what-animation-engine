"""Compile a text screenplay to a frame-aligned plan without executing user code."""
from dataclasses import asdict, dataclass, field, replace
import json
from math import ceil, isfinite
from pathlib import Path
import re

from .animation.acting import expression
from .animation.emotions import Emotion
from .audio.dialogue import Dialogue
from .camera import Move
from .characters.human import Look, parse_look
from .environments.layout import DEFAULTS, Item, Layout

FPS = 30
IDENTIFIER = r"[a-z][a-z0-9_]*"
LINE = re.compile(rf"({IDENTIFIER})\s*(?:\[(\w+)\])?\s*(?:<([\w.-]+)>)?\s*:\s*(.+)", re.I)
CAMERAS = ("portrait", "wide", "sky", "group", "establish")
LOCATIONS = ("rooftop", "garden", "pier", *DEFAULTS)
SHELLS = {"teal": 101, "coral": 121, "violet": 122}
DURATIONS = {"wave": 30, "jump": 21, "catch": 26, "wish": 81}


@dataclass(frozen=True)
class Role:
    kind: str
    color: str
    look: Look | None = None


DEFAULT_CAST = {"robot": Role("robot", "teal"), "star": Role("star", "gold")}


@dataclass(frozen=True)
class Beat:
    frame: int
    frames: int
    action: str
    speaker: str = ""
    text: str = ""
    clip: str = ""
    target: str = ""
    steps: int = 0
    recipient: str = ""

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
    cast: dict[str, Role]
    locations: list
    flashes: list
    layouts: dict[str, Layout]
    lens: list = field(default_factory=list)
    emotions: dict[str, list[Emotion]] = field(default_factory=dict)

    def location_at(self, frame):
        return next(name for start, name in reversed(self.locations) if start <= frame)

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

    def write(self, folder, scene, *, captions=None):
        folder.mkdir(parents=True, exist_ok=True)
        data = dict(fps=FPS, frames=self.frames,
                    sets={k: asdict(v) for k, v in self.layouts.items()},
                    flashes=self.flashes,
                    lens=self.lens,
                    emotions={k: [asdict(cue) for cue in v] for k,v in self.emotions.items()},
                    cast={k: asdict(v) for k, v in self.cast.items()},
                    shots=[dict(frame=f, camera=kind, location=self.location_at(f)) for f, kind in self.cuts],
                    sounds=[dict(seconds=round(t, 6), effect=kind) for t, kind in scene.cues],
                    beats=[asdict(b) for b in self.beats])
        (folder/"timeline.json").write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", "utf-8")

        def stamp(t):
            minutes, ms = divmod(round(t*1000), 60000)
            return f"{minutes//60:02}:{minutes%60:02}:{ms//1000:02},{ms%1000:03}"

        srt = "".join(f"{i}\n{stamp(c['s'])} --> {stamp(c['e'])}\n{c['w']}\n\n"
                      for i, c in enumerate(self.captions() if captions is None else captions, 1))
        (folder/"captions.srt").write_text(srt, "utf-8")


def compile_script(source, voices=None, *, recordings=None):
    beats, cuts, cues, clips = [], [(0, "wide")], [(0., "wind")], []
    cursor = 0
    line_index = 0
    caught = False
    seated = set()
    carrier = ""
    previous_holder = ""
    opened = False
    cast = {}
    locations = [(0, "rooftop")]
    layouts = {}
    lens = []
    emotions = {}
    flashes = []
    started = False
    if voices is not None:
        voices = Path(voices).resolve(strict=True)
        if not voices.is_dir():
            raise ValueError("--voices must name a folder")

    def camera(name):
        if cuts[-1][0] == cursor:
            cuts[-1] = (cursor, name)
        else:
            cuts.append((cursor, name))

    def target(kind, arg):
        allowed = ("human", "robot") if kind == "human or robot" else (kind,)
        names = [n for n, role in cast.items() if role.kind in allowed]
        if not arg and len(names) == 1:
            return names[0]
        if arg not in names:
            raise ValueError(f"Expected a declared {kind} name, got {arg!r}")
        return arg

    for number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            parts = line.lower().split()
            if parts[0] in ("@set", "@place"):
                if started:
                    raise ValueError("Declare sets and props before the first shot")
                if parts[0] == "@set":
                    if len(parts) not in (4, 5) or (len(parts) == 5 and parts[4] != "empty"):
                        raise ValueError("Use @set NAME THEME LIGHT [empty]")
                    key, theme, light = parts[1:4]
                    if not re.fullmatch(IDENTIFIER, key) or key in LOCATIONS or key in layouts:
                        raise ValueError("Use a unique, non-reserved set name")
                    if theme not in DEFAULTS:
                        raise ValueError("Unknown set template")
                    layouts[key] = Layout(theme, light, () if len(parts)==5 else DEFAULTS[theme].items)
                else:
                    if len(parts) not in (5, 6) or parts[1] not in layouts:
                        raise ValueError("Use @place SET PROP X Z [ANGLE] after a set declaration")
                    key = parts[1]
                    prop = Item(parts[2],float(parts[3]),float(parts[4]),int(parts[5]) if len(parts)==6 else 0)
                    layouts[key] = replace(layouts[key], items=layouts[key].items+(prop,))
                continue
            if line.lower().startswith("@cast "):
                if started:
                    raise ValueError("Declare the cast before the first direction or line")
                parts = line.lower().split()
                if len(parts) < 3 or parts[2] not in ("robot", "human", "star"):
                    raise ValueError("Use @cast NAME followed by human, robot or star")
                actor, kind = parts[1:3]
                if not re.fullmatch(IDENTIFIER, actor) or actor in CAMERAS or actor in cast:
                    raise ValueError(f"Invalid, reserved or duplicate name {actor!r}")
                if kind != "star" and sum(v.kind != "star" for v in cast.values()) >= 3:
                    raise ValueError("Use up to three humans or robots combined")
                if kind == "human":
                    cast[actor] = Role(kind, "", parse_look(parts[3:]))
                    continue
                if len(parts) > 4:
                    raise ValueError("Expected at most one color")
                colors = list(SHELLS) if kind == "robot" else ["gold"]
                index = sum(role.kind == kind for role in cast.values())
                if index >= len(colors):
                    raise ValueError("Use up to three robots and one star")
                color = parts[3] if len(parts) == 4 else colors[index]
                if color not in colors:
                    raise ValueError(f"Choose a color from {colors}")
                cast[actor] = Role(kind, color)
                continue
            if not started:
                started = True
                if not cast:
                    cast.update(DEFAULT_CAST)
            if line.startswith("@"):
                name, _, arg = line[1:].lower().partition(" ")
                arg = arg.strip()
                if name == "flash" and not arg:
                    target("star", "")
                    flashes.append(cursor)
                    continue
                if name == "location" and (arg in LOCATIONS or arg in layouts):
                    if locations[-1][0] == cursor:
                        locations.pop()
                    locations.append((cursor, arg))
                    camera(cuts[-1][1])
                    continue
                if name == "camera" and (arg in CAMERAS or arg in cast):
                    camera(arg)
                    continue
                if name == "emotion":
                    args = arg.split()
                    if not 2 <= len(args) <= 4:
                        raise ValueError("Use @emotion ACTOR NAME [FADE] [STRENGTH]")
                    person = target("human or robot", args[0])
                    cue = Emotion(person, cursor/FPS, args[1], *map(float, args[2:]))
                    track = emotions.setdefault(person, [])
                    if track and track[-1].start == cue.start:
                        track.pop()
                    track.append(cue)
                    continue
                if name == "shoulder":
                    near, far = arg.split()
                    if near == far:
                        raise ValueError("Choose two distinct actors")
                    for person in (near, far):
                        target("human or robot", person)
                    camera(f"shoulder-{near}-{far}")
                    continue
                if name == "lens":
                    kind, value, seconds = arg.split()
                    duration = float(seconds)
                    if kind == "whip":
                        value = target("human or robot", value)
                        Move(kind, cursor/FPS, duration, (0, 0, 0))
                    else:
                        value = float(value)
                        Move(kind, cursor/FPS, duration, value)
                    lens.append((cursor, kind, value, duration))
                    continue
                if name == "sound" and arg in ("click", "pass", "wind", "spark", "catch", "chime", "thump"):
                    cues.append((cursor/FPS, arg))
                    continue
                actor = ""
                steps = 0
                recipient = ""
                if name == "pause":
                    seconds = float(arg)
                    if not isfinite(seconds) or not 1/FPS <= seconds <= 60:
                        raise ValueError("Pause must be between one frame and 60 seconds")
                    duration = round(seconds*FPS)
                elif name in ("walk", "run", "sit", "stand", "pickup", "give", "open"):
                    args = arg.split()
                    count = 2 if name in ("walk", "run", "give") else 1
                    if len(args) != count:
                        raise ValueError(f"Expected {count} arguments for @{name}")
                    actor = target("human", args[0])
                    if actor in seated and name != "stand":
                        raise ValueError(f"Stand {actor} up first")
                    if name in ("walk", "run"):
                        if actor in (carrier, previous_holder) and previous_holder:
                            raise ValueError("Finish travel before handing over the parcel")
                        steps = int(args[1])
                        if not 2 <= steps <= 16:
                            raise ValueError("Use 2 to 16 steps")
                        step_frames = 8 if name == "run" else 13
                        duration = steps*step_frames
                        for i in range(1, steps+1):
                            delay = 1 if name == "run" and i < steps else 0
                            cues.append(((cursor+i*step_frames+delay-1)/FPS,
                                         "sprint" if name == "run" else "shoe"))
                    elif name in ("sit", "stand"):
                        if name == "stand" and actor not in seated:
                            raise ValueError(f"{actor} is already standing")
                        if name == "sit":
                            seated.add(actor)
                        else:
                            seated.remove(actor)
                        duration = 27
                        cues.append(((cursor+19)/FPS, "shoe"))
                    elif name == "pickup":
                        if carrier or caught:
                            raise ValueError("Use one parcel or star catch per screenplay")
                        carrier = actor
                        duration = 36
                        cues.append(((cursor+14)/FPS, "catch"))
                    elif name == "open":
                        if actor != carrier or opened:
                            raise ValueError("Only the current holder can open a closed parcel")
                        opened = True
                        duration = 69
                        cues.extend([((cursor+6)/FPS, "catch"), ((cursor+17)/FPS, "pass"),
                                     ((cursor+24)/FPS, "chime"), ((cursor+34)/FPS, "spark")])
                    else:
                        recipient = target("human", args[1])
                        order = [key for key, role in cast.items() if role.kind != "star"]
                        if actor != carrier or abs(order.index(actor)-order.index(recipient)) != 1:
                            raise ValueError("Give the parcel from its holder to a neighbor")
                        if recipient in seated:
                            raise ValueError("Both performers must stand to exchange the parcel")
                        if previous_holder and previous_holder != recipient:
                            raise ValueError("Pass back to the same neighbor")
                        previous_holder, carrier = carrier, recipient
                        duration = 45
                        cues.extend([((cursor+11)/FPS, "pass"), ((cursor+24)/FPS, "click")])
                elif name in DURATIONS:
                    actor = target("star" if name == "wish" else "human or robot", arg)
                    duration = DURATIONS[name]
                    if name == "catch":
                        if carrier or actor in seated:
                            raise ValueError("Catch requires a standing actor and no parcel")
                        target("star", "")
                        if caught:
                            raise ValueError("The star is already in hand")
                        caught = True
                        cues.extend([(cursor/FPS+.38, "pass"), (cursor/FPS+.7, "catch"),
                                     (cursor/FPS+.72, "chime")])
                    elif name == "wish":
                        camera("sky")
                        cues.extend([(cursor/FPS+.52, "pass"), (cursor/FPS+1.65, "chime")])
                    elif name == "jump":
                        if actor in seated:
                            raise ValueError("Stand up before jumping")
                        cues.append((cursor/FPS+.49, "step"))
                else:
                    raise ValueError(f"Unknown direction or arguments: {line}")
                beats.append(Beat(cursor, duration, name, target=actor, steps=steps,
                                  recipient=recipient))
                cursor += duration
                continue
            match = LINE.fullmatch(line)
            if not match:
                raise ValueError("Expected NAME: text or an @direction")
            speaker, mood, clip, text = match.groups()
            speaker, mood = speaker.lower(), (mood or "neutral").lower()
            if speaker not in cast:
                raise ValueError(f"Unknown speaker {speaker!r}")
            if cast[speaker].kind != "star":
                expression(mood)
            elif mood not in ("neutral", "wink"):
                raise ValueError("Star accepts neutral or wink")
            duration = max(24, ceil(FPS*(.23+len(text)/15)))
            pcm = None
            if clip:
                if Path(clip).suffix.lower() not in (".wav", ".mp3", ".flac", ".m4a"):
                    raise ValueError("Unsupported audio file")
                if voices is not None:
                    path = (voices/clip).resolve()
                    if path.parent != voices or not path.is_file():
                        raise ValueError(f"Missing or invalid recording {clip}")
                    pcm = Dialogue.decode(path)
            if recordings is not None:
                pcm = recordings[line_index]
            line_index += 1
            if pcm is not None:
                if not len(pcm):
                    raise ValueError(f"Empty recording {clip or speaker}")
                duration = ceil(len(pcm)*FPS/Dialogue.rate)
                clips.append((speaker, (cursor+2)/FPS, pcm))
            beats.append(Beat(cursor+2, duration, mood, speaker, text, clip or ""))
            cursor += duration+5
        except ValueError as exc:
            raise ValueError(f"Line {number}: {exc}") from exc
    if not beats:
        raise ValueError("The screenplay needs dialogue or an action")
    if (cuts[-1][0] == cursor or cursor in flashes or any(t >= cursor/FPS for t, _ in cues)
            or any(f == cursor for f, *_ in lens)
            or any(track[-1].start == cursor/FPS for track in emotions.values())):
        raise ValueError("Add a line, action or pause after the final direction")
    dialogue = Dialogue(cursor/FPS)
    for speaker, start, pcm in clips:
        dialogue.add(speaker, start, pcm, gain=.62)
    for _, key in locations:
        if key in DEFAULTS:
            layouts[key] = DEFAULTS[key]
    return Plan(beats, cuts, sorted(cues), cursor, dialogue, cast, locations, flashes, layouts,
                lens, emotions)


def produce(path, voices, quality, width, plan_only, no_captions):
    plan = compile_script(path.read_text(encoding="utf-8-sig"), voices)
    from .rooftop import stage
    scene = stage(plan)
    folder = path.parent/"out"/path.stem/("plan" if plan_only else quality)
    export_plan(plan, scene, folder, quality, width, plan_only, no_captions)


def export_plan(plan, scene, folder, quality, width, plan_only=False, no_captions=False):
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
