We need to produce one complete TypeScript file. Need to comply with hard rules. Need to design a realistic scene. Need to think carefully about implementation details that compile under strict TS, no external assets. Three.js imported. Need single ts code block nothing else.

We need to implement ocean shader, boat, island, palms, leaves instanced, sky, sun, fog, tone mapping, camera exact. Need heightAt match shader. Need wave time. Need first frame __ready. Need cast shadows boat meshes. Island receives. Need ocean grid <=256. Shadow map <=2048. Performance.

Need consider version? Three.js current likely r170-ish. ShaderMaterial, InstancedMesh. Need type issues. Use `import * as THREE from 'three';` and maybe Sky addon. Could implement own gradient sky dome avoids addons import issues. But requirement sky with visible sun position, can create sphere ShaderMaterial gradient with sun disc. Better no addon. Use scene.background? We can create huge sphere with BackSide and shader gradient, sun glow. Need fog blend ocean into horizon. Sky sphere unaffected by fog (`fog: false`). Sun DirectionalLight position matching direction. Need visible sun position perhaps a bright disc in shader computed dot with sunDir. Good.

Need realistic ocean. ShaderMaterial with custom vertex/fragment. Sum of directional waves. Could use Gerstner or sine. Need JS same height. HeightAt must match undisplaced position and time. If using Gerstner, horizontal shift ignored, height vertical. We can use sum of directional sine/Gerstner with amplitude. Need ensure heightAt matches shader. Use uniform time. We'll implement `waveHeight(x,z,t)` with 4 waves perhaps. Need in shader GLSL and JS same constants. Height displacement in vertex: y = waveHeight(position.x, position.z, uTime) + maybe island shore? Only ocean. Ocean plane 600x600? centered origin. "at least 400x400 units, centered". We can do 600. Grid 256x256 segments. Vertex density at 600/256=2.34 units, enough for waves wavelength maybe 18, 11, 7, 4? Need visible. Height amplitude 0.25 + etc ~1.0. Crest-to-trough 2. Need sum 4 waves. Could use 4 waves with amplitudes 0.35, 0.25, 0.15, 0.08 total 0.83 crest-to-trough 1.66. Good. Wavelengths 34, 21, 13, 8. Directions. Speeds. Need normal analytic or finite difference. We can compute wave normal by sampling height at x±eps z±eps in vertex? Shader vertex can compute height and derivatives. Simpler analytic derivative sum. But need match. Use finite diff in vertex with heightAt GLSL. For performance 4 waves × 5 samples per vertex = 20 sine operations; 256^2 = 65k vertices, okay. Better analytic derivatives. We'll derive.

Wave function:
h(x,z,t) = sum A_i * sin(dot(dir_i, (x,z)) * k_i - t * speed_i + phase_i)
Maybe Gerstner: y = A sin(...), x/z shift ignored. The shader can apply only vertical, no horizontal. "Gerstner or sine" fine. Use sine.

Normals:
dh/dx = sum A*k*dir.x*cos(phase)
dh/dz = sum A*k*dir.z*cos(phase)
normal = normalize(vec3(-dhdx, 1, -dhdz)).
Need perhaps add small high-frequency detail normal in fragment? Can use analytic + procedural noise? Could add normal perturbation in fragment for sparkle. But visual quality. We can include a couple of small waves in vertex too. Sum of at least 3. We can do 5 waves. At least 3. Need no textures. Fragment shading with deep/shallow colors, Fresnel sky reflection, sun specular, foam crest. We can use world position varying, normal varying. Need cameraPosition built-in. Sun direction uniform. Sky colors. Fresnel = pow(1 - max(dot(normal, viewDir),0), 5). Reflection color gradient based on reflected ray y. Deep color mix shallow based on wave height? We can compute `heightFactor` varying from vertex. Foam near crests using smoothstep. Also foam near shore? Could compute distance to island center and radial shore. But ocean is plane under island, island covers. Could add foam ring around island using distance from origin and maybe noise. Nice. Need avoid external noise textures. Use procedural hash/noise in shader.

Water color: deep #062a3a, shallow #0e7f8a maybe tropical. Reflect sky. Specular sun using Blinn-Phong high exponent. Add sun glitter. Use tone mapping? ShaderMaterial by default toneMapped true? ShaderMaterial has toneMapped property? Material.toneMapped default true. But custom shader output needs include tonemapping/colorspace fragments if using renderer outputColorSpace? In ShaderMaterial, renderer applies tone mapping/color space only if shader includes `#include <tonemapping_fragment>` and `<colorspace_fragment>`? Actually ShaderMaterial doesn't automatically include; need include at end. We can add `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` in fragment shader. Three's ShaderChunk available. In r152+, colorspace_fragment. Should compile. Alternatively set `toneMapped: false` and output approximate sRGB? But scene uses ACES tone mapping; water should match. Include chunks. Need use `gl_FragColor` and includes. ShaderMaterial GLSL1 default. `#include <tonemapping_fragment>` expects `gl_FragColor`. Good. `#include <colorspace_fragment>` too. We can use `#include <fog_fragment>`? For ShaderMaterial fog needs `fog: true` and uniforms fogColor/fogNear/fogFar? If using ShaderMaterial with fog true, need include fog_pars and fog_fragment and uniforms? Three injects fog uniforms only if material.fog true? For ShaderMaterial, uniforms need include fogColor etc manually? Actually WebGLRenderer sets fog uniforms if material.fog === true and uniforms has fogColor etc? Let's recall. ShaderMaterial with fog true: renderer's refreshFogUniforms uses uniforms.fogColor.value etc. Need include `THREE.UniformsLib.fog` in uniforms. We can merge. But custom water shader can manually blend to horizon using distance from camera. Simpler: compute fog factor based on distance and mix with horizon color. But scene.fog is required. Ocean should blend far into horizon; manual fog okay but also scene fog affects other materials. For water, use built-in fog chunks? Could do manual with `uFogColor`, `uFogNear`, `uFogFar`, using camera distance. But scene.fog far maybe 260. Ocean extends 300. Need blend. Manual.

Need sky dome. Use SphereGeometry(500, 32, 16) BackSide ShaderMaterial with gradient, sun disc. Set depthWrite false? Render order? Sky sphere radius maybe 450, camera far 1000. Fog false. Gradient based on normalized world direction. Need sun direction. Sun visible as disc: `float sunDot = dot(normalize(vWorldPosition), uSunDir); float sun = smoothstep(0.9995,0.9999,sunDot);` plus glow pow(max(dot,0), 256) etc. But if camera inside sphere, vWorldPosition position. Since sphere centered at origin? Camera at 35,12,35, inside radius 500. Good. Use position normalized. Need horizon gradient. Sky colors: zenith deep blue, horizon pale. Sun near horizon? Need light direction. Choose sun direction normalized maybe (0.55, 0.35, -0.75)? Camera at (35,12,35) looking origin, sun should be visible maybe behind island? Need visible sun position. If sun at direction (0.5,0.35,-0.8) from origin, from camera looking toward origin, view direction roughly (-0.7,-0.2,-0.7). Sun direction from camera to sun? Directional light position = sunDir * distance. Sky sun disc at direction sunDir. Camera looking toward origin, sun at +x,-z may be to right/back? Let's compute camera forward = target - pos = (-35,-10,-35) normalized (-0.69,-0.2,-0.69). SunDir maybe (-0.45,0.35,-0.82) would be somewhat in front-left? Dot with forward = 0.31 -0.07 +0.57=0.81, visible. But directional light from sunDir means light travels from sun to origin. If sunDir = (-0.45,0.35,-0.82), light position = sunDir*100 = (-45,35,-82), shining toward origin. Shadows cast toward +x,+z. Camera at +x,+z sees lit side? Light from -x,-z behind island relative camera, might backlight. Better sun from camera-ish side? For good lighting, sun direction from (0.5,0.6,0.4) maybe behind camera? But visible sun? Camera looking -x,-z; sun at +x,+z behind camera not visible. Need visible sun and good light. Could place sun to left/front: sunDir = (-0.55, 0.45, -0.7) normalized. Light from front-left, camera sees front? Camera at +x,+z, island front side facing camera is +x,+z; light from -x,-z hits back side, front in shadow. Not ideal. Sun from +x,+z would light front but behind camera. Could place sun high and to side: sunDir = (0.7,0.55,-0.45) (right/front? camera forward -x,-z; sun +x,-z is to right, dot forward = -0.48+0.31=-0.17 maybe outside? Actually camera FOV 50, sun maybe at edge. Light from +x,-z hits right side. Visible if within FOV? Direction from camera to sun is sunDir (if directional at infinity), angle with forward: dot = 0.7*-0.69 +0.55*-0.2 + -0.45*-0.69 = -0.483 -0.11 +0.31 = -0.283, >90°, behind. Not visible. Need sun direction roughly forward (-x,-z) to be visible. But then backlight. Could still look nice with rim light and fill. Or camera view could be from opposite? Camera fixed at (35,12,35) looking origin. Sun could be high above and slightly forward: sunDir=(-0.3,0.8,-0.5). Dot forward = 0.207 -0.16 +0.345=0.392, angle 67°, outside 50° FOV maybe not visible. Need within ~25° for visible. SunDir mostly forward: (-0.6,0.5,-0.6) normalized. Dot forward = 0.414 -0.1 +0.414=0.728, angle 43°, maybe edge. FOV 50 vertical, horizontal ~75, could be visible at edge. Light from front-left, island front side? Camera at +x,+z, island side facing camera normal roughly (+x,+z). Light direction from surface to sun = (-x,+y,-z), dot with front normal negative -> front shadow. But hemisphere fill and water. Could be dramatic sunset. But "realistic good-looking game" maybe sun behind island creates silhouette, not ideal. Could set sun high enough (0.3,0.85,-0.4) angle? dot forward = -0.207 -0.17 +0.276=-0.101 behind. Hmm.

Alternative camera at (35,12,35) looking at origin, we can orient sun to camera-left but still light front? Light direction from sun to scene. For front side (normal +x,+z) to be lit, sunDir must have positive x,z. That is behind camera (since camera at +x,+z looking -x,-z). So sun not visible in front view. Unless sun is high and to side with x,z positive but camera FOV wide enough? Direction from camera to sun = sunDir, forward = (-.69,-.2,-.69). For sunDir=(0.7,0.5,0.5), dot = -0.483 -0.1 -0.345=-0.928 behind. Not visible. So cannot have both front lighting and visible sun in front. Could use fill and accept backlight. Or place sun near horizon in front, dramatic. Need "visible sun position" means visible in sky maybe. We can make sun visible and use strong hemisphere/ambient fill to keep island lit. Shadows from sun toward camera, nice long shadows. Water specular sun path visible. Good.

Let's choose sunDir = normalize(-0.55, 0.38, -0.74). From camera forward dot ~0.38? compute normalized: length sqrt(.3025+.1444+.5476)=sqrt(.9945)=.997. dot with forward (-.69,-.2,-.69): .3795 - .076 + .5106=.813, angle 35.6°. Horizontal FOV for 50° vertical at 16:9 ~75°, half 37.5; vertical half 25. Sun elevation asin(.38)=22.3°, vertical angle relative forward? Camera pitch down ~? forward y -0.2 (11.5° down). Sun elevation 22° up, difference 33.5° > vertical half 25, so not visible vertically. Need lower sun elevation or camera FOV larger. Set camera fov 55? vertical half 27.5, still. Sun elevation 15° and forward down 11.5 => 26.5, edge. Could set sunDir y=0.25, elevation 14.5, dot forward = .3795 - .05 + .5106=.84 angle 32.8, vertical diff 26°, with fov 60 half 30 visible. Use fov 55? Let's use 55, sun y 0.22. But light low, long shadows. Good tropical late afternoon. Need shadow camera cover. Sun position = sunDir*120. DirectionalLight target origin. Shadow camera ortho -60..60, near 1 far 300. Map 2048. Good.

Sky sun disc at direction sunDir, visible maybe near horizon left. Need sky gradient. Use sunDir uniform.

Need island procedural. Center origin, 30-50 across, peak 5-15. Need mesh with vertex colors sand/grass/rock. Could create radial heightfield grid? Use PlaneGeometry(46,46,128,128) rotated -PI/2, displace y by procedural island height. But plane square; island shape radial. Need sloping into sea. At edges below water. Vertex colors based on height and slope. Need receive shadows. Could use MeshStandardMaterial vertexColors, roughness. But custom height. Need normals recompute. Could create geometry with segments 128 (16k verts) fine. Use deterministic noise functions. Island radius ~22 (44 across). Height function:
r = sqrt(x^2+z^2)
base = smoothstep? Need peak 8. Use radial falloff: h = peak * pow(max(0,1 - r/R), 1.6) maybe plus noise. At r=0 h=8.5; at r=R h=0. Add fbm noise * (1 - r/R) etc. Need beach near water. Add a small lagoon? Could make island not perfectly radial: radius modulated by angle noise. Use `edge = R * (0.85 + 0.15*noise(angle))`. Height = max(0, (1 - r/edge)^1.5 * peak + noise*...). Need below water at edges. Plane extends 46, island radius ~22, edges at 23 maybe below -1. Use height = peak * smoothstep? Let's design:
R=21.
n = fbm(x*0.12,z*0.12) etc.
radial = clamp(1 - r/(R*(0.9+0.2*n1)),0,1)
h = 9.5 * pow(radial, 1.7) + 1.8 * fbm(x*0.25,z*0.25) * radial? At center 9.5 + noise maybe 1.5 = 11. At r=0.8R radial .2^1.7=.065*9.5=.62 + noise .3 => beach. At r>R h negative? We can set h = ... - 1.2*(smoothstep(R*0.9, R*1.15, r))? But plane edge at 23, R=21, edge 23; h around -1.5. Good. Use `h = 10.5 * pow(radial, 1.8) + 2.2 * fbm(...) * smoothstep(0.0,0.5,radial) - 1.8 * smoothstep(0.85,1.15,r/R)` maybe. Need at r=0 h ~10.5+noise. Good. Vertex colors: if h < 0.6 sand; 0.6-2.0 sand/grass blend; >2 grass; steep slopes rock. Need compute slope from normal after computeVertexNormals? Vertex colors can use approximate gradient or after normals. Simpler color based on height and noise: sand (0.86,0.78,0.55), grass (0.18,0.42,0.12), rock (0.35,0.32,0.28). Mix. Use `color.setRGB` with sRGB? Three vertex colors are linear? Color values set via setRGB with colorSpace? In r152 Color.setRGB(r,g,b, colorSpace?) default working color space? For vertex colors, values are linear. If we set hex via new THREE.Color(0x...), it converts sRGB to linear automatically? THREE.Color constructor with hex uses SRGBColorSpace? I think Color.setHex(hex, colorSpace = SRGBColorSpace) converts to working. So use Color objects and lerp. Good.

Need island receives shadows. MeshStandardMaterial vertexColors roughness 0.9 metalness 0.0. castShadow maybe true? Island can cast shadow on water? Water ShaderMaterial doesn't receive shadows. Island castShadow maybe true for palms? But shadow map covers. Set castShadow true, receiveShadow true. But island self-shadow maybe. Fine.

Need palm trees at least 5. Curved trunk and crown leaves. Draw ALL leaves of all palms as ONE InstancedMesh with at least 30 instances, sway update matrices each frame. Need create trunk meshes (5+). Leaves instanced. Need leaves geometry maybe custom leaf shape (plane or elongated diamond) with MeshStandardMaterial, side DoubleSide, alpha? No textures. Could create leaf geometry as a tapered curved blade using BufferGeometry, maybe 8 segments, width. Each leaf instance matrix positioned at crown, rotated around. Need at least 30 instances; 6 palms × 7 leaves =42. Good. Sway by updating instance matrices every frame. Need store base transforms and update with wind. Leaves all one InstancedMesh. Trunks curved: use TubeGeometry along CatmullRomCurve3, 5-6 palms. Need positions on island above water. Need choose positions within radius ~14, heights from island height function. Need ensure not in water. We can define fixed positions and compute y via islandHeight. Palm trunk curved. Need leaves at top. Leaves instanced mesh castShadow true, receiveShadow maybe. Trunks cast shadows. Need leaves sway. Need update matrices each frame using elapsed time. Store per-leaf base position, quaternion, scale, phase. For each leaf, compose matrix with position plus sway offset and rotation. Need all leaves one InstancedMesh. Could also add coconuts? Not necessary.

Need boat at (12,0,14), within 25 origin. Distance sqrt(144+196)=18.4. Good. Boat length ~4. Need group with hull, deck/cabin, mast, sail at least 3 meshes. Build from primitives. Need cast shadows all meshes. Boat floats y = heightAt(x,z,time)+constant offset. Pitch/roll from slope sample front/back/beside. Need orientation. Need boat group position x,z maybe drift slowly but stay within 25. Could keep fixed or drift small circular. Requirement may drift slowly. Simpler fixed at (12,14) with slight drift? If drift, update x,z and ensure within 25. Could do slow circular radius 0.8 around base, but boat position changes; heightAt uses current. Fine. But camera fixed. Need boat heading maybe oriented. Need compute pitch/roll. Use local forward vector. Boat group rotation order? Need set quaternion from yaw plus pitch/roll. Could use Euler(pitch, yaw, roll, 'YXZ')? Need sample front/back along boat forward. Boat length 4, width 1.6. Define forward local +Z? Three.js convention? We'll build hull along Z length 4. Boat group at position. Heading yaw maybe -0.6 rad. To sample front/back: forward = (sin(yaw),0,cos(yaw)) if local +Z rotated by yaw around Y: x=sin(yaw), z=cos(yaw). Right = (cos(yaw),0,-sin(yaw)). Sample hF = heightAt(x+forward.x*1.6,z+forward.z*1.6,t), hB behind. Pitch = atan2(hF-hB, 3.2)? Need sign. If front higher, boat pitches up (rotation around local X?). In Three, rotation.x positive rotates +Z toward -Y? Let's check: Euler X positive rotates Y to Z? Matrix rotation X: y' = y cos - z sin, z'= y sin + z cos. A point at +Z (0,0,1) -> (0,-sin,cos): front goes down for positive x. So to make front up when hF>hB, rotation.x negative. pitch = -atan2(hF-hB, length). Roll: right side higher -> roll? Rotation Z positive rotates +X toward +Y (x'=x cos - y sin, y'=x sin + y cos): right side (+X) goes up for positive z. So roll = atan2(hRight-hLeft, width). But with Euler order YXZ, rotations applied? We can set group.rotation.set(pitch, yaw, roll, 'YXZ')? Euler order 'YXZ' means rotation matrix R = Ry * Rx * Rz? Three Euler order 'YXZ' applies? Need not exact. Good enough. Alternatively quaternion from yaw then pitch/roll local. Use group.rotation.order='YXZ'; group.rotation.y=yaw; group.rotation.x=pitch; group.rotation.z=roll. Should look.

