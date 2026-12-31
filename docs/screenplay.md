# Script to Animation

Work from the checkout in a Python environment with the [engine dependencies](../README.md#render-locally). Codex can translate a story idea into the text format. The renderer reads structured directions and English dialogue.

## First movie

Save the following as `hello.txt`.

```text
@camera portrait
Star [wink]: Can you fly?
@camera wide
@jump
Robot [guilty]: Only for half a second.
```

Run `python -m engine script hello.txt`. The command creates `out/hello/draft/` beside the script. It writes a 540 × 960 movie with effects, a contact sheet, an SRT subtitle file and a JSON timeline. No account is needed. Without a recording, the line is timed by text length and the character uses a resting mouth.

## Cast and locations

The default cast is Robot and Star on the rooftop. A block of `@cast` lines at the start replaces that cast. Names are case-insensitive and start with a letter. Use ASCII letters, digits and underscores. Camera presets are reserved.

```text
@cast Pip robot teal
@cast Ruby robot coral
@cast Nova star
@location garden
@camera Pip
Pip [surprised]: Where are we?
@camera group
@jump Ruby
@location pier
@flash
@catch Ruby
Nova [wink]: One more stop!
@location rooftop
@wish Nova
```

- Declare up to three [humans](characters.md) or robots combined and one gold star. They stand left to right in declaration order. Robot colors default to teal, coral and violet in that order. All declared characters stay in the scene. Each has independent speech timing.
- Use `@location` with garden, pier, rooftop, classroom, home, street or a [custom set name](environments.md). A cut keeps the current camera preset, cast and any held star. Adjacent camera and location changes at the same frame produce one shot. Return to any set by name.
- Use `@camera group` to frame the cast or `@camera NAME` to focus on one performer. Use `@wave NAME`, `@jump NAME` and `@catch NAME` to direct a human or robot. The name is optional with just one eligible performer. A catch requires a star.
- Use `@flash` to emit a short pulse from the star at a cut. It takes no time. Use `@wish` or `@wish NAME` for the star's heart effect. Both effects require a star.

See [Wish Trip](../examples/scripts/wish-trip.txt) for the eight-shot version. Its four optional clips use the same filenames as One Wish. Ruby performs silently. The JSON plan includes the cast, each shot's location, flash frames and action targets.

For Python scenes, pass a mapping of names to static mesh builders as `Scene.locations`. Set `Shot.location` to a key or leave it empty to use `Scene.world`. The renderer uploads each used set once. The animation callback can read `mesh.location`. All sets share the scene shader and material table.

## Direct the performance

Each line advances the timeline in order. Blank lines and lines beginning with `#` are ignored. Write one direction or one spoken line per line.

| Input | Result |
| --- | --- |
| `Robot [surprised]: Wait, what?!` | Apply a [facial pose](emotions.md) to this line. Omit brackets for neutral. |
| `@emotion Jet nervous .25 .8` | Fade to 80% nervous over 0.25 seconds. The pose persists across cuts. Use `@emotion Jet reset` to release it. |
| `Star [wink]: Now make a wish.` | Let the star wink while speaking. Omit brackets for a steady gaze. |
| `@camera wide` | Choose wide, portrait, sky, group, establish or a cast name. Camera changes take no time. |
| `@shoulder Jet Ivy` | Look past Jet at Ivy from the foreground actor's shoulder. |
| `@lens snap 1.5 0.25` | Magnify the current view by 1.5 over a quarter second. See [camera moves](camera.md) for dolly, shake, whip and focus. |
| `@wave` or `@jump` | Give the robot a one-second wave or a 0.7-second jump beat. |
| `@catch` | Catch the floating star and keep it in hand. Use once per script. |
| `@wish` | Cut to the sky and trace a glowing heart over 2.7 seconds. |
| `@pause 0.5` | Wait for the given seconds, rounded to the nearest frame. |
| `@sound chime` | Trigger click, pass, wind, spark, catch, chime or thump at the current time. |

## Human motion

[Special Delivery](../examples/scripts/special-delivery.txt) combines these actions in one garden scene. Each direction takes a named human. Declare the characters before the directions.

| Direction | Result |
| --- | --- |
| `@walk Jet 4` | Four steps at 13 frames per step. |
| `@run Jet 7` | Seven steps at 8 frames per step, including a short airborne interval. |
| `@sit Ivy` | Sit on a stool sized for this character. The seated pose persists through pauses and dialogue. |
| `@stand Ivy` | Stand again with both feet planted. |
| `@pickup Jet` | Take a wrapped birthday parcel from its stand. The carrying arm follows the box. |
| `@give Jet Ivy` | Hand the parcel to a standing neighbor. Both palms support it during the exchange. |
| `@open Ivy` | Open the parcel once to reveal the cake and confetti. |

Choose 2 to 16 steps per travel beat. Travel is forward along a straight lane. The final step ends on the actor's usual mark, so adding steps moves the starting point farther back. Reissue `@camera Jet` before a walk or run to start a tracking shot. Use `@camera portrait` for a two-person exchange.

For this preview, stage long approaches on the garden path. The engine does not route around obstacles or check the edges of the pier and rooftop. Stand up before travel, jumping or handling props. Finish both actors' travel before the first handoff. Use one parcel between the same pair of neighboring performers. A star catch and a parcel require separate scripts.

## Plan, record and render

Use `--plan` to write `timeline.json` and `captions.srt` in a separate `plan/` directory without rendering or opening a graphics context. Beat and cut positions use frames at 30 fps. Sound events use seconds. SRT timings follow phrases, with equal timing per group for longer lines.

To add audio, insert a local filename before the colon, for example `Robot [happy] <gotcha.wav>: I got you!`. Use a WAV, MP3, FLAC or M4A basename inside the directory supplied with `--voices`. Named recordings must exist when that flag is set. The engine uses the decoded clip length, adding two frames before and three after each line. Only the speaker's track drives their jaw. The displayed text does not replace the recorded words.

For [One Wish](../examples/scripts/one-wish.txt), first follow the [four-clip instructions](../README.md#voice-sync-and-sound--v060). Omit `--voices` for a caption-only read with effects.

```powershell
python -m engine script examples/scripts/one-wish.txt --voices examples/star-catch/out/elevenlabs --plan
python -m engine script examples/scripts/one-wish.txt --voices examples/star-catch/out/elevenlabs --quality preview
```

Choose `draft` (540), `preview` (1080), or `final` (2160 with shutter sampling). The numbers give the width of the 9:16 frame. Use `--no-captions` to keep only the sidecar subtitles. Rerunning the same name and quality replaces that output. Copy the script to a new filename to keep separate versions.
