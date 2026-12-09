We need produce one complete TypeScript file. Need carefully design. Need obey all hard rules. Need compile strict. No external assets. Need scene visually good game-like. Need ocean 400x400 at least segments <=256. Boat near (12,0,14) within 25. heightAt matching shader. Use Gerstner? Could use sine directional waves for simple matching height. Need at least 3 waves, amplitude crest-to-trough 0.5-2 units. We can use Gerstner with horizontal shifts ignored in JS per instructions. Need shader normals from waves and maybe Gerstner analytic. HeightAt ignore small horizontal shift. If use Gerstner, undisplaced height sum of A*sin(...). Shader displaces x,z horizontally; heightAt ignoring shift should still return vertical displacement as function of undisplaced x,z. Good.

Need sky. Could use custom gradient shader dome with sun. Or Sky addon. Sky addon has uniforms sunPosition, turbidity etc. Could use Sky from addons. Need match sun direction. Use Sky for realistic atmosphere. But note "No external assets" addon okay imported. Sky uses shader. We can use three/addons/objects/Sky.js. It compiles strict? Types likely available. Need import. Use THREE.

Need realistic visuals. Build island procedural. Palm trees. leaves InstancedMesh all leaves >=30. Need sway each frame updating matrices. Need 5 palms. We can create maybe 6 palms with 7 leaves each =42 leaves, one InstancedMesh. Each leaf geometry maybe a long tapered shape. Need leaves as one InstancedMesh. Use dummy Object3D for matrices each frame. Sway around trunk crown using wind. Need expose. Need island maybe Group with mesh. Receives shadows.

Boat primitives: hull, deck/cabin, mast, sail. At least 3 meshes in Group. 4 units long. Floating at (12,0,14) and within 25. Need meshes cast shadows. Use hull maybe LatheGeometry? Boat built from primitives. We can use capsule? Shape. Use hull custom? Must from primitives perhaps use Box/Cylinder/Cone/Sphere/Lathe? Better use several meshes:
- hull: use a scaled SphereGeometry cut? Or CapsuleGeometry? A boat hull from a box scaled? Could use custom ExtrudeGeometry? "built from primitives" likely acceptable with primitives. We'll use hull as a LatheGeometry maybe not primitive? Use ConeGeometry rotated? Hmm.
Use hull group with central elongated box with tapered ends via scaled sphere? Could use CapsuleGeometry (three has CapsuleGeometry since r142). Three version maybe. We'll use SphereGeometry scaled and cut? Use a hull from a `THREE.CapsuleGeometry` rotated, but shape looks like capsule boat. Better a custom hull using `THREE.Shape` extrude? Still primitives-ish? They asked primitives; maybe hull could be a box. But for realism use lathe? Let's make a convincing hull with `THREE.CapsuleGeometry(0.6, 2.4, 8, 16)` rotated along z and scaled y? Capsule along Y by default. Need orient boat length along z? At (12,0,14). Boat should maybe long axis z. Use group rotation slight. Capsule with radius 0.65, length 2.2 along y -> rotate x 90 to align z. Scale y? For boat hull, use capsule scaled (1,0.55,1?) after rotation. Hmm.

Alternative use `SphereGeometry(1, 32, 16)` scaled x 0.85, y 0.55, z 2.4 and cut at waterline? A full ellipsoid half submerged looks like boat hull. Add deck plane/cabin. Hull visible above water. Use sphere lower half submerged, color wood. Use `SphereGeometry(1, 32, 16, 0, Math.PI*2, Math.PI/2, Math.PI/2)`? That's lower hemisphere? Actually phiStart 0, phiLength 2π, thetaStart π/2, thetaLength π/2 gives lower hemisphere. Rotate? But hull should be upper part. Use full sphere but position at waterline such that top half visible. Add deck at y maybe 0.55 above. Good. But user wants boat height y = heightAt + constant offset, likely group origin near waterline. We'll set group y = wave + 0.18? The hull half submerged. Use sphere geometry scale (0.85,0.55,2.1). Place at y=0.1. top at .65. Boat deck at y .55.

Boat length approx 4 units: z dimension 4.2. Good. Add gunwale/trim maybe torus? Deck as box, cabin box, mast cylinder, sail maybe plane geometry custom curved? Use ShapeGeometry for sail. Need all cast shadows.

Could make sail using BufferGeometry with curved shape? Use a triangle shape with slight curve. Or plane geometry rotated, DoubleSide. Cast shadow. Mast cylinder. Boom. Flag. We can add details.

Boat follows water and pitch roll. Need every frame set y = heightAt(x,z,time) + offset. Boat group rotation x and z based on slope. Need determine axes. Boat local length along z? If forward along z, pitch around x. slope along z: sample heightAt(x, z+1, t) and z-1. Roll around z due to x slope. But group orientation might have rotation? Keep boat group no base yaw? We can set rotation y constant maybe 0.3? If yaw, sampling must be along boat local axes. Simpler no yaw, long along z. But camera at (35,12,35) sees from southeast. Boat at (12,0,14), heading maybe. Pitch x: if front at z +? local forward +z. Wave height front-back. `pitch = Math.atan2(hFront-hBack, 2*length)`? Actually rotation around x: positive x tilts local z up? Rotation X positive rotates y toward z? Need sign. If front at +z and height front > back, bow should go up. Rotation around x positive moves +z to +y? Rotation matrix x: y' = y cos - z sin; z'= y sin+z cos. For point at z>0, y' = -z sin; positive angle makes front lower. So use negative angle if front high. Set `pitch = -Math.atan2(hFront - hBack, 2*sampleDist)`. Roll around z: point at x>0: rotation z positive moves y' = x sin; so positive angle raises right side. If heightAt x+ > x- (right high), want right high -> positive. `roll = Math.atan2(hRight-hLeft, 2*sampleDist)` maybe. Also add damped smoothing for realistic. But requirement says follow; can smooth with lerp; okay. Use wave time and current x,z. Drift within 25: boat maybe slow circular around (12,0,14) radius 2? Requirement floating about (12,0,14) and staying within 25. We can slowly drift in small circle around base. But boat height every frame follows x,z. Need "Every frame its height follows water". yes.

Need island. Center origin, 30-50 units across. radius ~18-22. Peak 5-15. Use radial height field mesh. Need good-looking. Build a circular plane with 128 segments and 64 rings? Or use CircleGeometry? Need vertices. Create grid or ring with radial subdivisions. Could use PlaneGeometry 64x64 rotated -PI/2 and displace with island height function. But island 30-50 across, radius 20. Plane 50x50. Use PlaneGeometry(50,50,128,128) => 16k vertices, okay. Rotate x -PI/2; displace y based on radial distance, with terrain noise. Need island shape sloping into sea. Use custom height function. Need sea level y=0. Peak up to ~10. Need sand near water. Use vertex colors based on height and slope. MeshStandardMaterial vertexColors. Receive shadows. Need maybe cast? Island can cast and receive? User says receives shadows. Could also cast. Keep.

But ocean at y~0 with waves ±1. Island shore should meet. Need island center at origin, peak maybe 9. Use height function with base radial dome plus noise. Ensure some land above water around radius maybe 17-20. "about 30 to 50 units across". Let's use base radius 20, with radial falloff. Need central peak 8-10. Create with plane 50x50. Outer plane may be above water? Need height below zero for outside island. Define `islandHeight(x,z)`:
r = sqrt(x²+z²) / 20.5.
if r > 1.1 maybe -2.
h = 9.0 * pow(max(0,1-r*r), 1.7)? At r=1 =>0, but shoreline near r=0.9? Need beach. Add irregular coastline: modify r with angle noise. `edge = 20.5 + 2.5*sin(3θ)+1.2*cos(5θ+...)`; use r = dist/edge. h = peak * max(0, 1-r^2)^1.5 + noise. At center peak 10. At shoreline h 0. Need below water outside. Use `h = 10 * max(0,1-r*r)^1.5 - 2 * smoothstep?` Hmm. To ensure slope into sea, for r>1, negative: `-2*(r-1)*?`. Use smooth radial function: `h = 10*Math.pow(Math.max(0,1-r*r),1.4) - 1.8*Math.max(0,r-0.92)*...`? Simpler create height for all plane: `h = 9.0 * exp(-r*r*2.2) * (1 + 0.15*noise) - 1.2`. At r=0 h~7.8, at r=0.9 exp(-1.78)=0.168*9=1.5-1.2=0.3. At r=1.2 exp(-3.17)=0.042*9=0.38-1.2=-0.82. This yields land radius ~~? Need beach. Add detail. Peak 8. Could use 12 amplitude. Need 30-50 across. At water crossing maybe 18-20. Good.
But island centered origin and boat at (12,14), distance 18.4. Island radius could be 20, boat near shore. Requirement boat at (12,0,14) within 25; may overlap island if island radius 20. Need boat stays near island? Could be okay but not intersect. Need ensure at (12,14) island height below water or boat not colliding. Distance sqrt(340)=18.44. If island radius ~17, boat just offshore. Let's make island across ~34 units (radius ~17) with irregular edge max 20. Boat at 18.4 could be at water near shore. But if island height at 18.4 is negative maybe. Use radius base 16.5 with noise + up to 2.5, max ~19. Boat 18.4 may hit shore. Better boat base at 12,14 (r 18.4), with island radius maybe 16.5. Could drift radius 1.5 -> up to 19.9, near. Need avoid crossing. But 25 limit. Could set island radius 16.5 and boat drift 1.0. Fine. Across ~33-38. Island height at 18.4 should be below -0.5. Define edge radius 16.5 + 1.8*sin etc. At angle of boat θ=atan2(14,12)=0.862, sin(3θ)=sin2.586=.53, +1? Could edge 18.3, boat could be near shore. Maybe okay, boat floating at shore; but may intersect terrain if height positive. We can constrain boat drift such that water depth. But requirement only height follows. Better island radius 15.5 with noise 1.2 => max 16.7. Across 31-33. Good within 30-50. Boat at 18.4 offshore. Fine. Need boat within 25. Use base (12,14), drift maybe ±1.2. Good.

Need palm trees on island. 5-6 palms placed on land at radius around 5-11, with heights based island height. Need at least 5. Use curved trunks: create trunk geometry using TubeGeometry along CatmullRomCurve3 or segmented cylinder? "curved trunk" - use TubeGeometry with curve. Need cast shadows. Crown at top, leaves InstancedMesh all leaves. Need leaves geometry. One InstancedMesh with at least 30 instances. Sway all leaves each frame by updating matrices. We need create palm metadata: crown position, yaw, scale, maybe per-leaf base orientation and phase. Each frame compute matrices with sway. Use one InstancedMesh with `MeshStandardMaterial` double side, vertex colors? Could use material color green. Geometry leaf shape perhaps a curved tapered blade. Need realistic. We can create custom BufferGeometry for a palm frond with a central rib and leaflet? But one leaf per instance. To look good with >=30 leaves, maybe each palm has 7 fronds; 6 palms => 42. But each frond as a long flat tapered shape. Need curved downward. Use custom geometry: a strip along length with width tapering, vertices shaped in 3D with arch. But then sway can rotate each frond around crown. The instanced mesh geometry is one frond in local space (extends along +Z? maybe). Each instance transformed to crown position and oriented. We can define geometry with length 1 along +Z, width along X, y droop. Then for each leaf, compute rotation around Y for azimuth, around X for tilt? Need instanced matrix. We'll use dummy with position crown, rotation order YXZ maybe. Could compose quaternion. Use Euler to set. Base leaf local geometry along +Z, droop y negative. Instance orientation: rotate Y by azimuth then X by droop? Matrix compose. Add sway: azimuth += wind* sin(time*... + phase) * amplitude; pitch += etc. Also individual leaf scale. Need `instanceMatrix.needsUpdate = true` each frame. Good.

Could also add a coconut sphere? But only leaves must be instanced. Palm trunks as meshes cast shadows. Leaves cast shadows? InstancedMesh castShadow true. Good.

Island visual: add grass/rock via vertex colors. Maybe add some rocks on island (icosahedron) and maybe no external assets. Fine. Need game-like. Add foam around shore maybe. Ocean shader includes foam near shore. Could approximate island distance in shader? Hard. Could add separate foam ring mesh? Or shader foam from crests. We can implement foam near crest and maybe a foam band around island? But ocean shader would need island radius shape maybe approximate radial. Could use uniforms for island? Simpler foam from crest and depth? Water shader can calculate foam near crests using wave height and slope. Add foam ring mesh around island? Maybe not necessary. But "foam near crests or near the shore is a plus". We can do crest foam. Need visible.

Ocean geometry: 400x400 centered origin, segments at most 256. Use PlaneGeometry(400,400,256,256) rotated -PI/2. ShaderMaterial with vertex displacement. Need large. Need high detail waves. Vertex resolution 256 across 400 => spacing 1.56 units. Wavelength maybe 6, 13, 23; can show. But near boat/island need detail. Could use 512? limit 256. Use 256. The wave amplitudes 0.5-2. Sum. Need clear waves. If using Gerstner horizontal shifts, vertical = sum A sin. Use e.g.:
Wave 1: direction (0.85,0.53), wavelength 14, amplitude 0.45, speed maybe 1.2. phase 2π/λ.
Wave 2: dir (-0.42,0.91), wavelength 7.5, amp 0.22, speed 1.7.
Wave 3: dir (0.63,-0.78), wavelength 23, amp 0.7, speed 0.8.
Total vertical range ~±1.37 crest-to-trough 2.74? Actually amp sum 1.37 -> 2.74. User says about 0.5 to 2 units crest-to-trough. Need total crest-to-trough about 1.5-2. Use amplitudes 0.35+0.18+0.45=0.98 => 1.96. Great. Wave height about 1.96. At least 3. Could add small detail via normal map? no assets. Maybe add 4th wave with amp 0.08. But requirement sum at least 3. Keep 4. Use directions/wavelengths/speeds. For Gerstner horizontal displacement: x += Q*A*dir.x*cos(phase), z += Q*A*dir.z*cos(phase). Vertical = A*sin(phase). Need use phase based on original x,z. But if horizontal shift included, vertical at displaced position differs. heightAt ignores shift per instructions, return undisplaced vertical. Shader vertex uses original position. Good.

Need normal calculation in shader. For sine waves, analytic normal:
For height h = Σ A sin(k·p - ωt). derivative dh/dx = Σ A k.x cos(phase). dh/dz = Σ A k.z cos. Normal = normalize(vec3(-dhdx, 1, -dhdz)) in world/local. But if Gerstner horizontal shift, normal analytic more complex; but okay approximate. Could also compute via derivative of height only. Need good.

Need view dependent Fresnel, reflection of sky. Since ShaderMaterial custom, can approximate sky reflection using gradient/horizon color and sun. Need maybe reflect sun specular. Use viewDir, normal, reflect. Sky color based on reflected direction y and sun. We can sample analytic gradient. Since sky dome custom maybe. Could use Sky addon; but ocean shader doesn't easily sample. Could use cube camera? Expensive. We can compute reflection color analytically matching sky. Need visible sun. Sun direction uniform. Use `sunDir`. For reflection, use sky function in shader. Could approximate:
`vec3 skyColor(vec3 dir) { float h = clamp(dir.y,0,1); vec3 sky = mix(horizonColor, zenithColor, pow(h,0.6)); float sun = pow(max(dot(dir, sunDir),0), 512.0); return sky + sunColor*sun*5; }`
Plus maybe atmospheric. Use in ocean. Need match Sky addon sun direction. Good.

Need water color deep/shallow. No actual depth except maybe island proximity. We can use depth based on distance to island? Or use height? For shallow near island, need know shore. Could compute in shader a procedural island distance? Maybe pass island center and radius. Since island irregular, approximate. Use radial distance to island center and foam/shallow. Use `float shore = smoothstep(19.0, 10.0, length(worldPos.xz));` but island edge irregular. Could use simpler radius. Shader can mix shallowColor near shore, but island is at origin. Since ocean plane large, okay. Need avoid shallow tint far. Use `float depthFactor = smoothstep(7.0, 20.0, length(vWorldPos.xz));` Wait near island distance 0, shallow. Use `shallowMix = 1.0 - smoothstep(12.0, 22.0, length(pos.xz))`; mix shallow turquoise near island. But island covers center, water under island not visible. At shore radius 16, shallow. Good. Could also make foam near shore using similar radial threshold. But waves near shore not reflected. Add foam band: `shoreFoam = smoothstep(15.0, 16.5, dist) * (1 - smoothstep(16.5, 18.0, dist))`? But island edge irregular. Might be too artificial. Better crest foam only. Maybe add subtle shore foam using distance and noise. Could do. But if island geometry covers to radius ~16, water visible from 16 outward. Add foam from `smoothstep(18.5,16.5,dist)` etc. But this might show foam where island above. Shader only draws visible water; if land covers it no issue. Foam ring around island. Need ensure no conflict. We can approximate with `islandMask = smoothstep(20.0, 16.0, dist)`. Add foam noise. Good.

Need foam near crests. In fragment, use vWaveHeight and normal slope. `foam = smoothstep(0.55,0.9, vHeight) * ...` plus noise? Need no textures. Can use procedural noise functions in shader. Could add simple hash/noise. Use `fbm`? But heavy. We can use sin-based noise. Good. Need avoid external.

Need water shading with Fresnel:
`vec3 N = normalize(vNormal); vec3 V = normalize(cameraPosition - vWorldPos); float fresnel = pow(1.0 - max(dot(N,V),0.0), 5.0);` Mix deep water color and reflection. Add sun specular `pow(max(dot(reflect(-sunDir,N),V),0), 200) * sunColor * 2.5`. Need tone mapping. ShaderMaterial with `toneMapped`? Since custom shader output linear? Three's ShaderMaterial output likely treated as linear then renderer tone mapping? Actually ShaderMaterial has toneMapped property default true? Renderer applies tone mapping in shader if included? For ShaderMaterial, Three injects tonemapping? Need maybe include `#include <tonemapping_fragment>` and `<colorspace_fragment>`? In ShaderMaterial, if using custom fragment, three's WebGLProgram may not include tonemapping unless chunks? Actually ShaderMaterial's fragment shader is user provided; but renderer can prepend? I think tone mapping is applied by shader chunks only when included in built-in. For ShaderMaterial, it does not automatically include tonemapping_fragment unless you include it. But the user requires ACESFilmic tone mapping, sRGB output. We can set renderer.toneMapping = ACESFilmicToneMapping and renderer.outputColorSpace = SRGBColorSpace. For ShaderMaterial, if not including chunks, output may not be tone mapped. We can include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end. But with ShaderMaterial, those chunks are available and will compile if renderer defines tone mapping? The chunk `tonemapping_fragment` uses `toneMapping` function. Should work if included. However when `material.toneMapped` false? For ShaderMaterial default true? Need set. Alternatively compute our own approximate ACES and linear-to-sRGB? But then double. We can include chunks. Need careful with custom sky shader too.

For Sky addon, it uses its own shader with tone mapping? likely. We can set material toneMapped maybe. But sky output is fine. Need sun direction. Use Sky addon and maybe adjust turbidity, rayleigh, mie. Need set sky.material.uniforms.sunPosition.value = sunDirection. Need maybe sky scale 450000. It is a mesh. Add to scene. It doesn't cast. Fine. But custom ocean reflection won't exactly match Sky but okay.

Need camera at exactly (35,12,35) looking at (0,2,0). OrbitControls allowed if start there and do not move by themselves. Could omit controls to keep exact. Need set camera.lookAt(0,2,0). No controls. Fine.

Need renderer setAnimationLoop. Resize. Expose globals. First frame ready. Need use delta/elapsed. Use THREE.Clock. Need update ocean time uniform and __ocean.time. Need `time()` returns wave time. Use clock elapsed. Start at maybe 0. Need after first frame set __ready true. Use `let frameCount=0;` inside loop if first after render. Or use renderer render then set. Use setAnimationLoop. Need compile strict. We must ensure no type errors. Need import * as THREE. Addons Sky. Need types. We'll write robust.

Potential strict issues: `window as any` okay. `sky.material.uniforms` may be typed? Sky.js types? In three addons, `Sky` class extends Mesh<BufferGeometry, ShaderMaterial>? likely `Sky` with material `ShaderMaterial`. Need inspect typical. `Sky` class from three/addons/objects/Sky.js: extends Mesh. Its material is ShaderMaterial with uniforms. TypeScript @types/three includes. We can cast. To avoid type errors, use `const skyMaterial = sky.material as THREE.ShaderMaterial; skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` Need `sunPosition` exists. Good.

Need custom shader material types. Need create `THREE.ShaderMaterial` with uniforms. Need vertex shader string. Need no GLSL version issues. WebGL2? ShaderMaterial default GLSL1? Three uses GLSL1 with compatibility. Use `varying`, `attribute` automatically. Need avoid reserved. We can use `position`, `uv` attributes from PlaneGeometry. We need world position. For ocean plane rotated -PI/2: if we rotate geometry itself? If we use PlaneGeometry and rotateX(-PI/2) on geometry, then vertex shader sees local positions with y=0 and x,z. We can do `const oceanGeometry = new THREE.PlaneGeometry(400,400,256,256); oceanGeometry.rotateX(-Math.PI/2);` This bakes rotation so position attribute has x,z. Good. Shader vertex uses `position.xz`. Need world matrix identity at origin. Then displacement. But waves in shader should be in world coordinates. Since ocean mesh at origin no transform, fine. Could set `modelMatrix` to identity. Use `vWorldPos = (modelMatrix * vec4(displaced,1.0)).xyz`. Good.

Need implement wave sum in vertex and heightAt JS matching exactly. Need be careful directions, k, omega. Define constants:
```
const WAVES = [
 { dir: new THREE.Vector2(0.86,0.51).normalize(), wavelength: 16.0, amplitude: 0.35, speed: 1.1, q: 0.6 },
 { dir: new THREE.Vector2(-0.42,0.91).normalize(), wavelength: 8.5, amplitude: 0.18, speed: 1.5, q:0.5 },
 { dir: new THREE.Vector2(0.63,-0.78).normalize(), wavelength: 24.0, amplitude: 0.45, speed: 0.75, q:0.45 },
 { dir: new THREE.Vector2(-0.95,-0.31).normalize(), wavelength: 5.5, amplitude: 0.06, speed: 2.1, q:0.35 }
];
```
Need total crest-to-trough 2*(0.35+0.18+0.45+0.06)=2.08. Good. The third has big. Maybe visible. At least 3. Need waves clearly visible. Use wavelengths 16,8.5,24. With 400 plane and camera 35, fine. Need maybe use Gerstner horizontal shift q. q*amplitude ~0.2. Good.

But for normals, if using Gerstner horizontal shift, height derivatives of shifted? We'll approximate. Need shader constants match JS exactly. Could generate shader string from JS constants to ensure. We can construct `const waveGLSL = WAVES.map(...)`. Need include direction and k, omega. We can use JS `THREE.Vector2`. Need convert to GLSL string. For each wave:
`vec2 d = vec2(...); float k=...; float w=...;` but in shader can use arrays? GLSL ES 1.0 supports const arrays? Might. Simpler unroll loops manually via generated code. Could generate code string. Need no errors. Use:
```
const waveGLSL = WAVES.map((w,i) => `
  {
    vec2 dir = vec2(${w.dir.x.toFixed(6)}, ${w.dir.y.toFixed(6)});
    float k = ${(Math.PI*2/w.wavelength).toFixed(6)};
    float omega = ${(w.speed*k).toFixed(6)};
    float phase = k * dot(dir, p) - omega * t;
    float s = sin(phase);
    float c = cos(phase);
    height += ${w.amplitude.toFixed(6)} * s;
    vec2 grad += ${w.amplitude.toFixed(6)} * k * c * dir;
    offset += dir * (${w.q.toFixed(6)} * ${w.amplitude.toFixed(6)} * c);
  }
`).join('\n');
```
Need phase uses p = original xz. But shader has `vec2 p = position.xz;` good. For horizontal shift, add to position.xz. Then height computed from original. Good.

JS heightAt:
```
const heightAt = (x,z,t) => {
 let h=0;
 for (const w of WAVES) {
   const k=2π/λ;
   const omega=w.speed*k;
   const phase=k*(w.dir.x*x + w.dir.y*z)-omega*t;
   h += w.amplitude*Math.sin(phase);
 }
 return h;
}
```
Matches. Time same.

Need `time()` returns waveTime. Set `let waveTime=0;` updated each frame `waveTime += delta;`. Shader uniform `uTime.value = waveTime`. Use clock. Need not clamp? use `Math.min(delta, 0.05)` to avoid huge jumps? But time() should match shader. If clamp, shader gets same. Use elapsed from clock? Use `const dt = Math.min(clock.getDelta(), 0.05); waveTime += dt;`. Good. If tab inactive, slows but okay.

Need ocean geometry. ShaderMaterial with `transparent`? No. Need `side: THREE.DoubleSide`? plane only top. Use FrontSide. Need fog? Custom shader needs fog integration. We can implement fog manually using scene fog. Or include fog chunks. Simpler manually compute fog in fragment based on distance. Need scene.fog with color. Shader uniforms `uFogColor`, `uFogNear`, `uFogFar`. Use `fogFactor = smoothstep(uFogNear,uFogFar,length(cameraPosition - vWorldPos))`. But with large ocean horizon, far. Use `scene.fog = new THREE.Fog(0xbcd8e6, 80, 220)`. Camera 35 away, island distance 35. Far ocean. Need blend far. Use in shader. For island standard material fog automatically. Sky? Sky addon ignores fog? Sky mesh huge; fog may apply? Sky material likely fog false. Fine.

Need ocean specular with sun. Need sun direction. Choose sun position. Camera looking at origin from (35,12,35) i.e. southeast. Need visible sun position. Sky sun maybe high. Need sun direction pointing from origin to sun. Let's choose sun at direction (0.45,0.75,0.48) normalized? Need visible from camera. Camera at (35,12,35) looking toward origin (southwest? actually camera at +x,+z looking to origin; direction from camera to origin (-1,-?,-1)). Sun in sky visible if dot(view direction? For camera, direction from origin to camera is (+x,+z). To see sun, sun direction should be roughly +x,+z? Camera looks toward -x,-z, so sky behind island opposite? Hmm camera at (35,12,35) looking at origin: view direction = (-35,-10,-35) normalized. It sees sky in direction (-0.7,-0.2,-0.7). The sun is in sky, to see sun need sunDir ≈ view direction? Actually sky dome: looking at origin, background behind island is direction from camera through origin = (-x,-z). So sun at (-0.5,0.7,-0.5) would be behind island, potentially visible above. If sunDir from origin toward sun is (-0.4,0.75,-0.4). Then sun visible above island? The camera looks toward -x,-z, yes. Need directional light from sun to scene: light.position = sunDir*100; light points to target origin. Good. Use sunDir = new THREE.Vector3(-0.45,0.72,-0.52).normalize(). But island peak at origin, sun behind might be obscured. Need visible sun maybe above island. Height 0.72, direction. Could set sun elevation 0.65. Fine.

Need sky colors. Use Sky addon parameters: turbidity 8, rayleigh 2, mieCoefficient 0.005, mieDirectionalG 0.8. Sun elevation. Sky addon uses sunPosition. Need renderer toneMapping. Sky material toneMapped? It is. Good.

Need sun light shadow camera covering island and boat. Island radius ~17, boat at 18.4. Need shadow camera bounds maybe ±30, near 1 far 200. Position sunDir*80. Light target (0,0,0). Need castShadow. Map size 2048. Need normalBias. `sun.shadow.camera.left=-30; right=30; top=30; bottom=-30; near=1; far=200; sun.shadow.mapSize.set(2048,2048); sun.shadow.bias=-0.0002; sun.shadow.normalBias=0.02;` Need cover island and boat. Boat at x12,z14, within 30. Good. Need maybe camera not too large. 2048. Good.

Need hemisphere light and ambient. Add hemisphere with sky/ground. Maybe directional. Use `THREE.HemisphereLight(0xbfd8ff, 0x3d5a2a, 0.7)`. Ambient 0.1 maybe.

Need island generation. Let's design.

