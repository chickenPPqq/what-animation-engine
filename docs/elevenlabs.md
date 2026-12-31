# ElevenLabs dialogue and sound effects

Run these commands from the project root after [setup](../README.md#render-locally). Start with an offline plan.

```powershell
python -m engine eleven examples/scripts/jet-and-nova.txt --config examples/scripts/eleven.json
```

Inspect `examples/scripts/out/jet-and-nova/eleven/credits.json` for the estimate, missing assets and unused effects. A clean run estimates 47 speech credits and 120 effect credits. The plan sends no network requests.

## Cast and cues

In [eleven.json](../examples/scripts/eleven.json), map each speaking cast member to an accessible voice ID. The example uses Lawrence and Jade for new recordings. You can change these IDs without editing the [screenplay](../examples/scripts/jet-and-nova.txt).

The keys in `effects` match scene cues such as `pass`, `catch` and `chime`. Each needs a prompt and a duration in seconds from 0.5 to 30. Set `offset` between -2 and 2 seconds to play earlier or later. Set `gain` above zero and up to 1. Changing gain or timing reuses the same audio. Effects stay separate from the speech that drives lip movement.

## Reuse recordings

Place your own approved recordings in a private folder. The example expects `catch.wav`, `wait.wav`, `gotcha.wav`, `wish.wav`, `pass.mp3`, `catch.mp3` and `chime.mp3`. Recordings are excluded from the example. Use WAV, MP3, FLAC or M4A basenames without spaces or directories.

```powershell
python -m engine eleven examples/scripts/jet-and-nova.txt --config examples/scripts/eleven.json --clips dist/eleven-review --render preview
```

With `--clips`, named recordings like `Jet <gotcha.wav>: I got you!` and effect `file` fields take priority. Missing named files stop the run. If you edit a line, update its recording or remove its filename to use the cache or request a new take. Without `--clips`, all filenames are ignored.

Use `--mix` in place of `--render preview` for a WAV mix. The render options are `draft`, `preview` and `final`. Find the preview in `examples/scripts/out/jet-and-nova/eleven/preview/movie.mp4`. Timing and captions follow decoded speech durations.

## Generate only after reviewing the estimate

For paid requests, set `ELEVENLABS_API_KEY` in your environment or an ignored local `.env` in the working directory. Keep keys, private voice mappings and recordings out of version control. Only run the following command if you intend to send the missing lines and prompts to ElevenLabs and pay for them.

```powershell
python -m engine eleven examples/scripts/jet-and-nova.txt --config examples/scripts/eleven.json --generate --max-credits 167 --render preview
```

Generation requires both flags. Keep the same `--clips` option as your estimate if reusing files. The engine checks the estimate before starting and again before each request using available reported charges. The limit applies to estimates and cannot guarantee a provider billing cap.

The planner assumes 1 credit per character for `eleven_multilingual_v2`, 0.5 for `eleven_flash_v2_5` and `eleven_turbo_v2_5`, and 40 per second for [sound effects](https://elevenlabs.io/docs/overview/capabilities/sound-effects). It rounds up per unique request. Check [current pricing](https://elevenlabs.io/pricing) and your account for applicable rates.

## Cache and recovery

Scripts in the same directory share `out/eleven-cache/`. Identical requests reuse audio. Changing a voice, model, text, effect prompt or duration creates a new request for the affected audio. Keep this folder private.

Each run replaces `out/<script>/eleven/credits.json`. API attempts also write a timestamped report under `receipts/` there. An unknown charge appears as `null` if a request is unconfirmed or the service omits a valid `character-cost` header.

An interrupted request can leave a `.pending` marker. The engine stops automatic retries. Check your ElevenLabs history and receipt first. If you recover the recording, use it via `--clips`. Remove only the matching marker if you have verified the request status and accept the cost of retrying.
