# Environment Builder

Use `python -m engine builder` from the checkout after setup. The editor needs Tk and the engine's OpenGL renderer. It runs locally. Select a template, lighting and a shot. The **establish** shot shows the surroundings and **wide** shows a closer shot of Jet.

## Edit a layout

- Choose a prop and click a free spot to add it. Drag an existing marker and release it to refresh the 3D preview. The dot on a marker shows which way the object faces.
- **Rotate 90°** turns the selected item. **Remove** deletes it. **Clear props** keeps the fixed architecture. **Undo** restores up to 40 edits.
- **Copy set** copies a block named `room` for use before the first shot. Add `@location room` where you want to cut to it. When combining sets, give each one a different name in both its set and prop lines.
- **Save script** writes a fresh two-shot example with Jet in the chosen layout. The default folder is `stories/`, which Git ignores. **Open set** reads one custom layout from a text file. It ignores dialogue, actions and the original camera choices. Save to a new filename to keep the original story intact.

The preview actor marks the center of the stage. Markers show object centers. Check the camera view for overlaps, doorway clearance and walk paths. The editor does not run a collision or navigation simulation.

## Build from text

Use the ready-made locations directly, or declare a set before the first shot.

```text
@cast Jet human jet
@set reading home sunset empty
@place reading sofa 0 -3.5 0
@place reading lamp 2 -3 0
@place reading plant -2.5 -2 90
@location reading
@camera establish
@pause 2
@camera wide
@wave Jet
```

| Directive | Options |
| --- | --- |
| `@set NAME THEME LIGHT [empty]` | Choose classroom, home or street and day, sunset or night. Omit `empty` to keep the template furniture. |
| `@place NAME PROP X Z [ANGLE]` | Choose desk, plant, sofa, shelf, lamp, bench, cone or cart. Rotation is 0, 90, 180 or 270 degrees. |
| `@camera establish` | Glide from a high angle into a wider view of the cast and surroundings. |

Each layout accepts up to 64 props. X runs from -5 on the left to 5 on the right. Z runs from -5 at the back to 3 near the camera. The editor snaps new positions to a quarter unit. Set geometry is static throughout a shot. Use two names for different versions of a room. The exported timeline includes the resolved layouts under `sets`.