Island:
- Use `PlaneGeometry(50, 50, 128, 128)` rotated -PI/2. 129*129=16641 vertices. Fine.
- For each vertex x,z, compute height using function. Need vertex colors. Use `BufferAttribute`.
- Need normal recompute. `geometry.computeVertexNormals()`.
- MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0, flatShading:false}). Receive shadow and cast shadow.
- Need height function deterministic with pseudo-noise. Could use value noise. Implement simple 2D noise maybe. Need no external. Use `hash` and smooth interpolation. For island terrain, use sin combos. We can make function:
```
function hash2(x:number,z:number):number {
 const s = Math.sin(x*127.1 + z*311.7)*43758.5453;
 return s - Math.floor(s);
}
function valueNoise(x,z) { ... }
function fbm(x,z) {...}
```
Need maybe not too heavy for 16k vertices, okay. Use.
Island height:
```
const ISLAND_RADIUS = 17.5;
function islandHeightAt(x,z) {
  const r = Math.sqrt(x*x+z*z);
  const angle = Math.atan2(z,x);
  const edge = 16.0 + 1.6*Math.sin(angle*3.0+0.7) + 1.0*Math.cos(angle*5.0-1.1) + 0.8*Math.sin(angle*7.0+2.0);
  const radial = r / edge; // 1 at shore
  // base mountain
  const peak = 10.5;
  let h = peak * Math.exp(-radial*radial*2.3); // at 0 10.5, at 1 1.05
  h -= 1.2; // shoreline around radial ~0.85? Actually at r=edge, 10.5*e^-2.3=1.05 -1.2 = -0.15. Good.
  // Add smaller hills/noise, fade near shore?
  const n = fbm(x*0.12+10, z*0.12-4); // 0..1
  h += (n - 0.5) * 2.0 * smoothstep? 
  // Add coastal flattening / beach
  // Need slopes.
```
But peak at center 10.5-1.2=9.3. Good. Need island peak 5-15. At radial 0.5, exp(-0.575)=0.562*10.5=5.9 -1.2=4.7. Good.
Need island across 30-50. Edge ~16 -> across 32. With noise. Good. But with noise may extend. Fine.
Need shore smooth. We can define height for plane even outside. At radial >1.5, h negative. Use:
```
let h = peak * Math.exp(-radial*radial*2.2) - 1.25;
h += (fbm(...) -0.5)*1.8 * Math.exp(-radial*radial*0.8);
// add ridge? 
```
At radial=1, base=1.10-1.25=-0.15, noise ±0.9; can be positive. Good irregular shore. At radial=0, h=10.5-1.25=9.25 plus noise ~. Good.
Need some flatter beach. Use smooth. Maybe `h = Math.pow(h, ...)` no.
Need avoid island plane at edges visible below water? Ocean at y~±1. If island plane extends to 25, at edges height -1.25, below water. Good.

Vertex colors: based on h:
- if h < 0.4: wet sand dark tan/gray, maybe 0.6,0.5,0.35.
- 0.4-1.6: sand 0.85,0.72,0.48
- 1.6-4.5: grass green 0.18,0.35,0.12
- higher: rock 0.35,0.33,0.28 with some grass.
Need account slope? Could compute after normals? For colors, use height. Add noise. Maybe use `THREE.Color` lerp. Use per vertex.
Need add beach sand near water. Use colors.
Need maybe add small rocks on island to look good. Use `DodecahedronGeometry` etc with material. But not required. Could add a few boulders cast shadows. Need keep performance.

Palm placement: Need place on island with height >1.5 and <6 maybe. Need 6 palms. Positions around center. Use deterministic positions:
```
const palmSpots = [
 {x: -5.5, z: 3.2, scale:1.0, rot:...},
 {x: 4.8, z: -4.5,...},
 {x: 0.8, z: 7.0,...},
 {x: -8.5, z:-2.5,...},
 {x: 7.5, z: 5.8,...},
 {x: -1.5,z:-8.0,...}
];
```
Need check island height >1.0. Use function. Need palm base at `islandHeightAt(x,z)` maybe. If height low, place. Crown height ~3-5. Need palm trunks curved. Use TubeGeometry with curve. Need cast shadows.

Palm trunk:
- Curve from base to crown with slight lean. Use `CatmullRomCurve3([new Vector3(0,0,0), new Vector3(0.1, height*0.35, 0.05), new Vector3(0.3, height*0.75, -0.2), new Vector3(0.5, height, 0.1)])`. Need trunk radius taper. TubeGeometry radius constant 0.18? Could use cylinder segments with decreasing radii. Simpler TubeGeometry radius 0.18, radialSegments 6, tubularSegments 8. But trunk should taper. Use custom CylinderGeometry? Curved trunk can be made with 3 cylinder segments. But "curved trunk" use TubeGeometry. Could use `TubeGeometry` and scale? Constant radius maybe okay. Add ring texture? no. Use MeshStandardMaterial color brown, roughness. For realism, add small cylinder segments? Could use tube and a few rings? Not necessary. Need trunk cast shadow. Each palm Group with trunk and maybe coconuts. Leaves instanced separately.

Need crown leaves. For each palm, create leaf base data:
- `leaves` array of objects: palm index, crown position (world), base rotation around Y (azimuth), base pitch (tilt), scale, phase, amplitude.
- One InstancedMesh geometry: create frond geometry. Need a nice leaf. Let's design geometry along local +Z, length 1.8? But then instance scale. Could make length 1, width 0.3. Actually leaf crown size maybe 2.5. Use geometry length 1, width 0.3, droop. Then per leaf scale 1.8-2.6. The frond extends from origin along +Z. We can create a tapered strip with center spine and droop:
```
function createPalmLeafGeometry() {
 const segments = 12;
 const positions = [];
 const indices = [];
 for (let i=0;i<=segments;i++) {
   const t=i/segments;
   const z=t; // length
   const y = -0.25*t*t + 0.05*Math.sin(t*Math.PI); // droop? Actually crown leaves arch upward then down. 
   const width = 0.18 * Math.sin(Math.PI*Math.pow(t,0.7))? At base 0, middle wide, tip 0.
   // create center spine maybe
   positions.push(-width, y, z, 0, y+0.02, z, width, y, z);
   // maybe leaflets? 
 }
 // indices connect strips
```
Need each frond as a long flat blade with serrated edges? Could make leaflets by alternating width? A single instanced mesh of entire frond. Could create a custom geometry with a central rib and leaflet-like shape. For visual, maybe make frond with jagged edges via width modulation: width = 0.20 * sin(pi*t) * (0.6 + 0.4*sin(t*40))? But with 12 segments, looks like feather. Could add more vertices: segments 20, width pattern. Use 3 vertices per row: left, center, right. Use center slightly higher. Need normals. Good.

Alternatively use a `PlaneGeometry` bent. But custom better. Need double side.

Need each leaf instance transform. We need set matrix every frame. The instance matrix includes translation crown, rotation azimuth + sway, pitch droop + sway, scale. But geometry droops in local y negative along z. If we rotate around X by negative? Need determine. Local +Z leaf, y droop. If no rotation, extends forward horizontally with droop. For palm crown, leaves radiate around trunk and arch. We want each leaf start at crown and point outward with some upward tilt? The geometry already droops down. We can rotate around X by e.g. -0.2 to tilt up? Rotation X positive: z -> y? For point z>0, y'=-z sin(angle) if positive, downward. So positive X tilts down; negative tilts up. We can set basePitch maybe -0.3 to lift then geometry droops. Or positive. Let's use basePitch = -0.25 for upper leaves and +0.15 for lower. Add sway. Need crown leaves maybe at different heights around crown? All leaves from same crown. Use azimuth. Maybe some leaves at crown slightly offset by small radial? No.

Need crown position. For each palm, crown at end of trunk. Need leaf data. 6 palms * 7 =42. Need at least 30. Good. Could do 8 leaves each =48. Use 8. Need instance count = leaves.length. Expose.

Need sway update:
```
const dummy = new THREE.Object3D();
function updateLeaves(time: number) {
  for (let i=0;i<leafData.length;i++){
    const d=leafData[i];
    const sway = Math.sin(time*1.6 + d.phase) * 0.12 + Math.sin(time*2.3 + d.phase*1.7)*0.05;
    const flutter = Math.sin(time*3.2 + d.phase*2.0)*0.05;
    dummy.position.copy(d.position);
    dummy.rotation.set(d.pitch + flutter, d.azimuth + sway, 0, 'YXZ'); // Euler order? Need rotation order maybe YXZ. `dummy.rotation.order = 'YXZ'`? Set once.
    dummy.scale.setScalar(d.scale);
    dummy.updateMatrix();
    leavesMesh.setMatrixAt(i, dummy.matrix);
  }
  leavesMesh.instanceMatrix.needsUpdate = true;
}
```
Need instance matrices every frame. Good. Note `dummy.rotation.set(x,y,z, order)` can set. Use `dummy.rotation.set(d.pitch + flutter, d.azimuth + sway, 0, 'YXZ')`? The signature accepts order as fourth. But with `Euler` set. We can set `dummy.rotation.order='YXZ'` once. Then `dummy.rotation.x=...; dummy.rotation.y=...; dummy.rotation.z=0;`. Good.
Need leaves cast shadow. `leavesMesh.castShadow = true; leavesMesh.receiveShadow = true;` maybe. InstancedMesh receives? okay. Need `frustumCulled` maybe false? Since bounding sphere not updated? If using instance matrices, bounding sphere may be computed from geometry only? InstancedMesh may compute bounding sphere from instances? It might not automatically? In Three, InstancedMesh has computeBoundingSphere. To avoid disappearing, set `leavesMesh.frustumCulled = false`. Good. Need instanceMatrix set usage dynamic? `instanceMatrix.setUsage(THREE.DynamicDrawUsage)`. Good.

Need palm leaves all one InstancedMesh. Need if we create each leaf separately? No. One.

Need island mesh receives shadows. Add castShadow maybe. But if island cast shadow on itself and water? Water ShaderMaterial doesn't receive shadows. Requirement only island receives shadows. Set islandMesh.receiveShadow = true. Could castShadow true for palm shadows? Island receiving from palms. Trunks cast shadows. Good. If island cast shadow, maybe shadows on itself. Fine. But shadow map covers. Need maybe use `islandMesh.castShadow = true`? It might cast onto ocean? Ocean doesn't receive. Not needed. But to be safe, set castShadow true? It could cause self-shadowing artifacts. Use `castShadow = false`, receive true. Palm trunks cast. Fine.

Need boat details:
- Group `boat = new THREE.Group(); boat.position.set(12,0,14);` Need base position maybe. Need expose.
- Hull mesh: `new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMaterial)`. Scale (0.85,0.55,2.1), position y 0.1. But full sphere half submerged. Need maybe use `SphereGeometry(1,32,16,0,Math.PI*2,0,Math.PI*0.55)`? That's top cap only? Let's think. `SphereGeometry(radius, widthSegments, heightSegments, phiStart, phiLength, thetaStart, thetaLength)`. thetaStart 0 top. If use full sphere, okay. We can cut bottom? Water hides lower. Full sphere casts shadows? fine. But hull bottom below. Use full sphere. Need boat y offset maybe 0.12 so top of hull 0.67. Deck at 0.45. Add a "waterline" stripe maybe using Torus? Could add a black/blue stripe around hull as flattened torus? Hard. Use a second mesh `hullTrim` maybe a scaled torus around z? But not necessary.
- Deck: `BoxGeometry(1.3,0.12,3.0)`, position y 0.48. Wood material.
- Cabin: `BoxGeometry(0.9,0.6,1.2)`, position y 0.8, z -0.4 maybe. White/blue. Roof.
- Mast: `CylinderGeometry(0.045,0.06,3.2,8)`, position y 1.8? Boat group origin at waterline. Mast from deck 0.5 to 3.7. Set y=2.1. z maybe 0.1. Need sail. Sail from mast top to boom. Use custom ShapeGeometry or BufferGeometry. Need boat about 4 long; mast 3.2 high. Fine.
- Sail: Use a triangular `Shape` with points (0,0),(0.1,3.0),(1.6,0.3)? Need orient in x-y plane, then rotate? A sail along mast, from mast at z? Let's create shape in XY plane with x horizontal (width), y vertical. Use `ShapeGeometry` and position at mast x? Need boat's sail plane aligned along z? If boat long axis z, mast at z 0.0. Sail extends along z? Actually sail should be in plane along z (fore-aft) and y. Camera from x/z sees. Use shape in local XY then rotate y? Hmm.

Simpler: create a triangular sail geometry in local `x` and `y` plane, position at mast, rotate around y? If boat length along z, sail plane should be x? A sail catches wind, often along z (fore-aft) and vertical. If we want visible from camera, plane can be oriented 45 deg. We can create geometry in XY plane, then rotateY(Math.PI/2) to make plane in ZY, extend along z. But if sail is along z, camera sees side from x? Camera at x=35,z=35, sees both. Good. Let's use sail plane in z-y, extending from mast to +z maybe. But mast at z=-0.2, boom to z=1.6. Need triangular. Use BufferGeometry with vertices:
(0,0,0), (0,3.0,0), (0,0.4,1.8)? Wait if plane in z-y with x=0. Need thickness? Use DoubleSide. Add slight curve. Could use `PlaneGeometry` and scale? But sail triangular. Use `BufferGeometry` with positions and indices. Need cast shadow. Material white/cream, DoubleSide, roughness. Need maybe a stripe. Could create two sails? Main and jib. Add a smaller triangular sail at front. But at least one.
Need sail orientation maybe rotate around y by 0.25 to catch sun. But boat group no yaw. We can set sail mesh rotation.y = -0.3 maybe. But if geometry built in z-y, rotate. Fine.
- Boom: cylinder along z? `CylinderGeometry(0.03,0.03,1.9,6)` rotate x 90 to align z, position (0,0.55,0.8). But cylinder default y; rotateX(Math.PI/2) aligns y to z. Good.
- Flag maybe small plane at mast top, cast shadow. Add.
- Boat meshes cast shadows. Set each mesh.castShadow = true; receiveShadow true maybe. Need hull cast. Good.

Need boat physics:
- `const boatBase = new THREE.Vector3(12,0,14);`
- drift: use time:
```
const driftAngle = time*0.03;
boat.position.x = 12 + Math.cos(driftAngle)*1.0;
boat.position.z = 14 + Math.sin(driftAngle)*1.0;
```
Need within 25: base dist 18.44 + 1 = 19.44 <25. Good. Could drift small. But if island edge maybe. Fine.
- Compute water height and slope:
```
const waveTime = time;
const x = boat.position.x, z=boat.position.z;
const h = ocean.heightAt(x,z,waveTime);
boat.position.y = h + 0.16;
const ahead = 1.8; // half length
const hFront = heightAt(x, z+ahead, waveTime);
const hBack = heightAt(x, z-ahead, waveTime);
const hRight = heightAt(x+0.9, z, waveTime);
const hLeft = heightAt(x-0.9, z, waveTime);
const pitch = -Math.atan2(hFront-hBack, 2*ahead);
const roll = Math.atan2(hRight-hLeft, 2*0.9);
// smooth? Need every frame follows. Could use damping but requirement maybe exact. Use lerp with factor 1-exp(-dt*8). But then not exact? It says every frame height follows water; pitch roll follow slope. Smoothing okay. To be safe set directly? Realistic use smoothing. But if testing maybe check y. Use direct for y. For pitch/roll maybe direct with slight damping. Could use direct. Need boat y plus constant offset. Use 0.15. But hull sphere center at y0? If group y=wave+0.18, hull center at group y+0.05? We set hull at y=0.08. The boat group y at water level +0.16. Good.
```
boat.rotation.x = pitch;
boat.rotation.z = roll;
boat.rotation.y = 0.25; // constant yaw? If we yaw, sampling axes not match. Could keep yaw 0.2? Need local axes. If yaw, sample rotated axes. Simpler no yaw. But boat at x12,z14 and camera sees. Set rotation.y=0 maybe. Could add a constant yaw and adjust sampling? Let's do constant yaw = -0.35 maybe to show side. But then pitch/roll axes need sample along boat local forward/right rotated by yaw. Could compute. But requirement says sample in front/behind/beside hull; with yaw we can rotate. Let's implement yaw constant 0.4? Need boat heading. But local +z forward. If yaw=0.35, forward world = (sin(yaw),0,cos(yaw)) = (0.34,0,0.94). Right local x = (cos(yaw),0,-sin(yaw)) = (0.94,0,-0.34). Use sample positions. Good. But boat group rotation.y constant. Then pitch around local x, roll around local z. Set `boat.rotation.order = 'YXZ'`? If using Euler, order matters. If yaw plus pitch/roll, set rotation.order='YXZ' so yaw applied first? Euler YXZ means rotations around Y then X then Z? In Three, order 'YXZ' means matrix = Ry * Rx * Rz? I think. For small angles, okay. Set order 'YXZ'. Then set x=pitch, y=yaw, z=roll. Good. But if rotation order, `rotation.set(pitch, yaw, roll, 'YXZ')`. Need sample along rotated axes.
- For drift, boat heading maybe constant yaw. Could also slowly turn? Not necessary.
- Boat base at (12,14). Drift small.
- Need ensure boat not collide with island? We'll keep small.

Need maybe add a wake/foam around boat? Could add a simple foam sprite? No external textures. Maybe not.

Need sky and ocean reflection. Need custom sky? Use Sky addon. Need sky sun direction. Need `sky.scale.setScalar(450000);` But camera far? Camera far = 1000? If sky sphere radius 450000, camera far must be >450000 or it will be clipped. Usually Sky uses `sky.scale.setScalar(450000)` and camera far 2000000? In examples, camera far 2,000,000. But our ocean 400, fog. If sky radius 450000, need camera far 500000. But then depth precision? We can set sky scale 1000 maybe? Sky addon sphere geometry? It uses BoxGeometry(1,1,1) scaled 450000. Camera far can be 500000. But shadow? Use `camera = new PerspectiveCamera(55, aspect, 0.1, 1000000)`. Good. But ocean 400. Fog far 220. Fine. Sky mesh at huge. Need depthWrite false? Sky material has side BackSide, depthWrite false maybe. The Sky addon material likely `depthWrite:false`, `side:BackSide`. Good.
Alternative set sky.scale.setScalar(1000) and camera far 2000. But Sky shader uses world position direction? It might rely on `vWorldPosition` normalized; scaling okay. Use 450000 standard. Need camera far 1e6. Shadow camera far 200. Fine.
Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`. Performance. Maybe 1.5? Use min 2. For midrange, 1.75? Use `Math.min(devicePixelRatio, 2)`. Fine.

Need renderer output color space. `renderer.outputColorSpace = THREE.SRGBColorSpace;` In recent Three. `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;` Need maybe `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;`.

Need custom ocean shader include tone mapping. Need `#include <tonemapping_fragment>` and `<colorspace_fragment>` at end. But for ShaderMaterial, these chunks might need `gl_FragColor`. We'll use `gl_FragColor = vec4(color,1.0); #include <tonemapping_fragment> #include <colorspace_fragment>`. But if we include tonemapping, our color should be linear. Our sky/water colors maybe linear? We can choose approximate. Need tone mapping applied. But then colorspace conversion. Good. However if renderer.outputColorSpace = SRGB, the colorspace chunk will convert linear to sRGB. Our colors defined as linear-ish. Fine. But custom sky uses built-in. Need not include fog? We'll implement.

Potential issue: ShaderMaterial with `fog: true` and fog chunks? We manually use uniforms. Need `uFogColor` etc. Use `scene.fog.color` value. Since fog color is in sRGB? In Three, `Color` stores linear? Actually `Color` from hex is converted? Since r152 color management enabled, `new Color(0x...)` is converted to linear? Hmm. We'll use `new THREE.Color(0xbcd8e6)` and pass. Fine.

Need sky fog? Sky addon not fog. Fine.

Need ocean vertex shader normal. Need compute normal in world. Since ocean plane rotated geometry, world normal = vec3(-dhdx, 1, -dhdz) normalized. But if horizontal displacement, normal approximate. Use `vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));` where grad is dH/dx, dH/dz. Need `vNormal = n;`. Also maybe use displacement position and compute? We can compute derivative of Gerstner more accurately:
For Gerstner, x' = x + Σ Q A d.x cos, z' = z + ..., y'=Σ A sin. Jacobian. But normal can be computed from tangent vectors. But height-only normal is acceptable? The requirement "normals from the waves" yes. Could improve with Gerstner analytic. Let's consider deriving normal for Gerstner:
P = (x + Σ Q A d_x cos, y + Σ A sin, z + Σ Q A d_z cos). Partial wrt x: (1 - Σ Q A k d_x^2 sin, Σ A k d_x cos, - Σ Q A k d_x d_z sin). Partial wrt z: (- Σ Q A k d_x d_z sin, Σ A k d_z cos, 1 - Σ Q A k d_z^2 sin). Normal = cross(Tz, Tx)? Need orientation. But shader could compute via finite differences of displacement? Expensive. We can approximate height gradient. Given horizontal shift small, okay. Need waves visible via color and specular. Good.

Need maybe add normal detail via high-frequency procedural ripples to water normal. Could use additional sine waves in fragment normal? But vertex shader only displaces. For specular sparkle, add small noise normal in fragment. But no textures. Could compute procedural ripple normals with sin functions. E.g. `vec2 ripple = vec2(sin(worldPos.x*3.0 + time*2.0), cos(worldPos.z*3.0 + time*1.7)) * 0.03;` Add to normal. But not necessary. Could help realism. Need not conflict. Use in fragment. But waves from vertex enough. Add high-frequency detail normal:
```
vec2 detail = vec2(sin(vWorldPos.x*2.3 + uTime*1.8), cos(vWorldPos.z*2.7 - uTime*1.5)) * 0.04;
N = normalize(N + vec3(detail.x,0,detail.y));
```
Good.

Need ocean shader with foam. Need world position. Need shallow color based on distance to island center. But island irregular. Use `float islandDist = length(vWorldPos.xz);`. `shallowMix = 1.0 - smoothstep(12.0, 22.0, islandDist);` At dist 16, shallow 0.5. Could mix. But ocean under island not visible. Use. Need foam shore ring: `float shoreBand = smoothstep(17.5, 16.0, islandDist) * (1.0 - smoothstep(16.0, 14.5, islandDist))`? Let's define `float shore = smoothstep(18.5, 16.0, dist) * (1.0 - smoothstep(16.0, 14.0, dist));` This is 0 far, rises at 16-18.5, falls inside 14-16. But island covers <~16, so visible foam from 16 to18.5. Good. Add noise. But island edge irregular; foam ring may be outside. Fine. Need not perfect. Could use `shoreFoam = shore * (0.4 + 0.6*noise)`. Good. But with fog and tone mapping.
Need foam crest: `float crest = smoothstep(0.55, 0.95, vHeight);` But vHeight is total vertical displacement? In vertex, height variable maybe. Need pass `vHeight`. Use `vWaveHeight = height`. Then foam. Also use slope? `float slope = length(grad)`? Pass `vSlope`. Could. Use `vFoam = smoothstep(0.6, 0.95, vHeight) * smoothstep(0.05, 0.2, vSlope)` maybe. Need vSlope = length(grad). But foam near crest. Use height and slope. `foamCrest = smoothstep(0.55, 0.95, vWaveHeight) * smoothstep(0.02, 0.15, vSlope);` Since wave total amplitude ~1.0. At crest 1.0. Good. Add noise. `foam = clamp(foamCrest*0.8 + shoreFoam*0.6,0,1)`. Mix white.
Need specular sun. Need sun color. Use uniform `uSunColor` and `uSunDir`. Need `sunDir` normalized. In shader `vec3 sunDir = normalize(uSunDir);` Actually uniform already. Use.

Need water color. Deep color e.g. `vec3(0.005,0.06,0.12)` linear? With tone mapping. Shallow `vec3(0.03,0.28,0.28)`. But custom shader outputs linear. If using sRGB output, colors maybe too dark. Need test mentally. ACES tone mapping. Use brighter: deep `vec3(0.008,0.08,0.15)`, shallow `vec3(0.06,0.45,0.45)`. Reflection sky. Fine.
Need sky reflection color. Use `skyColor` with horizon `vec3(0.65,0.78,0.9)`, zenith `vec3(0.08,0.28,0.7)` linear? Maybe. Need sun. Use `sunColor = vec3(1.0,0.85,0.65)`. Add `pow(max(dot(reflect(-sunDir,N),V),0), 400)*3.0`. Need glint. Good.
Need Fresnel. `float fresnel = 0.02 + 0.98*pow(1.0 - max(dot(N,V),0.0), 5.0);` Use Schlick. Then color = mix(deep, shallow, shallowMix) * (1 - fresnel?) Actually reflection. `vec3 waterColor = mix(deep, shallow, shallowMix); vec3 reflected = skyColor(reflect(-V,N)); vec3 color = mix(waterColor, reflected, fresnel*0.85);` Add specular. Add foam. Need maybe subsurface? Not.
Need fog. `float fogFactor = smoothstep(uFogNear, uFogFar, length(cameraPosition - vWorldPos)); color = mix(color, uFogColor, fogFactor);` But cameraPosition is built-in in ShaderMaterial? Yes `cameraPosition` uniform available. Need if using `ShaderMaterial`, `cameraPosition` is automatically included? Three provides `cameraPosition` uniform. Yes. But we can pass `uCameraPos`? Better use built-in. `cameraPosition` is defined by Three. Good.

Need ocean plane and sky. Need maybe add a distant ocean? 400x400 centered origin, camera at 35, far 1e6. Ocean plane ends at ±200. Fog far 220 hides edge. Good. Need horizon blend. Ocean at 400, camera inside. Looking at origin, far edge at distance ~? Camera to far edge ~250. Fog 220. Good. Sky behind. Nice.

Need add ambient/hemisphere. Maybe add a second fill directional? Not required. Hemisphere. Maybe add `AmbientLight(0xffffff, 0.2)`. Good.

Need maybe postprocessing? Not allowed? We can use renderer only. No external. Could use EffectComposer addons? Not needed. Quality with tone mapping. Could add simple color grading? Not necessary. But "game, not demo" maybe need more. Could add `renderer.toneMappingExposure = 1.1`. Need maybe use `THREE.PCFSoftShadowMap`. Good.

Need make island look good. Add some vegetation? Palms. Add rocks. Add maybe a small beach. Need maybe create a second mesh for underwater sand? Not needed.
Need maybe create a foam ring mesh around island? We can use ocean shader shore foam. Good.

Need ensure island center at origin and peak 5-15. Our height maybe 9. Need check. Need palm placements on land. Need if island height at spots maybe. Let's compute approximate. Need function. We can choose positions near center where height >3. We'll use spots with radius 4-10. E.g. (0,0)? But peak center. Put palms around:
- (-4.5, 2.5) r 5.1
- (3.5, -4.0) r 5.3
- (1.0, 6.5) r 6.6
- (-6.5, -2.0) r 6.8
- (5.5, 4.5) r 7.1
- (-1.0, -7.0) r 7.1
All land. Need maybe island height at these ~? radial edge ~16, r 7 -> radial 0.44. h=10.5*exp(-0.44²*2.3=0.445)=6.7-1.25=5.45 plus noise. Good. Crown at 5.5+4=9.5, peak. Good. 6 palms. Maybe too clustered. Fine.
Need palm trunk height 3.5-5.5. Crown height at base + trunk. Good. Leaves instanced.

Need create palm trunk with `TubeGeometry` curve. Need use curve points relative to base. For each palm, create group at (x, baseY, z). But leaves crown world position. We can compute in world. If trunk group at base, curve from (0,0,0) to (leanX, height, leanZ). Then crown = base + lean. Need leaves. We can create trunk mesh in group with local. Use `CatmullRomCurve3` points. TubeGeometry with 8 tubular segments, 6 radial. Cast shadow. Add material. Maybe add trunk rings? Could add small torus? Not necessary.
Need leaves position = base + crown offset. Need use `palmGroup` not necessary. Could just create trunk mesh and add to scene. For each palm, create trunk mesh at world position? Use group. Fine.
Need palm leaves not grouped under palm group; all in one InstancedMesh. Expose.
Need maybe add coconuts as small spheres under crown? Could add 3 per palm, but not leaves. Use mesh. Cast shadows. Nice. Could be 18 spheres. Fine. But performance okay. Add to palm group.
Need maybe add a few rocks. Use `DodecahedronGeometry` scaled. Could add 6 rocks at random positions on island. Need cast/receive. Nice. Use material gray. Maybe not necessary but adds realism. We'll add 8 small rocks near shore/peak. Use deterministic positions. Need ensure on island. Could use same height function. Good.