Height offset: hull bottom at y? Build hull with center at y=0 maybe. Group y = waterHeight + 0.35? Need hull sits in water. Hull shape: use Capsule? Could use SphereGeometry scaled? Better custom hull from LatheGeometry? Need primitives. Could use a scaled sphere half? We can create hull using `SphereGeometry(1, 24, 12, 0, Math.PI*2, 0, Math.PI/2)`? That's top hemisphere? Need boat hull. Simpler: use `CapsuleGeometry(0.65, 2.6, 8, 16)` rotated Z? Capsule along Y by default; rotate X 90 to align Z, scale y? But capsule is rounded, looks like hull. Could use `SphereGeometry(1, 24, 16)` scaled (0.8,0.45,2.0) and cut? Full ellipsoid looks like hull, with deck on top. Use lower half? A full ellipsoid with top half visible? Could use SphereGeometry with phiStart etc. Maybe create hull from `SphereGeometry(1, 32, 16, 0, Math.PI*2, Math.PI/2, Math.PI/2)` lower hemisphere? SphereGeometry parameters: radius, widthSeg, heightSeg, phiStart, phiLength, thetaStart, thetaLength. ThetaStart 0 top, thetaLength PI bottom. Lower hemisphere thetaStart=PI/2, thetaLength=PI/2. Scale (0.8,0.55,2.0). This gives bowl bottom, open top. Add deck plane/box at y=0.1. But hull open top, deck covers. Need bow shape? Ellipsoid lower half pointed at ends? scaled sphere lower half has rounded ends. Good enough. Could add a deck as flattened box or shape. Maybe use `BoxGeometry(1.4,0.12,3.6)` with bevel? No. Add cabin small box, mast cylinder, sail custom triangle/plane. At least 3 meshes. Use MeshStandardMaterial wood white etc. Need castShadow. Sail maybe `BufferGeometry` triangle, DoubleSide, slight curve? Could create sail as `PlaneGeometry(1.8,2.2,8,8)` and deform vertices to curve, rotate. But plane rectangular; could use triangle shape geometry. Use `THREE.Shape` triangle and ShapeGeometry, then position. But sail should be cloth. Could create custom BufferGeometry with vertices for triangular sail with slight billow. Need castShadow. Material MeshStandardMaterial color off-white, side DoubleSide, roughness 0.8. Add mast cylinder. Add boom maybe. Boat group.

Need ocean shader. Let's design robust GLSL.

Uniforms:
uTime float
uSunDir vec3
uDeepColor vec3
uShallowColor vec3
uSkyColor vec3
uHorizonColor vec3
uFoamColor vec3
uFogColor vec3
uFogNear float
uFogFar float
Maybe uIslandCenter vec2 (0,0), uIslandRadius.

Vertex:
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
varying float vCrest;
// wave constants maybe hardcode in GLSL. Need match JS. Use const arrays? GLSL ES 1.0 supports const arrays? Could just unroll function with 5 waves. Need same in JS. Use function waveHeight(vec2 p, float t) with constants. GLSL:
float waveHeight(vec2 p, float t) {
  float h=0.0;
  h += 0.34 * sin(dot(p, vec2(0.8,0.6))*0.18 - t*1.1 + 0.0);
...
}
Need wavelengths: k=2π/λ. Choose:
Wave1 dir normalized (0.8,0.6), wavelength 34 => k=0.1848, speed maybe 1.2 rad/s? Phase speed c=ω/k. For realistic, ω = sqrt(g*k) ~ sqrt(9.8*.185)=1.35. Use 1.25. amplitude 0.38.
Wave2 dir (-0.5,0.866), λ=21 => k=.299, ω=sqrt(9.8*.299)=1.71. amp .26.
Wave3 dir (0.95,-0.312), λ=13 => k=.483, ω=2.18. amp .16.
Wave4 dir (-0.8,-0.6), λ=8.5 => k=.739, ω=2.69. amp .09.
Wave5 dir (0.2,0.98), λ=5.2 => k=1.208, ω=3.44. amp .045. Total amp .935 crest-to-trough 1.87. Good. But grid 2.34 units, shortest wavelength 5.2 undersampled (2.2 vertices per wave) causing aliasing. Use shortest 7.5 maybe. At 256 over 600, 2.34 spacing, 7.5 has 3.2 vertices, okay but still. Could use ocean size 500? Requirement at least 400. Use 500 with 256 => 1.95 spacing. Better. Ocean 500x500. At least 400. Use 512? 500. Camera far 1000. Fog far 240. Grid 256. Shortest 8.0. Good. Use 4 waves maybe enough. At least 3. Use 5 with shortest 9.0. Total.

Let's set:
w1 A .38, dir (0.8,0.6), λ 36, k=0.1745, ω=1.30, phase 0.0
w2 A .26, dir (-0.6,0.8), λ 22, k=0.2856, ω=1.67, phase 1.7
w3 A .15, dir (0.96,-0.28), λ 14, k=0.4488, ω=2.10, phase 4.1
w4 A .09, dir (-0.8,-0.6), λ 9.5, k=0.6614, ω=2.55, phase 2.3
w5 A .05, dir (0.28,0.96), λ 7.0, k=0.8976, ω=2.97, phase 5.2
Total .93. Good.

GLSL function with constants. Could use `const vec2 dirs[5]` but GLSL ES 1.0 array constructors? `vec2 dirs[5];` not const? Simpler unroll.

`float waveHeight(vec2 p, float t) { ... }`
`vec2 waveGrad(vec2 p,float t)` analytic:
for each: phase = dot(p,dir)*k - t*omega + phase; h += A*sin(phase); grad += A*k*dir*cos(phase).
Return grad.

Vertex:
vec3 pos = position; // PlaneGeometry rotated? We'll create PlaneGeometry(500,500,256,256); rotateX(-PI/2) so position x,z and y=0. In shader, `position` after geometry rotation? If we call geometry.rotateX(-Math.PI/2), positions have x,z, y=0. Good. Use `vec2 p = position.xz;`
float h=waveHeight(p,uTime);
vec3 displaced = vec3(position.x, h, position.z);
vec4 world = modelMatrix * vec4(displaced,1.0);
vWorldPos=world.xyz;
vHeight=h;
vec2 g=waveGrad(p,uTime);
vNormal=normalize(vec3(-g.x,1.0,-g.y)); // world normal (model no rotation)
vCrest = smoothstep(0.45,0.85,h); maybe.
gl_Position = projectionMatrix * viewMatrix * world; // or modelViewMatrix * displaced.
Need `#include <common>`? Not necessary. ShaderMaterial automatically prepends built-in uniforms/attributes. Use `modelMatrix`, `viewMatrix`, `projectionMatrix`, `position`. Good.

Fragment:
varying...
uniform vec3 uSunDir; etc.
Need viewDir = normalize(cameraPosition - vWorldPos). cameraPosition built-in.
normal = normalize(vNormal). Add detail normal? Could perturb using procedural waves? We can add high-frequency normal in fragment based on world xz and time for sparkle. But must not break. Use two sine gradients small:
vec2 p = vWorldPos.xz;
float t=uTime;
vec2 detail = vec2(
  0.035*cos(p.x*1.7 + p.y*0.9 + t*2.1) + 0.02*cos(p.x*3.1 - p.y*2.2 - t*3.0),
  0.035*cos(p.y*1.9 - p.x*0.7 + t*1.7) + 0.02*cos(p.y*3.3 + p.x*1.4 + t*2.6)
);
normal = normalize(normal + vec3(-detail.x, 0.0, -detail.y)); But normal is world. Fine.
Need maybe normal.y positive.

Fresnel:
float NdotV = max(dot(normal, viewDir),0.0);
float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 5.0);
Reflection:
vec3 R = reflect(-viewDir, normal);
float skyMix = clamp(R.y*0.5+0.5,0,1); // or smoothstep
vec3 skyRef = mix(uHorizonColor, uSkyColor, smoothstep(0.0,0.6,R.y));
But R.y can negative; clamp.
Water body color based on height and maybe depth? No depth texture. Use shallow near island: distance to origin. `float shore = 1.0 - smoothstep(18.0, 30.0, length(vWorldPos.xz));` But island radius ~21; water near shore within 30. Mix deep/shallow. Also height crest lighten.
`vec3 waterCol = mix(uDeepColor, uShallowColor, clamp(shore*0.7 + (vHeight+0.9)*0.15,0,1));`
Need deep/shallow color. Add subsurface? `waterCol += uShallowColor * pow(max(vHeight,0.0),2.0)*0.2`.
Specular:
vec3 H = normalize(uSunDir + viewDir); // half vector between light and view. For Blinn-Phong, H = normalize(L+V). spec = pow(max(dot(normal,H),0), 250) * 3.0. Add broader glow pow(...,40)*0.2. Sun color warm.
`vec3 sunColor = vec3(1.0,0.85,0.65);`
`float spec = pow(max(dot(normal,H),0.0), 220.0)*2.5 + pow(...,30.0)*0.15;`
Need sun visible reflection. Good.
Foam:
Crest foam: `float crest = smoothstep(0.55,0.9,vHeight);` But vHeight max .93, threshold .55. Add noise pattern: `float foamNoise = ...` using hash/value noise. Could use simple sin combination. `float foamPattern = smoothstep(0.35,0.8, sin(p.x*2.3+t*1.3)*sin(p.y*2.7-t*1.1)*0.5+0.5);` Multiply crest. Shore foam: `float shoreDist = length(vWorldPos.xz); float shoreFoam = (1.0 - smoothstep(20.0, 24.0, shoreDist)) * smoothstep(18.0, 21.0, shoreDist)?` Hmm island radius ~21, water plane under island. Foam ring around island at radius 20-24. `float ring = smoothstep(19.0,21.0,shoreDist) * (1.0 - smoothstep(22.0,26.0,shoreDist));` Add animated. But island covers center, ring visible. Use `shoreFoam = ring * (0.5+0.5*sin(...))`. Mix foam color.
Need not overdo.

Fog:
`float dist = length(cameraPosition - vWorldPos); float fogFactor = smoothstep(uFogNear,uFogFar,dist);` mix color with uFogColor. Since scene.fog maybe FogExp2? Requirement scene.fog. Use THREE.Fog(0xbcd7e6, 80, 260). Water manual same. Sky horizon color same. Good.
Color output:
`vec3 color = mix(waterCol, skyRef, fresnel*0.85); color += sunColor*spec; color = mix(color, uFoamColor, foam*0.8); color = mix(color, uFogColor, fogFactor); gl_FragColor=vec4(color,1.0); #include <tonemapping_fragment> #include <colorspace_fragment>`
Need `#include <tonemapping_fragment>` uses `toneMapping` define? ShaderMaterial renderer injects tone mapping? It defines TONE_MAPPING? The chunk is conditional. Should work. `#include <colorspace_fragment>` uses linearToOutputTexel. Should work. Need maybe `#include <fog_fragment>` not.

Potential issue ShaderMaterial with custom fragment and `#include <colorspace_fragment>` in r170 uses `gl_FragColor = linearToOutputTexel( gl_FragColor );` fine. In r152 `colorspace_fragment`. Good.

Need sky shader. SphereGeometry(450, 32, 16) BackSide. Vertex pass world position. Fragment:
normalize(vWorldPosition) maybe sphere centered at origin; camera inside. `vec3 dir = normalize(vWorldPosition);` Since sphere centered origin. Gradient based on dir.y:
`float h = clamp(dir.y,0.0,1.0); vec3 sky = mix(uHorizonColor, uZenithColor, pow(h,0.55));` Below horizon maybe horizon color. Sun:
`float sunDot = max(dot(dir, uSunDir),0.0);`
`float disc = smoothstep(0.9993,0.9998,sunDot);` But sun angular radius ~0.5°, cos .99996. Use 0.9995. Add glow `pow(sunDot, 350.0)*0.8 + pow(sunDot, 20.0)*0.08`. Color warm.
Need visible sun. Add `gl_FragColor = vec4(sky + sunColor*(disc*4.0+glow),1.0);` Tone mapping? Include tonemapping/colorspace. But sky colors maybe >1. Use. `depthWrite:false`, `side:BackSide`, `fog:false`. Render order -1? Set `sky.renderOrder = -1`; depthTest false? If depthTest false and render first, okay. But with depthWrite false. Use `depthWrite:false`, `depthTest:false`? If depthTest false, it draws over? Render order -1 draws first, then others over. Fine. But transparent? no. Use `frustumCulled=false`. Sphere radius 450, camera far 1000.

Need sun DirectionalLight. `const sunDir = new THREE.Vector3(-0.55,0.22,-0.80).normalize();` Wait elevation 12.7°, low. Shadows long. Shadow camera ortho ±60, near 1 far 300, position sunDir*120. Target 0. Need light target added to scene. `sun.position.copy(sunDir).multiplyScalar(120);` `sun.target.position.set(0,0,0); scene.add(sun.target);`. Shadow map 2048. `sun.shadow.camera.left=-60` etc. `sun.shadow.bias=-0.0005`, normalBias 0.02. `sun.shadow.mapSize.set(2048,2048)`. `sun.castShadow=true`. Intensity maybe 3.0? With ACES tone mapping, physically correct lights? Three r155 uses physically correct by default? DirectionalLight intensity 3 okay. Hemisphere 1.2. Ambient maybe 0.2. Need good.

Tone mapping ACESFilmic, exposure 1.0. outputColorSpace = SRGBColorSpace. `renderer.shadowMap.enabled=true; type=PCFSoftShadowMap`. `renderer.setPixelRatio(Math.min(window.devicePixelRatio,2))`. Size.

Need scene.fog = new THREE.Fog(0xbcd7e6, 90, 260). But sky sphere at 450 unaffected. Water manual fog. Island standard material fog true. Good.

Need camera exact (35,12,35) lookAt(0,2,0). FOV maybe 55. Near .1 far 1000. Requirement exact position. We can set. No OrbitControls to avoid movement. Keep view. Could allow no controls. Fine.

Need island height function JS. Need ensure palms placed on island. Use deterministic pseudo-noise. Implement value noise/fbm. Need no external. Use hash function.

JS noise:
function hash2(x:number,z:number):number { const s = Math.sin(x*127.1 + z*311.7)*43758.5453; return s - Math.floor(s); }
function valueNoise(x,z) { xi=floor, zi; xf... smooth; mix. }
function fbm(x,z) { let v=0, amp=.5, freq=1; for i<4 ...}
Need deterministic. Island height:
const R=21.5;
function islandRadiusAt(angle) maybe use noise. Simpler radial with noise:
const nx = x*0.11, nz=z*0.11;
const n = fbm(nx+10, nz-4); // 0..1
const angle = Math.atan2(z,x);
const edgeMod = 0.88 + 0.18 * fbm(Math.cos(angle)*2.0+5, Math.sin(angle)*2.0+9); // 0.88-1.06
const rNorm = Math.sqrt(x*x+z*z)/(R*edgeMod);
let radial = Math.max(0, 1 - rNorm);
let h = 10.8 * Math.pow(radial, 1.75);
h += (fbm(x*0.22+3, z*0.22-7)-0.5) * 2.4 * smoothstep(0.05,0.55,radial); // ±1.2
h += (fbm(x*0.55-2,z*0.55+4)-0.5)*0.6*smoothstep(0.2,0.8,radial);
h -= 1.6 * smoothstep(0.82,1.12,rNorm); // slope into sea
// maybe small beach flatten near water? 
return h;
At center radial 1, h=10.8 + noise*... maybe 11.5. At rNorm .8 radial .2^1.75=.095*10.8=1.03 + noise .5 - 0 =1.5. At rNorm 1 radial 0, h=-1.6*smoothstep(.82,1.12,1)= -1.6*~0.75=-1.2. Good. At plane edge 23, rNorm>1.1 h=-1.6. Water at 0 covers. Island radius ~21.5*edgeMod ~19-23. Across 38-46. Good.

Need plane size maybe 50 to cover. PlaneGeometry(52,52,160,160) = 25k verts. Good. But island extends to 23, plane 26. Fine. Need edges below water. Good.

Vertex colors:
for each vertex position x,z, y = islandHeight. Set y. Color:
h = y.
slope approximate? We can compute after normals? We can first set positions, compute normals, then loop colors using normal? BufferGeometry normals available. Use normal.y to determine rock on steep slopes. For each vertex:
if h < 0.35: sand wet? color sand dark.
else if h < 1.6: sand
else if h < 2.4: mix sand/grass
else grass.
Rock if normal.y < 0.65 or h > 8.5? Peak maybe grass with rock outcrops. Use noise.
Need color objects. `const sand = new THREE.Color(0xd9c08a); const wetSand = new THREE.Color(0x9c8a63); const grass = new THREE.Color(0x3f7d2a); const darkGrass=...; const rock=...`.
Set color via `color.copy(...).lerp(...)`. Need `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));`.
Material `new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.95, metalness:0.0, flatShading:false })`.
Need maybe `map` none.

Palms: positions. Need choose 6 positions on island. Need compute height. Let's pick:
(-8, -6), (7, -9), (10, 5), (-6, 8), (0, -13), (-12, 2), maybe (4, 12). Need within radius 16. Compute islandHeight. If h < 1.2 maybe adjust? We can use fixed and likely. Need at least 5. Use 7 palms for lush. Leaves 7 per palm =49. Good.

