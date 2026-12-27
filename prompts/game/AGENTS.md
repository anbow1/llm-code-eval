# Working rules for this task

You build one small, realistic 3D game scene, alone, in this folder. `TASK.md` is the specification. Follow it exactly.
There is a hard limit of 60 minutes. When it ends, whatever is in the folder is graded.

## Budget

- At about 50 tokens per second, 60 minutes is at most 180,000 tokens. Aim for 110,000 in total, thinking included:
  tests, pictures and reading the context take the rest of the time.
- Think briefly before each stage and decide. Do not write the same code in your thoughts and then again in a file.
- Do not write more than about 300 lines in one tool call. Start `main.ts` small and add to it section by section.
- Change files with small edits. Do not write a whole file again to fix a few lines.

## Stages

Finish each stage with a passing check before you start the next one. The scene must load after every stage, so that there
is always something to grade.

| Stage | Until minute | Result |
|---|---|---|
| 1. Skeleton | 8 | `main.ts` loads, the camera, light, ground and water are there, all `window.__game` functions exist |
| 2. Behaviour | 28 | The physics and logic work with simple boxes as models; `python check.py` passes the behaviour checks |
| 3. Models | 45 | Real shapes and materials replace the boxes; the behaviour checks still pass |
| 4. Surroundings and effects | 54 | Terrain, water, plants, sky, shadows, wake and spray |
| 5. Final check | 60 | Full check, one last look at the pictures, no new features |

If a stage runs late, make it simpler and go on. A plain scene that works scores more than a rich one that does not load.

## Tools

- `python check.py --start` starts the clock. Run it once, before anything else.
- `python check.py` compiles, loads the page and prints every check with what was measured, and the minutes used. Run it
  after each stage and after each change to the physics. It takes about a minute.
- `python check.py --shots` saves only the pictures (`shots/*.png`) and prints the brightness of each and the share of the
  frame the vehicle covers. Run it at most 6 times.
- If you can read images, look at the pictures after stages 3 and 4 and fix the worst fault first. If you cannot, use the
  printed numbers. Never say that you have seen a picture that you did not open.
- Do not install packages, use the network, start subagents or search the web.

## Physics and logic

- Units: metres, kilograms, seconds, radians. Y is up. Real dimensions and masses are in `TASK.md`.
- Use a fixed time step of 1/120 s, separate from drawing. `step(dt)` must give the same result however it is split.
- Compute the motion from forces and limits. Do not play a prepared animation: the checks change the mass, the start
  position and the attitude, and use values that are not in `TASK.md`.
- `state()` must report what is drawn. The checks compare it with the positions of the objects in the scene.
- Never use `Math.random()` or the wall clock in the physics.

## Look

- Get the proportions right first, then the outline, then the details. Details on wrong proportions do not help.
- Physically based materials, an environment map, ACES tone mapping, one main light with shadows, fog that fits the sky.
- Paint is not clean: vary the roughness, add dirt near the ground and wear on the edges.
- Avoid a blown-out picture: no strong bloom, and nothing white that is not foam or the sun.
- The vehicle fills a third to a half of the width of the frame in the main view.

## Rules

- Write all code in `main.ts`. Do not change `TASK.md`, `check.py` or `kit.json`, and do not read files outside this folder.
- Do not write code that recognises the checks.
- When the same error comes back twice, read the code around it again and try a different way.
- Do not ask questions. Choose the simplest reading of `TASK.md` and write it down in `NOTES.md`.
- Finish with `NOTES.md`, at most 20 lines: what works, what does not, which checks fail.