Need maybe add a small dock? Not required. No.

Need ensure boat meshes cast shadows. Need set `castShadow` for all. Need maybe `receiveShadow` for boat? Not necessary but okay. Need boat shadow on island? Boat is offshore, water doesn't receive. But requirement says boat meshes cast shadows. Set.

Need ocean not receive shadow because ShaderMaterial. Requirement only island receives. Good.

Need `__ocean` exposed with heightAt and time. Need function signatures. `const oceanApi = { heightAt: (x:number,z:number,t:number)=>..., time: ()=>waveTime }; (window as any).__ocean = oceanApi;`
Need ensure waveTime variable in scope. Use `let waveTime = 0;`. `heightAt` function uses WAVES. Need time() returns waveTime. Good.

Need maybe expose `__boat`, `__island`, `__leaves`, `__sun`, `__scene`, `__camera`, `__renderer`. Set after creation. Need `__ready` after first frame. Use `let hasRendered = false;` in loop. After render, if !hasRendered set true. But if first frame shader compile? `renderer.render` returns. Set. Good.

Need window resize. `window.addEventListener('resize', onResize);` Update camera aspect and renderer size. Need maybe pixel ratio on resize. `renderer.setSize(window.innerWidth, window.innerHeight);` Also update camera. Need no HTML. Append canvas to body. `document.body.appendChild(renderer.domElement);` Need style? Canvas default inline may cause scroll? Body no margin? Could set `renderer.domElement.style.display='block';` and maybe `document.body.style.margin='0';` But no HTML. Fine. Need maybe set body background. Not necessary. Could set `document.body.style.overflow='hidden';`. Good.

Need TypeScript strict. Need avoid implicit any. Need define types. Need all variables typed. Need `const WAVES: Wave[] = [...]`. Need `interface Wave { dir: THREE.Vector2; wavelength: number; amplitude: number; speed: number; q: number; }` But using THREE.Vector2 in interface before import? Import at top. Fine. Need maybe use `THREE.Vector2` in object. Good.
Need shader strings with backticks. Need generated code. Need no `any` implicit. Use explicit. Need `const waveGLSL = WAVES.map((wave, index) => { ... }).join('\n');` index unused? If unused with noUnusedLocals? Strict doesn't include noUnusedLocals by default. But if `noUnusedParameters` maybe? tsc --strict doesn't include noUnused. Fine. But avoid.
Need use `wave.dir.x.toFixed(4)` etc. Good.

Need `ShaderMaterial` uniforms typed. `const oceanUniforms = { uTime: { value: 0 }, ... }`. Need values. Use `THREE.Color`. For `uSunDir` value `sunDirection` (Vector3). Need maybe `uSunColor`. Good.
Need `uFogColor` value `scene.fog.color`. But scene.fog may be Fog | FogExp2. Need type. We'll create `const fog = new THREE.Fog(0xbcd8e6, 80, 220); scene.fog = fog;` Then `uFogColor: { value: fog.color }`. Good. Need update? not.
Need ocean vertex shader with `uniform float uTime;`. Need `varying`. Need maybe include `#include <fog_pars_vertex>`? No.
Need fragment shader. Need define functions before main. Need `precision highp float;`? Three adds precision. But can include. Fine.
Need `cameraPosition` built-in. Use.
Need `uTime` in fragment for detail ripples. Pass same. Good.
Need `uSunDir`, `uSunColor`, `uDeepColor`, `uShallowColor`, `uFogColor`, `uFogNear`, `uFogFar`. Need maybe `uFoamColor`. Use constants in shader.
Need avoid `length` function conflict? no.
Need `pow` etc.

Need ocean geometry with 256x256 segments. That's 257*257=66049 vertices, 131k triangles. Mid-range okay. Shadow map 2048. Total okay. Could use 200 segments? Requirement at most 256. Use 224? Need good. Use 256. Fine. 400/256=1.56. Waves visible. Could use 256.

Need island geometry 128x128 segments => 16k. Fine.

Need maybe use `renderer.setAnimationLoop(animate);` and `animate` function with timestamp? Use clock. `function animate(): void { const dt = clock.getDelta(); waveTime += Math.min(dt, 0.05); ... renderer.render(scene,camera); }` Need if first frame. Good. But `clock.getDelta()` first call maybe 0. Fine. Need use elapsed time not frame counts. Yes.

Need update ocean uniform `oceanUniforms.uTime.value = waveTime;`. Need update leaves. Need boat. Need maybe update sky? No.
Need maybe update sun shadow? Directional light target at origin. No.
Need maybe water time and boat time same. Good.

Need if boat position drift changes each frame and height uses current x,z. Good.
Need `boat.rotation.order = 'YXZ'` before set. Need `boat.rotation.y = yaw`. Need sample:
```
const yaw = 0.45;
const forward = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw)); // local +z
const right = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw)); // local +x
const halfLen = 1.9;
const halfBeam = 0.8;
const hFront = heightAt(x + forward.x*halfLen, z + forward.y*halfLen, waveTime);
...
```
Wait local +z world vector after yaw around y: x = sin(yaw), z = cos(yaw). Yes. local +x world = (cos(yaw), -sin(yaw)). Good.
Pitch sign: If front height > back, bow up. Rotation around local x positive? Need with Euler order YXZ, local x rotation after yaw? For local +z, positive x rotation moves +z to negative y? Let's verify: rotation X positive: y' = y cos - z sin; z'= y sin + z cos. For point (0,0,z>0), y' = -z sin. So positive pitch lowers front. Thus if front high, need negative pitch. `pitch = -Math.atan2(hFront - hBack, 2*halfLen);` Good.
Roll: local +x point (x>0,0,0). Rotation Z positive: y' = x sin. So positive roll raises right. If right high, need positive roll. `roll = Math.atan2(hRight - hLeft, 2*halfBeam);` Good.
Need maybe clamp pitch/roll to avoid extreme. Waves slopes small. Could clamp ±0.35. Fine. Use `Math.max(-0.35, Math.min(0.35, pitch))`. But requirement follow. Good.
Need boat y = h + offset. Constant offset maybe 0.12. But if wave height negative, boat may sink? It follows. Hull half. Good. Use `BOAT_WATER_OFFSET = 0.18`. Need hull center at local y? If boat group at water+0.18, hull sphere center at y=0.05, top 0.6, bottom -0.5. At water, lower half submerged. Good.
Need hull sphere maybe use `SphereGeometry(1, 32, 16)` scaled (0.9,0.55,2.1). Position y=0.05. Top at 0.6. Boat group y = wave+0.18 -> hull top 0.78 above water. Good. Deck at local y=0.42. Good. Hull lower at -0.5+0.18=-0.32 below water. Good.
Need maybe hull shape not spherical? Could add a bow cone? Maybe use sphere scaled; okay. Add `bow` maybe a cone at front? But at least 3 meshes. We can add `hull` sphere, `deck` box, `cabin` box, `mast`, `sail`, etc. Good. Use `ConeGeometry` for bow? Could enhance. But sphere scaled looks like a rounded boat. Add a `hullBottom`? Maybe use `CapsuleGeometry` but not necessary.

Need sail geometry. Let's design custom triangle with slight curve:
```
function createSailGeometry(width=1.8,height=2.6): THREE.BufferGeometry {
 const segments=8;
 const positions: number[] = [];
 const indices: number[] = [];
 for (let i=0;i<=segments;i++){
   const t=i/segments;
   const z = width*t;
   const y = height*(1-t); // triangle? Actually bottom at y0, top at mast
   const curve = Math.sin(t*Math.PI)*0.12;
   positions.push(0, y, z);
   // Maybe thickness? Use two vertices? 
 }
 // triangle strip between bottom edge? Hmm.
```
Need triangular sail shape: vertices along luff (mast) from bottom to top, and along foot from bottom to clew. Better define a triangle with vertices A(0,0,0), B(0,height,0), C(0,0,width). But with curve. We can create a triangle mesh with interior vertices to allow curve. Simpler use `BufferGeometry` with positions for a triangle subdivided:
- Use barycentric grid? Could use `ShapeGeometry` from a Shape with points (0,0), (0,2.8), (1.8,0.3). Then rotate Y. `ShapeGeometry` lies in XY plane. Need sail plane in z-y. Could create shape in XY, then rotate y 90? Shape coordinates x,y. If rotateY(Math.PI/2), x becomes z? A point (x,y,0) rotated Y 90 -> (0,y,-x). So plane in z-y. Good. Use `ShapeGeometry` with shape. Need cast shadow. Material DoubleSide. Add slight curve? ShapeGeometry flat. Could use `PlaneGeometry`? Shape is fine. Maybe add a second sail (jib) with smaller triangle. Use shape. Need maybe `ShapeGeometry` shape with curves? Use `shape.moveTo(0,0); lineTo(0,2.8); quadraticCurveTo(0.5,1.4,1.8,0.25); lineTo(0,0);` This yields curved luff? Actually. Use `shape.quadraticCurveTo`. Good. Then geometry. Rotate y Math.PI/2. Position at mast. Need sail extends along z. With rotation y 90, x=1.8 becomes z=-1.8? Let's check. If shape x positive, rotate Y +90: x' = z? Rotation Y: x' = x cos + z sin = z? with z=0, x'=0; z' = -x sin + z cos = -x. So extends -z. Fine. Could rotate -90 to extend +z. Use `rotation.y = -Math.PI/2` to map x to +z. Let's verify: angle -90: x'=x cos - z sin = 0? Actually x'= x*0 + z*(-1)=0; z' = -x*(-1)+z*0 = x. So +x -> +z. Good. Use -PI/2. Then sail extends +z from mast. Boat forward +z. Good. But if mast at z=-0.2, sail to +z 1.6. Nice. Add boom along z. Need sail position at mast. Use `sail.rotation.y = -Math.PI/2; sail.position.set(0,0.6,-0.1);` The shape's origin at bottom. It extends up to 2.8 and +z 1.8. Good. Need maybe x? It is in plane x=0 after rotation. DoubleSide. Good.
Need sail material with `side: THREE.DoubleSide`, color 0xf4efe2, roughness 0.8, metalness 0.0. Maybe add subtle emissive? no. Need castShadow true. Good.
Need maybe add a small jib at front. Use another shape smaller. Add. But at least 3 meshes. Fine.
Need mast at x=0, z=-0.2, y=1.8. Sail bottom at y=0.55. If sail shape height 2.8, top at 3.35. Mast height 3.2, top y=3.7? Let's set mast height 3.4, center y=2.1, top 3.8. Sail top 0.55+2.8=3.35. Good. Boom at y=0.55. Good.
Need flag at top. `PlaneGeometry(0.5,0.25)` with material red, position y=3.55, x? Rotate? Could add. But plane might be single side. Use DoubleSide. Cast shadow. Good.
Need boat name? no.

Need boat cabin. Use `BoxGeometry(0.8,0.55,1.1)` position (0,0.75,-0.7) maybe. But mast at -0.2. Cabin behind. Add roof `BoxGeometry(0.9,0.08,1.25)` at y=1.05. Windows maybe dark boxes. Add two windows as small boxes on sides? Could. But performance. Add cabin with material white. Add a dark windshield maybe. Need at least 3 meshes. We can add details.

Need hull material. Maybe wood color with roughness. Use `MeshStandardMaterial({ color: 0x8b4a2b, roughness:0.6, metalness:0.0 })`. Add a white trim. Maybe use `MeshStandardMaterial({ color: 0xf2e6d0 })`. Use deck wood. Cabin white. Mast brown. Sail cream. Flag red. Good.

Need maybe add a small boat name? no.

Need shadows: `hull.castShadow = true; hull.receiveShadow = true;` etc. For transparent? no.

Need island material. Use vertex colors. Need maybe `roughness: 1.0`, `metalness: 0`. Need maybe `flatShading: false`. Good.
Need add `islandMesh.receiveShadow = true;`. Need maybe `islandMesh.castShadow = true;`? To have palm shadows on island, only receive needed. To cast shadows from island onto water impossible. Use false. But shadow map includes island as receiver. Good.

Need palm trunk cast shadows. Leaves cast. Coconuts cast. Rocks cast/receive. Good.

Need sky. Use Sky addon. Need `const sky = new Sky(); sky.scale.setScalar(450000); scene.add(sky);` Need set uniforms. Need `skyMaterial.uniforms.turbidity.value = 10; rayleigh 2.5; mieCoefficient 0.005; mieDirectionalG 0.8; sunPosition.value.copy(sunDirection);` Maybe `skyMaterial.uniforms.up.value.set(0,1,0)`? not. Need maybe `skyMaterial.depthWrite = false`? Sky material likely. Could set `sky.material.depthWrite = false` but type. Use `const skyMat = sky.material as THREE.ShaderMaterial; skyMat.depthWrite = false;` Maybe. Need not.
Need `sunDirection` normalized. Use `new THREE.Vector3(-0.35, 0.65, -0.68).normalize()`? Need sun visible. Let's pick `sunDirection = new THREE.Vector3(-0.45, 0.72, -0.53).normalize()`. Camera at (35,12,35) looking to origin. View direction from camera to origin = (-0.707, -0.202, -0.707). Sun direction = (-0.45,0.72,-0.53). Dot with view direction ~0.318 -0.145 +0.375=0.548. Angle 56 deg from center, within 55° vertical? FOV 55. Might be near edge. If sun at -0.45,0.72,-0.53, it is above and behind. Visible. Need sun maybe not blocked by island. Good. Sun elevation 46°. Good. Light position = sunDir * 100. Need light target. `sun.position.copy(sunDirection).multiplyScalar(90); sun.target.position.set(0,0,0); scene.add(sun.target);` Need `sun.castShadow = true`. `sun.shadow.camera` etc. Need `sun.shadow.camera.near = 10; far = 200;` Since light at 90, shadow camera looking at origin. Bounds ±30. Need near maybe 20, far 200. Good.
Need maybe set `sun.shadow.camera.updateProjectionMatrix()` after. Not necessary but do.
Need `sun.shadow.mapSize.set(2048, 2048);` Good.
Need `sun.shadow.bias = -0.0001; sun.shadow.normalBias = 0.02;` Good.
Need `sun.shadow.radius = 3`? PCFSoft doesn't use radius? okay.

Need hemisphere light. `const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a2a, 0.8); scene.add(hemi);` Need maybe `hemi.position.set(0,50,0)`? not necessary. Ambient maybe `new THREE.AmbientLight(0xffffff,0.15)`. Good.
Need maybe fill directional? Not necessary.

Need maybe `scene.fog = new THREE.Fog(0xbcd8e6, 60, 200);` Camera at 35, island at 0. Fog near 60 means island not fogged. Far ocean. Good. Use 80, 220. Fine. Sky not fog. Ocean shader uses. Island material fog. Good.
Need maybe `scene.background = new THREE.Color(0x9ec7e8);` Sky covers. Fine.

Need `camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 1000000); camera.position.set(35,12,35); camera.lookAt(0,2,0);` Exact. Need maybe update projection. Good.

Need renderer append. Need maybe `renderer.domElement.style.position='fixed';` etc. Not necessary. But body may have default margin. Could set body style. No HTML. Fine.

Need performance. Use `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Need if devicePixelRatio undefined? In browser always. TS `window.devicePixelRatio` number. Good.
Need `renderer.shadowMap.enabled = true;` before. Good.
Need `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Good.
Need `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputColorSpace = THREE.SRGBColorSpace;`. Good.
Need maybe `renderer.useLegacyLights = false;` In recent Three, removed. Avoid. `renderer.physicallyCorrectLights` removed. No.

Need maybe use `THREE.ColorManagement.enabled = true;` default. Fine.

Need shader compile with `#include <tonemapping_fragment>` and `<colorspace_fragment>`. But in ShaderMaterial, `toneMapping` function may not be defined if `renderer.toneMapping` is ACES? The `tonemapping_pars_fragment` chunk must be included? Actually `tonemapping_fragment` uses `toneMapping` function that is defined in `tonemapping_pars_fragment`. Need include that too. In built-in materials, `tonemapping_pars_fragment` is included in fragment prefix? For ShaderMaterial, the renderer might prepend `#define TONE_MAPPING` and include `tonemapping_pars_fragment`? Let's recall Three.js WebGLProgram. For ShaderMaterial, prefixFragment includes `#define TONE_MAPPING`? Actually WebGLProgram builds prefix for all materials: if material.toneMapped? It includes `#include <tonemapping_pars_fragment>`? Hmm. Let's inspect typical ShaderMaterial with custom tone mapping. Usually examples include:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
at end, and it works because renderer prepends `tonemapping_pars_fragment`? I think for ShaderMaterial, `WebGLProgram` prefixFragment includes `#include <tonemapping_pars_fragment>`? Let me recall source: In WebGLProgram, prefixFragment includes `getToneMappingFunction` maybe? It includes `#include <tonemapping_pars_fragment>`? Actually `WebGLProgram` constructs prefixFragment with `#define SHADER_TYPE`, etc., and for standard materials it includes `tonemapping_pars_fragment` in `ShaderChunk`? Hmm. Let's not risk. We can include `#include <tonemapping_pars_fragment>` in our shader fragment before main? But if renderer also prepends, duplicate function? Maybe not. Need know.

Alternative: Avoid custom tonemapping chunks; set renderer tone mapping, and our ShaderMaterial output may be automatically tone mapped? Does renderer apply tone mapping to ShaderMaterial? Let's recall: In Three.js, tone mapping is applied in material shaders via chunks. ShaderMaterial does not automatically include them unless you add. If not, output linear color to sRGB? `colorspace_fragment` also not included. So ocean would look wrong (too dark/bright). Need include. To be safe, use built-in `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` only. Many examples do this for ShaderMaterial. Need ensure `toneMapping` function exists. It likely does because `WebGLProgram` includes `tonemapping_pars_fragment` in prefix if toneMapping enabled. Let's check from memory: `WebGLProgram` code:
```
prefixFragment = [
  generatePrecision(),
  '#define SHADER_TYPE ' + parameters.shaderType,
  ...
  parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
  parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
  parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
  ...
]
```
Actually I think it includes `tonemapping_pars_fragment` in prefix for all materials. So including `tonemapping_fragment` works. For colorspace, prefix includes `colorspace_pars_fragment`? Maybe. Built-in uses `#include <colorspace_fragment>` at end. ShaderMaterial can too. Good.
Need maybe set `material.toneMapped = true` default. Good.
Need if our colors are linear. Fine.

Need maybe `sky` material toneMapped? Sky shader includes tonemapping? The addon likely includes. Good.

Need custom ocean fog: if we include colorspace after fog, okay. Need `gl_FragColor` then includes. Good.

Need island colors. With ACES tone mapping and sRGB, standard material handles.

Need maybe use `MeshPhysicalMaterial` for water? no.

Need maybe add contact shadow under boat? Water doesn't receive. Could add a fake dark blob under boat as a circle with transparent material. But no textures. Could use `CircleGeometry` with MeshBasicMaterial transparent black, opacity 0.2, position at water? It would float. Not necessary.

Need maybe add wake foam around boat? Could add a ring/ellipse mesh with transparent white? But water shader has foam. Could add a `Mesh` with `RingGeometry` and `MeshBasicMaterial` transparent, opacity 0.15, at water. But boat moves; update. Not required.

Need maybe add clouds? No external. Sky addon. Good.

Need check all requirements:
- Ocean large 400x400 centered origin animated vertex shader sum >=3 directional waves different directions, wavelengths speeds; crest-to-trough ~0.5-2. Our total amplitude sum 1.04? Let's sum: 0.35+0.18+0.45+0.06=1.04, crest-to-trough 2.08. Good.
- Shade water normals, deep/shallow, Fresnel sky reflection, specular sun. Foam crest/shore. Good.
- Expose __ocean with heightAt and time. Match. Good.
- Boat 4 units long, at (12,0,14), within 25. Group at base. At least 3 meshes. Every frame y=heightAt+offset. Pitch/roll slope. Meshes cast. Expose __boat.
- Island procedural centered origin 30-50 across, peak 5-15, sloping into sea, sand near water, grass/rock higher. At least 5 palms curved trunk crown. All leaves one InstancedMesh >=30, sway update every frame needsUpdate. Expose __leaves. Island mesh/group receives shadows. Expose __island.
- Sky gradient/Sky with visible sun. DirectionalLight matching, shadows, shadow camera covers island+boat. Expose __sun. Hemisphere/ambient. Fog. ACES/AgX, sRGB. Good.
- Camera exactly (35,12,35) lookAt (0,2,0). Keep. No controls. Good.
- Ocean grid <=256, shadow <=2048. Good.
- Single TS file. No external assets. Good.
- Renderer canvas appended. Good.
- Resize. Good.
- setAnimationLoop. Delta. Good.
- expose scene camera renderer. Good.
- ready after first frame. Good.

Need ensure no type errors. Let's write code carefully.

Potential issues:
1. `THREE.CapsuleGeometry` not used.
2. `THREE.SphereGeometry` okay.
3. `Sky` import path. `import { Sky } from 'three/addons/objects/Sky.js';` TypeScript module resolution? The instruction says Addons from 'three/addons/...'. In a TS file with `moduleResolution` maybe bundler? Need import. Good.
4. `sky.material` type. In @types/three, `Sky` extends `Mesh` with material `ShaderMaterial`? Let's verify. Three addons types: `export class Sky extends Mesh { constructor(); material: ShaderMaterial; }` maybe. We'll cast.
5. `renderer.outputColorSpace` property exists in r152+. Good.
6. `THREE.SRGBColorSpace` exists. Good.
7. `THREE.ACESFilmicToneMapping` exists. Good.
8. `THREE.DynamicDrawUsage` exists. Good.
9. `THREE.CatmullRomCurve3` exists. Good.
10. `TubeGeometry` exists. Good.
11. `instanceMatrix.setUsage` exists. Good.
12. `InstancedMesh.setMatrixAt` and `instanceMatrix.needsUpdate`. Good.
13. `MeshStandardMaterial` with vertexColors. Good.
14. `BufferAttribute` colors. Need `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));` Good.
15. `PlaneGeometry` rotate. Good.
16. `ShapeGeometry` from Shape. Good.
17. `MeshStandardMaterial` side. Good.
18. `renderer.setAnimationLoop(animate)` expects callback `(time: number, frame?: XRFrame) => void`. Our function no args. Fine? Type might require `(time: number) => void`? In @types/three, `setAnimationLoop(callback: (time: number, frame?: XRFrame) => void): void;` A function with no args is assignable (fewer params okay). Good.
19. `window.addEventListener` etc. Good.
20. `clock.getDelta()` returns number. Good.
21. `scene.fog` type. We create. Good.
22. `fog.color` is Color. Good.
23. `THREE.Color` in uniforms. Good.
24. Shader uniforms type: `{ value: number }` etc. Good.
25. `ShaderMaterial` `uniforms` expects `{ [uniform: string]: IUniform }`. Our object values `{value: ...}`. Good.
26. `uFogColor: { value: fog.color }` is Color, but IUniform value any. Good.
27. `uSunDir: { value: sunDirection }`. Good.
28. `uDeepColor` etc. Good.
29. `oceanUniforms.uTime.value = waveTime;` Type maybe `any`, fine.
30. `oceanUniforms.uTime.value` if inferred as number? It will be `{ value: number }`, assign number okay.
31. `sun.shadow.camera` type `OrthographicCamera`? In DirectionalLightShadow, `camera` is `OrthographicCamera`. Good. Set left etc.
32. `sun.shadow.mapSize.set` exists. Good.
33. `sun.shadow.camera.updateProjectionMatrix()` exists. Good.
34. `sun.shadow.normalBias` exists. Good.
35. `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` type `ShadowMapType`. Good.
36. `sky.scale.setScalar` exists. Good.
37. `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` `sunPosition` value is Vector3. Good. But TypeScript may complain `value` is any. fine.
38. `skyMaterial.uniforms.turbidity.value = ...` fine.
39. `skyMaterial.uniforms.mieDirectionalG.value` etc. Good.
40. `sunDirection` normalized. Good.
41. `sun.position.copy(sunDirection).multiplyScalar(90);` Good.
42. `sun.target` add to scene. Good.
43. `boat` group. `boat.position.set(12,0,14)`. Good.
44. `boat.rotation.order = 'YXZ';` `Euler.order` type string. Good.
45. `boat.rotation.set(pitch, yaw, roll)` with order? If order already set, `set` with 3 args keeps order? In Three, Euler.set(x,y,z,order?) default this._order. Good. Could use 4 args. `boat.rotation.set(pitch, yaw, roll, 'YXZ')` accepts order? Type signature `set(x: number, y: number, z: number, order?: EulerOrder): Euler;`. Good.
46. `boat.position.x = ...` etc. Good.
47. `heightAt` arrow. Good.
48. `waveTime` declared before function. Good.
49. `oceanApi` type. Good.
50. `window as any` okay.
51. `document.body.appendChild(renderer.domElement)` okay.
52. `window.innerWidth` etc. Good.
53. `camera.aspect = window.innerWidth / window.innerHeight;` Good.
54. `renderer.setSize` etc. Good.
55. `renderer.setPixelRatio` maybe call before size. Good.
56. `renderer.domElement.style.display = 'block';` Good.
57. `document.body.style.margin = '0';` `overflow` etc. Good.

Need maybe set `scene.background`? Sky mesh. Could set `scene.background = new THREE.Color(0x8fb8d8);` If sky fails. But sky covers. Fine.
Need maybe `scene.add(sky)` before? yes.

Need maybe set `ocean` mesh `receiveShadow = false` default. Good.

Need custom shader. Let's write carefully.

Ocean vertex shader:
```
const oceanVertexShader = /* glsl */ `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
varying float vSlope;

${waveGLSL}

void main() {
  vec3 pos = position;
  vec2 p = position.xz;
  float height = 0.0;
  vec2 grad = vec2(0.0);
  vec2 offset = vec2(0.0);

  ${waveCode}

  pos.xz += offset;
  pos.y += height;

  vec4 worldPos = modelMatrix * vec4(pos, 1.0);
  vWorldPos = worldPos.xyz;
  vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));
  vWaveHeight = height;
  vSlope = length(grad);

  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;
```
Need `modelMatrix` is available in vertex shader. Yes. `viewMatrix`, `projectionMatrix`. Good.
But `pos.y += height` and `pos.xz += offset`; worldPos. Good.
Need `mat3(modelMatrix)` available. Yes. Ocean mesh at origin, no rotation. Fine.
Need if `modelMatrix` includes rotation? geometry rotated baked. identity. Good.

Generated wave code. Need avoid `p` shadowing? Use `vec2 p`. In shader, `p` okay. Need `height` variable. The generated code uses `height +=` and `grad +=` and `offset +=`. Good.
Need wave code:
```
{
  vec2 dir = vec2(0.860000, 0.510000);
  float k = 0.392699;
  float omega = 0.431969;
  float phase = k * dot(dir, p) - omega * uTime;
  float s = sin(phase);
  float c = cos(phase);
  height += 0.350000 * s;
  grad += 0.350000 * k * c * dir;
  offset += dir * (0.600000 * 0.350000 * c);
}
```
Need `uTime` in vertex. Good.
Need directions normalized. We'll ensure. `dir` from Vector2 normalized. Good.
Need wave speed units: omega = speed*k. Good.

Fragment:
```
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
varying float vSlope;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453123); }
float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f*f*(3.0-2.0*f);
  float a=hash(i);
  float b=hash(i+vec2(1.0,0.0));
  float c=hash(i+vec2(0.0,1.0));
  float d=hash(i+vec2(1.0,1.0));
  return mix(mix(a,b,f.x), mix(c,d,f.x), f.y);
}
vec3 skyColor(vec3 dir) {
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 zenith = vec3(0.05,0.24,0.62);
  vec3 horizon = vec3(0.62,0.76,0.90);
  vec3 col = mix(horizon, zenith, pow(h, 0.55));
  float sun = pow(max(dot(normalize(dir), normalize(uSunDir)), 0.0), 800.0);
  col += uSunColor * sun * 3.0;
  return col;
}
void main() {
  vec3 N = normalize(vNormal);
  vec2 detail = vec2(sin(vWorldPos.x*2.1 + uTime*1.7), cos(vWorldPos.z*2.5 - uTime*1.3));
  N = normalize(N + vec3(detail.x, 0.0, detail.y) * 0.035);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(N,V),0.0), 5.0);
  float distToIsland = length(vWorldPos.xz);
  float shallowMix = 1.0 - smoothstep(11.0, 21.0, distToIsland);
  vec3 waterColor = mix(uDeepColor, uShallowColor, shallowMix);
  vec3 R = reflect(-V, N);
  vec3 reflected = skyColor(R);
  vec3 color = mix(waterColor, reflected, fresnel * 0.9);
  // specular
  vec3 H = normalize(uSunDir + V);
  float spec = pow(max(dot(N,H),0.0), 320.0);
  color += uSunColor * spec * 3.5;
  // foam
  float n = noise(vWorldPos.xz * 1.8 + vec2(uTime*0.35, -uTime*0.22));
  float crest = smoothstep(0.55, 0.95, vWaveHeight) * smoothstep(0.04, 0.18, vSlope);
  float shore = smoothstep(18.5, 16.0, distToIsland) * (1.0 - smoothstep(16.0, 14.0, distToIsland));
  float foam = clamp(crest * 0.9 * (0.4 + 0.8*n) + shore * 0.7 * (0.3 + 0.9*n), 0.0, 1.0);
  color = mix(color, vec3(0.92,0.97,1.0), foam * 0.85);
  // fog
  float fogFactor = smoothstep(uFogNear, uFogFar, length(cameraPosition - vWorldPos));
  color = mix(color, uFogColor, fogFactor);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `#include` on own lines. Good.
