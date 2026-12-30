"""Prepare four exported ElevenLabs takes locally without calling a paid API."""
import argparse
from pathlib import Path
import subprocess

import numpy as np
from scipy.io.wavfile import write
from imageio_ffmpeg import get_ffmpeg_exe


def prepare(source, dest):
    rate = 48000
    raw = subprocess.check_output([get_ffmpeg_exe(), "-v", "error", "-nostdin", "-i",
                                   str(source.resolve(strict=True)), "-vn", "-ac", "1",
                                   "-ar", str(rate), "-f", "f32le", "-"])
    samples = np.frombuffer(raw, "<f4")
    active = np.flatnonzero(np.abs(samples) > .007)
    if not len(active):
        raise ValueError(f"No speech detected in {source}")
    samples = samples[max(0, active[0]-rate//50):active[-1]+rate//20]
    samples = samples * (.65/np.max(np.abs(samples)))
    write(dest, rate, (samples*32767).astype("<i2"))
    print(f"{dest.name}  {len(samples)/rate:.3f}s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("takes", type=Path, nargs=4, help="Catch, wait, gotcha and wish in order")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "out" / "elevenlabs")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    files = [args.output / f"{name}.wav" for name in ("catch", "wait", "gotcha", "wish")]
    if any(path.exists() for path in files):
        parser.error("Select a different --output directory to preserve the existing takes.")
    for source, dest in zip(args.takes, files):
        prepare(source, dest)


if __name__ == "__main__":
    main()
