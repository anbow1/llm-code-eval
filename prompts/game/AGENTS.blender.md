# Working rules for this task

You build one realistic 3D vehicle with a Blender Python script, alone, in this folder. `TASK.md` is the specification. Follow it
exactly. There is a hard limit of 60 minutes. When it ends, whatever is in the folder is graded.

## Budget

- Aim for 100,000 tokens in total, thinking included. Think briefly before each stage and decide.
- Do not write the same code in your thoughts and then again in a file.
- Start `build_vehicle.py` small and add to it section by section, at most about 300 lines in one tool call. Change it with small
  edits. Do not write the whole file again to fix a few lines.

## Stages

Finish each stage with a script that runs, so that there is always something to grade.

| Stage | Until minute | Result |
|---|---|---|
| 1. Blocks | 12 | All named parts as simple shapes in the right place and size; `python check.py` passes the size and place checks |
| 2. Shapes | 30 | The real shapes of the hull, turret, launcher, running gear and tracks |
| 3. Detail | 48 | Armour tiles, bolts, handles, hatches, sights, grilles, lights; bevels |
| 4. Materials | 55 | Paint, dust and mud, rubber, steel, glass, lenses |
| 5. Final check | 60 | Full check, one last look at the pictures, no new features |

If a stage runs late, make it simpler and go on.

## Tools

- `python check.py --start` starts the clock. Run it once, before anything else.
- `python check.py` builds the model twice, measures it and prints every check with what was measured, and the minutes used. It takes
  some seconds. Run it after each change that matters.
- `python check.py --shots` renders the four pictures that are judged into `shots/` (photo.png is about the view of the reference). It
  takes one to three minutes: run it after stages 2, 3 and 4, and at most 6 times.
- If you can read images, look at `reference.png` first, and compare it with `shots/photo.png` each time: first the proportions, then
  the outline, then the details. Fix the worst difference first. Never say that you have seen a picture that you did not open.
- Do not render in any other way: the graphics card is busy. Do not install packages, use the network or start subagents.

## Modelling

- Write small helper functions first: a box, a cylinder, an outline pushed to a thickness, a bevel, a bolt, copies in a row. Build
  everything from them, with the dimensions as numbers in metres.
- Use `bmesh` and `bpy.data` rather than `bpy.ops` where you can: it is faster and does not depend on the selection.
- Build one side and make the other from the same function with y mirrored. A negative scale turns normals inside out: recalculate them.
- Put the origins of wheels, turret and gun where they turn, and keep the transforms clean: no scale on objects.
- Details on wrong proportions do not help. Get the sizes and the outline right first.

## Rules

- Write all code in `build_vehicle.py`. Do not change `TASK.md`, `check.py`, `kit.json` or `reference.png`, and do not read files
  outside this folder.
- Do not write code that recognises the checks.
- When the same error comes back twice, read the code around it again and try a different way.
- Do not ask questions. Choose the simplest reading of `TASK.md` and write it down in `NOTES.md`.
- Finish with `NOTES.md`, at most 20 lines: what works, what does not, which checks fail.