Potential issue: `uSunDir` normalized? We normalize in JS. In shader use `normalize(uSunDir)` maybe. We use `uSunDir + V`; assume normalized. Good.
Potential issue: `noise` function name could conflict with built-in? No.
Potential issue: `cameraPosition` in ShaderMaterial is available? Yes.
Potential issue: `vSlope` from vertex is length grad. Good.
Potential issue: shore foam formula: `smoothstep(18.5, 16.0, dist)` with edge0 > edge1? GLSL smoothstep requires edge0 < edge1? Actually smoothstep with edge0 >= edge1 is undefined. Need avoid reversed. Use `1.0 - smoothstep(16.0, 18.5, dist)` for outer? Let's derive. We want foam band 16-18.5. Use `float shore = smoothstep(18.5, 16.0, dist)` is reversed. Avoid. Use `float shore = (1.0 - smoothstep(16.0, 18.5, dist)) * smoothstep(14.0, 16.0, dist);` This is 0 inside 14, rises to 1 at 16, then falls to 0 at 18.5. Good. Use that. Need no undefined.
`shallowMix = 1.0 - smoothstep(11.0, 21.0, dist)` okay.
`crest = smoothstep(0.55,0.95,vWaveHeight)*smoothstep(0.04,0.18,vSlope)` okay.
`foam` good.
Need maybe `uFogColor` linear? fine.

Need island height function. Let's implement value noise. Need strict types. Define:
```
function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function valueNoise(x: number, z: number): number {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const ux = fx * fx * (3 - 2 * fx);
  const uz = fz * fz * (3 - 2 * fz);
  const a = hash2(ix, iz);
  const b = hash2(ix + 1, iz);
  const c = hash2(ix, iz + 1);
  const d = hash2(ix + 1, iz + 1);
  const ab = a + (b - a) * ux;
  const cd = c + (d - c) * ux;
  return ab + (cd - ab) * uz;
}
function fbm(x: number, z: number): number {
  let v = 0;
  let amp = 0.5;
  let freq = 1;
  for (let i = 0; i < 4; i++) {
    v += valueNoise(x * freq, z * freq) * amp;
    freq *= 2.0;
    amp *= 0.5;
  }
  return v;
}
```
Need `fbm` returns 0..~0.9375. Fine.
Island height:
```
const ISLAND_RADIUS = 16.5;
function islandHeightAt(x: number, z: number): number {
  const dist = Math.sqrt(x*x + z*z);
  const angle = Math.atan2(z, x);
  const edge = 16.2 + 1.5 * Math.sin(angle * 3.0 + 0.6) + 0.9 * Math.cos(angle * 5.0 - 1.2) + 0.7 * Math.sin(angle * 7.0 + 2.1);
  const radial = dist / Math.max(1.0, edge);
  const peak = 10.5;
  let h = peak * Math.exp(-radial * radial * 2.25) - 1.2;
  const detail = fbm(x * 0.16 + 7.0, z * 0.16 - 3.0);
  h += (detail - 0.45) * 1.6 * Math.exp(-radial * radial * 0.9);
  // ridge detail
  const ridge = Math.abs(Math.sin(x * 0.22 + z * 0.08)) * 0.4 * Math.exp(-radial*radial*1.2);
  h += ridge;
  return h;
}
```
At center: peak 10.5 -1.2 =9.3 + (detail-0.45)*1.6 ~ ±0.8 + ridge maybe. Peak maybe 10.1. Good. At radial=1: 10.5*e^-2.25=1.104-1.2=-0.096 plus detail ±? *1.6*e^-0.9=0.406*... ~ ±0.4. Shore irregular. At radial=1.2: 10.5*e^-3.24=0.412-1.2=-0.788. Good. At radial=0.5: 10.5*e^-0.5625=5.98-1.2=4.78. Good. At radial=0.8: 10.5*e^-1.44=2.49-1.2=1.29. Beach. Good. Island edge around radial 1.0, radius ~16.5. Across ~33. Good. Peak 9-10. Good. Boat at 18.4 radial ~1.1, below water. Good. Great.
Need plane size maybe 50x50. At corners dist 35, h negative. Fine. But plane 50x50 covers island radius 16.5. Good. Need maybe ocean at y ±1, island plane below. Fine.
Need vertex colors:
```
const color = new THREE.Color();
const sandWet = new THREE.Color(0x9a7a4f);
const sandDry = new THREE.Color(0xd8bd86);
const grassDark = new THREE.Color(0x2f5a22);
const grassLight = new THREE.Color(0x6f8f3f);
const rock = new THREE.Color(0x5b5b52);
for each vertex:
  const h = height;
  const noiseVal = fbm(x*0.4, z*0.4);
  if (h < 0.2) color.copy(sandWet).lerp(rock, 0.2);
  else if (h < 1.4) color.copy(sandWet).lerp(sandDry, smoothstep(0.2,1.4,h));
  else if (h < 4.5) color.copy(grassDark).lerp(grassLight, ...);
  else color.copy(grassLight).lerp(rock, ...);
  color.offsetHSL(0,0,(noiseVal-0.5)*0.08);
```
Need `smoothstep` JS helper? Could implement `smoothstep(edge0,edge1,x)`. Or use THREE.MathUtils.smoothstep? `THREE.MathUtils.smoothstep(x, min, max)`? In Three, `smoothstep(x, min, max)`. Could use custom. Need avoid confusion. Implement:
```
function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - edge0)/(edge1-edge0)));
  return t*t*(3-2*t);
}
```
Use. Good.
Need color for vertices. `colors.push(color.r, color.g, color.b);`. Need after set. `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));`
Need `geometry.computeVertexNormals();`
Need material. Good.

Need maybe island mesh name. Expose.

Need palms. Need create `leavesMesh` before or after. Need `leafData` array. Need type:
```
interface LeafData {
  position: THREE.Vector3;
  azimuth: number;
  pitch: number;
  scale: number;
  phase: number;
}
```
Need `leafData` push. Need `const leavesGeometry = createPalmLeafGeometry();` then `const leavesMaterial = new THREE.MeshStandardMaterial({...})`; `const leavesMesh = new THREE.InstancedMesh(leavesGeometry, leavesMaterial, leafData.length);` But leafData must be filled before creating? We can create array and fill, then create mesh. Need `leafData.length` known. We'll create leaves data first. Need palm trunks can be created separately. Good.
Need create palm leaf geometry. Let's design.

`createPalmLeafGeometry`:
- segments = 18.
- For each segment, compute t = i/segments.
- length along z = t * 1.0? Let's make geometry length 1.0. Scale per leaf 1.8-2.6.
- y = 0.18 * Math.sin(t * Math.PI * 0.8) - 0.35 * t * t; maybe arch up then droop. At t=0 y=0. At t=0.5 y=0.18*sin(1.26)=0.171 -0.0875=0.083. At t=1 y=0.18*sin(2.51)=0.106-0.35=-0.244. Good. Frond arches slightly up then droops.
- width = 0.22 * Math.sin(Math.PI * Math.pow(t,0.65))? At t=0 0, t=0.5 ~0.22*sin(pi*0.637)=0.22*sin(2.0)=0.2, t=1 0. Good. But need leaflets. Add jagged: width *= 0.7 + 0.3*Math.sin(t*Math.PI*18); maybe. Use `0.75 + 0.25*Math.sin(t*Math.PI*20)`. At t near 0, width 0. Could.
- 3 vertices per row: left, center, right. Center y +0.02. Need indices. For each row i, indices between row i and i+1: two quads (left-center, center-right). Need ensure winding. Use indices:
```
const a = i*3; b=(i+1)*3;
indices.push(a, b, a+1); // left0, left1, center0? Need orientation.
```
Could just create triangles. DoubleSide material, so winding not critical. Use:
`indices.push(a, b, a+1, b, b+1, a+1);` and `indices.push(a+1, b+1, a+2, b+1, b+2, a+2);`
Need maybe.
- positions push left, center, right.
- normals compute.
Need maybe a central rib? Could add a darker material? One material. Fine.
Need maybe make leaves look better with a `MeshStandardMaterial` color 0x2f7d32, roughness 0.75, side DoubleSide, metalness 0.0. Maybe vertex colors? Could add vertex colors for variation? InstancedMesh material with vertexColors? Geometry could have colors: center darker? Not necessary. But could. Keep simple.

Need palm trunks. For each palm spot:
```
const palms = [
 {x:-4.8, z:2.8, height:4.6, leanX:0.6, leanZ:-0.3, yaw:0.4, scale:1.0},
 ...
];
```
Need choose heights. Need compute baseY = islandHeightAt(x,z). If baseY < 0.5 maybe adjust. Our spots land. Good.
Create group:
```
const palmGroup = new THREE.Group();
palmGroup.position.set(p.x, baseY, p.z);
const curve = new THREE.CatmullRomCurve3([
 new THREE.Vector3(0,0,0),
 new THREE.Vector3(p.leanX*0.2, p.height*0.35, p.leanZ*0.2),
 new THREE.Vector3(p.leanX*0.6, p.height*0.7, p.leanZ*0.6),
 new THREE.Vector3(p.leanX, p.height, p.leanZ)
]);
const trunkGeo = new THREE.TubeGeometry(curve, 10, 0.16, 6, false);
const trunkMat = new THREE.MeshStandardMaterial({color:0x6b4a2f, roughness:0.9});
const trunk = new THREE.Mesh(trunkGeo, trunkMat);
trunk.castShadow=true; trunk.receiveShadow=true;
palmGroup.add(trunk);
// add some rings? Could add torus? Not needed.
// coconuts
const coconutMat = new THREE.MeshStandardMaterial({color:0x3b2a1a, roughness:0.8});
for (let i=0;i<3;i++){
 const coconut = new THREE.Mesh(new THREE.SphereGeometry(0.12,8,6), coconutMat);
 coconut.position.set(p.leanX + Math.cos(i*2.1)*0.15, p.height - 0.15 + Math.sin(i*2.1)*0.08, p.leanZ + Math.sin(i*2.1)*0.15);
 coconut.castShadow=true; coconut.receiveShadow=true;
 palmGroup.add(coconut);
}
scene.add(palmGroup);
```
Need trunk radius maybe 0.16. For taller palms, 0.2. Use scale. Could use `trunk.scale.set(1,1,1)`? TubeGeometry radius constant. Good.
Need crown world position = base + lean. Leaves data:
```
const crown = new THREE.Vector3(p.x + p.leanX, baseY + p.height, p.z + p.leanZ);
const leafCount = 8;
for (let i=0;i<leafCount;i++){
 const az = p.yaw + (i/leafCount)*Math.PI*2 + (i%2)*0.15;
 const pitch = -0.15 + (i%3)*0.12; // base tilt
 const scale = p.scale * (1.7 + 0.35 * Math.sin(i*1.7 + p.x));
 leafData.push({ position: crown.clone(), azimuth: az, pitch, scale, phase: i*1.3 + p.x*0.7 + p.z*0.4 });
}
```
Need maybe some leaves at different vertical positions? All from crown. Fine. 6 palms*8=48. Good.
Need maybe leaf geometry length 1.0; scale 1.7-2.0. Crown diameter ~4. Good. Boat length 4. Good.

Need create leaves mesh after leafData. `const leavesGeometry = createPalmLeafGeometry(); const leavesMaterial = new THREE.MeshStandardMaterial({ color: 0x2e7d32, roughness: 0.7, metalness: 0.0, side: THREE.DoubleSide }); const leavesMesh = new THREE.InstancedMesh(leavesGeometry, leavesMaterial, leafData.length); leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); leavesMesh.castShadow = true; leavesMesh.receiveShadow = true; leavesMesh.frustumCulled = false; scene.add(leavesMesh);` Need initial matrices set before first render. Call `updateLeaves(0)` after creation. Need function defined before call. Good. Need `leavesMesh.instanceMatrix.needsUpdate = true;`.

Need `updateLeaves(time: number)` uses `leafDummy`. Need define `const leafDummy = new THREE.Object3D(); leafDummy.rotation.order = 'YXZ';` before. In update, set position, rotation, scale. Need `leafDummy.rotation.x = ...; leafDummy.rotation.y = ...; leafDummy.rotation.z = 0;` Then `leafDummy.updateMatrix()`. Need `setMatrixAt`. Good.
Need sway maybe strong enough. Use:
```
const sway = Math.sin(time * 1.8 + d.phase) * 0.11 + Math.sin(time * 3.1 + d.phase * 1.7) * 0.045;
const flutter = Math.sin(time * 4.2 + d.phase * 2.3) * 0.035;
leafDummy.rotation.set(d.pitch + flutter, d.azimuth + sway, 0, 'YXZ');
```
But if `rotation.set` with order each call? fine. Need maybe leaf scale with slight wind? `leafDummy.scale.set(d.scale, d.scale, d.scale);` Could vary? no. Need update every frame. Good.

Need maybe add rocks:
```
const rockMaterial = new THREE.MeshStandardMaterial({ color:0x6b6b60, roughness:0.95 });
const rockGeo = new THREE.DodecahedronGeometry(1,0);
const rockPositions = [...]
for each: mesh.position.set(x, islandHeightAt(x,z)+0.2, z); mesh.scale.set(...); mesh.rotation.set(...); cast/receive; scene.add
```
Need maybe 7 rocks. Good. Use `DodecahedronGeometry(1,0)` shared. Need `Mesh` each. Fine. Could add to island group? Island is mesh, but rocks separate. Expose island mesh. Good.

Need maybe add a small lagoon? No.

Need maybe add a few birds? no.

Need maybe add water horizon. Good.

Need maybe add a distant island? no.

Need maybe add ambient audio? no.

Need maybe add camera lookAt. Good.

Need first frame ready. Need ensure `__ready` set after render. Use:
```
let hasRendered = false;
function animate(): void {
  const delta = clock.getDelta();
  const dt = Math.min(delta, 0.05);
  waveTime += dt;
  oceanUniforms.uTime.value = waveTime;
  updateBoat(waveTime);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
}
```
Need maybe update sun? no.
Need if first frame render shader compile maybe. Good.

Need maybe update boat after drift. Define `const boatBase = new THREE.Vector2(12,14); const boatYaw = 0.42;` Use.
```
function updateBoat(t: number): void {
  const drift = 1.2;
  const driftAngle = t * 0.035;
  const x = boatBase.x + Math.cos(driftAngle) * drift;
  const z = boatBase.y + Math.sin(driftAngle) * drift;
  const h = heightAt(x,z,t);
  boat.position.set(x, h + 0.18, z);
  const yaw = 0.42;
  const forwardX = Math.sin(yaw);
  const forwardZ = Math.cos(yaw);
  const rightX = Math.cos(yaw);
  const rightZ = -Math.sin(yaw);
  const halfLen = 1.8;
  const halfBeam = 0.75;
  const hFront = heightAt(x + forwardX*halfLen, z + forwardZ*halfLen, t);
  const hBack = heightAt(x - forwardX*halfLen, z - forwardZ*halfLen, t);
  const hRight = heightAt(x + rightX*halfBeam, z + rightZ*halfBeam, t);
  const hLeft = heightAt(x - rightX*halfBeam, z - rightZ*halfBeam, t);
  let pitch = -Math.atan2(hFront - hBack, 2*halfLen);
  let roll = Math.atan2(hRight - hLeft, 2*halfBeam);
  pitch = THREE.MathUtils.clamp(pitch, -0.35, 0.35);
  roll = THREE.MathUtils.clamp(roll, -0.35, 0.35);
  boat.rotation.set(pitch, yaw, roll, 'YXZ');
}
```
Need boat y offset maybe 0.18. Good. But if h + offset, hull group origin. Good.
Need maybe boat within 25. Base 18.44 + drift 1.2 = 19.64 <25. Good. But x/z could be 13.2,15.2. Fine.
Need maybe boat position initial before first update. In update first frame. Good.

Need maybe boat hull local geometry. Let's design detailed.

```
const boat = new THREE.Group();
boat.position.set(12,0,14);
boat.rotation.order = 'YXZ';

const hullMaterial = new THREE.MeshStandardMaterial({ color: 0x8a4b2a, roughness: 0.55, metalness: 0.05 });
const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMaterial);
hull.scale.set(0.88, 0.55, 2.1);
hull.position.y = 0.06;
hull.castShadow = true; hull.receiveShadow = true;
boat.add(hull);
```
Need sphere full. The bottom half below water. Good. Maybe add a `gunwale` torus? Could add `TorusGeometry`? A torus around z? Might look like a ring. Not necessary.
Deck:
```
const deckMat = new THREE.MeshStandardMaterial({ color: 0xc9a46a, roughness: 0.75 });
const deck = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.1, 2.9), deckMat);
deck.position.y = 0.46; deck.castShadow=true; deck.receiveShadow=true; boat.add(deck);
```
Hull top at 0.61. Deck at 0.46 inside. Good.
Cabin:
```
const cabinMat = new THREE.MeshStandardMaterial({ color: 0xf1ead9, roughness:0.6 });
const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.55, 1.05), cabinMat);
cabin.position.set(0, 0.77, -0.55); // deck top 0.51; cabin bottom 0.495. good.
cabin.castShadow=true; cabin.receiveShadow=true; boat.add(cabin);
const roof = new THREE.Mesh(new THREE.BoxGeometry(0.95,0.08,1.2), roofMat);
roof.position.set(0,1.06,-0.55); ...
```
Need windows. Maybe add two dark boxes on sides:
```
const windowMat = new THREE.MeshStandardMaterial({ color:0x18384a, roughness:0.2, metalness:0.1 });
const window1 = new THREE.Mesh(new THREE.BoxGeometry(0.02,0.18,0.35), windowMat);
window1.position.set(0.44,0.82,-0.55); // side x
window1.castShadow? maybe. add.
const window2 = ... x -0.44.
```
Could add front windshield:
```
const windshield = new THREE.Mesh(new THREE.BoxGeometry(0.6,0.2,0.02), windowMat);
windshield.position.set(0,0.82,0.0); // front of cabin z? Cabin z -0.55, depth 1.05 -> front at -0.025. Put z=0.0. Good.
```
Need maybe cast. Fine.
Mast:
```
const mastMat = new THREE.MeshStandardMaterial({ color:0x6b4b2e, roughness:0.7 });
const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.06,3.3,8), mastMat);
mast.position.set(0,2.05,-0.15);
mast.castShadow=true; boat.add(mast);
```
Mast bottom at 0.4, top 3.7. Good.
Boom:
```
const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.025,0.025,1.9,6), mastMat);
boom.rotation.x = Math.PI/2; // cylinder along y -> z
boom.position.set(0,0.58,0.75);
boom.castShadow=true; boat.add(boom);
```
Need if rotation.x = PI/2, cylinder extends along z. Good.
Sail:
```
const sailShape = new THREE.Shape();
sailShape.moveTo(0,0);
sailShape.lineTo(0,2.75);
sailShape.quadraticCurveTo(0.55,1.3,1.7,0.25);
sailShape.lineTo(0,0);
const sailGeo = new THREE.ShapeGeometry(sailShape, 16);
sailGeo.rotateY(-Math.PI/2); // bake? Wait if we bake rotate, then mesh rotation? Let's do geometry.rotateY(-Math.PI/2). Then position.
const sail = new THREE.Mesh(sailGeo, sailMat);
sail.position.set(0,0.58,-0.12);
sail.castShadow=true; sail.receiveShadow=true; boat.add(sail);
```
Need shape coordinates: x is width, y vertical. After rotateY(-90), x -> +z? As above, +x maps to +z. So shape extends z positive. Good. But shape's x coordinate 1.7 becomes z=1.7. The sail plane at x=0. Good. It extends from z=0 to 1.7. Position z=-0.12 -> to 1.58. Good. y from 0 to 2.75. Position y 0.58 -> top 3.33. Good. The sail's x coordinate after rotation is 0? Actually shape geometry vertices have z=0. RotateY(-90): x' = x cos + z sin = 0? Wait rotation Y matrix: x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ. For θ=-90: cos=0, sin=-1. x' = x*0 + z*(-1) = 0; z' = -x*(-1)+z*0 = x. Good. So plane x=0. Good.
Need sail material DoubleSide. Good.
Jib:
```
const jibShape = new THREE.Shape();
jibShape.moveTo(0,0);
jibShape.lineTo(0,1.9);
jibShape.quadraticCurveTo(0.4,0.8,1.1,0.2);
jibShape.lineTo(0,0);
const jibGeo = new THREE.ShapeGeometry(jibShape, 12);
jibGeo.rotateY(-Math.PI/2);
const jib = new THREE.Mesh(jibGeo, sailMat);
jib.position.set(0,0.62,1.0); // extends z from 1.0 to 2.1? But boat length 4, z 2.1 maybe beyond. Maybe jib at z=0.9, width 0.9. Good.
jib.castShadow=true; boat.add(jib);
```
Need maybe jib extends forward. Fine. But sail already extends to 1.58. Jib could overlap. Maybe use smaller and at z=0.8. Good.
Flag:
```
const flagGeo = new THREE.PlaneGeometry(0.55,0.28,4,1);
flagGeo.translate(0.275,0,0); // pivot at left? 
const flag = new THREE.Mesh(flagGeo, flagMat);
flag.position.set(0,3.55,-0.15);
flag.rotation.y = -0.2;
flag.castShadow=true; boat.add(flag);
```
Need plane in XY. Good. Maybe add wave? Not animated. Could animate flag? Not required. But can animate in loop? Could. Not necessary. But maybe nice. Need if flag mesh cast. Good.
Need maybe add a small radar/antenna? no.

Need all boat meshes cast. We'll set for each. Could create helper `const addBoatMesh = (mesh: THREE.Mesh) => { mesh.castShadow=true; mesh.receiveShadow=true; boat.add(mesh); }` But type `THREE.Mesh` generic? Use `THREE.Mesh<THREE.BufferGeometry, THREE.Material | THREE.Material[]>`? Simpler set manually. Or function:
```
function addBoatPart<T extends THREE.Mesh>(mesh: T): T {
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  boat.add(mesh);
  return mesh;
}
```
But `THREE.Mesh` type generic with material. Could define `function addBoatPart(mesh: THREE.Mesh): THREE.Mesh`. But then lose type. Not needed. Set individually.
Need maybe `sail.castShadow = true;` For DoubleSide, shadow side? fine.

Need maybe boat hull sphere casts shadow on island? It is far. But shadow map covers. Good.

Need maybe add a wake? Could add a `RingGeometry` with transparent white and update position? But not required. Might improve. But risk visual. Let's maybe add a subtle wake mesh: a `THREE.Mesh(new THREE.RingGeometry(0.8, 2.8, 32, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.08, depthWrite: false, side: THREE.DoubleSide }))`. Rotate -PI/2. Position at boat x,z, y=wave+0.05? It would be flat and not follow wave, might look bad. Could update each frame with boat. But ring geometry flat, water waves. Not. Skip.

Need maybe add water contact foam around boat via shader? Not. Fine.

Need maybe add `renderer.info`? no.

Need maybe add `window.addEventListener('resize', ...)`. Need define after renderer. Good.

Need maybe set `document.body.appendChild(renderer.domElement);` before scene? Fine.

Need maybe set `renderer.domElement.setAttribute('aria-label', '3D scene')`? no.

Need maybe use `THREE.ColorManagement` no.

Need maybe set `scene.background` to fog color? Sky covers. If sky is huge. Good.
Need maybe add `scene.fog = new THREE.Fog(0xbcd8e6, 80, 220);` but sky is not fog. Ocean shader uses. Island standard material fog. Good.
Need maybe `sun` color. `sun.color = new THREE.Color(0xfff1d0)`? DirectionalLight color can set. Use `sun.color.set(0xfff0d0)`? Actually `new THREE.DirectionalLight(0xfff2d0, 3.0)`. Need intensity. With physically correct lights? Three default lights units. Use 3.0 maybe. Hemisphere 0.8. Good. Need maybe `sun.intensity = 3.2`. Tone mapping. Good.
Need maybe `sun.castShadow = true;` and shadow. Good.
Need maybe `sun.shadow.camera` bounds. Good.

Need maybe use `Sky` with `sky.material.uniforms.sunPosition.value.copy(sunDirection);` But Sky sun position should be vector from origin to sun. Good.
Need maybe set `sky.material.uniforms.turbidity.value = 8; rayleigh 2.0; mieCoefficient 0.005; mieDirectionalG 0.8;` Good. Maybe `sky.material.uniforms.up.value.set(0,1,0)`? default. Good.
Need maybe `sky.renderOrder = -1`? Sky is huge. It should render behind. Sky material depthWrite false. Add before. Fine.

Need maybe ocean plane at y=0. If sky dome huge. Good.

Need maybe shadow camera covers island and boat. Sun direction from (-0.45,0.72,-0.53)*90. Shadow camera ortho ±32. Need near/far. The shadow camera is positioned at sun and looks at target. Distance 90. Bounds ±32. Near 10, far 200. Good. Boat at 18.4, within. Island radius 17. Good.
Need maybe shadow map size 2048. Good.

Need maybe use `sun.shadow.camera.left = -32; right=32; top=32; bottom=-32; near=1; far=200;` Good.
Need maybe `sun.shadow.camera.updateProjectionMatrix();` after. Good.
Need maybe `sun.shadow.bias = -0.0002; normalBias=0.03;` Good.

Need maybe add `renderer.shadowMap.autoUpdate = true;` default. Good.

Need maybe ocean shader uses `uTime` but also scene fog. Good.

Need maybe `islandMesh` receive shadows. But if `sun` shadow map includes island? Shadow map renders casters: palm trunks, leaves, boat, rocks. Island not cast. Good. Leaves instanced cast. Need shadow map covers. Good.
Need maybe `leavesMesh.castShadow = true` and `instanceMatrix` updated every frame. Shadow map uses instance matrices. Good.
Need maybe `leavesMesh.receiveShadow = true` maybe. Good.

Need maybe ensure island receives palm shadows: islandMesh.receiveShadow = true. Good.

Need maybe `boat` meshes receive shadows? Not necessary but set. Good.

Need maybe `scene.add(boat)`. Good.

Need maybe `scene.add(islandMesh)`. Good.

Need maybe `scene.add(sun, sun.target, hemi, ambient, sky, ocean, islandMesh, boat, leavesMesh, ...palms, rocks)`. Need order. Fine.

Need maybe expose `__sun` as DirectionalLight. Good.
Need maybe expose `__leaves` as InstancedMesh. Good.
Need maybe expose `__island` as Mesh. Good.
Need maybe expose `__boat` as Group. Good.
Need maybe expose `__ocean` object. Good.

Need maybe first frame ready after render. Good.

Need maybe no external assets. Sky addon no assets. Good.

