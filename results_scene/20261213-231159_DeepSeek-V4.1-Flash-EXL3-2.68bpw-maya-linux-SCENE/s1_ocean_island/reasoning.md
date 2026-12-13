Let me write a single TypeScript file implementing all this.

Key parts:
1. Renderer setup, ACES tone mapping, sRGB output, shadows.
2. Sky addon with sun.
3. Ocean: large plane geometry, ShaderMaterial with Gerstner waves, custom shading. Need foam, fresnel, specular.
4. Ocean height function in JS matching shader.
5. Boat group with primitives, bobbing.
6. Island procedural with vertex colors.
7. Palm trees, leaves as one InstancedMesh.
8. Camera at (35,12,35) looking at (0,2,0).
9. Fog.
10. Expose globals.

Let me carefully design the wave function.

Waves: use Gerstner waves with parameters:
- w1: dir (1, 0.3) normalized, wavelength 40, amplitude 0.55, speed
- w2: dir (-0.6, 0.8), wavelength 22, amplitude 0.35
- w3: dir (0.3, -1), wavelength 12, amplitude 0.2
- w4: dir (0.8, 0.6), wavelength 7, amplitude 0.1

Total amplitude sum ~1.2 → crest to trough 2.4. Spec says crest-to-trough about 0.5 to 2 units. Let's aim total amplitude ~0.9 → crest-to-trough 1.8. ok.

Gerstner wave: for direction D, wavelength L, amplitude A, steepness Q:
k = 2π/L
ω = sqrt(g*k) (deep water dispersion) — but let's just use speed = sqrt(9.81/k). Actually that gives realistic speed. For L=40, k=0.157, ω=1.24 rad/s → period 5s. Fine.

Phase = k * dot(D, xz) - ω*t.

Gerstner: 
horizontal displacement: Q*A*D*cos(phase)
vertical: A*sin(phase)

Where Q controls steepness (Q = steepness/(k*A*numWaves) typically). Let's just use Q directly small like 0.4/k... Simpler: use vertical displacement A*sin(phase) and horizontal A*Q*cos with Q ~ 0.5.

The spec says "for Gerstner waves ignore the small horizontal shift" for heightAt — so JS heightAt returns sum of A*sin(phase) — matches shader's vertical displacement at the undisplaced position. Good, so I just need the vertical component to match, which it does since vertical only depends on phase computed from undisplaced x,z. 

So in the vertex shader I compute phase from position.xz (undisplaced) and add horizontal offset too. And heightAt returns just the vertical sum computed with same phase.

Normals: compute analytically. For Gerstner waves, tangent/binormal. Simpler: compute derivative of height field analytically, ignoring horizontal displacement, giving normal ≈ normalize(-dH/dx, 1, -dH/dz). That's decent. Actually let's do proper Gerstner normals — good enough to use the height-field derivative.

dH/dx = sum A * k * D.x * cos(phase)
dH/dz = sum A * k * D.z * cos(phase)

normal = normalize(vec3(-dHdx, 1, -dHdz)).

But with horizontal displacement, the actual surface normal differs; fine.

Actually I could compute the normal by sampling the height field with finite differences in the shader — 4 extra height evaluations. That's more expensive but simpler and consistent. Analytic derivative is cheap. Use analytic.

Water shading:
- deep color (0.0,0.06,0.12), shallow color (0.0,0.35,0.4)
- Fresnel: pow(1 - dot(N, V), 5)
- Sky reflection: simple gradient sky color computed from reflection direction R = reflect(-V, N), mix horizon color and zenith color.
- Specular: Blinn-Phong with sun dir, high exponent, sharp highlight.
- Foam: based on wave height (crest) and steepness, plus shore foam near island: distance from origin < ~22.
- Also add small-scale noise via sin functions for detail? Keep simple.

Need time uniform: uTime updates with elapsed time. And heightAt(x,z,t) uses same t.

Ocean grid: 256x256 segments? 400x400 units with 256 segments → 1.56 units per segment. Waves wavelengths down to 7 units — under-sampled but fine. Actually let's use 256x256 = 65k verts, fine. Maybe use 200x200 for performance. Let's use 220? Spec says at or below 256. Use 256.

Hmm but plane geometry with 256 segments in each direction across 400 units — the vertex shader does a lot of work. 65k verts, fine.

Camera far plane must cover 400x400 plane plus fog. Fog color matching horizon. Fog near/far e.g. Fog(color, 60, 400)? Actually the ocean plane extends 400 units, camera at 35,12,35 → distance to far edge ~ 300. Use fog exp2? Let's use THREE.Fog(0xbcd8e8, 80, 320) — but then the horizon at 320 fades. Better use FogExp2 with density 0.0025? exp2 with d=300: exp(-(0.0025*300)^2)=exp(-0.5625)=0.57 — too much fog. Let's use linear Fog with near 100 far 380.

Hmm, with plane 400x400 centered at origin, corners at (±200,±200) → distance from camera (35,35) to far corner (-200,-200) ≈ 332. Fog far 340 blends nicely into sky horizon color.

Sky: use Sky addon. Sky shader with sun position. The Sky addon's mesh has a large scale, and it needs camera far... The Sky mesh scale 45000 typical. But our camera far plane — set far = 2000? Fog will hide ocean beyond 340 anyway. Sky dome needs to be rendered: Sky addon renders inside a huge box (scale 10000) with material side = BackSide? Actually Sky.js creates a Mesh with BoxGeometry(1,1,1) and scale set by user, material with side: BackSide, depthWrite false. Let me recall Sky.js:

```js
class Sky extends Mesh {
  constructor() {
    super(geometry, material) // BoxGeometry(1,1,1), ShaderMaterial with side: BackSide, depthWrite: false
    this.isSky = true;
  }
}
```
Yes, it uses BoxGeometry(1,1,1) with side: BackSide (in the shader material params: side: BackSide, depthWrite: false). So scaling it up to 45000 works as long as camera far > ... well no, it's inside the box, the box's far side at 45000 is way beyond far plane and will be clipped. Hmm. Actually with BackSide and depthWrite false, the box faces at distance 45000 would be clipped by far plane. Typical three.js Sky examples use camera far = 2000000 or so? In the official webgl_shaders_sky example, camera far is 2000000. Hmm actually no, the sky example: `const camera = new THREE.PerspectiveCamera(60, ..., 100, 2000000);` Yes.

But then our Fog would... fog on sky? Sky shader doesn't use fog. OK.

But a huge far plane hurts depth precision. Alternative: keep the sky small — scale to like 500 and set camera far 1000. The sky is a box centered at origin; from camera at (35,12,35), the near faces of the box are behind/around. With scale 500, the box spans ±250 in each axis. Camera at (35,12,35) is inside. Rendering BackSide means we see the inside faces. Depth write false, and it's rendered... need it rendered first or with depthTest false? Actually Sky material has depthWrite: false but depthTest true by default. The far inner face at distance ~285 from camera — with far=1000 that's fine. Ocean plane goes to 200 units so sky box at 250 half-size: ocean corners at distance up to ~330 from camera could be outside the box! The ocean at (-200,-200) is at distance 332 which is outside the box of half-size 250 in the -x direction? The box spans x from -250 to 250, so -200 is inside. But the corner (-200, 0, -200) — inside box (|x|<250, |z|<250, |y|<250, y=0). Fine, it's inside. Sky is at distance though... the sky's inner surface at that direction is farther than the plane. Fine.

But the sky needs to appear behind everything: since depthWrite is false but depthTest is true, and the sky is far away, it renders behind. Render order: it's added first, so drawn first with depth test against cleared depth buffer → fine. Actually opacity... fine.

Hmm, but the horizon: sky dome bottom half is below the ocean surface? Sky shader computes sky color for any direction including downward. With the box being a cube we see the sky in all directions. The ocean plane covers down to y=0 at ±200. Beyond the plane edge, we'd see sky at downward directions. With fog blending the ocean edge into the horizon color, and the sky near horizon being bright, it should look OK as long as fog color ≈ sky horizon color.

Alternatively make sky a sphere. Let's just use Sky addon with scale 10000 and camera far 20000? Depth precision with far=20000 and near=0.5: logarithmic? Non-log depth buffer precision: 24-bit depth, near=1, far=20000 → precision issues at close range. With near = 1.0 and far = 20000... Let's instead scale sky to 400 and near = 0.5, far = 1200. Sky box half-size 400, camera inside, all good, ocean far corners at 332 < 400. 

Wait, ocean extends ±200 so max distance from camera ~ sqrt(235² + 235²) = 332 < 400. Good. Set far = 1000.

Hmm, but the sky's own faces at the corners are at distance up to sqrt(3)*400 ≈ 693 from origin... from camera up to ~700. Under far=1000. Good.

