"""Nonblocking facial cues. Evaluate from any scene time, including shutter samples."""
from dataclasses import dataclass
from math import isfinite

from .acting import expression
from ..core import ease


@dataclass(frozen=True)
class Emotion:
    actor: str
    start: float
    name: str
    fade: float = .22
    strength: float = 1.

    def __post_init__(self):
        if self.name != "reset":
            expression(self.name)
        if not isfinite(self.start) or not 0 <= self.fade <= 60 or not 0 <= self.strength <= 1:
            raise ValueError("Use a finite start, 0 to 60 seconds of fade and strength in [0, 1]")
        if self.name == "reset" and self.strength != 1:
            raise ValueError("Reset takes a fade duration only")


def emotion_at(track, t, base="neutral"):
    """Track contains one actor's cues in time order. Freeze each fade at interruption."""
    base = expression(base)
    pose = base
    for i, cue in enumerate(track):
        if cue.start > t:
            break
        end = min(t, track[i+1].start) if i+1 < len(track) else t
        weight = ease(cue.start, cue.start+cue.fade, end) if cue.fade else 1.
        target = base if cue.name == "reset" else base.blend(cue.name, cue.strength)
        pose = pose.blend(target, weight)
    return pose