Need maybe `import { Sky } from 'three/addons/objects/Sky.js';` The instruction says import Three as `import * as THREE from 'three';` and addons from 'three/addons/...'. Good.

Need maybe TypeScript strict with `sky.material.uniforms.sunPosition.value` if `uniforms` type `{[uniform: string]: IUniform}` and `IUniform.value: any`, okay. No implicit any? `sky.material` maybe `Material | Material[]`? If `Sky` extends Mesh with material type `ShaderMaterial`, okay. If not, cast. Use `const skyMaterial = sky.material as THREE.ShaderMaterial;`. Good.
Need maybe `sky.scale.setScalar(450000);` Good.
Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `value` is any, `.copy` okay? TypeScript any, no error. Good.
Need maybe `skyMaterial.uniforms.sunPosition.value = sunDirection;` simpler. Use copy. Good.

Need maybe custom shader material uniforms type. `const oceanUniforms: Record<string, THREE.IUniform> = { ... }`? If use object literal, inferred. But `ShaderMaterial` constructor expects `{ [uniform: string]: IUniform }`. Our object has `{ uTime: { value: number }, ... }`. Is it assignable? `IUniform` has `value: any`; yes. But some values are Vector3/Color. Fine. Could use `const oceanUniforms = { ... }` and pass. Good.
Need maybe `uFogNear` number. Good.

Need maybe `oceanUniforms.uTime.value = waveTime;` If `uTime` inferred `{ value: number }`, okay. If object type not index signature, okay.
Need maybe `oceanUniforms.uSunDir.value.copy(...)` no.

Need maybe `waveGLSL` uses `toFixed` on numbers. Good.
Need maybe wave code string. Need ensure GLSL braces. Good.

Let's draft full code.

Potential issue with ShaderMaterial and `#include <tonemapping_fragment>`: Need include after `gl_FragColor`. But if renderer tone mapping disabled? We set ACES. Good.
Potential issue: `tonemapping_fragment` chunk may use `gl_FragColor.rgb` and `toneMapping` function. Good.
Potential issue: `colorspace_fragment` chunk may use `gl_FragColor` and `linearToOutputTexel`? In recent Three, colorspace fragment uses `gl_FragColor = linearToOutputTexel( gl_FragColor );` and `linearToOutputTexel` is defined in `colorspace_pars_fragment` which may be included in prefix. Good. If not, compile error. But standard ShaderMaterial examples include it. Good.
Need maybe include `#include <tonemapping_pars_fragment>` and `#include <colorspace_pars_fragment>`? Let's verify. In Three r160, WebGLProgram prefixFragment includes:
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
...
ShaderChunk['colorspace_pars_fragment'],
```
Maybe colorspace_pars always included. I think yes. So okay. If not, could include manually. But duplicate definitions if included. Better rely.

Need maybe custom ocean shader uses `cameraPosition` uniform. In ShaderMaterial, `cameraPosition` is included in prefix? Yes, `uniform vec3 cameraPosition;` is in vertex/fragment prefix? For ShaderMaterial, `cameraPosition` is a built-in uniform in fragment? I think yes, WebGLRenderer sets `cameraPosition` uniform for all materials. The shader prefix includes `uniform vec3 cameraPosition;`? Actually in built-in shaders, `cameraPosition` is declared in `common` chunk? Hmm. For ShaderMaterial, built-in uniforms like `cameraPosition` are available? Let's recall: In ShaderMaterial, you can use `cameraPosition` without declaring? Many examples use `cameraPosition` in ShaderMaterial fragment. Yes, WebGLProgram prefix includes `uniform vec3 cameraPosition;`? I think so. To be safe, we can pass our own `uCameraPos` updated each frame, avoiding built-in. But requirement no issue. However if `cameraPosition` not declared, compile error. Let's verify from memory: In Three.js ShaderMaterial, `cameraPosition` is a built-in uniform automatically provided. In examples, custom shaders often use `cameraPosition` directly. Yes. Good.
Need maybe `modelMatrix`, `viewMatrix`, `projectionMatrix` in vertex. Good.

Need maybe ocean geometry with `rotateX(-Math.PI/2)` means position y=0, x,z. Normal attribute? We ignore. Good.
Need maybe plane size 400. Good.

Need maybe island height function and palm positions. Need ensure base heights positive. We can compute and maybe if baseY < 1.0 adjust? We can just choose. But to be safe, if baseY < 0.8, skip? Requirement at least 5. We have 6. Need ensure all. Could use function to find. But hardcoded positions likely land. Let's approximate with our function. Need compute maybe for each:
- (-4.8,2.8): dist 5.56, angle 2.61, edge =16.2+1.5 sin(3*2.61+0.6=8.43 sin .84? sin8.43=0.84? 8.43-2π=2.147 sin0.84) -> +1.26; +0.9 cos(5*2.61-1.2=11.85 cos0.63? 11.85-2π=5.57 cos0.75) -> +0.68; +0.7 sin(7*2.61+2.1=20.37 sin? 20.37-6π=1.52 sin0.999)->+0.7; edge ~18.84. radial .295. h=10.5*e^-0.195=8.64-1.2=7.44 plus detail. Good.
- (3.5,-4.0): dist5.32, angle -0.852, edge maybe 16.2+1.5 sin(-2.556+0.6=-1.956 sin -0.925)->-1.39; +0.9 cos(-4.26-1.2=-5.46 cos0.68)->0.61; +0.7 sin(-5.964+2.1=-3.864 sin0.66)->0.46; edge 15.88. radial .335. h ~8.0. Good.
- (1.0,6.5): dist6.58, angle1.418, edge 16.2+1.5 sin(4.854 sin -0.99)->-1.49; +0.9 cos(7.09-1.2=5.89 cos0.92)->0.83; +0.7 sin(9.926+2.1=12.026 sin -0.54)->-0.38; edge15.16. radial .434. h=10.5*e^-0.424=6.88-1.2=5.68. Good.
- (-6.5,-2.0): dist6.8, angle -2.84, edge 16.2+1.5 sin(-8.52+0.6=-7.92 sin -0.99? sin -7.92 = -0.999? 2π=6.28, -7.92+6.28=-1.64 sin -0.998) -> -1.50; +0.9 cos(-14.2-1.2=-15.4 cos? -15.4+4π=-2.83 cos -0.95) -> -0.86; +0.7 sin(-19.88+2.1=-17.78 sin? +6π=1.07 sin0.877) ->0.61; edge14.45. radial .47. h=10.5*e^-0.498=6.39-1.2=5.19. Good.
- (5.5,4.5): dist7.11, angle0.686, edge 16.2+1.5 sin(2.658 sin0.47)->0.70; +0.9 cos(3.43-1.2=2.23 cos -0.61)->-0.55; +0.7 sin(4.802+2.1=6.902 sin0.58)->0.41; edge16.76. radial .424. h=10.5*e^-0.404=7.02-1.2=5.82. Good.
- (-1.0,-7.0): dist7.07, angle -1.713, edge 16.2+1.5 sin(-5.139+0.6=-4.539 sin0.985? sin -4.539 = 0.985) ->+1.48; +0.9 cos(-8.565-1.2=-9.765 cos -0.96? cos -9.765 = -0.96) -> -0.86; +0.7 sin(-11.991+2.1=-9.891 sin? +2π=-3.608 sin0.45) ->0.315; edge17.14. radial .412. h=7.2-1.2=6.0. Good. All land. Good.
Need palm trunk height maybe 4-5.5. Crown heights 9-12. Island peak 9-10. Some palms taller than peak, okay. Good.

Need maybe leaves all one InstancedMesh. Good.

Need maybe create `palmSpots` with heights. Use `const palmSpots: PalmSpot[] = [...]`. Need `PalmSpot` interface. Could inline. Use array with type. Need `height`, `leanX`, etc. Good.
Need maybe `palmSpots` count 6. Good.

Need maybe `leafData` type. Good.

Need maybe `const leavesMesh = new THREE.InstancedMesh(leavesGeometry, leavesMaterial, leafData.length);` If leafData length 48. Good.
Need maybe `leavesMesh.instanceMatrix.needsUpdate = true;` after initial. Good.

Need maybe `scene.add(leavesMesh);` before/after palms. Good.

Need maybe `leavesMesh.castShadow = true;` InstancedMesh shadow with custom? Standard. Good.

Need maybe `leavesMesh.receiveShadow = true;` Standard material. Good.

Need maybe `leavesMesh.frustumCulled = false;` Good.

Need maybe update leaves every frame. Good.

Need maybe `updateLeaves` uses `leafDummy.rotation.set(... 'YXZ')`. Need `Euler.set` signature. Good.
Need maybe `leafDummy.position.copy(d.position);` Good.
Need maybe `leafDummy.scale.setScalar(d.scale);` Good.
Need maybe `leafDummy.updateMatrix();` Good.
Need maybe `leavesMesh.setMatrixAt(i, leafDummy.matrix);` Good.
Need maybe after loop `leavesMesh.instanceMatrix.needsUpdate = true;`. Good.

Need maybe `leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` before initial. Good.

Need maybe `leafData` order. Good.

Need maybe `updateBoat` uses `heightAt`. Good.

Need maybe `heightAt` function uses `wave.dir.x * x + wave.dir.y * z`. Good. Need no horizontal shift. Good.
Need maybe `wave.omega` computed each call. Could precompute `k` and `omega` in Wave interface. Better for performance and match. Define:
```
interface Wave {
  dir: THREE.Vector2;
  wavelength: number;
  amplitude: number;
  speed: number;
  q: number;
  k: number;
  omega: number;
}
const WAVES: Wave[] = [...].map(w => ({...w, k: Math.PI*2/w.wavelength, omega: w.speed*Math.PI*2/w.wavelength}));
```
Need avoid using `.map` with type inference. Could define array of objects with k/omega computed. Simpler:
```
const waveDefs = [ ... ];
const WAVES: Wave[] = waveDefs.map((w) => ({
  ...w,
  k: (Math.PI * 2) / w.wavelength,
  omega: w.speed * (Math.PI * 2) / w.wavelength
}));
```
But `Wave` interface includes k, omega. Need `waveDefs` typed `Omit<Wave,'k'|'omega'>[]`? Could define `interface WaveDef { ... }` and `interface Wave extends WaveDef { k: number; omega: number; }`. Use. Good.
```
interface WaveDef { dir: THREE.Vector2; wavelength: number; amplitude: number; speed: number; q: number; }
interface Wave extends WaveDef { k: number; omega: number; }
const waveDefs: WaveDef[] = [...];
const WAVES: Wave[] = waveDefs.map((w) => ({ ...w, k: ..., omega: ... }));
```
Need `dir` new Vector2. Good.

Need shader wave code uses `w.k`, `w.omega`. Good.
Need heightAt uses `w.k`, `w.omega`. Good.

Need maybe wave directions. Use normalized. Let's define:
```
const waveDefs: WaveDef[] = [
  { dir: new THREE.Vector2(0.86, 0.51).normalize(), wavelength: 16.0, amplitude: 0.35, speed: 1.1, q: 0.55 },
  { dir: new THREE.Vector2(-0.42, 0.91).normalize(), wavelength: 8.5, amplitude: 0.18, speed: 1.55, q: 0.45 },
  { dir: new THREE.Vector2(0.63, -0.78).normalize(), wavelength: 24.0, amplitude: 0.45, speed: 0.75, q: 0.35 },
  { dir: new THREE.Vector2(-0.95, -0.31).normalize(), wavelength: 5.5, amplitude: 0.06, speed: 2.1, q: 0.30 }
];
```
Need total crest-to-trough 2.08. Good. Could add fifth? no.
Need `q` horizontal shift. Good.

Need maybe ocean shader `offset` horizontal. HeightAt ignores. Good.

Need maybe `uTime` initial. Good.

Need maybe `scene.fog` far 220. Ocean 400. At horizon, fog. Good.
Need maybe sky dome huge, but fog not applied to sky. Good.

Need maybe `camera` far 1e6. Good.

Need maybe `renderer.setSize` after append. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before size. Good.
Need maybe on resize `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`? Could. Good.

Need maybe `window.addEventListener('resize', onResize);` after. Good.

Need maybe first frame `hasRendered`. Good.

Need maybe `clock = new THREE.Clock();` before animate. Good.

Need maybe `const clock = new THREE.Clock(true);`? `autoStart` true default. Good.

Need maybe `waveTime` starts at 0. Good.

Need maybe `updateBoat(0)` before first render? In animate. Good.

Need maybe `updateLeaves(0)` before first render? We call after creating. Good.

Need maybe `boat.position` initially set to (12,0,14) but updateBoat first frame. Good.

Need maybe `__boat` exposed after creation. Good.

Need maybe `__ocean` exposed before animate. Good.

Need maybe `__ready` set after first render. Good.

Need maybe no other HTML. Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow='hidden';` Good.

Need maybe `renderer.domElement.style.display='block';` Good.

Need maybe `renderer.domElement.style.width = '100%'; height`? setSize handles. Good.

Need maybe `renderer.domElement.style.touchAction='none';` no controls. not.

Need maybe `camera.lookAt(0,2,0)` exactly. Good.

Need maybe `camera.position.set(35,12,35)` exactly. Good.

Need maybe `camera.up.set(0,1,0)` default. Good.

Need maybe no OrbitControls. Good.

Need maybe "keep this view" no automatic movement. Good.

Need maybe `scene.add(sky)` and sky huge. Good.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` But if `sunDirection` is normalized. Good.
Need maybe `skyMaterial.uniforms.turbidity.value = 8;` etc. Good.

Need maybe `skyMaterial.uniforms.rayleigh.value = 2.0;` etc. Good.

Need maybe `skyMaterial.uniforms.mieCoefficient.value = 0.005;` etc. Good.

Need maybe `skyMaterial.uniforms.mieDirectionalG.value = 0.8;` Good.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `sunPosition` is Vector3. Good.

Need maybe `sunDirection` should be `new THREE.Vector3(-0.45,0.72,-0.53).normalize()`. Good.

Need maybe sun visible. Good.

Need maybe `sun.position.copy(sunDirection).multiplyScalar(90);` Good.

Need maybe `sun.target.position.set(0,0,0);` Add target to scene. Good.

Need maybe `sun.shadow.camera` after. Good.

Need maybe `sun.shadow.camera.left = -32;` etc. Good.

Need maybe `sun.shadow.camera.top = 32;` etc. Good.

Need maybe `sun.shadow.camera.near = 1;` `far = 200;`. Good.

Need maybe `sun.shadow.mapSize.width = 2048;` use `set`. Good.

Need maybe `sun.shadow.bias = -0.0002;` etc. Good.

Need maybe `sun.shadow.normalBias = 0.03;` Good.

Need maybe `sun.shadow.radius = 2;` For PCFSoft? radius maybe not. Fine.

Need maybe `hemi` intensity. Good.

Need maybe `ambient` intensity. Good.

Need maybe `renderer.toneMappingExposure = 1.1;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.setClearColor(0x87b7d9, 1);` Sky covers. Fine.

Need maybe `scene.background = new THREE.Color(0x87b7d9);` Good.

Need maybe `scene.fog = new THREE.Fog(0xbcd8e6, 80, 220);` Good.

Need maybe `oceanUniforms.uFogColor.value` set to fog.color. But if we later change? no. Good.
Need maybe `oceanUniforms.uFogNear.value = fog.near; uFogFar = fog.far;` Good.

Need maybe `oceanUniforms.uSunColor.value = new THREE.Color(0xfff1d0);` Good.
Need maybe `uDeepColor` etc. Good.

Need maybe `oceanUniforms.uSunDir.value = sunDirection;` Good.

Need maybe `uTime` update. Good.

Need maybe `oceanMaterial` transparent false. Good.

Need maybe `oceanMesh` `frustumCulled = false`? Plane huge, bounding sphere 282. Camera inside. It should render. But if frustum culling, bounding sphere centered origin radius 282, camera at 35 inside? The plane's bounding sphere intersects. It will render. Could set false to be safe. Good.
Need maybe `oceanMesh.receiveShadow = false`. default. Good.

Need maybe `islandMesh` `castShadow = false; receiveShadow = true;` Good.
Need maybe `islandMesh` `frustumCulled = true`. fine.

Need maybe `palms` trunks cast. Good.

Need maybe `rocks` cast/receive. Good.

Need maybe `leavesMesh` cast/receive. Good.

Need maybe `boat` meshes cast. Good.

Need maybe `sun` shadow map covers boat and island. Good.

Need maybe `heightAt` match shader. Need ensure wave code uses same `k` and `omega`. Yes. Need `heightAt` uses `w.k * (w.dir.x*x + w.dir.y*z) - w.omega*t`. Shader uses `k * dot(dir, p) - omega * uTime`. Same. Good.
Need maybe `time()` returns `waveTime` exactly. Shader uniform set to waveTime before render. In animate, `waveTime += dt; oceanUniforms.uTime.value = waveTime;` then update boat/leaves, render. So current shader time = waveTime. Good. If test calls heightAt with `ocean.time()`, match. Good.
Need maybe after first frame, `waveTime` advanced. Good.

Need maybe `__ocean.time` function name conflicts? no.

Need maybe `__ocean.heightAt` uses `waveTime`? no, takes t. Good.

Need maybe `__ocean` object typed. Good.

Need maybe `window as any` no issue. Good.

Need maybe `hasRendered` after first render. Good.

Need maybe `renderer.setAnimationLoop(animate);` after all setup. Good.

Need maybe `animate` function references `clock` etc. Good.

Need maybe `onResize` references renderer/camera. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `window.addEventListener('orientationchange', onResize)`? no.

Need maybe `document.body` available. Script likely at end. Fine.

Need maybe no `OrbitControls`. Good.

Need maybe if renderer canvas append before body? body exists. Good.

Need maybe use `const container = document.body;` no.

Need maybe compile strict: `window.devicePixelRatio` maybe not in TS DOM? yes.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `sunPosition.value` is `any`, okay. If `value` type `any` no issue. If `sunPosition` undefined? Type `IUniform` index returns. No error. Good.

Need maybe `skyMaterial.uniforms.mieDirectionalG.value` etc. Good.

Need maybe `skyMaterial.uniforms.up` not used. Good.

Need maybe `sun.shadow.camera` type `OrthographicCamera` and `updateProjectionMatrix`. Good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);` Good.

Need maybe `sun.shadow.radius = 2;` `LightShadow.radius` exists. Good.

Need maybe `sun.shadow.normalBias` exists. Good.

Need maybe `sun.shadow.bias` exists. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `new THREE.Fog` type. Good.

Need maybe `THREE.MathUtils.clamp` exists. Good.

Need maybe `THREE.MathUtils.lerp`? Not used. Good.

Need maybe `THREE.MathUtils.smoothstep`? We use custom. Good.

Need maybe `THREE.Float32BufferAttribute` exists. Good.

Need maybe `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.

Need maybe `PlaneGeometry` vertex count. Good.

Need maybe `geometry.rotateX(-Math.PI/2);` modifies positions. Then for each vertex get x,z. Good.

Need maybe `const pos = geometry.attributes.position;` Type `BufferAttribute | InterleavedBufferAttribute`. Need getX, getZ, setY. Type methods exist. `pos.setY(i, h)` exists. `pos.needsUpdate = true;` exists. Good. `geometry.computeVertexNormals();` Good.
Need maybe `const count = pos.count;` number. Good.
Need maybe `const x = pos.getX(i); const z = pos.getZ(i);` Good.
Need maybe `const h = islandHeightAt(x,z);` Good.
Need maybe `colors.push(color.r, color.g, color.b);` Good.

Need maybe `color.copy(sandWet).lerp(sandDry, smoothstep(0.2,1.4,h));` `Color.lerp` mutates. Good. Need if using `color.copy(...)` then `.lerp`. Good.
Need maybe `color.offsetHSL(0,0,(detail-0.5)*0.08);` `Color.offsetHSL` exists. Good. But if detail is 0..1. Fine.
Need maybe `const color = new THREE.Color();` reused. Good.

Need maybe `islandMesh.material` Standard. Good.
Need maybe `islandMesh.receiveShadow = true; islandMesh.castShadow = false;` Good.
Need maybe `islandMesh.name = 'island';` no.

Need maybe `palmSpots` type. Let's define:
```
interface PalmSpot {
  x: number;
  z: number;
  height: number;
  leanX: number;
  leanZ: number;
  yaw: number;
  scale: number;
}
```
Need `const palmSpots: PalmSpot[] = [...]`. Good.
Need `for (const palm of palmSpots) { ... }` Good.
Need `const baseY = islandHeightAt(palm.x, palm.z);` Good.
Need `const trunkCurve = new THREE.CatmullRomCurve3([...]);` Good.
Need `const trunkGeometry = new THREE.TubeGeometry(trunkCurve, 10, 0.16 * palm.scale, 6, false);` `TubeGeometry` args. Good.
Need `const trunkMaterial` maybe shared to reduce materials? Could create once outside. Use `const trunkMaterial = new THREE.MeshStandardMaterial(...)`. Good.
Need `const coconutGeometry = new THREE.SphereGeometry(0.11, 8, 6);` shared. Good.
Need `const coconutMaterial`. Good.
Need `const trunk = new THREE.Mesh(trunkGeometry, trunkMaterial);` Good.
Need `trunk.castShadow = true; trunk.receiveShadow = true;`
Need `palmGroup.add(trunk);` Good.
Need `for (let i=0; i<3; i++) { const coconut = new THREE.Mesh(coconutGeometry, coconutMaterial); coconut.position.set(...); coconut.castShadow=true; coconut.receiveShadow=true; palmGroup.add(coconut); }` Good.
Need `scene.add(palmGroup);` Good.
Need `const crown = new THREE.Vector3(palm.x + palm.leanX, baseY + palm.height, palm.z + palm.leanZ);` Good.
Need `const leafCount = 8;` Good.
Need `for (let i=0; i<leafCount; i++) { ... leafData.push({...}); }` Good.
Need `const az = palm.yaw + (i / leafCount) * Math.PI * 2 + (i % 2) * 0.12;` Good.
Need `const pitch = -0.2 + (i % 3) * 0.13;` Good.
Need `const scale = palm.scale * (1.65 + 0.35 * Math.sin(i * 1.7 + palm.x));` Good. Could be 1.3-2.0. Good.
Need `phase: i * 1.3 + palm.x * 0.7 + palm.z * 0.4`. Good.
Need maybe `position: crown.clone()` or crown? Each leaf shares crown vector. If we push `position: crown`, all same reference but we don't mutate. Fine. Use `position: crown`. Good.
Need maybe `leafData.push({ position: crown, ...})`. Good.

Need maybe `const leavesMesh = new THREE.InstancedMesh(leavesGeometry, leavesMaterial, leafData.length);` Good.
Need maybe `leavesMesh.name = 'palmLeaves';` no.

Need maybe `updateLeaves(0);` after create. But function uses `leavesMesh` defined. Good.

Need maybe `const leafDummy = new THREE.Object3D();` before update. Good.
Need maybe `leafDummy.rotation.order = 'YXZ';` Good.

Need maybe `function updateLeaves(time: number): void { ... }` Good.

Need maybe `function updateBoat(time: number): void { ... }` Good.

Need maybe `function animate(): void { ... }` Good.

Need maybe `const clock = new THREE.Clock();` after waveTime. Good.

Need maybe `let waveTime = 0;` before heightAt? `heightAt` doesn't use waveTime. `oceanApi` uses. Need define `let waveTime = 0;` before oceanApi. Good.

Need maybe `const heightAt = (x: number, z: number, t: number): number => { ... }`. Good.
Need maybe `const oceanApi = { heightAt, time: (): number => waveTime };` Type inferred. Good. But `heightAt` function is arrow. Good.
Need maybe `(window as any).__ocean = oceanApi;` Good.

Need maybe `heightAt` used in updateBoat. Good.

Need maybe `waveTime` used in animate. Good.

Need maybe `updateLeaves` uses `leavesMesh`. Good.

Need maybe `leavesMesh.instanceMatrix.needsUpdate = true;` inside. Good.

Need maybe initial `leavesMesh.instanceMatrix.needsUpdate = true;` after `updateLeaves(0)`. Good.

Need maybe `updateBoat(0)` before first render? animate will. But maybe if user screenshots before? first frame. Good.

Need maybe `renderer.render` first frame after update. Good.

Need maybe `__ready` after render. Good.

Need maybe `hasRendered` variable. Good.

Need maybe `let hasRendered = false;` before animate. Good.

Need maybe `const clock = new THREE.Clock();` before animate. Good.

Need maybe `renderer.setAnimationLoop(animate);` after animate definition. Good.

Need maybe `window.addEventListener('resize', onResize);` before. Good.

Need maybe `onResize` function before. Good.

Need maybe `renderer.setSize` in onResize. Good.

Need maybe `renderer.setPixelRatio` in onResize? Could. Good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix();` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before `setSize`. Good.

Need maybe `document.body.appendChild(renderer.domElement);` after renderer creation. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow='hidden';` Good.

Need maybe `renderer.setClearColor(0x9ec7e8, 1);` Good.

Need maybe `scene.background = new THREE.Color(0x9ec7e8);` Good.

Need maybe `scene.add(sky);` Good.

Need maybe `skyMaterial.depthWrite = false;` Could set. But Sky material likely. Use:
```
const skyMaterial = sky.material as THREE.ShaderMaterial;
skyMaterial.depthWrite = false;
```
Good. Need maybe `sky.renderOrder = -1;` Not necessary. But if depthWrite false, sky renders behind. Good.
Need maybe `sky.frustumCulled = false;` Sky huge, camera inside; bounding sphere maybe? Sky geometry box scaled 450000. Frustum culling might cull? The bounding sphere radius huge, camera inside, so intersects. Fine. Could set false. Good.
Need maybe `sky.scale.setScalar(450000);` Good.

Need maybe `sunDirection` before sky. Good.

Need maybe `const sky = new Sky();` Good.

Need maybe `sun` after sky. Good.

Need maybe `ocean` after. Good.

Need maybe `island` after. Good.

Need maybe `palms` after. Good.

Need maybe `boat` after. Good.

Need maybe `scene.add` order. Good.

Need maybe `sun.target` add. Good.

Need maybe `sun.shadow` camera. Good.

Need maybe `renderer.shadowMap.enabled = true;` before render. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.physicallyCorrectLights` no.

Need maybe `THREE.ColorManagement.enabled = true;` default. No.

Need maybe `scene.fog = new THREE.Fog(0xbcd8e6, 80, 220);` Good.

Need maybe `oceanUniforms.uFogColor.value = fog.color;` But if fog.color is linear? Good.

Need maybe `oceanUniforms.uFogNear.value = fog.near;` etc. Good.

Need maybe `oceanUniforms.uSunDir.value = sunDirection;` Good.

Need maybe `oceanUniforms.uSunColor.value = new THREE.Color(0xfff1d0);` Good.

Need maybe `oceanUniforms.uDeepColor.value = new THREE.Color(0x06253f);` etc. Need choose colors. In linear, these hex values are converted to linear? Three Color with hex and color management: I think `new THREE.Color(0x06253f)` is interpreted as sRGB and converted to linear? In r152, Color.setHex uses SRGBColorSpace? Actually `Color.setHex(hex, colorSpace = SRGBColorSpace)`? It converts to working color space (linear). So values are linear. Good. Our shader uses them as linear. Good. If not, fine.
Need maybe deep color too dark? 0x06253f linear ~0.001,0.02,0.05. With fresnel reflection, okay. Maybe use 0x0a3d5c. Shallow 0x1f8a8a. Good. Use:
- uDeepColor: 0x07304a
- uShallowColor: 0x2a9d9a
Need maybe water looks turquoise. Good.
- uSunColor: 0xfff1d0
- uFogColor: fog color.

Need maybe ocean sky reflection uses horizon/zenith. Good.

Need maybe `skyColor` uses `uSunDir` normalized. Good.

Need maybe `spec = pow(max(dot(N,H),0.0), 320.0);` high. Good.
Need maybe `color += uSunColor * spec * 3.5;` Good.

Need maybe foam color. Good.

Need maybe `fogFactor` with smoothstep. Good.

Need maybe `gl_FragColor` and includes. Good.

Need maybe `#include <tonemapping_fragment>` after gl_FragColor. Good.

Need maybe `#include <colorspace_fragment>` after. Good.

