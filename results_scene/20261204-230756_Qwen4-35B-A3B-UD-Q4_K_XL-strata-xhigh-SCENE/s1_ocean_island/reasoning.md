We need to build a comprehensive Three.js scene with:

1. **Ocean**: Large water surface (400x400), animated vertex shader with Gerstner waves, proper shading (normals, deep/shallow, Fresnel, specular, foam). Expose wave function to JS via `(window as any).__ocean`.

2. **Boat**: Primitives, ~4 units long, floating at (12, 0, 14), follows water height and slope. Expose as `(window as any).__boat`.

3. **Island**: Procedural, 30-50 units across, peak 5-15 units above water, sand near water, grass/rock higher. At least 5 palm trees, leaves as ONE InstancedMesh with ≥30 instances, swaying. Expose as `(window as any).__island` and `(window as any).__leaves`.

4. **Light/sky**: Sky addon or gradient dome, DirectionalLight matching sun, shadows, fog, ACESFilmic tone mapping, sRGB output. Expose as `(window as any).__sun`.

5. **Camera**: PerspectiveCamera at (35, 12, 35) looking at (0, 2, 0).

6. Performance: ocean grid ≤256x256 segments, shadow maps ≤2048.

Let me design the Gerstner waves carefully since both GLSL and JS need to match.

**Gerstner waves:**

For each wave i:
- direction D_i (unit 2D)
- amplitude A_i
- wavelength L_i → wave number k = 2π/L
- speed s_i → frequency ω = sqrt(g·k) (deep water) or just pick ω
- steepness Q_i

Displacement:
- x += Q * A * D.x * cos(ω t + ... ) hmm, standard formulation:

Standard Gerstner:
```
phase = k * dot(D, pos) - ω * t  (or + )
P.x += Q * A * D.x * cos(phase)
P.z += Q * A * D.y * cos(phase)  (D in xz plane, second component)
P.y += A * sin(phase)
```

The spec says heightAt returns vertical displacement at undisplaced position (x, z). So for JS, we compute just `y = sum(A_i * sin(k * dot(D_i, (x,z)) - ω_i * t))`... wait, careful: `sin(k * dot(D, pos) + ω * t)` — sign conventions. As long as GLSL and JS match exactly.

Let me define in GLSL:

```glsl
vec3 gerstnerWave(vec4 dirAndFreq, vec3 pos, ...) 
```

I'll write a function:

```glsl
// wave params: dir (normalized xz), amplitude, wavelength, speed, steepness
vec3 gerstner(vec2 dir, float A, float L, float s, float Q, vec3 p, float t, inout vec3 tangent, inout vec3 binormal) {
  float k = 6.28318530718 / L;
  float c = sqrt(9.8 / k); // phase speed? Or use s directly
  float f = k * dot(dir, p.xz) - c * k * t; // ω = c * k = sqrt(g k)
  float a = Q / k; // hmm
}
```

Simplify: use ω directly (no need for physical accuracy, just need visible waves).

Define waves:

```
Waves (dir angle, wavelength, amplitude, speed, steepness):
1: dir (1.0, 0.3) normalized, L=22, A=0.45, speed... 
2: dir (-0.7, 1.0), L=13, A=0.28
3: dir (0.4, -1.0), L=7, A=0.14
4: dir (1.0, -0.4), L=34, A=0.55 (big swell)
5: small chop L=4.5, A=0.05
```

Crest-to-trough about 0.5–2 units: sum amplitudes ~1.4, peak-to-trough could be ~2.8 with crests aligning. Typically visible. Let's target typical heights ~±1.0, so crest-to-trough ~2. That's fine. Maybe make A sum ~1.2 for typical 2.4 range... spec says 0.5 to 2 crest-to-trough. Hmm, "about 0.5 to 2 units". So total amplitude sum ~0.5-1.0 gives crest-to-trough up to 1-2. Let me use amplitudes: 0.38, 0.24, 0.13, 0.08, 0.04 → sum 0.87, crest-to-trough when aligned ~1.74, typical ~0.9-1.4. Good.

Steepness Q: for Gerstner with horizontal displacement, Q_i = steepness/(k*A*numWaves) standard. Keep Q modest to avoid loops. Actually the spec says ignore horizontal shift in heightAt, and JS only needs height. But the shader will apply horizontal displacement — that's fine since we match on height only at undisplaced positions. But wait — the boat uses heightAt at its (x,z), which is undisplaced. The shader visually displaces vertices horizontally, but the rendered surface at a given world xz is... approximately the same height due to Gerstner properties (height at displaced xz ≈ original height to first order). It's fine.

Actually, to make everything consistent, maybe skip horizontal displacement (pure sine waves)? The spec says "sum of at least 3 directional waves (Gerstner or sine)". Gerstner looks better (sharp crests). I'll do Gerstner with modest steepness.

For normals in the shader: compute analytic normal from Gerstner derivatives, or compute via finite differences in the vertex shader. Easier: compute normal via cross of partial derivatives analytically.

Gerstner partials:
- P.x = x + Σ Q A D.x cos(f_i)
- P.z = z + Σ Q A D.y cos(f_i)
- P.y = Σ A sin(f_i)
- f_i = k_i dot(D_i, p.xz) - ω_i t (using original position p)

dP/dx = 1 - Σ Q A D.x² k sin(f)... let me compute:

∂f/∂x = k D.x
∂P.y/∂x = Σ A cos(f) k D.x
∂P.x/∂x = 1 - Σ Q A D.x² k sin(f)
∂P.z/∂x = - Σ Q A D.x D.y k sin(f)

Similarly for z. Normal = normalize(cross(dPdz, dPdx))... careful with orientation.

Simpler robust approach: in fragment shader, compute normal by finite differences of the height function in world space? But height function in shader for arbitrary world pos requires the Gerstner height at that pos: height(x,z,t) = Σ A sin(k dot(D,(x,z)) - ωt). Since horizontal displacement exists, rendered geometry at world position (X,Z) has height h at param pos p where X = p.x + Σ QA D.x cos(f)... To keep it simple and still look good, I can do per-vertex analytic normal including horizontal displacement. That's standard.

Alternative: use finite differences in the vertex shader by evaluating displacement function at p+(e,0) and p+(0,e), computing displaced positions, cross product. That's simple and robust:

```glsl
vec3 gerstnerPos(vec2 p) { return p-based full displacement; }
vec3 pos = gerstnerPos(position.xz);
vec3 px = gerstnerPos(position.xz + vec2(e,0));
vec3 pz = gerstnerPos(position.xz + vec2(0,e));
normal = normalize(cross(pz - pos, px - pos)); // check orientation
```

cross(pz-pos, px-pos): for flat water, pz-pos=(0,0,e), px-pos=(e,0,0), cross((0,0,e),(e,0,0)) = (0*0-e*0, e*e-0*0, 0*0-0*e) = (0, e², 0) → up. Good.

This does 3 evaluations of the wave sum (5 waves each) per vertex — 156k vertices × cheap. 256x256 = 65k verts, fine. Actually plane with 256 segments = 257² ≈ 66k vertices. 3 evals each — fine on GPU.

But fragment shader also needs normals for specular; I can pass world position and compute normal in fragment via the same gerstner function for crisp per-pixel normals. That looks much better than vertex normals for specular highlights. With 66k verts over 400 units, each quad is ~1.5 units; per-pixel normals from analytic function give much nicer detail. Let's do:

- Vertex shader: displaced position (Gerstner), pass world pos.
- Fragment shader: compute normal via finite differences of gerstner displacement (3 evals per fragment — fragment count is high but it's a simple function; 5 sin/cos per eval = manageable on mid-range GPU at 1080p... maybe. Each eval: 5 waves × (sin + cos) = ~10 trig ops, 3 evals = 30 trig per fragment. Water covers maybe half the screen → 1M fragments × 30 trig... GPUs handle sin/cos fast (SFU), ~fine. Alternatively pass vertex normal and use it with some detail. Hmm, mid-range GPU: I think it's OK. Many demos do this. But to be safe, I could compute normal per-vertex (analytic) and pass, and only do per-pixel normal on... Let me just do per-fragment Gerstner normal but with 4 waves in the displacement and maybe reuse. Actually simpler: compute normals in vertex shader via finite differences (3 evals at 66k verts, trivial), pass normal; fragment uses it. Vertex density 1.5 units/quad is low for wave detail with wavelengths down to 4.5... normals will be faceted-ish but smooth interpolation. Wavelength 4.5 with 1.5-unit quads → 3 samples per wave — marginal. Per-fragment normals much crisper.

Compromise: do per-fragment normals via finite differences of the *height* function only (ignoring horizontal displacement): n = normalize(vec3(-dh/dx, 1, -dh/dz)). That's 2 extra height evals (plus center = 3 evals), each 5 sin = 15 sin per fragment, no cos needed for height. Slightly less accurate than full Gerstner normal but looks great and simpler. Actually for Gerstner the true normal differs, but visually similar. Hmm, but for the foam/crest detection I need height anyway.

Actually let me reconsider: do full analytic normal in the vertex shader including horizontal displacement — correct and cheap — then in fragment, perturb slightly? Overkill. 

Let me just do per-fragment normal via height finite differences. The boat uses heightAt which matches shader height. Visual consistency good. The difference between "height-field normal" and "Gerstner normal" is minor visually.

Hmm, wait. Actually, there's subtlety: if shader displaces horizontally but fragment normal is computed from height field only, lighting is slightly off vs geometry but imperceptible.

I'll go with:
- Vertex: Gerstner displacement (with horizontal, Q up to ~0.8 total maybe less), pass world position + wave height info.
- Fragment: normal from finite-diff of heightAt (same function), deep/shallow color based on... shallow near island: use distance from origin to blend to shallow turquoise near island shore. Nice touch: shallow water color where island is. Foam: near crests (height near max) + near shore (distance from island radius). 

Also specular sun highlight: Blinn-Phong with high shininess, plus sun color; Fresnel via Schlick with sky reflection — reflect view dir, sample sky color analytically? We can compute a simple sky gradient function in the shader matching the sky dome colors, or use reflection of a computed gradient. Simple approach: sky color function `skyColor(dir)` used both for dome and water reflection — keep consistent. If we use the Sky addon, matching its gradient analytically is harder. The spec says "Sky addon ('three/addons/objects/Sky.js')" or gradient dome. A custom gradient dome gives full control and matches water shader. But Sky addon looks quite good with haze etc. Let me use the Sky addon for beauty, and for water reflection use a simple approximate sky gradient (horizon light blue → zenith deeper blue) plus sun disc glow in reflection direction for sun glitter. That reads fine.

Actually, let me write my own sky dome shader — full control, guaranteed horizon match, and I can include a sun disc. With ACES tone mapping, a hand-tuned gradient can look great. Also fog: scene.fog color should match horizon. I'll do a sky dome with gradient + sun glow + subtle horizon haze band. That's reliable.

Hmm, but "Sky addon" mention suggests they like it. Either is allowed. I'll go with Sky addon for the sky (it's beautiful, physically-based-ish), set turbidity/rayleigh appropriately, and position sun. For water, compute reflection color with an analytic approximation tuned to the sky. Risk: mismatch. Alternatively use PMREM from the sky to get environment for reflections... that adds complexity but water could use envMap via reflection sampling... complexity high. I'll do custom sky dome — simpler, consistent, and I can match exactly. Decision: custom gradient sky dome with sun disc and horizon haze; fog color matched to horizon.

Actually wait — with a custom dome I need the dome to be unaffected by fog (fog would wash it out) — set dome material fog: false. And render it with depthWrite false, side: BackSide, large radius (e.g., 800), renderOrder -1. Also tone mapping applies — fine.

Camera at (35,12,35), looking at (0,2,0). Ocean 400x400 centered origin → extends to ±200. Fog from ~60 to ~180 to blend ocean edge into horizon. Sky dome radius ~400-800 with fog... Fog on water at distance 200 fully fog color; sky dome unaffected shows horizon gradient which should match fog color near horizon. Tune both to same horizon color.

**Island:**

Procedural: radial height function. Island ~30-50 across → radius ~18-22. Peak 5-15 above water → max height ~9-11. Slopes into sea below y=0, extending under water maybe to radius 30.

Height function: something like
```
h(r) = H * smoothstep-ish falloff * (1 + noise)
```
Use value noise / fbm for variation. Implement a small deterministic noise in JS (hash-based value noise with smooth interpolation), build a circular-ish grid geometry (radial grid, rings × segments) so island blends under water. Radial grid centered origin: rings from r=0 to r=R_max (say 34), with height:

```
base(r) = peak * cos-like falloff: for r < R: H * (1 - (r/R)^2)^1.5? 
```

Let me design: island radius R=20 above water, beach extends to r=24 where h=0, seafloor continues down to -6 at r=34.

```
function islandHeight(x, z):
  r = sqrt(x²+z²)
  // angular variation of coastline
  ang = atan2(z, x)
  R = 19 + 3*noise(ang-based) ...
```

Simpler: h = H * falloff(t) + noise detail, where t = r / R_eff(ang). Let me do:

```
R_eff = 20 + 2.5 * n1(cos a, sin a) // 1-2 octave periodic noise
t = r / R_eff
h = 9.5 * pow(max(0, 1 - t*t), 1.4)  // dome
h += noise fbm * 1.2 * mask(t)  // bumps
h -= t > 1 ? underwater slope...
```

For r > R_eff: h = -8 * smoothstep(0, 8, r - R_eff)... but must connect smoothly. Let's define:

```
h(t): 
  if t <= 1: above = H * pow(1 - t*t, 1.35)   // t=1 → 0
  below: for t>1: -6 * (t-1)^1.1 capped...
```

Combined: h = H * pow(max(0.0001, 1-t²), 1.35) for t<1 else 0, then underwater: h -= 7 * smoothstep(1.0, 1.6, t). At t=1 both give 0, slope continuous-ish. Add fbm noise scaled by (1 - t) for land detail and reduce near shore. Also add a beach: the sand color zone near water.

Vertex colors: based on height and slope:
- Underwater (h < 0.15): sand wet / darker sand.
- Beach (0.15 < h < 1.2): sand color.
- Grass (h > 1.4 and slope low): green with variation.
- Rock (steep slope or h > 6): gray-brown.

Add noise-based variation to color. Slight vertex displacement noise for organic look.

Geometry: radial grid — rings: 64, segments: 128 → 65×128 ≈ 8k verts. Fine. Center vertex fan... A radial grid with center point: use rings from 0 (center) — handle with a standard grid in polar coords, first ring degenerate. I'll build BufferGeometry manually with positions, colors, indices, computed normals. Or use PlaneGeometry 48×48 segments and displace with radial function — but plane corners extend beyond; with R_eff ~22 and seafloor to -7 at r~32, plane 70×70 would show cut edges underwater... Underwater island mostly hidden by opaque water? Water is opaque-ish (we shade it with deep color). If water is opaque, underwater island invisible; but shallow water near shore — we want to hint at it. Make water opaque (no transparency) and fake shallow color near shore — simpler and avoids sorting issues. Then island's underwater part can be modest (just needs to slope below 0 and not poke through at wave troughs: waves ±~0.9 near shore... make island surface reach -2 quickly at shore ring). Underwater geometry barely visible. Keep radial grid out to r=30 dropping to -5.

Actually a neat approach: water opaque with fresnel etc. is standard for stylized-realistic. Fine.

**Palm trees:**

5-7 palms placed on island at positions where height known (sample islandHeight at chosen x,z, ensure > 1.5). Trunk: curved — build from TubeGeometry along a curved path (CatmullRomCurve3) with slight taper? TubeGeometry has constant radius; acceptable, or use LatheGeometry... Tube with radius 0.18 and curve bending. Add ring texture via... no textures; use vertex-color gradient or just material color with slight noise via onBeforeCompile? Keep simple: MeshStandardMaterial brownish, maybe two stacked materials... Just trunk color + roughness. Crown of leaves: each leaf as an instance. Leaf geometry: a tapered, curved blade — build from a small custom geometry: a strip with segments, curved downward, width tapering. One InstancedMesh with 7 palms × 7 leaves = 49 instances ≥30. Each frame update matrices with sway: base matrix (position at trunk top, rotation facing outward, tilt up) multiplied by sway rotation around leaf base, oscillating with time + per-leaf phase.

Sway implementation: store per-instance base data: trunkTop position, yaw angle, pitch, leaf length scale, phase. Each frame: compute quaternion = yaw * pitch * sway (sway rotating around trunk-top local axes, amplitude ~0.05-0.12 rad, frequency ~1-2 Hz, gust via sin combos). Compose matrix: position = trunkTop, rotation = baseRot * swayRot, scale. setMatrixAt, needsUpdate = true.

Leaf geometry orientation: let's build leaf along +X? Or along +Z with base at origin, extending outward, drooping. Leaf geometry: parametric strip length 2.2, segments 8, width profile w(s) = 0.28 * sin(π * (0.15 + 0.85s))? Let's make simple: width tapers from 0.3 at base to 0 at tip: w(s)=0.30*(1-s)*(0.4+0.6*sin(s*π*0.9))... keep simple: w = 0.26 * (1 - s*0.85) with midrib curve droop: y = -droop * s² (droop ~0.9), plus slight upward at base. Build two triangles per segment with center spine and edges slightly folded (V shape) for nicer look: vertices at center (y+0.03) and edges (y). Add midrib fold. DoubleSide material, green with variation via instance color? InstancedMesh supports setColorAt for variation. Nice: vary leaf green per instance.

Also coconuts? Small spheres at crown — optional; adds charm. Could add via same... they'd need separate mesh; fine, add small InstancedMesh or merged spheres as separate mesh (not required). Maybe skip or add simple brown spheres mesh per palm (few spheres, cheap). I'll add coconuts as one more InstancedMesh (3 per palm × 7 = 21) static — no per-frame update needed. It's extra polish; keep if time. Let me include — cheap.

**Boat:**

Group at (12,0,14). Build from primitives:
- Hull: use a shape... primitives: I can make hull from a stretched, tapered box? Better: create hull via LatheGeometry? Simplest good-looking: build hull from an ExtrudeGeometry? "built from primitives" — at least 3 meshes in one Group. Hull: use a scaled sphere half? Let me do: hull = a box with modified vertices? To keep it "primitives", use:
  - Hull lower: SphereGeometry scaled (2.0, 0.5, 0.7), positioned, plus bow cone? 
  
Alternative classic: hull from CylinderGeometry with radial segments... Let me think of a nice low-poly-realistic boat:
- Hull: use a "capsule-ish" shape: take SphereGeometry(1, 24, 12, 0, 2π, 0, π/2) (lower hemisphere), scale (2.2, 0.8, 0.9) → boat-like rounded hull bottom, flip? Lower hemisphere scaled gives rounded bottom. Then a deck: cylinder? Hmm.

Better approach: hull via LatheGeometry rotated? Lathe gives rotationally symmetric.

Honest approach that looks decent: 
- Hull: BoxGeometry(4, 0.7, 1.6) with vertices tapered at bow/stern by editing position attribute (bow narrow). That's still "primitives"-ish but edited. The rule says built from primitives — I think custom-edited geometry is fine as long as multiple meshes. But to stay safe, compose from:
  1. Hull: sphere hemisphere scaled + a cone bow? Might look lumpy.

Let me do an ExtrudeGeometry of a boat outline (side view extruded?) Hmm.

Cleaner: build hull with a custom BufferGeometry generated from cross-sections (loft): stations along length with half-width and depth profile — this gives a genuinely boat-like hull, smooth shaded. It's "built from primitives" in spirit? The requirement is a minimum: "at least 3 meshes in one Group" built from primitives. A lofted hull might violate "primitives" strictly. Compromise: hull = scaled half-cylinder (CylinderGeometry, half, rotated) + cone-ish bow? 

Actually CylinderGeometry(0.8, 0.8, 3.2, 16, 1, false, 0, π) — half cylinder — rotated to lie horizontally gives a rounded-bottom hull; add bow: ConeGeometry rotated to point forward squashed; stern: flat/transom disc. Hmm, getting fiddly.

Simplest good-looking option: use a stretched sphere for the hull: SphereGeometry(1, 20, 14), scale to (2.1, 0.55, 0.85), then cut top? Then deck plane at y such that hull top is open... With opaque materials, we can fake: hull = scaled sphere (rounded, like a canoe bottom), deck = flattened box on top slightly smaller with gunwale... plus cabin box, mast cylinder, sail (curved plane via custom geometry or SphereGeometry section? Sail: use a curved plane — PlaneGeometry with vertices bowed; or a simple triangle via custom BufferGeometry with curve).

Sail from PlaneGeometry bent: make PlaneGeometry(1.6, 2.2, 8, 8), curve it along... a triangular sail would be better (boom mainsail). Custom BufferGeometry triangle with billow: vertices (0,0,0),(0,2.4,0),(1.7,0.2,0) with z billow = 0.25 * sin(πu) * v-ish. That's a custom geometry but built like a primitive; fine — sails must be curved anyway. I'll include a custom "sailGeometry" helper; requirement says built from primitives with ≥3 meshes — I'll have hull, deck, cabin, mast, boom, sail, jib → plenty. Hull from primitives: I'll use a scaled sphere + cone? Let me just loft... 

You know, many "primitives" interpretations include lathe/extrude. I'll build hull from a **LatheGeometry-ish loft**? No — decision: hull = scaled sphere (canoe-like), it reads fine at small size with good material (white hull with red bottom stripe? stripes need vertex colors or two materials...). 

Alternative hull that looks properly boat-like and still primitive-based: take a BoxGeometry(3.6, 0.9, 1.5, 8, 2, 4) and modify vertices in code: taper width toward bow and stern, pull bottom edge up at ends, round keel. This "edited box" gives a classic displacement-hull look. I think editing a primitive's vertices is within "built from primitives". I'll do that: hull via edited BoxGeometry with smooth shading, plus deck (box), cabin (box with rounded?), mast (cylinder), boom (cylinder), sail (custom curved triangle), jib (curved triangle), small flag?, rudder? Keep: hull, deck, cabin, mast, boom, sail, jib, maybe bowsprit. That's clearly ≥3 meshes.

Hull vertex editing details: BoxGeometry(w=3.8, h=1.0, d=1.6, 10, 3, 4). For each vertex: 
- t = x / (w/2) ∈ [-1,1] (bow at +x)
- taper: widthScale = (1 - 0.75 * smoothstep(0.55, 1.0, |t|)) — narrower at ends; bow sharper: different for +x vs -x.
- Also bottom rounds: y bottom (y=-h/2): scale z by (1 - 0.35*smoothstep(...)) and lift y toward keel... 

Simpler effective hull recipe: superellipse cross-section loft... I'm overcomplicating. Let me write a generic "hull from box edit":

```
for each vertex (x,y,z):
  const u = x / (L/2);            // -1..1 along length
  const v = (y + H/2) / H;        // 0 bottom .. 1 top
  // plan shape half-width factor
  let wf = 1;
  wf *= 1 - 0.8 * pow(Math.abs(u), 2.5);   // pinch at bow & stern
  wf *= 1 - 0.25 * pow(v, 2);              // gunwale slightly flared? actually flare = wider at top: (1 + 0.15*v)
  // bottom round: scale z by ... 
```

Hmm, let me think about what makes a box look like a hull:
1. Plan view (top): pointed/rounded bow, rounded stern → scale |z| by shape factor of u.
2. Side view: bottom edge curves up at bow and stern (sheer) → raise y for bottom verts as |u|→1.
3. Cross-section: rounded bottom → scale |z| by factor depending on v (narrower at bottom).

So: z' = z * fU(u) * fV(v), y' = y + lift(u)*(1-v) (lift bottom at ends).

fU(u) = (1 - u²)^0.35-ish? At u=±1 → 0 (pointed ends both). For a boat, stern slightly blunt: fU = pow(max(0.001, 1 - u*u), 0.4) for stern... just use symmetric: fU = pow(1 - u*u, 0.45). At u=±1 width 0 → pointy. With box having segments along x (10), ends collapse to points — nice canoe/hull shape.

fV(v): v=0 (bottom) → 0.35, v=1 (top) → 1: fV = mix(0.3, 1, pow(v, 0.8)).

lift(u) = H * 0.55 * pow(|u|, 3) * (1-v) → raises bottom at ends: sheer line.

This yields a smooth hull. Compute normals. Add material white with... two-tone: use vertex colors? Could color bottom vertices red (anti-fouling) and top white via vertex colors based on v. Nice touch! Use vertexColors on hull material. 

Deck: box (3.1, 0.08, 1.1) at y = top - 0.05, wood color. Cabin: box (1.0, 0.5, 0.9) toward stern, white with... maybe rounded via CylinderGeometry? Box fine. Mast: CylinderGeometry(0.05, 0.07, 3.4) at center-front. Boom: cylinder along x at mast base. Mainsail: curved triangle from mast top down to boom. Jib: triangle from mast top to bow. Rudder: small box at stern below. Flag: tiny triangle at mast top (red). Total meshes: hull, deck, cabin, mast, boom, mainSail, jib, flag, rudder ≈ 9 meshes. 

Boat length ~4 units: hull L=3.8 plus... ok ~4. Good.

Shadows: all boat meshes castShadow = true. Also receive? sail receive maybe. Keep cast only per spec ("Its meshes cast shadows").

Boat physics per frame:
```
t = ocean.time()
x = boat.position.x, z = boat.position.z
h = heightAt(x, z, t)
boat.position.y = h + 0.25 (offset so hull sits right)
slope: sample h at bow (x + 1.6 forward dir?), stern, left, right. Use boat's forward direction (rotate slowly?) 
```
Keep boat heading fixed (say facing direction angle θ = -0.6 rad or toward island?). "may drift slowly" — add slow circular drift: position = center + small radius circle, or gentle lissajous within ±1.5 of (12,14). Keep within 25 of origin: (12,14) is |r|=18.4, drift ±1.5 → max ~20 < 25 ✓.

Pitch/roll: 
```
const fx = Math.cos(hdg), fz = Math.sin(hdg)
hF = heightAt(x + fx*1.8, z + fz*1.8, t)
hB = heightAt(x - fx*1.8, z - fz*1.8, t)
hL = heightAt(x - fz*0.9, z + fx*0.9, t)  // left
hR = heightAt(x + fz*0.9, z - fx*0.9, t)
pitch = atan2(hB - hF, 3.6)  // positive pitch = bow up? depends on rotation convention
roll = atan2(hR - hL, 1.8)
```
Apply boat.rotation.order = 'YXZ'; rotation.y = heading; rotation.x = pitch-ish; rotation.z = roll. Sign check later: with boat forward = +x rotated by heading... If forward is +X in local space and we rotate y by θ, world forward = (cosθ, 0, -sinθ)? Three.js rotation Y: +θ rotates +X toward -Z? Rotation matrix Y: x' = x cosθ + z sinθ, z' = -x sinθ + z cosθ. So local +X maps to (cosθ, 0, -sinθ). Fine — define fwd = (cosθ, 0, -sinθ).

Pitch: rotation.x with order YXZ... rotation about local X. Local X is forward-ish after yaw? In YXZ order, X rotation applied... The boat's local +X is its length axis (hull length along X). Pitch = rotation about local Z? No wait: if length along local X, pitching (bow up/down) = rotation about local Z axis? Rotating about Z moves X toward Y — yes, bow-up/down is rotation about Z when length is along X. Rolling (leaning side to side) = rotation about X (length axis). Hmm wait no: rolling is rotation about the forward (length) axis = local X. Pitching is about local Z.

Let me define: hull length along X, beam along Z. Bow at +X.
- Pitch (bow up): rotate about Z by -pitchAngle where positive bow-up... rotation about Z by angle a maps +X toward +Y for a>0. So rotation.z = +a raises bow.
- Roll: rotation about X by b maps +Y toward +Z... 

With rotation order 'ZYX'? Let me just set euler order 'YZX'? Simpler: order 'YXZ' with rotation.y = heading, rotation.x = roll, rotation.z = pitch. Hmm, but with length along X, after Y-rotation, local X still points along world horizontal forward; roll about local X ✓; pitch about local Z ✓ (local Z is horizontal, perpendicular to hull — yes rotation about local Z tilts the X axis up/down). Order 'YXZ': R = Ry * Rx * Rz. Applied to vector: first Rz (pitch), then Rx (roll), then Ry (yaw). That works: pitch & roll in boat frame, then heading. 

pitch from samples: bowH - sternH over length: rotation.z = atan2(hB - hF, 2*arm) — if bow higher (hF > hB), want bow up → rotation.z negative? rotation.z positive rotates +X toward +Y (bow up). So if hF > hB (bow water higher), bow should rise: rotation.z = +k*(hF - hB)... wait if bow is in higher water, boat bows up → rotation.z positive when hF > hB → rotation.z = atan2(hF - hB, 2*arm)? Check sign: rotation about +Z takes +X toward +Y. Yes bow up. So pitchZ = atan2(hF - hB, 3.6)? Hmm wait: but physically the boat sits on the wave; if bow water is higher, bow is lifted. Yes.

