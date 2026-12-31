# Character Creator

Run `python -m engine creator` from the checkout after setup. The editor uses Tk and the same local OpenGL renderer as the screenplay. Drag horizontally to rotate the model. **Front** resets the angle. The expression and angle are preview controls. Direct expressions and cameras in the screenplay.

1. Pick Jet, Ivy or Sol as a starting point. Set a unique name and adjust the controls. Click a color swatch to change its color.
2. Use **Copy cast** to paste one declaration above the first direction of a screenplay. Alternatively, **Save script** writes a standalone garden wave and jump. The default directory is the Git-ignored `stories/` folder.
3. Use **Open** to import the look from a single-character script. It reads only the cast declaration. Save to a fresh filename to preserve any additional dialogue and directions.

## Direct a human

```text
@cast Fern human ivy hair=bob top=ff8955 gear=none
@cast Orbit star
@location pier
@camera group
Fern [surprised]: A shooting star!
@catch Fern
@wish Orbit
```

Use an optional preset after `human` followed by any number of distinct overrides. The default is `jet`. An exported declaration contains all appearance values and can travel between projects without external assets.

| Field | Values |
| --- | --- |
| build | slim, regular, broad |
| height | 0.90 to 1.10, adjusts leg length and shoulder height |
| hair | crop, sweep, puffs, bob, shaved |
| outfit | tee, jacket, overalls, hoodie |
| gear | none, phones, glasses, cap. Choose one at a time. |
| skin, dye, top, pants, accent | Six hex digits each, e.g. `dye=402641` for hair |

Up to three humans and robots can share a scene, plus a star. Use the same [dialogue, recordings and actions](screenplay.md) as a robot. Individual costume pieces stay on the figure for the full screenplay.

## Try the examples

```powershell
python -m engine script examples/scripts/crew.txt --quality draft
python -m engine creator --demo dist/creator --quality preview
```

The first command renders an editable group screenplay. The second renders a scripted studio showcase with outfit changes, a turntable and built-in sound effects to `dist/creator/Character-Creator.mp4`. Neither command requires a voice service.
