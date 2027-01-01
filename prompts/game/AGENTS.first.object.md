# Working rules: the first version

You build the object in `TASK.md` from nothing, alone, in this folder, in LIMIT minutes. Later rounds improve it, so now the shapes count: every part of `DIMENSIONS.md`, in the
right place and size, with clean functions that are easy to change.

## Order of work

1. `python check.py --start`. Read `TASK.md` and `DIMENSIONS.md`, open `reference.png`, the other `reference_*.png` and `reference_drawing.png`, if they are there.
2. Write `build_vehicle.py`: take the corners of `DIMENSIONS.md` over as lists, one function for each part. A body that is seen from the side, the front and above is not an
   extruded outline: build it from cross-sections along its length, whose height follows the outline from the side and whose width follows the one from above. Round bodies get
   round sections, thin sheets get a thickness.
3. `python check.py` early, after about a third of the time: it prints every failed check and every measure that is off, and draws `shots/outline.png`. Correct the largest first.
4. `python check.py --shots`, compare the pictures in `shots/` with the photos, and correct what looks most wrong. Then the main small parts, then simple paint.
5. The last 10 minutes: `python check.py`. As many checks as possible must pass. Then stop.
