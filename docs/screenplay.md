# Script to Animation

Work from the checkout in a Python environment with the [engine dependencies](../README.md#render-locally). The preview includes a rooftop set and two characters. Codex can translate a story idea into the text format. The renderer itself reads structured directions and English dialogue.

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

## Direct the performance

Each line advances the timeline in order. Blank lines and lines beginning with `#` are ignored. Write one direction or one spoken line per line.

| Input | Result |
| --- | --- |
| `Robot [surprised]: Wait, what?!` | Choose neutral, happy, focused, surprised, sleepy, angry or guilty. Omit brackets for neutral. |
| `Star [wink]: Now make a wish.` | Let the star wink while speaking. Omit brackets for a steady gaze. |
| `@camera wide` | Choose wide, portrait or sky for subsequent beats. Camera changes take no time. |
| `@wave` or `@jump` | Give the robot a one-second wave or a 0.7-second jump beat. |
| `@catch` | Catch the floating star and keep it in hand. Use once per script. |
| `@wish` | Cut to the sky and trace a glowing heart over 2.7 seconds. |
| `@pause 0.5` | Wait for the given seconds, rounded to the nearest frame. |
| `@sound chime` | Trigger click, pass, wind, spark, catch, chime or thump at the current time. |

## Plan, record and render

Use `--plan` to write `timeline.json` and `captions.srt` in a separate `plan/` directory without rendering or opening a graphics context. Beat and cut positions use frames at 30 fps. Sound events use seconds. SRT timings follow phrases, with equal timing per group for longer lines.

To add audio, insert a local filename before the colon, for example `Robot [happy] <gotcha.wav>: I got you!`. Use a WAV, MP3, FLAC or M4A basename inside the directory supplied with `--voices`. Named recordings must exist when that flag is set. The engine uses the decoded clip length, adding two frames before and three after each line. Only the speaker's track drives their jaw. The displayed text does not replace the recorded words.

For [One Wish](../examples/scripts/one-wish.txt), first follow the [four-clip instructions](../README.md#voice-sync-and-sound--v060). Omit `--voices` for a caption-only read with effects.

```powershell
python -m engine script examples/scripts/one-wish.txt --voices examples/star-catch/out/elevenlabs --plan
python -m engine script examples/scripts/one-wish.txt --voices examples/star-catch/out/elevenlabs --quality preview
```

Choose `draft` (540), `preview` (1080), or `final` (2160 with shutter sampling). The numbers give the width of the 9:16 frame. Use `--no-captions` to keep only the sidecar subtitles. Rerunning the same name and quality replaces that output. Copy the script to a new filename to keep separate versions.