Palm trunk curved. Function createPalm(x,z,scale,phase):
baseY = islandHeight(x,z); if baseY < 0.8 maybe baseY=0.8? But should be on island. Use.
height = 4.5 + random*1.5 (scale). Curve: points from base to top with lean. Use CatmullRomCurve3:
p0=(x, baseY-0.2, z)
p1=(x+leanX*0.2, baseY+height*0.35, z+leanZ*0.2)
p2=(x+leanX*0.6, baseY+height*0.7, z+leanZ*0.6)
p3=(x+leanX, baseY+height, z+leanZ)
TubeGeometry(curve, 12, 0.12*scale, 6, false). Material trunk brown. Mesh cast/receive. Add maybe rings? Not necessary.
Crown position = top. Leaves instanced. Need leaf geometry. Create a leaf blade along +Y? We need orient. Let's define leaf geometry in local space with base at origin extending along +Y? Then instance matrix rotates. Easier: leaf geometry extends along +X from 0 to length, width in Z, slight curve in Y. Then instance quaternion rotates around Y and tilts. But for palm crown, leaves radiate outward and droop. We can create geometry along +X, base at origin, length 2.2, width .35, curved downward. Then for each leaf, position at crown, rotation yaw angle, pitch downward. Matrix compose with quaternion from Euler(0, yaw, droop?) Need local +X direction. If rotate around Y by yaw, leaf extends in XZ. Droop: rotate around Z? For +X, rotation around Z negative tilts down? Rotation Z positive rotates +X toward +Y (up); negative down. So quaternion Euler(0, yaw, -droop) with order YXZ? Could use `new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, -droop, 'YXZ'))`. But Euler order YXZ applies? Fine. Need sway update: add small rotation around local? Simpler update quaternion each frame with yaw + sin(t+phase)*0.08, droop + sin(...)*0.05, and position slight. Need store base yaw, droop, phase, scale, crown position. For each leaf compose matrix. Use dummy Object3D to compose. Set `dummy.position.copy(basePos); dummy.quaternion.copy(q); dummy.scale.setScalar(scale); dummy.updateMatrix(); leaves.setMatrixAt(i,dummy.matrix);`. Need leaves.instanceMatrix.needsUpdate=true. Set `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)`.
Leaf geometry: custom BufferGeometry with vertices along X. Let's create segments=6, length=2.4, width function sin(pi*t)^0.7 * 0.38, y curve = -0.35*t^2 maybe droop built in. For each segment i 0..segments, t=i/segments, x=t*length, halfWidth = width * sin(pi*t)^0.6? At base t=0 width 0, tip 0. Add center ridge y = 0.08*sin(pi*t) - 0.25*t*t? Need leaf blade. Vertices left/right at z ±halfWidth, y = curve. Indices two triangles per segment. Normals compute. Material DoubleSide, color green, roughness .8. Could add slight color variation per instance? InstancedMesh supports instanceColor. We can setColorAt with variations. Need material vertexColors? For instanceColor, material uses instanceColor automatically if set. MeshStandardMaterial supports. We can setColorAt. Good. But all leaves one InstancedMesh. `leaves.instanceColor!.needsUpdate = true` after. Need type. Use `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;`.

Need leaf count at least 30. 7 palms * 8 =56. Good.

Need boat. Let's design detailed.

Boat group:
- hull: lower hemisphere sphere scaled. `new THREE.SphereGeometry(1, 32, 16, 0, Math.PI*2, Math.PI/2, Math.PI/2)` lower half. Scale (0.75,0.55,2.0). Position y=0.0? Lower hemisphere extends y from 0 to -1 scaled -0.55. Group y water+0.45 means bottom -0.1 below water, deck at 0.45 above. Good. Material wood dark? Hull white with blue stripe? Could add second mesh stripe? At least 3. Use hull material `MeshStandardMaterial({color:0xf2efe6, roughness:0.45, metalness:0.05})`. Add a thin box rub rail? Maybe.
- deck: `BoxGeometry(1.35,0.12,3.6)` at y=0.02. But box rectangular, hull ellipsoid. Could use `CylinderGeometry`? Maybe deck shape via `Shape` extrude? Simpler box with bevel? Use `BoxGeometry(1.3,0.1,3.4)` and scale? Fine. Material teak `0x8b5a2b`.
- cabin: small box `BoxGeometry(0.9,0.55,1.1)` at y=0.35,z=-0.5. White. Add roof? Could be one mesh. Maybe cabin with windows? Not necessary but visual. Add windshield as dark box? More meshes okay.
- mast: `CylinderGeometry(0.045,0.06,3.2,8)` at y=1.7,z=0.2. Material wood.
- sail: custom triangle. Need at least 3 meshes; we have many. Sail geometry: vertices (0,0,0), (0,2.6,0), (1.7,0.2,0.1)? Need plane in XY, at mast. Could create BufferGeometry with positions for triangle and slight curve. Maybe use `PlaneGeometry(1.8,2.4,8,8)` and deform to triangle? Simpler custom triangle with 3 vertices, but flat. Add slight billow by subdividing. Let's create a triangular sail with 4x4 grid? Could use `THREE.Shape` with moveTo(0,0), lineTo(0,2.6), quadraticCurveTo(1.2,1.4,1.8,0.1), lineTo(0,0). ShapeGeometry. Then position at mast, rotate? ShapeGeometry lies XY plane. Sail should be vertical, plane XY, at z maybe 0.05. Position x=0.05,y=0.4,z=0.2. Material DoubleSide. Add slight rotation y? It will be visible from camera? Camera at +x,+z, boat at (12,14), sail plane XY normal +Z, camera from +z sees. Good. Could add a curved sail by modifying vertices z based on x,y. ShapeGeometry vertices; loop positions, z = 0.15 * sin(...). But shape geometry has vertices. Do.
- boom: cylinder along X? Could add.
- maybe flag. Not needed.
Need all meshes castShadow. Traverse group and set castShadow true, receiveShadow true maybe. Boat group itself no.

Boat update:
const boatBase = new THREE.Vector3(12,0,14); maybe drift:
const t = ocean.time();
const drift = 0.6;
const bx = 12 + Math.sin(t*0.03)*0.8;
const bz = 14 + Math.cos(t*0.025)*0.6;
Distance max ~19.2 <25. Good.
yaw = -0.65 + Math.sin(t*0.02)*0.05 maybe.
height = oceanHeight(bx,bz,t)
boat.position.set(bx, height + 0.42, bz)
Sample:
forward = (sin(yaw), cos(yaw)) (x,z)
right = (cos(yaw), -sin(yaw))
halfL=1.6, halfW=0.65
hF=heightAt(bx+forward.x*halfL, bz+forward.z*halfL,t)
hB=...
hR=heightAt(bx+right.x*halfW,...)
hL=...
pitch = -Math.atan2(hF-hB, halfL*2) maybe clamp.
roll = Math.atan2(hR-hL, halfW*2)
Need maybe add wave slope smoothing? Direct. Could clamp ±0.25. Boat rotation order YXZ. `boat.rotation.set(pitch, yaw, roll, 'YXZ')`? Euler.set(x,y,z,order). Good. But note pitch sign. Fine.
Need boat stays within 25. yes.

Ocean time: use clock elapsed. `const clock = new THREE.Clock();` In animate, `const dt = clock.getDelta(); const elapsed = clock.elapsedTime;` But `getDelta` updates elapsedTime. Use `const t = clock.getElapsedTime()`? If call getDelta then elapsedTime updated. Use `const dt = clock.getDelta(); const t = clock.elapsedTime;` In three Clock, elapsedTime property public. Or maintain `let waveTime=0; waveTime += dt;` and set uniform. `time()` returns waveTime. Need first frame. Use renderer.setAnimationLoop. In loop:
const dt = Math.min(clock.getDelta(), 0.05);
waveTime += dt;
oceanUniforms.uTime.value = waveTime;
updateBoat(waveTime);
updateLeaves(waveTime);
renderer.render(scene,camera);
if (!ready) { (window as any).__ready = true; ready=true; }
Need first frame rendered. Good. But setAnimationLoop callback first call. Fine.

Need expose __ocean with heightAt and time. `heightAt` uses same wave function. time returns waveTime. Need shader uses uTime. Good. Need perhaps `window.__ocean = { heightAt: oceanHeightAt, time: () => waveTime }`. Type any.

Need ocean mesh. PlaneGeometry(500,500,256,256); rotateX(-PI/2). ShaderMaterial. Need `side: THREE.DoubleSide`? Water viewed from above only; FrontSide after rotation? PlaneGeometry default normal +Z; rotateX(-90) normal +Y? Let's verify rotateX(-PI/2): normal (0,0,1) -> (0,1,0)? Rotation X -90: y'= y cos - z sin = 0 -1*(-1)=1, z'= y sin + z cos=0. Yes normal +Y. FrontSide visible from above. Good. Could DoubleSide for underwater? Not needed. Use FrontSide.

Need water receive shadows? ShaderMaterial custom doesn't receive. Requirement only island receives, boat casts. Fine.

Need shadows on island from palms/boat? Boat far from island maybe shadow not on island. Palms cast on island. Directional shadow camera covers island and boat. Ortho ±60. Light position sunDir*120, target 0. Shadow camera near 1 far 300. The boat at (12,14) within. Good.

Need island mesh castShadow true and receiveShadow true. But if island casts shadow on itself, okay. Water no receive. Palms cast. Leaves cast. Trunks cast. Boat cast.

Need renderer physically correct? In r155 `useLegacyLights` removed? Not needed. Set `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputColorSpace = THREE.SRGBColorSpace;`. `renderer.shadowMap.type = THREE.PCFSoftShadowMap`.

Need maybe `scene.background` not needed due sky. But set maybe color. Sky sphere.

Need fog. `scene.fog = new THREE.Fog(0xbcd7e6, 70, 240);` But sky horizon color maybe 0xbcd7e6. Water uFogColor same. Island far? Camera distance to island ~50, no fog much. Ocean far fades. Good.

Need sky colors. Use uniforms:
uZenithColor = new THREE.Color(0x2a6fb0) maybe deep blue.
uHorizonColor = new THREE.Color(0xcfe6f2)
uSunColor = new THREE.Color(0xffe0b0)
uSunDir.
Sky shader gradient. Need sun disc visible. SunDir low. Sky sphere radius 450. Camera far 1000. Good.

Need sun light color warm `0xfff1d0`, intensity 3.2. Hemisphere sky `0x9fc7e8`, ground `0x4a5a3a`, intensity 1.1. Ambient maybe 0.15. With ACES, might be bright. Tune.

Need ocean colors. Deep `0x052a3a`, shallow `0x0e8f8f`, sky reflection `0x9fd4e8`, horizon `0xcfe6f2`, foam `0xeaf7f5`. Sun specular.

Need water shader compile. Let's write carefully.

Vertex shader:
```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormal;
varying float vHeight;
varying float vCrest;

float waveHeight(vec2 p, float t) {
    float h = 0.0;
    h += 0.38 * sin(dot(p, vec2(0.8, 0.6)) * 0.1745 - t * 1.30 + 0.0);
    h += 0.26 * sin(dot(p, vec2(-0.6, 0.8)) * 0.2856 - t * 1.67 + 1.7);
    h += 0.15 * sin(dot(p, vec2(0.96, -0.28)) * 0.4488 - t * 2.10 + 4.1);
    h += 0.09 * sin(dot(p, vec2(-0.8, -0.6)) * 0.6614 - t * 2.55 + 2.3);
    h += 0.05 * sin(dot(p, vec2(0.28, 0.96)) * 0.8976 - t * 2.97 + 5.2);
    return h;
}
vec2 waveGrad(vec2 p, float t) {
    vec2 g = vec2(0.0);
    float ph;
    ph = dot(p, vec2(0.8,0.6))*0.1745 - t*1.30 + 0.0;
    g += 0.38*0.1745*vec2(0.8,0.6)*cos(ph);
...
    return g;
}
void main() {
    vec2 p = position.xz;
    float h = waveHeight(p, uTime);
    vec3 displaced = vec3(position.x, h, position.z);
    vec4 world = modelMatrix * vec4(displaced,1.0);
    vWorldPos = world.xyz;
    vHeight = h;
    vec2 grad = waveGrad(p,uTime);
    vNormal = normalize(vec3(-grad.x, 1.0, -grad.y));
    vCrest = smoothstep(0.45, 0.9, h);
    gl_Position = projectionMatrix * viewMatrix * world;
}
```
Need if modelMatrix identity. Fine.

Fragment:
```
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSkyColor;
uniform vec3 uHorizonColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
varying...
float hash21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
void main(){
 vec3 N = normalize(vNormal);
 vec2 p = vWorldPos.xz;
 float t = uTime;
 // detail
 float d1 = cos(p.x*1.7 + p.y*0.9 + t*2.1);
 ...
 N = normalize(N + vec3(-0.035*d1 -0.02*d3, 0.0, -0.035*d2 -0.02*d4));
 vec3 V = normalize(cameraPosition - vWorldPos);
 float NdotV = clamp(dot(N,V),0.0,1.0);
 float fresnel = 0.02 + 0.98*pow(1.0-NdotV,5.0);
 vec3 R = reflect(-V,N);
 float skyT = clamp(R.y*0.5+0.5,0.0,1.0); // maybe smoothstep
 vec3 skyRef = mix(uHorizonColor, uSkyColor, smoothstep(0.0,0.65,R.y));
 float shore = 1.0 - smoothstep(17.0, 30.0, length(p));
 float shallowMix = clamp(shore*0.75 + (vHeight+0.9)*0.18,0.0,1.0);
 vec3 water = mix(uDeepColor, uShallowColor, shallowMix);
 // subsurface glow
 water += uShallowColor * pow(max(vHeight,0.0),2.0)*0.25;
 vec3 color = mix(water, skyRef, fresnel*0.9);
 vec3 H = normalize(uSunDir + V);
 float spec = pow(max(dot(N,H),0.0), 260.0)*3.0 + pow(max(dot(N,H),0.0), 28.0)*0.18;
 color += vec3(1.0,0.82,0.58)*spec;
 // foam
 float crestFoam = smoothstep(0.52,0.88,vHeight);
 float n = sin(p.x*2.1 + t*1.3)*sin(p.y*2.7 - t*1.1);
 float foamPattern = smoothstep(0.15,0.85, n*0.5+0.5);
 float crest = crestFoam * (0.35+0.65*foamPattern);
 float r = length(p);
 float ring = smoothstep(18.5,20.5,r) * (1.0 - smoothstep(22.0,26.0,r));
 float shoreFoam = ring * (0.45 + 0.55*sin(r*2.5 - t*2.0)*0.5+0.5?) 
```
Need parentheses. `float shoreFoam = ring * (0.45 + 0.55 * (0.5 + 0.5*sin(r*2.2 - t*1.8)));`
`float foam = clamp(crest + shoreFoam*0.8,0.0,1.0);`
`color = mix(color, uFoamColor, foam*0.75);`
Fog:
`float dist = distance(cameraPosition, vWorldPos); float fogF = smoothstep(uFogNear,uFogFar,dist); color = mix(color,uFogColor,fogF);`
Maybe add distance fade to horizon. Good.
`gl_FragColor=vec4(color,1.0);`
`#include <tonemapping_fragment>`
`#include <colorspace_fragment>`
Need `#include` directives at line start. Fine.

Potential issue `cameraPosition` in ShaderMaterial fragment is built-in uniform? Yes WebGLProgram adds `uniform vec3 cameraPosition;` for all? I think ShaderMaterial gets cameraPosition built-in. In ShaderMaterial, built-in uniforms include cameraPosition. Yes.

Need water plane 500, camera far 1000. Sky sphere radius 450. Ocean extends 250 from origin. Camera at 50 distance, far ocean edge distance ~300. Fog far 240. Good. Sky sphere at 450, camera far 1000. Horizon: ocean plane ends at 250, sky sphere behind. Fog blends. Good.

Need island height and geometry. Let's implement.

```
function smoothstep(edge0, edge1, x) { const t = Math.min(1, Math.max(0, (x-edge0)/(edge1-edge0))); return t*t*(3-2*t); }
function hash2(x,z) { const s = Math.sin(x*127.1 + z*311.7)*43758.5453123; return s - Math.floor(s); }
function valueNoise(x,z) { ... }
function fbm(x,z) { let v=0, a=0.5, f=1; for (let i=0;i<4;i++){ v += a*valueNoise(x*f,z*f); f*=2.03; a*=0.5;} return v; } // range ~0..0.9375
```
Island height uses fbm. Need deterministic.

```
const ISLAND_RADIUS = 21.5;
function islandHeightAt(x,z) {
 const r = Math.hypot(x,z);
 const angle = Math.atan2(z,x);
 const edgeNoise = fbm(Math.cos(angle)*2.3+7.1, Math.sin(angle)*2.3-3.7);
 const edge = ISLAND_RADIUS * (0.88 + 0.18*edgeNoise);
 const rn = r / edge;
 const radial = Math.max(0, 1 - rn);
 let h = 10.8 * Math.pow(radial, 1.75);
 const detail = fbm(x*0.22+3.2, z*0.22-7.4) - 0.5;
 h += detail * 2.6 * smoothstep(0.04,0.55,radial);
 h += (fbm(x*0.55-2.1,z*0.55+4.8)-0.5)*0.7*smoothstep(0.15,0.75,radial);
 h -= 1.7 * smoothstep(0.82,1.12,rn);
 return h;
}
```
At center h ~10.8 + detail*2.6 maybe 9.5-12.1. Good. Peak 5-15. At r=0, edgeNoise angle undefined? atan2(0,0)=0, fine. radial 1. Good.

