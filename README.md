# WHAT Animation Engine

A Python and ModernGL toolkit for vertical 3D animation, based on [NoCodeHack Animation Engine](https://github.com/nocodehack/animation-engine).

## Garden V3

![A teal robot spots a butterfly and waves in a sunlit garden](docs/img/block-garden-v3.gif)

[Watch the full 1080 × 1920 MP4](docs/img/block-garden-v3.mp4) · 4 seconds · 30 fps · silent

The [garden scene](examples/block-garden/scene.py) cuts from a low tracking shot to a close-up at 1.2 seconds, then pulls back from above at 2.2 seconds. The [shader](examples/block-garden/garden.glsl) projects moving patches of sunlight across the path and softens the edges of cast shadows.

### Render locally

Use Python 3.10 or newer with OpenGL 3.3 support. In PowerShell, run these commands from the repository root.

```powershell
python -m venv .venv
& .venv/Scripts/python.exe -m pip install -r requirements.txt
& .venv/Scripts/python.exe render_demo.py --example block-garden --width 1080
```

Open `examples/block-garden/out/block-garden.mp4`. Use `--width 540` for a smaller preview. The renderer uses FFmpeg from PATH or imageio-ffmpeg.

## Single-shot example

[Preview the original walk](docs/img/block-walk.gif) or run `python render_demo.py` in the activated environment to create `examples/block-walk/out/block-walk.mp4` at 540 × 960.

## Customize the actor

Edit [the demo scene](examples/block-walk/scene.py) and replace the robot definition with this example.

```python
robot = BlockActor(shell=107, trim=101, stride=0.72, clearance=0.18)
```

The sample shader maps material 107 to coral and 101 to teal. Pass the distance traveled in world units to `robot.draw` along with its current position. Set `expression` to `focused`, `surprised`, or `happy`. Head turn and bank use radians. Animate `wave` from zero to one and back to lower the arm.

Run `python -m unittest discover -s tests` from an activated environment to check motion and geometry.

See [the scene API](engine/SCENE_API.md) and [the upstream documentation](https://github.com/nocodehack/animation-engine#readme) for rendering and other workflows.

## Character motion in v0.2.0

Use the [motion helpers](engine/animation/motion.py) to brake at a mark, accelerate, jump or time a gesture. Times are in seconds. This example assumes a character walking along positive Z. Call it from a scene's animation callback with the current time and mesh.

```python
from engine.animation.motion import arrive, jump_height, reaction, start_run
from engine.characters.block import BlockActor
from engine.core import V

actor = BlockActor()

def animate(mesh, t):
    walk = arrive(t, 1.92, 1.5)
    sprint = start_run(t - 2.6, speed=4)
    distance = walk.distance + sprint.distance
    actor.draw(mesh, V(0, 0, distance), distance,
               movement=walk.weight + sprint.weight, run=sprint.weight,
               jump=jump_height(t - 1.6),
               head_bank=.2 * reaction(t, 1.5, 1.8, 2.2, 2.5),
               expression="guilty" if 1.5 <= t < 2.6 else "focused")
```

`movement` fades the gait to a standing pose. `run` increases the forward lean, arm swing and foot clearance. Both range from 0 to 1. `jump` lifts the entire actor in world units. Expressions also include `angry`, `surprised` and `happy`.


## License

The engine is distributed under [Apache 2.0](LICENSE). Keep the upstream attribution in [NOTICE](NOTICE). See NOTICE for the separate license covering the bundled Fredoka font.
