# Working rules for this task: high quality

You build one 3D vehicle with a Blender Python script, alone, in this folder. `TASK.md` is the specification. The goal is a model that
could be mistaken for a photo at first sight. You have 120 minutes, and they are there to be used: passing the checks is the start of
the work, not the end.

## Order of work

1. **Look (5 min).** Run `python check.py --start`. Open `reference.png` and every `ref_*.png` (enlarged parts of it). Write what you see into
   `REVIEW.md`: at least 25 separate shapes, each with its place, its size against the length of the vehicle, and its colour.
2. **Build (to about minute 35).** All shapes, until `python check.py` passes every check.
3. **Review rounds (to about minute 105).** At least 8 rounds. In each round:
   - run `python check.py --shots` and open `shots/compare.png` (the photo beside your model), and one or two of the other pictures;
   - write the 5 biggest differences into `REVIEW.md`, the worst first: proportions, then outline, then shapes, then surface;
   - fix all 5, run `python check.py`, and start the next round.
   Every round must find something new. "Looks good" is not a result: look at another part (nose, lights, front plate, side armour, skirts,
   wheels, track, turret front, sights, launcher, roof, rear).
4. **Surface: at least 3 of the rounds.** See below.
5. **Finish.** Only when `python check.py` says `READY`. It says so after 8 rounds with all checks and goals met, or after minute 105.

## Surface: what makes it look real

Even, clean colour is what makes a model look like a toy. Plain material values are not enough for the paint.
- Give every painted part UV coordinates with the same scale (for example box projection: about 512 pixels per metre), and make the images in the
  script with numpy: base colour, roughness and a normal map for the paint, base colour and roughness for rubber, steel and wheels.
- Layers for the paint colour, each made of noise at several sizes: slightly different greens per panel; faded upper surfaces; dust that grows
  towards the ground and in corners; dried mud with a ragged edge on the lower part, the mudguards, wheels and tracks; thin vertical
  streaks of dirt and rust below bolts, hinges and edges; chipped edges with a lighter tone; scratches.
- To know where the corners and edges are, bake ambient occlusion with Cycles on the CPU (small image, few samples), or compute it per
  vertex, and multiply it into the dust and the base colour.
- Roughness must vary too: mud 0.95, dry paint 0.6 to 0.8, worn steel 0.35. Mud is part of the image, never separate flat plates.
- Real objects are never perfect: vary the angle, height and spacing of bolts, tiles, links and panels by a few millimetres (seeded).

## Shape

- No sharp edges anywhere: bevel every edge (3 to 15 mm) with 2 segments, and use weighted normals.
- Add the small shapes that give scale: weld beads, bolts with washers, hinges, handles, hooks, cables to the lights, gaps between
  panels, vision blocks, grilles with real slats, track pins and guide teeth, holes in the sprocket.
- Nothing floats and nothing passes through something else. Look for black gaps and parts that stick out, also from the rear.

## Tools and rules

- `python check.py` builds the model twice, measures it, and prints the checks, the goals and the minutes used.
- `python check.py --shots` renders the pictures that are judged and `shots/compare.png`. It takes one to three minutes.
- Never say that you have seen a picture that you did not open. Do not render in any other way: the graphics card is busy.
- Write all code in `build_vehicle.py`, section by section, at most about 300 lines in one tool call, and change it with small edits.
  The script must finish within 120 seconds and give the same result every time.
- Think briefly, then try it and look at the picture. Do not write the same code in your thoughts and then again in a file.
- Do not change `TASK.md`, `check.py`, `kit.json` or the reference pictures, do not read files outside this folder, do not install packages,
  use the network or start subagents. Do not write code that recognises the checks. Do not ask questions.
- Finish with `NOTES.md`, at most 20 lines: what works and what still differs from the photo.