Geometry:
```
const islandGeo = new THREE.PlaneGeometry(52,52,160,160);
islandGeo.rotateX(-Math.PI/2);
const pos = islandGeo.attributes.position;
for i: x=pos.getX(i); z=pos.getZ(i); y=islandHeightAt(x,z); pos.setY(i,y);
islandGeo.computeVertexNormals();
const colors = new Float32Array(count*3);
const normal = islandGeo.attributes.normal;
for i: ...
```
Need color based on h and normal.y. Use temp Color. `const c = new THREE.Color();`
```
const sand = new THREE.Color(0xd8c08a);
const wetSand = new THREE.Color(0x9b8a63);
const grass = new THREE.Color(0x3f7a2a);
const darkGrass = new THREE.Color(0x2b5a1e);
const rock = new THREE.Color(0x5b554c);
...
if (h < 0.25) c.copy(wetSand);
else if (h < 1.5) c.copy(sand).lerp(wetSand, smoothstep(0.2,1.4,h)? maybe)
...
```
Need color values linear. Use Color objects. For each vertex:
```
const nY = normal.getY(i);
const slope = 1.0 - nY;
if (h < 0.35) c.copy(wetSand);
else if (h < 1.7) c.copy(sand);
else if (h < 2.6) c.copy(sand).lerp(grass, smoothstep(1.7,2.6,h));
else c.copy(grass).lerp(darkGrass, fbm(x*.4,z*.4));
if (slope > 0.35 || h > 8.5) c.lerp(rock, smoothstep(0.3,0.65,slope)*0.8 + smoothstep(8.5,11.5,h)*0.4);
```
Need clamp. Add color variation with noise. `c.multiplyScalar(0.9+0.2*fbm(...))` but can exceed. Fine.
Set `colors[i*3]=c.r` etc.
`islandGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));`
Need `islandGeo.computeVertexNormals()` after displacement before colors. Good.
Mesh position y=0. `island.receiveShadow=true; castShadow=true;`.
Maybe add a slightly larger underwater skirt? Plane edges below water. Good.

Need ensure island visible above water. At center 10.8. Camera at y12 looking at y2, sees. Good.

Need palms positions. Need compute base y. Use fixed positions maybe:
```
const palmSpots = [
 [-8.5,-6.5,1.0,0.3],
 [7.5,-9.0,0.9,1.7],
 [10.5,4.5,1.05,3.1],
 [-6.0,8.5,0.95,4.4],
 [0.5,-13.0,0.85,2.2],
 [-12.0,1.5,0.9,5.3],
 [3.5,12.0,0.8,0.9]
];
```
Need check heights. Use islandHeightAt. At (10.5,4.5) r=11.4, edge ~21, rn .54 radial .46^1.75=.25*10.8=2.7 + noise. Good. At (0.5,-13) r13, h maybe 2.0. Good. At (-12,1.5) r12.1 h 3.2. Good. At (3.5,12) r12.5 h 3.0. All above. Good. At (-8.5,-6.5) r10.7 h 4.0. Good.

Palm trunk height 4.5-6.0. Leaves at top y base+height. Island peak 10, palms on slopes 3-5, top 8-11. Good.

Need create leaf instanced mesh after collecting leaf transforms. Need all leaves one InstancedMesh. We can create arrays of leaf data first, then InstancedMesh count. Or create max count and set. Need count known. 7*8=56. Create `const leavesPerPalm=8; const leafCount=palmSpots.length*leavesPerPalm;`.
Leaf data type:
```
interface LeafData { position: THREE.Vector3; yaw: number; droop: number; scale: number; phase: number; }
```
Need base position crown plus small offset. For each palm, crown = top. For j:
yaw = j/leavesPerPalm * Math.PI*2 + phase + random*0.2
droop = 0.25 + (j%3)*0.12 + random*0.1 (radians downward)
scale = 0.85 + random*0.3
position = crown + (0,0.05,0)
Maybe two layers? 8 leaves enough. Could add 10 per palm for 70. At least 30. Use 9 per palm =63. Good.
Need leaf geometry length 2.4, scale. Crown radius. Leaves radiate. Good.

Sway update:
```
const dummy = new THREE.Object3D();
const q = new THREE.Quaternion();
const e = new THREE.Euler();
function updateLeaves(t:number) {
 for i...
   const sway = Math.sin(t*1.6 + d.phase)*0.09 + Math.sin(t*2.7+d.phase*1.7)*0.035;
   const yaw = d.yaw + sway*0.6;
   const droop = d.droop + Math.sin(t*1.9+d.phase*0.8)*0.06;
   e.set(0, yaw, -droop, 'YXZ'); // maybe order
   q.setFromEuler(e);
   dummy.position.copy(d.position);
   dummy.position.x += Math.sin(t*1.3+d.phase)*0.04;
   dummy.position.z += Math.cos(t*1.1+d.phase)*0.04;
   dummy.quaternion.copy(q);
   dummy.scale.setScalar(d.scale);
   dummy.updateMatrix();
   leaves.setMatrixAt(i,dummy.matrix);
 }
 leaves.instanceMatrix.needsUpdate = true;
}
```
Need leaves castShadow. `leaves.castShadow=true; leaves.receiveShadow=true;`.
Potential issue leaf geometry base at origin extends +X; position at crown. Good.

Need create leaf geometry:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const segments=8;
 const positions:number[]=[]; const indices:number[]=[];
 for (let i=0;i<=segments;i++){
   const t=i/segments;
   const x=t*2.5;
   const w=0.38*Math.pow(Math.sin(Math.PI*t),0.65);
   const y=0.12*Math.sin(Math.PI*t) - 0.35*t*t;
   positions.push(x, y, -w, x, y, w); // two vertices
 }
 for i<segments: a=i*2, b=a+1, c=a+2, d=a+3; indices.push(a,c,b, b,c,d)? Need orientation. DoubleSide so okay.
 geometry.setAttribute...
 computeVertexNormals
}
```
Need leaf blade maybe too flat. Add central ridge? Could have 3 vertices per segment (left, center raised, right) for fold. More realistic. Let's do 3 vertices per segment: z=-w, y; z=0, y+0.06; z=w,y. Indices for two quads. But more complex. 2 vertices fine with DoubleSide. Add slight curve. Normals.

Need palm trunk material maybe `MeshStandardMaterial({color:0x6b4a2f, roughness:0.9})`. Add rings? Could create small torus rings? Not necessary. Curved trunk enough. Maybe add a second mesh for trunk? Tube. Good.

Need add a few rocks? Not required. Could add some beach rocks for visual. But time. Maybe add 5 dodecahedron rocks on island, cast shadows. But not necessary. Could enhance. Need performance fine. But task asks realistic good-looking. Add some rocks maybe. But focus requirements. Could add a small dock? No.

Need boat sail. Let's implement.

Boat creation:
```
const boat = new THREE.Group();
boat.name='Boat';
const hullMat = new THREE.MeshStandardMaterial({color:0xf4f1e8, roughness:0.4, metalness:0.05});
const hullGeo = new THREE.SphereGeometry(1, 32, 16, 0, Math.PI*2, Math.PI/2, Math.PI/2);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.scale.set(0.78,0.55,2.05);
hull.position.y=0.02;
boat.add(hull);
```
But lower hemisphere open top at y=0, scaled y .55, bottom -0.55. Group y water+0.45 => bottom -0.1, waterline. Deck at y=0.03. Good.
Deck: `BoxGeometry(1.35,0.1,3.5)` at y=0.03. But box corners extend beyond hull at ends? Hull x radius .78, deck half width .675, okay; z half 1.75 vs hull 2.05, okay. Good.
Cabin: `BoxGeometry(0.85,0.5,1.0)` at (0,0.33,-0.55). White. Add roof maybe `BoxGeometry(0.95,0.08,1.1)` at y=0.62. Another mesh. Windows: `BoxGeometry(0.86,0.18,0.02)` dark at front? Could add. But all cast.
Mast: `CylinderGeometry(0.045,0.06,3.0,8)` at (0,1.55,0.35). Actually deck y .03, mast center y 1.55 height 3 => bottom .05 top 3.05. Good.
Boom: cylinder radius .035 length 1.8, rotate Z 90? Cylinder along Y; rotate Z PI/2 to align X. Position (0.9,0.55,0.35)? Hmm sail. Could skip.
Sail: Shape:
```
const sailShape = new THREE.Shape();
sailShape.moveTo(0,0);
sailShape.lineTo(0,2.5);
sailShape.quadraticCurveTo(1.1,1.5,1.75,0.08);
sailShape.lineTo(0,0);
const sailGeo = new THREE.ShapeGeometry(sailShape, 12);
const pos = sailGeo.attributes.position;
for i: x=pos.getX(i); y=pos.getY(i); pos.setZ(i, 0.12*Math.sin((x/1.75)*Math.PI)*Math.sin((y/2.5)*Math.PI)); 
sailGeo.computeVertexNormals();
const sail = new THREE.Mesh(sailGeo, new THREE.MeshStandardMaterial({color:0xfff7e6, roughness:0.85, side:THREE.DoubleSide}));
sail.position.set(0.06,0.45,0.38);
boat.add(sail);
```
ShapeGeometry lies XY, normal +Z. Position z .38, camera from +z sees. Mast at z .35, sail slightly in front. Good. Sail extends x 0..1.75, y 0..2.5. At x=0 along mast. Good.
Maybe add a small flag at mast top: triangle. Not needed.
Need all meshes cast shadows. `boat.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow=true; obj.receiveShadow=true; } });` Type guard. In TS strict, `(obj as THREE.Mesh).isMesh` okay. Or `if (obj instanceof THREE.Mesh)`. Use instanceof. `obj.castShadow = true; obj.receiveShadow = true;`.
Need boat scale? Hull length 4.1 (z radius 2.05*2=4.1). Good.

Need update boat orientation. Use `boat.rotation.order = 'YXZ';` set once. In update `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Euler.set signature (x,y,z,order?) yes. But if order already, can set x,y,z. Use `boat.rotation.set(pitch, yaw, roll);` with order set. Good.

Need heightAt JS exactly match shader. Implement:
```
const WAVES = [
 {amp:0.38, dx:0.8, dz:0.6, k:0.1745, omega:1.30, phase:0.0},
 ...
];
function oceanHeightAt(x,z,t) {
 let h=0;
 for (const w of WAVES) h += w.amp * Math.sin((x*w.dx + z*w.dz)*w.k - t*w.omega + w.phase);
 return h;
}
```
Need directions normalized? (0.8,0.6) length 1. (-0.6,0.8) length 1. (0.96,-0.28) length 1.0? sqrt(.9216+.0784)=1. (-0.8,-0.6) 1. (0.28,0.96) sqrt(.0784+.9216)=1. Good.
Shader uses same constants. Need ensure `dot(p, vec2(0.8,0.6))*0.1745` equals `(x*0.8+z*0.6)*0.1745`. Yes.
Need time() returns waveTime. Good.

Need set ocean uniform uTime. `const oceanUniforms = { uTime:{value:0}, ... }`. ShaderMaterial uniforms type. Need `new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader, fragmentShader, side: THREE.FrontSide })`.
Need maybe `transparent:false`, `depthWrite:true`.

Need sky shader uniforms. Could share colors. Need `uSunDir` value same Vector3. `uSunDir` normalized. Need sun light direction. Use `const sunDirection = new THREE.Vector3(-0.55, 0.22, -0.80).normalize();` Wait length sqrt(.3025+.0484+.64)=sqrt(.9909)=.995. normalized. Elevation asin(.22)=12.7. Good. Camera forward dot? normalized sun (-.552,.221,-.803). forward (-.69,-.2,-.69). dot=.381-.044+.554=.891 angle 27°. Vertical difference: sun elevation 12.7, camera pitch down 11.5 => 24.2°, vertical half FOV 27.5 if fov55. Visible near top. Horizontal angle? Need compute. Camera forward horizontal (-.707,-.707). Sun horizontal (-.552,-.803) normalized horizontal length .975, angle between horizontal: dot .390+.568=.958, angle 16.6°. Within horizontal half ~41. So visible upper-left-ish. Good. Sun visible. Light from front-left, island front side? Sun x,z negative, camera at positive, so backlight. But sun elevation low. Island may be mostly shadowed on camera side. Hemisphere fill 1.2 and ambient. Could be okay, but maybe too dark. Could increase hemisphere. Or choose sun with positive x? But visible? Maybe sun at (-0.2,0.35,-0.91) more front, still backlight. Hmm. Could cheat by adding a second fill directional light from camera side without shadows. Requirement sun DirectionalLight; can add fill directional. Add `const fill = new THREE.DirectionalLight(0xbfe3ff, 0.8); fill.position.set(30,20,30);` no shadows. This lights front. Good. Hemisphere too. That will make island visible. Sun still visible. Good.

Need shadow camera. Sun low, shadow camera ortho ±60. Light position sunDir*120 = (-66,26,-96). Distance 120. Shadow camera near 1 far 300. Ortho left/right ±60 top/bottom ±60. But shadow camera orientation looks at target. The ortho frustum covers 120x120 around target, enough island 50 and boat at 18. Good. Map 2048. `sun.shadow.camera.near=1; far=300;` `sun.shadow.bias=-0.0004; normalBias=0.03;`.
Need `sun.shadow.camera.updateProjectionMatrix()` maybe after setting. Do.

Need renderer append canvas. `document.body.appendChild(renderer.domElement);` CSS? Page no other HTML. Could set canvas style display block. `renderer.domElement.style.display='block';`. Body margin? Not necessary. But canvas fills window via setSize. Good.

Need resize:
```
function onResize(){ camera.aspect=window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth,window.innerHeight); renderer.setPixelRatio(Math.min(window.devicePixelRatio,2)); }
window.addEventListener('resize', onResize);
```
Set pixel ratio before size? either.

Need animation loop. Use `renderer.setAnimationLoop(animate);` animate signature `(time: number) => void`? setAnimationLoop callback receives time in ms? In three, `setAnimationLoop(callback)` callback gets time, frame. We can ignore and use clock. Use `const clock = new THREE.Clock();` `let waveTime=0; let ready=false;`
```
function animate() {
 const dt = Math.min(clock.getDelta(), 0.05);
 waveTime += dt;
 oceanUniforms.uTime.value = waveTime;
 updateBoat(waveTime);
 updateLeaves(waveTime);
 renderer.render(scene,camera);
 if (!ready) { ready=true; (window as any).__ready=true; }
}
```
Need first frame ready after render. Good.
Potential issue clock.getDelta first call large? Clock starts on first getDelta, returns 0. Fine.
Need if tab hidden dt clamp. Good.

Need update leaves every frame. `leaves.instanceMatrix.needsUpdate = true;` after loop. Good.

Need expose:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sun = sun;
(window as any).__island = island;
(window as any).__boat = boat;
(window as any).__leaves = leaves;
(window as any).__ocean = { heightAt: oceanHeightAt, time: () => waveTime };
```
Need maybe expose after creation. Good.

Need compile strict. Check types.

Potential TS issues:
- `THREE.ShaderMaterial` uniforms type `Record<string, THREE.IUniform>`; our object values `{ value: ... }` okay.
- `geometry.attributes.position` type `BufferAttribute | InterleavedBufferAttribute`; methods getX etc exist. `setY` exists. Good.
- `geometry.attributes.normal` maybe undefined? After computeVertexNormals, but TS type `BufferAttribute | InterleavedBufferAttribute`. Need non-null assertion `const normals = islandGeo.getAttribute('normal') as THREE.BufferAttribute;` Use `getAttribute` returns BufferAttribute | InterleavedBufferAttribute. Methods getY. Fine.
- `new THREE.Float32BufferAttribute(colors, 3)` okay.
- `leaves.instanceColor` property exists? InstancedMesh has `instanceColor: InstancedBufferAttribute | null`. Good.
- `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` okay.
- `dummy.quaternion.copy(q);` okay.
- `new THREE.Euler(0, yaw, -droop, 'YXZ')` constructor order type `EulerOrder`; string literal accepted? Type is `EulerOrder` union includes 'YXZ'. Good.
- `boat.rotation.set(pitch, yaw, roll);` okay.
- `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) ...})`.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` exists.
- `renderer.toneMapping = THREE.ACESFilmicToneMapping;`.
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`.
- `sun.shadow.mapSize.set(2048,2048);` okay.
- `sun.shadow.camera` type OrthographicCamera? DirectionalLightShadow camera is OrthographicCamera. Properties left etc. Good.
- `scene.fog = new THREE.Fog(0xbcd7e6, 70, 240);`.
- `sky.material` ShaderMaterial. Need maybe `sky.frustumCulled=false`.
- `new THREE.SphereGeometry(450, 32, 16)` okay.
- `const sky = new THREE.Mesh(skyGeo, skyMat);` material side BackSide. `depthWrite:false`, `depthTest:false`? If depthTest false, sky draws over? Render order -1 and depthTest false means it draws first, then others with depth test. Since depth buffer initially cleared, sky writes no depth, others draw. Good. But if sky renderOrder -1, it draws before opaque? Three sorts opaque by renderOrder then material/depth. Yes. Use `sky.renderOrder = -1;`. If depthTest false, it will draw regardless but first. Good. Alternatively depthWrite false, depthTest true, sphere at far, works. Use depthWrite false, depthTest true? Sphere radius 450, camera far 1000, depth ~450. Other objects closer, pass. Fine. Use depthWrite:false. No need depthTest false. But sky sphere is BackSide, camera inside, depth of backfaces at 450. Good. Use `fog:false`.
- ShaderMaterial `fog:false` property? Material has fog boolean. Set `fog:false`.
- `skyMat.toneMapped` default true. Include chunks. Good.

Potential issue `#include <colorspace_fragment>` in ShaderMaterial with WebGL2? Three uses GLSL3? ShaderMaterial default GLSL1, but WebGL2 renderer compiles with GLSL3? Three prepends. `gl_FragColor` works. Good.

Need sky shader with `varying vec3 vWorldPosition;` vertex:
```
varying vec3 vWorldPosition;
void main(){
 vec4 world = modelMatrix * vec4(position,1.0);
 vWorldPosition = world.xyz;
 gl_Position = projectionMatrix * viewMatrix * world;
}
```
Since sphere centered at origin. If camera moves? fixed. Good.
Fragment:
```
uniform vec3 uSunDir; ...
varying vec3 vWorldPosition;
void main(){
 vec3 dir = normalize(vWorldPosition);
 float h = clamp(dir.y, 0.0, 1.0);
 vec3 sky = mix(uHorizonColor, uZenithColor, pow(h, 0.55));
 // below horizon
 if (dir.y < 0.0) sky = mix(uHorizonColor, uHorizonColor*0.85, clamp(-dir.y*3.0,0.0,1.0));
 float sunDot = max(dot(dir, uSunDir), 0.0);
 float disc = smoothstep(0.9994, 0.9998, sunDot);
 float glow = pow(sunDot, 180.0)*0.55 + pow(sunDot, 12.0)*0.06;
 vec3 col = sky + uSunColor * (disc*5.0 + glow);
 gl_FragColor = vec4(col,1.0);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
```
Need `uSunColor` maybe >1? Color values 0..1. disc*5. Tone map. Good.
Sun disc smoothstep threshold: sun angular radius. `sunDot` for center 1. For 0.5° radius cos .99996. Use 0.9995 to 0.9999. Good. Visible.
Need sky gradient horizon. Good.

