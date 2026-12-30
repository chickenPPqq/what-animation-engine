"""Optional local demo voices. Requires kokoro-onnx and existing model files."""
import argparse
from pathlib import Path
import wave

import numpy as np
from kokoro_onnx import Kokoro


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "out" / "voices")
    args = parser.parse_args()
    engine = Kokoro(str(args.models / "kokoro-v1.0.onnx"), str(args.models / "voices-v1.0.bin"))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, text, voice, speed in (
        ("catch", "Catch me!", "af_heart", 1.04),
        ("wait", "Wait... what?!", "am_fenrir", 1.04),
        ("gotcha", "I got you!", "am_fenrir", 1.04),
        ("wish", "Now make a wish.", "af_heart", .98),
    ):
        samples, rate = engine.create(text, voice=voice, speed=speed, lang="en-us")
        # Retain a little air on each side of the spoken words.
        active = np.flatnonzero(np.abs(samples) > .007)
        if not len(active):
            raise ValueError(f"No speech for {name}")
        samples = samples[max(0, active[0]-rate//40):active[-1]+rate//16]
        if voice == "af_heart":
            # Lift the star's pitch slightly and keep the voice clear.
            rate = round(rate*1.09)
        else:
            # Blend a subtle electronic texture into the robot's original voice.
            samples *= 1.+.155*np.sin(2*np.pi*49*np.arange(len(samples))/rate)
        samples = samples * (.65/np.max(np.abs(samples)))
        with wave.open(str(args.output / f"{name}.wav"), "wb") as wav:
            wav.setparams((1, 2, rate, 0, "NONE", ""))
            wav.writeframes((samples*32767).astype("<i2").tobytes())
        print(f"{name}.wav  {len(samples)/rate:.3f}s")


if __name__ == "__main__":
    main()
