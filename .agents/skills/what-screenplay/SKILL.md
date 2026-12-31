---
name: what-screenplay
description: Turn a short story idea into an editable WHAT Animation Engine screenplay and render the rooftop Robot and Star scene with local recordings or captions.
---

Read `docs/screenplay.md` from the repository root. Adapt the idea to the available cast, poses and camera directions. Explain any material changes to the story. Use a new text file under `stories/` for private work. Keep the examples intact.

1. Start with a readable action or a short spoken hook. Put the setup and payoff in separate beats. Use a wide view for physical action and a portrait for dialogue.
2. Match each supplied line to the correct speaker and local audio basename. Leave out audio references for lines without recordings. The script command does not request paid synthesis.
3. Run `python -m engine script stories/NAME.txt --plan`. Add `--voices DIR` to both planning and rendering when using recordings. Check the timeline and subtitle text. Stop here if the user asked only for a script or plan.
4. For a requested movie, run the same command without `--plan`. Inspect the contact sheet, check visible actions and caption placement, and report the movie path. Use `--quality preview` for Full HD. Keep separate script filenames for revisions.