Roll: right side sample hR (at local -Z? define right = ... ). rotation about +X takes +Y toward +Z? Rotation about X by b: y' = y cosb - z sinb, z' = y sinb + z cosb. So +Y tilts toward +Z for b>0 — that means the top of boat leans toward +Z, i.e., rolls "left"? If water higher on the +Z side (hPZ > hNZ), boat should tilt so its +Z side rises → top leans toward -Z → rotation.x negative. Define hA = heightAt at (x + localZdir*0.9) where localZdir after yaw... simpler: compute in world: side vector s = (sin? ...). Let me define: side = perpendicular of fwd in world = (-fwd.z? ...). fwd = (cosθ, 0, -sinθ). Perpendicular (right-hand, pointing to boat's starboard = local +Z mapped to world): local +Z maps under Ry: (sinθ, 0, cosθ). So side = (sinθ, 0, cosθ). hS = h(side), hP = h(-side). Roll: if starboard water higher, boat rises on starboard → top leans to port → rotation.x = atan2(hS - hP, beam)... check: rotation.x = b leans top toward +Z_local = side direction. If starboard (+side) water high, we want top leaning away from side, i.e., toward -side → b negative when hS > hP → rotation.x = atan2(hP - hS, beam)? Wait: top leans toward direction of positive rotation... b>0 → +Y→+Z (top leans toward side/starboard). We want top to lean opposite to the high side: top leans toward port when starboard is high. So b = -atan2(hS - hP, beam) = atan2(hP - hS, beam). Eh, honestly small sign errors just mirror the roll — visually still plausible. But let's get it right.

Similarly pitch: rotation.z = a, a>0 → +X(bow)→+Y (bow up). Bow high water → bow up → a = +atan2(hF - hB, 2arm). ✓.

Also add gentle extra roll sway (sin(t*0.7)*0.03) for life, and slight y bobbing already from waves.

Smooth the orientation with lerp to avoid jitter (samples are deterministic smooth anyway).

**Ocean shader details:**

Uniforms: uTime, uSunDir, uSunColor, cameraPosition (built-in), fog params (use THREE fog integration: ShaderMaterial with fog: true and include fog chunks). I'll write custom fog: simpler to include `#include <fog_pars_fragment>` etc. and set material.fog = true with uniforms merged with UniformsLib.fog. With ShaderMaterial, need `THREE.UniformsUtils.merge([THREE.UniformsLib.fog, custom])` and set `fog: true`. Include fog chunks in shader. That gives scene.fog applied to water. 

Vertex shader:
```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal; // maybe not needed if fragment computes
varying float vCrest; // wave height info for foam

// wave function
float waveHeight(vec2 p, float t) {
  float h = 0.0;
  // 5 waves
  h += 0.38 * sin(dot(d1, p) * k1 - w1 * t);
  ...
  return h;
}
```

But Gerstner needs per-wave cos too for displacement. Write:

```glsl
vec3 gerstner(vec2 p, float t) {
  vec3 disp = vec3(0.0);
  // wave 1
  {
    vec2 d = vec2(0.961, 0.275); // normalized
    float k = 6.28318 / 26.0;
    float w = 1.35; // angular speed rad/s... 
    float a = 0.34;
    float q = 0.55;
    float f = k * dot(d, p) - w * t;
    float s = sin(f), c = cos(f);
    disp.x += q * a * d.x * c;
    disp.z += q * a * d.y * c;
    disp.y += a * s;
  }
  ... x5
  return disp;
}
```

ω per wave: choose physically-ish: ω = sqrt(g k) with g=9.81: for L=26, k=0.2417, ω=√(9.81*0.2417)=1.54. L=13: k=0.483, ω=2.18. L=7: k=0.898, ω=2.97. L=38: k=0.165, ω=1.27. L=4.5: k=1.396, ω=3.70. These give nice motion. Use exact same numbers in JS.

JS heightAt: 
```ts
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) h += w.a * Math.sin(w.k * (w.dx * x + w.dy * z) - w.w * t);
  return h;
}
```
with WAVES defined as const array with dx, dy (normalized), k = 2π/L, w, a. GLSL must use identical constants — I'll generate the GLSL wave code from the same array via template string! That guarantees match. 

```ts
const WAVES = [
  { dx: 0.9612, dy: 0.2759, L: 26.0, a: 0.34, q: 0.5 },
  ...
];
// compute k, w in JS; generate GLSL snippet
```

Nice — generate GLSL in a template literal:

```ts
const waveGLSL = WAVES.map(wv => `
  {
    vec2 d = vec2(${wv.dx}, ${wv.dy});
    float f = ${wv.k} * dot(d, p) - ${wv.w} * t;
    ...
  }`).join('\n');
```

Use full precision floats. Since both computed from same doubles, JS Math.sin vs GLSL sin could differ by tiny amounts (GPU precision) — acceptable ("must match the picture" — visually matches; test presumably tolerance-based). To be safer, could declare waves with `highp` and the test tolerance probably ~1e-2 or so. Fine.

Fragment shader for water:

```glsl
varying vec3 vWorldPos;
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyHorizon;
uniform vec3 uSkyZenith;

void main() {
  vec2 p = vWorldPos.xz;
  float e = 0.35; // normal epsilon... but displacement function horizontal shift; use height-only for normal
  float h  = waveHeight(p, uTime);
  float hx = waveHeight(p + vec2(e, 0.0), uTime);
  float hz = waveHeight(p + vec2(0.0, e), uTime);
  vec3 n = normalize(vec3(-(hx - h) / e, 1.0, -(hz - h) / e));
  
  vec3 V = normalize(cameraPosition - vWorldPos);
  float fresnel = pow(1.0 - max(dot(n, V), 0.0), 5.0) ... use 0.02 base:
  float f = 0.02 + 0.98 * pow(1.0 - max(dot(n, V), 0.0), 5.0);
  
  // water body color: deep vs shallow by distance to island center
  float dIsl = length(p);
  float shallow = smoothstep(30.0, 21.0, dIsl); // 1 near island
  vec3 base = mix(uDeepColor, uShallowColor, shallow * clamp(...));
  // also fake subsurface: wave slope toward sun
  float sss = smoothstep(0.4, 1.0, h / maxAmp) * ... 
  
  // sky reflection color
  vec3 R = reflect(-V, n);
  vec3 sky = mix(uSkyHorizon, uSkyZenith, pow(clamp(R.y, 0.0, 1.0), 0.6));
  // sun glow in reflection
  float sunGlare = pow(max(dot(R, uSunDir), 0.0), 60.0);
  
  // specular (Blinn)
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(n, H), 0.0), 350.0) * ...;
  
  vec3 col = mix(base, sky, f);
  col += uSunColor * spec * 2.0 + uSunColor * sunGlare * 0.5;
  
  // foam near crests
  float crest = smoothstep(0.55, 0.95, h / uMaxA); // h near max
  // foam near shore
  float shoreFoam = smoothstep(24.5, 21.5, dIsl) * (0.5 + 0.5 * noise-ish);
  col = mix(col, vec3(0.95), clamp(crest*0.5 + shoreFoam*..., 0, 1));
  
  gl_FragColor = vec4(col, 1.0);
  #include <fog_fragment>  // needs gl_FragColor... 
}
```

Note: with ShaderMaterial and fog chunks, `fog_fragment` uses `gl_FragColor` — in newer three versions with WebGL2 the chunk works on gl_FragColor if we assign it. Three r150+ still supports gl_FragColor in ShaderMaterial (it wraps). Which three version? Use recent (r160-r170). `#include <fog_fragment>` expects `gl_FragColor` defined. In modules, renderer may define gl_FragColor via... For ShaderMaterial, three injects `precision` and common stuff but gl_FragColor must be declared by us in WebGL1 style; three's WebGLProgram for GLSL3? Default ShaderMaterial GLSL version: three compiles as GLSL1 (adds `#version` only if material.glslVersion set). Actually in modern three (r152+), for WebGL2, shaders are auto-converted? No — three keeps GLSL1 style and prepends compatibility defines... Let me recall: THREE.WebGLProgram with `isWebGL2`... Modern three still uses GLSL ES 1.0 shaders compiled as ES 1.00 unless glslVersion: THREE.GLSL3. gl_FragColor works fine in ES 1.00. And fog chunks use gl_FragColor. ✓. But tone mapping: ShaderMaterial doesn't apply tone mapping automatically! `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` need manual inclusion, and they operate on gl_FragColor. For output color space: with renderer.outputColorSpace = SRGBColorSpace, materials must include colorspace_fragment to convert. If I omit, my colors go through no conversion → they'll look different (darker? Actually linear values written directly to a sRGB-ish drawing buffer... renderer doesn't do automatic conversion for ShaderMaterial; the canvas is not sRGB-aware, so linear values appear... hmm.

Standard practice in ShaderMaterial: include at end:
```glsl
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
```
Order in three's meshphysical: tonemapping, colorspace, fog, premultiplied_alpha, dithering. Actually order: `<output_fragment>` ... modern chain: tonemapping_fragment, colorspace_fragment, fog_fragment, premultiplied_alpha_fragment, dithering_fragment. I'll include tonemapping + colorspace + fog in that order. tonemapping_fragment uses `toneMapping` defines — for ShaderMaterial, does the renderer set TONE_MAPPING define? Yes: WebGLProgram adds tone mapping code based on renderer.toneMapping for materials... it checks `material.toneMapped` (default true) — the program includes tone mapping functions when renderer.toneMapping !== NoToneMapping and material.toneMapped. The `#include <tonemapping_fragment>` resolves to `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb)` guarded by #if defined(TONE_MAPPING). And the toneMapping function is defined in the prefix when TONE_MAPPING defined. For ShaderMaterial these defines are set too (parameters.toneMapping = material.toneMapped && renderer.toneMapping !== NoToneMapping). Yes, ShaderMaterial gets tonemapping defines. Similarly colorspace_fragment uses linearToOutputTexel which is generated in prefix for all materials. ✓

So water ShaderMaterial: 
```js
new THREE.ShaderMaterial({
  uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib['fog'], {...}]),
  vertexShader, fragmentShader, fog: true
})
```
Note: UniformsUtils.merge clones — colors get cloned fine. But merge with Color values: it clones via .clone() — ok. Careful: merge clones uniforms; keep reference to material.uniforms afterwards.

Also need `uMaxA` = sum amplitudes for foam normalization; compute in JS from WAVES.

waveHeight in fragment: generate from same JS array. Also vertex needs gerstner with horizontal. I'll generate two snippets: `WAVE_GLSL_HEIGHT` (returns float) and `WAVE_GLSL_DISPLACE` (vec3). Both from same data.

vCrest/vHeight: pass world pos; fragment computes height itself — fine.

Ocean geometry: PlaneGeometry(400, 400, 255, 255)? "at or below 256x256 segments" — use 255? Use 256 → 257² ≈ 66k verts. PlaneGeometry(400,400,256,256) rotated -π/2 about X. Position y=0. Mesh frustumCulled = false (since displaced). 

Also, plane vertices 1.5625 units apart. Wavelength 4.5 → 3 verts/wave. Slight aliasing but per-fragment normals + foam hide it. Could reduce min wavelength to 6. Let me choose wavelengths: 30, 17, 9.5, 5.5, 3.2? The short one aliases. Spec: "different directions, wavelengths and speeds; waves clearly visible (crest-to-trough 0.5–2)". I'll use L: 34, 21, 12, 6.5, 3.8 with amps 0.42, 0.26, 0.14, 0.07, 0.035 → sum 0.925 → crest-trough up to 1.85, typical ~1.2. 

Hmm wait, also the ocean must be ≥400×400 centered on origin ✓.

Water detail normal: add small-scale procedural normal perturbation in fragment (sin-based ripples, distance-faded) for micro sparkle:
```
float rip = sin(p.x*3.1 + t*2.0)*sin(p.y*2.7 - t*1.7) ... 
```
Add tiny normal perturbation attenuated by distance to camera to avoid aliasing far away. Keep subtle. This boosts realism a lot. I'll add 2-3 tiny sine ripples.

**Sky:**

Custom dome: SphereGeometry(600, 32, 15) BackSide shader:
```
varying vec3 vDir (world direction)
color = mix(horizon, zenith, pow(max(dir.y,0), 0.55))
below horizon: mix to sea-haze color
sun: disc + glow: d = dot(dir, sunDir); glow = pow(max(d,0), 350)*big + pow(max(d,0), 8)*0.2... 
```
Add subtle warm band near horizon toward sun. Include tonemapping/colorspace includes. fog: false. depthWrite: false. Also maybe a few... no clouds? Could add procedural clouds via fbm in sky shader — adds realism! Simple 2D fbm noise on direction projected: cloud = fbm(dir.xz / dir.y ...) — doable with hash noise. Risky but nice. I'll add light soft clouds: only where dir.y > 0.02, using value noise fbm 4 octaves, coverage ~0.35, soft. With tone mapping it should look ok. Let me include — it elevates "looks like a game". Keep subtle to avoid artifacts.

Sun position: elevation ~35°, azimuth such that light comes from side-back relative to camera for nice specular path on water toward camera-ish. Camera at (35,12,35) looking at origin: view dir ≈ (-0.7,-0.2,-0.7). Sun glitter path visible if sun is roughly opposite... specular reflection of sun visible when sun ahead in view. Place sun at azimuth ~200°? Let's think: sun direction (from origin toward sun) S. For glitter visible in view direction V=( -0.7,~,-0.7 ), need S ≈ mirror... sun behind-left of camera gives glitter in front. Camera looks toward -x,-z. Put sun at (-0.55, 0.5, -0.35)-ish → ahead-left, glitter visible in scene center. Also lights island & boat nicely (front-left lighting from camera view... boat at (12,14) — sun from (-x,-z) means boat's camera-facing side is lit? Camera sees boat from (+x,+z) side; sun from (-x,-z) = backlit boat → rim/sail translucent look — actually dramatic! But boat dark side toward camera. Hmm. Alternatively sun from (0.5, 0.45, -0.6): front-right-ish... Let me pick sun azimuth giving pleasing light on island + visible glitter: sun at direction normalize((-0.45, 0.42, -0.79))? Let me just compute: I want sun elevation ~30-38°. Choose S = normalize(vec3(-0.62, 0.55, -0.56)) — pointing away from camera, slightly left; camera looks at (-0.7,-0.24,-0.7) direction; sun is up-left of view center → glitter path leads toward horizon left of island. Island lit from back-left; camera side partially shaded... For "good looking", front-side lighting is safer: sun from behind-right of camera: S = normalize((0.55, 0.5, 0.35))? Then light comes from camera direction — flat-ish but everything visible, shadows cast away from camera (hidden behind objects). Backlight is moodier: long shadows toward camera, glitter path. 

Compromise: sun from the side: S = normalize((-0.75, 0.5, 0.42))? View from (35,12,35) toward origin; side-light from -x: island's -x side lit, +x side (camera side) shadowed gradient — nice modeling. Glitter: sun to the left, reflection visible on water left of island... V≈(-0.7,-0.2,-0.7); mirror of V about normal (0,1,0) is (-0.7, 0.2, -0.7) → glitter appears where reflection vector ≈ sun dir: reflect view about water normal gives direction (-0.7,0.2,-0.7)... sun at (-0.75,0.5,0.42) — dot with (-0.7,0.2,-0.7)norm ≈ (-0.75*-0.7 + 0.5*0.2 + 0.42*-0.7) = 0.525+0.1-0.294=0.33 → sun not in mirror direction; glitter weak. 

To get a visible glitter path toward horizon in view center, sun should be near the mirror of view dir across horizon: mirrorDir = normalize(-0.7, +0.24, -0.7)≈(-0.68,0.23,-0.68)... so sun elevation ~13-20° in direction (-0.68, ~, -0.68) → e.g., S = normalize((-0.62, 0.38, -0.68)) → elevation asin(0.38/1) with norm... compute: (-0.62,0.38,-0.68), len = sqrt(0.384+0.144+0.462)=sqrt(0.99)≈0.995 → S≈(-0.623,0.382,-0.683), elevation ≈ 22.5°. That gives golden-ish low-ish sun, glitter path toward horizon in view, long shadows. Island backlit from far side... island at origin, sun from (-x,-z) — camera at (+x,+z): island front (camera side) in shade. Hmm, shade side faces camera → dark island. Not ideal but with hemisphere fill + sky it can look moody-nice. Alternatively flip: sun toward (+x,+z) behind camera: S=(0.62,0.38,0.68) → everything front-lit, glitter path behind camera not visible, but sun disc visible? Sun behind camera not visible; sky in view is the anti-sun side — bluer, less dramatic but clean.

Middle: sun to the right-back: S = normalize((0.55, 0.4, -0.55))?? Let me consider classic postcard: sun low left, path on water. Camera (35,12,35) looking NW-ish (toward -x,-z). Put sun to the SW: S = normalize((-0.8, 0.35, -0.2))? Elevation ~20°, azimuth left of view center. Island side lit from left; right side (camera) softer shadow. Some glitter on left water. Shadows stretch to the right (+x,+z) — toward camera-right, visible on island ✓ (shadow of palm cast on sand visible). That's nice.

Let me finalize: sunDir = normalize(vec3(-0.72, 0.42, -0.30)). Norm: sqrt(0.518+0.176+0.09)=sqrt(0.784)=0.885 → (-0.813, 0.474, -0.339). Elevation ≈ 28°. Fine — warm afternoon.

Hmm, but island front dark-ish... Hemisphere light sky-blue fill will keep shadow side pretty. Also I can bias water/sky colors warm. OK go.

Actually, let me reconsider — I want the iconic look: warm sun catching the sail, glitter path visible. Sun from front-left of camera: camera forward ≈ (-0.7,-0.2,-0.7). Front-left ≈ forward rotated left... left of view = cross(up, forward) = ... view forward f=(-0.707,0,-0.707) normalized xz; left vector = (f.z, 0, -f.x)?? cross(up=(0,1,0), f) = (1*f.z - 0, 0 - 0, 0 - 1*f.x)= (f.z, 0, -f.x) = (-0.707, 0, 0.707) → that's left. Front-left dir ≈ f + left = (-1.414, 0, 0) → normalized (-1,0,0) → sun toward -x: S=(-0.85, 0.4, 0.0)? Then glitter path along -x horizon which is in view left. Island lit from -x side: right side (toward camera +x) in shade → gradient across island. Boat at (12,14): lit from -x side, camera sees mix. Sail could glow if translucent... skip translucency; white sail lit enough by fill.

I'll go with S = normalize((-0.78, 0.40, -0.18)) → norm sqrt(0.608+0.16+0.032)=sqrt(0.8)=0.894 → (-0.872,0.447,-0.201), elevation 26.6°, azimuth mostly -x slightly -z (front-left of camera). Sun disc visible in sky in view (view covers azimuth range... camera fov 55?, aspect 16:9 → horizontal fov ~85°, view center azimuth 225° (pointing to -x,-z)... sun azimuth: atan2(z=-0.2, x=-0.87) ≈ 180+13 = 193°... view center azimuth = atan2(-0.707,-0.707) = 225°. Sun at 193° is 32° left of center — within half-fov ~42° ✓ sun visible near left edge of frame! 

So the sun disc will be visible in the upper-left of the view, elevation 26.6° vs camera pitch down ~-13°, vertical fov ~55°... sun elevation 26.6 above horizon; camera looks down 13°, so sun is ~40° above view center — outside vertical half-fov (~27°)?? Depends on aspect. Vertical fov: if fov=55 vertical, half=27.5°, camera pitched down 13.4°, top of frame at +14° elevation. Sun at 26.6° → NOT visible. Hmm. Options: lower sun elevation to ~12-15° (golden hour — even prettier, longer shadows, stronger glitter), or wider fov. Low sun = gorgeous warm scene. Let's do elevation ~14°: S = (-0.90, 0.25, -0.24) norm: sqrt(0.81+0.0625+0.0576)=sqrt(0.93)=0.964 → (-0.933, 0.259, -0.249). Elevation = asin(0.259)=15°. Sun top of frame ~14° — borderline visible. Warm low sun → colors: warm white sun, sky with warm horizon band near sun. Golden hour look. Water specular path strong. I like it. Shadows long — palm shadows across sand ✓.

But low sun + shadow camera: fine, just direction. Shadow bias care with low angle — use normalBias.

Sun color: warm (1.0, 0.75, 0.5)-ish, intensity ~2.5-3 (with physically-based-ish lighting + ACES). Hemisphere: sky #bcd8ff ground #3a4b3f, intensity 0.6. Ambient maybe not needed with hemi.

renderer: toneMapping = ACESFilmic, exposure ~1.0-1.15, outputColorSpace = SRGB (default in modern three). shadowMap.enabled, type PCFSoftShadowMap. shadow map 2048. Shadow camera: orthographic box covering island (±30) + boat area (x up to ~20): cover ±45 to be safe: left/right/top/bottom ±45, near 1, far 200, positioned at sunDir * 90 + target(5,0,5)... The sun target: center between island and boat ~ (6,0,7). Set sun.position = target + sunDir*120; sun.target.position = target; add target to scene.

**Island colors + noise:**

Implement deterministic value noise:
```ts
function hash2(x: number, y: number): number { ... }
function vnoise(x,y): bilinear smooth interp of hash at lattice
function fbm(x,y,oct)
```
Standard. Use for island shape, colors, leaf sway variety, cloud? (cloud noise in GLSL separately).

Island height:

```ts
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const a = Math.atan2(z, x);
  // coastline radius variation (periodic in angle): use noise around circle
  const wob = fbm(Math.cos(a) * 1.5 + 7, Math.sin(a) * 1.5 + 3, 2); // ~0..1
  const R = 19 + 4.5 * (wob - 0.5) * 2; // 14.5..23.5 hmm too much; R = 19 + 3*(wob-0.5)*2 → 16..22
  const t = r / R;
  let h = 0;
  if (t < 1) {
    h = 9.0 * Math.pow(1 - t * t, 1.5);
    h += 1.6 * fbm(x * 0.09 + 11, z * 0.09 + 17, 3) * (1 - t * t); // lumpy interior
    h += 0.5 * fbm(x*0.3, z*0.3, 2) * (1-t);
  } else {
    // underwater shelf: drop below
    h = -1.2 * Math.min(1, (t - 1) * 6); // quick drop near shore... 
    h -= 6 * smoothstep(1, 1.9, t); // seafloor
  }
  return h;
}
```

Hmm wait — continuity at t=1: inside gives h→0 as t→1 (since (1-t²)→0 and noise masks →0) ✓ outside h starts 0 ✓.

But also the noise "fbm(...)*(1-t*t)" at t→1 → 0 ✓.

Peak: 9 + up to ~2 = ~11 at center-ish. Above spec 5-15 ✓. Across: R up to ~22 → 44 across ✓.

Geometry: radial disk grid: rings M=72 (r from 0 to 34, non-linear: denser near shore?), segments N=140. r_max=34 where t≈1.7 → h≈-6ish. Underwater mostly hidden; fine.

Vertex colors per vertex:
```
h, slope (from normal.y after computeVertexNormals... need normals first; do computeVertexNormals then second pass colors using normal.y)
sand: #e8d8a8-ish (0.91,0.85,0.66) wet sand darker near waterline (0.72,0.62,0.45)
grass: mix of (0.25,0.45,0.16) with variation noise
rock: (0.45,0.42,0.38) where slope steep or high
underwater: darker sandy (0.5,0.5,0.4) tinted... underwater barely visible; still color (0.6,0.55,0.42)*0.8.
```
Blend zones with smoothsteps + noise dither to avoid hard lines.

Material: MeshStandardMaterial({vertexColors: true, roughness: 0.95, metalness: 0}). receiveShadow = true; castShadow = true (island should cast shadow onto water? Water is ShaderMaterial without shadow receive... island shadow on water won't show. Island casting self-shadow yes — enable castShadow too.)

Also underwater part: if water is opaque, invisible — good, no need for water transparency.

Wait — but then near-shore, wave troughs might reveal... water is a solid surface, island pokes through it near shore — normal intersection look. Sand under water hidden by opaque water — fine, and shallow-water color in water shader fakes depth ✓.

**Palm placement:** choose angles, radii; compute y = islandHeight; require y > 1.2; 6 palms. Trunk curve: from base (x, y-0.2, z) up with lean; height 3.5-5.5; lean direction random-ish (deterministic via seed). Build curve points: p0 base, then 3-4 points increasing lean. TubeGeometry(curve, 12, radius 0.16, 7 radial) — but taper: TubeGeometry constant radius. To taper, modify... simpler: use CylinderGeometry bent? Or stack of short cylinders? Alternative: build trunk via LatheGeometry? Can't curve.

Option: TubeGeometry then scale vertices by (1 - 0.4*s) where s is position along... TubeGeometry vertices ordering: grid (tubularSegments+1) × (radialSegments+1). I can post-process: for each vertex, compute its index along length (i = floor(idx / (radialSegments+1))), scale offset-from-curve... complex. Alternative: accept constant radius 0.15 with slight... palms taper visibly. Cheap trick: use two tube segments with different radii? Meh.

Better: build trunk with my own loft: rings along curve, radius lerped 0.22→0.12, plus slight ring bulge noise (rings of a palm!). I can generate BufferGeometry: sample curve at S=14 points, get tangent frames via curve.computeFrenetFrames(S, false), build rings of R=8 verts, radius(s) = lerp(0.20, 0.11, s) * (1 + 0.06*sin(s*π*14)) for ring bumps, indices, normals computed. That's straightforward and gives real palm trunks with ring texture feel. ~14*8=112 verts per trunk. 6 trunks → merge? Separate meshes fine (6 draw calls, trivial). Trunk material: brown-gray, roughness 1. Maybe slight vertex color darkening at base. Keep simple material color (0.51,0.4,0.3)... palms are grayish: (0.55,0.47,0.38).

Crown: at curve end, leaves start. Also add a few "coconut" spheres.

Leaves InstancedMesh: geometry = single leaf strip. Leaf: length ~2.4-3.0, built along +Z? Let me build along +X with base at origin: segments 10 along length; width profile w(s) = 0.32 * sin(π * min(1, s*1.15))^0.8 → 0 at base & tip, max ~s=0.45. Droop: y(s) = -1.1 * s^2 (plus base lift 0.15*sin?). Cross-section: 3 verts per ring (left edge, center spine raised +0.05, right edge) → V-fold. Build indices accordingly. DoubleSide.

Per instance: for palm p at trunk top T_p with n fronds (7): yaw = golden angle increments + palm seed; pitch (elevation) varies 10°..45° (upper leaves more upright); scale varies 0.85-1.15; phase random.

Base matrix per instance: 
```
m = compose(position=T, quaternion=qYawPitch, scale=s)
```
where leaf local +X is outward direction; yaw rotates around Y; pitch = rotate about the local Z (perp) to tilt up: q = Qy(yaw) * Qz(pitch)? If leaf along +X, rotating about Z by +elevation raises tip ✓ (X→Y for positive angle about Z... rotation about Z maps X toward Y ✓).

Sway per frame: additional rotation about... wind sway = rotate around leaf base: apply small rotation Qs (axis mix) before/after. Compose: q_final = qBase * qSway, where qSway = rotation about local Z by swayZ(t) and local Y... sway should bend tip: rotating about local Z (pitch axis) by ±0.06 and about local X (roll) by ±0.04 with time-varying phase: swayZ = 0.07*sin(t*1.3 + phase) + 0.03*sin(t*2.7+phase*1.7); swayX = 0.05*sin(t*1.1+phase+1.3)... 

Also gusts: global wind factor g = 0.6 + 0.4*sin(t*0.4)... fine.

Update loop: 49 instances × compose → trivial. instanceMatrix.needsUpdate = true ✓.

Leaves material: MeshStandardMaterial DoubleSide, color green — vary per instance via setColorAt (instanced color multiplies material color... instanceColor replaces? It multiplies diffuse). Set material color white-ish and instance colors greens? MeshStandardMaterial with vertexColors? InstancedMesh color works with `mesh.instanceColor` — set via setColorAt before first render; needs material with `vertexColors`? No — instanceColor is handled when `material.vertexColors`... Actually three multiplies diffuse by instanceColor if instanceColor set — requires nothing special? In three, InstancedMesh.setColorAt creates instanceColor attribute; the shader uses it when `USE_INSTANCING_COLOR` defined — automatic when mesh.instanceColor !== null. ✓ It multiplies. Set base material color white, instance colors around (0.2-0.35, 0.45-0.6, 0.15-0.25) greens. Also leaves should castShadow — InstancedMesh castShadow = true ✓ (works).

**Foam near shore:** water shader needs island radius... approximate: foam ring at distance ~20-23 from origin with angular noise. Use GLSL noise (hash-based value noise) for foam edge breakup. Also foam at wave crests: where height > 0.55*maxA... crest foam on Gerstner: use Jacobian-ish or just height threshold with noise. Add moving noise: foamNoise = vnoise(p*0.8 + t*0.3)... Keep simple: 

```
float crestF = smoothstep(0.6, 0.9, h / uMaxA + 0.25*noiseTerm);
float shoreF = smoothstep(23.5, 20.5, dIsl) * smoothstep(0.3, 0.7, noiseTerm2);
foam = clamp(crestF*0.6 + shoreF, 0, 1) * 0.8;
col = mix(col, foamColor(0.9,0.95,0.97), foam);
```
Also shoreline: water meets sand — a white foam band right at intersection is great. The island intersection at radius ~R(ang) varies 16-22; use distance-based band 22→18 with noise to fake. OK.

**Fog:** scene.fog = new THREE.Fog(horizonColor, 70, 260)? Camera at (35,12,35) — island ~50 away; ocean extends to 283 from camera (corner). Fog 60→240. Sky dome excluded from fog. Fog color must match sky at horizon in view direction... The sky horizon color: warm haze near sun, cooler opposite. A single fog color can't match both, but horizon band is fairly uniform; pick light warm blue-gray. With dome having its own gradient + sun glow, mismatch acceptable if horizon band ≈ fog color. I'll make dome horizon color equal fog color (uniform-ish horizon, gradient mostly above 20°). 

**Tone mapping/exposure:** ACES, exposure 1.05. sRGB output default. Colors: define in linear-ish; I'll tune.

**Sky shader clouds:** value-noise fbm in GLSL:

```glsl
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
float noise(vec2 p){ ... bilinear ... }
float fbm(vec2 p){ 4 octaves }
```
Clouds: 
```
vec2 sp = dir.xz / (dir.y + 0.15); // project onto plane above
float c = fbm(sp * 0.35 + vec2(uTime*0.01, 0));
float cl = smoothstep(0.55, 0.75, c) * smoothstep(0.02, 0.15, dir.y);
color = mix(color, cloudColor, cl*0.5);
```
cloudColor warm white lit by sun: mix(white, sunColor, pow(dot...)) — keep simple: mix(vec3(1.0,0.98,0.95), vec3(1.0,0.85,0.7), warmth). Also sun glow behind clouds. Clouds drifting slowly with uTime ✓ (delta-time driven since uTime = elapsed). Subtle: cl*0.45.

Wait — sky dome must not be affected by fog, and must render behind everything: radius 500 < camera far (set far 2000). renderOrder = -1, depthWrite false, material.fog=false, side=BackSide. Also `toneMapped` — include tonemapping include so consistent.

**Boat position vs island:** boat at (12,14): distance from origin = 18.44. Island radius up to ~22 at edges! Boat might be INSIDE island shoreline! Careful: R = 19 + 3*(wob-0.5)*2 ∈ [16,22]. At boat angle atan2(14,12)=49.4°, need island edge < ~16 there so boat at 18.4 is in water with margin. I control the noise: make island "peanut"? Simpler: multiply island radius by angular mask ensuring water channel at boat's angle: e.g., reduce R near angle 49°: R *= (1 - 0.35 * gauss(angDiff, 0.5rad))? That carves a bay where boat sits — natural! Bay at boat bearing, island main mass elsewhere. Or just shift/reshape so that direction is water: I'll add a deterministic "bay" term:

```
const bayAng = Math.atan2(14, 12); // ≈0.86 rad
const da = angleDiff(a, bayAng);
const bay = Math.exp(-(da*da) / (2*0.55*0.55)); // 1 at bay center
R = (19 + 3*(wob-0.5)*2) * (1 - 0.45*bay); // → ~10.5-12 in bay
```
Boat at 18.4 → water ✓ with ~6+ units clearance. Palm beach then wraps around. Also check island across: R max 22 → 44 across ✓ ("about 30-50"). Peak 9+noise ≈ 11 ✓.

Also boat drift ±1.2 keeps in bay ✓. Distance from origin max ~19.6 <25 ✓.

**Camera:** fov 55, near 0.1, far 1500. Position (35,12,35), lookAt(0,2,0). Maybe slight... spec says exactly that. ✓ No controls (allowed but keep static — simpler; "OrbitControls allowed if start there" — I'll skip controls to guarantee no movement... Actually adding OrbitControls gives users interactivity; but risk: none if autoRotate off. I'll include OrbitControls with damping, target (0,2,0) — starts exactly there. Hmm, controls modify camera on user input only. Safe. But adds import; fine. I'll include it — interactive bonus, starts at exact position. Actually... "keep this view" — with controls the user could move it; test might check camera position after some time — controls don't move by themselves ✓. I'll include.

Hmm, but if the test checks `camera.position` equals (35,12,35) — controls with damping and no input won't change it ✓.

**Ocean time:** use clock.getElapsedTime() for wave time. But pausing? fine. `time()` returns current uTime used. Boat uses same.

Let me also double check the "heightAt" semantics: "returns the vertical displacement your shader applies at the undisplaced position (x,z) at wave time t". So h = Σ a sin(k·(d·p) − ωt) ✓ matches GLSL waveHeight(p, t) which uses undisplaced p. In vertex shader, displacement uses original position attribute p ✓.

**Shadow details:** renderer.shadowMap.enabled = true; type = PCFSoftShadowMap. Sun: DirectionalLight, castShadow, mapSize 2048, camera ortho ±48 (island r~24 + boat 20 + margins; shadows of palms length ~12 from low sun; cover ±50), near 20, far 260 (position at dir*140). bias -0.0005, normalBias 0.6? For terrain acne use normalBias ~0.5-1.0. I'll set bias=-0.0002, normalBias=0.8.

Water receiveShadow? ShaderMaterial doesn't include shadowmap chunks — skip (island shadow on water absent, acceptable).

**Island geometry detail:** radial grid M=80 rings × N=160 segments = 12.9k verts — fine. r spacing: r_i = 34 * (i/M)^1.15? Slightly denser center... Shore zone r 16-22 needs density: use pow 1.0 uniform-ish then it's fine (34/80=0.42 spacing). Add noise-based height sampling per vertex ✓. computeVertexNormals.

Colors: compute per-vertex after normals: slope = 1 - normal.y.

Let me write color logic:
```
const n = fbm(x*0.35+31, z*0.35+13, 3); // 0..1
sand dry: (0.83, 0.76, 0.58); wet: (0.62, 0.55, 0.42)
grass: (0.23, 0.42, 0.15) mixed with (0.35,0.5,0.2) by n
rock: (0.42, 0.39, 0.35)
```
```
let col;
const h = pos.y;
// base sand
col = mix(wet, dry, smoothstep(0.0, 0.9, h + n*0.4));
// grass above ~1.6 with slope mask
const grassMask = smoothstep(1.3, 2.6, h + n*0.8) * smoothstep(0.55, 0.35, slope);
col = mix(col, grassCol, grassMask);
// rock on steep
const rockMask = smoothstep(0.45, 0.7, slope) * smoothstep(-0.5, 0.5, h);
col = mix(col, rockCol*(0.8+0.4*n), rockMask);
// underwater darken toward blue-sand
if (h < 0) col = mix(col, (0.35,0.42,0.38), smoothstep(0,-2,h));
```
smoothstep in TS — write helper.

**Now GLSL noise for water foam:** include hash/noise/fbm in water fragment (small). Or pass precomputed... fine inline.

**Check three version specifics:**
- `renderer.outputColorSpace = THREE.SRGBColorSpace` (default already).
- `useLegacyLights` removed in newer; light intensities in "physical" mode: since r155, lights use physical units by default? `renderer.useLegacyLights` default false since r155 → DirectionalLight intensity 3 with ACES... Directional intensity is in lux-ish scaled... Practically: dir intensity 2.5-3.5 works with ACES. Hemisphere 0.5-1.0. I'll tune: sun 3.0 warm, hemi 0.7.
- `THREE.ColorManagement` enabled by default; Color hex set via setHex are sRGB → converted. For shader uniforms with raw colors, use `new THREE.Color().setRGB(r,g,b, THREE.LinearSRGBColorSpace)`? Colors passed as uniforms to ShaderMaterial are NOT auto-converted. I'll just hand-specify linear-ish values and tune visually. Since I can't preview, choose sane values: deep water (0.02, 0.10, 0.16) linear, shallow (0.10, 0.45, 0.50)... after ACES these darken/desaturate; bump a bit: shallow (0.12, 0.5, 0.52). Sky zenith (0.15, 0.32, 0.62)? linear... Sky gradient after ACES will be tone mapped — typical sky zenith linear ~ (0.2, 0.4, 0.9)? Let me think: ACES maps 1.0 → ~0.8. For a bright blue sky, zenith linear (0.25, 0.45, 0.95), horizon (0.75, 0.85, 0.95) warmish (0.85,0.8,0.75)? With fog color matching horizon: Fog color in three is converted? scene.fog.color — set via setHex converts sRGB→linear ✓ automatically (ColorManagement). For uniform vec3 I pass values directly. I'll keep water's reflected sky approx matching dome constants — share constants between JS (dome uniforms + fog) and GLSL.

Simplest: define palette in JS as THREE.Color with `setRGB(..., LinearSRGBColorSpace)`... Actually `new THREE.Color(0.5,0.6,0.7)` sets components directly (no conversion; setRGB default color space is... in newer three, Color.setRGB(r,g,b, colorSpace = ColorManagement.workingColorSpace) → working = linear-srgb → no conversion ✓). So `new THREE.Color(0.55,0.65,0.78)` = linear values as given. Good: I'll define all palette colors as linear triples directly.

Fog: `new THREE.Fog(color, near, far)` — color as Color object ✓. Fog uniform is converted? The fog color uniform gets the color as-is (linear working space) ✓ consistent with shader math.

Sky dome shader colors as uniforms (linear) ✓, water uses same uniforms for reflection ✓ consistent.

**Writing the code structure:**

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ---------- wave data ----------
interface Wave { dx:number; dy:number; L:number; a:number; q:number; k:number; w:number; }
const WAVES: Wave[] = [ ... ];
compute k = 2π/L, w = sqrt(9.81*k)
const MAX_AMP = sum a

heightAt JS.

// GLSL snippets from WAVES
const waveHeightGLSL = `float waveHeight(vec2 p, float t){ float h=0.0; ${WAVES.map(...)}; return h; }`
```

Hmm — generate per-wave terms inside functions via map/join.

```
const WAVE_TERMS = WAVES.map(w => `{
  vec2 d = vec2(${w.dx.toFixed(6)}, ${w.dy.toFixed(6)});
  float f = ${w.k.toFixed(6)} * dot(d, p) - ${w.w.toFixed(6)} * t;
  h += ${w.a.toFixed(6)} * sin(f);
}`).join('\n');
```

For displacement add cos terms with q.

Full water shader — write carefully.

Also `cameraPosition` uniform is available in ShaderMaterial fragment? `cameraPosition` is declared in common vertex prefix... In three, `uniform vec3 cameraPosition` is in the fragment prefix too (yes: WebGLProgram adds cameraPosition to fragment prefix for non-raw materials). ✓

Fog includes: vertex needs `#include <fog_pars_vertex>` and in main `#include <fog_vertex>` (requires mvPosition variable named... fog_vertex uses `vFogDepth = -mvPosition.z;` — chunk expects `mvPosition` in scope. I'll name my var mvPosition.)

Water vertex:
```glsl
uniform float uTime;
varying vec3 vWorldPosition;
#include <fog_pars_vertex>? no pars for vertex fog is fog_pars_vertex declaring varying vFogDepth — yes.
void main(){
  vec3 p = position; // plane is XY before rotation? PlaneGeometry rotated via mesh.rotation → position is in plane local (x,y,0). 
}
```
Careful: If I rotate the mesh (rotation.x = -π/2), local position.z is up. Easier: rotate geometry itself: `geo.rotateX(-Math.PI/2)` so position.xz is world xz, position.y = 0. Then displacement adds to y. modelMatrix = identity (mesh at origin) → world pos = position + disp ✓.

```glsl
void main(){
  vec3 gp = position; // y=0
  vec3 disp = gerstner(gp.xz, uTime);
  vec3 displaced = gp + disp;
  vec4 wp = modelMatrix * vec4(displaced, 1.0);
  vWorldPosition = wp.xyz;
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
```

Fragment: as designed with fog, tonemapping, colorspace includes.

Water normal epsilon: e = 0.6 (smooths micro aliasing). Ripple detail: add two tiny sine-based slope perturbations fading with distance:

```
float dcam = length(cameraPosition - vWorldPosition);
float det = exp(-dcam*0.012); // fade far
float r1 = sin(p.x*1.7 + p.y*2.3 + uTime*1.8);
...
n.xz += vec2(...) * 0.06 * det;
```
Careful with naming p (vec2). Use wp.xz.

Sun specular: also add a broader "sun glitter" via noise-perturbed normal — the micro ripples handle it.

Foam: 
```
float foamNoise = fbm(p*0.55 + vec2(uTime*0.25, -uTime*0.18)); // animate
float crest = smoothstep(0.62, 0.95, h/uMaxA*0.5+0.5 + (foamNoise-0.5)*0.25);
```
h/uMaxA ∈ [-1,1]; h/uMaxA*0.5+0.5 ∈ [0,1]. threshold 0.62-0.95 → only near crests ✓.

shore:
```
float shore = smoothstep(24.0, 20.0, dIsl) * smoothstep(16.5, 19.5, dIsl);
```
Hmm shore band where island intersects ~16-22 varying with angle; band 17..23:
```
float shoreBand = smoothstep(23.0, 20.0, dIsl) * smoothstep(16.0, 18.5, dIsl);
float shoreFoam = shoreBand * smoothstep(0.35, 0.7, foamNoise);
```
Plus thin waterline foam: skip.

foamTotal = clamp(crest*0.55 + shoreFoam, 0, 1); col = mix(col, vec3(0.9,0.93,0.95), foamTotal*0.85);

Also SSS: brighten water on wave slopes facing sun: 
```
float sss = pow(max(dot(normalize(vWorldPosition - cameraPosition)... 
```
classic: `float sss = smoothstep(0.0, 1.0, h/uMaxA) * pow(max(dot(V, -sunDirHoriz?), ...))` Keep: 
```
vec3 sunHoriz = normalize(vec3(uSunDir.x, 0.0, uSunDir.z));
float sss = pow(max(dot(V, -sunHoriz), 0.0), 2.0) * smoothstep(0.3, 1.0, h/uMaxA) * 0.35;
col += uShallowColor * sss; // turquoise glow on crests toward sun
```
Nice touch.

**Ocean mesh & __ocean API:**

```ts
const oceanUniforms = { uTime: {value:0}, ... };
mat = new THREE.ShaderMaterial({uniforms: merge(...), ...})
```
Note UniformsUtils.merge deep-clones; then set material.uniforms.uTime etc. Keep reference `waterUniforms = mat.uniforms`.

Expose:
```ts
(window as any).__ocean = {
  heightAt: (x:number,z:number,t:number)=>heightAt(x,z,t),
  time: ()=>oceanTime
};
```
where oceanTime = current uniform value.

**Boat build details:**

Hull geometry from edited box:
```ts
function makeHull(): THREE.BufferGeometry {
  const g = new THREE.BoxGeometry(3.8, 0.95, 1.5, 12, 3, 6);
  const pos = g.attributes.position;
  const colors = new Float32Array(pos.count*3);
  for i:
    x,y,z
    u = x/1.9; v = (y+0.475)/0.95
    fU = pow(max(0.0, 1 - u*u), 0.42)  // at ends 0
    // avoid fully zero width causing degenerate... fine (points)
    fV = 0.35 + 0.65*pow(v, 0.7)
    z *= fU*fV... wait z scale should be fU (plan) * fV (section)
    z2 = z * fU * fV? At u=0, fU=1; bottom v=0 fV=0.35 → narrow keel ✓; ends fU→0 point ✓
    sheer lift: y2 = y + 0.5*pow(abs(u),2.6)*(1-v) — raises bottom at ends (and slightly top? (1-v)=0 at top so top edge also... top at v=1 no lift; but I want sheer line rising at bow too. Add liftTop = 0.25*pow(|u|,3)*v for top rise: y2 = y + 0.45*pow(|u|,2.6)*(1-v) + 0.22*pow(|u|,3.0)*v.
```
Hmm wait, if fU→0 at ends, the whole cross-section collapses to a point at each end — canoe-like pointed stern too. Real boats: transom at stern somewhat flat. Use asymmetric: for u<0 (stern): fU = pow(max(0,1-u*u),0.35) but clamp min 0.25 for u<0? Let me do: fU = u>=0 ? pow(1-u*u, 0.5) : max(0.3, pow(1-u*u, 0.35)). At stern ends width 30% of max — blunt ✓.

Vertex colors: v<0.45 → bottom red (0.55,0.12,0.10) linear-ish; else white (0.92,0.93,0.95); blend 0.4-0.55. Also deck interior... top face will be covered by deck mesh.

Actually also the hull top opening: BoxGeometry has a top face at v=1 — with deck mesh placed at y≈0.42 covering, fine. The hull's top face color white (gunwale) ✓.

computeVertexNormals after edit — but shared edges? Box has split normals per face; after welding-ish deformation, normals recomputed per-vertex from faces — BoxGeometry vertices are duplicated per face → normals will be faceted at seams. To smooth, use `mergeVertices` from BufferGeometryUtils addon! import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js'. Then computeVertexNormals gives smooth hull ✓. 

Deck: BoxGeometry(3.0, 0.07, 1.05) at y=0.38, wood color (0.55,0.4,0.26), roughness 0.8. Plus gunwale rim? skip.

Cabin: BoxGeometry(1.05, 0.55, 0.95) at (-0.55, 0.38+0.28, 0), white; add tiny cylinder windows? skip — add roof: BoxGeometry(1.15,0.06,1.05) light. Or make cabin with CylinderGeometry half-round top: CylinderGeometry(0.48,0.48,1.0, 16, 1, false, 0, π) rotated — rounded cabin looks cute. Use half-cylinder cabin: radius 0.48, axis along X: create CylinderGeometry(0.48,0.48,1.05,16,1,false,0,π) → half cylinder, rotate z by -90° so axis along X, then rotate to make flat side down... The half cylinder's flat rectangular face: thetaStart 0 length π gives half; orient flat side down via rotation. Let me not fuss: use full cylinder lying down (axis X) half-buried: CylinderGeometry(0.45,0.45,1.1,18) rotated z 90° → axis X; position y = deck + 0.1 so lower half hidden inside deck... but bottom half visible through? Deck is solid box; cabin cylinder center at deck level → bottom half inside hull ✓ looks like rounded cabin top. White color. Plus a small square hatch? skip.

Mast: CylinderGeometry(0.045, 0.06, 3.6, 10) at (0.55, 0.42+1.8, 0) → base at deck. Wood (0.6,0.45,0.3).
Boom: CylinderGeometry(0.035,0.035,1.9,8) rotated to X axis at ( -0.3?, 0.75, 0) along mast... boom from mast toward stern: center at (0.55-0.95, 0.85, 0) = (-0.4,0.85,0)? length 1.9 → spans 0.55..-1.35 ✓ along X: rotation.z = π/2.

Mainsail: curved triangle: tack at mast base-ish (0.55, 0.9), head at mast top (0.55, 3.9), clew at boom end (-1.3, 0.9). Build custom geometry: grid in (u,v) with billow in z... Sail plane roughly vertical containing X and Y axes; billow along Z. Parametrize: point = lerp along leech/head-clew line... Simple: triangle with vertices A=(0.55,0.95,0), B=(0.55,3.85,0), C=(-1.3,0.95,0). Barycentric-ish grid: rows from A→B... Let me param: for i in 0..N (along luff A→B: v = i/N), for j in 0..M*(1-v)... simpler: use "sail = f(u,v)": P(u,v) = A + (C-A)*u*(1-v) + (B-A)*v, billow z = billow * sin(π*u*?)... hmm billow should be max in middle: z = 0.28 * sin(π * min(u,1)) * sin(π * v*0.9)? Let me define s = u (along foot), t = v (up luff): P = A + (C-A)*s + (B-A)*t*(1 - s*0.85)?? This makes top edge shorten (triangle ✓): at s=1 (clew end), height = 0.15 → nearly point at C ✓; at s=0 full luff A→B ✓. z billow = 0.3 * sin(π*s*0.85) * (1-t) * sin(π*(0.15+0.85*t))? Eh — just: z = 0.26 * sin(π * s) * (1 - t*0.7) * ... plus curve in y (sail draft): also sag: y -= 0.08*sin(π s)*t? Keep moderate.

Build grid 10×10, indices, DoubleSide, off-white (0.95,0.93,0.88), maybe slight translucency? Opaque fine. computeVertexNormals.

Jib: triangle from mast top (0.55,3.8) to forestay point at bow (1.95,0.75) with luff along... tack at bow (1.9,0.6), head at mast top (0.55,3.7), clew near (0.9,0.8)? Jib geometry: A=(1.95,0.55,0) tack, B=(0.55,3.7,0) head, C=(0.75,0.7,0) clew. Same parametrization mirrored: P = A + (C-A)*s + (B-A)*t*(1-s*0.8), billow -z or +z? Jib billows to leeward — opposite side of main ideally: main billow +z, jib -z? Wind from... whatever looks good: main +0.26, jib -0.2? Both same side is fine too (typical when sail trimmed same side ✓ same side!). Keep both +z? Jib sheeted same side as main ✓ same sign.

Actually with both sails on +z side and boat heading... fine.

Also bowsprit? skip. Rudder: BoxGeometry(0.08,0.5,0.25)? at stern (-1.85, -0.1, 0) — mostly underwater; add small. Skip? Adds silhouette; include tiny.

Flag: small triangle at mast top, red (0.8,0.15,0.1), custom 3-vert geometry, DoubleSide. Animate? static ok — could wave via... skip animation (leaves are the required animation).

Group name 'boat'; position (12, 0.0, 14); heading: face tangent-ish... choose heading θ so boat looks natural in frame: boat forward local +X. World fwd=(cosθ,0,-sinθ). Pick θ = -2.2 rad? Let me pick boat angled toward island slightly: direction from boat to island = normalize(-12,-14) = (-0.65,-0.76) in xz... fwd should = (-0.65,0,-0.76)?? cosθ=-0.65, -sinθ=-0.76 → sinθ=0.76, θ≈2.28 rad. Boat pointing at island. Or more scenic diagonal: θ = 2.6 → fwd=(cos2.6,-sin2.6)=(-0.857,-0.515)... pointing left-ish. I'll use θ=2.35 (toward island-ish but angled). Hmm sails +z side: with θ=2.35, local +Z maps to (sinθ,0,cosθ)=(0.71,0,-0.70) → sails face +x,-z — camera at +x+z sees... partially. Meh, fine.

Actually wait: I want sun (from (-0.93,0.26,-0.25) direction, i.e., light travels toward +(0.93,-0.26,0.25)) to graze the sails. Sails normal ±Z local. If sails face roughly toward sun... local +Z world = (sinθ, 0, cosθ). For sail to face the sun (which is at -x, slightly -z): want local +Z ≈ (-0.93,0,-0.25) → sinθ=-0.93, cosθ=-0.25 → θ ≈ -1.83 rad (or 4.45). Then fwd = (cosθ, -sinθ)=(-0.25, 0.93) → pointing +z (away from island, toward camera-right...). Hmm conflicting. Compromise θ = -1.5: fwd=(0.07,0.997) pointing +z; sail normal (sin(-1.5),0,cos(-1.5)) = (-0.997,0,0.07) → faces -x = toward sun ✓ sunlit sail visible from camera? Camera at (35,12,35) sees boat's... camera looks from +x+z; boat sail faces -x: camera sees sail at grazing/side angle. Sunlit sail seen edge-on-ish. 

Alternatively θ = π*0.75 ≈ 2.36: sail normal (0.707,0,-0.707) faces +x-z... sun at -x,-z: dot with sunDir(-0.93,-0.25): 0.707*-0.93 + (-0.707)(-0.25) = -0.658+0.177 <0 → shaded sail. 

Honestly, sails will catch hemisphere+sky light fine; don't over-optimize. Choose θ = 2.36 (diagonal in frame, sails facing away-left...). Let me instead pick θ ≈ -0.5: fwd=(0.878,0,0.479) → pointing +x+z = toward camera! Boat heading at camera — dynamic. Sail normal (sin(-0.5),0,cos(-0.5)) = (-0.479,0,0.878) → faces -x+z... camera side-ish (+z) ✓ camera sees sail face partially, sun from -x,-z → sail lit at angle (dot sunDir... sail normal·(-sunDir)= light coming from sun: illumination ∝ max(0, dot(n, sunDir)) = (-0.479)(-0.93)+(0.878)(-0.25)=0.445-0.22=0.225 → mild light ✓ visible face. OK: θ=-0.5. Hmm boat pointing toward camera corner... At (12,14) pointing (0.88,0.48) → heading toward (20,20)-ish — toward camera position direction. Feels like arriving. Fine, scenic.

Hmm, actually let me reconsider: pointing slightly across frame looks better: θ = -1.1: fwd=(0.45,0.89), sail n=(sin,-1.1)=-0.891, cos=0.454 → faces mostly -x with +z: sunlit dot = (-0.891)(-0.93)+(0.454)(-0.25)=0.829-0.114=0.72 → nicely lit sail, camera sees it at angle ✓. Boat heading +x+z diagonally across view. 

θ = -1.1. Good.

Boat offset: hull box height 0.95, center y=0 → bottom -0.475; waterline: want ~60% submerged: position y offset = heightAt + 0.1? Hull center at waterline+0.1 → submerge 0.375+... Let me set offset = 0.28: hull bottom at h+0.28-0.475 = h-0.195 (draft ~0.2+sheer) — shallow draft canoe-ish ✓. Deck at +0.28+0.38=0.66 above local water ✓ looks right for 4-unit boat.

**Sway/animation loop:**

```ts
const clock = new THREE.Clock();
let oceanTime = 0;
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  oceanTime += dt;  // hmm or elapsed; use accumulated so time() == uniform
  waterUniforms.uTime.value = oceanTime;
  skyUniforms.uTime.value = oceanTime;
  boatUpdate(oceanTime);
  leavesUpdate(oceanTime);
  controls?.update();
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
});
```

**Leaves instanced data:**

```ts
interface LeafInst { pos: Vector3; yaw: number; pitch: number; scale: number; phase: number; }
```
Per frame:
```ts
const q = new THREE.Quaternion(); const e = new THREE.Euler(); const m = new THREE.Matrix4(); const s = new THREE.Vector3();
for each instance i:
  const sway = 0.06*Math.sin(t*1.4 + ph) + 0.025*Math.sin(t*3.1+ph*2.3);
  const sway2 = 0.05*Math.sin(t*1.1 + ph*1.7) + ...
  e.set(sway2, sway*0.6, sway, 'ZYX')? order... apply sway in leaf local frame: q = baseQuat * swayQuat.
  baseQuat from yaw (Y) then pitch (Z): q.setFromEuler(new Euler(0, yaw, pitch, 'YZX'))? Euler order 'YZX' applies Y then Z then X? Three Euler order 'YZX' means rotation matrix R = Ry * Rz * Rx. Vector transformed v' = Ry Rz Rx v → first X, then Z, then Y. For leaf: want first pitch about Z (local), then yaw about world Y: R = Ry * Rz ✓ order 'YZX' with x=0 gives Ry*Rz ✓.
  swayQuat from small euler (swayX about X, swayZ about Z): order 'XYZ' whatever, small angles.
  qTotal = baseQuat.multiply(swayQuat) — careful not to mutate base each frame; recompute base each frame from stored yaw/pitch (cheap).
  m.compose(pos, qTotal, scaleVec); mesh.setMatrixAt(i, m);
mesh.instanceMatrix.needsUpdate = true;
```

**Coconuts:** InstancedMesh sphere(0.09, 8, 6) brown, 3 per palm near crown, static. Include.

**Trunk geometry function:**

```ts
function trunkGeometry(base: Vector3, leanDir: Vector2, height: number, seed: number): BufferGeometry
```
Points: start (base), curve: p(i) = base + up*(height*i/n) + leanDir * (lean * (i/n)^1.7), lean ~1.2. Use CatmullRomCurve3 through sampled points with slight S-curve: lean direction may rotate slightly along height (palm spiral). Add small sinusoidal wobble.

Frenet frames: curve.computeFrenetFrames(segments, false). Build rings radius r(s)= (0.16 - 0.05*s) * (1+0.08*sin(s*40))? Ring bumps: r *= 1 + 0.05*Math.sin(s*Math.PI*2*8)?? That's 8 bumps — too many; palm ring spacing ~0.25 → over height 4.5: 18 bumps: sin(s * 18*2π)? freq 18 cycles. Subtle 0.04.

Cap top (crown base) — leaves hide it. Bottom inside ground. No caps needed (open ends hidden). 

UV not needed.

**Island receive shadows ✓, palm trunks castShadow ✓, leaves cast ✓, boat cast ✓.**

Also renderer.shadowMap.autoUpdate default true ✓ (sun static but leaves move — need updates every frame anyway).

**Performance:** draw calls: water 1, sky 1, island 1, trunks 6, leaves 1, coconuts 1, boat ~10 → ~21 ✓. Verts: water 66k, island 13k → fine.

**Now, potential pitfalls:**

1. `UniformsUtils.merge` with Color/Vector uniforms — clones ✓. But merge also processes ` fog: true` — set in ShaderMaterial params separately ✓.

2. `#include <fog_fragment>` — requires `USE_FOG` and `FOG_EXP2`? scene.fog = Fog (linear) → defines USE_FOG, FOG_EXP2 not defined unless FogExp2. Chunk: linear fog uses vFogDepth, fogColor, fogNear, fogFar uniforms — provided by UniformsLib.fog merged ✓ and renderer sets fogNear/Far per render if material.fog ✓ (WebGLMaterials refreshes fog uniforms when material.fog true).

3. ACES + colorspace includes in custom shaders ✓.

4. Sky dome radius 600, camera far 1500 ✓. Fog far 240 < dome ✓ but dome ignores fog ✓. Ocean far edge at ~283 from camera... wait ocean 400×400 centered origin; camera at (35,12,35): far corner at (-200,-200): distance ≈ sqrt(235²+235²)≈332. Fog far 240 → fully fogged before edge ✓ hides the edge. But horizon: ocean edge at 200-283 distance appears at horizon line slightly below eye level... With fog fully applied by 240, ocean blends to fog color; sky above horizon = dome ✓. The ocean edge silhouette vs sky: fogged ocean = fog color; sky near horizon = horizon color ≈ fog color ✓ seamless.

Set fog: color warm haze (0.72, 0.78, 0.85) linear? Near 60, far 230.

Hmm — with sun elevation 15°, the horizon glow near sun should be warmer; fog uniform color single. Pick slightly warm haze (0.78, 0.79, 0.82)... fine.

5. Water fragment fbm noise cost — 4 octaves × value noise (4 hash each) — used for foam only; cheap enough.

6. `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`.

7. Resize handler ✓.

8. Shadow camera bounds: sun pos = target + sunDir*130, target=(6,0,6). Ortho ±50, near 40, far 260. Hmm sunDir y=0.26 → sun height above target = 130*0.26=34 — low; shadow camera near must be < 34-ish... near 40 > 34 → island clipped! Set sun distance 220: height 57; near 60, far 400. Or direction elevation 0.26: pos = target + dir*220 → (6-204, 57, 6-55)... ortho box ±55 along light plane — island diag ~50 + boat shadow... boat at 18.4 from origin, within target±55 ✓. Set near 80, far 400. Bias/normalBias to fight acne at grazing angle: normalBias 1.0? That's big; terrain slopes... try bias -0.0005, normalBias 0.5. Can't preview; choose moderate: normalBias 0.6, bias -0.0002. PCFSoft.

Actually with such a low sun, shadow acne risk high on water? Water doesn't receive. Island gentle slopes at 15° sun elevation — acne possible; normalBias 0.8 helps. Also shadow map 2048 over ±55 → 18 texels/unit... fine quality.

Hmm, also: palm shadows at 15° elevation stretch ~4× height — palm 4.5 tall → shadow 17 units long — cool ✓ within box? Palm at r~15 from target could cast beyond ±55? Shadow camera box in light space ±55 covers scene ±55 ✓.

9. Sky dome & tone mapping: include tonemapping_fragment + colorspace_fragment; sun disc bright (push >1 for bloom-less glow: values like 8) → ACES rolls off ✓ nice.

10. `__sun` = DirectionalLight ✓.

11. Ensure `__leaves` is the InstancedMesh; `__island` = island Mesh (or group with palms? "Expose the island (Mesh or Group)" — I'll expose a Group containing island mesh + palms + coconuts? Leaves separately exposed. Group fine. Actually simpler: expose island mesh... The spec: "Expose the island (Mesh or Group) as __island; it receives shadows." I'll make a Group `islandGroup` containing terrain mesh, trunks, coconuts (leaves instanced mesh also added to scene but could be in group — fine either way; keep leaves in group, expose separately). receiveShadow on terrain ✓ (group flag doesn't propagate... receiveShadow is per-mesh; set on terrain mesh).

12. TS strict: type everything, no implicit any. `(window as any)` fine.

13. `THREE.UniformsLib['fog']` type: `{ [k:string]: IUniform }` — merge returns object; accessing `.uTime` on merged... typed as `{ [uniform: string]: THREE.IUniform }` → `.uTime.value` is `any`? IUniform has `value: any` ✓ strict ok.

14. mergeVertices import — used for hull. BufferGeometryUtils in addons ✓.

15. OrbitControls import ✓.

16. Check: "ocean grid at or below 256x256 segments" — PlaneGeometry(400,400,255,255)? "at or below" — 256 segments exactly is allowed ("at or below 256"). Use 256? 257² verts fine. Hmm safer: 254? I'll use 256 exactly — "at or below" includes 256. Eh, use 255 to be extra safe? That's weird-looking. Use 256.

17. Waves: ensure crest-to-trough 0.5-2: amps sum = let me fix values:

```
W1: L=34, a=0.40, dir angle 15°
W2: L=21, a=0.26, dir 160°? directions varied
W3: L=12.5, a=0.15
W4: L=7, a=0.08
W5: L=4.2, a=0.04
sum=0.93 → max crest-trough 1.86 ✓ typical ~1.2 ✓
```
Directions (unit): 
- W1: (cos20°, sin20°) = (0.94, 0.34)
- W2: (cos110°... let me pick (−0.42, 0.91) (75°... ) whatever, choose distinct: 
  d1=(0.966,0.259) (15°), d2=(-0.707,0.707) (135°), d3=(0.259,-0.966) (-75°), d4=(0.966,-0.259) (-15°), d5=(0.574,0.819) (55°).
Speeds ω=√(9.81k): k1=0.1848→ω=1.347; k2=0.2992→ω=1.714; k3=0.5027→ω=2.221; k4=0.8976→ω=2.967; k5=1.496→ω=3.831.

Steepness q: keep total horizontal displacement modest: q_i * a_i * k_i small: q=[0.7,0.7,0.8,0.8,0.7] → displacement Q/k... The Gerstner x-shift = q*a*cos — max q*a = 0.28 etc. fine.

18. heightAt must ignore horizontal shift ✓ pure height sum.

19. Boat sampling arm: bow/stern ±1.7 along fwd, sides ±0.8.

20. Boat drift: base (12,14); drift = 1.1*sin(t*0.05+1) etc. slow lissajous: x = 12 + 1.0*sin(t*0.043), z = 14 + 1.0*cos(t*0.051)? Keep within 25 ✓. Also heading slight variation ±0.05.

21. Also boat y smoothing: direct from heightAt (smooth already) ✓. Add tiny secondary bob? heightAt already good.

22. Island: make sure island doesn't intersect boat: bay carve ✓. Also check palm positions on land (islandHeight > 1.5) — compute placement by trying angles; I'll handpick angles/radii and assert in code (choose known-good after computing mentally... can't preview — do a runtime search: scan candidate spots, pick 6 with spacing ≥4 and height in [1.5, 6], deterministic seeded. Safer than handpicking.)

Implement `findPalmSpots()`: iterate grid over disk r<20 step 1, compute h, collect candidates h∈[1.6,5.5], slope moderate; greedily pick 6 spaced ≥4.5 apart, deterministic order. Fallback: if fewer than 5, relax to h>1.0. Fine.

23. Leaves count: 6 palms × 8 = 48 ≥30 ✓.

24. Palm trunk top = curve end; crown position = end point.

25. Sky: also add subtle horizon haze band in dome: mix toward fog color when dir.y < 0.08.

26. Check `colorspace_fragment` chunk name: in newer three (r154+) it's `colorspace_fragment` (previously `encodings_fragment`). Use `#include <colorspace_fragment>` — current three uses that ✓. To be robust across versions... I'll target modern three (assume r160+). Use `colorspace_fragment`.

27. `#include <tonemapping_fragment>` ✓.

28. For InstancedMesh colors: `mesh.setColorAt(i, color)` then `mesh.instanceColor!.needsUpdate = true`.

29. Leaf geometry: build via code:

```ts
function leafGeometry(): BufferGeometry {
  const SEG = 10; const positions:number[]=[]; const indices:number[]=[];
  // 3 verts per ring: left edge, spine, right edge
  for (let i=0;i<=SEG;i++){
    const s=i/SEG;
    const x = s*2.6; // length along +X
    const w = 0.30 * Math.sin(Math.PI*Math.min(1, s*1.12))**0.9 * (1-0.25*s);
    const droop = -1.15*s*s + 0.18*s; // lift near base
    // spine raised for fold
    positions.push(x, droop, -w); // left edge (z=-w)
    positions.push(x, droop+0.045, 0); // spine
    positions.push(x, droop, w);  // right edge
  }
  for (i<SEG){ a=i*3; b=(i+1)*3;
    indices.push(a,b,a+1, a+1,b,b+1);
    indices.push(a+1,b+1,a+2, a+2,b+1,b+2);
  }
  geometry setPosition + setIndex + computeVertexNormals
}
```
Tip s=1: w = 0.30*sin(π*1)^0.9 = 0 ✓ point.

30. Leaf orientation: base at origin extending +X, droop in -Y ✓. Pitch rotation raises tip: rotate about Z positive → X→Y ✓. So elevation pitch ∈ [0.15, 0.9] rad for lower fronds droop... palms: leaves arch outward-down. Base pitch ~ +0.25 (slightly up) then droop built into geometry ✓. Vary per instance 0.05..0.6.

31. Instance scale: leaf length 2.6 × scale 0.9-1.25 → 2.3-3.2 ✓ nice.

32. Trunk lean: ensure crown roughly over sand/grass.

33. Water uniforms: uSunDir (normalized), uSunColor (vec3 linear warm × intensity?), colors, uMaxA. Also uFoamColor? inline.

34. Sky uniforms: uSunDir, uTime, colors (zenith, horizon, sunTint), fogColor for haze band.

35. Sun light color: (1.0, 0.72, 0.5)*3.2? At elevation 15°, warm. Intensity: with ACES exposure 1.1, dir 3.0 good.

Hemisphere: sky (0.55,0.7,0.95)×0.8, ground (0.25,0.3,0.25)... HemisphereLight(skyColor, groundColor, intensity) — colors converted? setHex converts; I'll pass Color with setRGB linear... HemisphereLight color via `new THREE.Color().setRGB(...)` ✓.

Also faint ambient? Hemi suffices.

36. Fog affects boat/island/palms (MeshStandardMaterial fog:true default ✓) — at 50-70 distance slight fog — fine, atmospheric.

37. One more consideration: water plane 400×400 with 256 segments — vertex spacing 1.56; waves L=4.2 min → aliasing in displacement (vertical) possible sparkle. With per-fragment normals from analytic function, no normal aliasing, but geometric vertex displacement of the shortest wave (a=0.04) negligible ✓. Fine.

38. The water fragment computes waveHeight 3× (center+dx+dz) each with 5 sins = 15 sin + ripples — OK.

39. gl_FragColor with three's fog chunk requires `gl_FragColor` — declare `vec4` ... we assign gl_FragColor directly; in GLSL1 ✓.

40. Camera aspect on resize ✓.

41. `__ready` after first frame ✓.

42. Strict TS: careful with possibly-null getContext etc. All good.

43. OrbitControls: enableDamping, dampingFactor 0.05, target (0,2,0), maxPolarAngle < horizon-ish, minDistance 10 maxDistance 200, enablePan false? Keep default pan... fine. controls.update() per frame ✓.

Now — boat hull with mergeVertices: BoxGeometry non-indexed? BoxGeometry is indexed; mergeVertices(geo, 1e-4) merges duplicate verts then computeVertexNormals smooths across what was faceted. But merging across the whole box smooths edges too (box edges become smooth-shaded — with hard silhouette it might look soft but organic — boats are rounded anyway ✓). Actually merging ALL box vertices into a smooth blob then deforming... deform in local coords: order: deform first, then merge, then normals. Deformation is per-vertex function of position — duplicates get identical results ✓ merge after deform fine.

Edge case: hull ends collapse to points (fU=0 bow) — degenerate tris fine.

Wait, one issue: BoxGeometry(3.8, 0.95, 1.5, 12, 3, 6) — z segments 6 across width: z ∈ [-0.75, 0.75] ✓. y segments 3: v values 0, 1/3, 2/3, 1 ✓.

Sheer lift formula: y2 = y + (0.5*|u|^2.6)*(1-v) + (0.3*|u|^3)*v. At bow u=1: bottom rises 0.5, top rises 0.3 ✓.

Also bow point sharpness: fU_bow = pow(max(1-u²,0), 0.55) → at u=0.9: (0.19)^0.55=0.39 — hmm too blunt? At u=0.97: (0.059)^0.55 = 0.20. It's a smooth rounding, fine — canoe-ish. Stern: fU = max(0.32, pow(1-u², 0.4)) → at u=-1: 0.32 transom ✓.

Wait stern u=-1 → fU = max(0.32, 0)=0.32 — but the box end cap vertices all get same scale → flat transom plate ✓ nice.

Also deck: should span inside hull width at that x: hull width at deck level (v≈0.9): z extent = 0.75 * fU * fV(0.9)... at x=±1.5 (u=0.79): fU=0.37 → half-width 0.28 — deck (width 1.05 half 0.525) would stick out! Deck must follow hull taper: make deck narrower (0.8) and shorter (2.6) so at u=0.68 fU=0.5*... u=1.3/1.9=0.68: fU=pow(1-0.47,0.5)=0.73, half-width at v: fV((0.38+0.475)/0.95=0.9)=0.35+0.65*0.93=0.95 → 0.75*0.73*0.95=0.52 ≥ 0.4 ✓ ok deck half-width 0.4, length 2.6 (u max 0.68) ✓ fits. Cabin at x=-0.55 within ✓.

Hmm hull color split: v<0.42 red else white with smooth blend 0.38-0.5.

44. Also add subtle boat wake? skip.

45. `__boat` group; boat meshes castShadow ✓ (traverse set). Sail receiveShadow maybe true for self-shadowing... keep cast only.

46. Island terrain: also needs `receiveShadow`; trunks cast; leaves cast.

47. Sun target added to scene ✓.

48. Tone mapping exposure: 1.1.

Let me also think about whether water color looks decent: deep (0.02,0.09,0.14)? With ACES that's quite dark navy-teal. Tropical: deep (0.01,0.08,0.12), shallow (0.08,0.42,0.42)... plus fresnel sky mix dominates at grazing → nice. Sky reflection mix f up to ~1 at grazing → horizon water ≈ sky ✓.

Sun color for specular: (1.0,0.75,0.5)*? spec strength ~ pow(dot,400)*sunColor*3.

Also glitter: micro-ripple normal perturbation: 
```
vec2 rp = wp.xz;
float rip1 = sin(rp.x*2.1 + rp.y*1.3 + uTime*2.2);
float rip2 = sin(rp.x*0.9 - rp.y*2.6 - uTime*1.7);
float ripAmp = 0.045 * exp(-dcam*0.015);
n.x += (rip1*0.6+rip2*0.4) * ripAmp; n.z += (rip1*0.4-rip2*0.6)*ripAmp; renormalize
```

49. Sky sun disc: 
```
float cosT = dot(dir, uSunDir);
float disc = smoothstep(0.9994, 0.9997, cosT); // angular radius ~1.4-2°... cos(2°)=0.99939
col += uSunTint * disc * 20;
float glow = pow(max(cosT,0.0), 18.0)*0.35 + pow(max(cosT,0.0), 200.0)*0.6;
col += uSunTint * glow;
```
Sun tint warm (1.0, 0.65, 0.4).

50. Clouds in sky: 
```
float cl = 0.0;
if (dir.y > 0.015) {
  vec2 cuv = dir.xz / (dir.y + 0.12) * 0.9;
  cuv += uTime * 0.008 * vec2(1.0, 0.3);
  float f = fbm(cuv);
  cl = smoothstep(0.52, 0.72, f) * smoothstep(0.015, 0.12, dir.y);
  // sun-lit cloud tint
  vec3 cc = mix(vec3(0.9,0.9,0.92), vec3(1.0,0.85,0.7), pow(max(cosT,0.0),3.0));
  col = mix(col, cc, cl*0.55);
}
```
fbm 4 octaves of value noise with hash — standard GLSL.

Also faint clouds on water? no.

51. Check that sky dome with BackSide + fog:false + tonemapping includes renders behind ocean ✓ depthWrite false, and drawn first (renderOrder=-1)... With depthWrite false and drawn first, everything draws over it ✓. But dome radius 600 vs ocean 283 max — dome beyond ✓.

52. scene.background not needed (dome covers). But set renderer clearColor to horizon color just in case.

53. `heightAt` exported matches shader: shader uses `dot(d, p)` with p = wp.xz world — undisplaced ✓. JS same ✓. But boat y uses heightAt at boat x,z — while rendered water at boat's x,z is Gerstner-displaced horizontally... The visible surface height near boat ≈ h at param p where displaced X ≈ x. First-order Gerstner: rendered height at world X = h(p) where X = p + Σq a d cos(f)... slight offset — imperceptible (q a ≤ 0.3). Fine per spec ("ignore the small horizontal shift").

54. Make sure waves' GLSL numbers formatted with enough precision (6 decimals).

55. TypeScript: no unused vars (strict noUnusedLocals? tsc --strict doesn't include noUnusedLocals — strict is separate flags; --strict doesn't enable noUnusedLocals/noUnusedParameters. Safe anyway.)

56. Everything in one file, top-level code, no exports needed.

Let me now also design island color function carefully with helper smoothstep and mix in TS.

Also: island vertex noise detail — add small-scale noise to height for texture: h += 0.25*fbm(x*0.6, z*0.6, 2)*(landmask). And ensure palms sit on terrain: palm base y = islandHeight(x,z) exactly (same function) ✓.

Beach width: sand up to h~1.3; grass above. Peak 9-11.

Let me write islandHeight:

```ts
function islandHeight(x: number, z: number): number {
  const r = Math.sqrt(x*x + z*z);
  const a = Math.atan2(z, x);
  // radial wobble, periodic via cos/sin inputs
  const wob = fbm2(Math.cos(a)*1.3 + 5.7, Math.sin(a)*1.3 + 9.1, 2); // 0..1
  let R = 18.5 + 5.0*(wob - 0.5); // 16..21
  // bay at boat bearing (atan2(14,12) ≈ 0.862)
  let da = a - 0.862; while(da>PI)da-=2PI; while(da<-PI)da+=2PI;
  const bay = Math.exp(-(da*da)/(2*0.5*0.5));
  R *= 1 - 0.42*bay; // 9.4..12.2 in bay
  const t = r / R;
  let h: number;
  if (t < 1) {
    const dome = Math.pow(1 - t*t, 1.4);
    h = 9.2 * dome;
    h += (fbm2(x*0.08+11.3, z*0.08+4.7, 3) - 0.5) * 3.4 * dome; // interior lumps
    h += (fbm2(x*0.33+2.9, z*0.33+8.8, 2) - 0.5) * 0.7 * (1-t*t); // surface detail
  } else {
    const u = Math.min(1, (t-1)/0.9);
    h = -1.5 * u*u ... 
    h = -7.0 * smoothstep(0, 1, u) - 0.8*smoothstep(0,0.25,u)?? 
  }
}
```

Underwater: want continuous slope at t=1 (derivative): inside derivative at t=1: d/dt[9.2(1-t²)^1.4] = 9.2*1.4*(1-t²)^0.4*(-2t) → 0 at t=1 (since (1-t²)^0.4→0). So inside approaches flat — then outside should drop gently: h = -8 * smoothstep(1.0, 1.8, t)? At t slightly >1: smoothstep(0, ...) derivative 0 → smooth junction ✓. Max underwater depth -8 at t≥1.8 → r ≥ ~27. Geometry out to r=32 (t~1.6-2) → depth ~-7. ✓ 

But wait — with dome term →0 at t=1 and noise masked, inside h→0 smoothly ✓.

Peak height: center t≈0: dome=1, lumps ±1.7 → 7.5..10.9 ✓.

Coastline R 16..21 (bay ~10-12): island across 32..42 ✓.

Palm search region: h ∈ [1.6, 6.5], r < R*0.8. Slope check: sample neighbors, gradient < 0.8.

Now boat at (12,14), r=18.44, bay direction ✓ water there (R≈10-12) ✓ good clearance ~6.

Also check: do any wave crests near shore visually clip island? Waterline intersection is handled naturally by geometry interpenetration ✓.

**Leaves placement details:** crown center = trunk top T. For palm i with n=8 fronds: yaw_j = j*(2π/8) + seedOffset_i; pitch_j = 0.55 - j variation... upper fronds more vertical: pitch base 0.35 + 0.25*sin(seed + j*2.4) ∈ [0.1,0.6]; scale 0.85+0.3*frand.

Also dead/brown fronds hanging? skip.

**Coconuts:** 3 per palm at T + small offsets, radius 0.11, color (0.35,0.22,0.12). InstancedMesh count = palms*3.

**Water color near shore:** shallow mask uses dIsl vs R... R varies 10-21; use smoothstep(26, 19, dIsl) * smoothstep(12, 16, dIsl)?? Hmm — want turquoise shallow water ring around island, i.e., where water is shallow = near island edge but outside. Since island edge varies 10-21 by angle, approximate: shallow = smoothstep(30, 22, dIsl) (inside 22 → shallow-ish toward island) combined with... but bay water at r 12-18 from boat... would be shallow-colored even though deep water in bay. Acceptable stylization? Bay is ~R=11; boat at 18.4; water between 12..18 near bay would look shallow — actually bay water CAN look shallow-ish, plausible. But better: incorporate angular bay knowledge into shader: replicate R(a) function in GLSL! I have the island height function in JS; replicate coastline radius in GLSL with same noise? That requires noise in GLSL matching JS value noise — doable: implement same hash/noise in GLSL... JS hash vs GLSL hash match is finicky (sin-based hashes differ in precision). Simpler: pass nothing; use smooth radial approx: shallow factor = smoothstep(24, 18, dIsl) * 0.9 + bay-aware... 

Alternative: compute in JS per-vertex? No — water is uniform grid... Actually simplest robust: make the shallow color depend on an analytic "island influence" that I ALSO use for foam ring — and accept radial approximation. Bay is at angle 0.862 rad; in GLSL add same bay factor (no noise needed for bay — it's analytic!). Only the wob noise differs; make wob small amplitude (±2.5) so radial approx within ~3 units ✓. So:

GLSL: 
```
float coastRadius(float ang){ // approximate, no fine noise
  float R = 18.5 + 1.5*sin(ang*3.0+1.7) + 1.0*sin(ang*5.0-0.6); // small wobble approximating noise
  float da = ang - 0.862; wrap; float bay = exp(-da*da/0.5);
  return R * (1.0 - 0.42*bay);
}
float depth01 = smoothstep(coast+6.0, coast, dIsl); // 1 near shore... 
```
Hmm let me define: `float shore = smoothstep(0.0, 10.0, dIsl - coastAng);` → 0 at coast, 1 at 10 units out. shallow = 1-shore. Use JS wobble approx matching-ish: I'll make the JS island wobble use explicit sines too instead of noise! i.e., R(a) = 18.5 + 1.6*sin(3a+1.7) + 1.1*sin(5a-0.6) — deterministic, easy to mirror in GLSL exactly (same constants) ✓✓. Then shallow color & foam ring align with actual coastline. 

So JS: R(a) = (18.5 + 1.6 sin(3a+1.7) + 1.1 sin(5a-0.6)) * (1 - 0.42*bay(a)). GLSL identical ✓. Island radius range: base 18.5±2.7 → 15.8..21.2; bay → ~9.2..12.3 ✓.

Then shallow = smoothstep(coast, coast+9, d) inverted... define in fragment:
```
float ang = atan(p.y, p.x);
float coast = coastRadius(ang);
float land = smoothstep(coast + 7.0, coast - 1.0, d); // 1 when near/inside shore
vec3 waterCol = mix(deep, shallowC, land * 0.85);
```
And foam ring: `shoreFoam = smoothstep(coast+2.2, coast+0.3, d) * smoothstep(coast-1.5, coast-0.2, d) * noiseBreakup` — a band hugging coastline ✓. Also crest foam elsewhere.

This will look great: turquoise ring + white foam line around island.

Also note atan(p.y,p.x) with p=wp.xz (vec2: x, z) — ang = atan(z, x) ✓ matches JS atan2(z,x) ✓.

Bay angle: atan2(14,12)=0.8622 rad ✓ use 0.8622.

**Now sky/fog colors:**

- zenith: (0.10, 0.28, 0.62)? linear. After ACES... let me think in output terms: I want a rich blue. Linear (0.12, 0.30, 0.68) → ACES → deep blue ✓.
- horizon: (0.65, 0.74, 0.85) slightly warm: (0.72, 0.75, 0.82). Fog color = horizon-ish (0.68,0.73,0.82).
- sunTint: (1.0, 0.62, 0.38) warm orange.
- sun light color: (1.0, 0.7, 0.48), intensity 3.2.
- hemi: sky (0.45, 0.62, 0.88) ×0.7, ground (0.3,0.26,0.2)×? HemisphereLight intensity 0.75.

Water: deep (0.012, 0.075, 0.13), shallow (0.06, 0.38, 0.42), foam (0.85,0.9,0.92).

Exposure 1.1.

**Code writing — let me draft the full file mentally then write.**

Also remember: ocean plane receiveShadow — ShaderMaterial won't show; skip.

One more requirement check: "Expose the same wave function to JavaScript ... heightAt returns the vertical displacement your shader applies at the undisplaced position (x, z) at wave time t" ✓. "time() returns the wave time in seconds that the shader uses right now" ✓.

Boat "floating at about (12,0,14)" ✓ drift ±1.

Camera exactly (35,12,35) lookAt (0,2,0) ✓.

Shadow map ≤2048 ✓ 2048.

Ocean ≤256×256 segments ✓ 256.

Let me now write the leaf sway update and make sure instanceMatrix updates every frame ✓.

Also `__leaves` — InstancedMesh ✓.

Edge: InstancedMesh needs `instanceMatrix.setUsage(THREE.DynamicDrawUsage)` ✓.

Let me write value noise JS:

```ts
function hash2(x: number, y: number): number {
  let h = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return h - Math.floor(h);
}
function vnoise(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf*xf*(3-2*xf), v = yf*yf*(3-2*yf);
  const a = hash2(xi, yi), b = hash2(xi+1, yi), c = hash2(xi, yi+1), d = hash2(xi+1, yi+1);
  return a + (b-a)*u + (c-a)*v + (a-b-c+d)*u*v;
}
function fbm2(x:number,y:number,oct:number): number {
  let amp=0.5, f=1, s=0, norm=0;
  for(...){ s += amp*vnoise(x*f, y*f); norm+=amp; amp*=0.5; f*=2.03; }
  return s/norm;
}
```

Island uses fbm2 ✓ (interior lumps ±1.7 via (fbm-0.5)*3.4).

Wait, I earlier wrote coast with explicit sines — good, and interior lumps with fbm — fine.

Palm spots search:

```ts
interface PalmSpot { x:number; z:number; y:number; }
function findPalmSpots(): PalmSpot[] {
  const spots: PalmSpot[] = [];
  for (let gx=-20; gx<=20; gx+=2) for (let gz=-20; gz<=20; gz+=2) {
    const x=gx+ (hash...)*?, deterministic: x=gx+0.7, z=gz-0.4? just grid.
    const y = islandHeight(x,z);
    if (y>1.8 && y<6.5) {
      // slope
      const s = Math.hypot(islandHeight(x+1,z)-islandHeight(x-1,z), islandHeight(x,z+1)-islandHeight(x,z-1))/2;
      if (s < 0.55) spots.push({x,z,y});
    }
  }
  // sort deterministic (already scan order), pick spaced
  const chosen: PalmSpot[] = [];
  for (const s of spots) {
    if (chosen.every(c => (c.x-s.x)**2 + (c.z-s.z)**2 > 4.5**2)) chosen.push(s);
    if (chosen.length >= 6) break;
  }
  return chosen;
}
```

Scan order starts (-20,-20) corner... chosen will cluster in one region maybe. Better: shuffle deterministically? Sort by... let me collect candidates then pick greedily with spacing but iterate in a space-filling order? Simple: pick candidate that is farthest from already chosen (farthest-point sampling): start with highest y? Deterministic: start with candidate nearest angle π (west side), then iteratively farthest. Let me do: first = spot with max (y)?? any deterministic. I'll do farthest-point: start from spot maximizing distance to origin... whatever, then farthest from chosen set. 6 chosen spread out ✓.

**Trunk build:**

```ts
function buildTrunk(spot, seed): { geometry, top: Vector3 } {
  const h = 3.6 + 2.0*rand(seed);
  const leanA = rand(seed+1)*Math.PI*2;
  const leanAmt = 0.9 + 0.9*rand(seed+2);
  const pts: Vector3[] = [];
  const N = 5;
  for (let i=0;i<=N;i++){
    const s=i/N;
    const bend = Math.pow(s, 1.8)*leanAmt;
    // slight spiral
    const la = leanA + s*0.6;
    pts.push(new THREE.Vector3(
      spot.x + Math.cos(la)*bend,
      spot.y - 0.3 + h*s,
      spot.z + Math.sin(la)*bend));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const tubularSegments=16, radialSegments=8;
  const frames = curve.computeFrenetFrames(tubularSegments, false);
  positions, normals via rings, indices...
}
```

Ring construction: for i in 0..T: s=i/T; P=curve.getPoint(s)... use frames.normals[i], binormals[i]; ring vert j: angle=2πj/R; radius r(s)= (0.17*(1-s)+0.10*s) * (1+0.05*Math.sin(s*Math.PI*2*9)+0.03*Math.sin(s*23+seed)); pos = P + N*cos*r + B*sin*r... wait ring in plane perpendicular to tangent: pos = P + normal*cos(angle)*r + binormal*sin(angle)*r. Indices grid. Normals: computeVertexNormals (or radial direction — just compute). UVs not needed.

top = curve.getPoint(1).

Also trunk top should have a slight swell (palms have a bulb): r near s>0.9 multiply 1.15.

**Island mesh:** radial grid:

```ts
const RINGS=72, SEGS=150, RMAX=34;
positions: center vertex + rings
```
Simpler: build as grid (RINGS+1)×(SEGS+1) with r from 0..RMAX, at r=0 duplicate verts (degenerate fan) — acceptable. indices standard grid. y = islandHeight(x,z). computeVertexNormals. Colors pass 2 after normals.

r distribution: r = RMAX * Math.pow(i/RINGS, 1.25) — denser near center? pow>1 → sparse near center... I want dense near coast (16-21): RMAX*(i/RINGS)^1.0 uniform gives 0.47 spacing ✓ fine, or mild. Use pow 1.0.

**Colors per vertex:**

```ts
const n1 = fbm2(x*0.5+31, z*0.5+13, 3);
const n2 = fbm2(x*0.12+7, z*0.12+19, 2);
let col = new Color();
const sandDry=(0.78,0.70,0.52), sandWet=(0.52,0.45,0.34);
sand = mix(sandWet, sandDry, smoothstep(0.05, 1.1, y + (n1-0.5)*0.5));
grassA=(0.16,0.34,0.10), grassB=(0.30,0.45,0.16);
grass = mix(grassA, grassB, n2);
grassMask = smoothstep(1.15, 2.3, y + (n1-0.5)*1.2) * smoothstep(0.6, 0.35, slope);
col = mix(sand, grass, grassMask);
rock=(0.38,0.35,0.32)*(0.75+0.5*n1);
rockMask = smoothstep(0.5, 0.75, slope) * smoothstep(-0.3, 0.6, y);
col = mix(col, rock, rockMask);
// underwater
const uw = smoothstep(0.1, -1.5, y);
col = mix(col, (0.24,0.30,0.26)*(0.8+0.4*n1), uw);
```

slope = 1 - normal.y (normal after computeVertexNormals — need normalized ✓).

**Boat sail geometry helper:**

```ts
function sailGeometry(A: Vector3, B: Vector3, C: Vector3, billow: number): BufferGeometry {
  const NU=12, NV=8;
  grid (NV+1) rows v (luff), (NU+1) cols s (foot):
  P = A + (C-A)*s + (B-A)*v*(1 - 0.8*s)
  z += billow * Math.sin(Math.PI*Math.pow(s,0.8)) * (1-v*0.75) * Math.sin(Math.PI*Math.min(1, v*1.15+0.1))?? 
```
Hmm billow should vanish at luff (v along mast? luff is edge A-B which is attached to mast/forestay — billow zero there) and at leech (outer edge from B to C — free, should curve but approximate zero at edges). Billow zero at s=0 (luff at A) and s=1 (clew)? Leech from B (v=1,s=0) to C (s=1,v small)... The edge B–C: param by... points with v*(1-0.8s)=... leech: as s goes 0→1, v goes 1→0 line: v = 1-s. On that edge billow should be ~0 for realism. billow = sin(π s) * sin(π v)? At v=1 (head/luff top) zero ✓ at s=0,1 zero ✓. Max middle ✓. Use billow*sin(π*s)*sin(π*v)... but then at mid heights (v~0.3) leech... good enough. Also add slight mast curve: fine.

Indices grid standard. DoubleSide.

Mainsail: A=(0.55, 1.0, 0) tack... wait tack at boom: boom at y=0.85 → sail foot at 0.9. A=(0.55,0.92,0), B=(0.55,3.75,0) (mast top near), C=(-1.25,0.95,0). billow 0.28.

Check orientation: (C-A) points -x (toward stern) ✓, (B-A) up ✓. P = A + (C-A)s + (B-A)v(1-0.8s) ✓ triangle A, B-ish, C.

Jib: A=(1.85,0.62,0) tack at bow, B=(0.6,3.65,0) head, C=(0.95,0.8,0) clew. (C-A) = (-0.9, 0.18, 0) pointing back... s along foot from tack toward clew; luff A→B. billow 0.22. Hmm the jib would overlap mast? Mast at x=0.55; jib spans x 0.6..1.85 — forward of mast ✓.

Wait — actually mast at x=0.55, bow at x=1.9: forestay from mast top to bow ✓ jib luff A(bow)→B(mast top) ✓.

**Flag:** at mast top (0.55, 3.75): triangle (0,0,0),(0.5,0.08,0)... attach pointing -x? Wind... point toward stern: from (0.55,3.8) to (0.15,3.72)... geometry verts (0,0,0),(−0.45,0.02,0.05)?,(−0.42,−0.12,0) — small pennant, DoubleSide red. Fine — or skip flag. I'll include tiny.

Now the boat group position (12, y, 14), rotation order YXZ? I said yaw Y, roll X, pitch Z → order 'YXZ' means R=Ry Rx Rz — hmm 'YXZ' order in three: applies... Euler order string 'YXZ' → matrix = RY * RX * RZ. So local vector: first Z (pitch), then X (roll), then Y (yaw) ✓ desired.

**Boat update:**

```ts
function updateBoat(t: number) {
  const bx = 12 + Math.sin(t*0.05+2.0)*1.1;
  const bz = 14 + Math.cos(t*0.041)*1.1;
  const h = heightAt(bx, bz, t);
  boat.position.set(bx, h + 0.26, bz);
  const hdg = -1.1 + Math.sin(t*0.07)*0.06;
  const fx = Math.cos(hdg), fz = -Math.sin(hdg);
  const sx = Math.sin(hdg), sz = Math.cos(hdg); // local +Z mapped to world
  const armL = 1.6, armS = 0.75;
  const hF = heightAt(bx+fx*armL, bz+fz*armL, t);
  const hB = heightAt(bx-fx*armL, bz-fz*armL, t);
  const hS = heightAt(bx+sx*armS, bz+sz*armS, t);
  const hP = heightAt(bx-sx*armS, bz-sz*armS, t);
  const pitch = Math.atan2(hF-hB, 2*armL); // rotation.z (bow up when hF>hB)
  const roll = Math.atan2(hP-hS, 2*armS) ... 
```

Wait check roll sign again. rotation.x = b with b>0 tilts +Y toward +Z (top leans toward local +Z). Local +Z maps to world (sin hdg, 0, cos hdg) = side vector S. If water on side S is higher (hS > hP), the boat's S side should rise → top leans toward -S → b < 0. So b = -atan2(hS-hP, 2armS) = atan2(hP-hS, 2armS) ✓ as I wrote.

pitch: rotation.z = a, a>0 tilts +X(bow) toward +Y ✓ bow up when hF > hB ✓ pitch = atan2(hF-hB, 2*armL).

Add idle sway: roll += 0.03*Math.sin(t*0.9+1.0); pitch += 0.02*Math.sin(t*0.7).

boat.rotation.set(roll, hdg, pitch) with order 'YXZ'.

Wait — rotation.set(x, y, z) order YXZ → applies as Ry Rx Rz ✓.

Also smooth: since samples are smooth functions, direct is fine.

**Leaves update:**

```ts
interface LeafData { px:number; py:number; pz:number; yaw:number; pitch:number; scale:number; phase:number; }
function updateLeaves(t:number) {
  const gust = 0.7 + 0.5*Math.sin(t*0.23) * Math.sin(t*0.11+2.1);
  for (let i=0;i<leafData.length;i++){
    const L=leafData[i];
    const w1 = Math.sin(t*1.5 + L.phase);
    const w2 = Math.sin(t*2.6 + L.phase*1.7 + 1.3);
    const swayZ = (0.055*w1 + 0.02*w2) * gust;
    const swayX = (0.045*Math.sin(t*1.2 + L.phase*0.8) + 0.015*w2) * gust;
    _e1.set(0, L.yaw, L.pitch, 'YZX');  // hmm — order for base
    ...
  }
}
```

Base quaternion: want R = Ry(yaw) * Rz(pitch). Euler 'YZX' gives R = Ry Rz Rx; with x=0 → Ry Rz ✓. So _e1.set(0, yaw, pitch, 'YZX') wait Euler(x,y,z,order) — x is rotation about X... set(x=0, y=yaw, z=pitch, 'YZX') → R = Ry(yaw) Rz(pitch) Rx(0) ✓.

Sway: applied in leaf local frame after base: qSway = small rotations about local X and Z: _e2.set(swayX, 0, swayZ, 'XYZ') → q2. qTotal = q1 * q2: use quaternion multiply: _q1.setFromEuler(_e1); _q2.setFromEuler(_e2); _q1.multiply(_q2); _m.compose(_pos.set(px,py,pz), _q1, _s.setScalar(scale)); leaves.setMatrixAt(i, _m).

Note: sway about local Z changes pitch (tip up/down flap) ✓; about local X twists... For a leaf along +X, rotating about local X rolls the blade (edge fold flapping) — subtle ✓. Good enough — visible motion ✓.

Also trunk sway? Trunks static — acceptable (palms bend, trunks rigid — fine).

**Check leaves cast shadow with moving matrices** ✓ shadowmap updates each frame automatically.

**Now assemble sky shader:**

```glsl
// vertex
varying vec3 vDir;
void main(){
  vDir = position; // sphere centered at origin... but dome positioned at camera? Keep dome at origin (scene center), camera near origin — radius 600, camera at 50 → parallax small. Better: attach dome to camera? Simplest: dome.frustumCulled=false, position copy camera position each frame? For gradient sky, direction from camera matters. If dome centered at origin and camera at (35,12,35) (dist 51), dome radius 600 → direction error ~ up to ~5° — noticeable for sun position! Better: each frame sky.position.copy(camera.position). Then vDir = position (local) = world direction from camera ✓. Do that in loop.
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
}
```
Fragment: 
```glsl
varying vec3 vDir;
uniform vec3 uSunDir; uniform float uTime;
uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunTint; uniform vec3 uFogColor;
... noise fns ...
void main(){
  vec3 d = normalize(vDir);
  float h = clamp(d.y, -1.0, 1.0);
  float grad = pow(1.0 - max(h, 0.0), 1.6); // 1 at horizon → mix
  vec3 col = mix(uZenith, uHorizon, grad);
  // below horizon: fade to fog/sea haze
  col = mix(col, uFogColor*0.9, smoothstep(0.0, -0.25, h));
  float cosT = dot(d, uSunDir);
  // warm band near sun at horizon
  col += uSunTint * pow(max(cosT,0.0), 6.0) * (1.0-grad) * 0.25;
  // clouds
  ...
  // sun disc + glow
  col += uSunTint * (pow(max(cosT,0.0), 350.0)*1.2);
  col += vec3(1.0,0.9,0.75) * smoothstep(0.99965, 0.99985, cosT) * 10.0;
  col += uSunTint * pow(max(cosT,0.0), 24.0) * 0.35;
  gl_FragColor = vec4(col,1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Hmm pow(cosT,350) with cosT~1 — glow around sun ✓.

Cloud shading: also darken cloud base slightly: cloud color mix by f... keep simple bright.

Water shader uses uHorizon/uZenith for reflection — but reflection dir R.y<0 possible... clamp.

**Water fragment full draft:**

```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform float uMaxA;
varying vec3 vWorldPosition;
#include <fog_pars_fragment>

float waveHeight(vec2 p, float t){ ... generated ... }

float hash21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vnoise(vec2 p){ vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.-2.*f);
  float a=hash21(i), b=hash21(i+vec2(1,0)), c=hash21(i+vec2(0,1)), d=hash21(i+vec2(1,1));
  return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
float fbm(vec2 p){ float s=0., a=0.5; for(int i=0;i<4;i++){ s+=a*vnoise(p); p*=2.13; a*=0.5;} return s; }

float coastRadius(float ang){
  float R = 18.5 + 1.6*sin(3.0*ang+1.7) + 1.1*sin(5.0*ang-0.6);
  float da = ang - 0.8622;
  da = atan(sin(da), cos(da));
  float bay = exp(-da*da*2.0); // 1/(2*0.5^2)=2
  return R*(1.0-0.42*bay);
}

void main(){
  vec2 p = vWorldPosition.xz;
  float e = 0.55;
  float h0 = waveHeight(p, uTime);
  float hx = waveHeight(p+vec2(e,0.0), uTime);
  float hz = waveHeight(p+vec2(0.0,e), uTime);
  vec3 N = normalize(vec3(-(hx-h0)/e, 1.0, -(hz-h0)/e));
  
  vec3 V = normalize(cameraPosition - vWorldPosition);
  float dcam = length(cameraPosition - vWorldPosition);
  
  // micro ripples
  float ripFade = exp(-dcam*0.018);
  float r1 = sin(p.x*1.9 + p.y*1.4 + uTime*2.1);
  float r2 = sin(p.x*0.8 - p.y*2.3 - uTime*1.6);
  float r3 = sin((p.x+p.y)*3.1 - uTime*2.8);
  N.x += (0.5*r1 + 0.3*r2 + 0.2*r3) * 0.05 * ripFade;
  N.z += (0.5*r1 - 0.4*r2 + 0.35*r3) * 0.05 * ripFade;
  N = normalize(N);
  
  float dIsl = length(p);
  float ang = atan(p.y, p.x);
  float coast = coastRadius(ang);
  float shore = smoothstep(coast+8.0, coast-0.5, dIsl); // 1 near shore
  vec3 base = mix(uDeep, uShallow, shore*0.9);
  
  // subsurface scatter on crests facing sun
  float hn = h0/uMaxA; // -1..1
  vec3 ssn = normalize(vec3(uSunDir.x, 0.0, uSunDir.z));
  float sss = pow(max(dot(V, -ssn), 0.0), 3.0) * smoothstep(0.15, 0.9, hn) * shore?? 
```
Hmm SSS regardless of shore: tropical glow — keep mild global: *0.25.
```
  base += uShallow * sss * 0.35;
  
  // fresnel
  float fres = 0.02 + 0.98*pow(1.0 - max(dot(N,V),0.0), 5.0);
  vec3 R = reflect(-V, N);
  vec3 sky = mix(uHorizon, uZenith, pow(clamp(R.y,0.0,1.0), 0.55));
  // sun glitter in reflection
  float g = pow(max(dot(R, uSunDir), 0.0), 90.0);
  
  vec3 col = mix(base, sky, fres);
  
  // specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N,H),0.0), 420.0) * 3.0 + pow(max(dot(N,H),0.0), 60.0)*0.35;
  col += uSunColor * (spec + g*1.2);
  
  // foam
  float fn = fbm(p*0.55 + vec2(uTime*0.22, -uTime*0.17));
  float crest = smoothstep(0.60, 0.92, hn*0.5+0.5 + (fn-0.5)*0.30);
  float band = smoothstep(coast+2.6, coast+0.4, dIsl) * smoothstep(coast-2.0, coast-0.3, dIsl);
  float shoreFoam = band * smoothstep(0.32, 0.62, fn);
  float foam = clamp(crest*0.55 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.75, 0.82, 0.85), foam*0.85);
  
  gl_FragColor = vec4(col, 1.0);
  #include <fog_fragment>
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Order: fog then tonemapping? In three's standard chain, tonemapping comes BEFORE fog? Let me recall meshphysical frag ending:

```
#include <opaque_fragment>
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```

Yes — tonemapping, then colorspace, then fog. Fog applied AFTER colorspace conversion?? That means fog color is in output space... Hmm, actually in three, fog color uniform is converted to... there was a change: fog now applied in output color space? Let me check WebGLProgram/chunks: `fog_fragment`: `gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );` and fogColor uniform — in WebGLMaterials.js, `uniforms.fogColor.value = fog.color` — and fog color... In r152+ with color management, materials' colors are linear; fog applied after colorspace_fragment would mix linear-converted color with linear fog color — then no sRGB encode after → the fogged result... Hmm wait order: colorspace_fragment converts gl_FragColor to sRGB; then fog mixes in sRGB space with fogColor (which three converts to... there's `refreshFogUniforms` — fogColor set from fog.color; and in newer three there's uniform value color converted via `getUnlitUniformColorSpace`? I recall three converts fog color to the output color space when renderer... Actually yes! In recent three (r152+), `material.fog` handling: WebGLRenderer sets fog uniforms with color space conversion matching renderer.outputColorSpace when the material is not tone-mapped?? I don't remember exactly. 

To avoid rabbit-holing: I'll match three's standard order (tonemapping, colorspace, fog) and set fog color via THREE.Fog with a hex — three will handle uniform color space the same way it does for built-in materials, so water fog will match other objects' fog ✓. The only nuance: scene.fog.color hex interpreted as sRGB → converted to linear working → then three may convert back to output space for the uniform depending on version. Either way consistent with built-ins ✓. 

So order: `#include <tonemapping_fragment>` `#include <colorspace_fragment>` `#include <fog_fragment>` ✓ matching standard.

Hmm wait, actually in current three the order in meshphysical_frag is:

```
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
```

Yes I'm fairly confident. Use that order (minus opaque).

**Water vertex:**

```glsl
uniform float uTime;
varying vec3 vWorldPosition;
#include <fog_pars_vertex>
... wave disp fn generated ...
void main(){
  vec3 gp = position;
  vec3 disp = vec3(0.0);
  generated per-wave:
  {
    vec2 d = vec2(dx,dy);
    float f = k*dot(d, gp.xz) - w*uTime;
    disp.x += q*a*d.x*cos(f);
    disp.z += q*a*d.y*cos(f);
    disp.y += a*sin(f);
  }
  vec3 displaced = gp + disp;
  vec4 wp = modelMatrix * vec4(displaced, 1.0);
  vWorldPosition = wp.xyz;
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
```
fog_vertex chunk: `vFogDepth = -mvPosition.z;` ✓ mvPosition defined.

fog_pars_vertex declares `varying float vFogDepth;` ✓.

**GLSL float formatting:** ensure all literals have decimal points (JS toString of e.g. 0.94 fine; integers like 34 → "34.0"). Write helper `f(x)=x.toFixed(6)` for floats; directions toFixed(6).

Also normalize directions exactly in JS before generating: compute dx=cos, dy=sin normalized by construction ✓ (cos/sin of angle → unit).

ω: compute `Math.sqrt(9.81*k)`.

**JS heightAt** uses same WAVES fields ✓.

**Now check `__ocean.time()`** — return current shader time (oceanTime) ✓.

**Renderer setup:**

```ts
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
```

**Lights:**

```ts
const sunDir = new THREE.Vector3(-0.93, 0.27, -0.25).normalize();
const sun = new THREE.DirectionalLight(0xffd9b0-ish?, 3.2);
```
Use Color: sun.color.setRGB(1.0, 0.72, 0.5)? That's quite orange; elevation 15.7° (asin(0.27)). Golden hour ✓. Maybe (1.0, 0.78, 0.58). intensity 3.4.

position = target + sunDir*220; target (5, 0, 6)? Scene spans island r~21 + boat 20 → center ~(5,0,6)... boat at (12,14): max extents: island -21..21, boat ~20 → center ~0? Use target (0,0,4) with ortho ±50 → covers x -50..50 ✓ boat at 20 ✓ palm shadows extend 15 ✓.

shadow.camera: left -50 right 50 top 50 bottom -50, near 100, far 380 (sun at 220 distance: min scene distance 220-40=180? scene points within ~40 of target along light dir: depth range 220±40 → near 150, far 300 ✓). Set near 120, far 340 safe.

Hmm wait: sun.position = target + sunDir*220 → sun height = 0.27*220 = 59. Distance from sun to island top (y=10): ~ sqrt((220*0.93)²+...) ≈ 205+. near 100, far 340 ✓.

mapSize 2048². bias -0.0003, normalBias 0.9? For 1.5-unit... island slope gentle; palm trunks thin (r 0.15) — normalBias 0.9 might detach thin trunk shadows... use normalBias 0.4, bias -0.0002. Compromise.

Hemi: `new THREE.HemisphereLight(skyC, gndC, 0.85)`.

Also small AmbientLight? skip.

**Fog:** `scene.fog = new THREE.Fog(0xb8c4d4?...)`. Fog color as hex (sRGB): warm haze #c3ccd8? I'll set `scene.fog = new THREE.Fog(new THREE.Color(0.66,0.71,0.78), 70, 240)` — Color constructor with 3 numbers = linear working space directly ✓ (no conversion). Good — matches my linear palette. But wait — is that consistent with how three converts fogColor uniform for output? Whatever three does, it does it for all materials equally ✓.

Hmm, but my sky horizon uniform (0.72,0.75,0.82 linear) vs fog (0.66,0.71,0.78): close ✓.

**Sky dome colors:** zenith (0.10,0.26,0.60)? For golden hour maybe zenith deeper blue (0.09,0.24,0.58), horizon warm pale (0.75,0.72,0.70)? Hmm horizon near sun warm, away cool — single color compromise: (0.72,0.73,0.78). Add sun-side warm glow via pow(cosT,6) term ✓ handles warmth.

**Check water vs sky at horizon:** water fresnel→1 at grazing → water shows sky reflect color = mix(uHorizon,uZenith,pow(R.y,0.55)) — at horizon R.y≈0 → uHorizon ✓ then fog pulls water to fog color at distance ✓ horizon line continuous ✓.

**Now island material with vertex colors:** MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0.0 }).

**Water: also add gentle darkening in troughs / AO?** skip.

**Testing hooks:**

```ts
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = { heightAt, time: () => oceanTime };
(window as any).__boat = boat;
(window as any).__island = islandGroup;
(window as any).__leaves = leavesMesh;
(window as any).__sun = sun;
```

`__ready` after first render ✓.

**Now write leaf geometry & palm builder concretely.**

rand helper: `function rand(seed:number){ const x = Math.sin(seed*127.1+311.7)*43758.5453; return x - Math.floor(x); }`

Palm build loop:

```ts
const palmSpots = findPalmSpots(); // 6
const leafData: LeafData[] = [];
const trunkGroup...
for (let pi=0; pi<palmSpots.length; pi++){
  const spot = palmSpots[pi];
  const seed = pi*7.13+3.7;
  const trunk = buildTrunk(spot, seed); // mesh added to islandGroup
  const top = trunk.top;
  const fronds = 8;
  for (let j=0;j<fronds;j++){
    leafData.push({
      px: top.x, py: top.y, pz: top.z,
      yaw: j*(Math.PI*2/fronds) + rand(seed+j)*0.8,
      pitch: 0.12 + 0.5*rand(seed*1.3+j*2.1),
      scale: 0.85 + 0.4*rand(seed*2.7+j*5.3),
      phase: rand(seed*3.1+j*9.7)*Math.PI*2,
    });
  }
}
```

Coconuts instanced at top + offsets.

**Trunk geometry builder:**

```ts
function buildTrunk(spot:{x:number;z:number;y:number}, seed:number): {mesh: THREE.Mesh, top: THREE.Vector3} {
  const height = 3.8 + 1.8*rand(seed+11);
  const leanA = rand(seed+1)*Math.PI*2;
  const lean = 0.8 + 1.0*rand(seed+2);
  const pts: THREE.Vector3[] = [];
  const NP = 6;
  for (let i=0;i<=NP;i++){
    const s=i/NP;
    const la = leanA + s*0.7;
    const b = Math.pow(s,1.9)*lean;
    pts.push(new THREE.Vector3(spot.x+Math.cos(la)*b, spot.y-0.4+height*s, spot.z+Math.sin(la)*b));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const TS=18, RS=8;
  const frames = curve.computeFrenetFrames(TS, false);
  const posArr:number[]=[]; const idx:number[]=[];
  for(let i=0;i<=TS;i++){
    const s=i/TS;
    const P = curve.getPoint(s);
    const N = frames.normals[i]; const B = frames.binormals[i];
    let r = 0.185*(1-s)+0.105*s;
    r *= 1 + 0.05*Math.sin(s*Math.PI*2*10) * (1-s*0.4);
    if (s>0.86) r *= 1+0.35*(s-0.86)/0.14; // crown bulb
    for(let j=0;j<RS;j++){
      const a=(j/RS)*Math.PI*2;
      const cx=Math.cos(a)*r, sy=Math.sin(a)*r;
      posArr.push(P.x+N.x*cx+B.x*sy, P.y+N.y*cx+B.y*sy, P.z+N.z*cx+B.z*sy);
    }
  }
  for(let i=0;i<TS;i++) for(let j=0;j<RS;j++){
    const a=i*RS+j, b=i*RS+(j+1)%RS, c=(i+1)*RS+j, d=(i+1)*RS+(j+1)%RS;
    idx.push(a,c,b, b,c,d);
  }
  geometry... normals computeVertexNormals
  const mesh = new THREE.Mesh(geo, trunkMat); mesh.castShadow=true;
  return {mesh, top: curve.getPoint(1)};
}
```

Check index winding — computeVertexNormals handles either; but face culling: if winding wrong, trunk invisible from outside... FrontSide default. Let me ensure CCW outward: ring vertices j counterclockwise around tangent... With N,B frame and point P + N cos a + B sin a as a increases — orientation relative to tangent T = N×B? Frenet frames: T, N, B with B = T×N. The ring direction (d/da) = -N sin a + B cos a. Outward normal = radial. Triangle (a, c, b): a=(i,j), c=(i+1,j), b=(i,j+1). Edge1 = c-a ≈ T*ds; edge2 = b-a ≈ ring dir. normal = edge1×edge2 = T × ringdir. At a=0: ringdir = B (since d/da at a=0 = B). T×B = T×(T×N) = T(T·N) - N(T·T) = -N → inward! So winding (a,c,b) gives inward normal → faces culled. Swap to (a,b,c) & (b,d,c): check (a,b,c): edge1=b-a=B-ish, edge2=c-a=T → B×T = -(T×B) = N outward ✓. So use idx.push(a,b,c, b,d,c).

Let me double check B = T×N (three's computeFrenetFrames: binormal = cross(tangent, normal) ✓). So B×T: T×B = -N (computed above) → B×T = +N ✓ outward. Good: triangles (a, b, c) and (b, d, c) where d=(i+1,j+1). Second tri (b,d,c): edge1 = d-b = T-ish, edge2 = c-b = -B-ish +T... normal ≈ (d-b)×(c-b) = T × (T - B)*... ≈ T×(-B) = +N ✓.

Similarly leaves: my leaf strip — DoubleSide so winding irrelevant ✓.

Sail geometry DoubleSide ✓.

**Island grid indices:** standard: for ring i (r_i), segment j: a = i*(SEGS+1)+j... with duplicated seam verts — fine.

Winding for island (viewed from above, y up): want CCW when viewed from +y. Vertices: x=r cos? Let me use x = r*cos(a), z = r*sin(a) with a = j/SEGS*2π. From above (+y looking down -y): x right, z... looking from +y down, with x right and z toward viewer-bottom... A triangle (i,j),(i,j+1),(i+1,j): positions p1=(r_i cos a_j, y, r_i sin a_j)... normal via cross((p2-p1),(p3-p1)). Easier: build then check with computeVertexNormals giving +y for flat... Let me just compute: flat disk y=0, a_j=0: p1=(r0,0,0); p2 = (r0 cos da, 0, r0 sin da) ≈ (r0, 0, r0 da); p3 = (r1, 0, 0). cross(p2-p1, p3-p1) = cross((0,0,r0 da),(r1-r0,0,0)) = (0*0 - r0 da*0, r0 da*(r1-r0) - 0*0, 0*0 - 0*(r1-r0)) = (0, r0 da (r1-r0), 0). If r1>r0 → +y ✓. So triangle (p1, p2, p3) = (i,j), (i,j+1), (i+1,j) with increasing r → up ✓. Indices: idx.push(a, b, c, b, d, c) where a=(i,j), b=(i,j+1), c=(i+1,j), d=(i+1,j+1): first tri (a,b,c) ✓ up. second (b,d,c): p1'=b=(r0, r0 da), d=(r1, r1 da), c=(r1,0): cross(d-b, c-b) = cross((r1-r0, (r1-r0)da), (r0-r1, -r0 da))... y-component: (d-b).z*(c-b).x - (d-b).x*(c-b).z = ((r1-r0)da)(r0-r1) - (r1-r0)(-r0 da) = (r1-r0)da(r0-r1+r0)?? hmm = (r1-r0)da[(r0-r1) + r0]?? let me recompute: cross(u,v).y = u.z*v.x - u.x*v.z. u = d-b = (r1-r0, (r1-r0)da) [x,z]; v = c-b = (r0-r1, -r0 da). u.z*v.x - u.x*v.z = (r1-r0)da*(r0-r1) - (r1-r0)(-r0 da) = (r1-r0)da[(r0-r1) + r0] = (r1-r0)da(2r0 - r1) — negative if r1>2r0... hmm that's wrong. Wait I mislabeled: for the second triangle to also face up, standard grid indexing is (a,b,d) and (a,d,c)? Let me redo: grid quad corners: a=(i,j) [r_i, a_j], b=(i,j+1) [r_i, a_{j+1}], c=(i+1,j) [r_{i+1}, a_j], d=(i+1,j+1). Triangles (a,c,b)?? I showed (a,b,c) faces up: vertices (r_i,a_j),(r_i,a_{j+1}),(r_{i+1},a_j). Hmm wait that has vertices a,b,c ✓. For the other half: (b,d,c): vertices (r_i,a_{j+1}), (r_{i+1},a_{j+1}), (r_{i+1},a_j). Compute cross with da small: use local coords (x=r, z=r*a): b=(ri, ri·a1), d=(ro, ro·a1), c=(ro, ro·a0) where a1>a0, ro>ri. u=d-b=(ro-ri, (ro-ri)a1); v=c-b=(ro-ri, ro a0 - ri a1). cross.y = u.z v.x - u.x v.z = (ro-ri)a1(ro-ri) - (ro-ri)(ro a0 - ri a1) = (ro-ri)[a1(ro-ri) - ro a0 + ri a1] = (ro-ri)[a1 ro - a1 ri - ro a0 + ri a1] = (ro-ri)[ro(a1-a0)] > 0 ✓ up. I made an algebra error before. Good: (a,b,c) and (b,d,c) both up ✓.

**Hull mergeVertices import** — `import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';` returns BufferGeometry ✓.

**Sail geometry helper:**

```ts
function sailGeometry(A: THREE.Vector3, B: THREE.Vector3, C: THREE.Vector3, billow: number): THREE.BufferGeometry {
  const NS = 10, NT = 7;
  const pos: number[] = []; const idx: number[] = [];
  for (let i = 0; i <= NT; i++) {
    const v = i / NT;
    for (let j = 0; j <= NS; j++) {
      const s = j / NS;
      const px = A.x + (C.x - A.x) * s + (B.x - A.x) * v * (1 - 0.8 * s);
      const py = A.y + (C.y - A.y) * s + (B.y - A.y) * v * (1 - 0.8 * s);
      const pz = A.z + (C.z - A.z) * s + (B.z - A.z) * v * (1 - 0.8 * s)
        + billow * Math.sin(Math.PI * Math.min(1, Math.max(0, s))) * Math.sin(Math.PI * v) * 0.9;
      pos.push(px, py, pz);
    }
  }
  for (let i = 0; i < NT; i++) for (let j = 0; j < NS; j++) {
    const a = i * (NS + 1) + j, b = a + 1, c = a + NS + 1, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
```
DoubleSide so winding fine.

Wait check sail shape: at s=0 (luff): P = A + (B-A)*v → line A→B ✓. At v=0: P = A + (C-A)s → foot A→C ✓. At s=1: P = C + (B-A)*v*0.2 → near C slightly up → leech from B... hmm leech should connect B (top, s=0,v=1) to C (s=1,v=0): boundary at v=1-s? Our parametrization's "leech" is the edge where... the triangle boundary from B to C: points with v = 1-s: P = A + (C-A)s + (B-A)(1-s)(0.8... wait v(1-0.8s) at v=1-s: (1-s)(1-0.8s) ≠ ... not exactly linear leech but shape is still a decent sail-ish triangle. The free edge will be the grid boundary... all boundaries are s=0 (luff ✓), s=1 (edge from C to C+0.2(B-A) — short), v=1 (from B... at v=1: P = A + (C-A)s + (B-A)(1-0.8s) → line from B (s=0) to C+0.2(B-A)-ish at s=1 → that's the leech ≈ line from B to near C ✓ good).

Billow at s→0 (luff) → sin(0)=0 ✓; at v=0,1 → 0 ✓. 

**Coconuts:** InstancedMesh sphere, positions near trunk top: T + (cos(k*2.1)*0.18, -0.15 - 0.05k, sin(k*2.1)*0.18).

**Materials:**
- trunkMat: MeshStandardMaterial color setRGB(0.42,0.33,0.25)? linear... (0.42,0.33,0.25) is sRGB-ish; as linear it appears brighter... Colors via setRGB are linear-working. Brown trunk linear ≈ (0.18,0.12,0.08)? sRGB 0.5 → linear 0.21. Let me define: trunk sRGB (0.55,0.44,0.34) → linear ≈ (0.26,0.16,0.09). I'll just use `.setRGB(0.30, 0.21, 0.14)` linear.
- leafMat: white base, instance colors greens: instance color sRGB-ish... instanceColor multiplies material.color; colors passed as Color — setColorAt stores as-is (linear working). Use greens around (0.10, 0.28, 0.06) to (0.18, 0.42, 0.10) linear.
- hullMat: vertexColors true.
- deckMat: (0.45, 0.30, 0.17) linear wood.
- cabinMat: (0.85, 0.86, 0.88).
- mastMat: (0.5,0.36,0.22).
- sailMat: (0.88,0.87,0.83), DoubleSide.
- flagMat: red (0.7,0.08,0.05) DoubleSide.

**Check "boat within 25 units of origin"** ✓ (12,14)±1.1 → max ~19.7.

**Now double-check water fragment `uMaxA`:** sum of amps = 0.40+0.26+0.15+0.08+0.04 = 0.93. hn ∈ [-1,1] ✓.

Crest foam threshold: hn*0.5+0.5 ∈ [0,1]; smoothstep(0.60,0.92,...) → foam where hn > ~0.25 (with noise ±0.15) → covers upper ~30% of crests — maybe too much? With noise it'll be patchy. Try smoothstep(0.68, 0.95). ok.

**Wave visibility check:** amps 0.40 main → crest-to-trough up to 1.86 ✓ visible from camera at 50 units ✓.

**Ocean plane 400×400:** ✓ ≥400.

**Performance of water fragment:** waveHeight×3 (5 sin each = 15 sin) + fbm 4 oct (16 hash-sin...) — hash uses fract/sin — vnoise uses hash21 (no sin, uses fract+dot) ✓ cheap. Fine.

**One more check — `cameraPosition` in fragment shader:** WebGLProgram fragment prefix includes `uniform vec3 cameraPosition;` ✓ (for non-raw shader material). Yes.

**Check OrbitControls import path:** 'three/addons/controls/OrbitControls.js' ✓.

**TS types:** OrbitControls fine.

**Resize:** update camera.aspect, renderer.setSize ✓.

**__ready:** set inside loop after first render ✓.

Now — the sky dome following camera: `sky.position.copy(camera.position)` each frame BEFORE render ✓. vDir = position (object space) — since dome not rotated/scaled, object-space direction = world direction ✓.

Fog + dome: dome material fog:false ✓.

**Sun light shadow camera setup:**

```ts
sun.position.set(target.x + sunDir.x*220, sunDir.y*220, target.z + sunDir.z*220);
sun.target.position.set(target...); scene.add(sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const sc = sun.shadow.camera; sc.left=-55; sc.right=55; sc.top=55; sc.bottom=-55; sc.near=100; sc.far=360;
sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.5;
```

target (2, 0, 5)? Let me center between island (0,0,0) and boat (12,14): (6,0,7). Extents: island r 21 → from target: up to ~28; boat 20 → ~15; palm shadows stretch +15 → need ~45 → ±50 ✓.

**Hemisphere light ground color** from sand/sea: (0.25, 0.28, 0.26)? linear mild.

Now let me also consider **boat shadow on water**: water doesn't receive — boat shadow invisible on water; acceptable? "Its meshes cast shadows" — they cast (onto island if near? boat far from island). Shadows exist as flag/objects; water not receiving is a limitation of custom shader. I could add water shadow receiving... complex. Alternatively add a fake soft blob shadow under boat on water: a dark radial-gradient circle mesh following boat at y = h+0.02... nice touch! Cheap: CircleGeometry radius 2.2 with a shader/canvas texture? No textures allowed... use a shader material radial alpha — small custom ShaderMaterial (transparent, depthWrite false) — fine, no external assets. Add: `blobShadow` mesh, positioned each frame under boat, opacity ~0.35, elliptical scaled along heading. This grounds the boat visually. I'll add it (not required but improves look). Must not interfere with tests — it's a mesh in scene, fine.

Actually — simpler alternative: make water a MeshStandardMaterial-based... no, keep custom + blob.

Blob shadow shader:
```glsl
varying vec2 vUv;
void main(){ float d = length(vUv-0.5)*2.0; float a = smoothstep(1.0, 0.15, d)*0.38; gl_FragColor = vec4(0.0,0.02,0.03, a); }
```
transparent, depthWrite false. Position y: waterHeight at boat pos + 0.03... but waves move; blob at h-? The blob should sit on water surface near boat: y = heightAt(bx,bz,t) + 0.05, but wave surface displaced horizontally... fine. Also orientation flat (rotation.x = -π/2). Scale (2.6, 1.4) rotated by heading. It might z-fight with water at grazing... offset 0.06, depthWrite false, renderOrder 1. OK.

Hmm, but blob on moving water might clip through wave... amplitude near boat ~±0.5; blob follows heightAt at center only — edges may sink below surface. Acceptable (fades). Or just skip blob... I'll include; risk minor visual. Actually — risk of ugly artifact when wave crest pokes through blob... The blob is AT the boat which sits IN a dip... fine, keep, with opacity 0.3.

Hmm, actually let me reconsider — transparent water? If water were transparent we'd see island underwater & blob... no, keep opaque + blob.

**Cloud shadows?** no.

**Now, write the island color code with Color lerp helper:**

```ts
const _c1 = new THREE.Color(), _c2 = new THREE.Color();
function mixC(a: THREE.Color, b: THREE.Color, t: number): THREE.Color { return a.clone().lerp(b, clamp01(t)); }
```
Fine (one-time cost).

**Palm spot picking** — deterministic farthest point:

```ts
function pickPalmSpots(): {x:number;z:number;y:number}[] {
  const cand = [];
  for (let x=-22; x<=22; x+=1.5) for (let z=-22; z<=22; z+=1.5) {
    const y = islandHeight(x,z);
    if (y > 1.7 && y < 6.0) {
      const slope = Math.hypot(
        (islandHeight(x+0.9,z)-islandHeight(x-0.9,z))/1.8,
        (islandHeight(x,z+0.9)-islandHeight(x,z-0.9))/1.8);
      if (slope < 0.6) cand.push({x,z,y});
    }
  }
  const chosen = [];
  if (cand.length === 0) return chosen;
  // start: candidate closest to (−10,−10)? pick first
  let cur = cand[Math.floor(cand.length/2)];
  chosen.push(cur);
  while (chosen.length < 6) {
    let best = null, bestD = -1;
    for (const c of cand) {
      let d = Infinity;
      for (const ch of chosen) d = Math.min(d, (c.x-ch.x)**2 + (c.z-ch.z)**2);
      if (d > bestD) { bestD = d; best = c; }
    }
    if (!best || bestD < 16) break;
    chosen.push(best);
  }
  return chosen;
}
```
Should find 6 on a 30-40 wide island ✓. If fewer (worst case), spec needs ≥5 — risk if island small... island min radius 15.8, area ~π*15.8²·... candidates plentiful (h between 1.7-6 covers most of island). Confident.

Also ensure palms not in bay: bay region h small → automatically excluded ✓.

**Now assemble everything. Also small detail: `heightAt` for boat at bay — wave heights same everywhere ✓.**

**Water color deep vs sky at horizon** — fine.

Let me also add **subtle sun glint path** — covered by specular + glitter.

**Sky clouds** — hash-based in GLSL:

```glsl
float hash21(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float vnoise2(vec2 p){ ... }
float fbm2(vec2 p){ 4 octaves }
```

**Edge case: `#include <fog_vertex>` needs `mvPosition`** — I named it mvPosition ✓. Also for SkyMaterial no fog.

**Check: ShaderMaterial + fog:true requires uniforms include fogColor etc. ✓ merged.**

Also note: `THREE.UniformsUtils.merge` — values like `null` textures... we only pass numbers/colors/vectors ✓.

Wait — merge clones: `uSunDir: { value: new THREE.Vector3(...) }` cloned ✓ fine.

**Water geometry**: `new THREE.PlaneGeometry(400, 400, 256, 256); geo.rotateX(-Math.PI/2);` ✓.

**frustumCulled = false** on water (displacement) ✓ and sky (big) ✓.

**Camera far**: 1500; dome radius 700 ✓.

**Now boat heading & sail side check** — decided hdg = -1.1.

**Check boat drift within bay:** bay centered at angle 0.862 rad from origin; boat at (12,14) angle 0.862 ✓ exactly bay center; drift ±1.1 → angle ±~0.06 rad — bay half-width σ=0.5 → coast at bay edge still ~R*(1-0.42*e^{-0.06²/0.5}) ≈ nearly full carve ✓ boat far from shore ✓.

**Island peak vs boat**: fine.

**Let me also confirm island won't intersect camera view badly** — island r~20, camera at 50 — fills good portion ✓.

**Waterline where island meets water:** island surface crosses y=0 at r=R(a) — with waves ±0.9, intersection moves — natural ✓. Foam band hugs coast ✓.

**Ocean fragment: `shore` uses coast-0.5 → at dIsl < coast (inside island), shore=1 → shallow color — hidden by island anyway ✓.**

Now write the final code. I'll be careful with:

- All GLSL numbers formatted.
- Template literals for generated GLSL.
- TS strict null checks.

Also `import * as THREE from 'three'` ✓.

Let me write out wave data:

```ts
interface WaveDef { angle: number; L: number; a: number; q: number; dx: number; dy: number; k: number; w: number; }
const WAVE_DEFS = [
  { angle: 0.26, L: 34.0, a: 0.40, q: 0.65 },
  { angle: 2.36, L: 21.0, a: 0.26, q: 0.70 },
  { angle: -1.31, L: 12.5, a: 0.15, q: 0.75 },
  { angle: -0.26, L: 7.0, a: 0.08, q: 0.80 },
  { angle: 0.96, L: 4.2, a: 0.04, q: 0.80 },
];
const WAVES = WAVE_DEFS.map(wd => {
  const dx = Math.cos(wd.angle), dy = Math.sin(wd.angle);
  const k = (Math.PI * 2) / wd.L;
  const w = Math.sqrt(9.81 * k);
  return { ...wd, dx, dy, k, w };
});
const MAX_AMP = WAVES.reduce((s, w) => s + w.a, 0);
```

Directions: 0.26 rad ≈ 15°, 2.36 ≈ 135°, -1.31 ≈ -75°, -0.26 ≈ -15°, 0.96 ≈ 55° ✓ varied.

heightAt:

```ts
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) h += w.a * Math.sin(w.k * (w.dx * x + w.dy * z) - w.w * t);
  return h;
}
```

GLSL generation:

```ts
const n = (v: number): string => v.toFixed(6);
const WAVE_HEIGHT_GLSL = `
float waveHeight(vec2 p, float t) {
  float h = 0.0;
${WAVES.map(w => `  h += ${n(w.a)} * sin(${n(w.k)} * dot(vec2(${n(w.dx)}, ${n(w.dy)}), p) - ${n(w.w)} * t);`).join('\n')}
  return h;
}`;
const WAVE_DISPLACE_GLSL = `
vec3 waveDisplace(vec2 p, float t) {
  vec3 d = vec3(0.0);
${WAVES.map(w => `  {
    vec2 dir = vec2(${n(w.dx)}, ${n(w.dy)});
    float ph = ${n(w.k)} * dot(dir, p) - ${n(w.w)} * t;
    d.x += ${n(w.q * w.a * w.dx)} * cos(ph);
    d.z += ${n(w.q * w.a * w.dy)} * cos(ph);
    d.y += ${n(w.a)} * sin(ph);
  }`).join('\n')}
  return d;
}`;
```

Note q*a*dx precomputed — same in JS? JS heightAt ignores horizontal ✓ no need.

**Water material:**

```ts
const waterUniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib['fog'],
  {
    uTime: { value: 0 },
    uSunDir: { value: SUN_DIR.clone() },
    uSunColor: { value: new THREE.Color(1.0, 0.72, 0.45) },
    uDeep: { value: new THREE.Color(0.012, 0.075, 0.125) },
    uShallow: { value: new THREE.Color(0.05, 0.35, 0.38) },
    uZenith: { value: new THREE.Color(0.10, 0.26, 0.60) },
    uHorizon: { value: new THREE.Color(0.72, 0.75, 0.82) },
    uMaxA: { value: MAX_AMP },
  },
]);
```

Hmm — UniformsUtils.merge clones uniforms; Vector3 clone ✓ Color clone ✓ numbers ✓.

Type note: `THREE.UniformsLib['fog']` exists ✓.

**Water shaders as template strings** with includes.

Vertex:
```glsl
uniform float uTime;
varying vec3 vWorldPosition;
#include <fog_pars_vertex>
${WAVE_DISPLACE_GLSL}
void main() {
  vec3 gp = position;
  vec3 displaced = gp + waveDisplace(gp.xz, uTime);
  vec4 wp = modelMatrix * vec4(displaced, 1.0);
  vWorldPosition = wp.xyz;
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
```

Fragment:
```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform float uMaxA;
varying vec3 vWorldPosition;
#include <fog_pars_fragment>
${WAVE_HEIGHT_GLSL}
...noise, coastRadius...
void main() { ... }
```

**Sky:**

```ts
const skyUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: SUN_DIR },
  uZenith: { value: new THREE.Color(0.09, 0.24, 0.58) },
  uHorizon: { value: new THREE.Color(0.72, 0.75, 0.82) },
  uSunTint: { value: new THREE.Color(1.0, 0.55, 0.30) },
  uHaze: { value: new THREE.Color(0.66, 0.71, 0.78) }, // = fog color
};
```
Sky ShaderMaterial (fog false), BackSide, depthWrite false.

Sky vertex:
```glsl
varying vec3 vDir;
void main() {
  vDir = position;
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mvPosition;
}
```
Note: gl_Position z = w (on far plane?) — with depthWrite false and drawn first, fine. Actually set `gl_Position.z = gl_Position.w` trick? Not needed since depthTest... dome at 700 within far 1500, depth test passes as it's furthest drawn first ✓. Keep normal.

**Boat code** — write all meshes.

Hull:

```ts
function buildHull(): THREE.Mesh {
  let g: THREE.BufferGeometry = new THREE.BoxGeometry(3.8, 0.95, 1.5, 14, 3, 6);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const white = new THREE.Color(0.78, 0.80, 0.84);
  const red = new THREE.Color(0.45, 0.08, 0.06);
  const c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const u = x / 1.9;
    const v = (y + 0.475) / 0.95;
    const au = Math.abs(u);
    const fU = u >= 0 ? Math.pow(Math.max(0, 1 - u * u), 0.55) : Math.max(0.30, Math.pow(Math.max(0, 1 - u*u), 0.4));
    const fV = 0.32 + 0.68 * Math.pow(v, 0.75);
    const lift = 0.42 * Math.pow(au, 2.4) * (1 - v) + 0.20 * Math.pow(au, 3.0) * v;
    pos.setXYZ(i, x, y + lift, z * fU * fV);
    c.copy(red).lerp(white, smoothstep(0.34, 0.52, v + (u*0.0))); // boot stripe
    colors[i*3] = c.r; colors[i*3+1] = c.g; colors[i*3+2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  g = mergeVertices(g, 1e-4);
  g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, hullMat);
  mesh.castShadow = true;
  return mesh;
}
```

Wait — after mergeVertices, the color attribute — mergeVertices merges attributes too; vertices with same position but different color (color depends only on v = f(y), and y changed by lift which depends on x...) — positions equal → same v → same color ✓ consistent merge ✓.

Hmm but careful: mergeVertices compares ALL attributes; two box-face duplicates have same pos & same color → merge ✓.

smoothstep helper:
```ts
function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
```

Also hull top face at v=1: white gunwale ✓; bottom red ✓.

Also I should double-check hull shape sanity: at u=0 mid: cross-section z*1*fV: bottom half-width 0.75*0.32=0.24 (keel), top 0.75 — V-ish rounded ✓. Bow u→1: fU→0 point ✓ with sheer lift ✓. Stern flat 30% ✓. Length 3.8, beam 1.5 → ratio 2.5:1 — nice sailboat-ish. Boat "about 4 units long" ✓.

Deck at y = 0.38: hull top at y=0.475+lift... at middeck lift≈0 → deck at 0.38 sits below gunwale 0.475 ✓ interior. Deck size: length 2.6 (u ±0.68 → fU at 0.68 = (1-0.46)^0.55 = 0.71; fV(0.9)=0.32+0.68*0.92=0.95 → half-width 0.75*0.71*0.95=0.51 ✓ deck half 0.4 fits ✓.

Cabin: half-cylinder radius 0.45 length 1.1 at (-0.5, 0.42, 0): hull half-width at x=-0.5 (u=-0.26): fU=max(0.3,(1-0.07)^0.4)=0.93, fV .95 → 0.66 ✓ fits.

Mast at x=0.5: hull half-width u=0.26: fU=(1-0.068)^0.55=0.96 → 0.71*fV... deck y 0.38: mast base y=0.38, height 3.5 → top 3.88.

Boom at y=0.9 from x=0.45 to -1.15: length 1.6, center (-0.35, 0.9, 0), rotated z=π/2 (cylinder default along Y → rotate to X) ✓.

Mainsail A=(0.47,0.95,0) B=(0.47,3.8,0) C=(-1.3,1.0,0) billow 0.30.
Jib A=(1.75,0.6,0) B=(0.52,3.72,0) C=(0.9,0.85,0) billow -0.24 (opposite side? earlier said same side; visually both +z fine; let me make jib billow +0.22 same side). Hmm — jib between forestay... billow direction: wind from behind-left... whatever, same side +z.

Wait, sails at z+ side; boat hdg -1.1 → local +Z → world (sin(-1.1),0,cos(-1.1)) = (-0.891, 0, 0.454). Camera at (35,12,35) relative to boat (12,14): view dir to boat ≈ (12-35, ..., 14-35)=(-23,-21) normalized (-0.74,-0.67). Sail normal (-0.89,0.45): dot with direction TO camera from boat = (0.74,0.67)·(-0.89,0.45) = -0.66+0.30 = -0.36 <0 → camera sees BACK of sails (sails face away). Hmm. Flip sails to -z? Then normal (0.89,-0.45)·(0.74,0.67)=0.66-0.30=0.36>0 → camera sees front ✓ and sun: illumination ∝ dot(n, sunDir)= (0.89)(-0.93)+(-0.45)(-0.25) = -0.83+0.11 <0 → shaded. Trade-off. Alternatively rotate boat heading so sail faces both-ish: want n·toCam>0 and n·sunDir>0: toCam=(0.74,0.67), sunDir=(-0.93,-0.25). These are nearly opposite (dot = -0.69-0.17=-0.86) → impossible to have both; backlit or front-lit. Choose: camera sees lit sail → sail normal must face camera AND away from sun → n·toCam>0, n·sunDir<0 ✓ automatic (backlit scene). So pick heading where sails visible: normal (-0.89,0.45) gave -0.36 (back visible). Use jib/main billow on -z OR heading +2.04... 

Let me choose hdg = 2.0: local +Z → (sin2.0, cos2.0) = (0.909, -0.416) → sails +z face (0.91,-0.42): dot toCam (0.74,0.67) = 0.67-0.28 = 0.39 >0 ✓ camera sees sail face ✓. fwd = (cos2.0, -sin2.0) = (-0.416, -0.909) → pointing -x,-z = toward island-ish ✓ nice (boat anchored facing island).

Boat bow pointing toward island from (12,14): dir to island = (-0.65,-0.76). fwd (-0.42,-0.91) — close-ish ✓ plausible.

So sails billow +z local ✓ with hdg=2.0. Sun grazes... sail normal (0.91,-0.42,0); sunDir (-0.93,0.27,-0.25)... dot = -0.85-0.105+0.105 ≈ -0.85 → sail backlit: transmitted light? Opaque MeshStandard → dark side facing sun, camera sees the DARK side (normal faces camera-ish but light from behind → lambert ~0) — sail appears dark silhouette with rim... Hmm! Backlit opaque sail = dark. Not great.

Use hdg = -1.1 + π? hdg = 2.04 ≈ 2.04 rad: basically same as 2.0. OK the issue: sun is behind island (from -x,-z), camera at +x,+z → anything's camera-facing side is anti-sun → lambert dark. But hemisphere fill + sky ambient will light it softly; sails white → will read as soft gray-blue silhouettes with bright edges — actually atmospheric golden-hour backlight look! Plus I can add slight emissive to sail material (0.06 warm) to fake translucency: emissive (0.35,0.22,0.12)*0.25. Nice.

Alternatively raise sun elevation to 30° and place sun more to the side (e.g., from +z... sun at (-0.5,0.5,0.7)? then sun behind-right of camera → camera-facing sides lit ✓ but no glitter path and sun not visible in frame. Hmm. Golden hour backlight with glowing rim is prettier for a "picture". Also palm/island silhouettes + glitter path + warm sky = postcard.

But wait — island: sun from (-x,-z) means island's far side lit; camera sees shaded side. With hemi 0.85 fill it'll be moody. Risk: island too dark/muddy. Mitigate: raise hemi to 1.0 and sun elevation a bit (0.32 → 18.7°), sun intensity 3.5, and add a subtle warm "bounce" directional from camera side? A second faint directional (no shadow) from (0.6,0.3,0.5) intensity 0.5 warm — fake bounce, keeps camera-facing sides readable. That's a common trick. I'll add it (not exposed).

Also water specular glitter will still show (water reflects sun regardless of which side lit) ✓.

Sun elevation: dir (-0.93, 0.32, -0.25) normalized: len = sqrt(0.865+0.102+0.0625)=sqrt(1.03)=1.015 → (-0.916,0.315,-0.246) elevation 18.4°. Shadow stretch ~3× ✓.

Sun visible in frame? Elevation 18.4° vs top of frame ~14° (fov 55, pitch -13.4°)... still above frame. Hmm. Lower elevation to ~12°: dir y=0.21: (-0.94, 0.21, -0.26)/norm... len sqrt(0.884+0.044+0.068)=sqrt(0.996)=0.998 → (-0.942,0.210,-0.260), elevation 12.1°. Top of frame 14.1° → sun disc just inside frame ✓!! Sunset vibes, long shadows, strong glitter. Shadow camera: sun height = 0.21*220 = 46; island peak 10 → fine near/far.

At 12° elevation, ACES + warm tint = gorgeous. Sun color (1.0, 0.6, 0.35)×3.5.

Shadow acne at 12° — worse. normalBias 0.6, bias -0.00015. Palm trunk shadows may peter-boat slightly — acceptable.

Hmm, also at such low sun, island's camera-side shadow side is large... The fake bounce light (0.45 intensity from (0.55,0.35,0.65)) helps.

**Camera fov**: 55 vertical. Let me double check vertical framing: camera (35,12,35)→(0,2,0): dist = sqrt(35²+10²+35²)=sqrt(1225+100+1225)=sqrt(2550)=50.5. Pitch = asin(-10/50.5) = -11.4°. Top of frame elevation = -11.4+27.5 = +16.1° → sun at 12.1° visible if within horizontal fov: sun azimuth = atan2(-0.26,-0.942) = 180+15.4 = 195.4°; view center azimuth = atan2(-35,-35)=225°. Half horizontal fov: aspect 16:9 → hfov = 2*atan(tan(27.5°)*1.778) = 2*atan(0.5206*1.778)=2*atan(0.9256)=2*42.8=85.6° → half 42.8°. Sun at 225-195.4=29.6° left of center ✓ visible. 

Sun disc in upper-left area ✓ beautiful.

**Now finalize sun color/intensity with elevation 12°:** very warm: (1.0, 0.58, 0.32), intensity 3.6. Hemi (0.5,0.62,0.85)/(0.3,0.25,0.2) ×0.9. Bounce dir light (1.0,0.7,0.5)×0.5 from (0.6,0.4,0.7)*100 no shadows.

Water sun color uniform: (1.0,0.62,0.38).

**Check shadow camera at low elevation:** sun.position = target + sunDir*230 → y=48; horizontal dist ~205 from target. Ortho ±52 covers scene; along-light depth range: scene extent ±52 horizontally → depth variation ±52·(horizontal comp ~0.97) ≈ ±50 → near 120, far 340 ✓.

**Water specular at low sun** — long glitter path ✓.

Alright — also **cloud drift** uses uTime ✓ delta-based ✓.

**One more spec item:** "foam near crests or near the shore is a plus" ✓ both.

"Deep/shallow color" ✓, "Fresnel reflection of the sky" ✓, "specular highlight from the sun" ✓, "normals from the waves" ✓.

**__ocean.heightAt matches picture** ✓ (gerstner height only).

Let me also make sure boat sits visually right: hull bottom at local y=-0.475+lift... offset 0.26 → bottom ~-0.21 below local water surface... draft 0.21+sheer — for a 3.8 boat, draft ~0.2 looks a bit floaty? Wave height varies; ok. Maybe offset 0.18 → draft 0.3. Use 0.2.

Also add slight **boat yaw wobble** ✓ included.

**Island under boat?** verified bay.

**Also check island color: grass mask uses slope; palms on moderate slope ✓.**

Let me now also write the **leaf geometry** with spine fold & slight midrib curl:

```ts
function buildLeafGeometry(): THREE.BufferGeometry {
  const SEG = 9;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= SEG; i++) {
    const s = i / SEG;
    const x = s * 2.6;
    const w = 0.30 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.08 + 0.92 * s)), 0.85) * (1 - 0.3 * s);
```
Hmm want w=0 at tip: sin(π*(0.08+0.92s)) at s=1 → sin(π)=0 ✓ at s=0 → sin(0.08π)=0.248^0.85*0.30=0.09 — narrow base ✓.
```
    const droop = 0.16 * s - 1.05 * s * s;
    positions.push(x, droop, -w);
    positions.push(x, droop + 0.05 * (1 - s * 0.5), 0);
    positions.push(x, droop, w);
  }
  for (let i = 0; i < SEG; i++) {
    const a = i * 3, b = (i + 1) * 3;
    indices.push(a, b, a + 1, a + 1, b, b + 1);
    indices.push(a + 1, b + 1, a + 2, a + 2, b + 1, b + 2);
  }
  ...
}
```
DoubleSide ✓.

Leaf instance pitch: geometry droops; with pitch 0.1-0.6 rad up at base, tip ends up... fine.

Also make leaves slightly darker at... skip.

**Coconut instancing:**

```ts
const cocoGeo = new THREE.SphereGeometry(0.11, 10, 8);
const cocoMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.23, 0.15, 0.08), roughness: 0.9 });
const cocos = new THREE.InstancedMesh(cocoGeo, cocoMat, palmSpots.length * 3);
per palm k=0..2: offset angle = rand*2π, pos = top + (cos*0.17, -0.18-0.06k, sin*0.17); scale 0.9+0.3rand.
cocos.castShadow = true;
```

**Everything into islandGroup** — `__island = islandGroup`.

**Write final animate loop:**

```ts
const clock = new THREE.Clock();
let elapsed = 0; // wave time
let ready = false;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;
  waterUniforms.uTime.value = elapsed; // careful: merged clone — waterUniforms IS material.uniforms
  skyUniforms... (sky material uniforms — I'll define plain object, not merged, so reference stable)
  updateBoat(elapsed);
  updateLeaves(elapsed);
  sky.position.copy(camera.position);
  controls.update();
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
});
```

Wait: `waterUniforms` from merge — I keep reference `const waterUniforms = mat.uniforms as ...`. Fine.

Time step clamp 0.05 — but then wave time vs real time drift under lag — fine.

Hmm, `clock.getDelta()` first call ~0 ✓.

**Boat blob shadow** update inside updateBoat.

**Now potential visual bug: water fragment `atan(p.y, p.x)`** — p is vec2(wp.x, wp.z) ✓.

**Check coastRadius wrap:** da = ang - 0.8622; da = atan(sin(da), cos(da)) ✓ GLSL has atan(y,x) ✓.

**fbm in GLSL for foam** ✓.

Let me also add **wave foam also where waves steep** — skip, height-based ok.

**Check three r16x chunk names**: fog_pars_vertex, fog_vertex, fog_pars_fragment, fog_fragment, tonemapping_fragment, colorspace_fragment — all current ✓.

**Potential TS issue**: `THREE.UniformsLib['fog']` type is `{ [uniform: string]: THREE.IUniform }` — merge param type `any`? `UniformsUtils.merge<T>(uniforms: T): T` ✓.

Material creation:
```ts
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: WATER_VERT,
  fragmentShader: WATER_FRAG,
  fog: true,
});
```

**Sky**:
```ts
const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: SKY_VERT, fragmentShader: SKY_FRAG, side: THREE.BackSide, depthWrite: false, fog: false });
const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 16), skyMat);
sky.frustumCulled = false; sky.renderOrder = -10;
```

**Blob shadow**:
```ts
const blobMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`, fragmentShader: `varying vec2 vUv; void main(){ float d = length(vUv - 0.5) * 2.0; float a = smoothstep(1.0, 0.2, d) * 0.32; gl_FragColor = vec4(0.01, 0.05, 0.07, a); }` });
const blob = new THREE.Mesh(new THREE.CircleGeometry(1, 24), blobMat);
blob.rotation.x = -Math.PI/2; blob.renderOrder = 2;
```
CircleGeometry uv: centered 0..1? CircleGeometry uvs are in [0,1] mapped from bounding square ✓ center 0.5 ✓.

Scale blob: blob.scale.set(2.4, 1.3, 1) — but after rotation.x, local y→world z... scale applied in local space: local X (length) 2.4, local Y (width) 1.3 ✓ then rotate by heading: blob.rotation order — set blob.rotation.set(-π/2, 0, -hdg)? Rotation about world Y after X-rotation: use rotation order 'YXZ'... Simpler: put blob in a group? Or set blob.rotation.order='YXZ'; blob.rotation.y = hdg? Hmm — with rotation.x=-π/2 applied... For order 'YXZ': R = Ry Rx Rz: first X rotates circle flat, then Y yaw ✓. So blob.rotation.order = 'YXZ'; blob.rotation.set(-Math.PI/2, hdg? ... wait yaw about world Y of the flattened disc: R = Ry(hdg) * Rx(-π/2) ✓ flattens then yaws ✓. But boat hdg rotation.y=hdg maps local +X to (cos hdg, 0, -sin hdg)... blob local +X after Rx(-π/2): X stays X, then Ry(hdg) → same mapping ✓ consistent with boat ✓. So blob.rotation.set(-Math.PI/2, hdg, 0) with order YXZ — wait rotation.set(x,y,z) keeps order property; set order first then set ✓.

Position: (bx, heightAt(bx,bz,t)+0.06, bz).

**Island group** also receives... set terrain.receiveShadow = true; terrain.castShadow = true.

**Water renders after sky** (renderOrder -10 sky first) ✓ default order otherwise by depth.

**Double-check `renderer.setAnimationLoop` + controls import** ✓.

**Resize:**

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

**Expose camera exactly** — set position (35,12,35), controls.target (0,2,0), controls.update() once → camera.lookAt handled ✓.

Alright — also double check **water wave directions**: with dir (dx,dy) in xz-plane: phase = k*(dx*x + dy*z) ✓ JS matches.

**Numbers formatting**: n() toFixed(6) — for q*a*dx etc ✓.

**MAX_AMP uniform** ✓.

Let me also reconsider water fragment normal epsilon: e=0.55 vs shortest wavelength 4.2 (k=1.5): sampling height diff over 0.55 underestimates short-wave slope → short waves get soft normals — good (anti-alias).

**Micro ripple frequencies**: p.x*1.9 etc — wavelength ~3.3 — with ripFade exp(-dcam*0.018): at 50 units → 0.4; at 150 → 0.067 ✓.

**Specular exponent 420** — sharp glints ✓ plus 60 broad.

**Check `uSunColor` on water = (1.0,0.62,0.38)** ✓ warm glints.

Now, **is there anything about "boat may drift slowly"** — ✓ lissajous.

**Boat meshes castShadow** — traverse boat group set castShadow=true (sails too ✓).

**Leaves update cost** 48 instances ✓.

**Now think about `__ready` & first frame** ✓.

**One concern: fog on island with MeshStandardMaterial + vertexColors — fine.**

**Ocean segments 256** → PlaneGeometry(400,400,256,256) = 66049 verts ✓.

**Check that island terrain doesn't poke above water oddly at far rings**: at t>1.8 depth -7 → below ✓. Geometry extends to r=34; water covers ✓.

**Palm leaf instance colors:** use setColorAt with Color().setHSL? setHSL(h,s,l) — HSL in sRGB? Color.setHSL works in... setHSL sets in working color space? In newer three, setHSL(h,s,l, colorSpace=ColorManagement.workingColorSpace)?? Hmm — setHSL default color space is the working (linear) space I think... Actually `setHSL( h, s, l, colorSpace = ColorManagement.workingColorSpace )` — yes default working (linear-srgb) — fine either way, I'll use explicit setRGB greens with slight variation:

```ts
const g = 0.5 + rand(seed*5+j*3)*0.5;
col.setRGB(0.10 + 0.08*rand(...), 0.26*g+0.12, 0.05+0.04*rand(...));
```
Hmm simpler: 
```
const hue = rand(seed*3.3+j*7.7);
col.setRGB(0.10+0.10*hue, 0.24+0.14*hue, 0.05+0.05*(1-hue));
```
Multiply by material color white ✓. Leaves might look flat dark — add slight yellow-green: (0.22,0.38,0.08)-ish... At dusk lighting they'll be moody anyway. Use base range r 0.12-0.22, g 0.30-0.48, b 0.06-0.12.

**Check leaves DoubleSide + shadows** — shadow side culling... fine.

**Trunks**: MeshStandardMaterial with flatShading? smooth ✓.

Also **trunk color variation** per palm? single material fine.

**Now write SKY_FRAG fully:**

```glsl
varying vec3 vDir;
uniform vec3 uSunDir;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform vec3 uSunTint;
uniform vec3 uHaze;
uniform float uTime;

float hash21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise2(vec2 p){
  vec2 i = floor(p); vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm2(vec2 p){
  float s = 0.0; float a = 0.5;
  for (int i = 0; i < 4; i++) { s += a * vnoise2(p); p = p * 2.13 + 17.7; a *= 0.5; }
  return s;
}

void main() {
  vec3 d = normalize(vDir);
  float up = clamp(d.y, -1.0, 1.0);
  float grad = pow(1.0 - max(up, 0.0), 1.7);
  vec3 col = mix(uZenith, uHorizon, grad);
  col = mix(col, uHaze, smoothstep(0.02, -0.18, up)); // below horizon → sea haze
  float cosT = dot(d, uSunDir);
  // clouds
  if (up > 0.015) {
    vec2 cuv = d.xz / (up + 0.14);
    cuv = cuv * 0.55 + vec2(uTime * 0.010, uTime * 0.004);
    float f = fbm2(cuv);
    float cl = smoothstep(0.52, 0.74, f) * smoothstep(0.015, 0.14, up);
    vec3 cc = mix(vec3(0.98, 0.96, 0.94), vec3(1.05, 0.75, 0.55), pow(max(cosT, 0.0), 4.0));
    col = mix(col, cc, cl * 0.45);
  }
  // sun glow + disc
  col += uSunTint * pow(max(cosT, 0.0), 10.0) * 0.35;
  col += uSunTint * pow(max(cosT, 0.0), 90.0) * 0.9;
  col += vec3(1.0, 0.85, 0.65) * smoothstep(0.99962, 0.99982, cosT) * 14.0;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Cloud `cc` values >1 for sun-lit ✓ tone mapped.

Hmm `cuv = d.xz/(up+0.14)` — near horizon up→0 → cuv huge → noise aliasing far away... clouds near horizon get compressed — multiply by smoothstep fade ✓ (cl has smoothstep(0.015,0.14,up) → fades near horizon ✓). At up=0.14, cuv scale d.xz/0.28 ≈ 3.5×dir — noise feature size... fbm with p*0.55 → features ~ few units in cuv → angular size fine.

**Water uses uTime for cloud?** no.

**Now the WATER_FRAG assembled:**

```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform float uMaxA;
varying vec3 vWorldPosition;
#include <fog_pars_fragment>

${WAVE_HEIGHT_GLSL}

float hash21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise2(vec2 p){ ...same... }
float fbm2(vec2 p){ ...same... }

float coastRadius(float ang) {
  float R = 18.5 + 1.6 * sin(3.0 * ang + 1.7) + 1.1 * sin(5.0 * ang - 0.6);
  float da = ang - 0.8622;
  da = atan(sin(da), cos(da));
  float bay = exp(-da * da * 2.0);
  return R * (1.0 - 0.42 * bay);
}

void main() {
  vec2 p = vWorldPosition.xz;
  float e = 0.55;
  float h0 = waveHeight(p, uTime);
  float hx = waveHeight(p + vec2(e, 0.0), uTime);
  float hz = waveHeight(p + vec2(0.0, e), uTime);
  vec3 N = normalize(vec3(-(hx - h0) / e, 1.0, -(hz - h0) / e));
  vec3 V = normalize(cameraPosition - vWorldPosition);
  float dcam = length(cameraPosition - vWorldPosition);

  float ripFade = exp(-dcam * 0.016);
  float r1 = sin(p.x * 1.9 + p.y * 1.4 + uTime * 2.1);
  float r2 = sin(p.x * 0.8 - p.y * 2.3 - uTime * 1.6);
  float r3 = sin((p.x + p.y) * 3.1 - uTime * 2.8);
  N.x += (0.5 * r1 + 0.3 * r2 + 0.2 * r3) * 0.055 * ripFade;
  N.z += (0.5 * r1 - 0.4 * r2 + 0.35 * r3) * 0.055 * ripFade;
  N = normalize(N);

  float dIsl = length(p);
  float ang = atan(p.y, p.x);
  float coast = coastRadius(ang);
  float shore = smoothstep(coast + 8.0, coast - 0.5, dIsl);
  vec3 base = mix(uDeep, uShallow, shore * 0.9);

  float hn = h0 / uMaxA;
  vec3 ssn = normalize(vec3(uSunDir.x, 0.0, uSunDir.z));
  float sss = pow(max(dot(V, -ssn), 0.0), 3.0) * smoothstep(0.1, 0.9, hn);
  base += uShallow * sss * 0.30;

  float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
  vec3 R = reflect(-V, N);
  vec3 sky = mix(uHorizon, uZenith, pow(clamp(R.y, 0.0, 1.0), 0.55));
  float glare = pow(max(dot(R, uSunDir), 0.0), 90.0);

  vec3 col = mix(base, sky, fres);

  vec3 H = normalize(uSunDir + V);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 420.0) * 3.2 + pow(ndh, 64.0) * 0.30;
  col += uSunColor * (spec + glare * 1.4);

  float fn = fbm2(p * 0.55 + vec2(uTime * 0.22, -uTime * 0.17));
  float crest = smoothstep(0.66, 0.95, hn * 0.5 + 0.5 + (fn - 0.5) * 0.30);
  float band = smoothstep(coast + 2.6, coast + 0.4, dIsl) * smoothstep(coast - 2.0, coast - 0.3, dIsl);
  float shoreFoam = band * smoothstep(0.34, 0.62, fn);
  float foam = clamp(crest * 0.55 + shoreFoam, 0.0, 1.0);
  col = mix(col, vec3(0.72, 0.80, 0.84), foam * 0.85);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
```

Check `smoothstep(coast + 8.0, coast - 0.5, dIsl)` — GLSL smoothstep with edge0 > edge1: undefined-ish? GLSL spec: results undefined if edge0 ≥ edge1! Many GPUs handle reversed, but NOT guaranteed. Must avoid: use `1.0 - smoothstep(coast - 0.5, coast + 8.0, dIsl)` ✓. Similarly `smoothstep(coast + 2.6, coast + 0.4, dIsl)` → `1.0 - smoothstep(coast + 0.4, coast + 2.6, dIsl)` ✓. Check my JS smoothstep helper handles a>b? (x-a)/(b-a) with b<a → t flips → works mathematically but I'll use explicit forms in GLSL and be careful in JS (I control usage).

Also water vertex — no smoothstep.

**Sky `smoothstep(0.99962, 0.99982, cosT)`** ✓ increasing.

Also in sky: `smoothstep(0.015, 0.14, up)` ✓; `smoothstep(0.02, -0.18, up)` reversed → rewrite `1.0 - smoothstep(-0.18, 0.02, up)`... wait I want haze when up < 0.02: factor = 1-smoothstep(-0.18, 0.02, up)? At up=0.02→1-smoothstep=1-1=0 ✓; at up=-0.18 → 1-0=1 ✓ full haze below ✓. So `col = mix(col, uHaze, 1.0 - smoothstep(-0.18, 0.02, up));` ✓.

**JS smoothstep** — implement standard (assumes a<b) and only call with a<b ✓.

**Boat update function** also moves blob ✓.

**Island terrain normals & color loop** — write it.

**Check palm count ≥5** ✓ 6 expected. If search yields <6 (unlikely), leaves still ≥30 if ≥4 palms... 6*8=48; if 5 → 40 ✓; ensure at least... add fallback: if chosen.length < 5, relax height filter to y>1.2 and accept. I'll implement two-pass.

Let me write `pickPalmSpots(minH)` with two attempts.

**Trunk top for leaf attach** — top = curve.getPoint(1) ✓.

Now **check the leaf pitch sign**: leaf along +X with droop -Y. pitch rotation about +Z by θ maps +X toward +Y → raises tip ✓ θ ∈ [0.1, 0.6].

Yaw rotates around Y ✓.

**Instanced mesh count** = leafData.length ✓.

**Set leaves.instanceMatrix.setUsage(DynamicDrawUsage)** ✓.

**Also initial matrices set before first render** — updateLeaves(0) called in loop before render ✓ but also set once at build ✓ (loop handles).

**Test hooks** — after everything ✓.

**Check three's `SphereGeometry(700, 32, 16)`** with BackSide ✓.

**scene.background** — set to horizon color as fallback: `scene.background = new THREE.Color(0.7,0.73,0.8)`? With dome covering everything, unnecessary but harmless. Skip (dome covers).

Hmm — one risk: dome radius 700 but camera.far=1500 ✓; ocean max dist from camera ~332 ✓; fog hides ✓.

**Shadow: palm leaves InstancedMesh castShadow** ✓ three supports instanced shadows.

**Performance**: shadow map renders whole scene each frame (leaves move) — 66k water verts in shadow pass? Water castShadow=false ✓ skip. Island 13k, trunks, boat small ✓.

**Now check `mergeVertices` typing** — returns BufferGeometry ✓.

**Hull colors**: white (0.78,0.80,0.84) linear bright-ish; red (0.42,0.07,0.05).

Let me also give hull **slight clearcoat?** MeshStandardMaterial fine, roughness 0.5, metalness 0.

Also **deck receiveShadow** true (mast/cabin shadows) — set all boat meshes receiveShadow = true too? Spec says cast; receiving also fine. Set receiveShadow true on deck/cabin/hull for self-shadowing niceness. OK.

**Mast**: CylinderGeometry(0.045, 0.06, 3.5, 10) position (0.5, 0.38+1.75, 0) = (0.5, 2.13, 0). Top at 3.88.

Boom: CylinderGeometry(0.035, 0.035, 1.7, 8), rotation.z = π/2, position (-0.35, 0.92, 0) → spans x -1.2..0.5 ✓.

Mainsail: A=(0.46, 0.98, 0.02), B=(0.46, 3.8, 0.02), C=(-1.25, 1.02, 0.02), billow +0.30.
Jib: A=(1.78, 0.62, 0.02), B=(0.55, 3.74, 0.02), C=(0.95, 0.9, 0.02), billow +0.22.

Wait jib tack at bow (1.78) — hull bow tip at x=1.9 at deck level? Hull top y=0.475+0.2 lift at bow... bow point at y≈0.68, x=1.9. Tack (1.78, 0.62) sits right at bow ✓.

Flag at mast top: small triangle verts (0.5,3.86),(0.05,3.80),(0.5,3.7)? geometry custom: positions [0.5,3.88,0, 0.08,3.82,0, 0.5,3.74,0], single triangle DoubleSide red. Add slight animation? skip.

Rudder: Box(0.06,0.55,0.3) at (-1.82,-0.15,0) — stern at u=-1: fU=0.30 → half width 0.75*0.30*fV... rudder pokes below hull ✓ visible bit.

Also **small dodger/pulpit**? skip — enough.

**Boat group children**: hull, deck, cabin, mast, boom, mainSail, jib, flag, rudder = 9 meshes ✓ ≥3.

**Cabin**: CylinderGeometry(0.42, 0.42, 1.15, 18) rotation.z=π/2 → axis along X; position (-0.45, 0.42, 0). Half-buried in deck ✓ rounded top ✓ white.

Wait cylinder axis along X after rotation.z=π/2: cylinder's Y-axis maps to X ✓ length 1.15 along X spans -1.025..0.125 around -0.45 ✓.

**Deck**: Box(2.7, 0.08, 0.85) at (0.05, 0.40, 0) — check fit: u max = 1.4/1.9=0.74 → fU=(1-0.545)^0.55=0.64; hull half-width at deck v=(0.44+0.475)/0.95=0.96: fV=0.32+0.68*0.97=0.98 → 0.75*0.64*0.98=0.47 ≥ deck half 0.425 ✓ ok.

Deck y 0.40, hull top edge y=0.475 → deck 0.075 below gunwale ✓.

**Boat materials list** done above.

**One more check — `heightAt` used by boat at bay; ocean uTime same `elapsed` ✓.**

**Let me also expose `__ocean.heightAt` as arrow capturing same function** ✓.

Potential test: "heightAt returns displacement the shader applies" — they may sample __ocean.heightAt and compare with rendered pixel? Can't easily. Just ensure internal consistency ✓.

**Time source**: `time()` returns `elapsed` which equals waterUniforms.uTime.value ✓.

**Now, is `elapsed` == shader time exactly?** We set uniform = elapsed each frame before render ✓.

**dt clamp**: if tab inactive, dt big → clamp 0.05 prevents jumps ✓ but then elapsed lags wall-clock — fine.

Alright — also **hemisphere light + bounce**: 

```ts
const hemi = new THREE.HemisphereLight(new THREE.Color(0.45,0.58,0.82), new THREE.Color(0.30,0.26,0.20), 0.9);
const bounce = new THREE.DirectionalLight(new THREE.Color(1.0,0.65,0.45), 0.55);
bounce.position.set(60, 35, 75); // from camera-ish side
```
No shadow ✓.

**Sun exposure/toning** — can't preview; values reasonable.

**Island grass might look too dark at dusk** — hemi helps.

Also maybe add **subtle emissive to sails** (0.30,0.18,0.10)*0.35? Emissive on MeshStandardMaterial: `emissive` color × intensity. Set emissive new Color(0.30,0.16,0.09), emissiveIntensity 0.5 → warm glow faking translucency ✓. Do same mild on leaves? No.

**Beach sand** — also make a subtle "wet sand" darker ring ✓ via color function.

**Check island vertex colors with vertexColors material: colors are linear ✓.**

Let me now also handle **`controls`** — include OrbitControls:

```ts
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 2, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 8; controls.maxDistance = 220;
controls.update();
```
Camera stays ✓.

Hmm — controls + setAnimationLoop ✓.

Edge: OrbitControls captures wheel — fine.

**Write the final file now.** Also remember strict TS: type callbacks, avoid unused imports. `mergeVertices` used ✓, OrbitControls used ✓.

One more consideration — **`THREE.UniformsUtils.merge` types**: `UniformsUtils.merge<T>(uniforms: T): T` — passing array of two objects — T inferred as array? Actually signature: `static merge<T>(uniforms: T[]): T & any`? Let me recall three's d.ts: `merge<T>( uniforms: T ): T` where T is object... In three types: `UniformsUtils: { merge<T extends { [key: string]: IUniform }>(uniforms: T[]): T; ... }`? Hmm. Historically: `merge(uniforms: any): any`. Newer @types (three ships its own types now): `static merge<T>(uniforms: T[]): T & { [key: string]: IUniform }`? I'm not 100% sure. To be safe: 

```ts
const waterUniforms = THREE.UniformsUtils.merge([
  THREE.UniformsLib['fog'],
  { uTime: { value: 0 }, ... },
]) as { [k: string]: THREE.IUniform };
```
If merge's generic returns that anyway, cast harmless. If merge param type mismatches array... If signature is `merge<T>(uniforms: T): T` (single object not array)?? Older three types: `export function merge<T>(uniforms: T): T;`? Hmm, three's actual JS accepts array. Types (r150+ src): `merge<T>( uniforms: T ): T` — wait that seems wrong but let me think... In three source: `function mergeUniforms( uniforms ) { const merged = {}; for ( let u = 0; u < uniforms.length; u ++ ) {...} }` and exported as `merge: mergeUniforms`. Types file (three/src/renderers/shaders/UniformsUtils.d.ts? or in @types)... Modern three (r160+) ships types: UniformsUtils.d.ts: `export const UniformsUtils: { clone<T>(uniforms: T): T; merge<T>(uniforms: T[]): T; };`? I believe merge takes array. To be maximally safe, avoid depending on exact typing:

```ts
const fogUniforms = THREE.UniformsLib['fog'] as Record<string, THREE.IUniform>;
const customUniforms: Record<string, THREE.IUniform> = { uTime: { value: 0 }, ... };
const waterUniforms = THREE.UniformsUtils.merge([fogUniforms, customUniforms]) as Record<string, THREE.IUniform>;
```
If merge is typed `(uniforms: T) => T` with T=array → returns array-typed → cast to Record fails?? Cast via `as unknown as Record<...>`. Hmm — actually if T inferred as array type, return is that array type; casting array to Record via `as unknown as` works. But if runtime merge returns object ✓. I'll do `as unknown as Record<string, THREE.IUniform>` — compiles regardless. Hmm wait, but if typed as merge<T>(uniforms: T): T with T = array, then `waterUniforms.uTime` wouldn't exist on array type — my cast fixes compile ✓ runtime is object ✓.

Actually, let me sidestep entirely: manually clone fog uniforms:

```ts
const waterUniforms: Record<string, THREE.IUniform> = {
  ...THREE.UniformsUtils.clone(THREE.UniformsLib['fog']),
  uTime: { value: 0 },
  ...
};
```
clone<T>(uniforms: T): T — T = typeof fog lib = `{ [k:string]: IUniform }` ✓ returns same type ✓ spread into my Record ✓. Clean, no merge typing issues. Use clone. ✓

Then `new THREE.ShaderMaterial({ uniforms: waterUniforms, ... })` — ShaderMaterial uniforms param type `{ [uniform: string]: IUniform }` ✓ Record compatible ✓.

Access: `(waterUniforms['uTime'] as THREE.IUniform).value = elapsed;` — IUniform.value is any ✓ so `waterUniforms.uTime.value` — indexing Record with dot? Record<string, IUniform> allows dot access? TS: dot access on index-signature type is allowed ✓ (noPropertyAccessFromIndexSignature is off unless enabled; strict doesn't enable it) ✓.

**Type for leaves update temp objects** — declare at module scope ✓.

**InstancedMesh setColorAt** — before first render; then `if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;` ✓.

**Check `renderer.domElement` styles** — canvas display block; body margin 0 via... no other HTML; add `document.body.style.margin = '0'`? Renderer canvas is inline by default → small gap; set canvas style display block + position fixed? Just set `renderer.domElement.style.display = 'block';` and body margin default 8px → canvas offset... Set `document.body.style.margin='0'; document.body.style.overflow='hidden';` ✓.

**Also `overflow hidden`** ✓.

Now finalize numbers for island color function & write everything.

Also — **palm spot y**: islandHeight includes detail noise; palm base embedded -0.4 ✓.

**Leaves at trunk top y** — top.y ≈ spot.y - 0.4 + height ✓.

Let me also compute **leaf total**: 6 palms × 8 = 48 ✓ ≥30.

**Potential problem: palms too close to water edge** — y>1.7 ensures above beach ✓.

**Now write the code.** I'll write it in a logical order with comments. Also add a few `console`-free logs? none.

Let me draft:

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

/* ============================== config ============================== */
// waves...
```

Also I realize I should double check **`frames.normals[i]` indexing**: computeFrenetFrames(segments, closed) returns arrays of length segments+1 ✓.

**CatmullRomCurve3.getPoint(s)** ✓.

**Check trunk radius sign / frames**: fine.

**Check `curve.computeFrenetFrames` exists on Curve** ✓.

Now boat drift: bx = 12 + Math.sin(elapsed*0.05 + 2.0) * 1.1; bz = 14 + Math.cos(elapsed*0.041) * 1.1 — speed very slow ✓ "drift slowly" ✓.

hdg = 2.0 + 0.05*Math.sin(elapsed*0.09+0.7).

**updateBoat**:

```ts
const boatBase = { x: 12, z: 14 };
function updateBoat(t: number) {
  const bx = boatBase.x + Math.sin(t * 0.05 + 2.0) * 1.1;
  const bz = boatBase.z + Math.cos(t * 0.041) * 1.1;
  const h = heightAt(bx, bz, t);
  const hdg = 2.0 + 0.05 * Math.sin(t * 0.09 + 0.7);
  boat.position.set(bx, h + 0.2, bz);
  const fx = Math.cos(hdg), fz = -Math.sin(hdg);
  const sx = Math.sin(hdg), sz = Math.cos(hdg);
  const AL = 1.6, AS = 0.8;
  const hF = heightAt(bx + fx * AL, bz + fz * AL, t);
  const hB = heightAt(bx - fx * AL, bz - fz * AL, t);
  const hS = heightAt(bx + sx * AS, bz + sz * AS, t);
  const hP = heightAt(bx - sx * AS, bz - sz * AS, t);
  const pitch = Math.atan2(hF - hB, 2 * AL) + 0.02 * Math.sin(t * 0.6 + 1.2);
  const roll = Math.atan2(hP - hS, 2 * AS) + 0.035 * Math.sin(t * 0.83) + 0.02 * Math.sin(t * 1.7 + 0.5);
  boat.rotation.set(roll, hdg, pitch); // order YXZ set at build
  blob.position.set(bx, h + 0.07, bz);
  blob.rotation.set(-Math.PI / 2, hdg, 0);
}
```

Wait — verify world mapping of local +Z under rotation.y=hdg with order YXZ: R = Ry(hdg)Rx Rz... for the *direction* vectors we care about yaw mostly: local +X → (cos hdg, 0, -sin hdg) ✓ = (fx, 0, fz) ✓ matches. local +Z → (sin hdg, 0, cos hdg) ✓ = (sx, 0, sz) ✓.

Roll sign: rotation.x = roll; roll>0 tilts top toward local +Z = side S. If hS > hP (water high on S side), boat should tilt top toward -S → roll < 0 → roll = atan2(hP - hS, ...) ✓ as written ✓.

Pitch: rotation.z = pitch; pitch>0 → +X (bow) up ✓; hF>hB → bow in higher water → bow up → positive ✓ atan2(hF-hB) ✓.

**blob rotation with order**: blob.rotation.order = 'YXZ' set once; rotation.set(-π/2, hdg, 0) → R = Ry(hdg)Rx(-π/2)Rz(0) ✓ flatten then yaw ✓.

Hmm wait — does yaw direction match boat? Boat local +X → world (cos, 0, -sin) = (fx, fz). Blob local +X after Rx(-π/2): (1,0,0) unchanged; after Ry(hdg): (cos hdg, 0, -sin hdg) ✓ same ✓ blob long axis along boat ✓.

**updateLeaves**:

```ts
const _e = new THREE.Euler();
const _q1 = new THREE.Quaternion();
const _q2 = new THREE.Quaternion();
const _m4 = new THREE.Matrix4();
const _v3 = new THREE.Vector3();
const _s3 = new THREE.Vector3();

function updateLeaves(t: number) {
  const gust = 0.75 + 0.45 * Math.sin(t * 0.21) * Math.sin(t * 0.093 + 2.2);
  for (let i = 0; i < leafData.length; i++) {
    const L = leafData[i];
    const w1 = Math.sin(t * 1.5 + L.phase);
    const w2 = Math.sin(t * 2.7 + L.phase * 1.71 + 1.3);
    const swayZ = (0.06 * w1 + 0.025 * w2) * gust;
    const swayX = (0.05 * Math.sin(t * 1.15 + L.phase * 0.8) + 0.02 * w2) * gust;
    _e.set(0, L.yaw, L.pitch + swayZ * 0.6, 'YZX'); // hmm
```

Simpler: incorporate sway into base euler: _e.set(swayX*0.5, L.yaw, L.pitch + swayZ, 'YZX') — order YZX: R=Ry Rz Rx — swayX about local X applied first (innermost) then pitch then yaw — close enough for small sway ✓. Then:

```ts
    _q1.setFromEuler(_e);
    _v3.set(L.px, L.py, L.pz);
    _s3.setScalar(L.scale);
    _m4.compose(_v3, _q1, _s3);
    leaves.setMatrixAt(i, _m4);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```

Euler with order 'YZX': set(x, y, z, 'YZX') ✓ R = Ry(y) Rz(z) Rx(x) ✓.

**Now island build code**:

```ts
function buildIsland(): { group: THREE.Group, terrain: THREE.Mesh } {
  const RINGS = 72, SEGS = 150, RMAX = 34;
  const vertsPerRing = SEGS + 1;
  const count = (RINGS + 1) * vertsPerRing;
  const pos = new Float32Array(count * 3);
  let ptr = 0;
  for (let i = 0; i <= RINGS; i++) {
    const r = RMAX * (i / RINGS);
    for (let j = 0; j <= SEGS; j++) {
      const a = (j / SEGS) * Math.PI * 2;
      const x = Math.cos(a) * r, z = Math.sin(a) * r;
      pos[ptr++] = x; pos[ptr++] = islandHeight(x, z); pos[ptr++] = z;
    }
  }
  const idx: number[] = [];
  for (let i = 0; i < RINGS; i++) for (let j = 0; j < SEGS; j++) {
    const a = i * vertsPerRing + j;
    const b = a + 1;
    const c = a + vertsPerRing;
    const d = c + 1;
    idx.push(a, b, c, b, d, c);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  // colors
  const nor = geo.attributes.normal;
  const col = new Float32Array(count * 3);
  ... color per vertex ...
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.97, metalness: 0 });
  const terrain = new THREE.Mesh(geo, mat);
  terrain.receiveShadow = true;
  terrain.castShadow = true;
  return { group..., terrain };
}
```

Color loop:

```ts
const sandWet = new THREE.Color(0.44, 0.37, 0.27);
const sandDry = new THREE.Color(0.72, 0.64, 0.46);
const grassA = new THREE.Color(0.13, 0.30, 0.08);
const grassB = new THREE.Color(0.26, 0.40, 0.12);
const rockC = new THREE.Color(0.34, 0.31, 0.28);
const underC = new THREE.Color(0.16, 0.24, 0.20);
const tmp = new THREE.Color();
for (i...) {
  x,y,z from pos; n = nor.getY(i); slope = 1 - Math.min(1, Math.max(0, n)); // n normalized ✓
  const n1 = fbm2(x * 0.5 + 31.7, z * 0.5 + 13.1, 3);
  const n2 = fbm2(x * 0.11 + 7.3, z * 0.11 + 19.2, 2);
  tmp.copy(sandWet).lerp(sandDry, smoothstep(0.05, 1.1, y + (n1 - 0.5) * 0.6));
  const gm = smoothstep(1.1, 2.4, y + (n1 - 0.5) * 1.3) * (1 - smoothstep(0.32, 0.6, slope));
  tmp.lerp(_g.copy(grassA).lerp(grassB, n2), gm);
  const rm = smoothstep(0.42, 0.7, slope) * smoothstep(-0.2, 0.8, y);
  tmp.lerp(_r.copy(rockC).multiplyScalar(0.75 + 0.5 * n1), rm);
  const uw = smoothstep(0.15, -1.6, y); // reversed! use 1 - smoothstep(-1.6, 0.15, y)
  tmp.lerp(_u.copy(underC).multiplyScalar(0.8 + 0.4 * n1), uw);
  col[...] = tmp.r etc.
}
```

Careful reversed smoothstep — define JS smoothstep to handle reversed gracefully? Standard formula with a>b: t=(x-a)/(b-a); clamp; works as decreasing ✓ mathematically fine for any a≠b. My GLSL concern doesn't apply to JS. I'll keep JS smoothstep generic ✓.

**fbm2 ranges**: vnoise ∈[0,1] (hash [0,1)) → fbm normalized ∈[0,1] ✓.

**Palm spots y range [1.7, 6.0]** — peak ~9-11 center; palms mid-slope ✓.

**Now the Sky dome, lights, fog, everything.**

Fog: `scene.fog = new THREE.Fog(new THREE.Color(0.60, 0.66, 0.74), 70, 250);` Hmm fog color vs sky horizon (0.72,0.75,0.82): make fog slightly darker/cooler to sit below sky: (0.62,0.68,0.76). uHaze for dome = fog color ✓ consistent horizon.

Actually dome horizon band = uHorizon (0.72,0.75,0.82); fog (0.62,0.68,0.76) — at the horizon line, water (fogged) → 0.62-0.76 vs sky 0.72-0.82 — slight mismatch visible? The transition water→sky happens at fog-saturated distance; colors within ~0.1 — acceptable, or make them equal. Let me set fog color = (0.68, 0.72, 0.79) and uHaze = same ✓ close enough with gradient.

**Exposure 1.15.**

Let me reconsider water deep color at dusk: (0.012,0.075,0.125) → ACES → dark teal-blue ✓.

Shallow (0.05,0.35,0.38) turquoise ✓.

**Sun through clouds?** no.

OK — also **`__leaves` sway must be visible in screenshots over time** ✓.

**Double-check `renderer.setAnimationLoop` callback signature** (time) — ignore param, use clock ✓.

**Check `camera.updateProjectionMatrix` after aspect** ✓.

I think the design is complete. Let me also think about **whether the water plane edge (±200) is visible above horizon**: camera eye 12; horizon at eye level; plane edge at 200-330 away appears at angle atan(12/283)≈2.4° below eye → below horizon line of dome? The dome horizon (dir.y=0) is at eye level — water edge slightly below → dome below-horizon region shows uHaze (sea haze) ✓ blends ✓.

**Fog far 250 < edge 283** ✓ fully fogged.

**Ocean segment count check** ✓ 256.

**One more: `heightAt` at large t** — precision fine.

**Now — write it all out.** Also add defensive `(window as any)` assignments.

Also note **tsc --strict**: `noImplicitAny` — my callbacks typed. `leafData` typed via interface. `palmSpots` typed. Careful with `frames.normals[i]` — typed Vector3 ✓.

`THREE.UniformsLib['fog']` — indexing with string literal ✓ type `{[key:string]: IUniform}` ✓ clone returns same ✓.

`mergeVertices(g, 1e-4)` — types: (geometry: BufferGeometry, tolerance?: number) => BufferGeometry ✓.

`geo.attributes.position as THREE.BufferAttribute` ✓ (attributes typed as BufferAttribute | InterleavedBufferAttribute | GLBufferAttribute? In recent types, `geo.attributes.position` type is `BufferAttribute | InterleavedBufferAttribute` — cast needed ✓ I cast).

`pos.getX` etc ✓.

InstancedMesh generic types fine.

`new THREE.Fog(color, near, far)` ✓.

Let me also confirm **`renderer.outputColorSpace = THREE.SRGBColorSpace`** exists in current types ✓.

**`THREE.PCFSoftShadowMap`** ✓.

Alright, also the **island should "slope into the sea"** ✓ underwater shelf.

**"sand near the water and grass or rock higher up"** ✓.

Potential runtime error: `pickPalmSpots` while loop — `best` typed `{x,z,y} | null` ✓ handle.

Let me write `findPalmSpots`:

```ts
interface PalmSpot { x: number; z: number; y: number; }
function islandHeight(...) // defined before use
function findPalmSpots(count: number): PalmSpot[] {
  const cand: PalmSpot[] = [];
  for (let pass = 0; pass < 2; pass++) {
    cand.length = 0;
    const minY = pass === 0 ? 1.8 : 1.1;
    const maxY = pass === 0 ? 6.0 : 8.0;
    for (let x = -22; x <= 22; x += 1.5) {
      for (let z = -22; z <= 22; z += 1.5) {
        const y = islandHeight(x, z);
        if (y < minY || y > maxY) continue;
        const gx = (islandHeight(x + 0.9, z) - islandHeight(x - 0.9, z)) / 1.8;
        const gz = (islandHeight(x, z + 0.9) - islandHeight(x, z - 0.9)) / 1.8;
        if (Math.hypot(gx, gz) < 0.6) cand.push({ x, z, y });
      }
    }
    if (cand.length >= count) break;
  }
  if (cand.length === 0) return [];
  const chosen: PalmSpot[] = [];
  let startIdx = Math.floor(cand.length * 0.37);
  chosen.push(cand[startIdx]);
  while (chosen.length < Math.min(count, cand.length)) {
    let best: PalmSpot | null = null;
    let bestD = -1;
    for (const c of cand) {
      let dmin = Infinity;
      for (const ch of chosen) {
        const dx = c.x - ch.x, dz = c.z - ch.z;
        const d = dx * dx + dz * dz;
        if (d < dmin) dmin = d;
      }
      if (dmin > bestD) { bestD = dmin; best = c; }
    }
    if (!best) break;
    chosen.push(best);
  }
  return chosen;
}
```

Wait — pass logic: if pass0 yields ≥count use; else pass1 relaxes ✓. But cand accumulates... reset ✓.

Edge: chosen could include duplicates if best === some chosen (dmin=0 but bestD picks max... if all remaining have dmin < bestD... fine, best maximizes min distance so no dup unless all dups... acceptable).

**Trunk build** — write:

```ts
const trunkMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(0.30, 0.21, 0.13), roughness: 0.95 });

function buildPalm(spot: PalmSpot, seed: number): { group: THREE.Group; top: THREE.Vector3 } {
  const height = 3.8 + 1.9 * rand(seed * 1.7 + 0.3);
  const leanA = rand(seed * 2.3 + 1.1) * Math.PI * 2;
  const lean = 0.7 + 1.1 * rand(seed * 3.1 + 2.9);
  const pts: THREE.Vector3[] = [];
  const NP = 6;
  for (let i = 0; i <= NP; i++) {
    const s = i / NP;
    const la = leanA + s * 0.7;
    const b = Math.pow(s, 1.9) * lean;
    pts.push(new THREE.Vector3(
      spot.x + Math.cos(la) * b,
      spot.y - 0.4 + height * s,
      spot.z + Math.sin(la) * b,
    ));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const TS = 18, RS = 8;
  const frames = curve.computeFrenetFrames(TS, false);
  const posArr: number[] = [];
  const idxArr: number[] = [];
  for (let i = 0; i <= TS; i++) {
    const s = i / TS;
    const P = curve.getPoint(s);
    const N = frames.normals[i];
    const B = frames.binormals[i];
    let r = 0.19 * (1 - s) + 0.10 * s;
    r *= 1 + 0.045 * Math.sin(s * Math.PI * 2 * 9 + seed) * (1 - 0.5 * s);
    if (s > 0.85) r *= 1 + 0.5 * (s - 0.85) / 0.15;
    for (let j = 0; j < RS; j++) {
      const a = (j / RS) * Math.PI * 2;
      const ca = Math.cos(a) * r, sa = Math.sin(a) * r;
      posArr.push(
        P.x + N.x * ca + B.x * sa,
        P.y + N.y * ca + B.y * sa,
        P.z + N.z * ca + B.z * sa,
      );
    }
  }
  for (let i = 0; i < TS; i++) {
    for (let j = 0; j < RS; j++) {
      const a = i * RS + j;
      const b = i * RS + ((j + 1) % RS);
      const c = (i + 1) * RS + j;
      const d = (i + 1) * RS + ((j + 1) % RS);
      idxArr.push(a, b, c, b, d, c);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(posArr, 3));
  g.setIndex(idxArr);
  g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, trunkMat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  const group = new THREE.Group();
  group.add(mesh);
  return { group, top: curve.getPoint(1) };
}
```

Check winding (a,b,c): earlier derived (a,b,c) & (b,d,c) outward with a=(i,j), b=(i,j+1), c=(i+1,j), d=(i+1,j+1) ✓ matches.

**Leaves geometry & instanced mesh:**

```ts
function buildLeafGeometry(): THREE.BufferGeometry { ... as above ... }

const leafGeo = buildLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, side: THREE.DoubleSide });
const leafCount = palmSpots.length * 8;
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafCount);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.frustumCulled = false; // instances spread; bounding sphere of base geo wrong
```
InstancedMesh culling uses geometry bounding sphere × instances? It computes... InstancedMesh has computeBoundingSphere covering instances ✓ but matrices change per frame — culling might mis-cull when swaying? Sway small; but initial boundingSphere computed from... call `leaves.computeBoundingSphere()` after setting matrices? It uses instanceMatrix ✓. Set frustumCulled=false to be safe ✓ (always visible anyway).

**setColorAt** loop ✓.

**Coconuts** as planned.

**Now assemble scene additions:**

```ts
const islandGroup = new THREE.Group();
scene.add(islandGroup);
islandGroup.add(terrain);
for palms: islandGroup.add(palm.group)
islandGroup.add(leaves); is group ok? __leaves exposed separately anyway ✓
islandGroup.add(cocos);
```

**Boat:**

```ts
const boat = new THREE.Group();
boat.rotation.order = 'YXZ';
build parts, add
boat.traverse(o => { if ((o as Mesh).isMesh) { o.castShadow = true; } });
scene.add(boat);
```

Hull material with vertexColors: `new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.45, metalness: 0.05 })`.

Sail material: `new THREE.MeshStandardMaterial({ color: new THREE.Color(0.85,0.84,0.80), roughness: 0.9, side: THREE.DoubleSide, emissive: new THREE.Color(0.30,0.16,0.08), emissiveIntensity: 0.55 })`.

Hmm emissive at dusk glows warm — could look too strong; 0.35.

**Flag**: simple.

Let me count boat meshes: hull, deck, cabin, mast, boom, mainSail, jib, flag, rudder = 9 ✓.

**Now, the animation loop & hooks.** Also **initial updateLeaves(0)** before first render? Loop runs updateLeaves before render ✓.

**One more check — `leaves.count`** = leafCount ✓.

**instanceColor needsUpdate** after setColorAt ✓ (needed before first render? setColorAt creates attribute; needsUpdate flag set — three uploads on first render anyway ✓).

**Check the `blob` added to scene (not boat) ✓.**

**Also — water mesh name, boat name — not needed.**

**Final check on `__island`** — group ✓ receives shadows: terrain.receiveShadow=true ✓ (group itself N/A).

**Now, one subtle thing**: `scene.fog` affects MeshStandardMaterials ✓, and custom water via chunks ✓, sky not ✓.

**Also `blobMat` fog?** tiny near camera — set fog:false default for ShaderMaterial ✓ (fog:false default when chunks not included — ShaderMaterial default fog=false ✓).

**Sky dome & tone mapping** — includes ✓.

Let me now also sanity check the **water fragment `#include <fog_fragment>` placement AFTER colorspace** — three's fog chunk: `gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, fogFactor);` — works on whatever space gl_FragColor is in ✓ consistent with built-ins ✓.

And fogColor uniform — WebGLRenderer sets it; in recent three there's `material.fog` handling in WebGLMaterials: `refreshFogUniforms(uniforms, fog)` — `uniforms.fogColor.value.copy(fog.color)`... and color space: In r152+, I recall fog color is NOT converted (kept working/linear) and fog applied BEFORE colorspace? Let me double check chunk order in meshphysical_frag (r160):

```
#include <opaque_fragment>
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```

Yes — I'm quite sure fog comes after colorspace in modern three. And there was a PR "fog in output color space"... Actually I recall discussion: fog is applied in... hmm. Regardless — matching built-in order is the consistent choice ✓. And fog color: scene.fog color given as Color (linear working) — three may convert to output space for the uniform when `renderer.outputColorSpace` is sRGB? There IS such logic: in WebGLRenderer, `refreshFogUniforms` ... I remember `getUnlitUniformColorSpace(renderer)` used for... that's for background? For fog: in r152, "WebGLRenderer: apply fog in display space" hmm. Either way consistent across materials ✓.

OK writing final code now. Length ~600 lines. Let me be meticulous with GLSL template strings (no stray backticks, proper `${}`).

Also careful: in template literals, `${}` only where intended; GLSL has no `${` naturally ✓.

**Precision**: add `precision` not needed (three adds).

Let me write the water fragment's waveHeight generated string — note function must be defined before main ✓.

One more: **`vWorldPosition`** name — fine.

**Water material side**: FrontSide (top) ✓.

**Ocean renderOrder** default 0 ✓.

**Now — potential issue: water fragment shader compiles with `#include <fog_pars_fragment>` requiring `uniform vec3 fogColor;` etc ✓ provided by merged/clone fog uniforms ✓.**

**`fog_pars_vertex`** declares varying vFogDepth ✓; **fog_vertex** assigns ✓.

Also the vertex shader for water includes `fog_pars_vertex` — needs `USE_FOG` define — set via material.fog=true + scene.fog ✓ renderer handles.

**Write the code.**

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

/* ------------------------------------------------------------------ */
/* Waves — single source of truth shared by GLSL and JS               */
/* ------------------------------------------------------------------ */
interface Wave { dx: number; dy: number; L: number; a: number; q: number; k: number; w: number; }
const WAVE_SRC = [
  { angle: 0.26, L: 34.0, a: 0.40, q: 0.65 },
  { angle: 2.36, L: 21.0, a: 0.26, q: 0.70 },
  { angle: -1.31, L: 12.5, a: 0.15, q: 0.75 },
  { angle: -0.26, L: 7.0, a: 0.08, q: 0.80 },
  { angle: 0.96, L: 4.2, a: 0.04, q: 0.80 },
];
const WAVES: Wave[] = WAVE_SRC.map((s) => {
  const k = (Math.PI * 2) / s.L;
  return { dx: Math.cos(s.angle), dy: Math.sin(s.angle), L: s.L, a: s.a, q: s.q, k, w: Math.sqrt(9.81 * k) };
});
const MAX_AMP = WAVES.reduce((s, w) => s + w.a, 0);

function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) h += w.a * Math.sin(w.k * (w.dx * x + w.dy * z) - w.w * t);
  return h;
}

const f6 = (v: number): string => v.toFixed(6);
const WAVE_HEIGHT_GLSL = ...;
const WAVE_DISPLACE_GLSL = ...;
```

Wait — careful about wave speed direction: phase = k*dot - w*t moves in +dir ✓ fine.

Now full code. Also **noise JS** and **islandHeight**, **rand**.

Let me make sure islandHeight uses same coast formula as GLSL:

```ts
function coastRadius(a: number): number {
  const R = 18.5 + 1.6 * Math.sin(3 * a + 1.7) + 1.1 * Math.sin(5 * a - 0.6);
  let da = a - 0.8622;
  da = Math.atan2(Math.sin(da), Math.cos(da));
  const bay = Math.exp(-da * da * 2.0);
  return R * (1 - 0.42 * bay);
}

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const a = Math.atan2(z, x);
  const R = coastRadius(a);
  const t = r / R;
  if (t < 1) {
    const dome = Math.pow(1 - t * t, 1.4);
    let h = 9.2 * dome;
    h += (fbm2(x * 0.08 + 11.3, z * 0.08 + 4.7, 3) - 0.5) * 3.4 * dome;
    h += (fbm2(x * 0.33 + 2.9, z * 0.33 + 8.8, 2) - 0.5) * 0.7 * (1 - t * t);
    return h;
  }
  const u = Math.min(1, (t - 1) / 0.9);
  return -8.0 * smoothstep(0, 1, u) - 0.6 * smoothstep(0, 0.3, u);
}
```

Hmm wait — at t slightly >1, derivative continuity: inside d h/dt at t=1 → 0 ✓ outside smoothstep(0,1,u) at u=0 derivative 0 ✓ smooth ✓.

But careful: `smoothstep(0,1,u)` my JS smoothstep handles a<b ✓.

Also GLSL coastRadius must match exactly: same constants ✓.

Check island max height: center t=0: 9.2 + (fbm-0.5)*3.4 → up to ~10.9 ✓; across 2*max R... max R = 18.5+2.7=21.2 → 42 across ✓ (30-50 ✓).

Boat bay: at a=0.8622: bay=1 → R=(18.5+1.6 sin(3*0.8622+1.7)+1.1 sin(5*0.8622-0.6))*(0.58). Compute: 3*0.8622+1.7=4.287 → sin=-0.907 → 1.6*(-0.907)=-1.45; 5*0.8622-0.6=3.711 → sin=-0.544 → 1.1*(-0.544)=-0.60. R=(18.5-1.45-0.60)*0.58=16.45*0.58=9.54. Boat at r=18.44 → water ✓ deep-ish (t=1.93 → under water shelf -8) — hmm boat in "deep" bay water — fine, shallow color mask extends 8 units beyond coast → boat at coast+8.9 → just outside shallow zone — looks fine.

Palm spots: need y>1.8 — dome*9.2 with R~16-21: y=1.8 at t where 9.2(1-t²)^1.4≈1.8 → (1-t²)^1.4=0.196 → 1-t²=0.31 → t≈0.83 → r≈13-17 ✓ candidates ring exists ✓ slope <0.6 mid-slope ✓ (dome slope at t 0.7: dh/dr = 9.2*1.4*(1-t²)^0.4*(-2t)/R ≈ 9.2*1.4*0.63*(-1.4)/17 ≈ -0.67 hmm slightly steep; with noise some spots pass; relaxation pass y∈[1.1,8] ✓ should find 6 ✓).

**Also verify island doesn't swallow the boat's blob or look weird** ✓.

Now — **write everything**. I'll also double check `fbm2` normalization.

```ts
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function vnoise2(x: number, y: number): number {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi), b = hash2(xi + 1, yi), c = hash2(xi, yi + 1), d = hash2(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm2(x: number, y: number, oct: number): number {
  let amp = 0.5, fx = x, fy = y, sum = 0, norm = 0;
  for (let i = 0; i < oct; i++) {
    sum += amp * vnoise2(fx, fy);
    norm += amp;
    amp *= 0.5;
    fx = fx * 2.03 + 19.19;
    fy = fy * 2.03 + 7.31;
  }
  return sum / norm;
}
```

OK. **Now writing final answer file.** I'll structure:

1. imports
2. waves + GLSL gen + heightAt
3. noise + island functions
4. renderer/scene/camera/lights/fog
5. sky
6. ocean
7. island + palms + leaves + coconuts
8. boat + blob
9. controls, resize, loop, hooks

Let me carefully write the boat hull code and check `mergeVertices` import used ✓.

Also: hull geometry `g.attributes.position` — after BoxGeometry, typed possibly `BufferAttribute | InterleavedBufferAttribute | GLBufferAttribute`; cast `as THREE.BufferAttribute` ✓.

Colors attribute set BEFORE merge so it carries ✓.

Hull material vertexColors ✓.

**Sail geometry function** as drafted ✓ DoubleSide.

**Check jib/main don't intersect mast**: mast at x=0.5, z=0 radius 0.05; sails at z offset +0.02 plane... sail points at z≈0+billow — sail plane contains mast line? Luff at x=0.46-0.55, z 0.02 → touches mast ✓ realistic.

**Flag position** at (0.5, 3.9).

Boat overall height: mast top 3.88+0.2 offset = 4.1 above water ✓ looks right vs 3.8 length.

**Now lights:**

```ts
const SUN_DIR = new THREE.Vector3(-0.94, 0.21, -0.26).normalize();
```
normalize: len = sqrt(0.8836+0.0441+0.0676)=sqrt(0.9953)=0.9976 → (-0.942, 0.2105, -0.2606). elevation 12.1° ✓.

```ts
const sun = new THREE.DirectionalLight(new THREE.Color(1.0, 0.62, 0.38), 3.6);
sun.position.copy(SUN_DIR).multiplyScalar(230).add(new THREE.Vector3(4, 0, 6));
```
Hmm position = target + dir*230 with target (4,0,6): pos = (4-216.7, 48.4, 6-60) = (-212.7, 48.4, -54). 

```ts
sun.target.position.set(4, 0, 6);
scene.add(sun, sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -52; right 52; top 52; bottom -52; near 120; far 360;
sun.shadow.bias = -0.00015;
sun.shadow.normalBias = 0.5;
```

Distance from sun pos to target = 230 ✓; scene points within ~45 of target → depth 185..275 → near 120 far 360 ✓ covers.

Wait — shadow camera near/far are along light direction from light position ✓.

**Hemi + bounce** ✓.

**Fog** ✓.

**Camera:**

```ts
const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 1600);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```

**Controls** ✓.

Now sky mesh, water mesh, etc.

**Final loop:**

```ts
const clock = new THREE.Clock();
let waveTime = 0;
let ready = false;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms.uTime.value = waveTime;
  skyUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);
  sky.position.copy(camera.position);
  controls.update();
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
});
```

waterUniforms typed Record<string, IUniform> → `waterUniforms.uTime.value` — IUniform.value is any ✓ assignable ✓.

skyUniforms — plain object literal typed via inference: `{ uTime: { value: number }, ... }` ✓.

**Hooks** at end ✓.

**Resize** ✓.

Also `document.body` styles ✓.

Double-check **`leaves` exposed before loop** ✓.

**Potential problem**: `THREE.UniformsUtils.clone(THREE.UniformsLib['fog'])` — clone deep-clones IUniform values ✓.

**Water shader — one more look at the Gerstner displacement magnitude**: q*a: w1: 0.65*0.40=0.26; total horizontal shift ~ sum q a ≈ 0.26+0.18+0.11+0.06+0.03=0.64 max — gentle ✓ no loops ✓.

**heightAt vs displaced rendering mismatch** — negligible ✓.

Let me also think — **do I want the ocean to also receive the island's shadow?** Not required; skip.

**Check island terrain material + fog** ✓ standard.

**Check leaves' material `flatShading`?** no.

**Coconut positions** need rand deterministic ✓.

**One more requirement**: "A DirectionalLight as the sun, matching the sky's sun direction" ✓ same SUN_DIR used in sky shader uniform + light ✓.

"scene.fog" ✓ "ACESFilmic" ✓ "sRGB output" ✓.

Camera exact ✓. "keep this view" ✓ controls static.

Ocean ≥400×400 ✓, segments 256 ✓, shadow 2048 ✓.

Alright, also consider: **wave time starts at 0** — initial frame water flat-ish? sin phases at t=0 fine ✓.

**Write out the leaf geometry with correct types.**

Also **leaf material color white + instance colors** — instanceColor multiplies; ensure `leafMat.color` white (1,1,1) ✓.

**leaves.receiveShadow** true for nicer look? Leaf shadows on themselves — set receiveShadow true ✓.

**Now, final code assembly.** Let me write it fully, carefully.

```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