Sun direction: use spherical coordinates as in Sky example: elevation ~ 20 deg? For a nice tropical look, elevation 25°, azimuth 180. Sun position dir = (cos(elev)*sin(azimuth)... Let me compute: 
phi = elevation in radians, theta = azimuth.
x = sin(phi) * sin(theta)? In the Sky example:
```
const phi = THREE.MathUtils.degToRad(90 - elevation);
const theta = THREE.MathUtils.degToRad(azimuth);
sun.setFromSphericalCoords(1, phi, theta);
sky.material.uniforms['sunPosition'].value.copy(sun);
```
setFromSphericalCoords(radius, phi, theta) gives:
x = r*sin(phi)*sin(theta), y = r*cos(phi), z = r*sin(phi)*cos(theta).

With elevation 90 → phi=0 → y=1 (straight up). Good.

Let's pick elevation 18°, azimuth 145° so sun is off to one side, giving nice lighting for camera at (35,12,35) looking at origin. Camera looks toward -x,-z direction. Sun at azimuth 145 gives x = sin(phi)*sin(145°)= sin(72°)*0.574=0.951*0.574=0.546, z = 0.951*cos(145°)=0.951*(-0.819)=-0.779, y=cos(72°)=0.309→ wait phi = 90-18 = 72°, sin(72°)=0.951, y = cos(72°) = 0.309. So sun dir = (0.546, 0.309, -0.779). Sun is behind-left of camera view? Camera at (35,12,35) looking to origin → view direction ≈ (-0.7,-0.2,-0.7). Sun dir (0.546,0.309,-0.779) — dot with view dir ≈ -0.38+... = -0.38 -0.06 + 0.545 = 0.10. Hmm sun is roughly perpendicular/slightly behind. It'd be visible on the left side of the screen. Actually the sun direction points toward the sun from origin. The sun is in direction (0.546,0.309,-0.779) from origin, i.e., up-left-back... Camera at +x,+z looking towards origin, so the sun is on the... The camera forward is (-0.7,-0.2,-0.7). Sun at (0.546, 0.309, -0.779): relative to camera forward, mostly to the +x side and -z. It's off to the side. Fine — we want visible sun. Let's compute a nicer spot: make the sun visible in the frame. Sun visible if it's within 60° of camera forward. dot = 0.10 → ~84° off. Not visible. 

Let's try azimuth 200°: x = sin(phi) sin(200°) = 0.951*(-0.342) = -0.325, z = 0.951*cos(200°) = 0.951*(-0.940) = -0.894, y = 0.309. dot with (-0.7,-0.2,-0.7): 0.2275 + (-0.0618) + 0.6258 = 0.79 → angle 38°. Visible. Sun low in the sky at 18° elevation, in the -x,-z direction. Camera looks toward origin from +x+z, so the sun is behind the island — nice backlight, dramatic. But then the boat would be backlit. Hmm, maybe nicer to have the sun somewhat to the side for good shading.

Let's elevate a bit for a bright tropical midday-ish look: elevation 35°, azimuth 200 → phi=55°, sin=0.819, cos=0.574. x=-0.280, y=0.574, z=-0.770. dot with camera forward = 0.196 - 0.115 + 0.539 = 0.62 → 51° off axis. Visible in frame with a 50° fov? fov 50 means vertical half-angle 25°, horizontal half-angle at 16:9 aspect ~ 40°. 51° off-axis from center in the diagonal... might be just outside. Hmm, hard to guarantee.

Let's simplify: choose sun so it's clearly on screen. Camera at (35,12,35), looking at (0,2,0). Direction normalized: (0-35, 2-12, 0-35) = (-35,-10,-35), length 50.5 → (-0.693,-0.198,-0.693).

I want sun direction S with dot(S, forward) ≈ 0.6-0.7 and S.y > 0.2 so it's up in the sky. Take azimuth such that horizontal component roughly aligns with (-0.693, -0.693) direction, i.e., azimuth 225° in the (sin, cos) convention gives x = sin(225°)=-0.707, z = cos(225°) = -0.707. Good. Elevation 30° → phi=60°, sin=0.866, cos=0.5. S = (-0.612, 0.5, -0.612). dot with forward = 0.424 - 0.099 + 0.424 = 0.749 → 41.5° off axis. With a 55° fov (vertical half 27.5°) and aspect 1.78 (horizontal half ~44°), the sun at 41.5° off-axis diagonally... it's up and to the center-left? The sun direction projected: it's directly in front horizontally and 30° up. Camera looks down 11.4° (since forward y=-0.198 → ~11.4° below horizontal). So the sun is 30+11.4 = 41.4° above the camera's view center. Vertical half fov 27.5° → sun above the top of frame. Hmm.

So with elevation 30 the sun is off-screen (above). That's fine actually — sun not visible but sky bright. The spec says "with a visible sun position" — meaning the sky has a sun. I'll interpret it as the sky shader has a sun position uniform and the sun disc/glare is visible somewhere. To be safe, let's make the sun visible near the top of the frame: elevation 20°, azimuth 225. S = (-0.664, 0.342, -0.664). Angle above horizon 20°, camera looks down 11.4° → sun at 31.4° above view center. Vertical half fov with fov=55 → 27.5. Still slightly above frame. Use fov 60 → 30° half. Still borderline. Use elevation 15°: S.y = 0.259, sun 26.4° above center. With fov 55 (27.5 half), just inside the top edge. Good, and it's a nice golden-ish low sun? Sky at 15° elevation looks warm. Could be nice sunset tropical. But the ocean shading with a low sun gives a nice specular streak towards the sun — but the sun is behind the island (in the -x,-z view direction), so specular streak goes away from camera... Actually specular reflection of the sun appears along the direction from camera towards the sun reflected off water — the glitter path is between camera and sun's horizontal position, i.e., beyond the island. Hmm, that's fine, it'll be visible in the far water above the island.

Alternative: put the sun on the camera side so we get a specular streak near the boat. But then sun not visible in frame. Trade-off.

I'll go with sun azimuth 225°, elevation 20°, fov 55. Sun at 31.4° above center — ugh, just out of frame. Let's just raise the fov to 60 and lower the elevation to 18°: sun 29.4° above center; half-fov 30°. Inside. 

Actually hold on — the camera looks at (0,2,0) from (35,12,35), so it's tilted down. Fine.

Let me just choose elevation 18°, azimuth 220°, fov 60. Sun direction: phi = 72°, sin=0.951, cos=0.309. theta=220°: sin(220°)=-0.643, cos(220°)=-0.766. S = (-0.611, 0.309, -0.729). Nice warm low sun. Sky will look warm near horizon and blue above. Good tropical late-afternoon look.

Fog color should match horizon color: warm-ish light blue, e.g. 0x9fc4d8 or a warm haze. I'll pick something like 0xb8d4e0 blended... Let me actually compute the sky horizon color approximately and just pick a pleasing color: 0xa9c8d8.

Hmm, with a low sun the horizon near the sun is orange and opposite is bluish; a single fog color can't match both. Use a mid pale blue-ish: 0x9ec4d6. Acceptable.

Now the ocean shader must produce reflection of the sky — I'll approximate with a simple analytic sky gradient using the reflection vector: mix horizon color → zenith color by R.y. Plus a sun glow term near the sun direction. That's fine.

Let's write the ocean shader.

Vertex shader:
```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
varying vec2 vUv;

// wave params (must match JS)
```

To keep GLSL and JS in sync, define wave constants as arrays in both. I'll use #define in GLSL and a const array in TS.

Waves (4):
W1: dir (1.0, 0.35) normalized, len 42, amp 0.5
W2: dir (-0.55, 0.83), len 24, amp 0.3
W3: dir (0.35, -0.94), len 13, amp 0.16
W4: dir (0.9, 0.44), len 7.5, amp 0.08

Total amp = 1.04 → crest-trough 2.08. Slightly above 2. Reduce: 0.5, 0.28, 0.14, 0.07 → 0.99 → 1.98. Good.

Speed: ω = sqrt(9.81 * k) where k=2π/L.
L=42: k=0.1496, ω=1.211 → period 5.19s
L=24: k=0.2618, ω=1.602
L=13: k=0.4833, ω=2.177
L=7.5: k=0.8378, ω=2.867

Steepness Q for Gerstner horizontal displacement: Qi = steepness / (k_i * A_i * N) — the standard normalization to avoid loops. For amplitude A and k, horizontal displacement amp = Q*A. Want horizontal displacement ~ 0.6*A maybe. Let's set horizontal factor h_i = 0.5 for the big wave and smaller for the rest. I'll use `Q = 0.45 / (k*A)` per wave so horizontal amplitude = 0.45/k... hmm.

Simpler: define horizontal displacement = A * hFactor * dir * cos(phase) with hFactor ~0.5. For W1: A=0.5, hFactor 0.5 → horizontal amp 0.25, k*A = 0.0748 → steepness Q*A*k = 0.037 < 1, no loops. Fine. But the visual effect is small. It's OK; spec says ignore the small horizontal shift.

Actually let's just compute normals analytically from the height field derivative — consistent with heightAt.

Normal:
```
vec3 n = vec3(-dHdx, 1.0, -dHdz)
```
where dHdx = Σ A_i * k_i * D_i.x * cos(phase_i), dHdz similarly.

Wait, H = Σ A sin(k*(D·p) - ωt), dH/dx = Σ A k D.x cos(phase). Yes.

Add detail normal via small-scale sine ripples? Could add extra high-frequency waves only for normals (not height) to give sparkle. Let's add 3 extra small waves for the normal only with small amplitude (0.02) and short wavelengths (2-4 units) — that adds fine specular detail. But they'd appear in the normal only, not height — that's fine and looks good.

Hmm, but then heightAt vs shader mismatch? No, only normals differ, displacement still matches. That's fine per spec.

Actually simpler: I'll compute normals from the same 4 waves plus 3 detail waves.

Fragment:
```glsl
uniform vec3 uSunDir;
uniform vec3 uDeepColor, uShallowColor, uSkyHorizon, uSkyZenith, uSunColor;
uniform float uTime;
uniform vec3 uCameraPos; // use cameraPosition built-in
varying ...

void main(){
  vec3 N = normalize(vNormal);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float fres = pow(1.0 - max(dot(N,V),0.0), 5.0);
  fres = mix(0.02, 1.0, fres);  // base reflectance
  
  vec3 R = reflect(-V, N);
  float rup = clamp(R.y, 0.0, 1.0);
  vec3 skyCol = mix(uSkyHorizon, uSkyZenith, pow(rup, 0.6));
  // sun glow
  float sunAmt = max(dot(R, uSunDir), 0.0);
  skyCol += uSunColor * pow(sunAmt, 350.0) * 4.0; // specular sun (sharp)
  
  float heightFactor = smoothstep(-0.6, 0.8, vHeight); // shallow water on crests
  vec3 waterCol = mix(uDeepColor, uShallowColor, heightFactor * 0.6 + 0.2);
  // underwater scattering toward camera
  ...
  vec3 col = mix(waterCol, skyCol, fres);
  // specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N,H),0.0), 300.0) * 3.0;
  col += uSunColor * spec;
  // foam
  float crest = smoothstep(0.55, 0.95, vHeight / 1.0 ... )
```

Foam: use vHeight and also a noise term. Let's do:
```
float foam = smoothstep(0.45, 0.85, vHeight) * (0.5 + 0.5*sin(...));
```
Plus shore foam based on distance from origin: island radius ~ 20, so foam for radius between 18 and 26 maybe. Actually the island slopes into the sea; the water plane is at y≈0 displaced by waves, and the island mesh covers the middle. Shore foam where dist < 24.

I'll compute a foam factor:
```
vec2 p = vWorldPos.xz;
float d = length(p);
float shore = smoothstep(30.0, 18.0, d) * smoothstep(12.0, 20.0, d); // hmm
```
Better: shore foam concentrated in a ring: `float ring = exp(-pow((d - 22.0)/4.0, 2.0))`. But the island's actual coastline depends on the island geometry. Island radius 20 at water level roughly, with slopes. Let's design island so that it reaches y=0 at radius ~22 and its peak at center y=+9.

Island height function: h(r) = peak * smoothstep-ish falloff. Something like:
h = (peak) * (1 - (r/R)^2)^1.5 for r<R, but that's smooth into the sea. Then add noise. Actually a nicer island: 
h(r) = peak * exp(-(r/σ)^2) with noise, and then clamp so it goes below water at edges (but the island mesh only needs to be above 0 near the shore; below water it's hidden by the ocean plane, which is opaque-ish... actually the ocean is semi-opaque? No, our water is opaque (no transparency). So the island can go below water level and be hidden. But the water plane is displaced by waves, so near shore the wave displacement might poke through. Fine.

Hmm, but if the ocean is opaque, the island below water is hidden — good, simple. But then shore foam should be where the island meets the water: around r ≈ 20-24.

Let's define island radius R = 22 at water level: island height = peak*(1 - (r/R)^2)^1.4 with peak 9, plus noise. At r=0 → 9; at r=R → 0; beyond → negative (clip). Add noise perturbation with amplitude ~1.2 modulated by a smoothstep so the summit is bumpy. And the water level: h = 0 at exactly r = R = 22. Good, island diameter 44 — within 30-50. 

For the island mesh: a plane geometry 60x60 with 128x128 segments, displaced by height function, but vertices below water level are still there — they'd be visible only where above 0... they're below the water plane, and the water is opaque → hidden. But the island mesh will z-fight or show through where wave troughs dip below 0? The water surface at trough is -1 below; the island at r slightly > R is like -0.5; water surface at y=-1 would be below the island → island visible sticking out of water! That's wrong — a landmass poking out. Hmm.

To fix: make the island drop steeply below water level quickly beyond R: h = peak*(1-(r/R)^2)^1.4 for r<R, and for r>=R, h = -(r-R)*2 or something dropping fast. Since the wave amplitude is ~1, we need the island to drop below -1.5 quickly so it's hidden by wave troughs. Simply clamp: h = max(h, -3) and make the falloff steeper. Actually with (1-(r/R)^2)^1.4, near r=R it approaches 0 smoothly; beyond R, negative and decreasing. At r = 1.05R = 23.1: (1-1.1025)^1.4 → negative base to fractional power = NaN in GLSL. So compute differently.

Use: t = r/R; h = peak * (1 - t*t)... for t>1 → negative. (1-t²)^1.4 with negative base is undefined. Let's use a formula valid everywhere:
h = peak * (1/(1 + t^2 * ...)) hmm.

Alternative: h(r) = peak * exp(-(r/12)^2) - 1.0 ... at r=0 → 8; goes below 0 at r where exp(-(r/12)^2) = 1/9 → (r/12)² = ln9 = 2.197 → r = 17.8. That makes the island diameter 35.6. And beyond that it decreases toward -1 (asymptote). That's bad — never goes below -1.

Use h(r) = peak * exp(-(r/12)^2) - 1.5 - 0.05*r? Hmm.

Simplest: define h(r) = peak * (1 - smoothstep(0, R, r)) - something... Let's use:

h = (peak) * (1 - u)^2 * ... meh.

Cleaner approach: island height = A * exp(-(r/s)^2) plus a term that ensures it goes to -inf? Let's just do:

let f = 1.0 - (r/R);  // 1 at center, 0 at r=R, negative outside
h = peak * pow(max(f,0), 1.3) - 2.5 * pow(max(-f,0)... no.

OK simpler: h = peak * (1 - t*t)^1.3 for t<1 else -2.0*(t-1)*R... Let's just do piecewise in JS:

```js
function islandHeight(x, z) {
  const r = Math.hypot(x, z);
  const R = 22;
  let h;
  if (r < R) {
    const t = r / R;
    h = peak * Math.pow(1 - t*t, 1.2);
  } else {
    h = -1.0 - (r - R) * 1.5; // drops fast
  }
  ...
}
```
But there's a discontinuity in slope at r=R; it's fine visually since h→0 both sides and the drop is fast. Add noise.

Actually with noise, the height near shore could go above 0 outside R. Handle by multiplying noise by a shore falloff.

Let's write:
```js
function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const R = 21;
  const t = r / R;
  const base = t < 1 ? 9.0 * Math.pow(1 - t * t, 1.25) : -1.0 - (t - 1) * R * 1.8;
  // noise
  const n = 
    1.6 * Math.sin(x * 0.31 + 1.2) * Math.cos(z * 0.27 - 0.7) +
    0.9 * Math.sin(x * 0.62 - z * 0.55 + 2.1) +
    0.5 * Math.sin(x * 1.3 + z * 1.1);
  const mask = Math.max(0, 1 - t * t) ; // fade noise near edge
  return base + n * mask * 0.8;
}
```
Hmm the noise mask must also go to 0 quickly at r=R so the shore is smooth. Use mask = smoothstep? Let's use mask = Math.max(0, 1 - Math.pow(t, 4)) maybe.

But wait: at r slightly less than R, base is ~0 and noise ~0 due to mask, so height ≈ 0 → the shoreline is exactly at r=R. Then for the water at that radius, the waves displace ±1. So the water covers the shore sometimes. Fine — looks like a beach with waves washing over.

Vertex colors: based on height and slope. Sand near 0..1.5, grass above, rock on steep slopes/high peaks. Also darker underwater? The underwater part is hidden.

Let's color:
- If y < 0.8 → sand (0.86,0.78,0.55) with slight variation
- mix to grass (0.28,0.5,0.18) between 0.8 and 2.5
- rock (0.45,0.42,0.4) on steep slopes or above 6.

Compute slope by sampling neighbors. Simpler: use height-based + a bit of noise.

Actually for good look: sand from y=-1 to 1.2, then blend to grass, and above y=6 blend toward rock. Plus slope-based rock.

I computed normals via geometry.computeVertexNormals() after displacement — that handles shading.

Island mesh: PlaneGeometry(60,60,150,150) rotated -π/2, displaced in y. 150x150 = 22.5k verts. Fine. But we need it to be "about 30-50 units across". The visible land is ~42 across; the plane extends 60 but that part is below water and hidden. But wait — the parts below water at r > R: h drops to -1 - (t-1)*R*1.8 → at r=30 (t=1.43), h = -1 - 0.43*21*1.8 = -17. That's below water everywhere. But it will be hidden by the water plane... unless the water is transparent. Our water is opaque. But the water plane is at y≈0 (displaced), and the island geometry at h=-17 is below. Since the water is opaque and drawn... order matters: opaque objects drawn front-to-back; water is opaque and writes depth. The island below is occluded. Good.

Hmm — but the water plane extends ±200, and the island's deep skirt is at y=-17, entirely below the water surface everywhere. Good, hidden.

Now, one issue: transparent water? No, keep opaque. But then no visible underwater sand — fine.

Palm trees: 6-8 trees at various positions on the island (r between 6 and 14, where height is 2-8). Trunk: curved — build a TubeGeometry along a CatmullRomCurve3, or a series of cylinders. Let's use a TubeGeometry with a curve for each tree (or reuse one geometry and scale/rotate). Use one geometry and instanced? Only leaves must be instanced. Trunks: 7 meshes with the same geometry, positioned/rotated differently. Fine.

Leaves: each palm has a crown of, say, 7 leaves → 7 trees × 7 = 49 instances ≥ 30. Each leaf geometry: a tapered frond shape made from a PlaneGeometry bent... Let's build a custom leaf geometry: a plane with segments, curved downward (droop) and tapered, with vertex colors or a green material. Use a simple approach: create a `PlaneGeometry(0.5, 3, 1, 8)` positioned so it extends along +Z from origin, then displace each vertex to taper width and add droop in Y.

I'll build the leaf geometry procedurally in TS:
```ts
const leafGeo = new THREE.PlaneGeometry(1, 1, 4, 10); // in XY plane
```
Hmm, easier: build manually with BufferGeometry? Let's use PlaneGeometry(w=0.6, h=3.0, 1, 8) which lies in XY plane spanning x∈[-0.3,0.3], y∈[-1.5,1.5]. Then transform: rotate so it extends along +X or +Z, taper width by y, and droop.

Let me do: for each vertex, let t = (y + 1.5)/3 ∈ [0,1] (0 at tip? or base). Set t=0 at base (y=-1.5). Then:
- x *= width factor: w(t) = something like sin(pi * ...)? Palm fronds are widest in the middle. Use w = 0.35 + 1.0*sin(π*t)^0.7... Let's set x *= (0.25 + 0.9*Math.sin(Math.PI * Math.pow(t,0.7)))... hmm keep it simple: x *= Math.sin(Math.PI * t)^0.6 * 1.0 → 0 at base and tip, 1 at middle. Then multiply original x by that (original x ranges ±0.3 → width ±0.3). So width max 0.6 at middle. Good.
- z (was 0) = droop: z = -1.2 * t*t (droop down), and also the leaf should extend along +Z... Let me define: after transform, leaf extends along +X? I'll just build it extending along +Z with droop in Y:
  For vertex (x, y, 0) with y ∈ [-1.5, 1.5]: t = (y + 1.5) / 3 ∈ [0,1].
  new position: (x * taper(t), -droop(t), t * 3.0) where droop = 1.0 * t^2.2 ... Actually tip should droop down: y = -1.4 * t^2.

Wait the leaf base at t=0 should be at the crown center, extending outward. So position = (x*taper, -1.4*t^2, 3*t)? Hmm using Z as forward. But actually leaves radiate outward in all directions; the instance matrix handles the rotation. So build the leaf extending along +Z (or +X) and rotate instances by yaw.

Also add a slight upward arch: y = 0.4*t - 1.5*t^2 maybe. Let's do y = 0.6*t - 1.6*t*t → peak at t=0.1875. Eh, palm fronds arch up then droop. Good.

Then compute normals.

Leaf material: MeshStandardMaterial, green, side: DoubleSide, roughness 0.8. Maybe with vertex colors for variance. Use color 0x2e7d32 with emissive? Keep simple: green with slight variation via instanceColor? InstancedMesh supports instanceColor — but requires material.vertexColors? Actually instanceColor works automatically in three when set (it multiplies diffuse). We can set instance colors for variety. Optional. Let's skip for simplicity, or use it — it works with MeshStandardMaterial by defining USE_INSTANCING_COLOR. Setting `mesh.setColorAt(i, color)` automatically enables it. That's fine and gives variety. Let's do it.

Sway: each frame, recompute each instance matrix with a time-varying rotation (yaw + pitch sway) around the crown position. Store base data (tree position, yaw, tilt) and add sin(t*speed + phase) offsets.

InstancedMesh count = number of leaves. We update matrices every frame: for 7 trees × 8 leaves = 56 instances. Fine.

Boat: Group with hull, deck/cabin, mast, sail, boom. Hull: use a custom shape? "built from primitives". Use a BoxGeometry scaled + a sphere? Or use a LatheGeometry / ExtrudeGeometry — those are still "primitives" in the sense of built-in geometries. Let's make a hull from a half-cylinder? 

Nice approach: hull = a SphereGeometry scaled (like a squashed ellipsoid) and cut? Simpler: use a BoxGeometry with tapered vertices? Let's build the hull with a custom BufferGeometry... but "built from primitives" suggests using built-in geometries. I'll use:
- Hull: CylinderGeometry with radialSegments... hmm.

Let's do: hull from `new THREE.SphereGeometry(1, 24, 16)` scaled to (1.0, 0.55, 2.2) — an ellipsoid. Then a deck plane on top. Actually a boat hull from an ellipsoid looks decent if we flatten the top. We can scale it and only keep the bottom half by repositioning. Let's use a sphere scaled (1,0.6,2.2) at y=0.35 → gives a nice rounded hull, and the top part is hidden by the deck. Deck: a BoxGeometry(1.6, 0.12, 3.4) at y=0.7, but a rectangular deck over a rounded hull looks odd. Use a scaled cylinder or just a smaller ellipsoid flattened.

Alternative: build hull with a LatheGeometry? That makes a rotationally symmetric hull — not boat-like.

I'll build the hull from an ExtrudeGeometry of a boat-shaped 2D profile? That's fine but complex.

Honestly an ellipsoid hull scaled + deck box + cabin + mast + sail will look like a small sailboat. Let's do:
- hull: sphere scaled (1.05, 0.55, 2.3), positioned y=0.25. Color white-ish with slight blue tint, roughness 0.4, metalness 0.0. Actually a wooden/fiberglass look.
- To avoid the sphere's top showing, place the deck at y = 0.25+... The sphere's top at y = 0.25+0.55 = 0.8. Deck at y=0.75 as a flattened ellipsoid (sphere scaled (1.0,0.12,2.2)). Hmm, overlapping geometry visible through? It's opaque so fine.
- cabin: BoxGeometry(0.9, 0.5, 1.2) at (0, 0.95, -0.35).
- mast: CylinderGeometry(0.05, 0.06, 4.2) at (0, 2.6, 0.3).
- boom: cylinder rotated.
- sail: a plane/curved surface, triangular. Use a custom shape via Shape + ShapeGeometry, or a PlaneGeometry with vertices bent. Use `new THREE.BufferGeometry` with a triangle? Let's do a "sail" as a triangle-ish curve using PlaneGeometry(1.6, 3.2, 4, 6) with vertices curved (billow). Simpler: create a Shape for a triangle, then ShapeGeometry, then apply a slight curve via vertex displacement. Let's just do a curved triangular sail:

Build with BufferGeometry manually? I'd rather use a Shape:
```ts
const sailShape = new THREE.Shape();
sailShape.moveTo(0, 0);
sailShape.lineTo(0, 3.4);
sailShape.lineTo(-1.4, 0);
sailShape.closePath();
const sailGeo = new THREE.ShapeGeometry(sailShape, 12);
```
ShapeGeometry triangulates the shape; for the curved billow I can displace vertices' z by a function of position. With 2D triangulation the vertices are only on the boundary though (no interior vertices). It'd look flat. That's OK — use a slightly billowed look by rotating. Honestly a flat sail is fine, maybe use `MeshStandardMaterial` with DoubleSide and a subtle color. Let's just make it flat but slightly angled.

Alternatively use PlaneGeometry for the sail and accept a rectangular sail (like a lug sail). Hmm, a triangle looks better.

I'll do the ShapeGeometry triangle sail with vertices displaced along z to give a curve based on distance from the mast: for vertices, z += 0.25*sin(...)? With only boundary vertices the triangle will be flat-ish anyway.

Let's instead build the sail as a custom BufferGeometry with a grid. I'll write a helper that builds a triangle sail mesh manually: a grid of n×m quads mapped into the triangle. That's more code. Given effort constraints, ShapeGeometry triangle, slightly rotated, is acceptable. Actually, let me do a simple curved sail using PlaneGeometry with a vertex-displacement making it look like a billowing triangle: take PlaneGeometry(1.5, 3.2, 6, 8), then for each vertex, compute u = (x+0.75)/1.5 ∈[0,1], v = (y+1.6)/3.2 ∈ [0,1]; the triangle is where v >= u? Then collapse vertices outside the triangle to the edge... That distorts awkwardly.

Keep it simple: sail = ShapeGeometry triangle with 8 curveSegments + slight z-curve by moving the centroid... no.

OK final: I'll build the sail as a triangular BufferGeometry with an interior grid using an explicit loop. It's maybe 30 lines. Let's do it — it looks better.

Actually simpler alternative that looks good: use PlaneGeometry and just tilt it, with a triangular shape by clipping not needed. Many stylized boats have a triangular mainsail. Let's write a small helper:

```ts
function makeSailGeometry(): THREE.BufferGeometry {
  const N = 8, M = 10;
  const positions: number[] = [];
  const indices: number[] = [];
  // triangle with vertices A=(0,0,0) bottom-left (at mast base), B=(0,3.5,0) top, C=(-1.6,0,0) bottom-right
  for (let j = 0; j <= M; j++) {
    const v = j / M; // 0 at bottom (AB edge) to 1 at top
    ...
  }
}
```
Parametrize the triangle by (s, t): P = A + s*(C-A)*? Hmm, let's parametrize: the sail spans from the mast (edge AB, vertical) to the leech. Let u ∈ [0,1] from mast to the outer edge, and v ∈ [0,1] from bottom to top.

Triangle vertices: A = (0,0,0) (bottom of mast), B = (0,3.5,0) (top of mast), C = (-1.6, 0.0, 0)? Then the triangle ABC has the mast edge AB. Points inside: P = A + u*(C - A) + v*(B - A) with u + v <= 1. Hmm, better: P(u,v) = A + v*(B-A) + u*(1-v)*(C-A). At v=0: from A to C as u goes 0→1. At v=1: all at B. That's a proper triangle parametrization. Good.

Then billow: z = 0.45 * sin(pi*u) * (1-v) maybe... The sail bulges toward +z (leeward). Add z = 0.5 * Math.sin(Math.PI * u * 0.9) * (1 - v*0.6). Fine.

Build indices as a grid over (i,j) but the top rows collapse — degenerate triangles at v=1. Fine.

Grid: i from 0..N (u), j from 0..M (v). Position P(i,j). Triangles between (i,j),(i+1,j),(i,j+1) and (i+1,j),(i+1,j+1),(i,j+1). Degenerate at j=M (all points coincide at B) → zero-area triangles, harmless.

OK.

Boat position: (12, 0, 14). Drift slowly: keep within 25 units of origin. Circle of radius maybe 6 around (12,0,14): position = (12 + 4*sin(t*0.1), ., 14 + 4*cos(t*0.13)). Max distance from origin = sqrt((12+4)²+(14+4)²)= sqrt(256+324)=24.1 < 25. Good. Keep it tight: radius 3 → sqrt(15²+17²)=22.7. Use radius 4 but offset... let's use center (11,0,12) and radius 5 → max = sqrt(16²+17²) = 23.3. OK.

Orientation: heading should point along the drift direction, plus pitch/roll from waves.

Compute height samples:
- forward point: position + forward*2
- back: position - forward*2
- right: position + right*1.2
- left: position - right*1.2

pitch = atan2(hForward - hBack, 4) — but the sign depends. In three, rotating around X by positive angle tips the +z toward... Let's set it up: boat's local forward is +Z? Let's say the boat's local +Z is forward (bow). Then pitch around X: rotation.x = +pitch means the +Z axis tilts up? Rotation about X by angle a maps (0,0,1) → (0, -sin a, cos a)? R_x(a) applied to (0,0,1) = (0, -sin a, cos a). So positive rotation.x points the bow downward. So rotation.x = -atan2(hF - hB, dist)? Let's just compute: we want the bow (at +Z) to be at height hF and the stern at hB. The slope along forward = (hF - hB)/dist. We want the bow raised when hF > hB. So rotation.x should be negative when hF > hB: rotation.x = -atan((hF-hB)/dist).

Roll around Z: local right is +X. rotation.z = +a maps (1,0,0) → (cos a, sin a, 0). So positive rotation.z raises the +X side. We want hull to follow the slope: rotation.z = atan((hR - hL)/dist)? If hR > hL, the right side should be higher → rotation.z = +atan((hR-hL)/dist). Hmm, but rotation.z positive rotates the +X axis up (y = sin a > 0). Yes. So rotation.z = atan((hR-hL)/(2*offset)). But careful: with yaw applied first, the order Euler XYZ default applies rotations in XYZ order — rotation.x applied first then y then z? Three's Euler default order 'XYZ' means the rotation matrix = R_x * R_y * R_z? Actually THREE.Euler with order 'XYZ' produces R = Rx * Ry * Rz? Let me recall: In matrix4.makeRotationFromEuler for order 'XYZ', it computes the matrix such that it's the product... The three.js docs: "the rotations are applied in the order given". For 'XYZ', the object rotates around its X axis first, then Y, then Z... which in world terms corresponds to R = Rz*Ry*Rx? Ugh.

Simplest robust approach: build the orientation with quaternions or use a matrix. Set boat.rotation.order = 'YXZ' so yaw is applied first (around world Y), then pitch about local X, then roll about local Z... With order 'YXZ', R = Ry * Rx * Rz. That means: point p → Ry * Rx * Rz * p. The Z rotation applied first in local space, then X, then Y (yaw last in world). That gives the standard yaw-pitch-roll. 

So set `boat.rotation.order = 'YXZ'`, rotation.y = heading, rotation.x = -slopeForwardPitch... careful with signs but we can verify visually — well, we can't. Let's just be consistent.

With order 'YXZ': local axes get yawed first?? Let's think: R = Ry(θ) * Rx(φ) * Rz(ψ). Applied to local +Z: Rz(ψ)*(0,0,1) = (0,0,1). Rx(φ)*(0,0,1) = (0,-sinφ, cosφ). So the bow direction has y = -sinφ → bow up when φ<0. So rotation.x = -atan2(hF-hB, d). ✓ (same as before).

Local +X: Rz(ψ)*(1,0,0) = (cosψ, sinψ, 0). So rotation.z = ψ positive → +X side up. So ψ = atan2(hR - hL, d). ✓

Then yaw rotates both, which is correct because pitch/roll are in the boat's local frame. 

Heading: drift direction. Set boat.rotation.y = angle where forward +Z should equal the tangent of the path. Tangent of position (11 + 5sin(0.1t), 12 + 5cos(0.13t)) w.r.t. t: dx = 0.5cos(0.1t), dz = -0.65 sin(0.13t). The boat's forward world dir after yaw: Ry(θ)*(0,0,1) = (sinθ, 0, cosθ). So θ = atan2(dx, dz).

Fine, but the drift is slow, so the heading barely changes. Good.

Also add a constant offset: y = heightAt(x,z,t) + 0.35 (hull sits partly in water). The hull's center at y=0.25 in local frame; hull half-height ~0.55 → the bottom at -0.3. With a +0.35 offset the hull bottom is at +0.05 — floating above. Let's use offset 0.15 so the hull bottom is slightly submerged. Actually the hull is an ellipsoid centered at y=0.25 with vertical radius 0.55 → bottom at -0.3. Setting group y = heightAt + 0.2 puts the hull bottom at heightAt - 0.1, slightly submerged. Good.

Waves: amplitude up to 1, so boat rides ±1 plus slope tilt. Fine.

Now the sun DirectionalLight: direction = sunDir (from origin toward sun). light.position = sunDir * 100? Set at sunDir * 60 with target at origin. Shadow camera: orthographic, covering island + boat: left/right ±35, top/bottom ±35, near 1, far 200. Map 2048.

Shadow camera needs to cover the island (radius 22) and the boat (12,14) → distance from origin up to ~19 plus boat size 4. Ortho box ±30 around origin should cover. But since the light direction is oblique, the projection... The ortho camera is positioned at light.position looking at target. Its frustum ±30 in the light's local XY covers a 60x60 region perpendicular to the light direction — projecting the island (44 across) is fine.

Set light.position = sunDir.clone().multiplyScalar(80), target at (0,0,0). Shadow near 1, far 200. With radius 30 box, the depth range: distance from light to origin is 80, so far = 80+40 = 150. OK.

Bias: -0.0005 or use normalBias 0.02.

Hemisphere light: sky color 0x88bbdd, ground 0x335544, intensity ~0.6.

Sky addon: 
```ts
import { Sky } from 'three/addons/objects/Sky.js';
const sky = new Sky();
sky.scale.setScalar(450000);
```
But we need a smaller scale for the far plane. Let's set camera far = 2000 and sky scale = 800. Hmm — actually the Sky's shader uses the vertex world position direction; scaling doesn't matter for the gradient, only for making sure it's inside the frustum. With scale 800 (half-size 400) and far 1000 (the box corners at 400*1.732=693 from origin, up to ~730 from camera), fine. Set far 1000.

Wait — but the ocean plane is 400x400 centered at origin, corners at distance ~283 from origin, ~330 from camera. The sky box's inner faces at ±400. So looking toward the horizon we'd see the ocean edge at 330 and the sky beyond. Good.

But fog far must be < 330 so the ocean fully blends to fog color at its edge. Set fog near 60, far 300. Then ocean at 330 → fully fogged → horizon color. But the sky at the horizon: the Sky shader near the horizon gives a bright warm color. Fog color should match. Let's use fog color close to the sky's horizon color. With sun elevation 18°, the horizon is warm-ish. I'll pick 0x9ec8dc... Let me instead just set the fog color to a pale warm blue like 0xA8C8D8 and the sky addon will roughly match at the horizon. Good enough.

Hmm, actually the Sky addon at the horizon with a low sun gives quite bright whiteness (the sky shader includes a "horizon" term? The Preetham model). It's fine.

Actually, maybe avoid Sky addon complexity and its far-plane issues? It's simpler to write my own sky dome with a gradient shader matching my ocean's reflection exactly. But the spec allows either. Sky addon gives a nicer look (sun disc + atmospheric scattering). Let's use it. Need `Sky` type declaration — it's part of three's addons typings (three/addons/objects/Sky.js has types in @types/three? The `three` package ships its own types since r150+ including addons). With `import * as THREE from 'three'` and `import { Sky } from 'three/addons/objects/Sky.js'`, tsc should resolve if the project has three's types. Assume it works (it's the standard pattern).

Sky material uniforms: 'turbidity', 'rayleigh', 'mieCoefficient', 'mieDirectionalG', 'sunPosition'. Set:
```ts
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
skyUniforms['turbidity'].value = 8;
skyUniforms['rayleigh'].value = 2;
skyUniforms['mieCoefficient'].value = 0.005;
skyUniforms['mieDirectionalG'].value = 0.8;
skyUniforms['sunPosition'].value.copy(sunDir);
```

Note: in Sky addon, sunPosition is the direction (normalized) — yes.

Also, scene.environment could be set from the sky for nice PBR reflections. Using PMREMGenerator with the sky is typical. That adds a nice touch for the boat/leaves. Let's do it: 
```ts
const pmrem = new THREE.PMREMGenerator(renderer);
const skyScene = new THREE.Scene(); // hmm, need sky in its own scene
```
The standard example:
```js
const renderTarget = pmremGenerator.fromScene(sky as any);
scene.environment = renderTarget.texture;
```
Actually in the official example: `scene.environment = pmremGenerator.fromScene(sky).texture;` — hmm, fromScene takes a Scene. In the sky example they do:
```js
let renderTarget = pmremGenerator.fromScene(sky);
```
Wait no, they do `scene.environment = pmremGenerator.fromScene( sky ).texture;` where sky is a Sky mesh (Mesh extends Object3D). Hmm, fromScene expects a Scene but works with any Object3D? The signature is `fromScene(scene: Scene, sigma?, near?, far?)`. Passing a Mesh would be a type error under strict TS. I could do `pmrem.fromScene(sky as unknown as THREE.Scene)`. That's a hack but compiles. Alternatively create a temp Scene and add the sky. But a mesh can only have one parent; if I add it to the temp scene then back... Actually environment mapping from the sky is a nice-to-have. Let's do it carefully: create the sky, add to scene, then generate env from a separate scene containing a *second* Sky instance? Simplest: skip environment, or set scene.environment = null and rely on lights.

Actually a nicer, cheap approach: use the PMREM from a temporary scene holding the sky before adding to the main scene? The sky mesh doesn't need to be in a scene to be rendered by fromScene... but fromScene requires a Scene. Let's just do:

```ts
const envScene = new THREE.Scene();
const skyForEnv = new Sky();
skyForEnv.scale.setScalar(10000);
(envScene as any).add(skyForEnv);
```
Hmm, that duplicates the sun uniforms. Meh — but it's ~10 lines. Let me include it because it greatly improves PBR look (metal/rough boat hull). Actually our materials are mostly rough non-metal; the env adds subtle ambient reflection. Worth it? It also costs a one-time PMREM render. Let's include it with the type cast to avoid TS issues:

```ts
const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileSkyShader?...
```
I'll do:
```ts
const envScene = new THREE.Scene();
envScene.add(sky); // temporarily
const rt = pmrem.fromScene(envScene, 0, 0.1, 1000);
scene.environment = rt.texture;
scene.add(sky); // move it to the main scene (add() reparents)
```
That works: add to envScene, generate, then add to scene (which removes from envScene). Sky scale 400 with the PMREM camera near/far... fromScene uses its own cube camera with near/far as given. The sky box half-size 400 → within far 1000. Good. But wait: `fromScene(scene, sigma=0, near=0.1, far=100)` — default far is 100! Must pass far explicitly. Use `pmrem.fromScene(envScene, 0, 1, 1000)`. Since the sky box is at 400, near 1 far 1000 works.

Then dispose pmrem.

Also `rt.texture` — assign after generation. Fine.

Hmm, one caveat: the Sky material is a ShaderMaterial and PMREM renders it into a cubemap; works in the official example. Good.

Now, the ocean shader needs the sky reflection — I'll approximate with a gradient matching the Sky output roughly. Alternatively use the env map: sample `envMap` in the water shader? We could pass scene.environment as a uniform... Actually simpler: in the water fragment shader, compute a fake sky gradient. Since the ocean is a ShaderMaterial, using an env map is doable: `textureCube(uEnv, R)` — but PMREM textures need special sampling (PMREM uses a special layout). Don't. Use the analytic gradient.

Let's define sky colors:
- zenith: vec3(0.13, 0.32, 0.62) — hmm with the Sky addon and low sun, the zenith is a deep blue. Let's use (0.18, 0.38, 0.68).
- horizon: vec3(0.75, 0.83, 0.88) — pale.
- sun color: vec3(1.0, 0.85, 0.6) warm.

Water reflection will use these; the fresnel-mixed color should look plausible.

Now let's write the water shader carefully.

```glsl
// vertex
uniform float uTime;
varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

vec3 gerstnerOffset(...)  // returns displacement

void main(){
  vec3 p = position; // plane in XY before rotation? 
```
Careful: I'll create a PlaneGeometry(400,400,256,256) and rotate the mesh by -PI/2 around X so it lies in the XZ plane. Then `position` in local space is (x, y, 0), and the world position is (x, 0, -y) after rotation... That complicates the wave function because I need world x,z.

Better: build the geometry and rotate it in geometry space: `geo.rotateX(-Math.PI/2)`. Then the vertex positions are already in world-ish coordinates (x, 0, z). Then the mesh at origin with no rotation. Then in the vertex shader, `position.xz` are the world xz. 

So:
```ts
const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);
```
After rotateX(-π/2): a point (x, y, 0) → (x, 0*?...). Rotation about X by -90°: (x, y, z) → (x, y cos(-90) - z sin(-90), y sin(-90) + z cos(-90)) = (x, 0*y + z*1... let me compute: cos(-90)=0, sin(-90)=-1. y' = y*0 - z*(-1) = z. z' = y*(-1) + z*0 = -y. So (x,y,0) → (x, 0, -y). Yes, plane in XZ. Good.

Vertex shader:
```glsl
vec3 p = position; // (x, 0, z)
float t = uTime;
// accumulate
vec2 xz = p.xz;
float h = 0.0;
vec2 disp = vec2(0.0);
// wave loop unrolled with constants
```
I'll write the waves as a macro-ish unrolled block, or use arrays:

```glsl
const int NW = 4;
uniform vec4 uWaveA[NW]; // dir.x, dir.z, wavelength, amplitude
```
Using a uniform array is cleaner and lets JS drive it — but then heightAt must use the same constants in JS. Since both are hardcoded in the file, either way works. Using uniforms means I define the wave data once in TS and pass it, and JS heightAt uses the same array. That's the safest for consistency. 

Let's do that: define in TS:

```ts
type Wave = { dirX: number; dirZ: number; len: number; amp: number; steep: number };
const WAVES: Wave[] = [...];
```
Precompute normalized dir and k = 2π/len, omega = sqrt(9.81*k).

heightAt(x, z, t): Σ amp * sin(k*(dirX*x + dirZ*z) - omega*t).

Shader uniform: `uniform vec4 uWaves[4]` where xy = dir, z = k, w = amp; and `uniform vec2 uWaveOmega[4]`? Pack omega into another vec4: `uniform vec4 uWaveInfo[4]` with (k, amp, omega, steepness). Let's use two arrays or one array of vec4 + one of vec2. Simpler: uniform vec4 uWave[4]; (dirX, dirZ, k, amp) and uniform float uOmega[4]. Hmm, two arrays. Actually let's pack into vec4 pairs: `uniform vec4 uWaveA[4]; // dir.x, dir.z, k, amp` and `uniform vec4 uWaveB[4]; // omega, steep, 0, 0`. Fine, or just compute omega in the shader as sqrt(9.81*k) — that's a per-vertex sqrt of a uniform; compilers might handle it but it's per vertex. Just precompute both in a single vec4 array of 4 components... I need dirX, dirZ, k, amp, omega = 5 values. Use two arrays: vec4 uWave[4] (dirx, dirz, k, amp) and float uOmega[4]. That's fine.

Actually simpler: pass `vec4 uWaves[4]` = (dirx, dirz, k, amp) and `vec4 uWavesB[4]` = (omega, steepness, phaseOffset, unused). Eh, just use float array uOmega[4]. Arrays of floats as uniforms are fine in GLSL ES 1.0? Yes, `uniform float uOmega[4];`.

Hmm, indexing a uniform array with a loop index: allowed in GLSL ES 1.0 for uniforms (constant expressions or loop indices are allowed for uniform arrays). Yes, vertex shaders support dynamic indexing of uniform arrays in ES 1.0 (uniform arrays can be indexed with non-constant expressions in vertex shaders). Actually the restriction applies to samplers and arrays of samplers. Uniform arrays in vertex shaders can be dynamically indexed. Fine.

But to be safe, unroll with a loop `for (int i = 0; i < 4; i++)` with constant bounds — that's the standard pattern and works with uniform arrays.

But careful: `uWaves[i]` where uWaves is `uniform vec4 uWaves[4]` — indexing with loop index i is allowed in vertex shader ES 1.0 (it says "uniform arrays can be indexed with any expression in vertex shaders"? The spec says indexing must be a constant-index-expression in fragment shaders for some things). In vertex shaders, general indexing of uniforms is supported. I'll do it in the vertex shader only for displacement, and in the fragment shader I'll use the varying normal (no wave arrays needed). Good — that avoids fragment dynamic indexing entirely.

Detail waves for normals: also computed in the vertex shader and passed via a varying, or computed in the fragment shader with hardcoded constants. Since it's just for normal detail, do it in the vertex shader using position.xz and uTime → add to the normal. But per-vertex high-frequency detail over a 1.56-unit grid will alias. Better to compute high-frequency normal detail in the fragment shader as a procedural function of world xz and time (cheap sin/cos). Let's do that in the fragment shader with hardcoded constants (no need to match JS heightAt since it's normal-only detail).

Fragment detail normal:
```glsl
vec2 q = vWorld.xz;
float t = uTime;
vec2 d = vec2(0.0);
// two small ripples
d += vec2(cos(q.x*0.9 + q.y*0.4 - t*2.3), cos(q.y*1.1 - q.x*0.3 - t*1.9)) * 0.02; ...
```
Hmm, let me just add analytic derivative terms:
```
float a1 = 0.06, k1 = 1.2; vec2 dir1 = vec2(0.8,0.6);
float a2 = 0.04, k2 = 2.1; vec2 dir2 = vec2(-0.5,0.86);
float a3 = 0.025, k3 = 3.7; vec2 dir3 = vec2(0.95,-0.31);
dHdx = Σ a_i * k_i * dir_i.x * cos(k_i * dot(dir_i, q) - omega_i * t)
```
with omega_i = sqrt(9.81*k_i). Compute these as constants inline.

Then the perturbed normal: N = normalize(vec3(-dHdx + detailDx, 1, -dHdz + detailDz)).

Actually I'll pass the base normal from the vertex shader (from the big waves) and then perturb using the detail derivative in the fragment: N = normalize(vNormalW + vec3(-dx, 0, -dz))? That's not exactly right but works OK visually: tangent-space-ish perturbation. Since the base normal ≈ (n.x, n.y, n.z) with n.y ~ 1, adding (-dx, 0, -dz) where dx,dz are the detail slopes is approximately correct. Good.

Now foam. Foam based on:
1. Crest foam: `smoothstep(0.55, 1.0, vH / maxAmp)`. Actually vH is the sum which ranges ±0.99. Crest foam when vH > 0.5.
Better: use a "Jacobian"/steepness approximation. Simple approach:
```
float crest = smoothstep(0.35, 0.85, vH);
float foamNoise = ... procedural
float foam = crest * foamNoise;
```
2. Shore foam: ring around the island: `float d = length(vWorld.xz); float shore = smoothstep(26.0, 20.0, d);` combined with noise and time to animate. But the island's shoreline is at r≈21 and the water there... Actually the water surface at r < 21 is inside the island (the island is above water there)... no — the island occupies r<21 above water. The ocean plane extends through the island region at y≈0±1, and the island geometry covers it. Where the island height > wave height, the island is visible; where the wave crest exceeds the island height near the shore, water is visible in front. So the "shoreline" on the water plane is around r=21, but the water plane under the island is hidden.

Shore foam ring: foam = smoothstep(24, 19, d) * noise — visible only where the water is visible, i.e., r>~21 mostly. Use `float ring = smoothstep(25.0, 20.0, d);` giving foam fading in as we approach the island. And add some wave-driven pulsation. Good.

Also, the boat could use a wake — skip.

Let me now write the fragment shader colors. Also should I add `#include <fog_pars_fragment>` etc.? For a custom ShaderMaterial with scene.fog, I need to add fog manually: `fog: true` in the material params plus the fog chunks:
```glsl
#include <fog_pars_fragment>
...
#include <fog_fragment>
```
And in the vertex shader `#include <fog_pars_vertex>` / `#include <fog_vertex>` which needs `vFogDepth` computed from mvPosition. The chunks:
- fog_pars_vertex: `varying float vFogDepth;` (for non-exp2 and exp2? Actually fog_pars_vertex declares `varying float vFogDepth;`)
- fog_vertex: `vFogDepth = -mvPosition.z;` requires an `mvPosition` variable in scope.
- fog_pars_fragment declares uniforms fogColor, fogNear, fogFar (or fogDensity) and varying vFogDepth.
- fog_fragment: mixes gl_FragColor.rgb with fogColor.

Since ShaderMaterial with `fog: true` auto-injects the fog uniforms (FogColor etc.) into the shader? Yes — WebGLProgram adds fog uniforms when material.fog is true. And the definitions come from the include chunks. So I need `#include <fog_pars_vertex>`, `#include <fog_vertex>` (with mvPosition defined), and in the fragment `#include <fog_pars_fragment>` and `#include <fog_fragment>` at the end (which uses gl_FragColor). Since I write to gl_FragColor at the end, include fog_fragment after.

Note: fog_fragment chunk in recent three versions:
```glsl
#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif
```
Yes. Good.

Also, tone mapping: ShaderMaterial output is not tone-mapped automatically? Actually the renderer applies tone mapping in the material's fragment shader via `#include <tonemapping_fragment>` and `<colorspace_fragment>`. For a raw ShaderMaterial, you must include them manually or the output won't be tone mapped/encoded. Since renderer.outputColorSpace = sRGB and toneMapping = ACESFilmic, built-in materials include those chunks. For my custom ShaderMaterial I should add:
```glsl
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
at the end. These chunks reference `gl_FragColor`. And they need the tone mapping uniforms/defines which the renderer injects for ShaderMaterial? The renderer injects tone-mapping defines (TONE_MAPPING, toneMappingExposure uniform) into all materials' fragment prefix? Let me recall WebGLProgram: it adds `getToneMappingFunction` and prefix defines for tone mapping based on `parameters.toneMapping` which comes from `material.toneMapped ? renderer.toneMapping : NoToneMapping`. This applies to ShaderMaterial too. Yes — in WebGLPrograms, `toneMapping: material.toneMapped ? renderer.toneMapping : NoToneMapping`. And the prefix includes the tone mapping function and `uniform float toneMappingExposure`. So including the chunks works for ShaderMaterial. 

Similarly colorspace_fragment: `gl_FragColor = linearToOutputTexel( gl_FragColor );` — the function is defined in the prefix for all materials. Yes.

So add both includes at the end. Good.

Alternatively set `material.toneMapped = true` (default).

Now let's write the code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
```

Wait — do I need OrbitControls? Spec says camera at exactly (35,12,35) looking at (0,2,0); OrbitControls allowed if they start there. I'll skip OrbitControls to avoid the dependency and keep the camera fixed. Actually the camera should "keep this view". Just set position and lookAt. Fine, no controls.

Strict TS: need to be careful with types. `(window as any)` for globals.

Let me write the whole file.

```ts
const scene = new THREE.Scene();

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);
document.body.style.margin = '0';
```
Also set `document.body.style.overflow = 'hidden'` and canvas display block.

Camera:
```ts
const camera = new THREE.PerspectiveCamera(60, window.innerWidth/window.innerHeight, 0.5, 1000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```

Wait, spec says camera at exactly (35,12,35) looking at (0,2,0). FOV not specified; 60 is fine but might place the sun at the frame edge. Fine.

Fog:
```ts
scene.fog = new THREE.Fog(0xa9c6d6, 70, 300);
```
Hmm, fog near 70 far 300 with the ocean extending to 330 → the far edge is fully fogged. But the island at radius 22 is within 70 of the camera? Distance from camera (35,12,35) to island center is ~50 → less than fogNear 70, so no fog on the island. Good. The boat at (12,0,14): distance ~ sqrt(23²+12²+21²) = sqrt(529+144+441)= sqrt(1114)=33 → no fog. Good.

Sky sun position: fog color must match the sky at the horizon. Let's compute later; I'll use 0xbcd3e0-ish. Hmm. With Sky + turbidity 8 + rayleigh 2, the horizon is fairly bright whitish-blue. I'll use 0xA8C4D4.

Let me pick sun elevation 18°, azimuth 215°.
phi = 72°, theta = 215°.
x = sin72 * sin215 = 0.951 * (-0.574) = -0.546
z = sin72 * cos215 = 0.951 * (-0.819) = -0.779
y = cos72 = 0.309
sunDir = (-0.546, 0.309, -0.779) normalized (already unit).

Camera forward = (-0.693, -0.198, -0.693). dot = 0.378 - 0.061 + 0.540 = 0.857 → angle 31°. Hmm nice, sun is 31° off-axis. With fov 60 (half 30 vertical, ~46 horizontal at aspect 1.78), the sun is within the frame near the top. 

Now the DirectionalLight position: sunDir * 90 → (-49, 27.8, -70). Shadow camera ortho ±35, near 1, far 200 (distance from light to origin is 90, so far must be > 90+35=125; set far 250).

Let's now do the ocean.

```ts
interface WaveDef { dx: number; dz: number; len: number; amp: number; }

const WAVES: WaveDef[] = [
  { dx: 0.94, dz: 0.34, len: 42, amp: 0.50 },
  { dx: -0.55, dz: 0.83, len: 23, amp: 0.28 },
  { dx: 0.33, dz: -0.94, len: 12.5, amp: 0.14 },
  { dx: 0.87, dz: 0.49, len: 7.0, amp: 0.07 },
];
```
Normalize dirs. k = 2π/len, omega = sqrt(9.81*k).

For the shader, pass arrays:
```ts
const waveData: THREE.Vector4[] = WAVES.map(w => new THREE.Vector4(w.dx, w.dz, k, w.amp));
const omega = WAVES.map(w => Math.sqrt(9.81 * k));
```
Uniform: `uWaves: { value: waveData }` and `uOmega: { value: omega }`.

heightAt:
```ts
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < WAVES.length; i++) {
    const w = WAVES[i];
    const k = TWO_PI / w.len;
    const om = Math.sqrt(9.81 * k);
    h += w.amp * Math.sin(k * (w.dx * x + w.dz * z) - om * t);
  }
  return h;
}
```
Make dirs normalized in the definition (I'll write them normalized already, or normalize in code and store both). Easier: store dx,dz normalized when building the array, and use the same array in both JS and the uniform. But heightAt uses WAVES raw. Let me compute normalized values:

w1: (0.94, 0.34) → len = sqrt(0.8836+0.1156)=sqrt(0.9992)=0.9996 ≈ 1. Good, nearly normalized. 
w2: (-0.55, 0.83) → 0.3025+0.6889=0.9914 → 0.9957.
w3: (0.33,-0.94) → 0.1089+0.8836=0.9925 → 0.9962
w4: (0.87,0.49) → 0.7569+0.2401=0.997 → 0.9985

Close enough to unit; but to be exact let me normalize in code and store the normalized values in a shared array used by both the uniform and heightAt. I'll build `const waveParams = WAVES.map(...)` returning {dx, dz, k, amp, omega} and use it everywhere. heightAt uses waveParams.

Ocean geometry and material:

```ts
const oceanGeo = new THREE.PlaneGeometry(400, 400, 256, 256);
oceanGeo.rotateX(-Math.PI/2);
```
Wait: after rotating, is the geometry's normal +Y? PlaneGeometry's normals are +Z; rotating by -90° about X maps +Z to... (0,0,1) → y' = 0*cos - 1*sin(-90) = 1... let's compute: y' = y cosθ - z sinθ = 0*0 - 1*(-1) = 1. z' = y sinθ + z cosθ = 0*(-1) + 1*0 = 0. So the normal becomes (0,1,0). Good — the plane faces up. And the winding stays correct.

Ocean material:

```ts
const oceanMat = new THREE.ShaderMaterial({
  uniforms: THREE.UniformsUtils.merge([...]) // or plain object
  vertexShader, fragmentShader,
  fog: true,
  side: THREE.DoubleSide? // FrontSide is fine
});
```
Note: with fog: true, three injects fog uniforms. Good.

Uniforms:
```ts
{
  uTime: { value: 0 },
  uWaves: { value: waveVec4 },
  uOmega: { value: omegaArr },
  uSunDir: { value: sunDir.clone() },
  uDeep: { value: new THREE.Color(0x02121e) },
  uShallow: { value: new THREE.Color(0x0b5f63) }, // teal
  uSkyZenith: { value: new THREE.Color(0x1a4b8c) },
  uSkyHorizon: { value: new THREE.Color(0xbcd6e6) },
  uSunColor: { value: new THREE.Color(0xffe0b0) },
  uIslandRadius: {value: 21.0}
}
```
Colors set with THREE.Color are in sRGB by default? `new THREE.Color(0x...)` — with color management enabled (default since r152), `Color.setHex` converts sRGB→linear working space by default (setHex(hex, colorSpace = SRGBColorSpace)). So the uniform value is linear-space — good for a linear renderer output pipeline. So in the shader, colors are linear. Good.

Vertex shader:

```glsl
uniform float uTime;
uniform vec4 uWaves[4];
uniform float uOmega[4];

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

void main() {
  vec3 p = position;
  vec2 xz = p.xz;
  float h = 0.0;
  vec2 dh = vec2(0.0);
  vec2 disp = vec2(0.0);
  for (int i = 0; i < 4; i++) {
    vec2 dir = uWaves[i].xy;
    float k = uWaves[i].z;
    float amp = uWaves[i].w;
    float phase = k * dot(dir, xz) - uOmega[i] * uTime;
    float s = sin(phase);
    float c = cos(phase);
    h += amp * s;
    dh += amp * k * dir * c;
    // horizontal gerstner shift
    disp += dir * (amp * 0.45 * c);
  }
  vec3 world = vec3(p.x + disp.x, h, p.z + disp.y);
  vWorld = world;
  vH = h;
  vNormalW = normalize(vec3(-dh.x, 1.0, -dh.y));
  vec4 mv = modelViewMatrix * vec4(world, 1.0);
  ...
  gl_Position = projectionMatrix * mv;
  #include <fog_vertex>  // needs mvPosition
}
```
fog_vertex chunk uses `mvPosition`. Let me check the chunk:
```glsl
#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif
```
So I need a variable named `mvPosition`. I'll name it `mvPosition` and also use it for gl_Position. Also `fog_pars_vertex` declares `varying float vFogDepth;`.

Note: the ocean geometry vertices are in "world" coordinates already (mesh at origin), so modelMatrix is identity. But I use modelViewMatrix which handles it.

Now the mesh's model matrix is identity since it's at the origin with no rotation. Fine.

Fragment shader:

```glsl
uniform float uTime;
uniform vec3 uSunDir, uDeep, uShallow, uSkyZenith, uSkyHorizon, uSunColor;
uniform float uIslandRadius;

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_fragment>

float hash(vec2 p){...}
float noise(vec2 p){...}

void main() {
  vec3 N = normalize(vNormalW);
  // detail ripples
  vec2 q = vWorld.xz;
  float t = uTime;
  // 3 detail waves
  vec2 d1 = vec2(0.80, 0.60);
  vec2 d2 = vec2(-0.45, 0.89);
  vec2 d3 = vec2(0.96, -0.28);
  float k1 = 1.15, k2 = 2.35, k3 = 3.9;
  float a1 = 0.05, a2 = 0.025, a3 = 0.012;
  vec2 slope = vec2(0.0);
  slope += a1*k1*d1*cos(k1*dot(d1,q) - sqrt(9.81*k1)*t);
  slope += a2*k2*d2*cos(k2*dot(d2,q) - sqrt(9.81*k2)*t);
  slope += a3*k3*d3*cos(k3*dot(d3,q) - sqrt(9.81*k3)*t);
  N = normalize(N + vec3(-slope.x, 0.0, -slope.y)*1.0);
```
Hmm, `sqrt(9.81*k1)` is a constant expression? It involves k1 which is a local const float, so it's compile-time. Fine, or precompute constants.

Then:
```glsl
  vec3 V = normalize(cameraPosition - vWorld);
  float ndv = max(dot(N, V), 0.0);
  float fres = pow(1.0 - ndv, 5.0);
  fres = clamp(0.02 + 0.98 * fres, 0.0, 1.0);

  vec3 R = reflect(-V, N);
  R.y = max(R.y, 0.0); // avoid sampling below horizon
  float ry = clamp(R.y, 0.0, 1.0);
  vec3 sky = mix(uSkyHorizon, uSkyZenith, pow(ry, 0.45));
  float sunGlint = pow(max(dot(R, uSunDir), 0.0), 900.0);
  sky += uSunColor * sunGlint * 6.0;
  
  // water body colour: deep in troughs, brighter on crests
  float hf = clamp(vH * 0.7 + 0.5, 0.0, 1.0);
  vec3 water = mix(uDeep, uShallow, hf * hf);
  
  vec3 col = mix(water, sky, fres);
  
  // specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N, H), 0.0), 400.0);
  col += uSunColor * spec * 2.5;
  
  // foam
  float crestMask = smoothstep(0.55, 0.95, vH);
  float n = noise(q * 1.7 + vec2(uTime*0.15, -uTime*0.11));
  float foam = crestMask * smoothstep(0.35, 0.8, n);
  float d = length(q);
  float shore = smoothstep(uIslandRadius + 6.0, uIslandRadius - 1.0, d);
  float shoreFoam = shore * smoothstep(0.25, 0.75, noise(q*0.9 + vec2(-uTime*0.25, uTime*0.18)) + 0.4*sin(d*1.5 - uTime*2.0));
  foam = clamp(foam + shoreFoam*0.9, 0.0, 1.0);
  vec3 foamCol = vec3(0.92);
  col = mix(col, foamCol, foam * 0.85);
  
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #include <fog_fragment>
}
```
Order: fog should be applied before tone mapping? In three's standard materials the order is: tonemapping_fragment, colorspace_fragment... actually the standard order at the end of meshphysical_frag is:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
#include <premultiplied_alpha_fragment>
#include <dithering_fragment>
```
Yes! fog comes after colorspace. Good, so fogColor is also in sRGB? Hmm, three converts fogColor to the working color space in the uniform upload... Actually fog color uniform is set as `fog.color` (a THREE.Color, linear-srgb) and the renderer's WebGLUniforms uploads it via `uniform.setValue` for colors: `gl.uniform3f(... color.r, color.g, color.b)` — the Color is in working space (linear). Then fog_fragment mixes it with a gl_FragColor that has already been converted to sRGB output... That's inconsistent-looking but it's how three does it. Hmm, wait, let me re-check: in three r150+, `WebGLUniforms` for a Color uses `setValueV3f(gl, v)` which does `gl.uniform3f(addr, v.r, v.g, v.b)` where v.r is the linear value. And the fog is applied after the colorspace conversion → mixing linear fog color into sRGB output. That's an inconsistency in three but it's what everyone sees. Hmm, actually I recall three's fog chunk applying before tonemapping? Let me check r160 meshphysical_frag ending:

```glsl
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
```
Yes, fog after colorspace. So fogColor is mixed into sRGB output directly, meaning fogColor's raw linear values are used in sRGB space. That means the fog color appears darker/more saturated than expected... Actually three users see this. Hmm, but wait: three's `fog.color` conversion — in `WebGLRenderer` the fog uniform... Let's not worry. I'll just tune the fog color visually to a linear-ish value. Since I can't see it, I'll set the fog color to a value whose linear interpretation in sRGB output looks like the horizon: e.g., new THREE.Color(0xc8dce8) converted to linear gives (0.60, 0.72, 0.79); applied to sRGB output directly gives a fairly bright pale blue. That's fine, close to what I want.

Actually — to match the sky, the horizon in the Sky addon shader is computed in linear space and then tone-mapped. Ugh, matching exactly is impossible without seeing it. I'll pick something reasonable: fog color 0xbfd4e2 → linear ~ (0.51,0.66,0.78). Applied directly as sRGB → a pale blue. Good.

Hmm, but our water shader's sky gradient uses linear colors then tone maps, then mixes fog. Fine.

Let me just pick fog color 0xa8c8dd. Linear: (0.39, 0.57, 0.72). In sRGB space that's a mid-blue. Sky near horizon is bright (near white). Mismatch could look like a visible band at the horizon. To reduce risk, I can pick a brighter fog color, e.g. 0xd6e8f2 → linear (0.69, 0.83, 0.92) → in sRGB that's pale. Good. Let's use 0xd2e4f0.

Honestly the horizon will look fine-ish. Let's go.

For the sky gradient colors in the water shader, I need them in linear space (they're pre-tone-mapping). Use uSkyHorizon = 0x9fc0dc (linear ~0.34,0.53,0.72), uSkyZenith = 0x2f6fb5 (linear ~0.03,0.15,0.45). After ACES tone mapping these get darkened/desaturated a bit. Should look fine.

Deep water color 0x031a24 → linear ~ (0.001, 0.011, 0.018). Very dark. Shallow 0x0e6b70 → linear (0.004, 0.14, 0.15). Hmm, that's dark in linear. Let's use more saturated: deep 0x04192b, shallow 0x1a7f8c. In linear, 0x1a7f8c → r=0.010, g=0.216, b=0.263. That's a nice teal. Good.

Now the sun glint: `pow(dot(R, sunDir), 900)` — with the sun low and the water normal varying, there will be a glitter path. Nice.

Let's also add a subtle reflection of the sun's "sky glow" term: `sky += uSunColor * pow(max(dot(R,uSunDir),0.0), 8.0) * 0.3;` for a broad warm glow. Good.

Now the island.

```ts
const ISLAND_RADIUS = 21;
const ISLAND_PEAK = 9;

function islandHeight(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const t = r / ISLAND_RADIUS;
  let base: number;
  if (t < 1) base = ISLAND_PEAK * Math.pow(1 - t*t, 1.25);
  else base = -1.2 - (r - ISLAND_RADIUS) * 2.2;
  // bumps
  const mask = Math.max(0, 1 - Math.pow(t, 3));
  const n =
    1.7 * Math.sin(x * 0.24 + 1.3) * Math.cos(z * 0.21 - 0.6) +
    1.0 * Math.sin(x * 0.51 - z * 0.47 + 2.2) +
    0.45 * Math.sin(x * 1.05 + z * 0.93 + 0.4);
  return base + n * mask * 0.9;
}
```
Check at r=0: base = 9, mask=1, n at (0,0) = 1.7*sin(1.3)*cos(-0.6) + 1.0*sin(2.2) + 0.45*sin(0.4) = 1.7*0.9636*0.8253 + 0.8085 + 0.1752 = 1.352 + 0.8085+0.175 = 2.33. So the peak is ~11.3. Within 5-15. Good. But it might be off-center — fine.

Hmm, the noise mask `1 - t^3` at t=1 is 0, good; at t=0.9 → 1-0.729 = 0.271, so the noise is small near the shore. Good.

Also the summit must be above water at the center — yes 9-11.

Island mesh:
```ts
const islandGeo = new THREE.PlaneGeometry(72, 72, 160, 160);
islandGeo.rotateX(-Math.PI/2);
const pos = islandGeo.attributes.position as THREE.BufferAttribute;
const colors = new Float32Array(pos.count*3);
for (let i=0;i<pos.count;i++){
  const x = pos.getX(i), z = pos.getZ(i);
  const h = islandHeight(x,z);
  pos.setY(i, h);
}
```
Then compute colors based on height and slope. To get the slope, compute via finite differences of islandHeight.

Color logic:
```ts
const sand = new THREE.Color(0xd9c89a);
const grass = new THREE.Color(0x4e8a3a);
const rock = new THREE.Color(0x6f6a60);
const wetSand = new THREE.Color(0xb8a878);
```
For h < 0.4 → wet sand/ sand; 0.4..1.6 sand → grass blend; > 4 or slope steep → rock.

Let's compute:
```ts
const slope = (islandHeight(x+1,z) - islandHeight(x-1,z)) ... magnitude
```
Let me use a helper `slopeAt(x,z)` returning the gradient length.

color = sand for h<1.2, blend to grass by smoothstep(0.8, 3.0, h), blend to rock by smoothstep(5.5, 8.5, h) + steepness factor.

Let me write:
```ts
const tGrass = smoothstep(1.0, 3.2, h);
const tRock = Math.max(smoothstep(6.5, 9.5, h), smoothstep(0.9, 1.6, slope));
const c = sand.clone().lerp(grass, tGrass).lerp(rock, tRock);
```
Add per-vertex noise variation with a slight color jitter.

Then `islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3))` and `computeVertexNormals()`.

Material: MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0, flatShading: false }). receiveShadow = true, castShadow = true (island casts shadow on itself; may help). The spec says it receives shadows; casting is a bonus.

The colors: THREE.Color values are linear when created from hex (colorManagement). Writing them to a vertex color attribute — three treats vertex colors as linear-srgb working space, so using `color.r` etc. directly is correct. Good.

Now, will the island show a visible seam with the ocean plane at its edge? The island drops below the water so its edge is hidden by the water. But the island plane extends 72x72 → at r>36 the height is very negative (-1.2 - (36-21)*2.2 = -34). The water plane only spans ±200 so it covers it. However, the deep skirt of the island may poke out beyond where the water is? No, the water covers ±200.

But careful: the island's skirt at h=-34 vs the water surface at y≈0±1 — the island is below, hidden. Good. But at the very edge of the island plane (r=36), the height is -34; that's a steep cliff below water, invisible. Fine.

Palm trees. Trees at positions with height between 1.5 and 6:
Choose 8 positions around the island:
```ts
const palmSpots: Array<{x:number; z:number; h:number; rot:number; scale:number}> 
```
I'll generate procedurally: for i in 0..7, angle = i * 2π/8 + 0.3, radius = 7 + (i%3)*2.2 → 7..11.4. Height at that radius: t = r/21 ≈ 0.33..0.54 → base = 9*(1-t²)^1.25: at t=0.4 → 9*(1-0.16)^1.25 = 9*0.84^1.25 = 9*0.803 = 7.2. Hmm that's quite high. Palms at height 7 are fine (they're on the hillside). But palms on a slope. Fine, they'll be at the terrain height.

Actually with peak ~11, radius up to 11 gives heights of 5-9. That's fine — a hill with palms. Maybe better to put palms nearer the shore (r 12-17) where the height is 2-4. Let's use r = 12 + (i%4)*1.5 → 12..16.5. t = 0.57..0.79 → base = 9*(1-0.32)^1.25=9*0.617=5.5 down to 9*(1-0.62)^1.25=9*0.31=2.8. Good, heights 2.8-5.5 plus noise.

Trunk: curved. Build with TubeGeometry along a CatmullRomCurve3:
```ts
const pts = [];
for (let i=0;i<=6;i++){
  const u = i/6;
  pts.push(new THREE.Vector3(Math.sin(u*Math.PI*0.5)*1.2*(u*u), u*6.0, 0)); // curve leaning
}
const curve = new THREE.CatmullRomCurve3(pts);
const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.22, 8, false);
```
Radius tapering: TubeGeometry has a constant radius. Could scale... acceptable. Or use a custom radius? TubeGeometry radius is fixed. For a taper, I could modify the position/uv? Skip; constant 0.2 radius is fine, or slightly modify by scaling along the curve. Let's keep constant.

Trunk height 6 units. Palms on a hill of height ~5 → trunk top at 11. Fine.

Trunk material: brown, roughness 1.

Leaves: crown at the top of the trunk. The trunk geometry's tip is at pts[last] = (1.2, 6, 0) in local coords. So the crown position in world = tree position + rotated local top. I'll create each trunk mesh positioned at (x, h, z) with a random Y rotation. Then the crown center = treePos + rotateY(localTop, rotY).

For each tree, produce N leaves (e.g., 8) with yaw = i*2π/N + jitter, and a slight pitch (droop) variation.

Instance matrix: compose from position (crown), quaternion (yaw + sway), scale.

Sway: yaw offset = sin(t*1.3 + phase)*0.12, plus a pitch offset = sin(t*0.9 + phase)*0.08.

We need to compose the matrix:
```ts
const q = new THREE.Quaternion();
const e = new THREE.Euler();
e.set(pitch, yaw, roll, 'YXZ')? 
```
Use `q.setFromEuler(new THREE.Euler(pitch, yaw, 0, 'YXZ'))`. Reuse objects to avoid allocation per frame: 56 instances × 60fps = fine even with allocation, but let's use preallocated temp objects.

Actually the leaf geometry extends along +Z with droop in Y; the instance rotation yaw rotates it around Y. Add pitch (rotation about X) for the droop angle: negative pitch lifts the leaf. Let's use pitch = base pitch + sway.

Let me define the leaf geometry so that at t=0 it's at the origin and extends along +Z with a droop:
```ts
function makeLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.55, 3.2, 3, 10); // width 0.55 in x, length 3.2 in y
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  for (let i=0;i<pos.count;i++){
    const x = pos.getX(i);
    const y = pos.getY(i); // -1.6 .. 1.6
    const t = (y + 1.6) / 3.2; // 0..1
    const taper = Math.sin(Math.PI * Math.pow(t, 0.8)) ; // 0 at base and tip
    const nx = x * (0.35 + 1.1*taper);
    const nz = t * 3.2;
    const ny = 0.9 * t - 1.5 * t * t;  // arch up then droop
    pos.setXYZ(i, nx, ny, nz);
  }
  geo.computeVertexNormals();
  return geo;
}
```
Wait: but at t=0 the width should be small (the leaf attaches at the crown) and at t=1 (tip) also small. With taper = sin(π * t^0.8): at t=0 → 0; t=0.5 → sin(π*0.574)=sin(1.80)=0.97; t=1 → sin(π)=0. Good. Width factor 0.35+1.1*taper → at the base it's 0.35*0.55 = ±0.19 wide. Fine.

But the taper at t=0 isn't 0 — the base is a bit wide, fine (fits the crown).

Also the plane is in the XY plane with normal +Z; after displacement, computeVertexNormals gives proper normals. But the vertices are in a plane-ish surface facing +Y now (since z is the length direction and y is the height). Hmm: our leaf lies mostly in the XZ plane (y small, z is length). Normals will point mostly ±Y. That's fine with DoubleSide.

Hmm, but the leaf should be a "blade" that's roughly horizontal, spreading outward. Yes: y small, z outward → a horizontal-ish blade. Good with double-sided material. Palm fronds are like that.

Now instances: 8 trees × 8 leaves = 64 instances. Good (≥30).

InstancedMesh:
```ts
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, totalLeaves);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
leaves.receiveShadow = true;
```
castShadow on leaves with 64 instances: shadow map cost is fine.

Each frame, for each instance:
```ts
const sway = Math.sin(now*1.5 + phase) * 0.10;
const sway2 = Math.sin(now*1.1 + phase*1.7) * 0.06;
const euler = new THREE.Euler(basePitch + sway2, baseYaw + sway, 0, 'YXZ');
q.setFromEuler(euler);
m.compose(crownPos, q, scaleVec);
leaves.setMatrixAt(idx, m);
```
Where basePitch is the droop angle for each leaf (say -0.1 to 0.15 randomly, and the geometry already droops).

Also the crown itself sways slightly — the whole tree isn't animated (only leaves per spec). Fine.

Actually should leaves be positioned relative to the crown? The leaf geometry starts at the origin (base) and extends outward — so the instance position is the crown point. Good. The leaves all emanate from one point — like a palm crown. Good.

Now the boat.

```ts
const boat = new THREE.Group();
boat.position.set(12, 0, 14);
```
Hull: 
```ts
const hullGeo = new THREE.SphereGeometry(1, 24, 16);
hullGeo.scale(1.0, 0.55, 2.2);
```
SphereRadius 1 scaled → 2.2 length? The boat should be about 4 units long → z radius 2.2 gives length 4.4. Good.

Hull material: MeshStandardMaterial({color: 0xf2f2ee, roughness: 0.45, metalness: 0.05}). Add a waterline stripe? Could add a second thin ellipsoid ring — skip.

Position hull at y=0.25? Since it's a full sphere scaled, the bottom is at 0.25-0.55 = -0.3 and the top at 0.8. Let's set hull y = 0.2 → top 0.75, bottom -0.35.

Deck: an ellipsoid flattened: SphereGeometry scaled (0.95, 0.1, 2.0) at y=0.6. Material wood color 0x8a5a33.

Cabin: BoxGeometry(0.9, 0.55, 1.3) at (0, 0.85, -0.3), color 0xd8d8cc. Round it? Fine.

Actually with a sailboat, a cabin box is fine.

Mast: CylinderGeometry(0.045, 0.06, 4.4, 8) at (0, 2.4, 0.25), color 0xdddddd metal.
Hmm, the mast base should be at the deck (y≈0.65) and the top at 0.65+4.4 = 5.05 → center y = 0.65+2.2 = 2.85.

Boom: CylinderGeometry(0.04,0.04,1.8) rotated to lie horizontally along z at y=1.2, z=... The boom extends backward from the mast: from (0, 1.15, 0.25) going to z=-1.5. Center at (0, 1.15, -0.6), rotate about X by π/2 to align with z.

Sail: triangular, from the mast top down. Attach at z≈0.25, spanning y from 0.9 to 4.9, and the leech to z=-1.5 at the bottom. Build the sail geometry with A=(0,0,0), B=(0,3.9,0), C=(0,0,-1.8)? Then place at (0, 0.95, 0.25).

Using my parametrization: A = (0,0,0), B = (0,3.9,0) (up), C = (0,0,-1.8) (aft). P(u,v) = A + v*(B-A) + u*(1-v)*(C-A) = (0, 3.9v, -1.8*u*(1-v)). Bulge in x: x = 0.45*sin(π*u)*(1-v*0.5) — bulge to +x (leeward). Good.

Sail material: white/cloth 0xf5f2e8, roughness 0.9, side DoubleSide.

Total meshes: hull, deck, cabin, mast, boom, sail = 6 ≥ 3. 

Set castShadow/receiveShadow on all.

Then per frame:
```ts
const t = oceanTime;
const px = ..., pz = ...;
boat.position.set(px, heightAt(px,pz,t) + 0.2, pz);
```
Compute pitch/roll by sampling in the boat's local forward/right directions after yaw.

```ts
const yaw = Math.atan2(dx, dz);
boat.rotation.y = yaw;
const fx = Math.sin(yaw), fz = Math.cos(yaw);
const rx = Math.cos(yaw), rz = -Math.sin(yaw);
```
Check: local +Z maps to (sin yaw, 0, cos yaw) ✓. Local +X maps to Ry(yaw)*(1,0,0) = (cos yaw, 0, -sin yaw) ✓.

```ts
const hF = heightAt(px + fx*2, pz + fz*2, t);
const hB = heightAt(px - fx*2, pz - fz*2, t);
const hR = heightAt(px + rx*1.2, pz + rz*1.2, t);
const hL = heightAt(px - rx*1.2, pz - rz*1.2, t);
boat.rotation.x = -Math.atan2(hF - hB, 4.0);
boat.rotation.z = Math.atan2(hR - hL, 2.4);
```
And smooth them a bit? Maybe lerp with a factor for stability. Not necessary.

Note: the boat's y should be the average of the samples rather than the center — using the center height is fine.

Wait, careful: rotation.x with order 'YXZ' — set boat.rotation.order = 'YXZ' at creation. Then setting rotation.y first, etc. — the Euler object stores the angles and order, so order matters only in composition. Fine.

Now, the boat's hull center at y=0.2 local; group at heightAt+0.2 → hull center at heightAt+0.4, bottom at heightAt-0.15. Good.

Drift: 
```ts
const bx = 11 + Math.sin(t*0.11) * 5.0;
const bz = 12 + Math.cos(t*0.13) * 5.0;
```
Max radius from origin: sqrt(16² + 17²) = 23.3 < 25. ✓. But the boat's size adds 2.2 → still under 25? The spec says "staying within 25 units of the origin" — center within 25 is fine; 23.3 + hull half-length 2.2 = 25.5 worst case. Let's reduce: center offset (10, 11), radius 4.5 → max 14.5² + 15.5² = sqrt(210+240)=21.2. Good.

Actually, does the boat collide with the island? Island radius 21 at water level; the boat's path is a circle of radius 4.5 around (10,11), which is at distance sqrt(100+121)=14.9 from the origin — that's INSIDE the island! Oops. The island extends to radius 21. So the boat at (12,0,14) is on the island!

Hmm. The spec says the boat floats at about (12, 0, 14) and the island is centered at the origin with a 30-50 unit width. That means the island's radius is 15-25 — so the boat at radius 18.4 would be on the island if the island's radius is 21.

Conflict in the spec. I need the boat at (12,0,14) (distance 18.4) but also on the water. So the island must be smaller: radius ~15 at water level → island diameter 30 (within the "about 30 to 50 units across"). Then the boat at radius 18.4 is in the water just off the shore. 

So set ISLAND_RADIUS = 15 → island 30 across. Hmm, "about 30 to 50 units across, peak 5 to 15 units above the water". 30 across = radius 15. And the peak must be 5-15 at the center.

But the boat drifting around could hit the island. Let's keep the drift small: center (13,0,14) radius 1.5 → the boat moves between distance 17.5 and 19.6 from the origin. Safe from the island (radius 15). And stays within 25. ✓

But at (12,14) the boat is near the shore, which is nice — the shore foam will be visible. The shore foam ring should be centered at radius ~15.

Hmm, but wait: if the island's radius is 15, the shoreline is at r=15. The foam ring at d≈15-20. The boat at 18.4 sits in the foam region — fine, boats near shore.

Let's use ISLAND_RADIUS = 15.5 and peak 9. Then the island spans 31 units — "about 30 to 50" ✓.

Boat drift: center (12.5, 0, 14) radius 1.8. Min distance from origin: 18.9-1.8 = 17.1 > 15.5 ✓ (with the hull half-length 2.2, the closest point is 14.9 — just at the shoreline). Hmm, that could clip into the island. Reduce drift radius to 1.2, and center (13,0,14.5): distance 19.4, min 18.2, minus hull 2.2 = 16 > 15.5. OK, tight but safe. Actually the island terrain at r=15.5 is at height 0 and drops beyond; the hull floats at y≈0.2, and the island at r>15.5 drops below water quickly. Even if the boat goes over r=15.5, it's over water. Fine.

Let's do center (12.5, 14.5) with radius 1.5: distance = 19.2; range 17.7-20.7. Boat hull extends 2.2 → 15.5 at the closest. Hmm, exactly at the shore. It's fine visually (the boat floats above water).

Actually simpler: keep the boat nearly stationary at (12, 0, 14) with a tiny drift of 1.0. That's within spec ("it may drift slowly"). Let's do drift radius 1.2.

Palm positions: r between 6 and 11 → within the island radius 15.5. Heights there: t = 0.39..0.71, base = 9*(1-t²)^1.25: at t=0.39 → 9*(0.848)^1.25 = 9*0.814=7.3; at t=0.71 → 9*(0.496)^1.25=9*0.417=3.75. Good.

Now the shadow camera covers ±30 → island (31 across) and boat (at 19 from origin). Use ±35 with the light at distance 90. Ortho ±35.

Now performance: ocean 256×256 segments = 65,536 quads → 131k triangles. That's fine for a mid-range GPU. The vertex shader with 4 waves is cheap. The fragment shader does noise (a few sin/cos) — fine at 1080p.

Let me reduce to 200×200 to be safer? Spec says "at or below 256 x 256". I'll use 220. Hmm, 256 is fine. Let's use 240 for a balance... I'll just use 256; it's within the spec.

Actually, wait — with a 400-unit plane and 256 segments, the cell size is 1.56 units. The wave with L=7 has a wavelength of 7 → about 4.5 cells per wavelength: under-sampled, will alias. Not a big issue.

Maybe drop the smallest wave (L=7) to reduce aliasing; instead, keep the detail ripples in the fragment normal (which is where they matter most). Waves: L = 48, 26, 14, and amplitudes 0.45, 0.28, 0.15 → total 0.88 → crest-to-trough 1.76. Good.

Actually I want a crest-to-trough of at least 0.5 to be "clearly visible" — 1.76 is good.

Let's finalize waves:
1. dir (0.95, 0.31), len 46, amp 0.45
2. dir (-0.53, 0.85), len 25, amp 0.28
3. dir (0.30, -0.95), len 13, amp 0.15
4. dir (0.88, 0.47), len 7.5, amp 0.07 (mostly for normals; contributes a tiny bit of height)

Total amp 0.95 → 1.9 crest-to-trough. Good.

Now: the horizon. The ocean plane at ±200 with fog far 300. The plane's far edge from the camera: the camera at (35,12,35), the corner (-200, 0, -200) is at distance sqrt(235² + 12² + 235²) = 332. With fog far 300 → fully fogged. But other directions: the edge at (200,0,-200) is at distance sqrt(165² + 235²) = 287 → mostly fogged (smoothstep(70,300,287) = 0.94). Good. And (200,0,200): distance sqrt(165²+165²+12²)=233 → fog factor 0.72. Hmm, so the ocean in that direction is 72% fogged but not fully, so you'd see the edge of the plane at 233 units away as a hard line between the ocean and the sky. Actually the plane extends to ±200 in both x and z; from the camera at (35,35), the near edge in the +x+z direction is at x=200,z=200 → the plane edge is 233 units away and only 72% fogged → visible seam.

To avoid this, make the ocean plane bigger than needed or increase fog. Since fog far=300 and the plane corner in the +x+z direction is at 233... The plane's edge in the +x+z direction is at (200, 200) relative to the camera at (35,35), so the distance to the edge point directly along the diagonal (200,200) is sqrt(165²+165²)=233.

Options: enlarge the plane to 800x800 but keep the segments at 256 → cells of 3.1 units, too coarse for waves. Alternatively use fog far = 200 and near = 40. Then the edge at 233 is fully fogged. But then the island (distance ~50) starts fogging at 40... the island is at 50 from the camera → 5% fog, fine. The boat at 33 → no fog. OK! Let's use fog near 45, far 230. Hmm, at 233 it's just barely fully fogged. Make far = 210: then the edge at 233 is fully fogged, and the far ocean in the -x-z direction fades to fog at 210. That's a good horizon distance.

But wait: the ocean corners in the -x,-z direction are at 332; fully fogged. Good. And the +x,+z direction at 233, fully fogged if far ≤ 220. Good. Use near 50, far 220.

Then the sky above the fog line: the ocean fades to fog color at ~220, and the sky horizon must be the same color, else there's a visible band. The Sky's horizon color at the horizon... whatever, it'll be close enough. To help, I could make the fog color a bit brighter.

Alternatively, avoid the plane-edge problem entirely: don't use fog on the ocean but make the plane huge (e.g., 1000x1000) with a radial fade in the shader... Actually a neat trick: keep 400x400 for the detailed waves and add a large flat "distant ocean" plane (2000x2000) at y=0 with a simple color drawn behind. But then the seam at the edge of the detailed plane may show since the waves ±1 are visible against a flat sea. Hmm.

Simplest: use fog far=220 and accept it.

Actually, another consideration: with fog far 220 the far ocean becomes completely flat-colored, losing the wave detail in the distance — but that's realistic for the horizon.

OK.

Alternatively use exponential fog (FogExp2) — smoother. With density d, fogFactor = 1 - exp(-(d*depth)²). For depth 220 to be ~1: d*220 ≈ 2.2 → d = 0.01. At depth 50 (island): d*50 = 0.5 → 1-exp(-0.25) = 0.22 → 22% fog on the island. Too much. Linear fog is easier to control. Use THREE.Fog(0xd2e4f0, 60, 240).

Hmm, at depth 240 the plane edge in the +x+z direction is at 233 → 0.96 fogged. Fine.

But also the sky: at the horizon the sky color must be similar. I'll accept.

Actually, I could make the ocean plane 500x500 with 256 segments (cells of 1.95). Then the +x+z edge is at 285 and the -x-z corner at 420. Then fog far = 300 works and everything at the +x+z edge (285) is 0.95 fogged. Meh, similar. Keep 400x400.

Let's use fog near 55, far 235, color 0xcfe3ee.

Hmm, one thing: the boat at distance ~34 and the island at 50 → tiny fog. Good.

Now lights:
```ts
const sun = new THREE.DirectionalLight(0xfff0d6, 2.6);
sun.position.copy(sunDir).multiplyScalar(90);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -38; right = 38; top = 38; bottom = -38; near = 10; far = 200;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sun); scene.add(sun.target);
```
The shadow camera near/far: light at distance 90 from the origin; the shadow camera looks at the target (0,0,0). Objects are within ~40 of the origin, so along the light direction they're between 50 and 130. near 10, far 200 covers it. ✓

Also `sun.shadow.camera.updateProjectionMatrix()` — three does it automatically when the light is added? The shadow camera's projection is updated in the shadow map render. Setting the values before the first render is fine; three calls `shadow.camera.updateProjectionMatrix()` in WebGLShadowMap? It computes the shadow camera matrices each frame via `light.shadow.updateMatrices(light)` which calls `shadowCamera.updateProjectionMatrix()`? Let me check: DirectionalLightShadow.updateMatrices does:
```js
const shadowCamera = this.camera;
...
shadowCamera.updateMatrixWorld();
```
It doesn't call updateProjectionMatrix. But WebGLShadowMap calls `shadow.updateMatrices(light)` each frame, and the projection matrix is only updated if... Hmm. In three, `LightShadow.updateMatrices` does not update the projection. However, `DirectionalLightShadow` — let me recall... In WebGLShadowMap.render:
```js
if (shadow.autoUpdate === false && shadow.needsUpdate === false) continue;
...
shadow.updateMatrices(light);
```
And `LightShadow.updateMatrices` includes `shadowCamera.updateMatrixWorld()`. The projection matrix — for OrthographicCamera, changing left/right requires updateProjectionMatrix(). Many examples set `light.shadow.camera.left = -X` and it works because... hmm, actually the camera's projection matrix is computed lazily? No. In three, `LightShadow` constructor sets up the camera with default values and the projection matrix is computed in the WebGLShadowMap via `shadow.camera.updateProjectionMatrix()`? Let me check `DirectionalLightShadow`: it's `class DirectionalLightShadow extends LightShadow { constructor(){ super(new OrthographicCamera(-5,5,5,-5,0.5,500)); } }`. And in WebGLShadowMap.render, before rendering each light: `shadow.updateMatrices(light)` then it uses `shadow.camera.projectionMatrix`. 

Hmm, actually I recall examples doing `light.shadow.camera.updateProjectionMatrix()` after changing the frustum. To be safe, call it explicitly. Yes, I'll call `sun.shadow.camera.updateProjectionMatrix()`.

Hemisphere light:
```ts
const hemi = new THREE.HemisphereLight(0xa8d4ff, 0x2a4a3a, 0.55);
```
Also a small ambient? Hemi is enough.

Sky setup:
```ts
const sky = new Sky();
sky.scale.setScalar(400);
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['turbidity'].value = 6;
skyMat.uniforms['rayleigh'].value = 1.6;
skyMat.uniforms['mieCoefficient'].value = 0.006;
skyMat.uniforms['mieDirectionalG'].value = 0.82;
skyMat.uniforms['sunPosition'].value.copy(sunDir);
scene.add(sky);
```
Note the Sky material is typed as `Material` in the addon's typings? `Sky extends Mesh<BufferGeometry, ShaderMaterial>`? In the three typings for Sky.js: 
```ts
export class Sky extends Mesh<BoxGeometry, ShaderMaterial> { ... }
```
Then `sky.material` is ShaderMaterial → `.uniforms` is `{ [uniform: string]: IUniform }`. Accessing `skyMat.uniforms['turbidity'].value = 6` is fine with strict TS.

Hmm, does `@types/three` (or three's bundled types) declare Sky properly? Since r150ish, three ships its own .d.ts for addons? Actually no — three ships `src/**/*.d.ts`? Let me think: the npm package `three` includes `build/three.module.js` and `examples/jsm/**`. TypeScript users typically install `@types/three` which includes `three/examples/jsm/...` declarations mapped to `three/addons/...`? Since three r152+, the package includes TypeScript declarations? No — three does not ship types; @types/three does, and it declares modules `three/addons/*`? @types/three has `examples/jsm/controls/OrbitControls.d.ts` etc. and the `three/addons` path maps via package.json exports? @types/three's package.json has typesVersions? Hmm.

The prompt explicitly says "Addons from 'three/addons/...'" and "must compile with tsc --strict with zero errors", implying the environment has types for addons. I'll trust it. To be safe with the ShaderMaterial cast, I'll write:

```ts
const skyUniforms = (sky.material as THREE.ShaderMaterial).uniforms;
```
That's safe regardless of whether the material is typed as Material or ShaderMaterial.

And for the PMREM: `pmrem.fromScene(envScene, 0, 1, 1000)` — signature `fromScene(scene: Scene, sigma?: number, near?: number, far?: number): WebGLRenderTarget`. Good.

Hmm, one concern: PMREMGenerator.fromScene renders the scene with a cube camera; the Sky mesh at scale 400 → within near 1 far 1000. But the cube camera is at the origin by default? fromScene positions the cube camera at the origin. The sky box spans ±400 → visible. ✓

But careful: we add the sky to the main scene afterward, and the PMREM render happens before the first render. Also the PMREM render target texture is linear HDR — good for environment.

Actually there's a subtlety: PMREMGenerator.fromScene with a scene containing a ShaderMaterial that has `depthWrite: false` and `side: BackSide` → fine.

I'll skip envScene complexity? No, let's include it — it makes the boat look nicer and the leaves get a subtle ambient. Actually `scene.environment` affects MeshStandardMaterial IBL. It's a nice touch. But it also adds ambient light from the sky to everything, which might wash out. It's physically correct. Include with intensity via `scene.environmentIntensity = 0.6` (available in r155+). Hmm, `scene.environmentIntensity` exists in recent three (r163+). If the installed version is older, TS would error on an unknown property. Avoid it. Just use scene.environment and reduce the hemisphere light.

Risk: if the three version doesn't have `environmentIntensity`, TS errors. Skip it.

Hmm, actually there's a risk that PMREM from a Sky with a scale of 400 and far=1000 is fine but the resulting env map might be very bright, blowing out. Eh. Let's include it but keep the hemisphere light low (0.3).

Actually, let me reconsider: the simpler and safer route is to skip the PMREM env entirely. Materials with roughness ~0.9 barely show env reflection. The boat hull has roughness 0.45, which would get some. It's a nice touch but risky. I'll include it — it's standard and I'm fairly confident.

Hmm, but one more risk: `pmremGenerator.fromScene()` requires the renderer to be created first — yes it is.

Let me now write everything carefully with strict TS.

Potential strict-mode issues:
- `geo.attributes.position` is typed as `BufferAttribute | InterleavedBufferAttribute`; `getX()` exists on both. But `setY` also exists on InterleavedBufferAttribute? Yes, InterleavedBufferAttribute has setX/setY/setZ. Fine, no cast needed. But `pos.count` exists on both. OK. Actually for `PlaneGeometry`, `attributes.position` is `BufferAttribute`. The type is `BufferAttribute | InterleavedBufferAttribute` — both have count, getX, setY. Good.
- `mesh.material` typing.
- InstancedMesh constructor.

Let me write helper functions.

```ts
function smoothstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
```

Now the full code.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfe3ee, 55, 235);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.5, 1000);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);
```

Sun direction.

```ts
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - 18), THREE.MathUtils.degToRad(215));
```
setFromSphericalCoords(radius, phi, theta): x = r*sin(phi)*sin(theta), y = r*cos(phi), z = r*sin(phi)*cos(theta). ✓

Now the wave params.

```ts
interface WaveParam { dx: number; dz: number; k: number; amp: number; omega: number; }

const WAVE_DEFS: Array<{ dx: number; dz: number; len: number; amp: number }> = [
  { dx: 0.95, dz: 0.31, len: 46, amp: 0.45 },
  { dx: -0.53, dz: 0.85, len: 25, amp: 0.28 },
  { dx: 0.30, dz: -0.95, len: 13, amp: 0.15 },
  { dx: 0.88, dz: 0.47, len: 7.5, amp: 0.07 },
];

const WAVES: WaveParam[] = WAVE_DEFS.map(d => {
  const l = Math.hypot(d.dx, d.dz);
  const k = (Math.PI * 2) / d.len;
  return { dx: d.dx / l, dz: d.dz / l, k, amp: d.amp, omega: Math.sqrt(9.81 * k) };
});
```

heightAt:
```ts
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (const w of WAVES) {
    h += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t);
  }
  return h;
}
```

Shader arrays:
```ts
const waveUniform = WAVES.map(w => new THREE.Vector4(w.dx, w.dz, w.k, w.amp));
const omegaUniform = WAVES.map(w => w.omega);
```
Uniform arrays of Vector4 → `{ value: waveUniform }` works with `uniform vec4 uWaves[4]`. Yes, three handles arrays of Vector4 via setValueV4fArray.

And `uniform float uOmega[4]` with number[] → setValueV1fArray. ✓

Now the shaders as template strings.

Vertex:
```glsl
uniform float uTime;
uniform vec4 uWaves[4];
uniform float uOmega[4];

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_vertex>

void main() {
  vec2 p = position.xz;
  float h = 0.0;
  vec2 slope = vec2(0.0);
  vec2 shift = vec2(0.0);
  for (int i = 0; i < 4; i++) {
    vec2 dir = uWaves[i].xy;
    float k = uWaves[i].z;
    float amp = uWaves[i].w;
    float phase = k * dot(dir, p) - uOmega[i] * uTime;
    float s = sin(phase);
    float c = cos(phase);
    h += amp * s;
    slope += amp * k * dir * c;
    shift += dir * (amp * 0.5 * c);
  }
  vec3 wp = vec3(position.x + shift.x, h, position.z + shift.y);
  vWorld = wp;
  vH = h;
  vNormalW = normalize(vec3(-slope.x, 1.0, -slope.y));
  vec4 mvPosition = modelViewMatrix * vec4(wp, 1.0);
  gl_Position = projectionMatrix * mvPosition;
  #include <fog_vertex>
}
```
Wait: `position` is a vec3 attribute; `position.xz` is fine. But careful: `position` might be shadowed... In three's shader prefix, `position` is defined as an attribute vec3. ✓

Also note: `modelViewMatrix` is available for ShaderMaterial? Yes, three injects `uniform mat4 modelMatrix; uniform mat4 modelViewMatrix; uniform mat4 projectionMatrix; uniform mat4 viewMatrix; uniform mat3 normalMatrix; uniform vec3 cameraPosition;` in the vertex prefix for all materials (in `WebGLProgram`'s prefixVertex). Yes.

`#include <fog_pars_vertex>` declares `varying float vFogDepth;` — but only under `#ifdef USE_FOG`? Let me recall the chunk:
```glsl
#ifdef USE_FOG
	varying float vFogDepth;
#endif
```
Yes. And `USE_FOG` is defined when material.fog && scene.fog. ✓

Fragment:
```glsl
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeep;
uniform vec3 uShallow;
uniform vec3 uSkyZenith;
uniform vec3 uSkyHorizon;
uniform vec3 uSunColor;
uniform float uShoreRadius;

varying vec3 vWorld;
varying vec3 vNormalW;
varying float vH;

#include <fog_pars_fragment>

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 345.45));
  p += dot(p, p + 34.345);
  return fract(p.x * p.y);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

void main() {
  vec2 q = vWorld.xz;
  float t = uTime;
  ...
}
```

Note: `vWorld` is a varying computed in the vertex shader as the displaced world position — but the model matrix is identity so it's fine.

Careful: in the fragment I use `q = vWorld.xz` for the detail waves — but the world position is displaced horizontally by the Gerstner shift (up to ~0.45). Negligible.

Detail slope:
```glsl
  vec2 s1 = vec2(0.82, 0.57);
  vec2 s2 = vec2(-0.45, 0.89);
 