Potential issue `pow(h,0.55)` with h=0 okay. `pow(sunDot,180)` okay.

Need water fragment normal detail. Use `vWorldPos` world. `p = vWorldPos.xz`. Good.

Need water height at undisplaced position. Vertex uses position.xz before displacement. JS heightAt same. Good.

Need boat height uses heightAt at boat x,z. Good.

Need boat pitch/roll sample. Need ensure boat y constant offset. `const BOAT_OFFSET = 0.42;`. Requirement y = heightAt + constant offset. Yes.

Need boat group position y exactly height + offset. Good. But boat group's children have y positions; group y. Good.

Need boat meshes cast shadows. Traverse.

Need island receives shadows. `island.receiveShadow = true`. Also cast.

Need leaves one InstancedMesh. Yes.

Need leaves sway update matrices every frame. Yes.

Need at least 5 palm trees. 7. Curved trunk. TubeGeometry. Crown leaves. Good.

Need island 30-50 across. Plane 52 but island radius ~21.5*edge 0.88-1.06 => diameter 38-45.6. Good. Peak ~10.8. Good.

Need ocean at least 400x400 centered. 500. Grid 256. Good.

Need sun shadow map <=2048. 2048. Good.

Need camera exactly (35,12,35) looking at (0,2,0). Set `camera.position.set(35,12,35); camera.lookAt(0,2,0);`. No controls. Good.

Need renderer setAnimationLoop. Good.

Need first frame __ready. Good.

Need no external assets. All procedural. Good.

Need maybe no network. Fine.

Need single ts code block. Final only code.

Let's refine visuals and code.

Potential issue ocean plane at y=0, island plane also at y=0 with heights. The island mesh includes underwater portions below water. Water plane covers entire 500 and will render over underwater island? Since water is opaque, underwater island hidden. At shoreline, z-fighting? Island above water visible. Water plane at y~waves, island slopes. At intersection, water surface intersects island. Since water opaque and island opaque, depth test handles. But water plane covers entire area including under island; island above water occludes. At shoreline, waves may clip. Fine. Could add foam ring.

Potential issue island plane 52x52 has edges at ±26, water extends. At edges island height -1.7 below water, hidden. Good.

Potential issue ocean vertex shader displaces y but plane geometry has 256x256 segments over 500 => 1.95 units. Wave shortest 7.0 => 3.6 vertices per wavelength. Acceptable. Could reduce shortest to 8.0 for smoother. Use 8.0. Let's adjust wave5 λ=8.0, k=0.7854, omega=sqrt(9.8*.785)=2.77. Amp .05. Good. Wave4 9.5. Fine. Total.

Need wave crest-to-trough about 1.86. Good.

Need ocean normal from waves. vNormal world. Since plane rotated geometry, model identity. Good.

Need water color deep/shallow. Use shallow near shore. `shore = 1.0 - smoothstep(17.0, 32.0, length(p));` Island radius ~21, so shallow ring 17-32. Good. At center under island not visible. At shore 21, shore ~0.7. Good.

Need foam near shore ring. `r` length. Ring 19-26. Island edge varies 19-23. Good. Some foam may appear on island? Water only. Fine.

Need water specular. Sun low, half vector. Good.

Need tone mapping. ShaderMaterial includes tonemapping. Need `#include <tonemapping_fragment>` after gl_FragColor. It may require `toneMappingExposure` uniform? Three injects? The chunk uses `toneMapping` function and `toneMappingExposure` uniform? In ShaderMaterial, renderer adds `uniform float toneMappingExposure;`? I think WebGLProgram includes tonemapping_pars_fragment and defines. Actually ShaderMaterial fragment prefix includes `#include <tonemapping_pars_fragment>`? Let's recall Three.js WebGLProgram: For ShaderMaterial, prefixFragment includes many defines and `#include <tonemapping_pars_fragment>`? It includes `uniform float toneMappingExposure;`? In WebGLProgram, prefixFragment includes:
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
...
```
And `uniform float toneMappingExposure;` maybe in tonemapping_pars_fragment. So include works. Colorspace fragment uses `linearToOutputTexel` defined in prefix? WebGLProgram includes `colorspace_pars_fragment` and function. Good. So fine.

Need sky ShaderMaterial with tone mapping. Good.

Potential issue using `#include <colorspace_fragment>` in ShaderMaterial with `gl_FragColor` and WebGL2. Fine.

Need maybe set `renderer.toneMappingExposure = 1.1`.

Need shadows on ShaderMaterial water? Not receive. Fine.

Need fill light. Add:
```
const fill = new THREE.DirectionalLight(0xbfe3ff, 0.9);
fill.position.set(25, 18, 30);
scene.add(fill);
```
No shadows. Hemisphere 1.0. Ambient 0.15. Sun 3.0. With ACES, colors. Need not overbright. Maybe sun 2.6, hemi 1.2, fill 0.7. Good.

Need sun visible in sky. Sun disc color. Good.

Need maybe add a subtle sun lens? No.

Need island material maybe `flatShading:false`. Good.

Need palm leaves material with `side: THREE.DoubleSide`, `roughness:0.75`, `metalness:0.0`, `color:0xffffff` because instance colors. If set color white and instanceColor, final color = material color * instanceColor. Good. Set `vertexColors`? InstancedMesh instanceColor is used automatically if present, no need vertexColors. In Three, `USE_INSTANCING_COLOR` define if instanceColor. Material color multiplies. Good. Set material color 0xffffff. Set instance colors green variations. Good.

Need leaf geometry normals. DoubleSide. Good.

Need trunk cast shadows. `trunk.castShadow=true; trunk.receiveShadow=true;`.
Need palm crown maybe add a small sphere? Not necessary.

Need maybe add coconuts? Not required. Could add 3 small spheres per palm, but more meshes. Not needed.

Need boat sail cast shadow. Good.

Need boat group at (12,0,14). In update, drift. At t=0, bx=12+0=12, bz=14+0.6=14.6. Requirement floating at about (12,0,14). Good. Could set drift phase so initial exactly 12,14? Use `Math.sin(t*0.03)*0.7` and `Math.sin(t*0.025+?)*0.5`. At t=0 bz=14.5. About. Fine. Maybe set base (12,14) and drift radius 0.5. Good.
Need within 25. Max distance sqrt((12.7)^2+(14.6)^2)=19.3. Good.

Need boat yaw. At t=0 yaw=-0.65. Good.

Need pitch/roll. Use slope. `const pitch = THREE.MathUtils.clamp(-Math.atan2(hF - hB, 3.2), -0.35, 0.35);` `roll = clamp(Math.atan2(hR - hL, 1.3), -0.35,0.35)`. Need maybe add slight yaw oscillation. Good.

Need boat y offset. `boat.position.y = h + 0.42;` But hull bottom at -0.55*scale? Hull geometry radius 1 scaled y .55, lower hemisphere bottom -0.55. Group y h+0.42 => bottom h-0.13. Good. Deck at h+0.45. Nice.

Need update boat before render. Good.

Need `window.__ocean.time()` returns waveTime. Shader uses uTime = waveTime. Good.

Need maybe expose wave function? Only heightAt/time required. Fine.

Need maybe `window.__ready` after first frame. Good.

Need handle resize. Good.

Need maybe set `renderer.domElement.style.width='100%'`? setSize sets. Fine.

Need maybe `document.body.style.margin='0'`? Page no other HTML, but default body margin 8px could cause canvas not exactly full? Renderer setSize window inner, canvas CSS width/height set to px, body margin may offset. Requirement append canvas. Could set `document.body.style.margin = '0'; document.body.style.overflow='hidden';` and canvas display block. Good. No other HTML. Do.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before setSize. Good.

Need performance. Ocean 256x256 = 65k vertices, 130k triangles. Fine. Island 160x160 = 25k vertices. Palms 7 tubes. Leaves 63 instances. Shadow map 2048. Fine.

Need maybe use `powerPreference: 'high-performance'` in WebGLRenderer. Good.

Need code structure. Let's outline:

```
import * as THREE from 'three';

// ---------- utilities ----------
const clamp = ...
function smoothstep...
function hash2...
function valueNoise...
function fbm...
function islandHeightAt...
function oceanHeightAt...

// ---------- renderer/scene/camera ----------
const renderer = new THREE.WebGLRenderer({ antialias:true, powerPreference:'high-performance' });
...
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(...);
const camera = new THREE.PerspectiveCamera(55, aspect, 0.1, 1000);
camera.position.set(35,12,35);
camera.lookAt(0,2,0);

// ---------- sky ----------
const sunDirection = new THREE.Vector3(-0.55,0.22,-0.80).normalize();
const skyUniforms = {...};
const sky = ...
scene.add(sky);

// ---------- lights ----------
const sun = new THREE.DirectionalLight(...);
...
const hemi = ...
const fill = ...
scene.add(...)

// ---------- ocean ----------
const oceanUniforms = {...};
const oceanGeo = new THREE.PlaneGeometry(500,500,256,256);
oceanGeo.rotateX(-Math.PI/2);
const oceanMat = new THREE.ShaderMaterial({...});
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
ocean.frustumCulled = false? Plane large, camera inside? Bounding sphere radius 353, camera at 50, visible. frustumCulled true okay. But vertex displacement small. Keep true. `ocean.receiveShadow=false`.
scene.add(ocean);

// ---------- island ----------
...
scene.add(island);

// ---------- palms/leaves ----------
...
scene.add(leaves); // and trunks
// Need add trunks to scene or island group? Add to scene.
// Could create islandGroup containing island and palms? Requirement __island Mesh or Group. If __island = island mesh, palms separate. Fine.
// But island receives shadows. Good.

// ---------- boat ----------
...
scene.add(boat);

// ---------- animate ----------
...
```

Need order: leaves need islandHeightAt. Fine.

Need maybe add a group for island and palms? If __island is island mesh, okay. But island receives shadows. Palms cast. Good.

Need maybe `island.castShadow = true` but if island casts shadow on itself, with directional light low, self-shadow. Fine.

Need maybe `renderer.shadowMap.enabled = true;` before render. Good.

Need maybe `sun.shadow.camera` update. Good.

Need maybe `sun.target` added. Good.

Need maybe `sun.shadow.camera.left = -55;` etc. Boat at 19, island radius 23. Ortho ±55 enough. Shadow map 2048 over 110 units => 18.6 texels/unit, good. Could use ±45 for better resolution. Island diameter 46, boat at 19. Need cover x/z extents: island ±23, boat at 12,14. Ortho ±40 enough. But light direction angled, shadow camera frustum in light space; extents maybe. Use ±50. Map 2048 => 20 texels/unit. Good. Set left/right/top/bottom ±50, near 1 far 300. Good.

Need sun position `sunDirection.clone().multiplyScalar(120)`. Add target. Good.

Need sky sun direction same. Good.

Need water sun direction same. Good.

Need fog color maybe `0xbcd7e6`. Sky horizon maybe `0xcfe6f2`. Slight mismatch. Use same `0xcfe6f2`? Fog color should match horizon. Set fog `0xcfe6f2`. Water uFogColor same. Sky horizon same. Good. Scene background not needed. Maybe set `scene.background = new THREE.Color(0xcfe6f2);` but sky covers. Fine.

Need sky zenith `0x2f6fae`, horizon `0xcfe6f2`, sun `0xffe2b0`. Good.

Need water deep `0x052a3a`, shallow `0x0e8f8f`, sky `0x9fd4e8`, horizon `0xcfe6f2`, foam `0xeaf7f5`. Good.

Need island colors. Good.

Potential issue `THREE.Color` values in shader uniforms: `new THREE.Color(0x...)` converted to linear? In r152 Color constructor with hex uses SRGBColorSpace and converts to working linear. ShaderMaterial uniform color is linear. Good. Sky colors linear. Tone mapping. Good. For vertex colors, Color objects linear. Good.

Need water shader output linear then tonemapping/colorspace. Good.

Need sky shader output linear. Good.

Need `renderer.outputColorSpace = THREE.SRGBColorSpace;` default but set. Good.

Need maybe `THREE.ColorManagement.enabled = true;` default. Fine.

Need strict TS: `const oceanUniforms = { uTime: { value: 0 }, ... }` inferred. ShaderMaterial uniforms expects `{ [uniform: string]: IUniform }`. Our object okay. But `uSunDir: { value: sunDirection }` value Vector3. Fine.

Need `const skyUniforms = { uSunDir: { value: sunDirection }, ... }`. Good.

Need `const leafData: LeafData[] = [];` interface. Good.

Need `const dummy = new THREE.Object3D();` outside update. Good.

Need `const leafEuler = new THREE.Euler(); const leafQuat = new THREE.Quaternion();` outside. Good.

Need `leaves.instanceMatrix.needsUpdate = true;` every frame. Good.

Need `leaves.instanceColor` maybe null if no setColorAt? We'll set. After setColorAt, `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;`. Good.

Need `leaves.count` maybe. Good.

Need leaf material `new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, metalness: 0.0, side: THREE.DoubleSide })`.

Need trunk material maybe `flatShading:false`. TubeGeometry normals. Good.

Need create palm function returns crown. Use `const palmTops: THREE.Vector3[] = [];` But leaf data can be built inside. Need leaves InstancedMesh created after collecting. We can create leaf data and then mesh. Need leaf count known. We know palmSpots length and leavesPerPalm. Create `const leafData: LeafData[] = [];` and in loop push. Then create InstancedMesh with leafData.length. Good.

Need random deterministic. Use a simple LCG:
```
let seed = 12345;
function rand() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
```
Use for palm variation and leaf. Good. But island uses deterministic noise. Fine.

Need palm spots with scale and phase. Use array of objects. Type:
```
const palmSpots = [
 { x:-8.5, z:-6.5, scale:1.0, phase:0.3 },
 ...
];
```
Need `for (const spot of palmSpots)`.
Base y = islandHeightAt(spot.x, spot.z); maybe if <1.0, adjust? Could use `Math.max(baseY, 0.8)` but then trunk floats if terrain lower. Better choose spots known. Could compute and if baseY < 1.2, skip? Need at least 5. All likely >1.5. Use.
Trunk height = (4.2 + rand()*1.4)*spot.scale. Lean direction random angle. `const leanAngle = rand()*Math.PI*2; const lean = 0.6 + rand()*0.8;` top x = x + cos(leanAngle)*lean, z = z + sin(leanAngle)*lean. Curve points. Tube radius 0.11*scale. `new THREE.TubeGeometry(curve, 14, 0.11*spot.scale, 6, false)`. Material. Mesh. Add to scene. Need trunk base at y baseY-0.1. Good.
Crown = top. For leaves, 9 per palm. `for j<9`: yaw = j/9*2π + spot.phase + (rand()-0.5)*0.25; droop = 0.18 + (j%3)*0.10 + rand()*0.12; scale = (0.8+rand()*0.35)*spot.scale; position crown + (0,0.02,0). Maybe add a second ring? 9 leaves all around. Good. Leaf length 2.5*scale, crown. Good.
Need maybe leaves droop downward. Our leaf geometry already curves down -0.35*t^2. Droop rotation negative around Z tilts +X down. Good.

Need `leafData.push({ position: crown.clone(), yaw, droop, scale, phase: rand()*Math.PI*2 });`
Need `phase` for sway. Good.

Need create leaves after loop:
```
const leafGeo = createLeafGeometry();
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
for i: leaves.setColorAt(i, new THREE.Color().setHSL(...)) // setHSL uses working? Color.setHSL(h,s,l, colorSpace?) default SRGB? It converts? Fine.
...
```
Need setColorAt before first render. `const c = new THREE.Color(); c.setHSL(0.27 + rand()*0.05, 0.55, 0.28 + rand()*0.12);` setHSL values. Good.
Need initial matrices set? updateLeaves(0) before first render? In animate first call updateLeaves(waveTime) before render. But InstancedMesh matrices default identity until first update. animate calls update before render. Good. Could call updateLeaves(0) after creation. Do maybe.

Need `leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false;` Because instance matrices update and bounding sphere maybe. InstancedMesh computes bounding sphere? It may cull incorrectly if not updated. Set frustumCulled=false for leaves. Good.
Need `leaves.instanceMatrix.needsUpdate = true` initial. Good.

Need create leaf geometry with `BufferGeometry`. Use `positions` and `indices`. Need `geometry.setIndex(indices);` `computeVertexNormals()`. Good.

Need maybe add `geometry.setAttribute('uv', ...)`? Not needed. MeshStandardMaterial no map. Fine.

Need island geometry color attribute. Good.

Need boat sail ShapeGeometry. Need `sailGeo.attributes.position` and setZ. `const sailPos = sailGeo.getAttribute('position') as THREE.BufferAttribute;` `sailPos.setZ(i, ...)`. Need `sailPos.needsUpdate = true;` after. `sailGeo.computeVertexNormals();`. Good.

Need boat hull SphereGeometry lower hemisphere. Does SphereGeometry with thetaStart PI/2 thetaLength PI/2 produce open top? Yes. Normals outward. Material side FrontSide. Viewed from above, inside of hull? The lower hemisphere outer surface visible from outside. Deck covers top. Good. At waterline, hull sides visible. Good.

Need maybe hull shape too rounded. Fine.

Need add a blue stripe? Could add a thin torus? Not necessary. Maybe add a second hull mesh slightly scaled? No.

Need boat group at y. Good.

Need maybe boat shadow on water? Water doesn't receive. Requirement boat meshes cast shadows, not necessarily visible. They cast onto island? Boat far from island, shadow may fall on water but water doesn't receive. But castShadow true. Fine. Could make water receive shadows? ShaderMaterial custom would need shadow chunks. Not required. But visually boat shadow on water would be nice. Could implement? Complex. Not required. But "Its meshes cast shadows." We set. Good.

Need island receives shadows from palms. Good.

