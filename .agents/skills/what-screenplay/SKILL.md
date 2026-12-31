---
name: what-screenplay
description: Turn a short story idea into an editable WHAT Animation Engine screenplay with named characters, built-in or customized environments, local recordings and captions.
---

Read `docs/screenplay.md` from the repository root. Adapt the idea to the available cast, poses and camera directions. Explain any material changes to the story. Use a new text file under `stories/` for private work. Keep the examples intact.

For custom sets, read `docs/environments.md`. Place set and prop declarations before the first shot. Check the establishing view and leave clear lanes for motion.

1. Start with a readable action or a short spoken hook. Put the setup and payoff in separate beats. For an ensemble, declare the cast at the top, name the human or robot for each action and use a group view for physical beats. See `docs/characters.md` for appearance options. Use a named camera for a close-up. Change locations with `@location` and check the new shot in the plan.
2. Match each supplied line to the correct speaker and local audio basename. Leave out audio references for lines without recordings. The script command does not request paid synthesis.
3. Run `python -m engine script stories/NAME.txt --plan`. Add `--voices DIR` to both planning and rendering when using recordings. Check the timeline and subtitle text. Stop here if the user asked only for a script or plan.
4. For a requested movie, run the same command without `--plan`. Inspect the contact sheet, check visible actions and caption placement, and report the movie path. Use `--quality preview` for Full HD. Keep separate script filenames for revisions.