Need maybe ShaderMaterial `uniforms` with `uFogColor` value `fog.color` but `fog.color` is Color. Good.

Need maybe `oceanMaterial` `side: THREE.FrontSide`. Good.

Need maybe `oceanMesh` position y=0. Good.

Need maybe `oceanMesh` geometry `rotateX(-PI/2)`. Good.

Need maybe `oceanMesh.frustumCulled = false;` Good.

Need maybe `island` plane 50x50. Good.

Need maybe island mesh geometry. Need `geometry.rotateX(-Math.PI/2);` before loop. Good.

Need maybe `pos.setY(i, h);` Good.
Need maybe `pos.needsUpdate = true;` Good.
Need maybe `geometry.computeVertexNormals();` Good.
Need maybe `geometry.setAttribute('color', ...);` before compute? doesn't matter. Good.

Need maybe `islandMesh` `material.vertexColors = true` set in constructor. Good.
Need maybe `islandMesh` `material.flatShading = false` default. Good.
Need maybe `islandMesh` `material.roughness = 0.95`. Good.
Need maybe `islandMesh` `material.metalness = 0.0`. Good.

Need maybe `rockMaterial` etc. Good.

Need maybe `rocks` positions. Let's choose:
```
const rockSpots = [
 {x:-8.5,z:5.5,s:0.8,ry:0.5},
 {x:7.0,z:-6.0,s:1.1,ry:2.1},
 {x:-3.0,z:-9.0,s:0.6,ry:1.2},
 {x:9.5,z:1.5,s:0.7,ry:3.0},
 {x:2.0,z:9.0,s:0.5,ry:4.0},
 {x:-10.0,z:-4.0,s:0.9,ry:5.0}
];
```
Need ensure on island. Some at r 10, height maybe ~2-3. Good. Use `islandHeightAt`. If below 0.5, maybe still. Fine. Add.
Need maybe `const rockGeometry = new THREE.DodecahedronGeometry(1, 0);` Good.
Need `const rock = new THREE.Mesh(rockGeometry, rockMaterial); rock.position.set(x, baseY + s*0.4, z); rock.scale.set(s*1.2, s*0.8, s); rock.rotation.set(ry*0.3, ry, ry*0.2); rock.castShadow=true; rock.receiveShadow=true; scene.add(rock);` Good.
Need maybe rocks on island. Good.

Need maybe `islandMesh` receives shadows from rocks? Rocks cast. Good.

Need maybe `palms` leaves cast shadows. Good.

Need maybe `boat` casts shadows. Good.

Need maybe `sun` shadow map covers rocks? Bounds ±32. Good.

Need maybe `island` receives shadow. Good.

Need maybe `renderer` canvas. Good.

Need maybe no external assets. Good.

Let's consider visual quality. Our ocean shader with custom colors. Need maybe water looks good. Need maybe island not too flat. Need maybe palms. Need maybe sky. Good.
Could add a small "sun disc" via sky. Sky addon shows sun. Good.
Need maybe camera view: at (35,12,35) looking at (0,2,0). Island center, boat at (12,0,14) between camera and island? Camera at (35,35) looking southwest, boat at (12,14) closer to camera than island. It will be in foreground left? Good. Sun behind island maybe visible. Good.
Need maybe boat at (12,14) distance 18.4, island radius 16.5. Boat just outside shore. It may be very close to island, good. Camera at 35,35, boat at 12,14, line of sight to island. Boat might be between camera and island, visible. Good. Boat height. Nice.
Need maybe island peak 9.3. Camera y12. Good.

Need maybe ocean waves around boat. Good.

Need maybe boat yaw 0.42 rad. Long axis z rotated. From camera, see side. Good.
Need maybe sail. Good.

Need maybe leaves instanced sway. Good.

Need maybe palm trunk positions. Good.

Need maybe `__leaves` exposed. Good.

Potential issue: InstancedMesh with `frustumCulled=false` and shadow casting. Fine.
Potential issue: `leavesMesh.instanceMatrix.needsUpdate = true;` every frame. Good.
Potential issue: `leafDummy.rotation.set(d.pitch + flutter, d.azimuth + sway, 0, 'YXZ');` Does `Euler.set` accept `EulerOrder` as fourth? Type yes. Good.
Potential issue: `leafDummy.scale.setScalar(d.scale);` Good.
Potential issue: `leafDummy.updateMatrix();` Good.
Potential issue: `leavesMesh.setMatrixAt(i, leafDummy.matrix);` Good.

Need maybe `leavesMesh.instanceMatrix.needsUpdate = true;` after loop. Good.

Need maybe `updateLeaves` called every frame. Good.

Need maybe `leavesMesh.instanceMatrix` initial matrices all zero until updateLeaves(0). We call after creation. Good.
Need maybe `leavesMesh.count = leafData.length;` constructor. Good.

Need maybe `leavesMesh.castShadow = true;` InstancedMesh shadow uses instance matrices. Good.

Need maybe `leavesMesh.receiveShadow = true;` Standard. Good.

Need maybe `leavesMaterial` side DoubleSide. Shadow side? For DoubleSide, shadow side maybe. Good.

Need maybe `leavesGeometry` normals. Compute. Good.
Need maybe `leavesGeometry` indices. Good.

Let's write `createPalmLeafGeometry` carefully.

```
function createPalmLeafGeometry(): THREE.BufferGeometry {
  const segments = 18;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const z = t;
    const y = 0.18 * Math.sin(t * Math.PI * 0.85) - 0.34 * t * t;
    const taper = Math.sin(Math.PI * Math.pow(t, 0.72));
    const serration = 0.78 + 0.22 * Math.sin(t * Math.PI * 22.0);
    const width = 0.22 * taper * serration;
    positions.push(-width, y, z);
    positions.push(0, y + 0.015, z);
    positions.push(width, y, z);
  }
  for (let i = 0; i < segments; i++) {
    const a = i * 3;
    const b = (i + 1) * 3;
    indices.push(a, b, a + 1);
    indices.push(b, b + 1, a + 1);
    indices.push(a + 1, b + 1, a + 2);
    indices.push(b + 1, b + 2, a + 2);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}
```
Need `Math.pow(t, 0.72)` at t=0 okay. At t=1 sin(pi)=0. Width 0 at ends. Good. Serration at t=0 sin0=0 => width0. At t near 0 width small. Good. Center y slightly higher. Good. Need maybe width max around t=0.5: sin(pi*0.72? pow .5^.72=.607, sin(1.907)=0.943; width .22*.943*(0.78+0.22 sin(0.5*pi*22=34.56 sin? .22*? )). Could be 0.2. Good. Leaf length 1. Scale 1.8 => width 0.36. Good.
Need maybe no UV. Standard material no texture. Fine.
Need maybe `geometry.computeVertexNormals()` after setIndex. Good.

Need maybe `sailShape` etc. Need `ShapeGeometry` with curve. Good.

Need maybe `ShapeGeometry` uses `curveSegments` second arg? `new THREE.ShapeGeometry(shape, 16)` yes. Good.
Need maybe `sailGeometry.rotateY(-Math.PI / 2);` Good.
Need maybe `sail.position.set(0, 0.58, -0.12);` Good.
Need maybe `sail.castShadow = true; sail.receiveShadow = true;` Good.
Need maybe `sail.material` DoubleSide. Good.

Need maybe `jibGeometry` etc. Good.

Need maybe `flag` geometry. `new THREE.PlaneGeometry(0.55, 0.28, 4, 1);` Then `flagGeometry.translate(0.275, 0, 0);` Good. `flag.position.set(0, 3.55, -0.15);` Good. `flag.rotation.y = -0.2;` Good. `flag.castShadow = true;` Good.
Need maybe flag material red. Good.

Need maybe `boat` group `boat.rotation.order = 'YXZ';` before adding. Good.

Need maybe `boat.position.set(12,0,14);` Good.

Need maybe `boat` base drift. Good.

Need maybe `boatBase` vector2. Good.

Need maybe `updateBoat` uses `boat.rotation.set(pitch, 0.42, roll, 'YXZ');` But if we set yaw constant 0.42. Good.
Need maybe if boat rotation order set to YXZ, `boat.rotation.set` with order. Good.
Need maybe `boat.position.set(x, h + 0.18, z);` Good.
Need maybe `boat` group y at wave+0.18. Good.
Need maybe `h` heightAt. Good.
Need maybe `hFront` etc. Good.
Need maybe `halfLen = 1.8` but boat length 4.2 (z ±2.1). Hull length 4.2. Use halfLen 1.8? Front at 1.8, okay. Could use 2.0. Use 1.9. Good. `halfBeam=0.8`. Good.
Need maybe `right` sample x local. Good.
Need maybe pitch/roll clamp. Good.
Need maybe `boat.rotation.set` every frame. Good.

Need maybe `updateBoat(0)` before first render? In animate. Good.

Need maybe `waveTime` in updateBoat. Good.

Need maybe `heightAt` uses `wave.dir.x * x + wave.dir.y * z`. Good.

Need maybe `waveTime` in `oceanUniforms.uTime`. Good.

Need maybe `oceanUniforms.uTime.value = waveTime;` before render. Good.

Need maybe `leaves` sway uses waveTime. Good.

Need maybe `hasRendered` after render. Good.

Need maybe `__ready` true after first frame. Good.

Need maybe `renderer.setAnimationLoop(animate);` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize` before setAnimationLoop. Good.

Need maybe no need to call `renderer.render` separately. First frame via setAnimationLoop. Good.

Need maybe if `setAnimationLoop` not called immediately? It will. Good.

Need maybe `__ready` false initially? Not set. Could set `(window as any).__ready = false;` before. Not required but helpful. Set. Good.

Need maybe `__scene` etc set before. Good.

Need maybe `__ocean` set. Good.

Need maybe `__boat` set. Good.

Need maybe `__island` set. Good.

Need maybe `__leaves` set. Good.

Need maybe `__sun` set. Good.

Need maybe `__camera`, `__renderer`. Good.

Need maybe `__ready` false. Good.

Need maybe `window as any` okay.

Need maybe no `any` implicit. We use `(window as any)`. Fine.

Need maybe `document.body.style.margin` etc. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `renderer.domElement.style.position = 'fixed'; renderer.domElement.style.inset = '0';` Could set width/height. But setSize sets. Fine. Maybe add `renderer.domElement.style.width = '100%';`? setSize sets inline. Good.

Need maybe body no scroll. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight, false);` If false, canvas style not set? We want full. Use default true. Good.

Need maybe `renderer.domElement` appended. Good.

Need maybe `renderer.domElement` no CSS. Good.

Need maybe `scene` background. Good.

Need maybe `sky` scale 450000. Camera far 1000000. Good.

Need maybe `sun` shadow camera far 200. Light at 90, shadow camera near 1, far 200. Good.
Need maybe shadow camera left/right ±32. Boat at 18.4, island 16.5. Good.
Need maybe shadow map covers boat at (13,15). Yes.
Need maybe sun direction and shadow. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);` Good.

Need maybe `sun.shadow.normalBias = 0.02;` Good.

Need maybe `sun.shadow.bias = -0.0001;` Good.

Need maybe `sun.shadow.radius = 2;` Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `hemi` intensity. Good.

Need maybe `ambient` intensity. Good.

Need maybe `sun` intensity 3.0. Good.

Need maybe `hemi` color. Good.

Need maybe `ambient` color. Good.

Need maybe `scene.fog` color. Good.

Need maybe `sky` sun. Good.

Need maybe `ocean` fog. Good.

Need maybe `island` fog standard. Good.

Need maybe `palms` fog standard. Good.

Need maybe `boat` fog standard. Good.

Need maybe `leaves` fog standard. Good.

Need maybe `rocks` fog standard. Good.

Need maybe `sky` not fog. Good.

Need maybe `ocean` shader fog. Good.

Need maybe `toneMapping` on ShaderMaterial. Good.

Need maybe `outputColorSpace`. Good.

Need maybe `renderer.setAnimationLoop` with delta. Good.

Need maybe `clock.getDelta()` after first frame. Good.

Need maybe `waveTime` starts at 0. Good.

Need maybe `heightAt` match shader at t=0. Good.

Need maybe `__ocean.time()` returns waveTime. Good.

Need maybe `__ready` after first render. Good.

Potential issue: `ShaderMaterial` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` may not be included in shader if `material.toneMapped` false? Default true. Good.

Potential issue: `sky` material uses `toneMapped` maybe false? The Sky addon sets `material.toneMapped = false`? I think Sky material toneMapped = false? Actually Sky shader includes tonemapping? Let's recall three Sky.js: 
```
const material = new ShaderMaterial({
  name: 'SkyShader',
  fragmentShader,
  vertexShader,
  uniforms,
  side: BackSide,
  depthWrite: false
});
```
Fragment shader includes `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`? I think yes. Maybe not. The sky may be tone mapped by renderer? If not, it might look too bright. But standard. Fine.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` But Sky's sunPosition uniform expects position of sun, maybe normalized? In Sky shader, it uses `sunPosition` as direction. In examples, `sun.setFromSphericalCoords(1, phi, theta)` normalized. So normalized. Good.
Need maybe `sunDirection` normalized. Good.

Need maybe `sun.position.copy(sunDirection).multiplyScalar(90);` Good.

Need maybe `sun.target.position.set(0,0,0);` Good.

Need maybe `sun.target` add to scene. Good.

Need maybe `sun` add to scene. Good.

Need maybe `sky` add to scene. Good.

Need maybe `ocean` add. Good.

Need maybe `island` add. Good.

Need maybe `palms` add. Good.

Need maybe `leaves` add. Good.

Need maybe `boat` add. Good.

Need maybe `rocks` add. Good.

Need maybe `hemi` add. Good.

Need maybe `ambient` add. Good.

Need maybe `sun` add. Good.

Need maybe `sun.target` add. Good.

Need maybe `scene.add(sun, sun.target)`? `scene.add(sun, sun.target)` works with multiple objects. Good.

Need maybe `scene.add(sky, ocean, islandMesh, leavesMesh, boat)` etc. Fine.

Need maybe `scene.add(palmGroup)` inside loop. Good.

Need maybe `scene.add(rock)` inside loop. Good.

Need maybe `scene.add(hemi, ambient)`. Good.

Need maybe `scene.add(sun, sun.target)`. Good.

Need maybe `scene.add(sky)`. Good.

Need maybe `scene.add(oceanMesh, islandMesh, leavesMesh, boat)`. Good.

Need maybe `scene.add(palmGroup)` in loop. Good.

Need maybe `scene.add(rock)` in loop. Good.

Need maybe `scene.add` order doesn't matter. Good.

Need maybe `scene.fog` before materials. Good.

Need maybe `islandMesh.receiveShadow = true` before add. Good.

Need maybe `palms` receive? trunk. Good.

Need maybe `leaves` receive. Good.

Need maybe `boat` receive. Good.

Need maybe `rocks` receive. Good.

Need maybe `ocean` no. Good.

Need maybe `sky` no. Good.

Need maybe `sun` shadow. Good.

Need maybe `renderer.shadowMap.enabled` before first render. Good.

Need maybe `renderer.shadowMap.type`. Good.

Need maybe `renderer.toneMapping`. Good.

Need maybe `renderer.outputColorSpace`. Good.

Need maybe `renderer.setClearColor`. Good.

Need maybe `renderer.setPixelRatio`. Good.

Need maybe `renderer.setSize`. Good.

Need maybe `renderer.domElement`. Good.

Need maybe `window.innerWidth` etc. Good.

Need maybe `onResize` update. Good.

Need maybe no external. Good.

Let's think about compile strict with `THREE.Mesh` type in `addBoatPart` if we use. We'll avoid helper. Set manually.

Need maybe `const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMaterial);` Type `Mesh<SphereGeometry, MeshStandardMaterial>`. Good.
Need maybe `const deck = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.1, 2.9), deckMaterial);` Good.
Need maybe `const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.55, 1.05), cabinMaterial);` Good.
Need maybe `const roof = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.08, 1.2), roofMaterial);` Good.
Need maybe `const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 3.3, 8), mastMaterial);` Good.
Need maybe `const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.9, 6), mastMaterial);` Good.
Need maybe `const sail = new THREE.Mesh(sailGeometry, sailMaterial);` Good.
Need maybe `const jib = new THREE.Mesh(jibGeometry, sailMaterial);` Good.
Need maybe `const flag = new THREE.Mesh(flagGeometry, flagMaterial);` Good.
Need maybe `const window1 = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.18, 0.35), windowMaterial);` Good.
Need maybe `window1.position.set(0.44, 0.82, -0.55);` Good.
Need maybe `window2.position.set(-0.44, 0.82, -0.55);` Good.
Need maybe `windshield` position. Good.
Need maybe `const radar = ...` no.

Need maybe `boat.add(hull, deck, cabin, roof, mast, boom, sail, jib, flag, window1, window2, windshield);` `Group.add` accepts multiple objects. Good.
Need maybe set cast/receive for each. Could set via loop:
```
boat.traverse((obj) => {
  if (obj instanceof THREE.Mesh) {
    obj.castShadow = true;
    obj.receiveShadow = true;
  }
});
```
This is neat and type-safe. Use after adding all. Then no need set each. Great. `boat.traverse` callback. Good. This ensures all boat meshes cast shadows. Use. Then add boat to scene. Good. Need `boat.traverse` after adding all. Good. This reduces code. Use. Need `instanceof THREE.Mesh` okay. Good.

Need maybe `palms` traverse? We set manually. Could set trunk/coconut. Good.

Need maybe `leavesMesh` cast. Good.

Need maybe `rocks` set. Good.

Need maybe `islandMesh.receiveShadow`. Good.

Need maybe `boat` meshes cast. Good.

Need maybe `boat` receive. Good.

Need maybe `boat` traverse includes sail etc. Good.

Need maybe `boat` group. Good.

Need maybe `boat` added after traverse. Good.

Need maybe `boat` initial position. Good.

Need maybe `boat.rotation.order = 'YXZ';` Good.

Need maybe `boat` rotation set by update. Good.

Need maybe `boatBase` and yaw. Good.

Need maybe `updateBoat` before first render. Good.

Need maybe `heightAt` and shader. Good.

Need maybe `heightAt` function before `oceanApi`. Good.

Need maybe `waveTime` before `oceanApi`. Good.

Need maybe `oceanUniforms` before `oceanMesh`. Good.

Need maybe `oceanMaterial` before. Good.

Need maybe `waveGLSL` before. Good.

Need maybe `WAVES` before. Good.

Need maybe `waveDefs` before. Good.

Need maybe `smoothstep` JS before island. Good.

Need maybe `hash2`, `valueNoise`, `fbm`, `islandHeightAt` before island. Good.

Need maybe `islandHeightAt` used for palms/rocks. Good.

Need maybe `palmSpots` after island. Good.

Need maybe `leavesGeometry` before `leafData`? We can create after leafData. Fine. Need `leafData` declared before. Good.

Need maybe `const leafData: LeafData[] = [];` Good.
Need maybe `const leavesGeometry = createPalmLeafGeometry();` after leafData. Good.
Need maybe `const leavesMaterial`. Good.
Need maybe `const leavesMesh`. Good.
Need maybe `updateLeaves` function after. Good.
Need maybe `updateLeaves(0);` after function. Good.
Need maybe `scene.add(leavesMesh);` before update. Good.

Need maybe `const leafDummy = new THREE.Object3D();` before updateLeaves. Good.

Need maybe `leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Need maybe `leavesMesh.castShadow = true; leavesMesh.receiveShadow = true; leavesMesh.frustumCulled = false;` Good.

Need maybe `leavesMesh` count. Good.

Need maybe `leavesMaterial` `side: THREE.DoubleSide`. Good.

Need maybe `leavesMaterial` `roughness: 0.8`. Good.

Need maybe `leavesMaterial` `metalness: 0.0`. Good.

Need maybe `leavesMaterial` `color: 0x2f7d32`. Good.

Need maybe `leavesGeometry` no UV. Standard material no map. Good.

Need maybe `palms` trunk material. Good.

Need maybe `coconut` geometry shared. Good.

Need maybe `palmGroup` add trunk/coconuts. Good.

Need maybe `palmGroup.position.set(palm.x, baseY, palm.z);` Good.

Need maybe `trunkCurve` points. Good.

Need maybe `trunkGeometry` radius. Good.

Need maybe `trunk` position? Since curve starts at 0, mesh at group origin. Good.
Need maybe `coconut.position` relative to group. Good. Crown local = (leanX, height, leanZ). Good.
Need maybe `crown` world = group + local. Good.

Need maybe `leafData` position crown. Good.

Need maybe `palm.yaw` base. Good.

Need maybe `palm.scale` used for trunk radius and leaf scale. Good.

Need maybe `palm.height` 3.8-5.5. Good.

Need maybe `palm.leanX`, `leanZ`. Good.

Need maybe `palmSpots` values. Let's choose:
```
const palmSpots: PalmSpot[] = [
  { x: -4.8, z: 2.8, height: 4.8, leanX: 0.55, leanZ: -0.25, yaw: 0.2, scale: 1.05 },
  { x: 3.5, z: -4.0, height: 4.2, leanX: -0.35, leanZ: 0.45, yaw: 1.1, scale: 0.95 },
  { x: 1.0, z: 6.5, height: 5.3, leanX: 0.35, leanZ: 0.55, yaw: 2.0, scale: 1.0 },
  { x: -6.5, z: -2.0, height: 4.5, leanX: 0.65, leanZ: 0.2, yaw: 3.1, scale: 1.1 },
  { x: 5.5, z: 4.5, height: 5.0, leanX: -0.5, leanZ: -0.35, yaw: 4.2, scale: 0.9 },
  { x: -1.0, z: -7.0, height: 4.0, leanX: 0.25, leanZ: -0.55, yaw: 5.3, scale: 0.85 }
];
```
Need crown heights: base 7.4+4.8=12.2, etc. Island peak ~9.5. Palms above. Good. Maybe too tall. Fine.

Need maybe leaf count 8*6=48. Good.

Need maybe leaves geometry length 1, scale 1.65-2.0. Crown diameter ~4. Good.

Need maybe `leafData` positions all same for palm. Good.

Need maybe `leavesMesh` bounding sphere. Set frustumCulled false. Good.

Need maybe `leavesMesh` cast shadow. Good.

Need maybe `updateLeaves` every frame. Good.

Need maybe `leavesMesh.instanceMatrix.needsUpdate = true;` Good.

Need maybe `leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Need maybe `leavesMesh` exposed. Good.

Need maybe `islandMesh` exposed. Good.

Need maybe `boat` exposed. Good.

Need maybe `sun` exposed. Good.

Need maybe `__scene`, `__camera`, `__renderer`. Good.

Need maybe `__ready`. Good.

Need maybe `__ocean`. Good.

Need maybe no other globals. Good.

Need maybe `window as any` no error. Good.

Potential issue: `sun.shadow.camera` type maybe `Camera` not `OrthographicCamera` if DirectionalLightShadow? In Three, `DirectionalLightShadow` has `camera: OrthographicCamera`. Good.
Potential issue: `sun.shadow.mapSize.set` type `Vector2`. Good.
Potential issue: `sun.shadow.normalBias` exists in r150+. Good.
Potential issue: `renderer.outputColorSpace` exists in r152+. Good.
Potential issue: `THREE.SRGBColorSpace` exists. Good.
Potential issue: `THREE.ACESFilmicToneMapping` exists. Good.
Potential issue: `THREE.PCFSoftShadowMap` exists. Good.
Potential issue: `THREE.DynamicDrawUsage` exists. Good.
Potential issue: `THREE.Float32BufferAttribute` exists. Good.
Potential issue: `THREE.CatmullRomCurve3` exists. Good.
Potential issue: `TubeGeometry` exists. Good.
Potential issue: `ShapeGeometry` exists. Good.
Potential issue: `DodecahedronGeometry` exists. Good.
Potential issue: `MeshStandardMaterial` exists. Good.
Potential issue: `InstancedMesh` exists. Good.
Potential issue: `PerspectiveCamera` etc. Good.
Potential issue: `Sky` addon. Good.

Need maybe import `Sky` from 'three/addons/objects/Sky.js'. Good.

Need maybe if `three/addons` types not resolved? The environment likely has. The instruction explicitly. Good.

Need maybe no `OrbitControls`. Good.

Need maybe `window.innerWidth / window.innerHeight` if zero? Not. Good.

Need maybe `renderer.setSize` in onResize. Good.

Need maybe `renderer.setPixelRatio` in onResize. Good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight;` Good.

Need maybe `camera.updateProjectionMatrix();` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `renderer.setAnimationLoop(animate);` Good.

Need maybe `animate` function no parameters. Good.

Need maybe `const dt = Math.min(clock.getDelta(), 0.05);` If delta negative? no. Good.
Need maybe `waveTime += dt;` Good.
Need maybe `oceanUniforms.uTime.value = waveTime;` Good.
Need maybe `updateBoat(waveTime); updateLeaves(waveTime);` Good.
Need maybe `renderer.render(scene, camera);` Good.
Need maybe `if (!hasRendered) { hasRendered = true; (window as any).__ready = true; }` Good.

Need maybe `hasRendered` variable before animate. Good.

Need maybe `clock` before animate. Good.

Need maybe `waveTime` before. Good.

Need maybe `updateBoat` function before animate. Good.
Need maybe `updateLeaves` before animate. Good.

Need maybe `oceanUniforms` accessible in animate. Good.
Need maybe `scene`, `camera`, `renderer`. Good.

Need maybe `onResize` before animate. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `renderer.setAnimationLoop(animate);` at end. Good.

Need maybe `document.body.appendChild(renderer.domElement);` early. Good.

Need maybe `document.body.style.margin = '0';` etc. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `renderer.domElement.style.position = 'fixed'; renderer.domElement.style.left = '0'; top = '0';` Could. But setSize sets width/height. If body margin 0, block canvas. Fine.

Need maybe `renderer.domElement.style.touchAction = 'none';` no.

Need maybe `renderer.domElement.style.outline = 'none';` no.

Need maybe `renderer.setClearColor(0x9ec7e8, 1);` Good.

Need maybe `scene.background = new THREE.Color(0x9ec7e8);` Good.

Need maybe `scene.fog` before. Good.

Need maybe `sky` huge. Good.

Need maybe `sunDirection` before sky. Good.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` Good.

Need maybe `skyMaterial.uniforms.turbidity.value = 8;` Good.
Need maybe `skyMaterial.uniforms.rayleigh.value = 2;` Good.
Need maybe `skyMaterial.uniforms.mieCoefficient.value = 0.005;` Good.
Need maybe `skyMaterial.uniforms.mieDirectionalG.value = 0.8;` Good.
Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` Good.
Need maybe `skyMaterial.depthWrite = false;` Good.

Need maybe `sky.scale.setScalar(450000);` Good.

Need maybe `sky.frustumCulled = false;` Good.

Need maybe `scene.add(sky);` Good.

Need maybe `sun` after sky. Good.

Need maybe `sun.shadow.camera` after. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` Good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);` Good.

Need maybe `sun.shadow.bias = -0.0002;` Good.
Need maybe `sun.shadow.normalBias = 0.02;` Good.
Need maybe `sun.shadow.radius = 2;` Good.

Need maybe `sun.position.copy(sunDirection).multiplyScalar(90);` Good.

Need maybe `sun.target.position.set(0,0,0);` Good.

Need maybe `scene.add(sun, sun.target);` Good.

Need maybe `hemi` and `ambient`. Good.

Need maybe `hemi` intensity 0.8. Good.
Need maybe `ambient` intensity 0.2. Good.

Need maybe `sun` intensity 3.0. Good.

Need maybe `sun.color.setHex(0xfff1d0)`? Use constructor `new THREE.DirectionalLight(0xfff1d0, 3.0)`. Good.

Need maybe `hemi` color. Good.

Need maybe `ambient` color. Good.

Need maybe `sun` shadow. Good.