/* ============ waves ============ */
...

/* ============ noise / island ============ */
...

/* ============ renderer, scene ============ */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 1600);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

const FOG_COLOR = new THREE.Color(0.68, 0.72, 0.79);
scene.fog = new THREE.Fog(FOG_COLOR.clone(), 70, 250);
```

Sky:

```ts
const SUN_DIR = new THREE.Vector3(-0.94, 0.21, -0.26).normalize();
const skyUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: SUN_DIR.clone() },
  uZenith: { value: new THREE.Color(0.09, 0.24, 0.58) },
  uHorizon: { value: new THREE.Color(0.72, 0.75, 0.82) },
  uSunTint: { value: new THREE.Color(1.0, 0.55, 0.30) },
  uHaze: { value: FOG_COLOR.clone() },
};
const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: SKY_VERT, fragmentShader: SKY_FRAG, side: THREE.BackSide, depthWrite: false });
const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 16), skyMat);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);
```

SKY_VERT/FRAG consts defined above.

Ocean:

```ts
const waterUniforms: Record<string, THREE.IUniform> = {
  ...THREE.UniformsUtils.clone(THREE.UniformsLib['fog']),
  uTime: { value: 0 },
  uSunDir: { value: SUN_DIR.clone() },
  uSunColor: { value: new THREE.Color(1.0, 0.62, 0.38) },
  uDeep: { value: new THREE.Color(0.012, 0.075, 0.125) },
  uShallow: { value: new THREE.Color(0.05, 0.35, 0.38) },
  uZenith: { value: new THREE.Color(0.09, 0.24, 0.58) },
  uHorizon: { value: new THREE.Color(0.72, 0.75, 0.82) },
  uMaxA: { value: MAX_AMP },
};
const waterGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
waterGeo.rotateX(-Math.PI / 2);
const waterMat = new THREE.ShaderMaterial({ uniforms: waterUniforms, vertexShader: WATER_VERT, fragmentShader: WATER_FRAG, fog: true });
const water = new THREE.Mesh(waterGeo, waterMat);
water.frustumCulled = false;
scene.add(water);
```

Lights, island, palms, boat, blob, controls, loop, hooks.

Now write all shaders as consts. Let me be careful that WAVE_HEIGHT_GLSL and noise functions etc are included once.

Also — the water fragment uses `fbm2` name — GLSL function names can't clash with chunk names? No chunks with that name ✓. But careful: GLSL `vnoise2` etc fine.

Sky uses hash21/vnoise2/fbm2 too — separate shader, fine.

Let me also double check **`gl_FragColor` + `#include <tonemapping_fragment>`** — chunk: `#if defined( TONE_MAPPING ) gl_FragColor.rgb = toneMapping( gl_FragColor.rgb ); #endif` ✓ and toneMapping fn defined in prefix when TONE_MAPPING defined (renderer.toneMapping !== NoToneMapping && material.toneMapped) ✓.

**`colorspace_fragment`**: `gl_FragColor = linearToOutputTexel( gl_FragColor );` ✓ linearToOutputTexel generated ✓.

Now — writing the whole thing. Also, small detail: `renderer.setAnimationLoop` callback gets `time` param — unused; fine (no noUnusedParameters under --strict... --strict doesn't include it; but I won't declare param anyway).

**Check OrbitControls damping with setAnimationLoop** ✓ update called.

Also **prevent context menu**? no.

Let me now write out the final file

I have thought about this long enough; time to give my answer.
