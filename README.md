# WHAT Animation Engine

A Python and ModernGL toolkit for creating vertical 3D animation with code or an AI coding agent. Based on [NoCodeHack Animation Engine](https://github.com/nocodehack/animation-engine).

## Facial Expressions & Emotions · v1.6.0

[Watch Not Spicy!](docs/img/not-spicy.mp4) · 9 seconds · 1080 × 1920 · [See all 16 expressions](docs/img/expressions.jpg)

Direct a silent reaction, carry it across a cut and fade back to the actor's usual expression. Pick from 16 facial poses in Character Creator or use [emotion cues](docs/emotions.md) in a screenplay.

After [setup](#render-locally), try **Not Spicy!** from the checkout. Jet takes a bite of a chili and tries to keep a straight face.

```powershell
python -m examples.not-spicy.render --mode stills
python -m examples.not-spicy.render --mode preview
```

Open `examples/not-spicy/out/stills/Expressions.jpg` for the full set of faces and `examples/not-spicy/out/preview/Not-Spicy.mp4` for the performance. The demo uses captions and local effects with no voice service.

## Cinematic Camera System · v1.5.0

[Watch The Last Slice side by side](docs/img/the-last-slice.mp4) · 9.6 seconds · 1440 × 1440 · Static wide vs. cinematic camera

[The Last Slice](docs/camera.md) compares a fixed master shot with an eight-shot edit. Both use the same 288 frames of action and the same sound cues. After [setup](#render-locally), run these commands from the checkout.

```powershell
python -m examples.last-slice.render --mode preview
python -m examples.last-slice.compare
```

Open `examples/last-slice/out/preview/The-Last-Slice-Before-After.mp4`. Try [the text example](examples/scripts/camera-test.txt) for a short dialogue scene with the new camera directions.

## ElevenLabs Integration · v1.4.0

[Watch Jet and Nova](docs/img/jet-and-nova.mp4) · 8.5 seconds · 1080 × 1920 · Four recorded lines and three timed effects

The demo reuses existing ElevenLabs recordings. Only the finished mix is included. Supply your own clips or generate new takes with the example voice settings.

After [setup](#render-locally), estimate the cost of [Jet and Nova](examples/scripts/jet-and-nova.txt) offline. This command needs no API key and sends no requests.

```powershell
python -m engine eleven examples/scripts/jet-and-nova.txt --config examples/scripts/eleven.json
```

The [audio guide](docs/elevenlabs.md) covers voice casting, timed effects, local recordings, caching and opt-in generation. Existing `engine script` commands still work offline.

## Environment Builder · v1.3.0

[Watch After School](docs/img/after-school.mp4) · 9 seconds · 1080 × 1920 · Classroom, street and living room

After [setup](#render-locally), open the local editor with `python -m engine builder`. Start with a classroom, living room or street. Drag props on a floor plan and check the result through the 3D camera. The editor uses Tk. Scripts can render without Tk.

```powershell
python -m engine script examples/scripts/after-school.txt --quality preview
```

Watch the result in `examples/scripts/out/after-school/preview/movie.mp4`. See [the editing guide](docs/environments.md) or adapt [After School](examples/scripts/after-school.txt).

## Motion System · v1.2.0

[Watch Special Delivery](docs/img/special-delivery.mp4) · 14.6 seconds · 1080 × 1920 · Eight shots with captions and sound effects

[Special Delivery](examples/scripts/special-delivery.txt) uses a continuous walk, a pickup, a run and a two-person birthday surprise. Render it locally after [setup](#render-locally).

```powershell
python -m engine script examples/scripts/special-delivery.txt --quality preview
```

Open `examples/scripts/out/special-delivery/preview/movie.mp4`. The sample uses captions and built-in effects. See [motion directions](docs/screenplay.md#human-motion) for staging and current limits.

## Character Creator · v1.1.0

[Watch the Character Creator demo](docs/img/character-creator.mp4) · 11 seconds · 1080 × 1920 · Jet, Ivy and Sol

After [setup](#render-locally), run `python -m engine creator` to open the local 3D editor. Choose a preset, drag to rotate and customize the build, hair, clothes and accessories. **Copy cast** gives you a line to reuse in any screenplay. **Save script** creates a short performance you can render immediately.

See the [character guide](docs/characters.md) and [three-person example](examples/scripts/crew.txt). The editor requires Tk. Script rendering and the demo work without Tk.

## Script to Animation · v1.0.0

[Watch Wish Trip](docs/img/wish-trip.mp4) · 10 seconds · 1080 × 1920 · Three characters, three locations, eight shots

The showcase uses recorded dialogue and a custom effects mix. The example renders with built-in effects and captions by default.

After [setup](#render-locally), turn a text script into a vertical movie with one command.

```powershell
python -m engine script examples/scripts/hello.txt
```

Open `examples/scripts/out/hello/draft/movie.mp4`. Edit [the dialogue](examples/scripts/hello.txt), swap a camera angle or add a gesture and rerun. This example uses captions and effects without a voice service.

[Wish Trip](examples/scripts/wish-trip.txt) follows Pip, Ruby and Nova through a flowering garden, a sunset pier and a rooftop. Give each speaker a name, choose who catches the star and switch sets without restarting the action.

```powershell
python -m engine script examples/scripts/wish-trip.txt --quality preview
```

Open `examples/scripts/out/wish-trip/preview/movie.mp4`. To include recorded lines, add `--voices examples/star-catch/out/elevenlabs` after providing the [four audio files](#voice-sync-and-sound--v060).

The [screenplay guide](docs/screenplay.md) covers directions, local recordings, render quality and the [Codex skill](.agents/skills/what-screenplay/SKILL.md). Try [One Wish](examples/scripts/one-wish.txt) to make a constellation out of sparks.

## Voice sync and sound · v0.6.0

[Watch Star Catch with sound](docs/img/star-catch-dialogue.mp4) · 5 seconds · 1080 × 1920 · English dialogue and stereo effects

Give the star and robot separate voice tracks. The demo uses four local WAV files, plays the catch sound at contact and times the smaller taps to the sparks landing on the roof. The silent demos still work without audio files.

Place the clips in `examples/star-catch/out/elevenlabs/`. The demo uses Jessica for the star and Liam for the robot. You can also use your own recordings.

| File | Speaker | Suggested line | Start (s) | Suggested length (s) |
| --- | --- | --- | ---: | ---: |
| `catch.wav` | Star | Catch me! | 0.055 | 0.76 |
| `wait.wav` | Robot | Wait, what?! | 0.88 | 1.08 |
| `gotcha.wav` | Robot | I got you! | 2.465 | 1.09 |
| `wish.wav` | Star | Now make a wish. | 3.62 | 1.30 |

To import four ElevenLabs exports in the order above, run `python examples/star-catch/make_voices.py catch.mp3 wait.mp3 gotcha.mp3 wish.mp3`. This trims quiet edges and normalizes levels locally. Use `--output` to choose a fresh folder for later takes. This helper makes no API calls. The demo includes the finished mix. Supply your own recordings to render new dialogue.

After [setup](#render-locally), run the following in the engine environment.

```powershell
python render_demo.py --example star-catch --dialogue examples/star-catch/out/elevenlabs --width 1080
```

Open `examples/star-catch/out/star-catch-dialogue.mp4`. See [local dialogue](engine/SCENE_API.md#local-dialogue) for custom scenes and retiming.

## Physics and particles · v0.5.0

![A robot catches a falling star as golden sparks bounce across the rooftop](docs/img/star-catch-physics.gif)

After [setup](#render-locally), run `python render_demo.py --example star-catch --physics --width 1080`. Open `examples/star-catch/out/star-catch-physics.mp4`.

Watch the star accelerate into the palm, the arm spring back and the sparks bounce on the paving. The wide shot lasts through the first bounces. The original and cinematic demos keep their previous timing and output names.

See [gravity, springs and sparks](engine/SCENE_API.md#gravity-springs-and-sparks) for reusable examples.

## Cinematic lighting and materials · v0.4.0

![A glowing star lights up the robot and reflects in its visor above a tiled rooftop garden](docs/img/star-catch-cinematic.gif)

After [setup](#render-locally), render the same five seconds with both lighting setups.

```powershell
python render_demo.py --example star-catch --width 1080
python render_demo.py --example star-catch --width 1080 --cinematic
```

Look for the warm reflection of the star on the visor, the brushed brass hands and the soft shadow on the roof. The cinematic scene also adds slate paving with reflections from the string lights, rooftop planters and a layered skyline. Both versions share the camera and poses. The files stay in `examples/star-catch/out/` as `star-catch.mp4` and `star-catch-cinematic.mp4`. The cinematic option is currently available for Star Catch only.

See [lighting and materials](engine/SCENE_API.md#cinematic-lighting-and-materials) to add this setup to a custom scene.

## Star Catch · v0.3.0

![A sleepy rooftop robot spots a falling star and catches it in one hand](docs/img/star-catch.gif)

In [Star Catch](examples/star-catch/scene.py), a robot wakes up, tracks a falling star and turns its palm toward the camera. The eyes lead the head turn. The elbow bends to absorb the catch and the star follows the hand through the final shot.

Run `python render_demo.py --example star-catch --width 1080` after [setup](#render-locally). The silent, five-second render goes to `examples/star-catch/out/star-catch.mp4` at 30 fps. Use `--width 540` for a quick preview.

### Try the acting controls

This example keeps the forearm level as the upper arm lifts. The ball rests on the palm, so its position follows the hand automatically.

```python
from math import pi
from engine.animation.acting import ArmPose, expression
from engine.characters.block import BlockActor
from engine.core import V, ease

robot = BlockActor()

def animate(mesh, t):
    u = ease(0, .6, t)
    lift = .5 + .6*u
    arm = ArmPose(lift=lift, bend=pi/2-lift, spread=0, sweep=.3*u)
    hands = robot.draw(mesh, V(0, 0, 0), 0, movement=0, left_arm=arm,
                       gaze=(.6, -.5), head_pitch=-.15,
                       expression=expression("surprised").blend("happy", u))
    mesh.ball(hands[1].point(z=.16+.18), .18, 102)
```

- Choose `neutral`, `sleepy`, `focused`, `surprised`, `happy`, `angry` or `guilty`. Interpolate between poses with a weight from 0 to 1.
- Use `gaze=(x, y)` from −1 to 1 on each axis. Positive values look toward local +X and up. Animate `blink` from 0 (open) to 1 (closed).
- All angles use radians. Positive `head_pitch` looks up. [ArmPose](engine/animation/acting.py) controls forward lift, elbow bend, outward spread and inward sweep. Omit a pose to keep that arm's original gait or wave.
- The robot faces +Z. Its own left hand is `hands[1]`, and its right is `hands[-1]`. Use `hand.point(x, y, z)` for a local offset and `hand.rotation` to orient a prop. The example sets the contact pose explicitly. There is no automatic collision solver.

Run `python -m unittest discover -s tests` to check the poses, joint lengths, framing and contact across all 150 frames of the example.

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