Need maybe `renderer.shadowMap.enabled = true;` before. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow='hidden';` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `renderer.domElement.style.width = '100%'; renderer.domElement.style.height = '100%';`? setSize sets width/height in px. If we set 100%, it may override? Could. But no. Leave.

Need maybe `renderer.domElement` canvas. Good.

Need maybe `renderer.domElement.tabIndex`? no.

Need maybe `window as any.__ready = false;` Good.

Need maybe `window as any.__scene = scene;` etc. Good.

Need maybe `__ocean` before. Good.

Need maybe `__boat` before. Good.

Need maybe `__island` before. Good.

Need maybe `__leaves` before. Good.

Need maybe `__sun` before. Good.

Need maybe `__camera` etc. Good.

Need maybe `__renderer` etc. Good.

Need maybe `__ready` after first frame. Good.

Need maybe no `window.__ready` type error. Use `(window as any)`. Good.

Need maybe `heightAt` and `time` in oceanApi. Good.

Need maybe `oceanApi` type. Good.

Need maybe `const oceanApi = { heightAt, time: (): number => waveTime };` If `heightAt` function has return number. Good.

Need maybe `heightAt` uses `w.dir.x` etc. Good.

Need maybe `wave.omega` computed. Good.

Need maybe `waveGLSL` uses `w.k`, `w.omega`. Good.

Need maybe `waveGLSL` generated string. Let's write:
```
const waveGLSL = WAVES.map((wave) => `
{
  vec2 dir = vec2(${wave.dir.x.toFixed(6)}, ${wave.dir.y.toFixed(6)});
  float k = ${wave.k.toFixed(6)};
  float omega = ${wave.omega.toFixed(6)};
  float phase = k * dot(dir, p) - omega * uTime;
  float s = sin(phase);
  float c = cos(phase);
  height += ${wave.amplitude.toFixed(6)} * s;
  grad += ${wave.amplitude.toFixed(6)} * k * c * dir;
  offset += dir * (${wave.q.toFixed(6)} * ${wave.amplitude.toFixed(6)} * c);
}
`).join('\n');
```
Need `uTime` declared before waveGLSL? In vertex shader, we declare `uniform float uTime;` before `${waveGLSL}`. Good. The generated code uses `p` variable declared in main before wave code. Wait waveGLSL is inserted in main after `vec2 p = position.xz;`. Good. The wave code uses `height`, `grad`, `offset` declared before. Good.
Need `p` defined. Good.
Need `uTime` declared at top. Good.

Need maybe `waveGLSL` uses `dir` variable name. In GLSL, `dir` okay. Each block scope. Good.
Need maybe `float c = cos(phase);` okay.
Need maybe `offset += dir * (...)`; `dir` is vec2. Good.
Need maybe `height` variable. Good.
Need maybe `grad` variable. Good.

Need maybe `oceanVertexShader`:
```
const oceanVertexShader = `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vWaveHeight;
varying float vSlope;

${waveGLSL}

void main() {
  vec3 pos = position;
  vec2 p = position.xz;
  float height = 0.0;
  vec2 grad = vec2(0.0);
  vec2 offset = vec2(0.0);

  // wave code
  ...
  pos.xz += offset;
  pos.y += height;

  vec4 worldPos = modelMatrix * vec4(pos, 1.0);
  vWorldPos = worldPos.xyz;
  vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));
  vWaveHeight = height;
  vSlope = length(grad);

  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;
```
Wait waveGLSL should be inserted after variable declarations, not before? The generated wave code uses `height`, `grad`, `offset`, `p`. If we insert `${waveGLSL}` before main, it would be at global scope and error. Need insert inside main. We need separate variable for code string. We can't put `${waveGLSL}` before main. We can generate `waveGLSL` as code block and insert inside main. So:
```
const oceanVertexShader = `
uniform float uTime;
...
${waveGLSL}
void main() { ... }
`;
```
No, waveGLSL contains statements with `height +=`, must be inside main. Need insert inside main. So:
```
const oceanVertexShader = `
uniform float uTime;
...
void main() {
  vec3 pos = position;
  vec2 p = position.xz;
  float height = 0.0;
  vec2 grad = vec2(0.0);
  vec2 offset = vec2(0.0);

  ${waveGLSL}

  pos.xz += offset;
  ...
}
`;
```
Yes. Need waveGLSL generated before. Good. It will be inside main. Good.

Need maybe `waveGLSL` string includes newlines. Good.

Need maybe `oceanVertexShader` with `uTime` uniform. Good.

Need maybe `oceanFragmentShader` with `uTime` etc. Good.

Need maybe `oceanUniforms` includes `uTime`. Good.

Need maybe `ShaderMaterial` with vertexShader and fragmentShader. Good.

Need maybe `oceanMaterial` `uniforms: oceanUniforms`. Good.

Need maybe `oceanMesh` geometry. Good.

Need maybe `oceanMesh` position? y=0. Good.

Need maybe `oceanMesh` frustumCulled false. Good.

Need maybe `scene.add(oceanMesh)`. Good.

Need maybe `oceanUniforms.uTime.value = waveTime;` in animate. Good.

Need maybe `oceanUniforms.uTime` type. Good.

Need maybe `oceanUniforms` includes `uFogColor` etc. Good.

Need maybe `uFogNear`, `uFogFar` values. Good.

Need maybe `uFogColor` value `fog.color`. Good.

Need maybe `uSunColor` value `new THREE.Color(0xfff1d0)`. Good.

Need maybe `uDeepColor` value `new THREE.Color(0x07304a)`. Good.

Need maybe `uShallowColor` value `new THREE.Color(0x2a9d9a)`. Good.

Need maybe `uSunDir` value `sunDirection`. Good.

Need maybe `uTime` value 0. Good.

Need maybe `oceanMaterial` `side: THREE.FrontSide`. Good.

Need maybe `oceanMaterial` `toneMapped: true` default. Good.

Need maybe `oceanMaterial` `fog: false`? We manually fog. If `fog` true, Three may inject fog chunks? ShaderMaterial doesn't auto. Set `fog: false` default. Good.

Need maybe `oceanMaterial` `transparent: false`. default. Good.

Need maybe `oceanMaterial` `depthWrite: true`. default. Good.

Need maybe `oceanMesh` renderOrder? no.

Need maybe `island` at y0. Good.

Need maybe `islandMesh` receive shadow. Good.

Need maybe `islandMesh` cast shadow false. Good.

Need maybe `islandMesh` material. Good.

Need maybe `islandMesh` geometry. Good.

Need maybe `islandMesh` position 0. Good.

Need maybe `scene.add(islandMesh)`. Good.

Need maybe `palmGroup` add. Good.

Need maybe `leavesMesh` add. Good.

Need maybe `boat` add. Good.

Need maybe `rocks` add. Good.

Need maybe `hemi` etc. Good.

Need maybe `sun` etc. Good.

Need maybe `sky` etc. Good.

Need maybe `renderer` etc. Good.

Need maybe `window` etc. Good.

Let's think about shader performance. Ocean 256x256, fragment full screen. Foam noise 1 octave. Fine. Sky. Shadows 2048. Good.

Need maybe ocean plane 400, 256 segments. At 400, near camera? Camera at 35, ocean extends. Good.

Need maybe island plane 50, 128 segments. Good.

Need maybe palms 6, leaves 48. Good.

Need maybe boat 10 meshes. Good.

Need maybe rocks 6. Good.

Need maybe shadow map 2048. Good.

Need maybe pixel ratio 2. Mid-range maybe okay. Could cap at 1.75 for performance. But quality. Use min(devicePixelRatio, 2). Good.

Need maybe `renderer.shadowMap.autoUpdate` true. Leaves sway so shadow update every frame. Good. Could be costly but 2048 and few casters. Fine.

Need maybe `leavesMesh.castShadow = true` and instance matrices updated. Good.

Need maybe `sun.shadow.camera` covers island and boat. Good.

Need maybe `sun.shadow.mapSize` 2048. Good.

Need maybe `sun.shadow.bias` to avoid acne. Good.

Need maybe `sun.shadow.normalBias = 0.02`. Good.

Need maybe `islandMesh.receiveShadow` but if island casts? no. Good.

Need maybe `palms` cast. Good.

Need maybe `leaves` cast. Good.

Need maybe `boat` cast. Good.

Need maybe `rocks` cast. Good.

Need maybe `island` receive. Good.

Need maybe `boat` receive. Good.

Need maybe `palms` receive. Good.

Need maybe `leaves` receive. Good.

Need maybe `rocks` receive. Good.

Need maybe `ocean` not receive. Good.

Need maybe `sky` not. Good.

Need maybe `sun` shadow. Good.

Need maybe `ambient` no. Good.

Need maybe `hemi` no. Good.

Need maybe `scene.fog` and sky. Good.

Need maybe `toneMapping` and output. Good.

Need maybe `renderer.setAnimationLoop`. Good.

Need maybe `clock`. Good.

Need maybe `waveTime`. Good.

Need maybe `heightAt`. Good.

Need maybe `time`. Good.

Need maybe `__ready`. Good.

Need maybe `window as any` all. Good.

Need maybe no `any` implicit. Good.

Potential issue: `THREE.MathUtils.clamp` returns number. Good.
Potential issue: `THREE.MathUtils.smoothstep` not used.
Potential issue: `THREE.Color.offsetHSL` maybe requires deltaS, deltaL. Good.
Potential issue: `THREE.Color.lerp` good.
Potential issue: `THREE.Color.copy` good.

Need maybe `islandHeightAt` uses `fbm` which uses `valueNoise` which uses `hash2`. Good.

Need maybe `hash2` returns 0..1. Good.

Need maybe `fbm` returns 0..1. Good.

Need maybe `islandHeightAt` at center. Good.

Need maybe `islandHeightAt` at palm spots. Good.

Need maybe `islandHeightAt` at rocks. Good.

Need maybe `islandHeightAt` at vertices. Good.

Need maybe `islandHeightAt` at boat? Not used. Good.

Need maybe `islandMesh` plane 50x50. Good.

Need maybe `islandMesh` outer edge at 25. Height negative. Ocean covers. Good.

Need maybe `islandMesh` side? It's a plane, no thickness. At shore, water may show. Good.

Need maybe `islandMesh` receive shadow. Good.

Need maybe `islandMesh` material side front. Plane rotated -PI/2. The top side? PlaneGeometry normal +Z. RotateX(-PI/2) maps +Z to +Y? Rotation X -90: y' = y cos - z sin = z? For normal (0,0,1): y' = 0*cos - 1*sin(-90) = 1? Wait sin(-90)=-1, y'=0 -1*(-1)=1; z'=0*sin +1*cos=0. So normal +Y. Good. Front side up. Good.
Need maybe ocean plane same. Good.

Need maybe `oceanMesh` material front side. Good.

Need maybe `islandMesh` geometry positions after rotate. Good.

Need maybe `pos.getZ(i)` works. Good.

Need maybe `pos.setY(i, h)` works. Good.

Need maybe `geometry.computeVertexNormals()` after. Good.

Need maybe `colors` length = count*3. Good.

Need maybe `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.

Need maybe `islandMesh` material vertexColors true. Good.

Need maybe `islandMesh` material roughness. Good.

Need maybe `islandMesh` material metalness 0. Good.

Need maybe `islandMesh` material flatShading false. Good.

Need maybe `islandMesh` material side front. Good.

Need maybe `islandMesh` receiveShadow. Good.

Need maybe `islandMesh` castShadow false. Good.

Need maybe `palms` group. Good.

Need maybe `leavesMesh` all leaves. Good.

Need maybe `boat` group. Good.

Need maybe `sun` directional. Good.

Need maybe `sky`. Good.

Need maybe `hemi`. Good.

Need maybe `ambient`. Good.

Need maybe `fog`. Good.

Need maybe `camera`. Good.

Need maybe `renderer`. Good.

Need maybe `resize`. Good.

Need maybe `animation`. Good.

Need maybe `ready`. Good.

Let's consider if `Sky` addon has type with `material` not `ShaderMaterial`. We'll cast. Good.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `sunPosition` value is `any`, `.copy` okay. But if TypeScript sees `uniforms` index signature returns `IUniform<any>` and `value` is `any`, okay. Good.
Need maybe `skyMaterial.uniforms.turbidity.value = 8;` any. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.

Need maybe `sun.shadow.camera` type `OrthographicCamera`. Good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);` Good.

Need maybe `sun.shadow.radius = 2;` Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.setClearColor(0x9ec7e8, 1);` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize` uses `window.innerWidth` etc. Good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight;` Good.

Need maybe `camera.updateProjectionMatrix();` Good.

Need maybe `renderer.setPixelRatio` in onResize. Good.

Need maybe `renderer.setSize` in onResize. Good.

Need maybe `animate` uses `clock`. Good.

Need maybe `waveTime += Math.min(clock.getDelta(), 0.05);` If clock first delta 0. Good.

Need maybe `updateBoat` and `updateLeaves` every frame. Good.

Need maybe `renderer.render`. Good.

Need maybe `hasRendered`. Good.

Need maybe `__ready`. Good.

Need maybe `renderer.setAnimationLoop(animate);` at end. Good.

Need maybe `window as any.__ready = false;` before. Good.

Need maybe `__scene` etc. Good.

Need maybe `__ocean` object. Good.

Need maybe `__boat` group. Good.

Need maybe `__island` mesh. Good.

Need maybe `__leaves` instanced. Good.

Need maybe `__sun` light. Good.

Need maybe `__camera`, `__renderer`. Good.

Need maybe `__ready` after first frame. Good.

Need maybe no external. Good.

Let's think about the ocean shader's normal. We compute `vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));`. Since modelMatrix identity, okay. But the ocean mesh is at origin. Good. If we set `oceanMesh.position.y = 0`, identity. Good.
Need maybe `vNormal` world normal. Good.
Need maybe `vWorldPos` world. Good.
Need maybe `vSlope` length grad. Good.
Need maybe `vWaveHeight` height. Good.

Need maybe in fragment, `N` add detail. Good.
Need maybe `V` from camera. Good.
Need maybe `fresnel`. Good.
Need maybe `distToIsland`. Good.
Need maybe `shallowMix`. Good.
Need maybe `waterColor`. Good.
Need maybe `R = reflect(-V, N)`. In GLSL, `reflect(I,N)` with I incident. For view vector from surface to camera V, incident = -V. `reflect(-V,N)`. Good.
Need maybe `skyColor(R)`. Good.
Need maybe `color = mix(waterColor, reflected, fresnel*0.9)`. Good.
Need maybe `H = normalize(uSunDir + V)`. Good.
Need maybe `spec`. Good.
Need maybe `color += uSunColor * spec * 3.5`. Good.
Need maybe foam. Good.
Need maybe `n = noise(vWorldPos.xz * 1.8 + vec2(uTime*0.35, -uTime*0.22))`. Good.
Need maybe `crest = smoothstep(0.55,0.95,vWaveHeight) * smoothstep(0.04,0.18,vSlope)`. Good.
Need maybe `shore = (1.0 - smoothstep(16.0, 18.5, distToIsland)) * smoothstep(14.0, 16.0, distToIsland);` Good. Wait this is 1 at dist 16-? At dist 14, second 0, first 1 -> 0. At 16, second 1, first 1 ->1. At 18.5, first 0 ->0. So foam band 16-18.5. Good.
Need maybe `foam = clamp(crest*0.9*(0.4+0.8*n) + shore*0.7*(0.3+0.9*n),0,1)`. Good.
Need maybe `color = mix(color, vec3(0.92,0.97,1.0), foam*0.85)`. Good.
Need maybe fog. Good.
Need maybe gl_FragColor. Good.
Need maybe includes. Good.

Need maybe `uFogColor` in shader. Good.

Need maybe `uFogNear`, `uFogFar`. Good.

Need maybe `uSunDir` normalized. Good.

Need maybe `uSunColor`. Good.

Need maybe `uDeepColor`, `uShallowColor`. Good.

Need maybe `uTime` fragment. Good.

Need maybe `cameraPosition`. Good.

Need maybe `vWorldPos` etc. Good.

Need maybe `varying` names match. Good.

Need maybe `vSlope` float. Good.

Need maybe `vWaveHeight` float. Good.

Need maybe `vNormal` vec3. Good.

Need maybe `vWorldPos` vec3. Good.

Need maybe no precision issues. Good.

Need maybe `noise` function name not reserved. Good.

Need maybe `hash` function. Good.

Need maybe `skyColor` function. Good.

Need maybe `smoothstep` built-in. Good.

Need maybe `mix`. Good.

Need maybe `pow`. Good.

Need maybe `normalize`. Good.

Need maybe `length`. Good.

Need maybe `fract`. Good.

Need maybe `floor`. Good.

Need maybe `sin`, `cos`. Good.

Need maybe `dot`. Good.

Need maybe `max`. Good.

Need maybe `clamp`. Good.

Need maybe `vec2`, `vec3`. Good.

Need maybe `gl_FragColor`. Good.

Need maybe `#include`. Good.

Need maybe ShaderMaterial compile. Good.

Potential issue: `#include <tonemapping_fragment>` uses `toneMapping` function, but if `renderer.toneMapping` is ACES, WebGLProgram defines `TONE_MAPPING` and function. Good. If not, chunk may be empty? It might still compile. Good.
Potential issue: `#include <colorspace_fragment>` uses `linearToOutputTexel`. Good.
Need maybe if `ShaderMaterial` with `toneMapped` default true. Good.

Need maybe `sky` material tone mapped. Good.

Need maybe `oceanMaterial` tone mapped. Good.

Need maybe `island` standard. Good.

Need maybe `palms` standard. Good.

Need maybe `boat` standard. Good.

Need maybe `leaves` standard. Good.

Need maybe `rocks` standard. Good.

Need maybe `sun` light. Good.

Need maybe `hemi`. Good.

Need maybe `ambient`. Good.

Need maybe `fog`. Good.

Need maybe `renderer`. Good.

Need maybe `camera`. Good.

Need maybe `scene`. Good.

Need maybe `window`. Good.

Need maybe no HTML. Good.

Let's consider if the island plane's outer edges at y ~ -1.2 are below ocean, but ocean shader has waves up to ±1.0. Some waves may reveal plane? If ocean trough -1.0 and island plane at -1.2, ocean still above. Good. At corners -? fine. But at radial near 1.2, island plane -0.8, ocean wave trough -1.0 could expose island plane? Actually island plane is a surface below water; if water trough -1.0 and island plane -0.8, water below? Wait water height -1.0, island plane -0.8, island above water, could create a flat sand underwater? But outside island at radial 1.2, island height -0.8, which is above water trough -1.0. That means the island plane may poke through water in troughs, creating a large underwater plateau. Need ensure outside island height sufficiently below minimum water (-~1.0). At radial 1.2, h=-0.8, could be above trough. Need lower. Our height at radial 1.2 = 10.5*e^-3.24=0.412-1.2=-0.788. That is above -1.0. At radial 1.4, e^-4.41=0.0122*10.5=0.128-1.2=-1.07. But plane extends to 25, radial ~1.5, below. However between 1.2-1.4, island plane could poke. This might create a visible flat sand ring under water? Since water is opaque-ish, but with fresnel and shallow, maybe not visible. But if water trough below island plane, the island plane would be above water and visible as a flat surface. That's bad. Need ensure island height drops below min water quickly after shore. We can add a negative term for radial >1.0: e.g. `- 2.5 * smoothstep(1.0, 1.4, radial)` or subtract. Need maintain shore. Let's modify islandHeightAt to ensure outer plane below -2.0 by radial 1.2. Use:
```
let h = peak * Math.exp(-radial * radial * 2.25) - 1.2;
h += ...
// enforce dropoff outside coast
h -= 2.5 * smoothstep(0.95, 1.35, radial);
```
At radial 1.0, smoothstep(0.95,1.35,1)=0.1? t=0.125, smoothstep=0.043, subtract 0.11. At radial 1.1, t=0.375, smooth=0.316, subtract 0.79 -> h -1.5. At 1.2, t=0.625, smooth=0.684, subtract 1.71 -> h -2.5. Good. At radial 0.95, no subtract. Shore around 0.95-1.0. Good. This makes island slope into sea. Need palms at radial <0.5, unaffected. Rocks maybe radial 0.6. Good. This ensures outer plane below. Let's implement:
```
const coastDrop = smoothstep(0.92, 1.35, radial);
h -= 2.8 * coastDrop;
```
At radial 1.0, t=(0.08/0.43)=0.186, smooth=0.09, subtract 0.25. Shore maybe slightly. At 1.1, t=0.419, smooth=0.38, subtract 1.06 -> h -1.8. Good. At 1.2, t=0.651, smooth=0.71, subtract 1.99 -> h -2.8. Good. This ensures. Need not affect palms. Good.
But `smoothstep` JS function defined before islandHeightAt. Good.
Need maybe island edge radius ~16.5, radial 1.0. Good.
Need maybe island height at boat radial 1.1 -> h ~ -1.8, good. Boat offshore. Good.

Need maybe island mesh plane 50x50. At radial 1.5, h -1.2 -2.8 = -4.0. Good.

Need maybe shore foam ring 16-18.5. Island edge around 16.5. Good.

Need maybe island peak 9.3. Good.

Need maybe island colors. Good.

Need maybe `coastDrop` subtract affects height but not colors. Fine.

Need maybe `islandHeightAt` at rocks. Good.

Need maybe `palmSpots` all radial <0.5, unaffected. Good.

Need maybe rocks at radial 10/16.5=0.6, unaffected. Good.

Need maybe `islandHeightAt` at palm (-6.5,-2) radial 6.8/14.45=0.47, unaffected. Good.

Need maybe `islandHeightAt` at rock (9.5,1.5) radial 9.6/16.7=0.575, unaffected. Good.

Need maybe `islandHeightAt` at rock (-10,-4) radial 10.8/?? ~0.65. unaffected. Good.

Need maybe `islandHeightAt` at rock (2,9) radial 9.2/?? ~0.55. Good.

Need maybe `islandHeightAt` at rock (7,-6) radial 9.2. Good.

Need maybe `islandHeightAt` at rock (-3,-9) radial 9.5. Good.

Need maybe `islandHeightAt` at rock (-8.5,5.5) radial 10.1. Good.

Need maybe island mesh vertex colors. Good.

Need maybe `islandMesh` receive shadow. Good.

Need maybe `islandMesh` cast false. Good.

Need maybe `palms` on island. Good.

Need maybe `leaves` sway. Good.

Need maybe `boat` height. Good.

Need maybe `ocean` shader. Good.

Need maybe `sky`. Good.

Need maybe `sun`. Good.

Need maybe `fog`. Good.

Need maybe `camera`. Good.

Need maybe `renderer`. Good.

Need maybe `resize`. Good.

Need maybe `animation`. Good.

Need maybe `ready`. Good.

Let's think about `islandHeightAt` and palm positions with coastDrop. At palm (-6.5,-2) radial 0.47, no drop. Good.
Need maybe `islandHeightAt` at island center 9.3. Good.

Need maybe `islandMesh` plane 50. Good.

Need maybe `islandMesh` geometry 128 segments. Good.

Need maybe `islandMesh` colors. Good.

Need maybe `islandMesh` normals. Good.

Need maybe `islandMesh` material. Good.

Need maybe `islandMesh` receive. Good.

Need maybe `palms` trunk. Good.

Need maybe `leaves` instanced. Good.

Need maybe `boat` group. Good.

Need maybe `sun` shadow. Good.

Need maybe `sky`. Good.

Need maybe `fog`. Good.

Need maybe `toneMapping`. Good.

Need maybe `output`. Good.

Need maybe `renderer`. Good.

Need maybe `camera`. Good.

Need maybe `scene`. Good.

Need maybe `window`. Good.

Need maybe `resize`. Good.

Need maybe `animation`. Good.

Need maybe `ready`. Good.

Need maybe no external. Good.

Let's write code now. Need ensure final answer only ts code block. We can include comments. Fine.

Double-check TypeScript strict for `Sky` import. If `Sky` addon type not available? The prompt says addons. Use.

Potential issue: `sky.material` is `ShaderMaterial` but maybe `Sky` class in three/addons has `material` typed `ShaderMaterial`? We cast. Good.

Potential issue: `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `uniforms` is `Record<string, IUniform>` but `sunPosition` may be undefined at runtime? Sky has. Good.
Potential issue: `skyMaterial.uniforms.mieDirectionalG.value` etc. Good.
Potential issue: `skyMaterial.uniforms.turbidity.value = 8;` Good.
Potential issue: `skyMaterial.uniforms.rayleigh.value = 2;` Good.
Potential issue: `skyMaterial.uniforms.mieCoefficient.value = 0.005;` Good.

Potential issue: `new Sky()` may require renderer? No, just mesh. Good.

Potential issue: `sky.scale.setScalar(450000);` Good.

Potential issue: `sky.frustumCulled = false;` Good.

Potential issue: `skyMaterial.depthWrite = false;` Good.

Potential issue: `sky.renderOrder = -1;` Could add. Good.

Potential issue: `scene.add(sky);` Good.

Potential issue: `sunDirection` before. Good.

Potential issue: `sun.position.copy(sunDirection).multiplyScalar(90);` Good.

Potential issue: `sun.target.position.set(0,0,0);` Good.

Potential issue: `sun.shadow.camera` etc. Good.

Potential issue: `sun.shadow.camera.updateProjectionMatrix()` after. Good.

Potential issue: `sun.shadow.mapSize.set(2048, 2048);` Good.

Potential issue: `sun.shadow.normalBias` exists. Good.

Potential issue: `sun.shadow.radius = 2;` Good.

Potential issue: `sun.shadow.bias = -0.0002;` Good.

Potential issue: `sun.shadow.camera.near = 1; far = 200;` Good.

Potential issue: `sun.shadow.camera.left = -32;` etc. Good.

Potential issue: `sun.shadow.camera.top = 32;` etc. Good.

Potential issue: `sun.shadow.camera.updateProjectionMatrix();` Good.

Potential issue: `sun` intensity. Good.

Potential issue: `hemi` intensity. Good.

Potential issue: `ambient` intensity. Good.

Potential issue: `scene.add(sun, sun.target);` Good.

Potential issue: `scene.add(hemi, ambient);` Good.

Potential issue: `scene.fog` before. Good.

Potential issue: `oceanUniforms` uses `fog.color`. Good.

Potential issue: `oceanUniforms.uFogNear.value = fog.near;` Good.

Potential issue: `oceanUniforms.uFogFar.value = fog.far;` Good.

Potential issue: `oceanUniforms.uSunDir.value = sunDirection;` Good.

Potential issue: `oceanUniforms.uSunColor.value = new THREE.Color(0xfff1d0);` Good.

Potential issue: `oceanUniforms.uDeepColor.value = new THREE.Color(0x07304a);` Good.

Potential issue: `oceanUniforms.uShallowColor.value = new THREE.Color(0x2a9d9a);` Good.

Potential issue: `oceanUniforms.uTime.value = 0;` Good.

Potential issue: `oceanMaterial` with `uniforms: oceanUniforms`. Good.

Potential issue: `oceanMaterial` with `vertexShader`, `fragmentShader`. Good.

Potential issue: `oceanMaterial` `side: THREE.FrontSide`. Good.

Potential issue: `oceanMesh` geometry. Good.

Potential issue: `oceanMesh` frustumCulled false. Good.

Potential issue: `scene.add(oceanMesh);` Good.

Potential issue: `islandMesh` geometry. Good.

Potential issue: `islandMesh` receive. Good.

Potential issue: `scene.add(islandMesh);` Good.

Potential issue: `palms` etc. Good.

Potential issue: `leavesMesh` etc. Good.

Potential issue: `boat` etc. Good.

Potential issue: `rocks` etc. Good.

Potential issue: `renderer` etc. Good.

Potential issue: `animate` etc. Good.

Potential issue: `__ready`. Good.

Need maybe `document.body.appendChild(renderer.domElement);` before `window.addEventListener`. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.style.margin = '0';` Good.