Need maybe sun shadow camera covers boat and island. Yes.

Need maybe `renderer.shadowMap.enabled = true` before adding? Fine.

Need maybe `sun.shadow.camera` left etc and `sun.shadow.camera.updateProjectionMatrix()`. Good.

Need maybe `sun.shadow.bias` negative. Good.

Need maybe `sun.shadow.normalBias = 0.02`. Good.

Need maybe `sun.shadow.radius = 2` for PCFSoft? PCFSoft ignores radius? Fine.

Need maybe `renderer.setClearColor`. Sky covers. Set `renderer.setClearColor(0xcfe6f2,1)`. Good.

Need maybe `scene.background = new THREE.Color(0xcfe6f2);` But sky sphere. Fine. Set clear color.

Need maybe camera far 1000, sky radius 450. Good.

Need maybe ocean plane 500 extends to 250, camera at 50, far edge distance ~300, fog far 240. Good. Sky horizon. Good.

Need maybe island at origin, camera at 35,12,35 distance 51. Island radius 23, so near edge distance 28. Good. Boat at 12,14 distance from camera ~32. Good.

Need maybe sun shadow camera target at (0,0,0). Boat at 12,14. Ortho ±50. Good.

Need maybe fill light no shadow. Good.

Need maybe ambient light. `const ambient = new THREE.AmbientLight(0xffffff, 0.12);` Add. Hemisphere 1.0. Good.

Need maybe tone mapping exposure 1.0. Good.

Need maybe water shader too dark? Deep color linear from hex 0x052a3a is dark. With sun spec and sky reflection. Good. Shallow 0x0e8f8f. Fresnel. Good.

Need maybe water normal detail uses `vWorldPos` but normal is world. Add detail. Good.

Need maybe foam crest threshold. vHeight max .93. `smoothstep(0.52,0.88,vHeight)` gives foam on high crests. Good. Pattern. Good.

Need maybe shore foam ring. Good.

Need maybe water fog. Good.

Need maybe water alpha 1. Good.

Need maybe `gl_FragColor` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. In ShaderMaterial, if `toneMapped` true. Default true. Good.

Need maybe sky material `toneMapped: true`. Default. Good.

Need maybe `skyMat.depthWrite = false;` and `sky.renderOrder = -1;`. Good.

Need maybe `skyMat.side = THREE.BackSide;`. Good.

Need maybe `skyGeo` sphere segments 32,16. Fine.

Need maybe `sky.frustumCulled = false;` because camera inside sphere, bounding sphere contains camera, but frustum culling might cull? Sphere bounding sphere radius 450 centered origin, camera inside, intersects frustum. Fine. Set false anyway.

Need maybe `ocean.frustumCulled = false;` because large plane and vertex displacement; bounding sphere radius 353, camera inside? Camera at 50, inside bounding sphere? Plane bounding sphere radius 353 centered origin, camera inside, so not culled. Fine. Set false to be safe.

Need maybe island frustum culling. Fine.

Need maybe `renderer.info` no.

Need maybe use `THREE.MathUtils.clamp` in update. Good.

Need maybe `const forwardX = Math.sin(yaw); const forwardZ = Math.cos(yaw);` For local +Z. Boat hull length along Z. Good. Right = (cos(yaw), -sin(yaw))? Rotation Y yaw: local +X -> (cos yaw, 0, -sin yaw). Yes. Good.

Need pitch sign. Let's verify with Euler order YXZ. Boat local +Z front. If hF > hB, front should rise. Rotation around local X negative? For rotation X positive, local +Z goes to y negative (down). So pitch = -atan2(hF-hB, length). Good. Roll: local +X right. Rotation Z positive, +X goes +Y (up). If hR > hL, right should rise, roll positive. Good. Use `roll = Math.atan2(hR-hL, width)`. Good.
Need maybe pitch/roll order with yaw. Euler YXZ: R = Ry * Rx * Rz? In Three, Euler order 'YXZ' means rotations applied in order? The matrix is R = Ry * Rx * Rz? I think. This applies roll around local Z then pitch local X then yaw. Good enough. Boat small.

Need maybe boat y = height + offset. But if pitch/roll, hull bottom may dip. Fine.

Need maybe boat drift. Use `const bx = 12 + Math.sin(t*0.035)*0.7; const bz = 14 + Math.cos(t*0.028)*0.5;` At t=0 bz=14.5. About. Could use `Math.sin(t*0.028)*0.5` so at 0 14. Use `bz = 14 + Math.sin(t*0.028+0.4)*0.5` gives 14.19. Fine. Use simple. Need within 25. Good.

Need maybe boat yaw = -0.65 + Math.sin(t*0.02)*0.08. Good.

Need maybe update boat every frame. Good.

Need maybe ocean time starts 0. Good.

Need maybe `window.__ocean.time()` returns waveTime. Good.

Need maybe `window.__ready` set after first render. Good.

Need maybe if WebGL context lost? Not needed.

Need maybe `window.addEventListener('resize', onResize);` and maybe `onResize()` initial. Good.

Need maybe `renderer.setAnimationLoop(animate);` after all. Good.

Need maybe `const clock = new THREE.Clock();` before animate. Good.

Need maybe `let waveTime = 0; let ready = false;`. Good.

Need maybe `const dt = Math.min(clock.getDelta(), 0.05);` If tab inactive, waveTime slows. Fine.

Need maybe `clock.elapsedTime` not used. Good.

Need maybe `oceanUniforms.uTime.value = waveTime;` Good.

Need maybe `updateLeaves(waveTime);` Good.

Need maybe `renderer.render(scene,camera);` Good.

Need maybe first frame `__ready` after render. Good.

Need maybe expose before animate. Good.

Potential TS issue: `window as any` okay. `(window as any).__ocean = { heightAt: oceanHeightAt, time: () => waveTime };` `oceanHeightAt` function signature (x:number,z:number,t:number)=>number. Good.

Potential TS issue: `const leafData: LeafData[] = [];` interface declared. Good.

Potential TS issue: `const palmSpots = [...]` inferred. Good.

Potential TS issue: `const curve = new THREE.CatmullRomCurve3(points);` points Vector3[]. Good.

Potential TS issue: `new THREE.TubeGeometry(curve, 14, 0.11 * spot.scale, 6, false);` Good.

Potential TS issue: `const trunk = new THREE.Mesh(trunkGeo, trunkMat);` Good.

Potential TS issue: `scene.add(trunk);` Good.

Potential TS issue: `leaves.setColorAt(i, color);` method exists. Good.

Potential TS issue: `leaves.instanceColor` maybe `InstancedBufferAttribute | null`; check. Good.

Potential TS issue: `const normalAttr = islandGeo.getAttribute('normal') as THREE.BufferAttribute;` getAttribute returns BufferAttribute | InterleavedBufferAttribute. Cast okay. `normalAttr.getY(i)`. Good.

Potential TS issue: `const posAttr = islandGeo.getAttribute('position') as THREE.BufferAttribute;` Good.

Potential TS issue: `islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));` Good.

Potential TS issue: `const sailPos = sailGeo.getAttribute('position') as THREE.BufferAttribute;` Good.

Potential TS issue: `sailShape.quadraticCurveTo` exists. Good.

Potential TS issue: `new THREE.ShapeGeometry(sailShape, 12);` Good.

Potential TS issue: `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` Good.

Potential TS issue: `const hullGeo = new THREE.SphereGeometry(1, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2);` Good.

Potential TS issue: `hull.scale.set(0.78, 0.55, 2.05);` Good.

Potential TS issue: `const deck = new THREE.Mesh(new THREE.BoxGeometry(...), deckMat);` Good.

Potential TS issue: `const cabin = ...` Good.

Potential TS issue: `const mast = new THREE.Mesh(new THREE.CylinderGeometry(...), mastMat);` Good.

Potential TS issue: `sail.position.set(...)` Good.

Potential TS issue: `boat.rotation.order = 'YXZ';` Euler order property type EulerOrder. String literal okay. Good.

Potential TS issue: `boat.rotation.set(pitch, yaw, roll);` Good.

Potential TS issue: `const hF = oceanHeightAt(bx + forwardX * 1.6, bz + forwardZ * 1.6, t);` Good.

Potential TS issue: `THREE.MathUtils.clamp` exists. Good.

Potential TS issue: `const skyMat = new THREE.ShaderMaterial({ uniforms: skyUniforms, vertexShader: skyVert, fragmentShader: skyFrag, side: THREE.BackSide, depthWrite: false, fog: false });` ShaderMaterial parameters include fog? Material has fog property, ShaderMaterial parameters extends MaterialParameters? I think `fog?: boolean` in ShaderMaterialParameters? Actually ShaderMaterial has `fog` property. In constructor parameters type `ShaderMaterialParameters` extends MaterialParameters with `fog?: boolean`. Should compile. If not, set `skyMat.fog = false;` after. To be safe, create then set `skyMat.fog = false;`. Similarly water. But likely okay. Use after to avoid type issue? `const skyMat = new THREE.ShaderMaterial({...}); skyMat.fog = false;` Good.
Need `depthWrite` in parameters okay.
Need `side` okay.

Potential TS issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` In older three types maybe `outputColorSpace` exists. Current yes. If not, compile error. Assume current.

Potential TS issue: `renderer.useLegacyLights` not used.

Potential TS issue: `THREE.PCFSoftShadowMap` exists. Good.

Potential TS issue: `sun.shadow.mapSize.set(2048, 2048);` mapSize is Vector2. Good.

Potential TS issue: `sun.shadow.camera.left = -50;` camera type OrthographicCamera. Good.

Potential TS issue: `sun.shadow.camera.updateProjectionMatrix();` Good.

Potential TS issue: `sun.target.position.set(0,0,0);` Good.

Potential TS issue: `scene.add(sun.target);` Good.

Potential TS issue: `const fill = new THREE.DirectionalLight(0xbfe3ff, 0.8);` Good.

Potential TS issue: `const hemi = new THREE.HemisphereLight(0x9fc7e8, 0x4a5a3a, 1.1);` Good.

Potential TS issue: `const ambient = new THREE.AmbientLight(0xffffff, 0.12);` Good.

Potential TS issue: `scene.fog = new THREE.Fog(0xcfe6f2, 70, 240);` Good.

Potential TS issue: `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Potential TS issue: `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Potential TS issue: `document.body.appendChild(renderer.domElement);` Good.

Potential TS issue: `renderer.domElement.style.display = 'block';` Good.

Potential TS issue: `document.body.style.margin = '0';` Good.

Potential TS issue: `document.body.style.overflow = 'hidden';` Good.

Potential TS issue: `window.addEventListener('resize', onResize);` Good.

Potential TS issue: `renderer.setAnimationLoop(animate);` animate no args accepted? Function with no params can be assigned to callback expecting params? In TS, a function with fewer params is assignable. Good.

Potential TS issue: `const clock = new THREE.Clock();` Good.

Potential TS issue: `const dt = Math.min(clock.getDelta(), 0.05);` Good.

Potential TS issue: `if (!ready) { ready = true; (window as any).__ready = true; }` Good.

Potential TS issue: `const oceanUniforms = { uTime: { value: 0 }, ... }` `uSunDir: { value: sunDirection }` etc. ShaderMaterial uniforms type `Record<string, IUniform>`. Inferred object with specific value types is assignable? `IUniform` has `value: any`. Yes.

Potential TS issue: `const skyUniforms = { ... }` same.

Potential TS issue: `const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8, metalness: 0.0, side: THREE.DoubleSide });` Good.

Potential TS issue: `const leafGeo = createLeafGeometry();` function returns BufferGeometry. Good.

Potential TS issue: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Potential TS issue: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Potential TS issue: `leaves.setColorAt(i, color);` Good.

Potential TS issue: `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` Good.

Potential TS issue: `const dummy = new THREE.Object3D();` Good.

Potential TS issue: `const leafEuler = new THREE.Euler();` Good.

Potential TS issue: `leafEuler.set(0, yaw, -droop, 'YXZ');` Euler.set signature (x,y,z,order?) order type EulerOrder. Good.

Potential TS issue: `leafQuat.setFromEuler(leafEuler);` Good.

Potential TS issue: `dummy.quaternion.copy(leafQuat);` Good.

Potential TS issue: `dummy.scale.setScalar(scale);` Object3D.scale Vector3 has setScalar. Good.

Potential TS issue: `dummy.updateMatrix();` Good.

Potential TS issue: `leaves.setMatrixAt(i, dummy.matrix);` Good.

Potential TS issue: `leaves.instanceMatrix.needsUpdate = true;` Good.

Potential TS issue: `const leafData: LeafData[] = [];` interface with Vector3. Good.

Potential TS issue: `position: crown.clone()` Good.

Potential TS issue: `phase: rand() * Math.PI * 2` Good.

Potential TS issue: `const palmSpots = [...]` with `scale` etc. Good.

Potential TS issue: `const baseY = islandHeightAt(spot.x, spot.z);` Good.

Potential TS issue: `const top = new THREE.Vector3(spot.x + Math.cos(leanAngle) * lean, baseY + height, spot.z + Math.sin(leanAngle) * lean);` Good.

Potential TS issue: `const points = [new THREE.Vector3(...), ...];` Good.

Potential TS issue: `const curve = new THREE.CatmullRomCurve3(points);` Good.

Potential TS issue: `const trunkGeo = new THREE.TubeGeometry(curve, 14, 0.11 * spot.scale, 6, false);` Good.

Potential TS issue: `const trunk = new THREE.Mesh(trunkGeo, trunkMat);` Good.

Potential TS issue: `trunk.castShadow = true;` Good.

Potential TS issue: `scene.add(trunk);` Good.

Potential TS issue: `const crown = top.clone();` Good.

Potential TS issue: `for (let j = 0; j < 9; j++) { ... }` Good.

Potential TS issue: `leafData.push({ position: crown.clone(), yaw, droop, scale: leafScale, phase: rand() * Math.PI * 2 });` Good.

Potential TS issue: `const leafScale = (0.8 + rand() * 0.35) * spot.scale;` Good.

Potential TS issue: `const yaw = (j / 9) * Math.PI * 2 + spot.phase + (rand() - 0.5) * 0.25;` Good.

Potential TS issue: `const droop = 0.18 + (j % 3) * 0.10 + rand() * 0.12;` Good.

Potential TS issue: `const color = new THREE.Color(); color.setHSL(0.27 + rand() * 0.05, 0.55, 0.28 + rand() * 0.12);` Good.

Potential TS issue: `leaves.setColorAt(i, color);` Good.

Potential TS issue: `leaves.instanceColor` maybe `InstancedBufferAttribute | null`; good.

Potential TS issue: `const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 });` Good.

Potential TS issue: `const island = new THREE.Mesh(islandGeo, islandMat);` Good.

Potential TS issue: `island.receiveShadow = true; island.castShadow = true;` Good.

Potential TS issue: `scene.add(island);` Good.

Potential TS issue: `const ocean = new THREE.Mesh(oceanGeo, oceanMat);` Good.

Potential TS issue: `ocean.frustumCulled = false;` Good.

Potential TS issue: `scene.add(ocean);` Good.

Potential TS issue: `const sky = new THREE.Mesh(skyGeo, skyMat);` Good.

Potential TS issue: `sky.renderOrder = -1;` Good.

Potential TS issue: `sky.frustumCulled = false;` Good.

Potential TS issue: `scene.add(sky);` Good.

Potential TS issue: `const sun = new THREE.DirectionalLight(0xfff1d0, 3.0);` Good.

Potential TS issue: `sun.position.copy(sunDirection).multiplyScalar(120);` Good.

Potential TS issue: `sun.castShadow = true;` Good.

Potential TS issue: `sun.shadow.mapSize.set(2048, 2048);` Good.

Potential TS issue: `sun.shadow.camera.left = -50;` etc. Good.

Potential TS issue: `sun.shadow.camera.near = 1;` Good.

Potential TS issue: `sun.shadow.camera.far = 300;` Good.

Potential TS issue: `sun.shadow.bias = -0.0004;` Good.

Potential TS issue: `sun.shadow.normalBias = 0.02;` Good.

Potential TS issue: `scene.add(sun);` Good.

Potential TS issue: `scene.add(sun.target);` Good.

Potential TS issue: `const hemi = new THREE.HemisphereLight(...);` Good.

Potential TS issue: `scene.add(hemi);` Good.

Potential TS issue: `const fill = new THREE.DirectionalLight(...);` Good.

Potential TS issue: `fill.position.set(30, 20, 30);` Good.

Potential TS issue: `scene.add(fill);` Good.

Potential TS issue: `const ambient = new THREE.AmbientLight(...);` Good.

Potential TS issue: `scene.add(ambient);` Good.

Need maybe add `renderer.shadowMap.enabled = true;` before sun? Anytime before render. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 1.05;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.setClearColor(0xcfe6f2, 1);` Good.

