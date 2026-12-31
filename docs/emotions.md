# Facial expressions and emotions

Use brackets for one line. Use an emotion cue for a reaction that continues while another actor speaks.

```text
@cast Jet human jet
@cast Ivy human ivy
@location garden
@camera Jet
@emotion Jet smug 0
Jet: Easy.
@emotion Jet nervous .3 .85
@pause .45
Ivy [suspicious]: You okay?
@camera portrait
@emotion Jet reset .2
@pause .25
Jet [embarrassed]: I'm fine.
```

## Timing

`@emotion ACTOR NAME [FADE] [STRENGTH]` starts at the current frame. Fade defaults to 0.22 seconds and accepts 0–60. Strength defaults to 1 and accepts 0–1. Use a zero fade for an immediate change. The cue takes no screen time. Follow it with an action, line or pause.

Each actor keeps their own track. A new cue interrupts a fade at its current blend, and the last cue at a given frame wins. The pose persists through cuts and location changes. At full strength it overrides the line's mood. A weaker setting blends with the current action or line. Use `@emotion Jet reset .2` to return to the underlying performance over 0.2 seconds.

Recorded dialogue drives mouth opening during the speaking beat. Silent reactions retain their own mouth shape. Headphones, hair and eyewear can partly hide the eyebrows or effects. Check your chosen look in Character Creator with `python -m engine creator`. Saving an example script includes the selected expression. Opening a single-character script restores the first matching facial cue.

## Poses

| Intent | Names |
| --- | --- |
| Everyday | neutral, happy, focused, sleepy |
| Reaction | surprised, angry, guilty, sad |
| Comic | smug, suspicious, embarrassed, wink |
| Strong | nervous, terrified, crying, laughing |

Human characters render the full set, including one-sided eyebrow changes, winks, blush, sweat, tears and trembling. Robots use the shared eye, brow and mouth controls on their visors. The star retains its own neutral and wink dialogue poses.

## Python scenes

```python
from engine.animation.emotions import Emotion, emotion_at

track = [Emotion("jet", 0, "smug", 0), Emotion("jet", 1, "nervous", .25)]
pose = emotion_at(track, 1.125)
```

Pass `expression=pose, face_time=t` to `Human.draw` for time-dependent details. Use a separate ordered track per actor. The screenplay compiler exposes these as `plan.emotions`.

The [Not Spicy! text track](../examples/scripts/not-spicy.txt) is a standalone timing rehearsal. Its [Python scene](../examples/not-spicy/scene.py) adds a hand-held pepper, captions, studio lighting, steam and camera moves. Run the demo commands in the [README](../README.md) for the complete animation.
