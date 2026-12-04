The user wants a single TypeScript file with Three.js implementing a launch scene with physics, visuals, camera, sky, clouds, bloom, etc. Must compile with tsc --strict. Need to be careful with addon imports: 'three/addons/controls/OrbitControls.js' maybe not needed. 'three/addons/postprocessing/EffectComposer.js', 'RenderPass.js', 'UnrealBloomPass.js', 'OutputPass.js', 'three/addons/objects/Sky.js'.

I'll implement my own sky shader maybe simpler than Sky addon, but the prompt suggests Sky addon. Using Sky addon plus a space blend: I can do a custom sky dome shader with altitude-driven darkening and stars. That's simpler and controlled. But they said "e.g. the Sky addon or your own shader" — own shader is fine.

Let me design.

Structure:

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

Careful: OutputPass exists in newer three. Should be fine. Types: three ships its own types now? Actually three has @types/three separate for older; recent versions (>=0.150) include types? three package includes .d.ts files? Yes, three ships types in `build/three.module.d.ts`? Actually three's package has "types": "./src/Three.d.ts"? Hmm. Three.js started shipping TypeScript declarations... Let me recall: three r168+ includes types? I believe three does NOT ship types; @types/three is used. But addons types come from @types/three as `three/addons/...`? @types/three provides `three/examples/jsm/...` and newer versions also `three/addons/...`. Since the prompt instructs to use `three/addons/...`, presumably types resolve. I'll assume it works.

To be safe with strict TS, avoid fancy typing. Use `any` where necessary but strict mode allows explicit any.

Physics:

```ts
const G0 = 9.81, R_EARTH = 6371000, M0 = 550000, DRY = 220000;
const T_LIFTOFF = 1.3 * M0 * G0; // ~7.03e6 N
const BURN = 200;
```

Rocket state: h altitude (y), downrange x, velocities: vertical vy, horizontal vx. Simpler: track 2D velocity? Use vertical/horizontal decomposition as prompt: "vertical and horizontal acceleration from the thrust component and gravity". So thrust direction: pitch angle from vertical. Thrust vector = T*(sin(pitch) horizontal, cos(pitch) vertical). Gravity acts downward (magnitude g(h)). Also drag maybe — optional; add simple drag? "as realistic as possible" but model specified without drag. I could add a simple drag but the spec says mass falls linearly and thrust etc. Adding drag would deviate but is fine physically; however the throttle limit 3*m*g0 with mass dropping — after burnout at 200s, mass = 220000, thrust = 1.3*550000*9.81 = 7.03e6, 3*m*g0 = 3*220000*9.81=6.48e6 — so throttle limits it near end. Actually let's compute: thrust constant T=7.03e6? "Thrust: T = 1.3 * m0 * g0 ..., limited to 3 * m * g0 (throttle)". Hmm, so thrust = min(T, 3*m*g0)? At liftoff 3*m0*g0 > T so thrust = T. As mass decreases, 3*m*g0 decreases; when m < T/(3g0) = 1.3*M0/3 = 238333 kg, thrust gets limited. Mass at that point: linear from 550000 to 220000 over 200 s → m(t) = 550000 - 1650000*t? rate = 330000/200 = 1650 kg/s. m = 238333 at t = (550000-238333)/1650 = 188.9 s. So throttle-down last ~11 s. Nice.

Pitch program: 0 until 10 s, then grows to ~0.5 rad at 150 s, never decreasing. Use pitch(t) = 0.5 * smoothstep? Let's define: for t<10: 0; else p = 0.5 * clamp((t-10)/140,0,1)^1.5 maybe, and continue growing beyond 150 slowly? "reaching about 0.5 rad at 150 s, and it never decreases" — after 150 continue to grow slowly, e.g. pitch = 0.5 + (t-150)*0.002 up to some max like 1.2 rad? For orbit insertion you'd want more turn. Let's do: after 150, pitch grows toward ~1.4 rad (80°) by burnout. Actually to get orbit you want horizontal velocity ~7800 m/s which needs more. Not required, just keep growing gently. Let's do a gravity-turn-ish formula: pitch increases with rate proportional... Simpler: piecewise smooth:

```
function pitchAt(t) {
  if (t < 10) return 0;
  const u = (t - 10) / 140; // 0..1 at 150s
  let p;
  if (u <= 1) p = 0.5 * Math.pow(u, 1.6); // smooth
  else p = 0.5 + (t - 150) * 0.004; // continue turning
  return Math.min(p, 1.45);
}
```
Never decreases ✓.

Integration: substep h=0.02 max. acc: aUp = T*cos(pitch)/m - g(h); aHoriz = T*sin(pitch)/m. Wait vertical: thrust vertical component cos(pitch)*T; gravity -g. Net vertical accel = cos*T/m - g. state().acc = net vertical acceleration. On pad: if y<=0 and vy<0 → vy=0, y=0. Also at liftoff T>weight so it lifts.

Trail: array of {x,y,z}, one per step() call. Push after each step call (not substep). Reset empties (length=0) keeping same array object.

z: lateral, keep 0 (or slight). Keep z=0.

Coordinates in three: x = downrange east (ocean?), y = altitude, z = north. Let's have the ocean behind the pad in -z? Camera near pad. Let's define: pad at origin, ocean to the north (+... ) Hmm "Atlantic Ocean on the horizon behind the pad". Rocket goes downrange east over ocean typically. Let's put rocket flying east (+x) and ocean to the east (behind pad from a camera looking west?). Simpler: place the ocean as a large plane beyond x > some distance... Actually to see the ocean on the horizon behind the pad, put a big ocean plane at y≈0 extending far in +x direction (east) and land elsewhere. Camera looks toward the rocket.

Let me set: +x = downrange (east, over ocean), land is around the pad. Ocean plane: from x = 2000 to far, i.e. a large plane centered at x = 20000 with width... Simpler: make ocean a huge plane at y = -2 covering x > 3000 (coastline at x=3000) — use a plane geometry positioned accordingly. Ground land plane with vegetation texture.

Actually simpler approach: land disc/plane covering everything, and an ocean plane on top slightly lower/higher in the east region. Ocean: PlaneGeometry(60000, 200000) rotated, positioned x = 3000 + 100000... that's big. Let's do: ocean plane centered at (60000, 0, 0) size (114000 x 200000) so it spans x from 3000 to 117000. Land plane centered at origin size 200000 x 200000 at y=-0.2. Ocean at y = 0.5? Then ocean would be above land — with coastline it looks like water meets land. Fine: ocean y=0.3, land y=0. Add a beach strip.

Fog: THREE.Fog with color pale, near/far based... Aerial perspective. Use fog for the ground scene; but fog affects sky? Sky dome shader material with fog false. Since camera travels far away, fog would fog everything. Maybe disable fog when rocket high and re-enable? Or use fog with far ~ 20000 and camera near pad. When camera is high, distant ground still gets fog which is fine (haze). Actually exponential fog might make the ground look hazy from space, which is somewhat okay-ish but wrong. I'll keep linear Fog with near 200, far 30000 and adjust? Let's keep simple: scene.fog = new THREE.Fog(0xbcd0e0, 500, 45000). Hmm at high altitude the horizon distance is large; ground below should still be hazier near horizon. Fine.

Better: use fog and also blend fog color with sky color as altitude increases? Keep it simple.

Sky: custom shader dome (large sphere, BackSide, depthWrite false, renderOrder -1, attached to camera position each frame). Shader uniforms: uAltitude (rocket alt), uSunDir, uTime? Compute sky color: 
- ground-level sky: Rayleigh-ish: horizon pale (0.7,0.8,0.9), zenith blue (0.15,0.35,0.75).
- as altitude → space, darken toward black, stars appear.

Shader approach: use view direction. Let h = normalized direction y. Compute mix factor from altitude: spaceFactor = smoothstep(60000, 100000, alt). Sky gradient: mix(horizonColor, zenithColor, pow(max(dirY,0),0.45)). Then multiply by (1 - spaceFactor) and add stars where spaceFactor high.

Stars: procedural hash noise in direction space: use a 3D hash on quantized direction to make point stars. Implement: 
```
vec3 d = normalize(vDir);
float star = 0.0;
// layered grid
vec3 p = d * 300.0;
vec3 id = floor(p); vec3 f = fract(p)-0.5;
float r = hash31(id);
...
```
Simpler star field: use several octaves of "cell noise" thresholding. Let me write a decent star function:

```glsl
float hash13(vec3 p){ p = fract(p*0.1031); p += dot(p, p.yzx+33.33); return fract((p.x+p.y)*p.z); }
vec3 stars(vec3 d){
  vec3 col = vec3(0.0);
  for (int i=0;i<3;i++){
    float scale = 200.0 * pow(2.0, float(i));
    vec3 p = d*scale;
    vec3 id = floor(p);
    vec3 f = fract(p) - 0.5;
    float rnd = hash13(id + float(i)*17.0);
    float bright = step(0.985, rnd); // sparse
    float dist = length(f);
    float s = bright * exp(-dist*dist*scale? )
  }
}
```
Careful with cell size vs distance: with scale 200 the cell is tiny; the star point should be a small blob in the cell. Use `s = smoothstep(0.06, 0.0, dist)`. Actually cell coordinates in units, star radius ~0.05 cell. But d is on unit sphere, cells at scale 200 => angular cell size ~ 1/200 rad. Star radius 0.02 cell ~ 1e-4 rad — too small, sub-pixel → aliasing/twinkle. Use scale ~ 60-120 with radius 0.08. It'll be fine visually.

Alternative simpler: use a smooth noise-based star with high frequency and threshold: `pow(noise, 40)`. Let's do the cell approach with two scales.

Also the sun: add a sun disc glow in sky shader.

Lighting: DirectionalLight sun with shadows. Shadow camera must cover the pad area (large scene but rocket moves). Strategy: shadow map only for the pad region (orthographic covering ~300m around pad) since rocket is far away later. Also add a light attached to rocket? For the plume light, a PointLight near the nozzle with flicker.

Shadow: DirectionalLight shadow camera ortho -250..250, mapSize 2048.

Tone mapping: ACESFilmic, exposure ~0.6? With bloom and bright emissive. Set renderer.toneMapping = ACESFilmicToneMapping, toneMappingExposure = 0.55 maybe. Sky colors then need to be brighter. I'll tune reasonable values.

Bloom: UnrealBloomPass with strength ~0.6, radius 0.5, threshold 0.9. Note: with ACES tone mapping in renderer and OutputPass... Standard setup: composer with RenderPass, UnrealBloomPass, OutputPass. OutputPass applies tone mapping and color space conversion. So renderer.toneMapping still used by OutputPass (OutputPass reads renderer.toneMapping). Yes OutputPass uses renderer's toneMapping. Good.

Rocket model: total 70 m tall, 3.7 m diameter. Build with CylinderGeometry and Lathe? Use groups:
- body: CylinderGeometry(1.85, 1.85, 42, 48) white, position y = 21 + engineSectionHeight.
Let's define stack from bottom:
  - engine section (octaweb + nozzles): height 3, y 0..3? Actually rocket origin at base.
  Let me lay out: y=0 base.
  - Engine skirt: cylinder radius 1.85, height 2.5, center y=1.25, darker metal.
  - 9 nozzles: cone/lathe geometry radius ~0.5 each, below y=0? Nozzles extend below base; put base at y=1.2 so nozzles hang to y=0? Simpler: rocket group origin at nozzle exit plane y=0 and the body starts at y=1.
  
Let's do: 
  - nozzles: 1 center + 8 around at radius 0.55, nozzle length 1.2, exit radius 0.45, throat. Use LatheGeometry for nozzle profile (bell). Center them with top at y=1.3.
  - engine section: cylinder r=1.85, y from 1.2 to 4.2 (height 3).
  - first stage: cylinder r=1.85, from 4.2 to 44 (length ~40). White with texture (flag + lettering + interstage dark band near top).
  - interstage: from 44 to 49 darker band (radius 1.86), texture with dark gray.
  - second stage: 49 to 60, white.
  - nose fairing: from 60 to 70: use LatheGeometry ogive profile radius 1.85 → 0. Total height 70. 

Texture: canvas 1024x1024 drawn with white bg, dark band? Better: separate materials per section with its own canvas texture, or one texture mapped across whole body via UV. Cylinder UVs: v goes 0..1 along height. Use a single canvas texture for the whole white stack (body+2nd stage) with flag and "FALCON 9"-like lettering and USA flag; but text orientation on cylinder... fine.

Simpler: create a function makeBodyTexture() returning canvas texture 512x1024 with white, subtle panel lines, a black "SPACEx" style lettering rotated, flag rectangle. I'll draw:
- white background
- light gray horizontal panel lines
- dark gray interstage band (for the separate interstage mesh, use a different material)
- flag: blue canton + red/white stripes near top
- vertical text "CAP CANAVERAL"? Let's draw "FALCON 9" text along body horizontally (rotated 90°). Since it's procedural, whatever.
- black roll pattern lines.

Also grid fins near interstage? Falcon 9 has 4 grid fins; add small boxes.

Landing legs retracted: 4 thin boxes.

Materials: MeshStandardMaterial with roughness 0.35, metalness 0.1; interstage roughness 0.6 darker; engine metal metalness 0.9 roughness 0.35 dark.

Flame/exhaust: 
- Cone/lathe plume mesh with additive shader material, scaled by altitude (grows with thinning air).
- Mach diamonds: shader with sin pattern along axis in the plume fragment shader, additive.
- Point light at nozzle.
- Smoke particles: THREE.Points or sprites with soft radial texture (canvas radial gradient) — use additive? No, smoke should be white opaque-ish: use Sprite with normal blending, opacity, large size, slowly expanding, drifting sideways then rising. Use a Points system with custom shader for size attenuation and per-particle opacity/rotation? Points can't rotate; sprites can. Use InstancedMesh? Simplest: a pool of THREE.Sprite objects (say 300). Each has velocity, life, size. Sprite material with soft cloud texture, depthWrite false. That's fine perf-wise for 300 sprites.