Need maybe `scene.background = null;` default. Fine.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight;` Good.

Need maybe `camera.updateProjectionMatrix();` after lookAt? lookAt updates rotation. Projection matrix set in constructor. On resize update. Good.

Need maybe `camera.lookAt(0,2,0);` after position. Good.

Need maybe `camera.rotation.order` default XYZ. Fine.

Need maybe `const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 1000);` Good.

Need maybe `renderer.setSize` before append? Either. Do append after.

Need maybe `window.innerWidth` can be 0? no.

Need maybe `document.body` exists? Script likely at end? In browser module, body exists. Good.

Need maybe no HTML. Good.

Need final code only.

Let's consider visual quality further. Ocean shader with sky reflection and sun. Island vertex colors. Palms. Boat. Sky. Good.

Potential issue island height at center 10.8 but camera at y12 looking at y2; island peak near camera height, might block view? Camera at (35,12,35) looking origin, island peak at 10.8 near center. It will be prominent. Good. Boat at (12,14) in front of island? Camera at (35,35), boat at (12,14) between camera and island? Vector from camera to origin (-35,-35). Boat at (12,14) is along same direction, closer. Good. Boat visible in foreground. Island behind. Nice.

Sun direction (-0.55,0.22,-0.80) from origin. From camera, sun is in front-left? Camera forward (-.69,-.2,-.69). Sun direction (-.55,.22,-.80). It is left/up. Visible. Good. Sun behind island? Island at origin, sun direction from origin to sun is (-x,+y,-z), so sun is behind island from camera? Camera at +x,+z, looking toward origin; beyond origin is -x,-z. Sun at -x,-z, yes behind island. It may be partially behind island? Sun elevation 12.7°, island peak 10.8 at distance 50 from camera; angular height of peak from camera: (10.8-12)/50 ~ -1.4° below horizon? Wait camera y12, island peak 10.8, slightly below camera. So island doesn't block sun at 12.7° elevation. Sun visible above island. Good. Backlight but sun above. Nice.

Need sky sun disc visible. Good.

Need water sun glitter path from sun behind island toward camera. Nice.

Need island front side shadowed but fill. Could be okay. Maybe increase fill to 1.0. Hemisphere 1.2. Ambient 0.15. Sun 3.0. ACES. Good.

Need maybe island material too dark due backlight. Fill from camera side (30,20,30) intensity 0.9. Good.

Need maybe palm leaves backlit, but fill. Good.

Need maybe boat white. Good.

Need maybe water deep color. Good.

Potential issue water plane covers island underwater but also covers sky? No.

Potential issue sky sphere radius 450, ocean plane 500 extends beyond sky sphere? Ocean half-size 250, sky radius 450. Camera inside. Ocean corners distance 353 <450. Good. Sky behind. Fine.

Potential issue fog far 240, ocean edge at 250 from origin, camera distance to far edge maybe 300. Fog fully. Good.

Potential issue sky horizon color and fog. Good.

Need maybe water fragment `float shore = 1.0 - smoothstep(17.0, 32.0, length(p));` At p near island, shallow. Good.

Need maybe water normal detail too strong? 0.035. Fine.

Need maybe water specular exponent 260, sun low. Good.

Need maybe foam pattern uses sin product. Good.

Need maybe `float n = sin(p.x * 2.1 + t * 1.3) * sin(p.y * 2.7 - t * 1.1);` p.y is z. Good.

Need maybe `float foamPattern = smoothstep(0.15, 0.85, n * 0.5 + 0.5);` Good.

Need maybe `float crest = crestFoam * (0.35 + 0.65 * foamPattern);` Good.

Need maybe `float ring = smoothstep(18.5, 20.5, r) * (1.0 - smoothstep(22.0, 26.0, r));` Good.

Need maybe `float shoreFoam = ring * (0.45 + 0.55 * (0.5 + 0.5 * sin(r * 2.2 - t * 1.8)));` Good.

Need maybe `float foam = clamp(crest + shoreFoam * 0.8, 0.0, 1.0);` Good.

Need maybe `color = mix(color, uFoamColor, foam * 0.75);` Good.

Need maybe fog after foam. Good.

Need maybe water color `water += uShallowColor * pow(max(vHeight, 0.0), 2.0) * 0.25;` vHeight can negative, max. Good.

Need maybe `float shallowMix = clamp(shore * 0.75 + (vHeight + 0.9) * 0.18, 0.0, 1.0);` vHeight range -0.93..0.93, (vHeight+0.9)*0.18 0..0.33. Good.

Need maybe `vec3 skyRef = mix(uHorizonColor, uSkyColor, smoothstep(0.0, 0.65, R.y));` If R.y negative, smoothstep 0 => horizon. Good. Could use `clamp(R.y,0,1)`. smoothstep handles. Good.

Need maybe `float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 5.0);` Good.

Need maybe `vec3 color = mix(water, skyRef, fresnel * 0.9);` Good.

Need maybe sun spec `float spec = pow(max(dot(N, H), 0.0), 260.0) * 3.0 + pow(max(dot(N, H), 0.0), 28.0) * 0.18;` Good.

Need maybe `color += vec3(1.0, 0.82, 0.58) * spec;` Good.

Need maybe tone mapping. Good.

Potential issue ShaderMaterial fragment uses `cameraPosition` but in GLSL1 with WebGL2, built-in. Good.

Potential issue `vNormal` interpolation not normalized? normalize in fragment. Good.

Potential issue `vWorldPos` for water. Good.

Potential issue ocean vertex `gl_Position = projectionMatrix * viewMatrix * world;` Since world is world position. Equivalent modelViewMatrix * displaced. Good. `viewMatrix` built-in. Good.

Potential issue sky vertex same. Good.

Potential issue sky sphere BackSide and `vWorldPosition` normalized. Good.

Potential issue sky sun disc threshold. Good.

Need maybe add a subtle horizon haze in sky. Gradient. Good.

Need maybe `uSunColor` in sky. Good.

Need maybe `uZenithColor` etc. Good.

Need maybe `skyMat` uniforms names. Good.

Need maybe `sunDirection` normalized. Good.

Need maybe water `uSunDir` same. Good.

Need maybe `sun.position` same. Good.

Need maybe `sun.target` at origin. Good.

Need maybe shadow camera covers island and boat. Good.

Need maybe `sun.shadow.camera` left/right ±50, top/bottom ±50. Good.

Need maybe `sun.shadow.camera.far=300`, light distance 120, target origin. Shadow camera near 1 far 300. Objects between light and target? Light at 120, island at 0, distance 120. Far 300 enough. Boat at 19, distance from light maybe 100. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.

Need maybe `sun.shadow.mapSize` 2048. Good.

Need maybe `renderer.shadowMap.enabled = true;` before render. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.setPixelRatio` on resize. Good.

Need maybe `window.addEventListener('resize', onResize);` Good.

Need maybe `onResize()` initial? We set size before. Good.

Need maybe `renderer.setAnimationLoop(animate);` Good.

Need maybe `__ready` after first frame. Good.

Need maybe no external assets. Good.

Let's think about compile with `tsc --strict` and Three types. Potential issue `THREE.ShaderMaterial` `uniforms` type expects `{ [uniform: string]: IUniform }`; our `oceanUniforms` has `uSunDir: { value: sunDirection }` etc. Inferred type `{ uTime: { value: number; }; ... }`. Is it assignable to `{ [uniform: string]: IUniform }`? IUniform has `value: any`. Yes. But index signature? Object literal with known properties is assignable to index signature if all properties match. Yes.

Potential issue `ShaderMaterial` parameters `fog` not in type? We'll set after. Good.

Potential issue `skyMat.fog = false;` property exists on Material? `Material.fog` exists? In Three, Material has `fog: boolean`? I think yes, Material has `fog` property? Actually `Material` base has `fog`? Let's recall: Material has `fog` boolean? In Three.js Material class, properties include `alphaTest`, `alphaToCoverage`, `blend...`, `clipping`, `colorWrite`, `depthFunc`, `depthTest`, `depthWrite`, `fog`, `lights`, `opacity`, `polygonOffset`, `precision`, `premultipliedAlpha`, `shadowSide`, `side`, `stencil...`, `toneMapped`, `transparent`, `vertexColors`, `visible`. I think `fog` is on Material. Yes. ShaderMaterial has `fog` property. Good.

Potential issue `skyMat.depthWrite = false;` okay.

Potential issue `renderer.outputColorSpace` type `ColorSpace`; `THREE.SRGBColorSpace` is string. Good.

Potential issue `THREE.ACESFilmicToneMapping` exists. Good.

Potential issue `THREE.PCFSoftShadowMap` exists. Good.

Potential issue `THREE.DynamicDrawUsage` exists. Good.

Potential issue `InstancedMesh.setColorAt` exists. Good.

Potential issue `InstancedMesh.instanceColor` type maybe `InstancedBufferAttribute | null`. Good.

Potential issue `new THREE.InstancedMesh(leafGeo, leafMat, leafData.length)` if count 0? 63. Good.

Potential issue `leaves.instanceMatrix.needsUpdate` property. Good.

Potential issue `dummy.scale.setScalar` exists. Good.

Potential issue `THREE.Euler.set` order parameter type `EulerOrder`; string literal 'YXZ' accepted. Good.

Potential issue `boat.rotation.order = 'YXZ';` Euler.order type EulerOrder. Good.

Potential issue `boat.rotation.set(pitch, yaw, roll);` Good.

Potential issue `const forwardX = Math.sin(yaw);` Good.

Potential issue `const hR = oceanHeightAt(bx + rightX * 0.65, bz + rightZ * 0.65, t);` Good.

Potential issue `const pitch = THREE.MathUtils.clamp(-Math.atan2(hF - hB, 3.2), -0.35, 0.35);` Good.

Potential issue `const roll = THREE.MathUtils.clamp(Math.atan2(hR - hL, 1.3), -0.35, 0.35);` Good.

Potential issue `boat.position.set(bx, h + 0.42, bz);` Good.

Potential issue `boat.rotation.set(pitch, yaw, roll);` Good.

Potential issue `const bx = 12 + Math.sin(t * 0.035) * 0.7;` Good.

Potential issue `const bz = 14 + Math.cos(t * 0.028) * 0.5;` Good.

Potential issue `const yaw = -0.65 + Math.sin(t * 0.02) * 0.08;` Good.

Potential issue `const h = oceanHeightAt(bx, bz, t);` Good.

Potential issue `const hF = oceanHeightAt(bx + forwardX * 1.6, bz + forwardZ * 1.6, t);` Good.

Potential issue `const hB = oceanHeightAt(bx - forwardX * 1.6, bz - forwardZ * 1.6, t);` Good.

Potential issue `const hR = oceanHeightAt(bx + rightX * 0.65, bz + rightZ * 0.65, t);` Good.

Potential issue `const hL = oceanHeightAt(bx - rightX * 0.65, bz - rightZ * 0.65, t);` Good.

Potential issue `const rightX = Math.cos(yaw);` Good.

Potential issue `const rightZ = -Math.sin(yaw);` Good.

Potential issue `boat.rotation.set(pitch, yaw, roll);` With order YXZ. Good.

Need maybe boat group initial position before first update? animate updates. Good.

Need maybe leaves initial matrices before first render? animate updates. Good.

Need maybe `__ready` after first render. Good.

Potential issue `clock.getDelta()` first call after long setup returns time since Clock creation? Clock autoStart true, first getDelta starts and returns 0. Good.

Potential issue `waveTime` starts 0, shader uTime 0. Good.

Need maybe `window.__ocean.time()` returns waveTime. Good.

Need maybe `heightAt` uses same constants. Good.

Need maybe shader uses `uTime` and JS uses waveTime. Good.

Need maybe ocean shader time uniform updated before render. Good.

Need maybe if `waveTime` increments by dt, shader uses same. Good.

Need maybe `heightAt` ignores horizontal shift. We use sine only. Good.

Need maybe waves clearly visible. Amplitudes. Good.

Need maybe water grid 256. Good.

Need maybe island 160 segments. Fine.

Need maybe shadow map 2048. Good.

Need maybe renderer pixel ratio 2. Mid-range GPU 1920x1080*2 = 4K, ocean 130k tris, shadows 2048. Might be okay but pixel ratio 2 on retina could be heavy. Requirement mid-range. Use `Math.min(window.devicePixelRatio, 1.75)`? They didn't specify. 2 is common. Could use 1.5 to be safe. But graphics quality. Use `Math.min(window.devicePixelRatio, 2)`. Fine. On mid-range 1080p DPR1. Good.

Need maybe antialias true. Good.

Need maybe `powerPreference: 'high-performance'`. Good.

Need maybe `renderer.setSize` with updateStyle true default. Good.

Need maybe body margin. Good.

Need maybe no external assets. Good.

Let's consider if `ShaderMaterial` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` compiles when `toneMapped` true. In Three r170, `colorspace_fragment` chunk:
```
gl_FragColor = linearToOutputTexel( gl_FragColor );
```
`linearToOutputTexel` defined in `colorspace_pars_fragment` included in prefix? For ShaderMaterial, WebGLProgram prefixFragment includes `ShaderChunk['colorspace_pars_fragment']`? I think yes if outputColorSpace. Actually WebGLProgram always includes `colorspace_pars_fragment`? Let's recall. In WebGLProgram, prefixFragment includes:
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
ShaderChunk['colorspace_pars_fragment'],
getTexelEncodingFunction('linearToOutputTexel', parameters.outputColorSpace),
...
```
Yes. Good.

Need maybe `#include <tonemapping_fragment>` chunk uses `gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );` Good.

Need maybe ShaderMaterial `toneMapped` default true. Good.

Need maybe sky material `toneMapped` default true. Good.

Potential issue water fragment uses `cameraPosition` but ShaderMaterial prefix includes `uniform vec3 cameraPosition;`? Yes.

Potential issue water vertex uses `modelMatrix`, `viewMatrix`, `projectionMatrix`, `position`. ShaderMaterial prefix includes. Good.

Potential issue sky vertex uses same. Good.

Potential issue `vWorldPosition` in sky normalized from origin. Since sphere centered at origin. Good.

Potential issue if sky sphere is at origin and camera inside, BackSide. Good.

Potential issue sky depthWrite false and renderOrder -1. Opaque objects sorted by renderOrder. Sky first. Good.

Potential issue sky material `depthTest` default true, depth buffer clear. It draws at far depth. Then ocean/island draw closer. Good. If sky drawn first with depthWrite false, depth buffer remains clear. Others draw. Good.

Potential issue ocean plane at y waves, island. Good.

Potential issue island material vertex colors and shadows. Good.

Potential issue island geometry normals after displacement. Good.

Potential issue island colors after normals. Good.

Potential issue `islandGeo.computeVertexNormals()` before color. Good.

Potential issue `islandGeo.attributes.position.needsUpdate` not needed before first render. But setY modifies array; needsUpdate not necessary before first upload. Fine. Could set `posAttr.needsUpdate = true;` after loop. Do.

Potential issue `islandGeo.attributes.normal` after compute. Good.

Potential issue `islandGeo.setAttribute('color', ...)` before mesh. Good.

Potential issue `islandGeo.computeBoundingSphere()` maybe after displacement? Plane geometry bounding sphere computed on creation? BufferGeometry boundingSphere null until needed. Renderer computes. Fine.

Potential issue ocean geometry rotated, bounding sphere. Fine.

Potential issue boat sail ShapeGeometry with modified z. Need `sailPos.needsUpdate = true;` after. Good.

Potential issue sail material side DoubleSide. Good.

Potential issue sail cast shadow. Traverse. Good.

Potential issue boat hull lower hemisphere open top; deck covers. Good.

Potential issue boat cabin box intersects deck. Fine.

Potential issue mast cylinder. Good.

Potential issue boat group rotation order. Good.

Potential issue boat at y height+0.42. Good.

Potential issue boat hull bottom -0.55 +0.42 = -0.13 relative water. Good.

Potential issue boat deck y 0.03+0.42=0.45 above water. Good.

Potential issue boat cabin y 0.33+0.42=0.75. Good.

Potential issue sail y 0.45+0.42=0.87 to 3.37. Good.

Potential issue mast top 3.05+0.42=3.47. Sail top 2.95? Sail shape y 2.5 +0.45=2.95. Good.

Need maybe add a boom? Not necessary.

Need maybe boat length 4.1. Good.

Need maybe boat at (12,14) distance 18.4. Good.

Need maybe island palms positions. Good.

Need maybe leaves all one InstancedMesh. Yes.

Need maybe leaves sway update every frame. Yes.

Need maybe `instanceMatrix.needsUpdate = true` every frame. Yes.

Need maybe `__leaves` exposed. Yes.

Need maybe `__island` exposed. Yes.

Need maybe `__boat` exposed. Yes.

Need maybe `__sun` exposed. Yes.

Need maybe `__ocean` exposed. Yes.

Need maybe `__scene`, `__camera`, `__renderer`. Yes.

Need maybe `__ready`. Yes.

Need maybe no OrbitControls. Fine.

Need maybe camera exact. Yes.

Need maybe resize. Yes.

Need maybe animation loop. Yes.

Need maybe delta time. Yes.

Need maybe no frame counts. Yes.

Need maybe first frame ready. Yes.

Need maybe code block only. Final.

Let's write code carefully.

Potential improvements: Add `renderer.domElement.setAttribute('aria-label', ...)` no.

Need maybe `document.body.appendChild(renderer.domElement);` before scene? Fine.

Let's compose code.

Double-check GLSL wave constants match JS exactly. We'll define JS WAVES with same numbers. Shader hardcoded. Need ensure no typo.

JS:
```
const WAVES = [
 { amp: 0.38, dx: 0.8, dz: 0.6, k: 0.1745, omega: 1.30, phase: 0.0 },
 { amp: 0.26, dx: -0.6, dz: 0.8, k: 0.2856, omega: 1.67, phase: 1.7 },
 { amp: 0.15, dx: 0.96, dz: -0.28, k: 0.4488, omega: 2.10, phase: 4.1 },
 { amp: 0.09, dx: -0.8, dz: -0.6, k: 0.6614, omega: 2.55, phase: 2.3 },
 { amp: 0.05, dx: 0.28, dz: 0.96, k: 0.7854, omega: 2.77, phase: 5.2 },
];
```
Shader:
```
h += 0.38 * sin(dot(p, vec2(0.8, 0.6)) * 0.1745 - t * 1.30 + 0.0);
h += 0.26 * sin(dot(p, vec2(-0.6, 0.8)) * 0.2856 - t * 1.67 + 1.7);
h += 0.15 * sin(dot(p, vec2(0.96, -0.28)) * 0.4488 - t * 2.10 + 4.1);
h += 0.09 * sin(dot(p, vec2(-0.8, -0.6)) * 0.6614 - t * 2.55 + 2.3);
h += 0.05 * sin(dot(p, vec2(0.28, 0.96)) * 0.7854 - t * 2.77 + 5.2);
```
Grad:
```
g += 0.38 * 0.1745 * vec2(0.8,0.6) * cos(ph1);
...
```
Need compute ph in grad same. Use separate float ph. Good.

JS oceanHeightAt loops. Good.

Need maybe wave time in shader `uTime`. Good.

Need maybe `time()` returns waveTime. Good.

Potential issue water shader height at undisplaced position. Vertex uses `position.xz` before displacement. Good.

Potential issue boat height uses oceanHeightAt at boat x,z. Good.

Potential issue boat pitch/roll sample. Good.

Potential issue island height function uses `fbm` with `valueNoise` and `hash2`. Need ensure deterministic and no NaN. Good.

