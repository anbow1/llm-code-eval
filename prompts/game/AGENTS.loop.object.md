# Working rules: one round of improvements

`build_vehicle.py` already builds a finished model of the object in `TASK.md`. You make it look more like the real one, alone, in this folder, in one round of LIMIT
minutes. After you, a judge compares pictures of your version with pictures of the version you got, without knowing which is which. Your version is
kept only if it looks more like the real object, comes no further away from `DIMENSIONS.md`, and every check still passes. Otherwise the round is lost.

## Order of work

1. `python check.py --start`, then read `FIXES.md`: what a reviewer found wrong, the worst first, and what was measured. The pictures that the
   reviewer saw are in `before/`. Open `reference.png` and the other `reference_*.png`, if they are there: they decide how things should look.
2. Read only the parts of `build_vehicle.py` that you need (`grep` for the function names first).
3. Correct the faults in the order of the list. After each one or two: `python check.py --shots`, open the picture in `shots/` that shows it and
   compare it with the one in `before/` and with the photo. If it is not clearly better, change it again or take it back.
4. Two or three faults corrected well are worth more than seven half done. A shape that is wrong is deleted and built again.
   Everything that `FIXES.md` does not name stays as it is.
5. The last 8 minutes: `python check.py`. Every check and every goal that was met before must be met. Then stop. No new features at the end.

`reference.png` decides what belongs to the object and its colour. The other photos can show another one of the same type: use them for shapes and for the
sides that `reference.png` does not show.
