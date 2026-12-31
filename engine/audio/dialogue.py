"""Sample-aligned local dialogue tracks with seekable mouth animation."""
from math import isfinite
from pathlib import Path
import subprocess

import numpy as np
from scipy.ndimage import gaussian_filter1d

from . import ffmpeg


class Dialogue:
    """One mono track per speaker, in scene time. Analyze before adding effects."""

    rate = 48000
    hop = 480

    def __init__(self, duration):
        if not isfinite(duration) or duration <= 0:
            raise ValueError("Use a positive finite duration.")
        self.samples = round(duration*self.rate)
        if not self.samples:
            raise ValueError("Duration must span at least one sample.")
        self.tracks = {}
        self.effects = {}
        self._curves = {}

    def add(self, speaker, start, samples, *, gain=1.):
        """Place mono 48 kHz float samples. Overlapping lines are summed."""
        if not speaker or not isfinite(start) or start < 0 or not isfinite(gain) or gain < 0:
            raise ValueError("Use a speaker name and finite nonnegative start and gain.")
        data = np.asarray(samples, dtype=np.float32)
        if data.ndim != 1 or not len(data) or not np.isfinite(data).all():
            raise ValueError("Expected a nonempty finite mono track.")
        a = round(start*self.rate)
        b = a+len(data)
        if b > self.samples:
            raise ValueError(f"Line for {speaker} extends beyond the scene by {(b-self.samples)/self.rate:.3f}s.")
        if speaker not in self.tracks:
            self.tracks[speaker] = np.zeros(self.samples, dtype=np.float32)
        self.tracks[speaker][a:b] += gain*data
        self._curves.pop(speaker, None)

    def add_file(self, speaker, start, path, *, gain=1.):
        """Decode a local file using the same sample rate as the mixer."""
        self.add(speaker, start, self.decode(path), gain=gain)

    @classmethod
    def decode(cls, path):
        """Read a clip once so a script can schedule it by decoded sample count."""
        source = Path(path).resolve(strict=True)
        cmd = [ffmpeg(), "-v", "error", "-nostdin", "-i", str(source), "-vn",
               "-ac", "1", "-ar", str(cls.rate), "-f", "f32le", "-"]
        return np.frombuffer(subprocess.check_output(cmd), "<f4")

    def _envelope(self, track):
        # 30 ms centered RMS windows sampled every 10 ms, independent of video fps.
        half = 3*self.hop//2
        power = np.pad(np.square(track, dtype=np.float64), (half, half+self.hop))
        sums = np.cumsum(np.r_[0., power])
        pos = np.arange(0, len(track)+self.hop, self.hop)
        rms = np.sqrt((sums[pos+2*half]-sums[pos])/(2*half))
        voiced = rms[rms > .001]
        if not len(voiced):
            return np.zeros_like(rms)
        peak = np.percentile(voiced, 95)
        gate = max(.001, .055*peak)
        amount = np.clip((rms-gate)/max(peak-gate, 1e-6), 0., 1.)**.65
        return gaussian_filter1d(amount, 1.15, mode="constant")

    def opening(self, speaker, t):
        """Get a 0..1 opening at any time, including shutter subframes."""
        if not isfinite(t):
            raise ValueError("Time must be finite.")
        if speaker not in self.tracks or t < 0 or t*self.rate >= self.samples:
            return 0.
        if speaker not in self._curves:
            self._curves[speaker] = self._envelope(self.tracks[speaker])
        curve = self._curves[speaker]
        x = t*self.rate/self.hop
        i = int(x)
        return float(curve[i]+(curve[min(i+1, len(curve)-1)]-curve[i])*(x-i))

    def mono(self):
        return sum(self.tracks.values(), np.zeros(self.samples, dtype=np.float32))