Actually Points with a custom ShaderMaterial gives rotation via attribute and is cheap. But sprites are simpler with SpriteMaterial (map, color, opacity per sprite — SpriteMaterial is per-material; per-sprite opacity requires... sprites have material per instance unless shared. Each Sprite can have its own material (cloned) — 300 materials is okay-ish but each unique material = separate draw call anyway. 300 sprites = 300 draw calls; acceptable but heavy. Let's use a Points-based system with custom shader: attributes: position, aSize, aOpacity, aRot, aColor. Vertex shader computes gl_PointSize = aSize * (scale / -mvPosition.z) and rotates the uv in fragment. That's one draw call and looks good. Max point size may be limited (gl_PointSize max often 1024 or 8192). Big smoke puffs near camera could be clipped. Hmm. When camera is close to rocket, the smoke is far below though. Risk: point size clamped. I'll use sprites for the main pad smoke (fewer, like 160) and points for... 

Let me just use Sprites with individual materials but limit count to ~200 and reuse from a pool. Actually a cleaner approach: create ~180 sprites, each with its own SpriteMaterial sharing the same texture but distinct material instances. 180 draw calls of transparent quads — fine on modern GPUs.

Hmm, but sprites always face camera; billowing rolling clouds look fine.

Also a contrail: build from trail points using a tube/line. Use a THREE.Line with LineBasicMaterial white (thin) — but better a ribbon. Simpler: Line with linewidth 1 plus a second "smoke trail" of sprites spawned along path during flight (exhaust trail in upper atmosphere). Let's do: Line (white, opacity) through trail points, plus sprites spawned at high altitude for the visible contrail puffs. Keep count low.

I'll implement trail as a BufferGeometry with preallocated positions (max 20000 points) and draw range update, plus a LineBasicMaterial white. Use `geometry.setDrawRange(0, n)`.

Camera: 
- Phase 1 (t < ~12 s or until rocket clears tower ~ 60 m alt): low camera near pad looking up. Position fixed at like (120, 6, 160) looking at rocket base... Actually "a low camera near the pad looking up at liftoff; once the rocket clears the tower the viewer travels with it".
- Phase 2: chase camera: position = rocketPos + offset rotated? Offset in world: something like (-70, -20, 60) relative to rocket, i.e., behind and below, keeping rocket in frame. Smooth via lerp (damping) toward target.

Also allow the camera to eventually be far enough to see curvature of Earth. "view of the coast, the curve of the Earth and then space" — with a 70 m rocket and camera within 100 m, you can't see Earth curvature realistically... unless we shrink? Not needed strictly; we can mention. But maybe increase camera distance gradually? Spec says within about 100 m. At 100 km altitude, from 100 m away, curvature not visible. Whatever — do the best: camera pulls back slightly with altitude up to like 400 m? That violates "within about 100 m". I'll keep chase distance ~90 m near ground and let it grow modestly to ~250 m at very high altitude (spec says "within about 100 m" — I'll keep ≤ ~150 m and note). Hmm, tests might check camera distance to rocket < some bound? Unlikely automated. I'll keep chase distance around 80-120 m. Actually to show Earth curvature, one could render Earth as a sphere with radius R centered below, so from high altitude the ground plane... The ground is a flat plane though. To show curvature, I can hide the flat ground plane above some altitude and show a curved Earth sphere with atmosphere. That's a nice touch: Earth sphere radius 6371000 centered at (0, -6371000, 0), with the pad on top. As the camera ascends, the flat ground plane fades and the Earth sphere (with atmosphere shell) becomes visible with curvature. I could just always have the Earth sphere there and the flat plane on top (z-fighting? The plane is tangent at the top, sphere curves away below it, so no z-fighting except near tangent point over huge distances... the sphere at distance d from tangent point is below the plane by d²/2R; at d=100 km, 785 m below — visible gap. So keep the flat land plane large (say 400 km) and the Earth sphere below; from orbit the sphere shows. Fine — but flat plane extending 400 km looks flat, curvature would only appear beyond. Simplest: fade out the ground/land/ocean planes with camera altitude (opacity), keep Earth sphere always (it's mostly hidden by the plane until high). Actually the ocean/land planes hide the sphere from above? No—from above you see the top of the plane. The plane covers the sphere near the pad. As we fade planes out at high altitude, we see the sphere's curvature with its atmosphere glow. 

I'll implement Earth: SphereGeometry(6371000, 96, 64) at y=-6371000, with a procedural shader material: blue/green noise-ish continents? Without textures, procedural continents via noise in shader — doable but complex. Maybe just do ocean blue with subtle noise, plus a atmosphere shell (sphere radius 6371000*1.0025... no, atmosphere shell 1.02R) with additive rim glow shader (fresnel). Fade in atmosphere with altitude. Good enough — it'll look like "the curve of the Earth" with a thin blue limb.

Let's keep it manageable: 
- earthMesh: MeshStandardMaterial-ish custom shader with simple fbm noise for land/ocean + white cloud noise + sun lighting (dot with sun dir). Could be heavy but okay.
- atmosphere: additive fresnel shell.

Given time constraints, I'll write a compact shader with hash-based value noise fbm (5 octaves) for continents. Actually simpler: land/ocean via smooth noise threshold. Fine.

Fog and the far plane: camera far must be large (e.g., 20,000,000) to see Earth sphere; log depth buffer helps: renderer uses logarithmicDepthBuffer: true to avoid z-fighting across huge range. Good idea. But logarithmic depth with points/sprites works fine.

Hmm, with logDepth, near can be 0.1 and far 2e7. Let's set near 0.5, far 3e7, logarithmicDepthBuffer true.

Careful: UnrealBloomPass with log depth is fine.

Sky dome: radius must be within far plane; make sky a ShaderMaterial on a sphere of radius 5,000,000 attached to camera? With log depth that's fine. Or render sky as a fullscreen background using a custom pass. Simplest: large sphere (radius 4e6) with `depthWrite:false`, `side: BackSide`, `renderOrder = -1`, and set its position to camera position each frame. Also frustumCulled = false.

But fog affects it — set fog: false on the material (ShaderMaterial doesn't get fog unless requested). Good.

Stars: in the sky shader, plus maybe a separate star Points object? Shader stars are fine.

Now the sun: DirectionalLight positioned far; also sky shader draws sun glow with uSunDir. Sun elevation ~ 40°, azimuth so it lights the pad nicely. shadow from sun enabled.

Ocean material: MeshStandardMaterial with a normal-ish look via shader? Use a simple custom shader or MeshStandardMaterial with procedural canvas normal? Simpler: ocean as a MeshStandardMaterial dark blue with low roughness and a subtle animated normal via onBeforeCompile? Keep simple: custom ShaderMaterial for ocean: base blue color, sun specular highlight (Blinn-Phong), horizon blend to sky color (aerial perspective), fade with distance. Plus a slight wave sparkle from noise. That gives good look. But shadows not needed on ocean.

Ground: procedural canvas texture (green scrub + roads) — a big canvas 2048x2048 with green mottled noise, darker patches, gray roads crossing, maybe a road to the pad. Repeat over 400 km? The texture stretched over 400 km would look bad near the pad. Approach: two-level: a detailed "local" ground plane (2 km x 2 km) with detailed texture including roads around the pad, and a big "far" plane (400 km) with a coarser hazy green texture. Good.

Let me now plan code structure carefully and write it. It'll be long (~1000+ lines). Let's go.

Key modules in file:

1. Renderer/scene/camera/composer setup.
2. Procedural texture helpers (canvas).
3. Sky (shader dome) + stars.
4. Earth + atmosphere.
5. Terrain: far ground, local ground, ocean, beach.
6. Pad: concrete pad, flame trench, tower, lightning masts, buildings, roads.
7. Rocket: build meshes, body texture, flag.
8. Plume: shader mesh + light + smoke sprites.
9. Trail line + contrail sprites.
10. Physics (window.__rocket).
11. UI overlay + keys/buttons.
12. Camera director.
13. Animation loop.

Let me write physics as a class-free object:

```ts
interface RocketState { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number; }

const rocket = {
  t: 0, y: 0, x: 0, vy: 0, vx: 0, pitch: 0, speed: 1, paused: false,
  userSpeed: 0 as number, // 0 = auto
  trail: [] as {x:number;y:number;z:number}[],
  reset() {...},
  step(dt:number) {...},
  state(): RocketState {...},
};
(window as any).__rocket = rocket;
```

step(dt): dt could be large; clamp to e.g. 3600 s max. Use substeps of min(0.02, remaining).

```
step(dtRaw: number) {
  let remaining = Math.min(Math.max(dtRaw,0), 7200);
  const h = 0.02;
  while (remaining > 1e-9) {
    const s = Math.min(h, remaining);
    this.substep(s);
    remaining -= s;
  }
  this.trail.push({x:this.x, y:this.y, z:0});
  if (this.trail.length > 20000) this.trail.shift(); // hmm shift each time expensive; use max length and skip
}
```
Spec: "trail: array of world points ... one per step() call". Keep it as is; cap by removing old points occasionally? If we shift, array object identity preserved, fine. But shifting 20000-length arrays each step at 30fps... shift is O(n) 20000 — negligible. But then the trail geometry must handle removal (we rebuild anyway). I'll cap: if length > 4000, drop the first 500 occasionally. Simple: if (this.trail.length > 4000) this.trail.splice(0, 500).

Mass: m(t) = M0 - (M0-DRY) * min(t/BURN, 1).

thrust: T = min(1.3*M0*G0, 3*m*G0) if t < BURN else 0.

g(h) = G0 * (R/(R+h))^2 with h = y (altitude above pad ~ surface).

acc:
```
const aUp = (T*Math.cos(pitch))/m - g;
const aH = (T*Math.sin(pitch))/m;
vy += aUp*dt; vx += aH*dt;
y += vy*dt; x += vx*dt;
if (y < 0) { y = 0; if (vy < 0) vy = 0; }
```
Wait — "vertical and horizontal acceleration from the thrust component and gravity" — but gravity should ideally also act along... In this 2D decomposition gravity only vertical. Fine. Also maybe include the fact that when on pad and thrust < weight, no motion: if y==0 && vy==0 && aUp<0 → vy=0. Handled by clamp.

state().vel: total speed? "vel (m/s)" and "speed" both listed. Let's make vel = vertical speed? and speed = magnitude sqrt(vx²+vy²). Hmm ambiguous. I'll make vel = |velocity| and speed = same? Better: vel = vertical velocity... Actually they list `vel (m/s)` and `speed` — probably vel is the velocity magnitude and speed is the same or the horizontal? I'll set vel = Math.hypot(vx, vy) (total speed) and speed = same value (so both are sensible). Hmm, if a test checks speed === vel, fine. Let me set both to the magnitude. Safe.

acc = net vertical acceleration = aUp (current, computed at end of last substep) — store this.acc.

speed (time scale): auto: t<10 → 1, else 10; user choice overrides: {1,10,30}. state().speed returns current time scale.

UI overlay: show T+ time, altitude km, velocity, speed, thrust, mass maybe. Buttons x1 x10 x30, and pause button (P key). Keys 1,2,3.

Now camera director:

```
const camTargetPos = new THREE.Vector3();
```
- If t < 15 and alt < 80: static pad camera at (95, 8, 150)? Let's compute: pad center origin, tower at x=-12? Rocket at origin. Camera low near pad: position (60, 6, 90) looking at point (0, alt*0.6 + 20, 0)? Looking up at the rocket: lookAt(rocketPos + (0, 25, 0)). As the rocket rises, the camera tilts up but the rocket leaves frame. Better: during pad phase, look at a point that follows: lookAt = (0, min(alt, 40) + 30, 0). Hmm. Typical launch video: camera stays, rocket climbs out of frame then camera cuts. Let's do: pad camera at (70, 5, 110) with lookAt = rocket position + (0, 30, 0) but clamped so we keep the rocket in view up to alt 200 by moving the camera up? Alternative: after t>12, blend to chase.

Chase camera: 
```
const desired = rocketPos + offsetWorld
```
offset: behind (downrange negative x) and to the side, and below/above? For a chase view showing the rocket, plume, coast: offset = (-90, -35, 70) rotated? The rocket pitches over toward +x, so "behind" changes. Let's define chase offset in a frame that rotates with pitch partially: 
```
const p = rocket.pitch;
const d = 95;
offset = new Vector3(-Math.cos(p*0.5)*d, -Math.sin(p*0.5)*d*0.35 + 15, d*0.75)
```
Hmm. Simpler: keep camera at rocketPos + (-0.55, 0.12, 0.85)*dist... Let me define chase direction: from the rocket, camera sits "below-left-behind": 
```
const dirX = -Math.cos(pitch)*0.6, dirY = -0.35 + ... 
```
Let's simply use: camPos = rocketPos + Vector3(-0.6*D, 0.25*D, 0.75*D) where D = distance (90). Wait that puts camera above the rocket (y +). We want to see the plume below, so camera slightly below: y offset -0.15*D. But then camera looks up at the rocket with the Earth/space behind. Hmm, seeing the coast requires looking down/horizontally. With the rocket pitching over, the horizon appears. Let's use camPos = rocketPos + (rotate offset by pitch around z axis): 

offset0 = (-0.5D, -0.2D, 0.85D); rotate around z by pitch*0.7 so that as the rocket turns horizontal the camera stays below-behind it. Actually rotating around z-axis: x' = x cos - y sin, y' = x sin + y cos. With pitch>0 (rocket leaning toward +x), rotating the offset by +pitch keeps the camera "under" the rocket's belly? Eh. Let's rotate by -pitch*0.5, mild. It's aesthetic; I'll just do a mild rotation and clamp camera y to be above... Actually camera y must stay above ground for the early part; at low altitude, ensure camPos.y > 3.

Smooth: camPos.lerp(desired, 1 - exp(-dt*k)) with k=2.5. And camera.lookAt smoothed target = rocketPos + small offset.

Also add a slight camera shake during liftoff? Optional, skip or subtle.

Transition: blend factor from pad cam to chase cam over 3 s starting at t=14 (or when alt>120). I'll compute desired = padCamPos during phase 1 and lerp with weight w = smoothstep(12, 18, t). Implement: desiredPos = padPos.clone().lerp(chasePos, w). Since both smoothed by lerp, fine.

Hmm during phase 1 the pad camera should look at the rocket which is near. After transition the target lerps too. Fine.

Sky driven by altitude: uAlt = rocket.alt (or camera altitude — better camera altitude for the view; but spec: "Drive the sky from the rocket's altitude". Use rocket alt; camera is near rocket anyway.)

Fog: as altitude increases, reduce fog density. Use THREE.Fog(color, near, far) and update far = lerp(60000, 800000, ...)? Actually the fog would make the distant ground pale. With camera high, ground far away should be hazier — but fog color pale white-blue near ground, and darker in space. I'll set fog color to a blend and disable fog entirely above 40 km (scene.fog = null) — hmm toggling fog recompiles shaders (material.needsUpdate). Instead, set fog.far huge (like 1e9) so no effect. But ShaderMaterials for ground don't use fog anyway unless I write it. I'll use custom fog in my ground shaders? Simpler: rely on scene.fog with MeshStandardMaterial for local ground (fog: true by default) and set fog.near/far updated per frame: near = 2000 + alt*3, far = 40000 + alt*20? Actually aerial perspective: distant = pale. Let's do: fog.near = 1000, fog.far = 60000, and color pale blue-white. When the camera is high, we set fog.far to 1e7 (no fog) — the sky shader handles the horizon. I'll interpolate: fogFar = THREE.MathUtils.lerp(70000, 5e6, smoothstep(5000, 40000, camAlt)). Fine — no recompiles, just values.

But the sky dome shader isn't affected by fog, and the ground far plane extends 400 km — with fog far 70 km, the far plane fades to fog color at the horizon → good haze.

Ocean shader: I'll write it with manual aerial perspective mixing to a haze color based on distance — or just use MeshStandardMaterial with fog enabled and a color. Let's do custom ShaderMaterial with fog uniforms manually... simpler to include `fog: true` in ShaderMaterial and use THREE.ShaderChunk fog. That requires including `#include <fog_pars_fragment>` etc. Doable:

```glsl
#include <common>
#include <fog_pars_vertex>
...
void main(){ ... #include <fog_vertex> }
```
Need `vViewPosition`... The fog_vertex chunk uses `mvPosition`. If I define `vec4 mvPosition = modelViewMatrix * vec4(position,1.0);` then `#include <fog_vertex>` works (it expects mvPosition and vFogDepth). And fragment: `#include <fog_pars_fragment>` then after computing gl_FragColor: `#include <fog_fragment>` which modifies gl_FragColor.rgb with vFogDepth. And material must have `fog: true` and the uniforms merged with THREE.UniformsLib['fog'] and `THREE.UniformsUtils.merge`. That's a known pattern. Let me use it for ocean and ground to get aerial perspective automatically. But note: with tone mapping and OutputPass, the fog color should be in linear space consistent... Colors set via new THREE.Color(hex) are converted? In three r152+, `THREE.Color` with setHex uses SRGBColorSpace conversion by default? `Color.setHex(hex, colorSpace = SRGBColorSpace)` converts to working color space (linear) when ColorManagement enabled. Yes, r152+ has ColorManagement.enabled = true by default and setHex converts sRGB→linear-srgb. So fog uniform color is linear. Good.

Simplify: I'll write custom shaders for ocean and terrain without the fog chunks, and instead do manual aerial perspective with a uniform haze color and distance-based mixing. That avoids chunk pitfalls. Actually manual is safer. Let's do manual: pass uCamPos, uHazeColor, uHazeStart, uHazeEnd; mix by exp2 fog factor. I'll implement a helper function string.

Hmm, complexity is growing. Let me decide to use MeshStandardMaterial for terrain (with procedural canvas texture, fog:true) and a custom shader for ocean (manual haze). Simpler and robust.

Terrain local: PlaneGeometry(4000, 4000) with canvas texture (repeat 1) 2048px → 2 m/px. That's decent for near field. Roads drawn. Vegetation mottled green. Add roughness 0.95.

Terrain far: PlaneGeometry(400000, 400000) at y=-0.5 with a coarse canvas texture (green/tan, repeat 200) — fog handles haze. But the far plane overlapping the local plane at nearly the same height → z-fighting. Put far plane at y=-2 and local at y=0. From a distance, a 2 m step is invisible. OK.

Ocean: plane at y=-3, spanning x from 2500 eastward, and also beyond in z. Coastline: a curve? Just a straight-ish coastline at x≈2500 with some noise via vertex displacement? Keep it simple: rectangle with the near edge at x=2500, plus a sand/beach strip. From the pad at low altitude you'd see the ocean on the horizon to the east.

Actually the camera will look east/downrange during flight, so the ocean will be visible. Good.

Buildings: a few boxes with simple materials (white/tan) near the pad, plus a runway strip. Keep count ~20.

Pad: 
- Concrete pad: BoxGeometry(60, 2, 60) at y=1 (top at y=2) — but the rocket must sit at y=0? Let's have the pad top at y=0 and the rocket base at y=0 with the flame trench below (a hole). Represent the pad as 4 slabs around a central trench opening, or a single box with a dark trench box below visible... Simplest: pad = a big concrete slab (BoxGeometry 70x3x70) whose top is at y = -0.0? If the rocket base is at y=0, the pad top must be at y=0 and the flame trench goes down. So: slab top at y=0 means box center y=-1.5. Then the rocket's nozzles at y=0..1.3 are above the slab, fine (there'd be a hold-down clamp). But then the exhaust hits the slab — visually you want the trench. Make the pad from 4 boxes forming a square ring around a central 12x12 opening, plus a dark trench interior box below (y from -12 to -1) with a refractor shape. Simpler: a ring of 4 slabs each e.g. BoxGeometry(70,3,29) positioned to leave a 12 m gap in the middle; plus a trench pit box (dark) below. That reads fine.

Let me define pad dims: 64 x 64 total, central opening 14 x 14 (flame trench), trench depth 10 m with a V-shaped refractor block.

- Tower: lattice structure. Build with a function makeLatticeTower(w, d, height, segments) that creates boxes/cylinders for 4 corner posts + horizontal + diagonal braces using InstancedMesh or merged geometry. Use a helper that creates a Group of thin BoxGeometry meshes... many meshes; use InstancedMesh of a unit box with matrices computed. That's efficient and clean.

I'll write `buildLattice(width, depth, height, levels, memberRadius)` returning a THREE.InstancedMesh (BoxGeometry(1,1,1) scaled per instance) with a dark gray metal material. Compute transforms for: 4 vertical posts (as tall boxes), horizontal rings at each level, and X diagonals on the 4 faces. Compute using matrix from start/end points: position = midpoint, scale = (thickness, length, thickness) but oriented along the segment. Use quaternion from (0,1,0) to direction.

Lightning masts: 3-4 tall lattice masts (e.g., 6 x 6 x 90 m) placed around the pad at ±60 m, plus guy wires (Line segments).

- Umbilical arm / crew access: a few boxes connecting to the rocket.

Rocket details: 
- Grid fins: 4 thin boxes near y=45 with a lattice-ish look (just a box with dark material and a texture? use a box with a canvas grid texture alphaMap? Keep simple: thin box, dark metal).
- Landing legs: 4 long thin boxes hugging the body.
- Black interstage band.

Textures via canvas:
1. bodyTexture: 1024x2048? Cylinder UV: u around, v along height. Draw white with subtle vertical seam lines, black "FALCON 9" text rotated 90°, a flag, and gray panel lines. Note: the same texture applied to a cylinder of length ~40 will stretch; fine.
2. concreteTexture: gray with noise, cracks, dark stains, circle markings.
3. groundTexture (local): green scrub with mottling + roads (gray lines) + a road to the pad.
4. farGroundTexture: coarse green/tan patches.
5. smokeSprite: radial gradient soft blob with fractal-ish alpha (draw several overlapping radial gradients).
6. finTexture / metal: skip.

Sky shader code:

```glsl
varying vec3 vWorldDir;
uniform vec3 uSunDir; uniform float uAlt; uniform float uTime;
```
Fragment:
```
vec3 d = normalize(vWorldDir);
float altF = smoothstep(55000.0, 100000.0, uAlt); // space factor
float camY = ...; // if looking down, ground
// sky gradient
float h = clamp(d.y*0.5+0.5, 0.0, 1.0);
vec3 horizon = vec3(0.72, 0.80, 0.90);
vec3 zenith = vec3(0.10, 0.28, 0.62);
vec3 col = mix(horizon, zenith, pow(clamp(d.y,0.0,1.0), 0.42));
// darken with altitude (thinner atmosphere)
col *= mix(1.0, 0.25, smoothstep(20000.0, 90000.0, uAlt));
// below horizon: fade to ground haze / dark
col = mix(col, vec3(0.35,0.42,0.45)*... , smoothstep(0.0, -0.08, d.y));
// sun
float sunDot = max(dot(d, uSunDir), 0.0);
col += vec3(1.0,0.85,0.6) * pow(sunDot, 800.0) * 30.0; // disc
col += vec3(1.0,0.8,0.55) * pow(sunDot, 8.0) * 0.35 * (1.0-altF);
// stars
float starMask = smoothstep(70000.0, 100000.0, uAlt);
col += stars(d) * starMask;
```
Wait, stars should be visible above ~70 km, clearly above 100 km. Use starMask = smoothstep(68000, 95000, uAlt). And also stars shouldn't be washed out where the sky is still bright — the multiply by (1-altF) of sky handles it. But if the sky is bright near horizon at 80 km... At 80 km the sky is dark blue/black except a thin bright limb near the horizon. Our altitude-based darkening handles that roughly. Add: the bright limb near the horizon should remain when in space (the atmosphere band). Let's add a limb glow: `col += vec3(0.35,0.55,0.9) * exp(-abs(d.y)*8.0) * altF * 0.6;` something like that — a thin blue band at the horizon. Nice.

Stars function:
```glsl
float hash21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
vec3 starField(vec3 d){
  vec3 acc = vec3(0.0);
  for(int i=0;i<3;i++){
    float sc = 90.0 + float(i)*130.0;
    vec3 p = d*sc;
    vec3 id = floor(p); vec3 f = fract(p)-0.5;
    float r = hash31(id + float(i)*11.0);
    float th = 0.972 - float(i)*0.004; // density
    if (r > th) {
      float mag = (r-th)/(1.0-th);
      float dd = length(f);
      float s = exp(-dd*dd*(60.0 - float(i)*15.0));
      vec3 tint = mix(vec3(0.7,0.8,1.0), vec3(1.0,0.9,0.75), hash31(id*1.7));
      acc += tint * s * (0.3 + 0.7*mag) * 1.4;
    }
  }
  return acc;
}
```
hash31(vec3):
```glsl
float hash31(vec3 p){ p = fract(p*0.1031); p += dot(p, p.zyx+31.32); return fract((p.x+p.y)*p.z); }
```
Branching with `if` inside a loop in GLSL is fine.

Note: cell-based stars will be distorted but fine.

Sun disc pow(sunDot, 800)*30 — with bloom threshold 0.9 it'll glow. OK.

Now, the rocket's plume shader:

Plume mesh: a cone/lathe geometry along -y from the nozzle, with additive blending, depthWrite false. Vertex passes uv (v along length). Fragment: 
- core white-yellow near the top (nozzle), fading to orange, longer tail.
- Mach diamonds: `0.5+0.5*sin(v * freq)` modulated near the core.
- Flicker with uTime.
- Alpha fades with radial distance from axis: use uv.x (around) — for a cone, the surface is a shell; we want to fake volume: alpha strongest at silhouette? Standard trick: render a cone with additive blending and radial falloff based on... For a cone shell, you get a hollow look. Better: use a lathe/cylinder with a fragment shader that computes distance from the axis in object space and creates a bright core with soft edges, rendered with additive blending and doubled-sided, with depthWrite false. For a surface shell, computing distance from axis at the fragment gives ~1 at the shell surface everywhere. Hmm.

Alternative: build the plume from several nested cones (inner bright core, outer orange glow) with additive blending and front/back faces. That reads well. Or use a shader on a cone where alpha depends on the view angle (fresnel-like): edges brighter (limb) gives a volumetric feel. Let's do: alpha = mix(0.15, 1.0, pow(1-abs(dot(normal, viewDir)), 2))? That makes edges brighter — for a hollow shell it looks like a tube glow. Combined with 2-3 nested cones (different radii/lengths and colors), it looks like a plume. Good enough, plus bloom.

Plume length scales with ambient pressure: `lenFactor = 1 + 8 * exp(-alt/9000)` maybe: at sea level ~ short (5x nozzle ~ 10 m?), in vacuum ~ 300+ m. Falcon 9 sea-level plume ~ 30 m; vacuum plume very long (hundreds of m). Since the camera is 90 m away, a 200 m plume is fine.

Also a bright "shock diamond" region.

Plume light: PointLight (0xffcc88, intensity huge, distance 800, decay 2) at nozzle + flicker; also a second SpotLight down into the trench? A PointLight below the rocket at y=-5. Intensity in three r155+ uses physically correct units by default (useLegacyLights removed in r165). PointLight intensity in candela; with decay 2, illuminance at distance d = I/d². To light the pad from 20 m: need I ~ 1e5-1e6 for a strong effect. Let's set intensity ~ 4e5 with distance 1500, decay 2. We'll tune: at 20 m, 4e5/400 = 1000 lux-ish → very bright. Might blow out. Use 8e4 → 200 at 20 m. Combined with ACES exposure 0.5. Hmm, hard to tune blind. I'll pick moderate values and add a note. Let's set flame light intensity = 1.2e5 * flicker, distance 2000, decay 2, and also enable shadows? Shadows from a point light are expensive; skip (only the sun casts shadows).

Smoke: sprite pool.

Smoke system:
```
class Smoke {
  sprites: THREE.Sprite[]; // pooled, 220
  data: {vx,vy,vz, life, age, size0, size1, opacity, rot}[]
}
```
Spawn at the trench exit points around the pad base: spawn at radius ~8-20 m from the rocket axis at y ≈ -2, with horizontal velocity outward (speed 15-35 m/s) plus small upward. They roll outward along the ground, then rise (buoyancy adds upward accel, drag slows horizontal). Grow size from 6 to 60 m, opacity fades.

Emission rate depends on throttle and whether on the ground (only while alt < 60 m and t < 40 s) — plus a big initial burst at ignition (t=0 before liftoff? Liftoff is at t=0 by spec: "pitch is 0 at liftoff" and reset puts rocket on pad; thrust > weight so it lifts immediately). Add ignition smoke for t<3.

Sprite material: map = smokeTexture, transparent, depthWrite false, color slightly gray-white, blending normal, opacity per sprite.

Also add dark smoke near the ground? Keep white/gray.

Contrail/exhaust trail in the upper atmosphere: spawn sprites at the nozzle every 0.15 s of sim time when alt > 6000 m, small size, they persist (no fade) and drift slowly with wind (very slow). Cap 200 sprites. Combined with the line trail.

Now the trail line: 
```
const trailGeo = new THREE.BufferGeometry();
const trailPos = new Float32Array(MAX*3);
trailGeo.setAttribute('position', new THREE.BufferAttribute(trailPos, 3));
trailGeo.setDrawRange(0,0);
const trailLine = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.85, fog:false}));
```
Update each frame from rocket.trail (rebuild positions for the last N points; if the array was spliced, just rebuild fully — up to 4000 points × 3 floats per frame = fine).

Actually simpler: rebuild every frame entirely from rocket.trail (max ~4000 points). 4000*3 = 12000 writes per frame — negligible.

Set `trailGeo.computeBoundingSphere()` occasionally or set `frustumCulled = false`.

Earth: 
```
const earth = new THREE.Mesh(new THREE.SphereGeometry(R, 128, 96), earthMat);
earth.position.y = -R;
```
Shader with fbm for continents, ocean color, specular sun, terminator, clouds. Use value noise 3D. Let me write a compact hash-based value noise:

```glsl
float hash(vec3 p){ p=fract(p*0.3183099+vec3(0.1,0.2,0.3)); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float noise(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(hash(i+vec3(0,0,0)),hash(i+vec3(1,0,0)),f.x), mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x), f.y),
             mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x), mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x), f.y), f.z);}
float fbm(vec3 p){ float a=0.5,s=0.0; for(int i=0;i<5;i++){ s+=a*noise(p); p*=2.03; a*=0.5;} return s;}
```
Then land = fbm(dir*3) threshold. Ocean deep blue, land green/tan. Add clouds fbm(dir*6 + time*0.001) white with alpha. Lighting: N·L with soft terminator. Only render this when high? It's always rendered but hidden by the flat ground planes near the pad (they're at y≈0 on top of the sphere's north pole). Actually the sphere's top point is exactly at y=0 (tangent), so from the pad you can't see the sphere (it's below the ground planes which are opaque). At high altitude you'd see the sphere's curved surface beyond the flat plane's edge (the plane is 400 km wide, its edge is 200 km away, dropping 3.1 km below the tangent plane; beyond the edge you'd see... the sphere surface which is close to the plane, so it's continuous-ish. Fine, no fade needed! The transition: from the camera at 100 km, looking down at the plane edge 200 km away — the plane covers a big chunk and the sphere continues beyond. It should look plausible. Maybe add a slight fade of the far plane above 50 km. Eh, let's keep the plane and add the sphere; the far plane is green-brown and the sphere has continents; the mismatch will be noticeable only from very high. I'll fade out the far ground plane opacity between 30 km and 80 km? That would reveal a hole showing... the sphere underneath (which is opaque). Since the sphere is right below (within a few km), fading the plane reveals the sphere → looks fine! But there'd be a visible seam. Alternatively, just make the far plane smaller (100 km) so it blends. I'll keep 400 km plane and not fade — simpler, and from a chase camera at 90 m from a 70 m rocket, the visible ground is mostly the local area anyway.

Hmm, but with the Earth sphere at radius 6371 km and the flat plane at 400 km, from 100 km altitude looking at the horizon (about 1130 km away), you'd see the plane edge and then the sphere. Acceptable.

Atmosphere shell: sphere radius R*1.02 at center (0,-R,0), BackSide? Use FrontSide with additive blending and fresnel based on view. Classic: 
```
intensity = pow(1.0 - abs(dot(normal, viewDir)), 3.0)
```
Additive, depthWrite false. It'll create a blue limb glow. Only visible from far. Since the camera is never far (≤ 200 m from the rocket, at most ~150 km alt), the atmosphere shell at 2% = 127 km thick would engulf... the camera at 100 km altitude is INSIDE the shell (shell outer radius 6498 km from center, i.e., altitude 127 km). So from inside with BackSide rendering we see the glow. Use side: THREE.BackSide for the atmosphere so it renders from inside. And depthWrite false, depthTest true? The Earth sphere would occlude the near side... With BackSide, we render the far side of the shell (behind the Earth) — the limb glow appears around the Earth's disk. That's the standard approach and works. Set renderOrder so it draws after the Earth.

OK.

Now: shadows. The sun directional light with shadow. The shadow camera should follow... The pad region shadows matter early. Set the shadow camera ortho size 400, centered near the pad; but the camera flies away and the rocket is out of the shadow frustum → the rocket won't cast shadows (fine). Let me instead make the shadow target follow the rocket horizontally? Better: keep shadows around the pad (that's what matters for "shadows from the sun"). Also the rocket should self-shadow (nose on body). Keep shadow camera centered at the pad, ortho ±120, near 1, far 1200, positioned at sunDir*500 + padCenter. Bias -0.0005, normalBias 0.5? With a 240 m ortho and 2048 map, texel = 0.12 m. Good.

Also add a hemisphere/ambient light (sky light) so shadows aren't black: HemisphereLight(sky 0x9fc4ff, ground 0x4a4a35, 0.6) — but in physical units, HemisphereLight intensity ~1-3 is fine. Use intensity 1.2. Plus AmbientLight small.

Actually with the sky shader as background and ACES, let's use: DirectionalLight intensity 3.0 (sun), HemisphereLight intensity 1.5.

renderer.toneMappingExposure: start 0.6? Sunlit white rocket with albedo ~0.8 and sun intensity 3 → radiance ~ 3*0.8/π ≈ 0.76 → ACES maps ~0.7 to ~0.6 → fine, no need for a low exposure. Let's use exposure 1.0 and sun 3.0, hemi 1.2. Sky shader colors around 0.1-0.9 → will look reasonable.

Note: three r155+ default `useLegacyLights = false` (physically correct), removed in r165. DirectionalLight intensity is in lux-ish (multiplied directly). Values 3 work.

Bloom: threshold 0.85, strength 0.7, radius 0.6. The plume emissive with intensity ~3-8 will bloom.

Now the UI overlay: a div with monospace text, positioned top-left; buttons top-right. Style with cssText. Also instructions.

Keyboard: 1/2/3 set speed; 'p' pause; 'r' reset; maybe 'c' camera toggle.

Now let me also handle: "The render loop calls step(min(delta, 1/30) * speed)". So:

```
const delta = clock.getDelta();
if (!rocket.paused) rocket.step(Math.min(delta, 1/30) * currentSpeed);
```
Where currentSpeed = rocket.state().speed.

Now let me write the code. I need to be careful about TypeScript strictness: no implicit any, unused variables (noUnusedLocals is not part of --strict, so unused locals are OK, but tsc --strict alone doesn't include noUnusedLocals. Still, avoid).

Also `document.body.appendChild(renderer.domElement)`.

Let me write the texture helpers.

```ts
function makeCanvas(w:number,h:number): {c: HTMLCanvasElement, ctx: CanvasRenderingContext2D} {
  const c = document.createElement('canvas'); c.width=w; c.height=h;
  const ctx = c.getContext('2d'); 
  if (!ctx) throw new Error('2d');
  return {c, ctx};
}
function tex(c: HTMLCanvasElement, rx=1, ry=1): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = 8; // set from renderer capabilities
  return t;
}
```
Anisotropy: use renderer.capabilities.getMaxAnisotropy().

Noise on canvas: draw many random ellipses/dots.

Concrete texture: base #9a9a95, add speckles, dark stains, expansion joint lines, a yellow-black hazard border? Also a big circle marking.

Ground texture (local, 4 km across, 2048 px → ~2 m/px): base green; draw mottled patches (dark green, olive, tan) with random blobs; draw roads: a couple of straight gray roads with dashes; a road to the pad. Also a few small clearings.

Far ground texture: 512 px covering... repeat 200 over 400 km → each tile 2 km. Mottled green/tan with darker patches.

Smoke sprite: 256x256, radial gradient with fractal noise: draw many soft blobs within a circle, then apply a radial alpha falloff. Use ctx.globalCompositeOperation etc. Simple approach: 
```
for i in 0..40: draw radial gradient circles at random positions within radius with radius 30-80, alpha 0.12
then multiply by radial mask via 'destination-in' with a radial gradient
```
Yes: `ctx.globalCompositeOperation='destination-in'` then fill a radial gradient (white center → transparent edge). Good.

Body texture: 
```
w=1024,h=1024 for a 3.7m x ~50m section — will be stretched vertically a lot. Text drawn rotated.
```
Draw: white fill; light gray horizontal band lines every 64px (these become rings around the body since v maps along height... careful: For CylinderGeometry, uv.x goes around the circumference and uv.y goes along the height (0 at bottom). So a horizontal line in the canvas (constant v) = a ring around the rocket. And a vertical line in the canvas = a line along the body length. So panel lines: horizontal lines in canvas → rings. Good.
Text: draw rotated 90° so it runs along the body length. In canvas space, rotate -90° and draw "FALCON 9" — on the cylinder it will read vertically. Standard Falcon has "SPACEX" vertically. Good.
Flag: draw near the top: rectangle with stripes and blue canton.

Let me now write the rocket builder.

```ts
function buildRocket(): {group: THREE.Group, plumeAnchor: THREE.Object3D, nozzleY: number}
```

Nozzle geometry via LatheGeometry profile points: bell from throat (r=0.13) at y=1.2 to exit (r=0.5) at y=0. Points from top to bottom:
```
const pts: THREE.Vector2[] = [];
for (let i=0;i<=10;i++){ const u=i/10; const y = 1.25 - u*1.25; const r = 0.12 + 0.42*Math.pow(u,1.5); pts.push(new THREE.Vector2(r, y)); }
```
LatheGeometry with these points → an open bell (no top cap). Add a small throat cylinder. Material: dark metal, metalness 0.9, roughness 0.3, color 0x33332f, side: DoubleSide.

Engine section: CylinderGeometry(1.85,1.85,3.2,48) at y=1.25+1.6=2.85. Plus an octaweb-ish dark top. Add a black band.

First stage: cylinder(1.85,1.85, 39, 48) centered y = 4.45 + 19.5 = 23.95 → spans 4.45..43.45.
Interstage: cylinder(1.87,1.87, 5.2) spans 43.45..48.65, center 46.05, dark gray (0x2b2b2e) roughness 0.55.
Second stage: cylinder(1.85,1.85, 12) spans 48.65..60.65, center 54.65, white texture.
Fairing: lathe ogive from y=60.65 to 70: profile radius 1.85 → 0 over 9.35 m:
```
for (i=0..24){ const u=i/24; const y = 60.65 + u*9.35; const r = 1.85*Math.sqrt(Math.max(0,1-u*u*... ))}
```
Use ogive: r = 1.85 * Math.pow(1-u, 0.65)? At u=1, r=0. Let's use a shape: r = 1.85 * Math.cos(u*Math.PI/2)^0.7 → smooth nose. Add a small tip.

Total height 70 ✓. Diameter 3.7 ✓ (radius 1.85).

Grid fins: 4 boxes at y≈46 (interstage), size 2.0 x 1.2 x 0.15, mounted at radius 1.9. Actually Falcon 9 grid fins are near the top of stage 1 / interstage. Place at y = 42.

Legs: 4 boxes 0.5 x 14 x 0.4 hugging the body at radius 1.9, from y=6 to 20, dark.

Markings: black roll lines.

Rocket group origin at the nozzle exit (y=0) and the rocket base sits at world y=0 → the rocket's y position = rocket.y (altitude) plus pad height? The pad top is at y=0 in world (with the trench below). Let's define world: pad top surface y=0, rocket group.position.y = rocket.y. But the ground is also at y=0? Then the pad slab top = 0 and the surrounding terrain at y = -0.5 or so, with the pad raised on a berm. Let's set: terrain at y=0, pad slab from y=0 to y=3 (top at 3). Then the rocket sits at y = 3 + alt. Hmm, that complicates. Let's just make everything: terrain plane at y=0, pad structure top at y=0.5? 

Cleanest: terrain y=0; the pad is a raised platform 2 m high: slab box center y=1, height 2, top at y=2. Rocket world y = 2 + alt. Camera etc. account for it. Trench: opening in the slab, dark box below going to y=-8. The flame goes into the trench and out the sides — visually I'll just let the plume pass through and emit smoke at the trench sides at y≈0.

Hmm, the trench opening means the plume (which extends 10-30 m down) would be visible going through the hole. Fine, it's a shader cone; it'll intersect the slab. To avoid ugly intersection, put the plume cone length starting at the nozzle going down 20 m; it will pass through the pad slab geometry. With additive blending and depthTest true, the part inside the slab is hidden — good, it'll look like the flame disappears into the trench. 

Let me set PAD_TOP = 2.

Tower: to the side of the rocket, e.g., at x = -14 (west), spanning z from -6 to 6, height 75 m, base at pad level y=2. Include a couple of platforms and the crew access arm.

Lightning masts: 4 at (±55, ±55) with height 90 (taller than the tower... Falcon 9 pad masts ~ 45 m+). Make them 75 m and the tower 80 m. Hmm "once the rocket clears the tower" → tower top ~80 m. Rocket 70 m tall so it clears at alt ~15 m. Fine.

Buildings: a few low white/gray boxes 20-600 m away, plus a long horizontal building (the MPPF/LC-39 FOP). Also a water tower.

Now the camera: pad cam at (85, 8, 105) looking at the pad/rocket. Distance ~ 135 m. Good for a "launch photograph" look.

Chase: distance 90 m.

Let's now write the update for the sky, plume, smoke, etc.

Smoke update:
```
for each active sprite: age += dt; if age>life → deactivate (scale 0)
pos += vel*dt; vel *= drag; vel.y += buoyancy*dt; size lerp; opacity fade
```
Use dt = sim delta * speed? The visual smoke should advance with sim time (so that at x30 the smoke also evolves 30x faster)? Using the scaled dt keeps everything consistent. But at x30 with dt=1 s, particles jump. Use scaled dt but cap: `const vdt = Math.min(scaledDt, 0.25)`. Hmm at 30x speed, 0.5 s real = 15 s sim. Smoke will be jerky but that's expected. I'll use `vdt = Math.min(simDt, 0.1)` — no, then smoke lags behind at high speed. I'll just use simDt capped at 0.5.

Actually the flame/smoke should be tied to real time mostly (flicker) — use real delta for flicker and simDt for particle motion (capped).

Contrail: also spawned in sim time.

Now, the plume "grows longer and wider as the air thins": 
```
const press = Math.exp(-alt/8000);
lenScale = 1 + 9*press; // 1..10
radScale = 1 + 0.6*press;
```
Also throttle: if thrust==0, hide plume (burnout at 200 s). Falcon 9 has stage separation... after burnout we could hide the plume. Yes: plume visible only when t < 200 (and thrust > 0). Also add a second-stage-like relight? No.

But after burnout the rocket coasts to space with no plume. Then the chase view is boring but okay. Maybe keep a small "cold gas" nothing. Fine. Actually maybe simulate a second stage burn? Spec doesn't ask. Keep it simple: no plume after 200 s. Hmm, but "the plume grows longer and wider as the air thins" implies it persists. The plume is on for 200 s, during which alt goes to ~ 60 km? Let's estimate: T/m avg... average mass ~ 385000, T=7.03e6 → a ≈ 18.3 m/s² minus g ~ 9 → net ~9 m/s²; over 200 s → v ≈ 1800 m/s, altitude ≈ 180 km. That's high — it exceeds the Karman line during the burn. Real F9 first stage burns ~160 s to ~70 km. Our numbers give a higher trajectory since T/W is high. That's fine — the spec's numbers. Alt at 200 s ~ 150-190 km; then coasting with 220 t mass and no thrust: apex? v≈1800 m/s at 180 km, decelerating; apex maybe ~ 300 km. Then it falls back. Hmm, the flight ends in reentry within ~15 min of sim time. At x30 speed that's 30 s of real time. Fine.

Maybe cap the sim at some point and hold? Not required. Let's let it fly; it will fall back and hit the ground eventually (y<0 clamp). Good enough. Actually falling back with reentry at high speed then clamping at y=0 — the rocket just stops at the ground. Slightly odd but acceptable. Maybe I should add drag so it doesn't get crazy... Without drag, the rocket at 180 km with 1800 m/s → ballistic apex ~ 180 + v²/(2g) ≈ 180 + 165 km... let me compute with g decreasing: roughly apex ~ 330 km. Then it falls back and hits ~ 3-4 km/s. Visually the "rocket crashes". Hmm. To make it nicer, I could stop the sim when alt > 400 km? Or treat it as reaching space and stop integrating (freeze at orbit-ish)? Spec says the ascent to space; nothing about reentry. I'll add: if t > 600 s or the rocket is descending below 20 km with... Simplest: after burnout, if the rocket is descending (vy<0) and alt < 60000, we could just keep it (reentry) — but no thermal effects. I'll add a simple "mission end": clamp — when alt <= 0 after having flown, keep y=0, vy=0. It'll sit there. Acceptable.

Better idea: add a modest drag proportional to air density so the reentry is slower and it behaves more realistically: 
drag = 0.5 * rho * v² * Cd * A / m, with rho = rho0 * exp(-h/8500), Cd*A ≈ 0.3 * π*1.85² ≈ 3.2 m², m=220000 → at sea level: 0.5*1.225*v²*3.2/220000 = 8.9e-6 v² → at 300 m/s = 0.8 m/s². That's small and won't distort the ascent much (spec says no drag; adding it changes results slightly). The spec's model is explicit: "vertical and horizontal acceleration from the thrust component and gravity". I'll not add drag to keep compliance. Fine — it crashes, whatever. Actually to avoid a weird ending, I'll add: once the rocket has fallen back below 30 km and is descending, just keep integrating (it's fine).

Hmm, actually maybe nicer: after burnout, the rocket's apogee... let's just let it be.

Let me reconsider: maybe give the trajectory a bit of realism by noting the sim is per spec. Fine.

Now the camera "travels with it, close to the rocket". Since the rocket ends up in space, the camera follows to space showing Earth's curve. Good.

Time budget: I need to write this now. Let's write the code.

Also `window.__ready` after the first frame.

Let me write out the code.

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
```

Types for addons come from @types/three. Should be fine.

Now code:

```ts
// ---------- constants
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const T_SL = 1.3 * M0 * G0;
const BURN_TIME = 200;
const PAD_TOP = 2;
```

Physics object:

```ts
type TrailPoint = { x: number; y: number; z: number };

const rocketSim = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0, pitch: 0, acc: 0, thrust: 0, mass: M0,
  paused: false, userSpeed: 0,
  trail: [] as TrailPoint[],
  ...
};
```

pitchAt(t) as described.

massAt(t) = t >= BURN ? M_DRY : M0 - (M0-M_DRY)*(t/BURN).

step:
```ts
step(dt: number): void {
  let rem = dt;
  if (!isFinite(rem) || rem < 0) rem = 0;
  if (rem > 3600) rem = 3600;
  const SUB = 0.02;
  while (rem > 1e-9) {
    const h = Math.min(SUB, rem);
    this.integrate(h);
    rem -= h;
  }
  this.trail.push({ x: this.x, y: this.y + PAD_TOP, z: 0 });
  if (this.trail.length > 6000) this.trail.splice(0, 1000);
}
```
Trail y includes PAD_TOP for world coords. Good — "world points of the rocket".

integrate(h):
```ts
const t = this.t;
const m = massAt(t);
const burnt = t >= BURN_TIME;
const T = burnt ? 0 : Math.min(T_SL, 3*m*G0);
const p = pitchAt(t);
const g = G0 * Math.pow(R_EARTH/(R_EARTH + Math.max(this.y,0)), 2);
const aUp = T*Math.cos(p)/m - g;
const aH = T*Math.sin(p)/m;
this.vy += aUp*h; this.vx += aH*h;
this.y += this.vy*h; this.x += this.vx*h;
if (this.y <= 0) { this.y = 0; if (this.vy < 0) this.vy = 0; }
this.t += h; this.acc = aUp; this.thrust = T; this.mass = m; this.pitch = p;
```
Note: acc should reflect net vertical acceleration; when sitting on the pad it's 0 effectively (clamped). Let's set this.acc = (this.y<=0 && this.vy===0 && aUp<0) ? 0 : aUp. Fine, minor.

state():
```ts
{ t: this.t, alt: this.y, vel: Math.hypot(this.vx,this.vy), acc: this.acc, pitch: this.pitch, speed: this.currentSpeed() }
```

currentSpeed(): userSpeed || (t<10 ? 1 : 10).

reset(): t=0,x=0,y=0,vx=0,vy=0,pitch=0,acc=0,thrust=0,mass=M0,userSpeed=0, trail.length=0.

Expose as (window as any).__rocket.

Now the scene.

I'll write it as top-level code with helper functions.

Renderer:
```ts
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true, powerPreference:'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```
Note: with EffectComposer + OutputPass, outputColorSpace should still be sRGB (OutputPass handles conversion; but if renderer.outputColorSpace is sRGB and OutputPass also converts... The standard pattern: renderer.outputColorSpace = SRGBColorSpace and use OutputPass which does tone mapping + sRGB conversion. When rendering to a render target, the target's color space is Linear by default so the shader writes linear; OutputPass then applies tone mapping and sRGB encoding when writing to the canvas... Actually OutputPass writes to the default framebuffer (canvas) and the renderToScreen pass — the conversion is done manually in the shader (it includes the encoding). Hmm, does double conversion happen? In three's OutputPass, the shader applies `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` which uses the renderTarget's/output's color space. Since three r152, when rendering to screen, `outputColorSpace` is applied via the colorspace_fragment chunk in materials... but for a ShaderMaterial-based pass, the chunk uses the current render target's color space (null → outputColorSpace). So it's applied once in OutputPass. The RenderPass renders to a linear render target where no conversion happens (target.colorSpace = LinearSRGBColorSpace by default in recent versions? For EffectComposer's render targets, three sets `type: HalfFloatType` and colorSpace... In r152+, EffectComposer creates targets with no explicit colorSpace → defaults to NoColorSpace/Linear, so no conversion. Good.)

So the standard pattern works. OK.

Scene, camera:
```ts
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.5, 4e7);
camera.position.set(90, 10, 110);
```
Fog: `scene.fog = new THREE.Fog(0xbcd0e0, 2000, 70000);` — but my custom shaders ignore fog; standard materials use it.

Sky dome:
```ts
const skyGeo = new THREE.SphereGeometry(1, 32, 16); // radius 1, scaled
const skyMat = new THREE.ShaderMaterial({ uniforms:{...}, vertexShader, fragmentShader, side: THREE.BackSide, depthWrite:false, depthTest:false, fog:false });
const sky = new THREE.Mesh(skyGeo, skyMat);
sky.frustumCulled = false; sky.renderOrder = -1000;
scene.add(sky);
```
With depthTest false and renderOrder -1000, it draws first and everything draws over it. But the sky sphere of radius 1 with depthTest false — position it at the camera each frame and scale to like 1000. Since depthTest is false, it doesn't matter. But it must not be clipped by the far plane — with depthTest false and the geometry within the frustum... vertices outside the far plane still get clipped by the near/far planes in clip space. Scale 1000 with the far plane at 4e7 → fine.

Actually if depthTest is false, we need to make sure it doesn't draw over things drawn later — renderOrder -1000 ensures it draws first among opaque. Transparent objects draw after. Fine.

Stars in the sky shader (as described).

Earth:
```ts
const earthGeo = new THREE.SphereGeometry(R_EARTH, 128, 96);
const earthMat = new THREE.ShaderMaterial({uniforms:{uSunDir}, ...});
const earth = new THREE.Mesh(earthGeo, earthMat);
earth.position.set(0, -R_EARTH, 0);
scene.add(earth);
```
Wait: the pad is at world origin (x=0,z=0) and the Earth center at (0,-R,0) — consistent with the flat terrain being tangent there.

Atmosphere:
```ts
const atmo = new THREE.Mesh(new THREE.SphereGeometry(R_EARTH*1.03, 96, 64), atmoMat);
atmo.position.set(0,-R_EARTH,0); atmo.renderOrder = 5; scene.add(atmo);
```
atmoMat: BackSide, additive, depthWrite false.

Hmm — the Earth sphere radius 6371 km with a camera far of 4e7 works with log depth.

Terrain:

local ground: PlaneGeometry(6000,6000,1,1) rotated -PI/2, texture repeat maybe 1 (2048 px over 6 km = 3 m/px). Add slight color variation. y = 0.02.

Hmm, the pad is at y=0..2 and the terrain at y=0. Fine.

far ground: PlaneGeometry(600000, 600000) at y=0 with texture repeat 300 (each tile 2 km). The local plane at y=0.02 above it — only 2 cm difference; z-fighting risk with log depth over 6 km? Log depth handles it; 2 cm at 1 km distance... should be OK but let's make the local plane y=0.15 and add a subtle berm. Actually to be safe: far ground y = 0, local y = 0.5? A 0.5 m step is invisible from a distance. But then the pad sits at y=2 on top of the local ground at 0.5 — fine, there'd be a small step at the pad edge; add a skirt/berm ring.

I'll do: far ground y=0, local ground y=0.4, pad top y=2.

Ocean: PlaneGeometry(1,1) scaled: create PlaneGeometry(200000, 600000) rotated, positioned x = 2500 + 100000 = 102500, z=0, y = -1.0. Coastline at x=2500. Hmm the local ground plane extends to ±3000, so from x=2500 to 3000 both exist (ground above ocean). Let's set the coastline at x=3200 and the ocean plane from x=3200 eastward: PlaneGeometry(300000, 800000) centered at (3200+150000, -1, 0). And the local ground (±3000) doesn't overlap. The far ground extends under the ocean (ocean at y=-1 is BELOW the far ground at y=0) → the ocean would be hidden! So the far ground must not cover the ocean region. Solution: make the far ground a shape that excludes the ocean? Simpler: put the ocean ABOVE the far ground (y = +0.6) and the local ground at 0.4... then the ocean overlaps the land near the coast. Ugh.

Alternative: make the far ground 2 planes: land far plane centered at (-150000+... ) hmm. Let's define the coastline at x = 3000:
- Far land plane: PlaneGeometry(400000, 800000) centered at (3000 - 200000, 0, 0) → spans x from -397000 to 3000.
- Ocean plane: PlaneGeometry(400000, 800000) centered at (3000+200000, -0.3, 0) → spans x from 3000 to 403000.
- Local detailed ground: 6000x6000 at y=0.4 centered at origin (x -3000..3000) — it overlaps the ocean region from 3000.. no, exactly at the edge. Set the local ground to span x from -3000 to 3000 → centered 0, width 6000. Good, touches the coast.

The ocean at y=-0.3 and the land at y=0 → a 0.3 m step at the coastline. Fine (a beach). Add a sand strip: a plane from x=2900 to 3100 at y=0.05 with a sandy color. Eh, skip or simple.

The coastline is straight — from the pad (looking east) it reads fine. Could add curvature with a vertex-displaced coastline but let's keep the straight line and add a slight "bay" by shifting? Keep straight.

Actually, Cape Canaveral has the ocean to the east and the Indian River to the west. Straight coastline is fine.

Ocean material: custom ShaderMaterial with:
- vWorldPos
- color: deep blue-green (0.02, 0.09, 0.14)
- sun specular: Blinn-Phong with a high shininess, sun color * fresnel-ish
- wave normal perturbation from noise for sparkle (cheap: use sin waves)
- aerial perspective: mix to haze color by distance from camera
- fog-ish near the horizon

Let me write:
```glsl
varying vec3 vW;
uniform vec3 uCam; uniform vec3 uSun; uniform vec3 uHaze; uniform float uTime;
void main(){
  vec3 V = normalize(uCam - vW);
  // ripple normal
  vec2 p = vW.xz;
  float w1 = sin(p.x*0.05 + uTime*1.2) * cos(p.y*0.043 - uTime*0.9);
  float w2 = sin(p.x*0.017 - uTime*0.5 + sin(p.y*0.02)*2.0);
  vec3 N = normalize(vec3(w1*0.02 + w2*0.015, 1.0, w1*0.018 - w2*0.02));
  vec3 base = vec3(0.015, 0.055, 0.085);
  float diff = max(dot(N, uSun), 0.0);
  vec3 col = base * (0.35 + 0.9*diff);
  vec3 H = normalize(uSun + V);
  float spec = pow(max(dot(N,H),0.0), 300.0) * 3.0;
  col += vec3(1.0,0.95,0.85)*spec;
  // sky reflection at grazing angles
  float fres = pow(1.0 - max(dot(N,V),0.0), 4.0);
  col = mix(col, uHaze*1.1, fres*0.7);
  // aerial perspective
  float d = length(uCam - vW);
  float f = 1.0 - exp(-pow(d/90000.0, 1.6));
  col = mix(col, uHaze, clamp(f,0.0,1.0));
  gl_FragColor = vec4(col, 1.0);
}
```
Since we're using ACES tone mapping applied later by OutputPass, colors are linear. Good.

Note: with a 400 km plane and a fragment shader doing this, it's cheap.

Buildings: a handful of boxes with MeshStandardMaterial.

Pad construction: I'll write buildPad():

```
const concrete = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.92, metalness: 0.0 });
```
Slabs: 4 boxes forming a ring around the 14x14 central trench:
- pad outer 64x64 (x and z from -32..32), inner opening 14x14 centered.
- North slab: BoxGeometry(64, 2, 25) at z = -(14/2 + 25/2) = -19.5, y=1 (top 2). spans z -32..-7.
- South slab: same at z=+19.5.
- West slab: BoxGeometry(25, 2, 14) at x=-19.5.
- East slab: BoxGeometry(25,2,14) at x=+19.5.
Good.

Trench: a box (dark) 16x12x16 centered at (0,-6,0) rendered with BackSide? Use a box with a dark material, side: DoubleSide, so you see inside. Plus a refractor: two angled boxes forming a V under the opening.

Also add a flame deflector: two slanted boxes at the bottom of the trench.

Tower: lattice, at x = -16, spanning z -8..8, from y=2 to y=82. Plus:
- 2 platforms (boxes) at y=30, 55, 75 sticking toward the rocket.
- An umbilical arm box at y≈50 reaching to x=-2.
- A white/orange stripe? Keep gray metal.

Lightning masts: 3 masts at (-45, 0, -45), (45, 0, -45), (0,0,45)? Falcon 9 has masts around. Height 78. Add guy wires as LineSegments (thin, dark).

Also a "water tower" and a few tanks near the pad.

Now the flame smoke emission should occur at the trench level and roll out sideways — spawn at (±(8..14) random direction, y≈1, z) with outward velocity.

Rocket group:

```ts
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);
```
Position: (rocket.x, rocket.y + PAD_TOP, 0), rotation.z = -pitch (tilting toward +x means rotating about z by -pitch). Since pitch tilts the thrust toward +x, the rocket's nose leans toward +x → rotation.z = -pitch. ✓ (Rotating about +z by a negative angle moves +y toward +x.)

Plume attached to rocketGroup so it tilts with it.

Plume mesh: cone with apex down? Let's build a lathe: from y=0 (nozzle exit, radius r0) expanding? Real plumes: narrow at the nozzle, expand, then contract to a shock diamond then a long diffuse tail. Let's build geometry as a cylinder-ish lathe with radius profile:
```
profile(u) for u in [0,1] along length downward from the nozzle:
r = 0.5 + 2.6*u (expanding), then after u>0.5 taper
```
Let me use a lathe with points: (r_i, y_i) with y from 0 down to -L.
- u=0: r=0.55, y=0
- u=0.15: r=1.6 (expansion)
- u=0.5: r=1.9
- u=1: r=0.4 (tail narrowing) — but the tail should fade out via alpha.

Simpler: use a CylinderGeometry(0.6, 2.2, 1, 32, 20, true) oriented downward (translate so the top is at y=0 and the bottom at y=-1), and scale it in the shader/mesh. Then in the fragment shader use vUv.y (0 at top... CylinderGeometry uv.y goes 0 at bottom to 1 at top). I'll handle it.

But scaling the mesh by L changes the geometry; use mesh.scale.set(radScale, len, radScale) with the base geometry length 1 and radius ~2.2 base. Then alpha in the shader depends on vUv.y.

Two nested plumes: 
1. Core: bright white-yellow, radius scale 0.6, length 0.35*L.
2. Main: orange, radius 1.0, length L.
3. Outer glow: pale, radius 1.8, length 0.8L, low alpha.

Add Mach diamonds in the core shader: `float d = 0.5 + 0.5*sin(vUv.y * 60.0);` with amplitude decaying.

Fragment for the main plume:
```
float t = vUv.y; // 0 bottom (tail) .. 1 top (nozzle)
float core = smoothstep(0.0, 0.35, t); // fade toward tail
float diamond = ...
vec3 col = mix(vec3(1.0,0.45,0.12), vec3(1.0,0.95,0.8), pow(t, 2.0));
float a = ...
```
Also add flicker: uniform uFlicker.

Also add a radial soft edge: for a cylinder shell, use the fresnel: `float rim = 1.0 - abs(dot(normalize(vNormal), normalize(vViewDir)));` and alpha = mix(0.25, 1.0, rim). Hmm for additive blending we want the center of the plume (facing the camera) to be dimmer? For a hollow tube, the "volume" is highest in the middle... The classic approach for a hollow additive cone: alpha = pow(1 - abs(dot(N, V)), p) gives a limb-brightened tube which reads as a volume. Let's use that with p=1.5 and also multiply by the lengthwise profile. Good enough. Plus bloom makes it glow.

I'll set blending: AdditiveBlending, depthWrite: false, transparent: true, side: DoubleSide.

Base glow on the ground: a large additive sprite/disc under the rocket when low (the light on the pad is handled by the point light).

Flicker light: PointLight at the nozzle. Also a second dimmer light further down.

Now, the smoke particle system. Let me write:

```ts
interface Puff { sprite: THREE.Sprite; vx:number; vy:number; vz:number; age:number; life:number; s0:number; s1:number; a0:number; rot:number; }
```
Pool of 260. `spawn(...)` finds an inactive one.

Sprite material: each sprite gets `new THREE.SpriteMaterial({ map: smokeTex, transparent:true, depthWrite:false, opacity:0, color: 0xffffff, fog: true })`. Hmm, SpriteMaterial has `fog` property? Yes, SpriteMaterial supports fog (SpriteMaterial extends Material with fog). Yes, `fog: true` is a SpriteMaterial property. Good — smoke gets aerial perspective.

Set sprite.scale to (s, s, 1) and material.rotation for the roll.

Also `sprite.renderOrder = 10`.

Update: 
```
for p of puffs: if p.age < p.life: age+=dt; ... else sprite.visible=false
```
Position update with drag: v *= exp(-k*dt), buoyancy vy += 1.2*dt (rising), and ground collision: if y < 0.5 and vy<0 → vy = 0 (roll along the ground).

Rolling sideways out of the trench: initial horizontal velocity outward 20-40 m/s, which with drag decays over ~ 300 m. Good.

Also spawn a "vapor cloud" at the pad initially (cryogenic venting) — a few puffs at t=0.

Contrail sprites: reuse the same pool with different params (long life, slow drift, small growth, low opacity) spawned at the nozzle when alt > 8000 and thrust > 0, every 0.1 s sim. They should "stay in the sky and drift slowly". Life = 120 s sim, size grows 8 → 40.

Hmm, at x30 speed the trail spawns fast. Fine.

Now the camera director code:

```ts
const camPos = new THREE.Vector3(90, 12, 120);
const camLook = new THREE.Vector3(0, 30, 0);
```
Each frame:
```
const rp = rocketWorldPos; // Vector3
const alt = rocketSim.y;
const w = smoothstep(12, 20, t); // pad → chase
const D = 90 + Math.min(alt/1000, 1)*10;
const pitch = rocketSim.pitch;
const off = new THREE.Vector3(-0.62, -0.18, 0.76).normalize().multiplyScalar(D);
// rotate offset around z by pitch*0.6 to stay under/behind
off.applyAxisAngle(new THREE.Vector3(0,0,1), -pitch*0.6);  // hmm sign
const chasePos = rp.clone().add(off);
```
Wait, rotating the offset about z: for the camera to remain "below" the rocket as it pitches, we rotate the offset by the pitch angle. Let's think: at pitch=0, offset = (-0.62, -0.18, 0.76)*D → camera is west, below, south. As the rocket pitches toward +x (nose toward +x, tail toward -x), the rocket's "belly" faces... we want the camera behind the tail: the tail direction is (-cos? ) The rocket axis (nose direction) = (sin p, cos p, 0). Behind = -axis = (-sin p, -cos p, 0). So an offset with a component along -axis: offset = -axis*D*0.7 + up_perp*... Let's define:
```
const axis = new THREE.Vector3(Math.sin(p), Math.cos(p), 0);
const side = new THREE.Vector3(0,0,1); // +z
const up2 = new THREE.Vector3().crossVectors(side, axis); // perpendicular in xy plane = (cos p *? )
```
cross(side, axis) = (0,0,1)×(sinp, cosp, 0) = (0*0 - 1*cosp, 1*sinp - 0*0, 0*cosp - 0*sinp) = (-cosp, sinp, 0). That points backward-ish and up... At p=0: (-1, 0, 0) → -x direction. OK.

offset = axis*(-0.15D) + back*(0.55D) + side*(0.8D)? Let's just do:
```
const off = new THREE.Vector3()
  .addScaledVector(axis, -0.10*D)     // slightly behind
  .addScaledVector(back, 0.55*D)      // behind
  .addScaledVector(side, 0.80*D);     // to the side
```
where back = (-cosp, sinp, 0) = the "up2" above... hmm that's not "behind" in the sense of -axis. Let me recompute: -axis = (-sinp, -cosp, 0). At p=0 that's (0,-1,0) = straight down. So "behind the rocket" at p=0 is below. That's fine for a launch (camera below, looking up).

So: offset = axis*(-a*D) + perp*(b*D) + side*(c*D) where perp = (-cosp, sinp, 0) which at p=0 is (-1,0,0) = west. So:
offset = axis*(-0.1D) + perp*(0.55D) + side*(0.8D). At p=0: (−0.55D, −0.1D, 0.8D) — west, below, south. Good. As p grows to 0.5, axis = (0.48, 0.88, 0) → the camera moves behind and below the tilted rocket. 

Then clamp camPos.y ≥ 6 (above ground) at low altitude. And smooth.

Look target: rocket position + axis*8 + (0,0,0), smoothed. Also during phase 1, look at a point that rises with the rocket but stays near: lookPad = (0, PAD_TOP + 20 + alt*0.8, 0)? Let's just look at the rocket base + 25 m.

Blend: desiredPos = padCamPos.lerp(chasePos, w). desiredLook = padLook.lerp(rocketLook, w).

Then camPos.lerp(desiredPos, 1-exp(-3*dt)); camLook.lerp(desiredLook, 1-exp(-4*dt)); camera.position.copy(camPos); camera.lookAt(camLook).

Also add: camera roll aligned? Not needed.

Camera FOV: maybe widen slightly. Keep 55.

Additionally: "once the rocket clears the tower the viewer travels with it" — w based on t (12..20 s) is fine; the rocket clears the 80 m tower at about... let's see: a ≈ 9 m/s² initially; to reach 80 m takes t=√(2*80/9)=4.2 s. So the rocket clears the tower quickly. Then the camera transitions at 12-20 s (alt ~ 700-1300 m). Hmm, maybe transition earlier: 8-14 s. I'll use smoothstep(8, 15, t). But it says "a low camera near the pad looking up at liftoff" — we want to see the liftoff. Liftoff at t=0 with T/W=1.3: the rocket accelerates slowly at first, ~4 m/s² net. At t=8 s it's at 128 m. Let's transition at 6→12 s so we see the first 6 s from the pad. I'll use smoothstep(7, 13, t).

Now UI overlay HTML:

```ts
const ui = document.createElement('div');
ui.id = 'hud';
ui.style.cssText = 'position:fixed;left:12px;top:12px;...';
```
Content: mission time, altitude, velocity, speed, stage/mass/thrust, plus hints. Update text every ~0.1 s.

Buttons: 3 buttons + pause + reset, in a container at top-right. Add event listeners that set rocketSim.userSpeed.

Also clicking a button shouldn't leave focus issues with the keyboard; fine.

Also style the body: margin 0, overflow hidden, background #000.

Now the animation loop:

```ts
const clock = new THREE.Clock();
let first = true;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.25);
  const sp = rocketSim.currentSpeed();
  let simDt = 0;
  if (!rocketSim.paused) { simDt = Math.min(dt, 1/30) * sp; rocketSim.step(simDt); }
  ...update visuals...
  composer.render();
  if (first) { (window as any).__ready = true; first = false; }
});
```
Careful: "The render loop calls step(min(delta, 1/30) * speed)". ✓.

Resize handler updates camera.aspect, renderer.setSize, composer.setSize, bloom resolution.

Now let's also handle the sky altitude: uAlt = rocketSim.y (or camera.y). Use rocketSim.y.

Also the flame visibility: thrust>0.

Also the flicker: `flick = 0.85 + 0.15*Math.sin(time*37) + 0.08*Math.sin(time*91+1.3)` plus noise.

Let me write the smoke spawn logic in terms of sim events:
```
if (thrust > 0) {
  if (alt < 120) { // ground smoke
    accumulate emission = rate*dt; rate ~ 60/s at low altitude, decreasing
  }
  if (alt > 5000 && t < BURN) { contrail emission 8/s }
}
```
Use accumulators.

Now write the ground/vegetation texture. Let me write a `makeGroundTexture()` producing a 2048² canvas:
- fill base #4a5a33 (Florida scrub green-gray)
- draw 4000 random blobs of varying greens/tans with alpha
- draw a lighter sandy region
- draw roads: 2 horizontal + 2 vertical straight roads (gray #6a6a66, 6 px wide) with a dashed center line; a curving road to the pad.
- draw a few clearings (light green ellipses)

Also I want the pad surroundings: a concrete/asphalt apron around the pad — that's the local texture center. Draw a light gray square in the middle of the local ground texture (which covers 6 km; the pad is 64 m — that's 22 px, too small to matter). Instead, add a separate asphalt apron plane 300x300 around the pad with a concrete texture. Yes: an apron plane 400x400 at y=0.45 with the concrete-ish texture (repeat 8) — actually make it a "launch complex" look: light gray concrete. Good.

Buildings around: a big white rectangular building (VAB-like) 100x30x200 m at (-260, ..., -150), a few tanks (cylinders), a water tower, a road.

Let me now write everything. Also add `scene.add(new THREE.AmbientLight(...))`? Hemisphere is enough.

Sun direction: elevation 42°, azimuth from the southeast so the pad is lit and the ocean behind... Let's define sunDir = normalize(-0.4, 0.62, 0.68)? Let's pick: the sun in the east-southeast, low-ish (morning launch): sunDir = (0.55, 0.45, 0.7) normalized. Then shadows fall toward (-x,-z). The camera at (+90, , +120) looking at the origin sees the lit side. Good.

DirectionalLight position = sunDir * 800, target at origin. Shadow camera ortho ±140, near 200, far 1400. Hmm the light is at 800 distance; shadow camera near 400, far 1400, size 300 (±150). The masts are 80 m tall and 55 m out — within ±150. OK. Let's use ±160.

Shadow bias: -0.0004, normalBias: 0.4.

Note: with logarithmicDepthBuffer, shadow acne handling is standard.

One concern: the huge far plane (400 km) receiving shadows — the shadow camera only covers ±160 m; outside, no shadow. Fine. Should the far plane receive shadows? set receiveShadow = true only on the local ground and apron.

Let me now write the code for real. I'll be systematic.

Also: `(window as any).__scene`, `__camera`, `__renderer`.

Let me write the whole file.

```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ============================ constants ============================ */
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const T_SL = 1.3 * M0 * G0;
const BURN_TIME = 200;
const PAD_TOP = 2;
const ROCKET_H = 70;
const ROCKET_R = 1.85;

const clamp = (v:number,a:number,b:number)=>Math.min(b,Math.max(a,v));
const smoothstep = (e0:number,e1:number,x:number)=>{const t=clamp((x-e0)/(e1-e0),0,1);return t*t*(3-2*t);};
```

Physics:

```ts
function pitchAt(t:number):number{
  if (t<=10) return 0;
  const u=(t-10)/140;
  if (u<=1) return 0.5*Math.pow(u,1.6);
  return Math.min(0.5 + (t-150)*0.004, 1.45);
}
```
Check monotonic: at u=1 → 0.5; at t=150+ε → 0.5. derivative: d/du(0.5u^1.6) = 0.8u^0.6 → at u=1: 0.8 per unit u = 0.8/140 = 0.0057 rad/s; after 150: 0.004 rad/s. Continuous-ish, monotonic ✓.

Now writing out. I'll write the final code carefully.

For the trail line, since trail points are world positions including PAD_TOP.

Contrail line material: white, transparent, opacity 0.8, fog: true? LineBasicMaterial supports fog. Set fog:true so distant parts fade. Good.

Let me write the smoke texture generator:

```ts
function smokeTexture(): THREE.CanvasTexture {
  const {c, ctx} = makeCanvas(256,256);
  ctx.clearRect(0,0,256,256);
  for (let i=0;i<70;i++){
    const a = Math.random()*Math.PI*2;
    const r = Math.pow(Math.random(),0.6)*80;
    const x = 128 + Math.cos(a)*r, y = 128 + Math.sin(a)*r;
    const rad = 25 + Math.random()*55;
    const g = ctx.createRadialGradient(x,y,0,x,y,rad);
    const al = 0.10 + Math.random()*0.12;
    g.addColorStop(0, `rgba(255,255,255,${al})`);
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x,y,rad,0,Math.PI*2); ctx.fill();
  }
  // radial mask
  ctx.globalCompositeOperation = 'destination-in';
  const m = ctx.createRadialGradient(128,128,10,128,128,126);
  m.addColorStop(0,'rgba(255,255,255,1)');
  m.addColorStop(0.6,'rgba(255,255,255,0.85)');
  m.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=m; ctx.fillRect(0,0,256,256);
  ctx.globalCompositeOperation='source-over';
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
```

OK. Now the code. Also need `renderer.capabilities.getMaxAnisotropy()`.

Let me consider performance: sprites 260 with individual materials → 260 draw calls. Plus the rest. Should be OK.

Actually, I could reduce by using fewer sprites for the contrail. Fine.

One more: the smoke sprites with `sizeAttenuation` default true → they scale with distance. Good.

Let me write the final code now.

For the lattice builder:

```ts
function latticeGeometry(width:number, depth:number, height:number, levels:number): THREE.BufferGeometry
```
Rather than InstancedMesh, I can build a merged BufferGeometry by transforming box geometries and merging manually (concatenate position/normal arrays). Without BufferGeometryUtils, I'd write a merge function. Or use `import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'`. That's an addon — allowed. Let's use mergeGeometries for the lattice (it exists in recent three). Risky if the version is old... `mergeGeometries` was renamed from `mergeBufferGeometries` in r151. I'll use InstancedMesh instead to avoid the import. 

InstancedMesh approach:
```ts
function buildLattice(w:number,d:number,h:number,levels:number,member:number,mat:THREE.Material): THREE.InstancedMesh {
  const geos: THREE.Matrix4[] = [];
  const dummy = new THREE.Object3D();
  const segs: [THREE.Vector3, THREE.Vector3][] = [];
  // corner posts
  const corners = [[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]];
  for (const [cx,cz] of corners) segs.push([new THREE.Vector3(cx,0,cz), new THREE.Vector3(cx,h,cz)]);
  for (let i=0;i<=levels;i++){
    const y = (i/levels)*h;
    // horizontal rings
    for (let k=0;k<4;k++){
      const a = corners[k], b = corners[(k+1)%4];
      segs.push([new THREE.Vector3(a[0],y,a[1]), new THREE.Vector3(b[0],y,b[1])]);
    }
    // diagonals on each face
    if (i<levels){
      const y2 = ((i+1)/levels)*h;
      for (let k=0;k<4;k++){
        const a = corners[k], b = corners[(k+1)%4];
        segs.push([new THREE.Vector3(a[0],y,a[1]), new THREE.Vector3(b[0],y2,b[1])]);
        segs.push([new THREE.Vector3(b[0],y,b[1]), new THREE.Vector3(a[0],y2,a[1])]);
      }
    }
  }
  const mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1), mat, segs.length);
  const up = new THREE.Vector3(0,1,0);
  segs.forEach(([p0,p1],i)=>{
    const dir = new THREE.Vector3().subVectors(p1,p0);
    const len = dir.length();
    dummy.position.copy(p0).addScaledVector(dir,0.5);
    dummy.quaternion.setFromUnitVectors(up, dir.clone().normalize());
    dummy.scale.set(member, len, member);
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  });
  mesh.instanceMatrix.needsUpdate = true;
  mesh.castShadow = true; mesh.receiveShadow = true;
  return mesh;
}
```
Note: setFromUnitVectors when dir is parallel to -up (not the case here; vertical posts give dir=+up → fine).

Levels count: for h=80 with levels=16 → 16*4*2 = 128 diagonals + 68 rings + 4 posts = 200 instances. Fine.

Now the masts: same function with 3 levels, w=4.

Now writing the code. Let me produce it.

Also guy wires: LineSegments with a few lines from the mast top to ground anchors. Use BufferGeometry with positions.

I think I have enough. Let me write the final answer.

One more consideration on `state().speed`: returns current time scale = userSpeed if set else (t<10?1:10).

And the overlay shows it.

Let me also expose `(window as any).__rocket` with a `speed` property? The spec says state().speed returns the current value. OK.

Writing now. I'll include reasonable comments.

Regarding the earth shader being expensive with 5-octave fbm over a large screen area — acceptable.

Also: since the Earth sphere is huge and the camera is near its surface, `SphereGeometry(R,128,96)` vertices are fine; the fragment shader uses world position direction.

Let me write the earth fragment:

```glsl
varying vec3 vW; varying vec3 vN;
uniform vec3 uSun; uniform float uTime;
void main(){
  vec3 N = normalize(vN);
  vec3 d = normalize(vW - vec3(0.0,-6371000.0,0.0)); // = N for a sphere; use N
  float c = fbm(N*2.6);
  float land = smoothstep(0.52, 0.60, c);
  vec3 ocean = vec3(0.012,0.05,0.10);
  vec3 landC = mix(vec3(0.06,0.10,0.04), vec3(0.13,0.12,0.06), fbm(N*9.0));
  vec3 col = mix(ocean, landC, land);
  // clouds
  float cl = fbm(N*7.0 + vec3(uTime*0.002,0.0,0.0));
  float cmask = smoothstep(0.55,0.75,cl);
  col = mix(col, vec3(0.9), cmask*0.85);
  float ndl = dot(N, uSun);
  float light = smoothstep(-0.12, 0.25, ndl);
  col *= (0.06 + 1.5*max(ndl,0.0));
  col += vec3(0.02,0.03,0.05)*light;
  // specular on ocean
  ...
  gl_FragColor = vec4(col,1.0);
}
```
Since we're in linear space and the sun intensity is ~3, multiply by ~1.5 max. Let's do col *= (0.03 + 2.2*max(ndl,0.0)) to match the directional light intensity of ~3. Roughly.

fbm over the whole earth sphere with 5 octaves of 3D value noise (8 hash calls each) = 40 hashes per pixel — that's heavy but probably OK. Reduce to 4 octaves. Also I can skip clouds noise. Let's use 4 octaves for terrain and 3 for clouds.

Fine.

Atmosphere shader:
```glsl
varying vec3 vW; varying vec3 vN;
uniform vec3 uSun; uniform vec3 uCam;
void main(){
  vec3 N = normalize(vN);
  vec3 V = normalize(uCam - vW);
  float rim = pow(1.0 - abs(dot(N,V)), 3.0);
  float sun = smoothstep(-0.25, 0.35, dot(N,uSun));
  vec3 col = vec3(0.22,0.45,0.95) * rim * sun * 1.6;
  gl_FragColor = vec4(col, rim*sun);
}
```
With AdditiveBlending, alpha doesn't matter much (premultiplied? additive uses src*srcAlpha + dst). Set blending Additive and transparent true; the result adds col*alpha. Let's set blending: AdditiveBlending and output gl_FragColor = vec4(col, 1.0) with additive → adds col. Good, simpler.

Note the camera is inside the shell (radius 1.03R = altitude 191 km). At rocket alt > 191 km the camera would be outside the shell and see the front side... with BackSide we'd only see the far side. Meh, use DoubleSide? With additive and double side we'd double-add. Just use BackSide; at very high altitude the shell's far side still shows a glow around the Earth's limb. Acceptable.

Now finalize. Also the sky dome should be drawn behind everything: with depthTest false and renderOrder -1000 and the material not being transparent, it's in the opaque list sorted by renderOrder. Good.

Careful: the sky sphere is at radius 1 scaled to ~1e6? If I scale it to 1e6 and position it at the camera, the far plane (4e7) is fine. Actually simpler: build SphereGeometry(1e6, 32, 16) and set position = camera.position each frame, depthTest false. Or use a BoxGeometry... sphere is fine.

Hmm: with depthTest:false and renderOrder:-1000, the sky draws first, and then the Earth (opaque, depth test on) draws over it. ✓.

Let me make the sky sphere radius 5e5 and move it with the camera. The Earth sphere is 6371 km radius — bigger than the sky sphere, but since the sky has depthTest false and draws first, and the Earth draws over it, it works. But the Earth's own geometry extends beyond the sky sphere — doesn't matter visually.

Wait, one problem: the Earth is opaque and drawn after the sky with depth testing against... the depth buffer where the sky didn't write (depthWrite false). Fine.

Now, writing out the code for real. Let me produce the final file.

Also I should double check `UnrealBloomPass` constructor: `new UnrealBloomPass(new THREE.Vector2(w,h), strength, radius, threshold)`. ✓

Let me write.

```ts
const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;left:14px;top:12px;padding:10px 14px;font:12px/1.5 ui-monospace,Menlo,Consolas,monospace;color:#dfe9f5;background:rgba(8,14,22,.55);border:1px solid rgba(140,180,220,.25);border-radius:8px;backdrop-filter:blur(4px);pointer-events:none;text-shadow:0 1px 2px #000;z-index:10;white-space:pre;';
document.body.appendChild(hud);
```

Buttons container with pointer events.

OK writing the final code.

For the pad camera position: (95, 9, 118) → distance ~151 m from the pad, looking up. Let's use (80, 7, 95).

Let me write the final code and count on it working.

Additional detail: the rocket group must cast shadows onto the pad. rocketGroup children castShadow = true.

Also the flame should light the pad: point light. Also when the rocket is high, the flame light shouldn't affect the pad much (distance-limited). PointLight distance = 1200, decay 2.

Also add an "engine glow" emissive on the engine section when thrusting.

Now writing.

Final check on TypeScript: `const ctx = c.getContext('2d')!;` — use non-null assertion to avoid the null check. That's allowed in strict mode.

Let me write everything out now.

For the HUD text with `white-space: pre`, I'll build the string with \n.

Let me handle the resize:
```ts
function onResize(){
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w/h; camera.updateProjectionMatrix();
  renderer.setSize(w,h);
  composer.setSize(w,h);
  bloom.setSize(w,h);
}
window.addEventListener('resize', onResize);
```

Now the code. Let me write it in full.

One thing about `rocketSim.step` being called with `this` — since I define it as an object literal with methods and call `rocketSim.step(...)`, `this` works. But to be safe with TS, I'll use a closure-based object with explicit references instead of `this`. I'll write:

```ts
const R = {
  t: 0, x: 0, y: 0, vx: 0, vy: 0, pitch: 0, acc: 0, thrust: 0, mass: M0,
  paused: false, userSpeed: 0,
  trail: [] as TrailPoint[],
  reset(){...},
  step(dt:number){...},
  state(){...},
  speed(){ return this.userSpeed !== 0 ? this.userSpeed : (this.t < 10 ? 1 : 10); }
};
```
Using `this` inside object literal methods is fine in TS as long as the type is inferred. It can be finicky with `noImplicitThis` (part of strict) — object literal methods get `this` typed as the object literal type, which works. But if I call `R.step()` it's fine. However, if I do `const s = R.step; s()` it'd be unbound. I'll always call `R.step(...)`. To be safest, avoid `this` entirely: define plain functions and attach them:

```ts
const sim = { ...fields };
function simReset(){ ... uses sim. ... }
function simStep(dt:number){ ... }
(sim as any).reset = simReset;
```
That's cleanest and avoids `this` typing issues. But the spec wants window.__rocket.reset() etc. I'll do:

```ts
const rocketSim = {
  t:0, x:0, y:0, vx:0, vy:0, pitch:0, acc:0, thrust:T_SL, mass:M0, paused:false, userSpeed:0,
  trail: [] as TrailPoint[],
  reset: () => { rocketSim.t = 0; ... },
  step: (dt: number) => { ... },
  state: () => ({...}),
  speed: () => rocketSim.userSpeed || (rocketSim.t < 10 ? 1 : 10),
};
```
Arrow functions referring to rocketSim — but rocketSim is const-declared and referenced inside the arrows before initialization completes? No: the arrows are only *called* later, so it's fine (TDZ only at call time). ✓

Note `rocketSim.userSpeed || (...)` — if userSpeed is 0 → falls through. ✓

Now write.

Also expose `(window as any).__rocket = rocketSim;`.

Let me write the whole thing.

Regarding `state()` return type inference — fine.

Let me now write the actual final code text. I'll aim for correctness.

For smoke pooling, define:

```ts
interface Puff {
  spr: THREE.Sprite; mat: THREE.SpriteMaterial;
  age: number; life: number;
  vx: number; vy: number; vz: number;
  s0: number; s1: number; a0: number; drag: number; buoy: number; rot: number; spin: number;
  active: boolean;
}
const puffs: Puff[] = [];
```

spawnPuff(opts) → find inactive; if none, reuse the oldest.

Update function iterates and updates.

Let me write the emission:
```ts
let smokeAcc = 0, trailAcc = 0;
function updateSmoke(dtSim:number){
  const thrustOn = rocketSim.thrust > 0;
  const alt = rocketSim.y;
  if (thrustOn) {
    if (alt < 150) {
      const rate = 90 * (1 - alt/150) + 25;
      smokeAcc += rate * dtSim;
      while (smokeAcc >= 1) { smokeAcc -= 1; spawnGroundSmoke(); }
    }
    if (alt > 6000) {
      trailAcc += 14 * dtSim;
      while (trailAcc >= 1) { trailAcc -= 1; spawnContrailPuff(); }
    }
  }
  ...
}
```
dtSim could be 0 when paused → no spawning. But then when paused the existing smoke freezes. Fine.

Ground smoke spawn: position near the base at radius 6-16 around the axis at the pad level, y ≈ 1..4, velocity outward 18-45 m/s * radial dir, vy 2-8. Size 8 → 55-90 over life 14-26 s. Opacity 0.55.

Wait — smoke spawned when the rocket is at alt 30 will be at the pad; but the rocket's x moves downrange. Spawn at the pad position (x = 0..?) — the smoke should stay at the launch site: spawn at world (rocket.x*0? ) Since alt<150 means x is small (< 100 m maybe). Let's spawn at x = rocketSim.x*0.2 to keep it near the pad. Actually at alt=150 m, x ≈ ~ 5 m (pitch is 0 until 10 s). So spawn at (rocketSim.x, y0, 0) ≈ pad. Fine, use rocketSim.x.

Also add initial cryo vapor puffs at t≈0 (a few dozen) and at t≈ BURN (nothing).

Contrail puff: position = nozzle world position, small outward velocity from the rocket velocity * 0? The exhaust trail should be left behind: spawn at the nozzle position with a tiny random velocity, size 6 → 45 over 90 s, opacity 0.28, white.

Now the trail line: draw from rocketSim.trail.

Also make sure the trail line is only visible when it's meaningful (always fine).

Let me write the final code.

I also want the "billowing clouds roll sideways along the ground then rise" — my puffs have buoyancy and a ground clamp. Good.

Writing now — final answer.

Regarding the number of segments etc., let's keep it reasonable.

One more: `renderer.setAnimationLoop` and the composer.

Also handle `document.body.style` margin 0.

Final code below.

Let me carefully write the plume geometry: I'll use a custom lathe for a nicer shape.

```ts
function plumeGeometry(): THREE.BufferGeometry {
  const pts: THREE.Vector2[] = [];
  const N = 24;
  for (let i=0;i<=N;i++){
    const u = i/N;           // 0 at nozzle exit, 1 at tail
    const y = -u;            // unit length downward
    let r = 0.55 + 2.2*Math.pow(u, 0.55);
    if (u > 0.55) r *= 1.0 - 0.55*Math.pow((u-0.55)/0.45, 1.5);
    pts.push(new THREE.Vector2(Math.max(0.02, r), y));
  }
  const g = new THREE.LatheGeometry(pts, 28);
  return g;
}
```
LatheGeometry's uv: u around, v along the profile (0 at first point → top). So v=0 at the nozzle. In the fragment, use vUv.y where 0 = nozzle, 1 = tail. 

Then mesh.scale.set(rad, len, rad) — but the geometry's radius is in the 0.5..2.7 range; scaling by (1, len, 1) with len up to 200 gives a long plume. Good, and the radius scale changes width.

The plume mesh is a child of the rocket group at position y=0 (nozzle exit at rocket-local y=0 — but the nozzles are at local y 0..1.25 with the exit at y=0). So the plume starts at local y=0 going down. ✓

Now: at liftoff, the plume of length ~20 m goes below the rocket into the pad/trench. With the pad slab top at y=0 world and the rocket base at y=2, the plume from y=2 down to y=-18 passes through the trench hole (14x14) — good.

Alright, writing.

Also add a bright ground "glow" sprite near the trench when low (additive) to simulate the light scatter — the point light handles it.

Let me write the code out now, final.

Regarding shadows on sprites: no.

Let me write.

Also: when the rocket is high, the plume light should still light the rocket. The point light is a child of the rocket group at (0, 2, 0) local. ✓ And distance 2000, decay 2, intensity ~2e5*thrustFrac.

Hmm, at 5 m from the light, intensity/d² = 2e5/25 = 8000 → blown out white. The nozzle area will be super bright, which is fine (it's next to the flame). But the body just above at 10 m: 2000 → blown. That's bad; the whole lower rocket would be white. Let's use decay 2 with intensity 3e4: at 5 m → 1200 (blown), at 30 m → 33 (bright), at 100 m → 3. Hmm. Real plume lighting is intense near the nozzles. Let's use 1.5e4 and place the light at local y=4 (above the nozzles, inside the engine section) so distances are measured from there. At the pad (12 m below the light): 1.5e4/144 = 104 → very bright pad. Hmm, the pad IS bright at liftoff (blinding). ACES will tone it to white. Let's use 6000: pad at 12 m → 41; still very bright. 

Let me think in terms of the final image: sun intensity 3 gives a surface albedo 0.5 → 0.5*3/π ≈ 0.48 radiance... Actually for MeshStandardMaterial, irradiance = intensity * NdotL, and the diffuse BRDF divides by π: color = albedo/π * irradiance * NdotL. So with intensity 3: 0.5/3.14*3 = 0.48. For the pad to be lit to ~0.5 radiance by the flame light at 12 m: intensity/d² = 3.14*0.5/0.5 ≈ 3 → intensity ≈ 3*144 = 430. Hmm that's small. So intensity 6000 would give 6000/144 = 41 lux → 41*0.5/π = 6.5 radiance → totally blown white (ACES saturates ~ 4-8). 

So the flame light intensity should be ~500-2000 for the pad to be "blindingly lit but not fully clipped". Let's use 2500 with decay 2 and distance 900. At 12 m: 17 → radiance 2.7 → very bright but ACES rolls off (~0.9). OK, use ~1500 with flicker.

But when the camera chases the rocket at 90 m, the light on the rocket body from 90 m: 1500/8100 = 0.18 → 0.03 radiance, subtle. That's realistic-ish (the plume illuminates the tail end strongly). Let me add a second light closer to the nozzle for the local glow: intensity 400 at distance 30.

Fine: main flame light intensity 2500 (flickering), positioned at local y = 6, distance 1500, decay 2. Plus a small one at y=1 intensity 300 distance 60.

OK, good enough. Let's write.

Ah also: the sun light intensity 3 with `renderer.useLegacyLights` default false → DirectionalLight intensity is direct. Fine.

Now writing the final code!

Let me draft the HTML/UI and keyboard.

```ts
const btnWrap = document.createElement('div');
btnWrap.style.cssText = 'position:fixed;right:14px;top:12px;display:flex;gap:6px;z-index:10;';
function mkBtn(label:string, fn:()=>void){
  const b = document.createElement('button');
  b.textContent = label;
  b.style.cssText = 'padding:6px 10px;font:12px ui-monospace,monospace;color:#dfe9f5;background:rgba(8,14,22,.6);border:1px solid rgba(140,180,220,.3);border-radius:6px;cursor:pointer;';
  b.addEventListener('click', (e)=>{ fn(); (e.target as HTMLElement).blur(); });
  btnWrap.appendChild(b);
  return b;
}
```
`(e.target as HTMLElement).blur()` fine.

Keyboard:
```ts
window.addEventListener('keydown', (e)=>{
  const k = e.key;
  if (k==='1') setSpeed(1); else if (k==='2') setSpeed(10); else if (k==='3') setSpeed(30);
  else if (k==='p'||k==='P') rocketSim.paused = !rocketSim.paused;
  else if (k==='r'||k==='R') rocketSim.reset();
});
```

setSpeed updates button highlight.

Now the HUD update every frame (cheap enough with textContent).

Let me finalize. Writing the answer now.

I'll write the code with care about syntax. Long file; let's go.

One more detail: the trail line geometry with 6000 max points; allocate Float32Array(6000*3).

Also `trailLine.frustumCulled = false`.

And the smoke sprites: `scene.add` all at init, visible=false initially.

Let me write.

Final concern: `THREE.SRGBColorSpace` exists in r152+. And `renderer.outputColorSpace`. OK.

Write it.