Implement valueNoise:
```
function hash2(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function valueNoise(x: number, z: number): number {
  const xi = Math.floor(x);
  const zi = Math.floor(z);
  const xf = x - xi;
  const zf = z - zi;
  const u = xf * xf * (3 - 2 * xf);
  const v = zf * zf * (3 - 2 * zf);
  const a = hash2(xi, zi);
  const b = hash2(xi + 1, zi);
  const c = hash2(xi, zi + 1);
  const d = hash2(xi + 1, zi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}
function fbm(x: number, z: number): number {
  let value = 0;
  let amplitude = 0.5;
  let frequency = 1;
  for (let i = 0; i < 4; i++) {
    value += amplitude * valueNoise(x * frequency, z * frequency);
    frequency *= 2.03;
    amplitude *= 0.5;
  }
  return value;
}
```
Range 0..0.9375. Good.

Island height:
```
function islandHeightAt(x: number, z: number): number {
  const r = Math.hypot(x, z);
  const angle = Math.atan2(z, x);
  const edgeNoise = fbm(Math.cos(angle) * 2.3 + 7.1, Math.sin(angle) * 2.3 - 3.7);
  const edge = 21.5 * (0.88 + 0.18 * edgeNoise);
  const rn = r / edge;
  const radial = Math.max(0, 1 - rn);
  let h = 10.8 * Math.pow(radial, 1.75);
  h += (fbm(x * 0.22 + 3.2, z * 0.22 - 7.4) - 0.5) * 2.6 * smoothstep(0.04, 0.55, radial);
  h += (fbm(x * 0.55 - 2.1, z * 0.55 + 4.8) - 0.5) * 0.7 * smoothstep(0.15, 0.75, radial);
  h -= 1.7 * smoothstep(0.82, 1.12, rn);
  return h;
}
```
Need `smoothstep` function name conflicts with GLSL? JS only. Good.
At r=0 angle 0, edgeNoise. radial 1. h 10.8 + detail. Good.
At r=edge, rn=1, radial 0, h = -1.7*smoothstep(.82,1.12,1). smoothstep t=(1-.82)/.3=.6, t^2(3-2t)=.36*1.8=.648, h=-1.10. Good. At plane edge 26, rn>1.2, h=-1.7. Good.
Island radius edge 21.5*(0.88..1.06)=18.9..22.8. Across 37.8..45.6. Good.
Peak 10.8 + noise up to 1.3 + .35 =12.45. Within 5-15. Good.

Need island geometry size 52. At edges h -1.7. Good.

Need color. Use `const c = new THREE.Color();` inside loop? Could create outside and copy. But need per vertex. Use `const color = new THREE.Color();` outside and set. But if using `c.copy(...).lerp(...)`, okay. Need not allocate per vertex. Use `const c = new THREE.Color();` outside. For each vertex:
```
const h = posAttr.getY(i);
const nY = normalAttr.getY(i);
const slope = 1 - nY;
if (h < 0.35) c.copy(wetSand);
else if (h < 1.7) c.copy(sand);
else if (h < 2.6) c.copy(sand).lerp(grass, smoothstep(1.7, 2.6, h));
else c.copy(grass).lerp(darkGrass, fbm(x * 0.4 + 1.0, z * 0.4 - 2.0));
if (slope > 0.28) c.lerp(rock, smoothstep(0.28, 0.65, slope) * 0.85);
if (h > 8.2) c.lerp(rock, smoothstep(8.2, 11.5, h) * 0.35);
const variation = 0.9 + fbm(x * 0.7 - 4.0, z * 0.7 + 2.0) * 0.2;
c.multiplyScalar(variation);
colors[i*3] = c.r; ...
```
Need `c.multiplyScalar` can exceed 1? variation up to 1.1, colors <1, maybe. Fine. But Color values linear, multiply. Good.
Need `wetSand` etc. Good.
Need maybe sand near water. Good.

Need island material `vertexColors: true`. Good.

Need maybe `islandGeo.computeVertexNormals()` before colors. Good.

Need maybe `islandGeo.attributes.position.needsUpdate = true;` after. Good.

Need maybe `islandGeo.computeBoundingSphere();` optional. Good.

Need palms. Use `let seed = 1337; function rand() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }`. Good.

Need `const palmSpots = [...]`. Good.

Need leaf data. Good.

Need create leaf geometry function before use. Good.

Need create leaves after trunks. Good.

Need add leaves to scene. Good.

Need maybe add trunks to a group? Not necessary. But maybe `const palmGroup = new THREE.Group();` and add trunks, leaves? Requirement leaves one InstancedMesh. Could add leaves to scene. Fine.

Need maybe island receives shadows from trunks/leaves. Since leaves castShadow. Good.

Need maybe leaves receiveShadow. Good.

Need maybe `leaves.castShadow = true;` and `leaves.receiveShadow = true;`. Good.

Need maybe `leaves.frustumCulled = false;`. Good.

Need maybe `trunk.castShadow = true; trunk.receiveShadow = true;`. Good.

Need maybe `trunkGeo` many. Fine.

Need maybe palm trunk material shared. Good.

Need maybe leaf material shared. Good.

Need maybe `leafGeo` shared. Good.

Need maybe `leafData` count. Good.

Need maybe `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Need maybe initial `updateLeaves(0);` after function defined. But updateLeaves uses leaves and leafData. Define after leaves. Call before animate. Good.

Need maybe `updateBoat(0);` before animate? Could. But animate first frame. Fine. But if __boat exposed before first update, position y 0? Not important. Could call updateBoat(0) after creation. Good. But updateBoat uses boat. Define after boat. Call. Good.

Need maybe `updateLeaves(0);` after leaves. Good.

Need maybe `oceanUniforms.uTime.value = 0;`. Good.

Need maybe `__ready` after first render. Good.

Need maybe if first render throws? no.

Need maybe `renderer.setAnimationLoop(animate);` after all. Good.

Need maybe `window.addEventListener('resize', onResize);` before. Good.

Need maybe `onResize` uses renderer/camera defined. Good.

Need maybe `renderer.setPixelRatio` in onResize. Good.

Need maybe `renderer.setSize` in onResize. Good.

Need maybe initial `onResize();` after camera/renderer. But we already set. Could call. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` before append. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` before setSize. Good.

Need maybe `document.body.appendChild(renderer.domElement);` after. Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe `document.body.style.margin = '0';` Good.

Need maybe `document.body.style.overflow = 'hidden';` Good.

Need maybe `renderer.domElement.style.width = '100%';` setSize sets style width px. Fine.

Need maybe `window.innerWidth` etc. Good.

Potential issue `renderer.setSize` sets canvas style width/height. Body margin 0. Good.

Need maybe `scene.fog` affects sky? skyMat.fog=false. Good.

Need maybe `scene.fog` affects water? ShaderMaterial fog false default? We set `oceanMat.fog = false`? Actually ShaderMaterial default fog false? Material fog true? For ShaderMaterial, fog default false? I think ShaderMaterial has fog false by default? Not sure. We manually fog. Set `oceanMat.fog = false;` to avoid renderer injecting fog uniforms? If fog true but uniforms missing, could error? Set false. Good.
Need `skyMat.fog = false;`.
Need island material fog true default. Good.

Need maybe `oceanMat` `lights: false` default. Good.

Need maybe `oceanMat` `toneMapped: true` default. Good.

Need maybe `skyMat` `toneMapped: true`. Good.

Need maybe `skyMat` `depthWrite: false`. Good.

Need maybe `skyMat` `side: THREE.BackSide`. Good.

Need maybe `sky.renderOrder = -1`. Good.

Need maybe `sky.frustumCulled = false`. Good.

Need maybe `ocean.frustumCulled = false`. Good.

Need maybe `island.castShadow = true` and `receiveShadow = true`. Good.

Need maybe `boat.traverse` set cast/receive. Good.

Need maybe `sun.shadow.camera` covers. Good.

Need maybe `sun.shadow.mapSize` 2048. Good.

Need maybe `sun.shadow.bias` etc. Good.

Need maybe `renderer.shadowMap.enabled = true` before. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping`. Good.

Need maybe `renderer.toneMappingExposure = 1.05`. Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace`. Good.

Need maybe `renderer.setClearColor(0xcfe6f2, 1)`. Good.

Need maybe `scene.background = new THREE.Color(0xcfe6f2);` not necessary. Could set. But sky covers. Set clear color. Good.

Need maybe `camera.lookAt(0,2,0);` exact. Good.

Need maybe `camera.position.set(35,12,35);` exact. Good.

Need maybe no controls. Good.

Need maybe `camera.fov=55`. Good.

Need maybe `camera.near=0.1`, far=1000. Good.

Need maybe `renderer.setAnimationLoop(animate);` Good.

Let's think about shadow map and sun direction. Sun at (-66,26,-96) target origin. Shadow camera looks from sun to origin. Ortho ±50. The island and boat fit. But the shadow camera's up vector default (0,1,0). Light direction not vertical, okay. Shadow map covers. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.

Need maybe `sun.shadow.camera.near=1`, far=300. Light distance 120. Objects at origin distance 120, within. Boat distance from light maybe sqrt((12+66)^2+(14+96)^2+...) ~130. Within 300. Good.

Need maybe `sun.shadow.bias=-0.0004` and normalBias 0.02. Good.

Need maybe `sun.shadow.radius=2` for PCF? PCFSoft ignores? Fine.

Need maybe `sun.shadow.blurSamples` for VSM? no.

Need maybe `renderer.shadowMap.type=THREE.PCFSoftShadowMap`. Good.

Need maybe island self-shadow acne. normalBias. Good.

Need maybe leaves shadows. Good.

Need maybe boat shadows not visible on water. Fine.

Need maybe water not receive shadows. Fine.

Potential issue `ShaderMaterial` water doesn't write depth? default depthWrite true. Good.

Potential issue water plane at y waves, island at y heights. Depth. Good.

Potential issue ocean plane 500 with 256 segments, vertex shader computes 5 waves and gradient (5 cos) = 10 trig per vertex. 65k vertices => 650k trig per frame. Fine.

Potential issue fragment shader uses several sin/cos. Fine.

Need maybe water normal detail uses `p.y` which is z. Good.

Need maybe `float d1 = cos(p.x * 1.7 + p.y * 0.9 + t * 2.1);` etc. Good.

Need maybe `N = normalize(N + vec3(-0.035 * d1 - 0.02 * d3, 0.0, -0.035 * d2 - 0.02 * d4));` Good.

Need maybe `vec3 V = normalize(cameraPosition - vWorldPos);` Good.

Need maybe `float NdotV = clamp(dot(N, V), 0.0, 1.0);` Good.

Need maybe `float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 5.0);` Good.

Need maybe `vec3 R = reflect(-V, N);` Good.

Need maybe `vec3 skyRef = mix(uHorizonColor, uSkyColor, smoothstep(0.0, 0.65, R.y));` Good.

Need maybe `float shore = 1.0 - smoothstep(17.0, 32.0, length(p));` Good.

Need maybe `float shallowMix = clamp(shore * 0.75 + (vHeight + 0.9) * 0.18, 0.0, 1.0);` Good.

Need maybe `vec3 water = mix(uDeepColor, uShallowColor, shallowMix);` Good.

Need maybe `water += uShallowColor * pow(max(vHeight, 0.0), 2.0) * 0.25;` Good.

Need maybe `vec3 color = mix(water, skyRef, fresnel * 0.9);` Good.

Need maybe `vec3 H = normalize(uSunDir + V);` Good.

Need maybe `float spec = pow(max(dot(N, H), 0.0), 260.0) * 3.0 + pow(max(dot(N, H), 0.0), 28.0) * 0.18;` Good.

Need maybe `color += vec3(1.0, 0.82, 0.58) * spec;` Good.

Need maybe foam. Good.

Need maybe fog. Good.

Need maybe `gl_FragColor = vec4(color, 1.0);` Good.

Need maybe includes. Good.

Potential issue GLSL `smoothstep` with `uFogNear,uFogFar` if near<far. 70,240. Good.

Potential issue `distance(cameraPosition, vWorldPos)` built-in. Good.

Need maybe `uFogColor` linear. Good.

Need maybe sky `uSunDir` normalized. Good.

Need maybe sky sun disc `smoothstep(0.9994, 0.9998, sunDot);` If sunDot max 1, disc. Good.

Need maybe `float glow = pow(sunDot, 180.0) * 0.55 + pow(sunDot, 12.0) * 0.06;` Good.

Need maybe `vec3 col = sky + uSunColor * (disc * 5.0 + glow);` Good.

Need maybe `gl_FragColor = vec4(col, 1.0);` Good.

Need maybe sky gradient `float h = clamp(dir.y, 0.0, 1.0); vec3 sky = mix(uHorizonColor, uZenithColor, pow(h, 0.55));` Good.

Need maybe below horizon `if (dir.y < 0.0) sky = mix(uHorizonColor, uHorizonColor * 0.8, clamp(-dir.y * 4.0, 0.0, 1.0));` Good.

Need maybe `uHorizonColor * 0.8` GLSL vec3 * float. Good.

Need maybe `pow(h, 0.55)` h=0 okay.

Need maybe sky colors. Good.

Potential issue `skyMat` uses `depthWrite:false` but `depthTest` true. Good.

Need maybe `sky.renderOrder = -1`. Good.

Need maybe `scene.add(sky)`. Good.

Need maybe `scene.fog` color same as horizon. Good.

Need maybe `renderer.setClearColor(0xcfe6f2,1)`. Good.

Need maybe `scene.background` not set. Fine.

Need maybe `document.body` style. Good.

Need maybe final code. Let's write.

Wait: The user says "Reply with a single ```ts code block and nothing else." So final must be exactly code block. No explanation. Good.

Let's ensure no markdown outside. Good.

Let's produce code.

Before final, let's think if any hidden issue with `THREE.ShaderMaterial` and `#include <colorspace_fragment>` in r170. In r170, `colorspace_fragment` chunk might be named `colorspace_fragment` yes. In older r152, `colorspace_fragment`. Good. `tonemapping_fragment`. Good.

Potential issue `ShaderMaterial` with `gl_FragColor` and WebGL2 uses GLSL3? Three's ShaderMaterial defaults GLSL1, but WebGL2 renderer prepends `#version 300 es` only for GLSL3? Actually WebGLProgram uses GLSL3 for WebGL2? It converts? Three supports GLSL1 shaders on WebGL2 by prepending compatibility defines? It uses `#version 300 es` only if material.glslVersion === GLSL3. Otherwise it compiles GLSL1? WebGL2 supports GLSL1? WebGL2 requires GLSL ES 3.00? Actually WebGL2 supports GLSL ES 3.00 only? It may accept GLSL ES 1.00? WebGL2 contexts accept both? I think Three handles. Standard ShaderMaterial examples use gl_FragColor and work. Good.

Potential issue `#include <colorspace_fragment>` uses `gl_FragColor` and works. Good.

Potential issue `cameraPosition` in fragment. Good.

Potential issue `modelMatrix` in vertex. Good.

Potential issue `viewMatrix` in vertex. Good.

Potential issue `projectionMatrix`. Good.

Potential issue `position` attribute. Good.

Potential issue `normal` not used in water vertex. Fine.

Potential issue `uv` not used. Fine.

Potential issue `ShaderMaterial` default `lights:false`. Fine.

Potential issue `ShaderMaterial` default `fog:false`? We set false. Good.

Potential issue `oceanMat.fog = false;` after creation. Good.

Potential issue `skyMat.fog = false;`. Good.

Potential issue `oceanMat` uniforms include `uFogNear`, `uFogFar`. Good.

Potential issue `skyUniforms` include `uSunDir`, `uZenithColor`, `uHorizonColor`, `uSunColor`. Good.

Potential issue `sunDirection` used in both. Good.

Potential issue `sunDirection` normalized. Good.

Potential issue `sun.position.copy(sunDirection).multiplyScalar(120);` Good.

Potential issue `sun.target.position.set(0,0,0);` Good.

Potential issue `scene.add(sun.target);` Good.

Potential issue `sun.shadow.camera` left etc. Good.

Potential issue `sun.shadow.camera.updateProjectionMatrix();` Good.

Potential issue `sun.shadow.mapSize.set(2048,2048);` Good.

Potential issue `sun.shadow.bias` etc. Good.

Potential issue `sun.castShadow=true`. Good.

Potential issue `renderer.shadowMap.enabled=true`. Good.

Potential issue `renderer.shadowMap.type=THREE.PCFSoftShadowMap`. Good.

Potential issue `island.receiveShadow=true`. Good.

Potential issue `island.castShadow=true`. Good.

Potential issue `boat.traverse` cast. Good.

Potential issue `leaves.castShadow=true`. Good.

Potential issue `trunk.castShadow=true`. Good.

Potential issue `sun` exposed. Good.

Potential issue `__ocean` time function. Good.

Potential issue `__ready` after first frame. Good.

Potential issue `renderer.setAnimationLoop(animate);` Good.

Potential issue `clock.getDelta()` first frame 0. Good.

Potential issue `waveTime` increments. Good.

Potential issue `updateLeaves` every frame. Good.

Potential issue `leaves.instanceMatrix.needsUpdate = true;` Good.

Potential issue `updateBoat` every frame. Good.

Potential issue `boat.position.y = h + 0.42;` Good.

Potential issue boat stays within 25. Max bx 12.7, bz 14.5, distance 19.3. Good.

Potential issue boat at about (12,0,14). At t=0 bz=14.5. Good.

Potential issue island center origin. Good.

Potential issue island 30-50 across. Good.

Potential issue peak 5-15. Good.

Potential issue at least 5 palms. 7. Good.

Potential issue leaves one InstancedMesh with at least 30. 63. Good.

Potential issue sway update. Good.

Potential issue ocean at least 400. 500. Good.

Potential issue grid <=256. 256. Good.

Potential issue shadow map <=2048. 2048. Good.

Potential issue camera exact. Good.

Potential issue renderer size. Good.

Potential issue resize. Good.

Potential issue no external assets. Good.

Potential issue `document.body` no other HTML. Good.

Potential issue `window as any` exposures. Good.

Potential issue `tsc --strict` zero errors. Need be careful with `const leafData: LeafData[]` and `interface LeafData` before use. Good.

Let's write final code now.