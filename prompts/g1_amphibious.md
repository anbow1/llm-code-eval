# g1_amphibious: prompt for comparisons

Suite `game` ([README](../README.md)). Send the **system** and the **user** prompt below unchanged, as two
messages (or, where the tool has no system prompt, the system text first and then the user text in one message).
The local models get exactly this, with 60 min and 131,072 tokens per task.

How the answer is run: one TypeScript file, bundled with esbuild against Three.js 0.187.0
(`three` and `three/addons/...`), compiled with `tsc --strict`, opened in Chromium at 1280 x 720
with a software WebGL renderer (SwiftShader).

**Chat or API:** save the whole reply as `g1_amphibious.md` (the ```ts block is taken from it).
**Agent harness** (Claude Code, Codex, Cursor and the like): add one line to the user prompt,
"Write the file to main.ts instead of replying with a code block.", then save it as `g1_amphibious.ts`.
Do not let the agent install other packages or add an HTML file: only the TypeScript file is used.

Grade it like a local run (it goes to the same tables and gallery):

```
python run_eval.py --suite game --tasks g1_amphibious --from-file answers/ --label <Model-Name>-<harness>
```

Optional `answers/g1_amphibious.json` with `{"minutes": 12.5, "tokens": 48000, "reasoning_tokens": 30000}` adds time and
tokens to the tables.

## System prompt

```text
You are an expert TypeScript and Three.js developer.
Write ONE complete TypeScript file for the browser.

Hard rules:
- Import Three.js as: import * as THREE from 'three';  Addons from 'three/addons/...'.
- The file must compile with `tsc --strict` with zero errors.
- Create the WebGLRenderer yourself and append its canvas to document.body. The page has no other HTML.
- Size the renderer from window.innerWidth / window.innerHeight and handle window resize (camera aspect + renderer size).
- Use renderer.setAnimationLoop for the render loop. Motion must use delta/elapsed time, not frame counts.
- Expose for testing:
    (window as any).__scene = scene;
    (window as any).__camera = camera;
    (window as any).__renderer = renderer;
- After the first frame is rendered, set (window as any).__ready = true.
- No external assets (no textures, models, fonts or network requests).

Reply with a single ```ts code block and nothing else.
```

## User prompt

```text
Build a small, realistic game scene: a BMP-1 (Polish BWP-1) infantry fighting vehicle drives down a river bank, swims
across the river and climbs out on the other side. It must float because of its volume and its mass. The checks change
the mass, the start position and the attitude, so a prepared animation fails. No shooting in this scene.

Units: metres, kilograms, seconds, radians. Y is up. Calm water level: y = 0. Water density 1000 kg/m3, g = 9.81.

World
- The river runs along z, at least from z = -200 to z = 200. Its bed is at y = -4 for |x| <= 12.
- The banks rise from the bed to y = 2 between |x| = 12 and |x| = 45, with a slope of 8 to 25 degrees where the vehicle
  drives (z near 0). For 60 <= |x| <= 200 the ground is flat (y = 2, bumps of at most 3 cm).
- groundHeight(x, z) returns the ground or river bed height that is drawn and that the tracks touch.
- Surroundings: grass, mud at the water line, reeds, trees and bushes, a far tree line, sky, a light haze.

Vehicle (real data)
- Mass 13 200 kg, length 6.74 m, width over the tracks 2.94 m, height about 2.0 m with the turret, ground clearance
  0.37 m. The watertight hull has a volume of 18 m3, spread over its length and width, so above 18 t it must sink.
- Six road wheels on each side (radius 0.3 m), a front drive sprocket, a rear idler, three support rollers, tracks with
  visible links. A low hull with a long, very flat ribbed front plate and a sharp nose, a small flat cone-shaped turret
  in the middle with a short gun barrel, a raised trim vane at the nose when swimming, hatches, rear doors, side skirts over the tracks.
- Model origin: the centre of the vehicle at the height of the bottom of the tracks. At heading 0 it faces +x. A
  positive heading turns it to the left (rotation about +y), positive pitch is nose up, positive roll is right side
  down. Apply them in the order heading, pitch, roll.
- Object names in the vehicle: hull, turret, gun_barrel, track_L, track_R, wheel_L1 ... wheel_L6, wheel_R1 ... wheel_R6.
  Name an antenna "antenna". The hull is the watertight body without the turret and the running gear.

Physics (fixed internal step of 1/120 s; compute it from forces, not from a path)
- Buoyancy: the submerged part of the 18 m3 at the current height, pitch and roll, split into many cells, so that it
  also gives the righting moments. At rest: submerged volume = mass / 1000. Heave, pitch and roll are damped: dropped
  from 0.5 m above its rest height, the vehicle dips below it and is calm after about 15 s.
- Ground: springs and dampers along both tracks, so that it follows the slope. Both can act at once at the water's edge.
- Drive: on land it accelerates over several seconds, up to 65 km/h. In the water the tracks push it to 7 km/h
  (1.94 m/s) at full throttle, against a drag that grows with speed. Without throttle it slows down gradually.
- Steering: steer = 1 turns right (the heading decreases), -1 turns left, on land and in the water.
- Waves of a few centimetres when waves are on; the vehicle moves with them.

window.__game = {
  paused,                 // boolean; the render loop calls step(delta) only while it is false; drawing never stops
  vehicle,                // the vehicle's THREE.Object3D, placed and rotated as in state()
  reset({ x, y, z, heading, pitch, roll, mass, waves, autopilot }),
                          // every field optional; t = 0, all speeds 0, controls 0. Without y the vehicle starts on the
                          // ground, or at its rest height in deep water. Defaults: x = -55, z = 0, the angles 0,
                          // mass 13 200, waves true, autopilot true
  control({ throttle, steer }),   // -1 to 1 each; used while autopilot is false
  step(dt),               // advances the simulation by dt seconds, for any dt from 0.001 to 60
  state(),                // { t, x, y, z, heading, pitch, roll, vx, vy, vz, mass, submergedVolume (m3), afloat,
                          //   wheelAngle (radians rolled by the road wheels) }
  groundHeight(x, z)
}
- afloat is true when the water carries the vehicle and the tracks do not touch the ground.
- step() also moves the drawn objects, or the next frame does. The result must not depend on how the time is split.
- Autopilot: drives from the near bank to x = 60 on the far side at a careful speed in less than 150 s, then stops there.
  On the page, start the crossing again after a few seconds. Do not restart it inside step().

Picture
- As realistic as possible, like a photograph: physically based materials, an environment map, ACES tone mapping, a sun with
  soft shadows. Olive green paint with dust, mud near the tracks, worn edges and wet sides after the swim.
- Water with moving waves, reflections, a colour that depends on depth and foam at the banks. An object named "wake" in the
  scene (bow wave, foam trail and churned water behind the tracks) that is visible only while it swims and moves.
- A chase camera from the side and slightly above. The vehicle fills 30 to 60 % of the width of the frame, and the camera
  never goes under the water or the ground.
- Keys: W A S D take over from the autopilot, R restarts. A small line of text shows speed, draught and "afloat" / "on tracks".
```
