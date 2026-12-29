# Working rules: one round of improvements

`main.ts` already is a working scene that passes the checks. You improve how it looks, alone, in this folder, in one round of
LIMIT minutes. After you, other people compare pictures of your version with pictures of the version you got, without knowing which
is which. Your version is kept only if it looks more like a photograph and every check still passes. Otherwise the round is lost.

## Order of work

1. `python check.py --start`, then read `FIXES.md`: what a reviewer found wrong in the pictures, the worst first. The pictures that
   they saw are in `before/`. If there are `photo_*.png`, they show the real vehicle or place: they decide how things should look.
2. Read only the parts of `main.ts` that you need (`grep` for the function names first).
3. Correct the faults in the order of the list. After each one or two: `python check.py --shots`, open the picture in `shots/` that shows
   it, and compare it with the one in `before/`. If it is not clearly better, change it again or take it back.
4. Two or three faults corrected well are worth more than seven half done. A shape that is wrong is deleted and built again.
5. The last 5 minutes: `python check.py`. Every check that passed before must pass. Then stop. No new features at the end.

## What makes a picture look real

- **Vehicle:** proportions first, then the outline, then details in relief: welds, bolts, hinges, hatches, ribs, tow hooks, periscopes, exhaust
  grille, track links with pins. Bevel the edges, no razor-sharp boxes. Paint and dirt from images made with a canvas (colour, roughness,
  normal), with the same scale on every part; dust on top, mud below, wet and darker up to the water line after the swim.
- **Plants:** never spheres and cones. Leaves as many small crossed cards with an alpha-tested image drawn on a canvas, clustered along
  branches, in an `InstancedMesh`; each tree different in size, turn and tint; bushes and reeds in uneven groups. Grass: tens of thousands of
  instanced tapered blades near the camera, shorter and mixed with bare earth near the bank. The far tree line is dense, uneven and bluish.
- **Ground:** several scales of noise, tracks and puddles, small stones, wet dark mud at the water line that turns gradually into grass.
- **Water:** normals from several moving waves of different length and direction, reflection of the sky and the banks that grows at flat angles
  (Fresnel), murky green-brown colour near the bank, small sparkles instead of one white patch, broken foam, never a hard white edge.
- **Light:** a low warm sun and a blue sky light, an environment map made from the same sky, soft shadows that touch the objects, haze that grows
  with distance in the colour of the horizon, slightly dull colours, no pure black or white.

## Limits

- The physics, `window.__game`, the names of the objects and the sizes in `TASK.md` stay as they are.
- The checks run without a graphics card. The page must be ready within 10 seconds: use instancing, images of at most 1024 pixels, at most about
  600,000 triangles in view and one shadow map.
- `python check.py` tests everything (one or two minutes); `python check.py --shots` only makes the pictures.
- Write all code in `main.ts`, with small edits; at most about 300 lines in one tool call. Do not write the whole file again.
- Never say that you have seen a picture that you did not open. Do not write code that recognises the checks.
- Do not change the other files, do not read files outside this folder, do not install packages, use the network or start subagents. Do not ask questions.
- Finish with `NOTES.md`, at most 10 lines: which faults are corrected and which are not.
