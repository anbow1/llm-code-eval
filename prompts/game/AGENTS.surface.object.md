
## Surface: what makes it look real

Even, clean colour is what makes a model look like a toy. Plain material values are not enough for the large surfaces.
- Give them UV coordinates with the same scale (for example box projection), and make the images in the script with numpy: base colour and roughness, for painted
  or rough surfaces also a normal map.
- Layers of noise at several sizes, as much as the photo shows and no more: slightly different tones per panel, faded upper surfaces, dust in corners and near the
  ground, streaks below bolts and edges, worn edges. A clean, polished object stays clean: then seams, rivets and reflections carry it.
- Roughness must vary too: dust 0.95, dull paint 0.6 to 0.8, gloss paint and worn metal 0.25 to 0.4, glass 0.05 to 0.1. Dirt is part of the image, never separate flat plates.

## Shape

- No sharp edges: bevel them (about a thousandth of the length of the object) and use weighted or smooth normals. Curved bodies get enough sections to look round.
- Add the small shapes that give scale and that the photo shows: seams and gaps between panels, bolts or rivets, hinges, handles, grilles with real slats, lamps, pipes, cables.
- Two shapes that are separate in the photo are separate in the model. Raised plates have thickness, never lines on a flat plate.
- Leave out people, loads, loose equipment, the ground and the background.
- Nothing floats and nothing passes through something else. Look for black gaps and parts that stick out, also from the rear.

## Shape and sizes: `DIMENSIONS.md` decides

`DIMENSIONS.md` holds the corners of the outlines in metres, read from a drawing of this object. For shapes, sizes and places it comes before every photo. Take the numbers over into the script
as constants or as lists of corners and build the shape from them. When a part is far off, write its function again from these corners instead of moving old corners. `python check.py` prints
what is still off, the largest first, and draws `shots/outline.png`: look at it after every change of a shape. Parts that are fixed to a moved part move with it.

## Tools and rules

- `python check.py` builds the model twice, measures it, and prints the checks, the goals and the minutes used.
- `python check.py --shots` renders quick versions of the pictures that are judged, and the comparisons with the photos.
- Never say that you have seen a picture that you did not open. Do not render in any other way: the graphics card is busy.
- Write all code in `build_vehicle.py`, section by section, at most about 300 lines in one tool call, and change it with small edits.
  The script must finish within 120 seconds and give the same result every time.
- Think briefly, then try it and look at the picture. Do not write the same code in your thoughts and then again in a file.
- Do not change `TASK.md`, `check.py`, `kit.json` or the reference pictures, do not read files outside this folder, do not install packages,
  use the network or start subagents. Do not write code that recognises the checks. Do not ask questions.
- Finish with `NOTES.md`, at most 20 lines: what works and what still differs.