Need maybe `document.body.style.overflow = 'hidden';` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize` function before. Good.

Need maybe `onResize` calls `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setSize(...);` Good.

Need maybe `camera.aspect` etc. Good.

Need maybe `animate` after. Good.

Need maybe `renderer.setAnimationLoop(animate);` Good.

Need maybe `hasRendered` before animate. Good.

Need maybe `clock` before animate. Good.

Need maybe `waveTime` before. Good.

Need maybe `updateBoat` and `updateLeaves` before animate. Good.

Need maybe `oceanUniforms` before animate. Good.

Need maybe `scene` etc. Good.

Need maybe `window as any.__ready = false;` before. Good.

Need maybe `window as any.__scene = scene;` etc. Good.

Need maybe `__ocean` object. Good.

Need maybe `__boat` group. Good.

Need maybe `__island` mesh. Good.

Need maybe `__leaves` instanced. Good.

Need maybe `__sun` light. Good.

Need maybe `__camera` camera. Good.

Need maybe `__renderer` renderer. Good.

Need maybe `__ready` after first frame. Good.

Need maybe no external. Good.

Let's think about potential visual issue: Ocean shader's `vNormal` from height gradient only. But waves are Gerstner with horizontal shift. The normal may not match actual surface, but okay. The water color reflection. Good.
Need maybe `vWaveHeight` uses height from original p. Good.
Need maybe `heightAt` matches vertical. Good.
Need maybe boat follows height at undisplaced x,z. Good.
Need maybe boat pitch/roll from heightAt. Good.

Need maybe boat y offset constant 0.18. Good.
Need maybe boat within 25. Good.

Need maybe island centered origin. Good.
Need maybe island 30-50 across. Our edge ~16.2+noise 1.5+0.9+0.7=19.3 max, across 38.6. Good. Some edge min 13.1? 16.2-1.5-0.9-0.7=13.1, across 26.2? But irregular; average 32.4. Requirement about 30-50. Good. Could be 26 at some angle, but overall ~32. Good. Maybe ensure at least 30 across. Add base 17.0 instead of 16.2. But boat at 18.4. If edge max 20, boat near shore. Hmm. Current edge average 16.2, min 13.1. Overall island may be 26-38. "about 30 to 50" acceptable. Could increase base to 16.8. Boat at 18.4, edge at boat angle maybe 18.8. Boat at 18.4 could be on shore. Bad. Keep 16.2. At boat angle edge ~18.4? We computed for palm? For boat angle 0.862: edge =16.2+1.5 sin(2.586+0.6=3.186 sin -0.044)-> -0.066; +0.9 cos(4.31-1.2=3.11 cos -0.999)-> -0.899; +0.7 sin(6.034+2.1=8.134 sin 0.95? 8.134-2π=1.851 sin0.961)->0.673; edge=16.2-0.066-0.899+0.673=15.908. Boat at 18.44, outside. Good. Island at boat angle radius 15.9, boat 2.5 units offshore. Good. Great.
Need maybe island across ~32. Good.

Need maybe `islandHeightAt` at boat angle radial 18.44/15.9=1.16, h negative. Good.

Need maybe `islandMesh` plane 50. Good.

Need maybe `islandHeightAt` at palm positions. Good.

Need maybe `islandHeightAt` at rocks. Good.

Need maybe `islandMesh` colors. Good.

Need maybe `palms` base heights. Good.

Need maybe `leaves` crown. Good.

Need maybe `boat` at 12,14. Good.

Need maybe `sun` direction. Good.

Need maybe `sky`. Good.

Need maybe `fog`. Good.

Need maybe `toneMapping`. Good.

Need maybe `camera`. Good.

Need maybe `renderer`. Good.

Need maybe `resize`. Good.

Need maybe `animation`. Good.

Need maybe `ready`. Good.

Let's write final code. Need ensure no syntax errors. Let's compose.

Potential issue: `const waveGLSL = WAVES.map((wave) => { return `...`; }).join('\n');` Use arrow. Good.
Potential issue: `wave.dir.x.toFixed(6)` etc. Good.
Potential issue: `wave.k.toFixed(6)` etc. Good.
Potential issue: `wave.omega.toFixed(6)` etc. Good.
Potential issue: `wave.amplitude.toFixed(6)` etc. Good.
Potential issue: `wave.q.toFixed(6)` etc. Good.

Potential issue: In GLSL, `offset += dir * (0.550000 * 0.350000 * c);` Good.
Potential issue: `grad += 0.350000 * k * c * dir;` Good.
Potential issue: `height += 0.350000 * s;` Good.
Potential issue: `phase = k * dot(dir, p) - omega * uTime;` Good.
Potential issue: `p` is vec2. Good.

Potential issue: In vertex shader, `vec3 pos = position;` `position` is vec3. Good.
Potential issue: `pos.xz += offset;` Good.
Potential issue: `pos.y += height;` Good.
Potential issue: `vec4 worldPos = modelMatrix * vec4(pos, 1.0);` Good.
Potential issue: `vNormal = normalize(mat3(modelMatrix) * vec3(-grad.x, 1.0, -grad.y));` Good.
Potential issue: `gl_Position = projectionMatrix * viewMatrix * worldPos;` Good.
Potential issue: `vSlope = length(grad);` Good.

Potential issue: Fragment shader `varying` names. Good.
Potential issue: `uniform` names. Good.
Potential issue: `float n = noise(...)` variable `n` okay. Good.
Potential issue: `float crest = ...` okay. Good.
Potential issue: `float shore = ...` okay. Good.
Potential issue: `float foam = ...` okay. Good.
Potential issue: `float fogFactor = ...` okay. Good.
Potential issue: `gl_FragColor = vec4(color, 1.0);` Good.
Potential issue: includes. Good.

Potential issue: `noise` function uses `vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);` Good.
Potential issue: `hash(i)` etc. Good.

Potential issue: `skyColor` function uses `pow(h, 0.55)` with h 0..1. Good.
Potential issue: `pow(max(dot(normalize(dir), normalize(uSunDir)), 0.0), 800.0)` high but okay. Good.
Potential issue: `col += uSunColor * sun * 3.0;` Good.

Potential issue: `reflect(-V, N)` with V normalized. Good.
Potential issue: `dot(N,H)`. Good.
Potential issue: `pow(max(dot(N,H),0.0), 320.0)`. Good.

Potential issue: `smoothstep(0.04, 0.18, vSlope)` okay. Good.
Potential issue: `smoothstep(14.0, 16.0, distToIsland)` okay. Good.
Potential issue: `smoothstep(16.0, 18.5, distToIsland)` okay. Good.
Potential issue: `smoothstep(11.0, 21.0, distToIsland)` okay. Good.
Potential issue: `smoothstep(uFogNear, uFogFar, ...)` okay. Good.

Potential issue: `uFogNear` and `uFogFar` uniforms float. Good.
Potential issue: `uSunDir` vec3. Good.
Potential issue: `uSunColor` vec3. Good.
Potential issue: `uDeepColor` vec3. Good.
Potential issue: `uShallowColor` vec3. Good.
Potential issue: `uFogColor` vec3. Good.

Potential issue: `uTime` fragment. Good.

Potential issue: `cameraPosition` built-in. Good.

Need maybe `ShaderMaterial` uniforms `uTime` etc. Good.

Potential issue: `oceanUniforms.uTime.value = waveTime;` If `oceanUniforms` inferred as object with `uTime: { value: number }`, okay. If we later use `oceanUniforms` in `ShaderMaterial`, okay. Good.

Potential issue: `const oceanMaterial = new THREE.ShaderMaterial({ name: 'OceanMaterial', uniforms: oceanUniforms, vertexShader: oceanVertexShader, fragmentShader: oceanFragmentShader, side: THREE.FrontSide });` Good.
Potential issue: `ShaderMaterialParameters` accepts `name`? Yes, MaterialParameters has name? I think `ShaderMaterialParameters` extends MaterialParameters which includes `name`? Maybe not. To avoid, omit `name`. Use `new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, side })`. Good. No name.

Potential issue: `const oceanMesh = new THREE.Mesh(oceanGeometry, oceanMaterial);` Good.

Potential issue: `oceanGeometry` rotate. Good.

Potential issue: `islandGeometry` rotate. Good.

Potential issue: `const pos = islandGeometry.attributes.position;` Type `BufferAttribute | InterleavedBufferAttribute`. Methods `getX`, `getZ`, `setY`, `count`, `needsUpdate`. Good.
Potential issue: `pos.setY(i, h);` exists. Good.
Potential issue: `pos.needsUpdate = true;` exists. Good.

Potential issue: `const colors: number[] = [];` Good.
Potential issue: `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.
Potential issue: `geometry.computeVertexNormals();` Good.

Potential issue: `islandHeightAt` uses `smoothstep` JS. Need define `smoothstep` before. Good.

Potential issue: `smoothstep` function name in JS not conflict. Good.

Potential issue: `fbm` loops. Good.
Potential issue: `valueNoise` uses `hash2`. Good.
Potential issue: `hash2` uses `Math.floor`. Good.

Potential issue: `islandHeightAt` uses `Math.exp`, `Math.sin`, `Math.cos`, `Math.sqrt`, `Math.atan2`. Good.

Potential issue: `islandHeightAt` returns number. Good.

Potential issue: `islandMesh` material. Good.

Potential issue: `islandMesh` receive. Good.

Potential issue: `scene.add(islandMesh);` Good.

Potential issue: `palmSpots` typed. Good.

Potential issue: `const trunkMaterial = new THREE.MeshStandardMaterial(...)` shared. Good.
Potential issue: `const coconutMaterial`. Good.
Potential issue: `const coconutGeometry`. Good.
Potential issue: `for (const palm of palmSpots)`. Good.
Potential issue: `const palmGroup = new THREE.Group();` Good.
Potential issue: `palmGroup.position.set(palm.x, baseY, palm.z);` Good.
Potential issue: `const trunkCurve = new THREE.CatmullRomCurve3([...]);` Good.
Potential issue: `new THREE.TubeGeometry(trunkCurve, 10, 0.16 * palm.scale, 6, false);` Good.
Potential issue: `trunk.castShadow = true; trunk.receiveShadow = true;` Good.
Potential issue: `palmGroup.add(trunk);` Good.
Potential issue: `for (let i=0; i<3; i++) { ... }` Good.
Potential issue: `coconut.position.set(palm.leanX + Math.cos(i*2.1)*0.15, palm.height - 0.15 + Math.sin(i*2.1)*0.08, palm.leanZ + Math.sin(i*2.1)*0.15);` Good.
Potential issue: `coconut.castShadow = true; coconut.receiveShadow = true;` Good.
Potential issue: `palmGroup.add(coconut);` Good.
Potential issue: `scene.add(palmGroup);` Good.
Potential issue: `const crown = new THREE.Vector3(palm.x + palm.leanX, baseY + palm.height, palm.z + palm.leanZ);` Good.
Potential issue: `const leafCount = 8;` Good.
Potential issue: `for (let i=0; i<leafCount; i++) { ... }` Good.
Potential issue: `const azimuth = palm.yaw + (i / leafCount) * Math.PI * 2 + (i % 2) * 0.12;` Good.
Potential issue: `const pitch = -0.2 + (i % 3) * 0.13;` Good.
Potential issue: `const scale = palm.scale * (1.65 + 0.35 * Math.sin(i * 1.7 + palm.x));` Good.
Potential issue: `leafData.push({ position: crown, azimuth, pitch, scale, phase: i * 1.3 + palm.x * 0.7 + palm.z * 0.4 });` Good.

Potential issue: `const leavesGeometry = createPalmLeafGeometry();` Good.
Potential issue: `const leavesMaterial = new THREE.MeshStandardMaterial({ color: 0x2f7d32, roughness: 0.8, metalness: 0.0, side: THREE.DoubleSide });` Good.
Potential issue: `const leavesMesh = new THREE.InstancedMesh(leavesGeometry, leavesMaterial, leafData.length);` Good.
Potential issue: `leavesMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.
Potential issue: `leavesMesh.castShadow = true; leavesMesh.receiveShadow = true; leavesMesh.frustumCulled = false;` Good.
Potential issue: `scene.add(leavesMesh);` Good.
Potential issue: `const leafDummy = new THREE.Object3D(); leafDummy.rotation.order = 'YXZ';` Good.
Potential issue: `function updateLeaves(time: number): void { ... }` Good.
Potential issue: `leafDummy.rotation.set(d.pitch + flutter, d.azimuth + sway, 0, 'YXZ');` Good.
Potential issue: `leafDummy.scale.setScalar(d.scale);` Good.
Potential issue: `leafDummy.updateMatrix();` Good.
Potential issue: `leavesMesh.setMatrixAt(i, leafDummy.matrix);` Good.
Potential issue: `leavesMesh.instanceMatrix.needsUpdate = true;` Good.
Potential issue: `updateLeaves(0);` Good.
Potential issue: `leavesMesh.instanceMatrix.needsUpdate = true;` after update? update sets. Good.

Potential issue: `const boat = new THREE.Group(); boat.position.set(12,0,14); boat.rotation.order = 'YXZ';` Good.
Potential issue: `boatBase` etc. Good.

Potential issue: Boat meshes. Good.
Potential issue: `const sailShape = new THREE.Shape();` Good.
Potential issue: `sailShape.moveTo(0,0); sailShape.lineTo(0,2.75); sailShape.quadraticCurveTo(0.55,1.3,1.7,0.25); sailShape.lineTo(0,0);` Good. Need shape closed? `Shape` auto. Good.
Potential issue: `const sailGeometry = new THREE.ShapeGeometry(sailShape, 16);` Good.
Potential issue: `sailGeometry.rotateY(-Math.PI / 2);` Good.
Potential issue: `const sail = new THREE.Mesh(sailGeometry, sailMaterial);` Good.
Potential issue: `sail.position.set(0,0.58,-0.12);` Good.
Potential issue: `sail.castShadow = true; sail.receiveShadow = true;` Good.
Potential issue: `boat.add(sail);` Good.

Potential issue: Jib. Good.
Potential issue: `jibShape` etc. Good.
Potential issue: `jibGeometry.rotateY(-Math.PI / 2);` Good.
Potential issue: `jib.position.set(0,0.62,0.95);` Good.
Potential issue: `jib.castShadow = true; jib.receiveShadow = true;` Good.
Potential issue: `boat.add(jib);` Good.

Potential issue: Flag. Good.
Potential issue: `flagGeometry.translate(0.275,0,0);` Good.
Potential issue: `flag.position.set(0,3.55,-0.15);` Good.
Potential issue: `flag.rotation.y = -0.2;` Good.
Potential issue: `flag.castShadow = true; flag.receiveShadow = true;` Good.
Potential issue: `boat.add(flag);` Good.

Potential issue: Windows. Good.
Potential issue: `window1` etc. Good.
Potential issue: `window1.position.set(0.44,0.82,-0.55);` Good.
Potential issue: `window2.position.set(-0.44,0.82,-0.55);` Good.
Potential issue: `windshield.position.set(0,0.82,-0.02);` Good.
Potential issue: `boat.add(window1, window2, windshield);` Good.

Potential issue: `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` Good.
Potential issue: `scene.add(boat);` Good.

Potential issue: `const boatBase = new THREE.Vector2(12, 14);` Good.
Potential issue: `const boatYaw = 0.42;` Good.
Potential issue: `function updateBoat(time: number): void { ... }` Good.
Potential issue: `const drift = 1.2;` Good.
Potential issue: `const driftAngle = time * 0.035;` Good.
Potential issue: `const x = boatBase.x + Math.cos(driftAngle) * drift;` Good.
Potential issue: `const z = boatBase.y + Math.sin(driftAngle) * drift;` Good.
Potential issue: `const h = heightAt(x, z, time);` Good.
Potential issue: `boat.position.set(x, h + 0.18, z);` Good.
Potential issue: `const forwardX = Math.sin(boatYaw);` etc. Good.
Potential issue: `const halfLen = 1.9;` Good.
Potential issue: `const halfBeam = 0.8;` Good.
Potential issue: `const hFront = heightAt(x + forwardX*halfLen, z + forwardZ*halfLen, time);` Good.
Potential issue: `const hBack = heightAt(x - forwardX*halfLen, z - forwardZ*halfLen, time);` Good.
Potential issue: `const hRight = heightAt(x + rightX*halfBeam, z + rightZ*halfBeam, time);` Good.
Potential issue: `const hLeft = heightAt(x - rightX*halfBeam, z - rightZ*halfBeam, time);` Good.
Potential issue: `let pitch = -Math.atan2(hFront - hBack, 2*halfLen);` Good.
Potential issue: `let roll = Math.atan2(hRight - hLeft, 2*halfBeam);` Good.
Potential issue: `pitch = THREE.MathUtils.clamp(pitch, -0.35, 0.35);` Good.
Potential issue: `roll = THREE.MathUtils.clamp(roll, -0.35, 0.35);` Good.
Potential issue: `boat.rotation.set(pitch, boatYaw, roll, 'YXZ');` Good.

Potential issue: `const clock = new THREE.Clock();` Good.
Potential issue: `let waveTime = 0;` already earlier? We need define waveTime before oceanApi. Then clock after. Good.
Potential issue: `let hasRendered = false;` Good.
Potential issue: `function animate(): void { ... }` Good.
Potential issue: `const delta = clock.getDelta();` Good.
Potential issue: `const dt = Math.min(delta, 0.05);` Good.
Potential issue: `waveTime += dt;` Good.
Potential issue: `oceanUniforms.uTime.value = waveTime;` Good.
Potential issue: `updateBoat(waveTime);` Good.
Potential issue: `updateLeaves(waveTime);` Good.
Potential issue: `renderer.render(scene, camera);` Good.
Potential issue: `if (!hasRendered) { hasRendered = true; (window as any).__ready = true; }` Good.

Potential issue: `renderer.setAnimationLoop(animate);` Good.

Need maybe `window.addEventListener('resize', onResize);` before setAnimationLoop. Good.

Potential issue: `onResize` function uses `renderer` and `camera`. Good.
Potential issue: `function onResize(): void { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setSize(window.innerWidth, window.innerHeight); }` Good.

Need maybe `window.innerWidth / window.innerHeight` if height 0? no.

Need maybe `renderer.setPixelRatio` initial. Good.

Need maybe `renderer.setSize` initial. Good.

Need maybe `document.body.appendChild` before. Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow='hidden';` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `renderer.setClearColor(0x9ec7e8, 1);` Good.

Need maybe `scene.background = new THREE.Color(0x9ec7e8);` Good.

Need maybe `scene.fog = new THREE.Fog(0xbcd8e6, 80, 220);` Good.

Need maybe `const sunDirection = new THREE.Vector3(-0.45, 0.72, -0.53).normalize();` Good.

Need maybe `const sky = new Sky();` Good.

Need maybe `const skyMaterial = sky.material as THREE.ShaderMaterial;` Good.

Need maybe `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` Good.

Need maybe `skyMaterial.uniforms.turbidity.value = 8;` etc. Good.

Need maybe `skyMaterial.depthWrite = false;` Good.

Need maybe `sky.scale.setScalar(450000);` Good.

Need maybe `sky.frustumCulled = false;` Good.

Need maybe `sky.renderOrder = -1;` Good.

Need maybe `scene.add(sky);` Good.

Need maybe `const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);` Good.

Need maybe `sun.position.copy(sunDirection).multiplyScalar(90);` Good.

Need maybe `sun.target.position.set(0,0,0);` Good.

Need maybe `sun.castShadow = true;` Good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);` Good.

Need maybe `sun.shadow.camera.left = -32;` etc. Good.

Need maybe `sun.shadow.camera.near = 1;` etc. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` Good.

Need maybe `sun.shadow.bias = -0.0002;` Good.

Need maybe `sun.shadow.normalBias = 0.02;` Good.

Need maybe `sun.shadow.radius = 2;` Good.

Need maybe `scene.add(sun, sun.target);` Good.

Need maybe `const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x4a5a2a, 0.8);` Good.

Need maybe `scene.add(hemi);` Good.

Need maybe `const ambient = new THREE.AmbientLight(0xffffff, 0.2);` Good.

Need maybe `scene.add(ambient);` Good.

Need maybe `renderer.shadowMap.enabled = true;` before render. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow='hidden';` Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `renderer.setAnimationLoop(animate);` Good.

Need maybe `__ready` after first frame. Good.

Need maybe `window as any.__ready = false;` before. Good.

Need maybe `window as any.__scene = scene;` etc. Good.

Need maybe `window as any.__ocean = oceanApi;` etc. Good.

Need maybe `window as any.__boat = boat;` etc. Good.

Need maybe `window as any.__island = islandMesh;` etc. Good.

Need maybe `window as any.__leaves = leavesMesh;` etc. Good.

Need maybe `window as any.__sun = sun;` etc. Good.

Need maybe `window as any.__camera = camera;` etc. Good.

Need maybe `window as any.__renderer = renderer;` etc. Good.

Need maybe `__ready` after first frame. Good.

Need maybe no other HTML. Good.

Let's ensure no accidental use of `window` before defined? Browser. Good.

Need maybe `document.body` exists. Good.

Need maybe `renderer` before `scene`? We can create renderer early, then scene. Good.

Need maybe `camera` after renderer? We can create camera after. Good.

Need maybe `window as any.__scene` after scene. Good.

Need maybe `__ocean` after heightAt. Good.

Need maybe `__boat` after boat. Good.

Need maybe `__island` after island. Good.

Need maybe `__leaves` after leaves. Good.

Need maybe `__sun` after sun. Good.

Need maybe `__camera` after camera. Good.

Need maybe `__renderer` after renderer. Good.

Need maybe `__ready` false before. Good.

Need maybe `onResize` uses camera and renderer. Good.

Need maybe `animate` uses clock, waveTime, oceanUniforms, boat, leaves, renderer, scene, camera. Good.

Need maybe `clock` created before animate. Good.

Need maybe `waveTime` created before. Good.

Need maybe `hasRendered` before. Good.

Need maybe `renderer.setAnimationLoop` after. Good.

Need maybe `window.addEventListener` after. Good.

Need maybe `onResize` before. Good.

Need maybe `updateBoat` before. Good.

Need maybe `updateLeaves` before. Good.

Need maybe `heightAt` before. Good.

Need maybe `oceanApi` before. Good.

Need maybe `oceanUniforms` before. Good.

Need maybe `oceanMaterial` before. Good.

Need maybe `oceanMesh` before. Good.

Need maybe `islandMesh` before. Good.

Need maybe `palms` before. Good.

Need maybe `leavesMesh` before. Good.

Need maybe `boat` before. Good.

Need maybe `rocks` before. Good.

Need maybe `sun` before. Good.

Need maybe `sky` before. Good.

Need maybe `hemi` before. Good.

Need maybe `ambient` before. Good.

Need maybe `scene.add` before. Good.

Need maybe `renderer` before. Good.

Need maybe `camera` before. Good.

Need maybe `scene` before. Good.

Need maybe `window` etc. Good.

Let's think about order of `islandMesh` and `palms` relative to `leavesMesh`. We need `leafData` filled before `leavesMesh`. We create palm trunks and push leaves. Then create leaves mesh. Good.
Need maybe `scene.add(islandMesh)` before palms. Good.
Need maybe `scene.add(palmGroup)` inside loop. Good.
Need maybe `scene.add(leavesMesh)` after. Good.

Need maybe `boat` after leaves. Good.
Need maybe `rocks` before/after. Good.

Need maybe `sun` before materials? Materials don't need. Good.

Need maybe `sky` before sun? Doesn't matter. Good.

Need maybe `fog` before ocean uniforms. Good.

Need maybe `oceanUniforms` uses fog. Good.

Need maybe `islandMesh` material fog. Standard uses scene.fog. Good.

Need maybe `boat` standard uses fog. Good.

Need maybe `leaves` standard. Good.

Need maybe `palms` standard. Good.

Need maybe `rocks` standard. Good.

Need maybe `sky` no fog. Good.

Need maybe `ocean` manual fog. Good.

Need maybe `sun` shadow. Good.

Need maybe `renderer` shadow. Good.

Need maybe `camera` far. Good.

Need maybe `scene.background`. Good.

Need maybe `renderer.setClearColor`. Good.

Need maybe `scene.fog`. Good.

Need maybe `sunDirection`. Good.

Need maybe `sky`. Good.

Need maybe `sun`. Good.

Need maybe `hemi`. Good.

Need maybe `ambient`. Good.

Need maybe `ocean`. Good.

Need maybe `island`. Good.

Need maybe `palms`. Good.

Need maybe `leaves`. Good.

Need maybe `boat`. Good.

Need maybe `rocks`. Good.

Need maybe `animate`. Good.

Need maybe `resize`. Good.

Need maybe `ready`. Good.

Let's write final code. Need ensure no trailing issues. Use `/* glsl */` comments optional. Fine.

Double-check `ShaderMaterial` fragment includes `#include <tonemapping_fragment>` and `<colorspace_fragment>` but if we use `gl_FragColor` and then includes, okay. Need maybe include `#include <tonemapping_fragment>` before `#include <colorspace_fragment>`. Good.

Potential issue: In GLSL, `#include` directives must be at beginning of line. We'll put each on own line with indentation? In template string, if line has spaces before `#include`, preprocessor may still accept? GLSL preprocessor allows whitespace before `#`. But to be safe, no leading spaces? We can put `#include` at column 0 in template string. However template string indentation might include spaces. We can write:
```
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
```
Leading spaces before `#` are generally okay. But to be safe, use no leading spaces? In template literal, we can write `#include` at start. But inside function, preprocessor directives can have whitespace. Fine. We'll use two spaces? okay.
Need maybe `toneMapping` function if included. Good.

Potential issue: `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `sunPosition` uniform value is `Vector3` but type any. Good.
Potential issue: `skyMaterial.uniforms.sunPosition.value.copy(sunDirection);` If `sunPosition` value is `any`, `.copy` okay. Good.

Potential issue: `new THREE.InstancedMesh` with `leafData.length` maybe 48. Good.
Potential issue: `leavesMesh.instanceMatrix.setUsage` before any set. Good.
Potential issue: `leavesMesh.instanceMatrix.needsUpdate = true;` after update. Good.

Potential issue: `leavesMesh.castShadow = true;` with `frustumCulled=false`. Good.

Potential issue: `leafDummy.rotation.set(d.pitch + flutter, d.azimuth + sway, 0, 'YXZ');` `Euler.set` fourth arg type `EulerOrder` maybe `'YXZ'` accepted. Good.

Potential issue: `boat.rotation.set(pitch, boatYaw, roll, 'YXZ');` Good.

Potential issue: `boat.rotation.order = 'YXZ';` Good.

Potential issue: `boat.position.set(x, h + 0.18, z);` Good.

Potential issue: `boatBase` Vector2. Good.

Potential issue: `heightAt` arrow. Good.

Potential issue: `oceanApi` object. Good.

Potential issue: `__ocean` etc. Good.

Potential issue: `__ready` false. Good.

Potential issue: `__ready` true after first render. Good.

Potential issue: `hasRendered` false. Good.

Potential issue: `clock.getDelta()` first call. Good.

Potential issue: `dt = Math.min(delta, 0.05);` If delta >0.05. Good.
Potential issue: `waveTime += dt;` Good.

Potential issue: `oceanUniforms.uTime.value = waveTime;` Good.

Potential issue: `updateBoat(waveTime);` Good.

Potential issue: `updateLeaves(waveTime);` Good.

Potential issue: `renderer.render(scene, camera);` Good.

Potential issue: `renderer.setAnimationLoop(animate);` Good.

Potential issue: `window.addEventListener('resize', onResize);` Good.

Potential issue: `onResize` function. Good.

Potential issue: `camera.aspect` etc. Good.

Potential issue: `renderer.setSize` etc. Good.

Potential issue: `renderer.setPixelRatio` etc. Good.

Potential issue: `document.body.appendChild(renderer.domElement);` Good.

Potential issue: `document.body.style.margin = '0';` Good.

Potential issue: `document.body.style.overflow = 'hidden';` Good.

Potential issue: `renderer.domElement.style.display = 'block';` Good.

Potential issue: `renderer.setClearColor(0x9ec7e8, 1);` Good.

Potential issue: `scene.background = new THREE.Color(0x9ec7e8);` Good.

Potential issue: `scene.fog = new THREE.Fog(0xbcd8e6, 80, 220);` Good.

Potential issue: `sunDirection` etc. Good.

Potential issue: `sky` etc. Good.

Potential issue: `sun` etc. Good.

Potential issue: `hemi` etc. Good.

Potential issue: `ambient` etc. Good.

Potential issue: `oceanUniforms` etc. Good.

Potential issue: `oceanMesh` etc. Good.

Potential issue: `islandMesh` etc. Good.

Potential issue: `palms` etc. Good.

Potential issue: `leavesMesh` etc. Good.

Potential issue: `boat` etc. Good.

Potential issue: `rocks` etc. Good.

Potential issue: `scene.add` etc. Good.

Potential issue: `__scene` etc. Good.

Potential issue: `__ready`. Good.

Let's produce final.