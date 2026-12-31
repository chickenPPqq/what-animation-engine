# Cinematic camera directions

## The Last Slice

Jet and Ivy spot the last slice at a picnic. The fixed wide shot and the eight-shot edit share the same animation function, props, sound effects, lighting and 30 fps clock. The comparison uses a single audio track. No voice service or music is required.

From the repository root, render a frame grid, then both portrait previews, run the checks and make the synchronized comparison.

```powershell
python -m examples.last-slice.render --mode stills
python -m examples.last-slice.render --mode preview
python -m examples.last-slice.render --mode check
python -m examples.last-slice.compare
```

Under `examples/last-slice/out/preview/`, each of `before/` and `after/` contains a movie, contact sheet and check report. The comparison is `The-Last-Slice-Before-After.mp4`. The labels refer to the right panel. See [scene.py](../examples/last-slice/scene.py) for the pizza mesh, running marks and shot timing.

## Screenplays

Try `python -m engine script examples/scripts/camera-test.txt --quality draft`. The [example](../examples/scripts/camera-test.txt) shows how to combine directions with dialogue and pauses. All lens moves use `@lens KIND VALUE SECONDS`. They start at the current frame, consume no time and reset at the next camera or location cut. Stack them to start simultaneously or separate them with an action, line or pause. A cut can interrupt a move.

| Direction | Result |
| --- | --- |
| `@lens snap 1.6 .25` | Multiply magnification by 1.6 in a quarter second. Use 0.25–5. Values below 1 widen the view. |
| `@lens dolly -1.2 .9` | Move back 1.2 scene units along the optical axis. Positive values push forward. Stay within ±30 and stop short of the aim point. |
| `@lens shake .8 .55` | Apply a brief, damped rotation with a strength of 0–3 degrees. |
| `@lens whip Ivy .4` | Pan to Ivy's predicted head mark at the end of the move. The target stays at that mark. |
| `@lens focus 3 .7` | Shift optical focus to a camera distance of 3 units. Use 0.1–900. |
| `@shoulder Jet Ivy` | Cut to a fixed view looking past Jet at Ivy. Both performers must be humans or robots. |

Durations range from 0.1 to 60 seconds. Use shoulder shots while the actors are on their marks. The engine estimates head centers from the cast and blocking. Check the framing for large accessories or moving actors. For a moving follow shot, use `@camera NAME` before a run.

## Python scenes

```python
from engine.camera import Move, Shot, shoulder

view = shoulder((-1, 2.5, 0), (1, 2.5, 0))
shot = Shot("reaction", 0, [(0, *view), (2, *view)], aperture=2.2,
            moves=(Move("snap", .15, .3, 1.25), Move("focus", .8, .6, 3.2)))
```

Use absolute scene seconds for Move(kind, start, duration, value). Supply a world point for a whip. Call `shoulder(near, far, side=-1)` to shoot from the opposite side. Aperture scales the depth blur from 0 to 4 and defaults to 1. Focus affects the depth pass independently of the shadow anchor. Camera motion is sampled on the shot spline grid so scrubbing and rendering evaluate the same poses. Keep keys across the full shot duration.
