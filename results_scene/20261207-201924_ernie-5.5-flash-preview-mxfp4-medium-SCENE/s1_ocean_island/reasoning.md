We need produce one TS file code block only. Need design. Need compile strict, import three and Sky addon. Must meet all. Need careful shader and JS wave match. Use ShaderMaterial for ocean. Ocean 512x512? at least 400. Segments <=256. Let's use PlaneGeometry(520,520,256,256) rotated -PI/2? Need shader handling. If use PlaneGeometry in XY then rotate mesh -PI/2, shader vertex displacement along z (local) maps to world y. Easier build plane manually or geometry rotateX(-PI/2), position attr local x,z, y=0. Shader displaces position.y. Then normal. Fine.

Waves at least 3. Use sine waves with directions, wavelengths, speeds, amplitudes. Height function in JS must exact. Need wave time match. Use uniform uTime updated. JS waveTime accumulated by elapsed? We can use elapsed from clock, but if tab pause clock delta? set time. We'll maintain waveTime via elapsed or dt. Use clock getElapsedTime gives stable. heightAt(time()) matching shader uniform. Better maintain waveTime using elapsedTime. In animate, waveTime = clock.getElapsedTime(); uniform. Expose time() returns currentWaveTime. Ensure first call before render.

Need shader normals from waves. Could compute analytic derivative from sine waves in vertex or fragment. Since waves simple sum sin, derivative easy. Need output vNormal, vWorldPosition, foam etc. Need sky reflection approximation. Could use scene fog. Sky addon adds mesh; ShaderMaterial sky not fogged. Water Fresnel reflection of sky: compute sky color analytically based on view and sun, maybe reflect direction and gradient. Could use built-in Sky for actual sky. Water can use fake sky based on reflected vector. Need good looking. Add sun specular. Deep/shallow. Foam near crests maybe based on height. Shore foam maybe distance to island radial. Need island shape. We can calculate shore distance in shader from island approximate? Could use radial 40? Island 30-50 across centered origin, maybe radius ~18 plus noise. Shore foam could use distance from origin > some radius. But ocean centered at origin, island center. Camera at 35,12,35 looking at 0,2,0. Boat at 12,0,14 within island? Island radius 18, boat at 18.4 distance just outside. Good.

Need island procedural 40 across, peak ~10. Use radial height with noise. Need vertex colors. Build geometry grid 128? Island maybe CircleGeometry? Could create radial grid? Easiest PlaneGeometry(46,46,128,128) displaced with radial falloff. Need avoid ocean overlap and sand. Geometry grid, y = islandHeight(x,z). Need island mesh receiveShadow. Height function. At center peak. At radius >22 height below sea? Geometry extends 46 across, edges underwater. Ocean at y 0 waves, island slopes into sea. Vertex colors based height and slope. Need at least 30-50 units across. 46.

Palm trees at least 5 on island, curved trunk and crown leaves all in one InstancedMesh at least 30. Need leaves instanced matrix each frame sway. Need trunks can be meshes? At least 5 palm trees with curved trunk and crown. Use cylinders segments or TubeGeometry for curved trunks; each palm group? Requirement all leaves one InstancedMesh. Trunks could be meshes, maybe 5 groups. Island Group exposed includes palms? leaves exposed. Ensure island receives shadows. Leaves cast shadow? not required but good maybe. Need sway update instance matrices every frame and needsUpdate. Need handle matrices. Leaves count = palms*7 maybe 42. Use plane/leaf geometry? No textures. Use custom leaf geometry, perhaps a tapered elongated shape with slight curve. Use one geometry, MeshStandardMaterial double side green. Instances all leaves. Need matrix per leaf with position at crown, orientation, scale. Sway by rotating around local axes using time and phase. Need store base transforms and update. Could create leaf geometry along +Y? Then instance matrix compose position, quaternion, scale. Sway via quaternion from Euler with wind. Need all leaves one InstancedMesh. At least 30. We'll do 6 palms * 8 = 48. Good.

Boat group primitives at least 3 meshes. Hull maybe use custom geometry? Requirement built from primitives (hull, deck/cabin, mast, sail; at least 3 meshes). Use hull from scaled sphere? Or use Capsule? Better hull with custom BufferGeometry? "built from primitives" maybe use CylinderGeometry rotated? A boat hull can be made from a scaled sphere half? Simpler: hull = new THREE.Mesh(new THREE.CylinderGeometry(1.1,0.55,3.8,16,1,false,0,Math.PI), material) rotated? Hmm. Could use CapsuleGeometry scaled? Boat length 4. Need nice. Maybe create hull from Lathe? But primitives allowed? Let's use a stretched sphere clipped? SphereGeometry(1,24,16) scaled (0.8,0.45,2.0) gives hull-ish, plus deck box, cabin box, mast cylinder, sail custom shape? Sail can be PlaneGeometry? triangular sail shape custom BufferGeometry, not primitive? Requirement boat built from primitives maybe at least 3 meshes. Sail could be shape geometry. Fine.

Better hull: use SphereGeometry(1, 24, 16, 0, Math.PI*2, 0, Math.PI/2)? A hemisphere scaled, but boat hull open top? We can use full sphere scaled, top half above water maybe. Add deck plane/box. Hull group casts shadows. Boat at (12,0,14). Need y follows heightAt + offset, pitch/roll sample. Need boat stays within 25 origin. It may drift slowly. If drift, ensure within 25. Could keep anchored with small circular drift radius 0.4 around (12,14), distance 18.4. Fine. Height each frame.

Pitch/roll: sample front/back along local forward and sides. Need orientation. Boat group rotation order maybe YXZ? We can set quaternion from yaw + pitch/roll. Need boat local axes. Boat length along Z? Hull scaled z=2.0. Forward local +Z. Position. Compute hF = heightAt(x + sin(yaw)*? Actually forward world direction based yaw. If local +Z rotated by yaw around Y: forward = (sin(yaw), 0, cos(yaw)). right = (cos(yaw),0,-sin(yaw)). Sample front/back at ±1.5 along forward, sides ±0.8 along right. pitch = atan2(hBack - hFront? Need sign). Boat local +Z forward. Rotation around X positive tilts +Z downward? In Three.js rotation X positive rotates +Z toward -Y? Let's verify: rotation around X: y' = y cos - z sin; z' = y sin + z cos. For point +Z (0,0,1), y'=-sin, so positive X rotation lowers front. If front height higher than back, need bow up => negative pitch. pitch = atan2(hBack - hFront, length) maybe. Roll around Z positive rotates +X toward +Y? For point +X, y'=sin, so positive roll raises starboard. If right side higher, need positive roll? Actually boat should tilt with water: if right side water higher, starboard rises => positive roll. roll = atan2(hRight - hLeft, width). Set rotation order YXZ? Euler(pitch, yaw, roll, 'YXZ') applies? Three Euler order YXZ means rotations? Could use quaternion: qYaw * qPitch * qRoll? Local pitch around X and roll around Z after yaw. Set boat.rotation.set(pitch, yaw, roll, 'YXZ')? In Three Euler order 'YXZ' means matrix = Ry * Rx * Rz? I think yes. Good.

Height offset: hull center maybe y = heightAt + 0.35. Boat group origin at waterline? Hull sphere center at y=0? If group y = water + 0.25, hull extends below/above. Fine.

Shadows: boat meshes castShadow true, island receive, ocean receive? ShaderMaterial can receive shadows only with custom? Not necessary. Directional shadow camera covers island and boat: left/right ±35, top/bottom ±35, near/far. Position sun direction. Need sun matching sky. Use Sky addon. Set sun position vector normalized * maybe. Sky uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG. Sun position. DirectionalLight position = sunDir * 80 maybe. Shadow camera around origin ±40. Need boat at 18 within. Shadow map 2048. renderer.shadowMap.enabled. Tone mapping ACESFilmic, outputColorSpace SRGB. Fog. Sky maybe scene.background? Sky mesh. Fog color horizon. Use scene.fog = new THREE.FogExp2(0xbcd7e8, 0.0035) maybe. Sky visible. Ocean far fades to fog. ShaderMaterial fog? Need include fog manually or use fog uniforms. We can implement fog in fragment using vWorldPosition distance and scene fog color/density. But ShaderMaterial doesn't auto fog unless fog:true and shader chunks. Could manually mix with uFogColor and exp2. Use cameraPosition built-in. Or include fog_pars. Simpler custom: float fogFactor = 1.0 - exp(-uFogDensity*uFogDensity*d*d); color = mix(color, uFogColor, fogFactor). Need match scene.fog. Use FogExp2 density 0.0045. Horizon at 260 distance -> factor ~0.75. Good.

Sky addon needs sun. Use Sky from 'three/addons/objects/Sky.js'. Need import. Sky is Mesh with ShaderMaterial. Scale 10000? Set sky.scale.setScalar(10000). sunPosition. Should render. Need scene.fog not affect sky? Sky material fog false default? fine.

Ocean shader details. Need geometry plane 520x520 segments 256. Use PlaneGeometry(520,520,256,256); rotateX(-Math.PI/2). Position attribute after rotate? geometry.rotateX modifies positions. Good. Shader vertex:
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vHeight;
varying float vFoam;

Wave function. Need same in JS. Let's define 4 waves maybe:
wave1 dir normalize(1.0,0.35), wavelength 18.0, amplitude 0.55, speed 1.2? For sine h = A * sin(k * dot(dir, xz) - omega*t + phase). k=2π/wavelength, omega = speed * k? If speed units/s, phase speed. Use speed maybe 2.2. Need clearly visible crest-to-trough 0.5-2. Sum amplitudes maybe 0.45+0.3+0.2+0.12 = 1.07 peak-to-trough 2.14. Good. Wavelengths 22, 13, 8.5, 5.0. Directions varied. Need wave time. Use `sin(k * dot(d, p) - omega * t + phase)`. JS same.

Could use Gerstner horizontal shift? Requirement heightAt ignores horizontal shift; if Gerstner, vertical displacement at undisplaced x,z. But horizontal shift complicates normals. Use sine sum easier. Need at least 3. We'll use 4. Sum.

Vertex:
vec3 pos = position;
float h=0.0;
vec2 grad=vec2(0.0);
for each wave:
float phase = k*dot(dir,pos.xz) - omega*uTime + phase0;
h += amp*sin(phase);
grad += amp*k*cos(phase)*dir;
pos.y += h;
vHeight = h;
vNormalW = normalize(vec3(-grad.x, 1.0, -grad.y)); // normal = normalize(-dh/dx,1,-dh/dz)
vWorldPos = (modelMatrix * vec4(pos,1)).xyz;
gl_Position = projectionMatrix * viewMatrix * vec4(vWorldPos,1.0); or modelViewMatrix * vec4(pos,1). Since mesh at origin no transform. Use modelMatrix.
Need world normal with model matrix? no rotation. Fine.

Fragment:
uniform vec3 uSunDirection; uSunColor; uDeepColor; uShallowColor; uSkyColor; uHorizonColor; uFogColor; uFogDensity; uTime; maybe cameraPosition built-in.
Need normal. vNormalW normalized.
viewDir = normalize(cameraPosition - vWorldPos);
fresnel = pow(1.0 - max(dot(normal, viewDir),0.0), 3.0) maybe Schlick. reflectDir = reflect(-viewDir, normal); skyColor = mix(horizon, zenith, smoothstep...). Sun spec = pow(max(dot(reflectDir, sunDir),0), 300)*sunColor*...; also broad spec.
Water color deep/shallow based height and maybe distance. `float shallow = smoothstep(-0.8, 0.8, vHeight);` mix deep/shallow. Add subsurface? `waterColor = mix(deep, shallow, shallowFactor)`. Add fresnel sky. Specular. Foam near crests: `foam = smoothstep(0.55, 0.95, vHeight) * 0.35;` plus shore foam based radial distance. Need island radius approximate. Since island 46 across radius 23, shoreline around radius maybe 19-22 depending. Use radial distance from origin; foam near radius 18-23 with noise? In fragment, `float r = length(vWorldPos.xz); float shore = smoothstep(16.0, 20.0, r) * (1.0 - smoothstep(22.0, 26.0, r));` but island covers center. Ocean under island hidden. Foam ring around island at radius ~20. Good. Add animated foam with sin. `foam += shore * (0.35 + 0.25*sin(...))`. Need not too much. Mix white.

Need transparent? Water opaque. Good.

Need maybe use derivatives for normal? Analytic enough.

Need sun direction in shader. Define JS const SUN_DIR = new THREE.Vector3(-0.55, 0.45, -0.7)? Need sun visible in sky. Camera at (35,12,35) looking origin. Sun should be visible maybe behind island? If sun direction from origin toward sun. Sky sun position. If sun at (-0.5,0.35,-0.8), from camera looking toward origin, sun is behind island? Camera direction (-35,-10,-35), sun direction (-0.5,0.35,-0.8) roughly same direction, visible above island. Good. Light position = sunDir * 100. DirectionalLight target origin. Shadows. Sun elevation maybe 0.45 normalized. Sky sun. Need sky sun visible. Use sunDir normalized (-0.55,0.42,-0.72). Light color warm. Hemisphere sky blue/ground sand.

Need tone mapping exposure maybe 0.9. Sky addon with ACES. Use renderer.toneMappingExposure = 0.8? Sky can be bright. We'll set 0.9.

Island geometry. Need create height function with radial falloff and noise. Use deterministic pseudo-noise (sin combos) no external. Height:
r = sqrt(x^2+z^2)
base = 10.5 * exp(-(r/12)^2)? At r=0 10.5, at 18 2.3, at 23 0.5, at 30 0.02. Need 30-50 across. Add ridge/noise. Use `falloff = smoothstep(24, 4, r)`? Actually 1 inside, 0 outside. `h = 9.5 * pow(max(0,1 - r/23), 1.6)` plus noise * falloff. At r=0 9.5, r=18 9.5*(0.217)^1.6=0.83, too low. Need slope into sea. Maybe radius 20. Peak 10. `h = 10.5 * smoothstep(24.0, 0.0, r)`? smoothstep with edge0 24 edge1 0 reversed? GLSL smoothstep undefined if edge0>=edge1? JS custom. Use `falloff = Math.pow(Math.max(0, 1 - r/24), 1.4)`. At r=18: (0.25)^1.4=0.144*10.5=1.5. Shore at ~20. Good. Add noise 1.2*falloff*(sin...). Island across 48. At r=24 h=0. Need below water edges. Add `-0.8 * smoothstep(18,26,r)` maybe. But plane extends 46; edges below. Fine.

Need vertex colors: height relative water. Sand near water (h<1.2), grass higher, rock on steep slopes/high. Use color based h and slope. Compute normals after displacement? PlaneGeometry indexed; computeVertexNormals. For color per vertex, need slope approximate from height samples. Could compute normal after geometry computeVertexNormals then color based normal.y. But vertex colors set after normals. Use position y. For each vertex, h = y. slope = 1 - normal.y. Colors:
sand #d9c08a, grass #4f7a3a, dark grass #2f5a2a, rock #7a7468. Mix by h and slope. At h<1.0 sand; 1-2.5 mix sand/grass; >2.5 grass; steep slope rock. Add variation noise. Need island receives shadows. MeshStandardMaterial vertexColors true roughness 0.9. Could add flatShading? no.

Need maybe add some rocks? Not required. Could add a few boulders? Nice but keep simple. Maybe add 3 rocks as dodecahedrons near shore, cast/receive. But island group. Fine. However performance.

Palm trees. Need positions on island where height > 1.5 and slope not too steep. Choose fixed positions around center radius 6-14. At least 5. Compute y = islandHeight(x,z). Need curved trunk. Use TubeGeometry along CatmullRomCurve3 points from base to top with curve. Each palm group? Trunk mesh castShadow. Need leaves all one InstancedMesh. Need leaves base transforms at crown positions. Need crown top positions. For each palm, trunk curve points: base (x,y,z), mid offset, top. Use CatmullRomCurve3. TubeGeometry(curve, 8, 0.12, 6, false) maybe. Trunk material brown. Add slight taper? Tube constant radius; okay. Could use Cylinder segments? Curved trunk requirement, TubeGeometry good. At least 5. Crown leaves 8 each. Leaf geometry custom. Need leaves one InstancedMesh. Need leaf geometry oriented. Let's design leaf geometry as a flat tapered blade along +Y? Use BufferGeometry with vertices for a curved leaf. Could use PlaneGeometry(0.35, 2.2, 1, 6) and modify vertices to taper and curve. But PlaneGeometry lies XY. We can create custom leaf along +Y with width in X, slight curve in Z. Vertices rows. Use triangles. Simpler: `new THREE.PlaneGeometry(0.45, 2.4, 1, 8);` then modify position: for each vertex, y from -1.2 to 1.2; width taper = sin(pi*(y+1.2)/2.4) maybe; x *= taper; z = 0.25 * (y+1.2)^2? Need leaf extends from base at y=0 to tip y=2.4. Plane centered; translate y +1.2. Then taper. Could use `PlaneGeometry(0.5, 2.4, 1, 8); geometry.translate(0,1.2,0);` then loop positions: y 0..2.4, t=y/2.4, width = sin(pi*t)^0.7 maybe base narrow? Palm leaf base narrow, widest mid, tip pointed. x *= (0.15 + 0.85*sin(pi*t))? At base t=0 width 0.15*0.5=0.075, mid full, tip 0.075 not pointed. Use `width = Math.sin(Math.PI * Math.pow(t,0.7))` maybe tip 0. At t=0 0, t=1 0. Need base maybe 0.1. `width = 0.15 + 0.85*Math.sin(Math.PI*t)` gives tip 0.15. Better `width = Math.sin(Math.PI * t) * (1.0 - 0.3*t)`; at t=1 0. Good. x *= width. z = 0.35 * t*t maybe curve downward? Leaf local +Y, curve in +Z. Then instance orientation. Material DoubleSide, color green, roughness 0.8. Could use vertex colors gradient? MeshStandardMaterial color. Add slight emissive? no.

But all leaves in one InstancedMesh, material can be MeshStandardMaterial. Need castShadow maybe true; receiveShadow maybe true. 48 instances. Sway update matrices every frame. Need base positions/quaternions/scales/phases. For each leaf, base position at crown top plus small offset. Orientation: leaves radiate outward and droop. We can define quaternion from Euler. Need leaf local +Y direction. To make leaf point outward/down, rotate around Z? Let's reason. Leaf extends +Y. Want direction outward radial with downward component. Could construct quaternion aligning +Y to direction vector. Use `quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize())`. Then add twist around local Y? For each leaf, direction = radial outward with y component maybe 0.2 to -0.4. Use angle around crown. dir = (cos(a)*0.9, 0.25 + variation, sin(a)*0.9).normalize. Then quaternion. Add random roll around direction? Could multiply quaternion by rotation around Y local? Since leaf flat, twist. Use `q.multiply(new Quaternion().setFromAxisAngle(Y, twist))`. Base scale maybe 0.8-1.2. Sway: update quaternion = baseQuat * deltaQuat? Need sway in wind. Could apply small rotation around world X/Z or local. Simpler each frame compute Euler sway: `euler.set(swayX, 0, swayZ)` and q = baseQ * qSway? But baseQ orientation. We can compose `q.copy(baseQuat).multiply(swayQuat)` where swayQuat from Euler(swayX, 0, swayZ). This rotates in local coordinates. Need visible. amplitude 0.08 rad. Also position maybe slight. Update matrix compose(position, q, scale). instanceMatrix.needsUpdate = true. Good.

Need leaves cast shadows? InstancedMesh castShadow true. Shadow map 2048. Fine.

Need palm trunk positions. Use fixed array maybe 7 palms:
[-8, -5], [7,-7], [10,4], [-4,9], [1,-12], [-12,2], [4,12]? Need within island radius <16 and height >1.5. Island height at r=12: 10.5*(1-0.5)^1.4=3.97 plus noise. Good. At r=16: 10.5*(0.333)^1.4=2.36. Good. Use 7 palms * 8 = 56 leaves. At least 30. Fine.

Need island height function deterministic. We'll define `islandHeight(x,z)` with radial and noise. Need same for palm placement. Use smooth pseudo noise:
```
function islandHeight(x,z){
 const r=Math.hypot(x,z);
 const falloff=Math.pow(Math.max(0,1-r/24),1.45);
 const n = Math.sin(x*0.55+1.3)*Math.cos(z*0.47-0.7)*0.55
          + Math.sin(x*0.23-z*0.31+2.1)*0.35
          + Math.cos(x*0.9+z*0.7)*0.18;
 let h = 10.8*falloff + n*falloff*1.6;
 h -= 0.9 * smoothstep(20,27,r); // maybe
 return h;
}
```
At center h=10.8 + noise*1.6 maybe 10.8. Peak 5-15. Good. At r=20 falloff=(1-0.833)^1.45=0.077*10.8=0.83 + noise*0.12 - maybe 0.0. Shore around 20. Island across 48. Good. But boat at r=18.4, island height at boat maybe 1.4? Boat at (12,14) r=18.44, island h maybe 1.5, could intersect boat? Boat floats at y water+0.3, island at that point maybe above water, boat would be on land! Need boat next to island, not on it. Island centered origin radius 24, boat at 18.4 inside island slope. Requirement boat at about (12,0,14), island 30-50 across. If island radius 24, boat inside. Need island maybe 30-50 across means diameter 30-50, radius 15-25. Boat at 18.4 could be just outside if island radius ~15. But "about 30 to 50 units across" could be 34 across radius 17, boat at 18.4 just outside. Need island height at boat near 0. Let's set island radius 17.5, diameter 35. Height function falloff 1-r/18.5 maybe. At r=18.4 h ~0.0. Good. Island across 37. Boat at 18.4 just offshore. Great. Use radius 19 maybe. At r=18.4 falloff=(1-0.968)^1.4 tiny. Good. Island diameter 38. Peak 10.8. Palm positions within r<13. Good.

Set island geometry size 44 (extends to 22) but height zero beyond 19. Ocean visible. Island across ~38. Good.

`falloff = pow(max(0,1-r/19.5),1.5)`. At r=18.4: (0.0564)^1.5=0.0134*10.8=0.145 plus noise small. Boat at water, island h 0.1 maybe okay. Boat hull extends, might touch shore but okay. Could set boat at 12,14 exactly. Island shore maybe at 18.5. Boat just outside. Good.

Need boat stays within 25. Drift small around base. Use base (12,14), drift = 0.35*sin(t*0.05), etc. r max 18.8 <25.

Ocean size 520, segments 256. Good.

Need camera exactly (35,12,35) lookAt (0,2,0). No controls. Set camera.position.set(35,12,35); camera.lookAt(0,2,0). FOV maybe 50. Near 0.1 far 2000.

Need renderer append canvas. Set pixel ratio min(devicePixelRatio,2) maybe. Size. Resize.

Need animate with setAnimationLoop. Use clock. Need first frame ready after render. `let firstFrame = true;` in animate after renderer.render, if firstFrame set __ready true. Need expose before? Expose after setup. Fine.

Need window any types. In TS strict, `(window as any).__scene = scene;` okay. Need no unused? no noUnused not specified. But strict includes noImplicitAny etc. Need type all.

Potential TS issues with Sky import types? three/addons types included? In modern three package, addons have types? `three/addons/objects/Sky.js` module declaration maybe. With moduleResolution? The file compile with tsc --strict. If no tsconfig, default module resolution? Import 'three/addons/objects/Sky.js' may error cannot find module if types not resolved. But requirement says addons from 'three/addons/...'. We can use. In three npm package, examples/jsm has .d.ts? Actually three package includes types for addons? Since r150? `three/addons/*` path maps? package exports? TypeScript may resolve. We'll assume. Could avoid Sky addon and build gradient sky dome ourselves to avoid import issues, but requirement allows gradient sky dome. It says sky: gradient sky dome or Sky addon. We can build custom sky dome ShaderMaterial, no addon import. That avoids addon type issues and external. But developer hard rule says addons from 'three/addons/...' if used. Not mandatory. We can create sky dome ourselves. But "visible sun position" can add sun disc sprite/mesh. A gradient sky dome with sun glow in shader. This may be easier and more controllable. Need no external assets. Use large sphere BackSide ShaderMaterial with gradient and sun. Add sun disc? In shader, sun = smoothstep on dot(dir,sunDir). Visible. Good. No Sky addon. But user specifically "A sky: a gradient sky dome or the Sky addon". Gradient dome qualifies. Need directional light matching. Good. Avoid addon import entirely. But hard rule says import Three as. Fine.

Need sky dome shader. SphereGeometry(900,32,16) BackSide, depthWrite false, fog false. Vertex pass world direction. Fragment gradient based normalized vWorldPosition? Since sphere centered at camera? If sky sphere at origin radius 900, camera at 35,12,35, direction from camera to vertex not exactly normalized position but okay. Better vertex `vWorldDir = normalize(position);` since sphere centered origin, camera near center. Gradient based y. Sun dot. Colors: zenith deep blue #2a6fb0, horizon #cfe6f2, sun warm. Add sun disc and glow. Need tone mapping? ShaderMaterial toneMapped default true? ShaderMaterial toneMapped true? I think yes. Colors in linear? We can set colors via new Color(hex) which converts? In ShaderMaterial uniforms colors are linear? THREE.Color from hex in r152 with color management converts sRGB to linear? `new THREE.Color(0x...)` stores linear? Actually Color.setHex assumes SRGB and converts to working color space if color management enabled. Uniform vec3 gets linear. Output renderer tone maps and sRGB. Good.

Sky shader:
```
varying vec3 vDir;
void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
```
But modelView includes camera; sphere at origin. For sky, if camera moves, direction from origin not camera. Camera fixed. Fine.
Fragment:
```
vec3 dir=normalize(vDir);
float h=clamp(dir.y*0.5+0.5,0,1);
vec3 col=mix(uHorizon,uZenith,pow(max(dir.y,0.0),0.55));
float sunDot=max(dot(dir,uSunDir),0.0);
col += uSunColor * pow(sunDot, 800.0)*3.0; // disc
col += uSunColor * pow(sunDot, 12.0)*0.25; // glow
// horizon haze
col = mix(col, uHorizon, smoothstep(0.0,-0.15,dir.y)?) 
gl_FragColor=vec4(col,1.0);
```
Need below horizon maybe ocean covers. Sphere lower half maybe horizon color. Use `float up = max(dir.y,0.0); vec3 col = mix(uHorizon, uZenith, pow(up,0.55));` For dir.y<0 horizon. Add sun. Tone mapping. Set `depthWrite:false`, side BackSide. Render order -1? Sky should render behind. With depthWrite false and depthTest false? If depthTest false and render first, okay. Set `depthWrite:false`, `depthTest:false`? If depthTest false, drawn over? Render order -1000 ensures first, then ocean draws over. But if depthTest false and render first, fine. Set sky.renderOrder=-1000. Or depthWrite false, depthTest true; sphere far, ocean closer. Fine. Use depthWrite false, side BackSide, fog false. It will be behind due depth. Good.

Need sun visible. Directional light position = sunDir*120. Shadow camera. `sun.shadow.camera.left=-40` etc. Need target at 0. Add target to scene? DirectionalLight target default (0,0,0) but must add target to scene if changed. Not changed. Position set. shadow camera near 1 far 300. mapSize 2048. bias -0.0005 normalBias 0.02. Good.

Need hemisphere light. `new THREE.HemisphereLight(0xbfe3ff, 0x6b5a3e, 0.8)`. Ambient maybe 0.2. Tone mapping.

Need fog. `scene.fog = new THREE.FogExp2(0xbcd7e8, 0.0045);` But sky shader not fog. Ocean custom uses same color/density. Island standard fog automatically. Boat standard fog. Good.

Need ocean shader with fog. Use `uFogColor` color. Need match scene fog color. `new THREE.Color(0xbcd7e8)`. In shader mix. Note ShaderMaterial output linear; fog color uniform linear. Good.

Need maybe water receives sun shadows? Not necessary. But boat shadow on water would be nice. ShaderMaterial can't receive shadows easily. Could fake boat shadow? Not required. Boat casts shadows on island? Boat far from island maybe. Shadows on water absent. Requirement only boat meshes cast shadows. Good.

Need ocean plane at y=0. Island geometry at y heights. Boat y. Sky.

Need maybe add a few clouds? Not required. Could add procedural clouds in sky shader? Nice but not necessary. Maybe add subtle cloud bands using noise? No external. Could make sky more game-like with sun and gradient. Add a few cloud puffs? Could be meshes? Keep simple.

Need realistic water. Shader with normal, fresnel, spec, foam. Need ensure wave normals and height match. Use same constants in JS and GLSL. Could generate GLSL wave code from JS constants? To ensure match, define arrays and inject? Simpler duplicate carefully. But requirement match. We can define constants in TS and build shader string using template with constants? That ensures. But GLSL code needs constants. We can create `const WAVES = [...]` and generate GLSL lines. Then JS heightAt uses same. Good. Need wave time. Use `uTime`. In vertex shader, loop unrolled generated. Use `const waveGLSL = WAVES.map(...).join('\n');` with dir normalized? JS dirs normalized. GLSL use vec2 constants. For each:
`h += A * sin(k * dot(vec2(dx,dz), pos.xz) - omega * uTime + phase);`
`grad += A*k*cos(...) * vec2(dx,dz);`
Need `k`, `omega`. JS heightAt:
```
let h=0;
for (const w of WAVES) {
 const phase = w.k*(w.dx*x+w.dz*z) - w.omega*t + w.phase;
 h += w.amp*Math.sin(phase);
}
return h;
```
Matches.

Need wave time. Use clock elapsed. `const waveTime = clock.getElapsedTime();` But if using clock.getDelta? We can maintain `let waveTime=0;` and in animate `const dt = Math.min(clock.getDelta(),0.05); waveTime += dt;` This is motion delta. Requirement motion use delta/elapsed. Good. But if tab inactive, waveTime slows; okay. Use clock.getDelta. Need first frame dt maybe. `const clock = new THREE.Clock();` animate:
```
const dt = Math.min(clock.getDelta(), 0.05);
waveTime += dt;
ocean.material.uniforms.uTime.value = waveTime;
...
```
HeightAt uses waveTime. time() returns waveTime. Good. Boat uses time. Leaves use waveTime or elapsed. Use waveTime.

Need boat update before render. Boat y = heightAt(x,z,waveTime)+0.28. Pitch/roll. Need boat position drift. Use base + small sin. `const bx = 12 + Math.sin(waveTime*0.07)*0.35; const bz=14+Math.cos(waveTime*0.05)*0.3;` within. yaw maybe base -0.6 + sin*0.05. Need boat orientation. Use yaw = -0.65? Camera at (35,35), boat at (12,14), view. Boat local +Z forward. Fine.

Sampling:
```
const forward = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw));
const right = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw));
const hF = heightAt(bx + forward.x*1.6, bz + forward.y*1.6, waveTime);
...
const pitch = Math.atan2(hB - hF, 3.2); // if back higher, bow down? Wait earlier: positive X rotation lowers +Z (front). If hF > hB, bow should up => negative pitch. hB-hF negative => negative. Good.
const roll = Math.atan2(hR - hL, 1.6); // positive roll raises +X (right). If hR>hL, right up positive. Good.
boat.rotation.set(pitch, yaw, roll, 'YXZ');
```
But `boat.rotation.set` with order string accepted? Euler.set(x,y,z,order?) yes. Need `boat.rotation.order = 'YXZ'` maybe. Use `boat.rotation.set(pitch, yaw, roll, 'YXZ');` TS signature order?: EulerOrder. okay.

Need boat group position y = height + 0.3. Boat hull center? If hull sphere center at y=0.2? Let's design boat group origin at waterline. Hull mesh sphere scaled (0.85,0.5,2.0) position y=0.15. So bottom -0.35, top 0.65. Group y = water+0.15? Then bottom -0.2. Good. Set group y = h + 0.18. Deck at y=0.55. Cabin y=0.9. Mast y=2.2. Sail. Boat length 4. Hull sphere scale z=2.0 gives length 4. Good.

Hull material maybe white with roughness 0.4, metalness 0.05. Add colored stripe? Could add second hull mesh? At least 3. Use hull sphere, deck box, cabin box, mast cylinder, sail custom. 5 meshes. Cast shadows. Add small details: cabin windows? Could add black boxes? Maybe not necessary. But game-like. Add cabin with windows as dark boxes? That adds meshes. Fine. But keep.

Sail: triangular shape. Use BufferGeometry with vertices (0,0,0), (0,2.2,0), (1.4,0.2,0)? Need plane in XY? Mast at z? Boat forward +Z, sail should be in X-Y plane? Actually sail plane vertical along boat length? A sail on mast, plane maybe X-Y (across beam) or Z-Y (fore-aft). For visual from camera, use triangular sail in local X-Y plane at z=0.2. But boat forward +Z, sail across beam? Real sail along fore-aft (Z-Y). Camera sees side. Let's make sail in local Y-Z plane, offset x=0.05, vertices (0,0.8,0), (0,3.0,0), (0,0.9,1.6). But plane normal X. DoubleSide. It will be visible. Use BufferGeometry positions. Material white/cream, side DoubleSide, roughness 0.8. Cast shadow. Maybe add boom cylinder. Good.

Need boat group meshes castShadow. Traverse set castShadow true. Some receive? no.

Need island mesh receiveShadow true. Palm trunks cast/receive. Leaves cast. Rocks cast/receive.

Need maybe add ambient. Good.

Need ocean geometry at y=0. `const oceanGeo = new THREE.PlaneGeometry(520,520,256,256); oceanGeo.rotateX(-Math.PI/2);` After rotate, position y ~0. Shader uses position.xz. Good. Mesh frustumCulled false? Large plane, camera inside, bounding sphere maybe okay. Set frustumCulled=false to avoid disappearing. Ocean renderOrder maybe 0. Island above.

Need water shader precision. Use `precision highp float;`? ShaderMaterial adds. Fine.

Need sky sphere maybe radius 800, camera far 2000. Ocean 520 extends to 260, sky 800. Fog far. Good.

Need renderer clear color? Sky covers. Set clear color horizon.

Need shadows on island. Directional light shadow camera covers island and boat. Sun position maybe (-60,55,-80) normalized. Shadow camera left/right ±40, top/bottom ±40. But directional shadow camera is oriented from light to target. Coverage in light space. Island radius 20, boat at 18. ±40 enough. map 2048. Good.

Need island geometry vertex colors. Use PlaneGeometry(44,44,128,128); rotateX(-PI/2); loop positions set y=islandHeight(x,z). Then computeVertexNormals. Then colors based on y and normal. But after compute normals, position attr. Need color attr. Use `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors,3));`. Material vertexColors true. Need color values linear? `new THREE.Color(hex)` and push r,g,b. Color management converts. Good.

Need maybe island edges below water. At r>19.5 height 0? Our function with falloff zero and subtract? If h=0 exactly at edges, z-fighting with ocean at y=0. Need set edges below water e.g. -1.5. Add `-1.2 * smoothstep(18.5, 23.0, r)`? At r=22, -1.2. At center 0. At shore around 19, maybe -0.1. Good. But heightAt for palms only inside. Island mesh extends 44 (r max 31 at corners) below -1.2. Ocean covers. Good. Use smoothstep JS helper.

`function smoothstep(edge0, edge1, x){ const t=Math.min(1,Math.max(0,(x-edge0)/(edge1-edge0))); return t*t*(3-2*t); }`
Island height:
```
const r=Math.hypot(x,z);
const falloff=Math.pow(Math.max(0,1-r/19.5),1.5);
const n = ...;
let h = 10.8*falloff + n*falloff*1.8;
h -= 1.4*smoothstep(18.0,24.0,r);
return h;
```
At r=18.4 smoothstep(18,24,18.4)=~0.02*1.4=0.03; falloff (1-0.9436)^1.5=0.0134*10.8=0.145 + noise. Boat at water maybe island 0.1. Fine. At r=19.5 falloff 0, subtract 1.4*smoothstep(18,24,19.5)=1.4*0.156=0.22. Shore around 19.2. Good.

Need palm positions with height >1.2. Choose:
[-7,-4], [6,-6], [9,3], [-3,8], [1,-11], [-10,1], [4,10]? r: 8.06,8.49,9.49,8.54,11.05,10.05,10.77. Heights: r=11 falloff (1-0.564)^1.5=0.288*10.8=3.11. Good. 7 palms. Leaves 7*8=56.

Need trunk curve. For each palm:
base = (x, islandHeight(x,z)-0.1, z)
top = base + (leanX, height, leanZ) where height 3.5-5.0. Curved. Use CatmullRomCurve3 points:
p0 base
p1 base + (lean*0.2, h*0.35, ...)
p2 base + (lean*0.7, h*0.75, ...)
p3 top
TubeGeometry(curve, 10, 0.13, 6, false). But TubeGeometry radius constant. Could use `curve` and `TubeGeometry`. Trunk material brown. Add rings? no.
Crown top = p3. Leaves base at top. Need leaf matrices. Store leaf data with position, quaternion, scale, phase. For each palm, 8 leaves. Angle = i/8*2π + palmIndex*0.7. Direction outward with y component. Use `dir = new THREE.Vector3(Math.cos(angle)*0.9, 0.15 + 0.25*Math.sin(i*1.7+palmIndex), Math.sin(angle)*0.9).normalize();` But leaf local +Y aligned to dir. If dir has y positive, leaves point upward/outward. Palm leaves often arch outward/down. Use y component 0.1 to -0.2. If negative, droop. Let's set y = 0.25 - 0.35*(i%3)/2? Hmm. Use `0.15 + 0.15*Math.sin(...)`. Mostly upward. Then geometry curves in +Z local, which after orientation may droop. Good.

Need leaf geometry base at y=0, extends +Y. Instance position at crown top. Scale maybe 0.9-1.3. The leaf length 2.4*scale ~2.5. Crown radius ~2.5. Good.

Sway: each leaf phase. `const sway = Math.sin(waveTime*1.7 + phase)*0.10 + Math.sin(waveTime*0.7+phase*1.3)*0.04;` qSway Euler(sway*0.7, 0, sway). But local axes after base orientation? Multiplying base by local sway rotates leaf around its base local axes. Good. Need maybe wind direction consistent. Use `swayX = Math.sin(...)*0.08`, `swayZ = Math.cos(...)*0.06`. Compose. Update all 56 matrices each frame. Fine.

Need leaves InstancedMesh count 56. Set `instanceMatrix.setUsage(THREE.DynamicDrawUsage)`. `frustumCulled=false` maybe because instances move and bounding sphere? Set false. castShadow true. receiveShadow false. Material side DoubleSide. Could set `alphaTest`? no texture. Geometry is solid tapered. Good.

Need leaf geometry normals. PlaneGeometry has normals +Z. After modifying positions, computeVertexNormals. DoubleSide. Good.

Need leaf color variation? InstancedMesh supports instanceColor. Could set colors per instance for variation. Nice. `leaves.setColorAt(i, color)` and `instanceColor.needsUpdate`. Material vertexColors? For InstancedMesh instanceColor works with material? It multiplies. Need material color white. Set colors green variations. Good. But if material color green and instance color green, multiply dark. Set material color white, instance colors. Use `new THREE.Color().setHSL(0.27+...,0.5,0.35)`. Good. Need `leaves.instanceColor!.needsUpdate = true` after. Strict non-null. Could skip instanceColor for simplicity. But visual. We'll do.

Need maybe add palm coconuts? not required.

Need rocks. Add 4 dodecahedron meshes near shore. Use `new THREE.DodecahedronGeometry(1,0)`, scale random, position at radius 16-18, y=islandHeight+0.2. Material gray. Cast/receive. Add to island group. Good. But island group includes island mesh and palms? Requirement expose island Mesh or Group. We can create `const island = new THREE.Group();` add islandMesh, palms, rocks. Expose. Leaves separate but can also add to island? If leaves added to island group, exposed leaves. Fine. But island group receives shadows? Group no. Mesh receives. Good. Add leaves to island group? Then island group contains leaves. Fine. But leaves InstancedMesh world positions? If added to island group at origin no transform. Good. Or add to scene separately. Requirement island receives shadows. Fine.

Need boat group add to scene. Expose.

Need ocean mesh maybe name. Expose __ocean object with heightAt and time. Need heightAt function uses WAVES and time parameter. `const ocean = { heightAt(x:number,z:number,t:number):number {...}, time():number { return waveTime; } };` But waveTime declared later? Need define before? Use `let waveTime = 0;` before. Expose after. `(window as any).__ocean = ocean;`.

Need time() returns shader time right now. In animate update uniform before render. If called between frames, returns last waveTime. Good. After first frame. Fine.

Need first frame ready. `let firstFrame = true;` animate:
```
renderer.render(scene,camera);
if (firstFrame) { firstFrame=false; (window as any).__ready=true; }
```
Set animation loop. Good.

Need window resize. `window.addEventListener('resize', onResize);` update camera aspect, renderer size. Also pixel ratio? set on init. On resize maybe setPixelRatio again? not necessary. Use renderer.setSize(window.innerWidth, window.innerHeight). Camera aspect. Good.

Need renderer append. `document.body.appendChild(renderer.domElement);` CSS? Page no other HTML. Need canvas fill. Set style width/height 100%, display block. `renderer.domElement.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;display:block;';` Body margin? Could set document.body.style.margin='0'; overflow hidden. Fine. No other HTML.

Need output color space. `renderer.outputColorSpace = THREE.SRGBColorSpace;` Tone mapping ACESFilmic. `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.95;` shadowMap enabled, type PCFSoftShadowMap. `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`.

Need maybe physicallyCorrectLights? In newer three, useLegacyLights removed? Don't set. Light intensities. Directional 3.0? With ACES, physically correct. Hemisphere 0.8. Ambient 0.2. In three r155+, lights use physical units? Directional intensity 3 okay. Use sun intensity 3.2. Hemisphere 0.9. Good.

Need sky shader colors. Use uniforms:
uZenith = new Color(0x2b6fa8) maybe. uHorizon = new Color(0xcfe8f5). uSunColor = new Color(0xfff2cc). uSunDir = sunDir. In fragment, sun disc `pow(sunDot, 1200.0)*8.0` maybe. With ACES, bright. Glow `pow(sunDot, 16.0)*0.35`. Add horizon haze. Need visible sun. Sun direction y=0.42, from camera view maybe. Good.

Need ocean colors. Deep 0x063b52, shallow 0x1fa3a8? Tropical. `uDeepColor = new Color(0x073b4c)`, `uShallowColor = new Color(0x1fb6b0)`. Sky reflection color maybe use sky colors. In fragment compute reflected sky:
```
vec3 R = reflect(-viewDir, N);
float up = clamp(R.y,0.0,1.0);
vec3 skyRef = mix(uHorizonColor, uZenithColor, pow(up,0.5));
float sunSpec = pow(max(dot(R, uSunDir),0.0), 350.0);
vec3 spec = uSunColor * sunSpec * 2.5;
float broad = pow(max(dot(R,uSunDir),0.0), 24.0)*0.15;
```
Fresnel `f0=0.02; fresnel = f0 + (1-f0)*pow(1-dot(N,V),5)`. Water at grazing high. Mix waterColor with skyRef by fresnel*0.85. Add spec. Foam. Add small sparkle? Could add high-frequency normal perturbation? Our normals from waves only. At distance, waves visible. Could add detail normal in fragment using sin functions? But must match height? Normals can have extra detail not in height? Requirement normals from waves. Extra detail okay but heightAt only vertical. But if normal detail not in height, slight mismatch. Avoid.

Need water color shallow based on height and distance to shore. `float shallowFactor = smoothstep(-0.6, 0.9, vHeight) * 0.7 + shore*0.3;` But deep/shallow color. Add `float depthTint = smoothstep(0.0, 1.0, vHeight);` Mix. `vec3 waterCol = mix(uDeepColor, uShallowColor, clamp(0.25 + vHeight*0.35 + shore*0.4,0,1));` Good.

Foam:
```
float crestFoam = smoothstep(0.55, 1.0, vHeight) * 0.55;
float r = length(vWorldPos.xz);
float shoreBand = smoothstep(17.0,19.0,r)*(1.0-smoothstep(20.5,23.0,r));
float foamPattern = 0.5+0.5*sin(r*4.0 - uTime*2.0 + sin(vWorldPos.x*0.7)*2.0);
float shoreFoam = shoreBand * (0.35 + 0.35*foamPattern);
float foam = clamp(crestFoam + shoreFoam,0.0,0.85);
vec3 col = mix(waterCol, vec3(0.9,0.95,0.95), foam);
```
Need foam near shore around island radius ~19.5. Good. But ocean under island hidden. Ring visible.

Need fog:
```
float dist = length(cameraPosition - vWorldPos);
float fogFactor = 1.0 - exp(-uFogDensity*uFogDensity*dist*dist);
col = mix(col, uFogColor, clamp(fogFactor,0.0,1.0));
```
Scene FogExp2 formula is `1 - exp(-density^2 * depth^2)`? Three FogExp2: `fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth )`. Yes. Good.

Need maybe tone mapping in ShaderMaterial? ShaderMaterial's fragment output is tone mapped if `toneMapped` true? Actually ShaderMaterial does not automatically include tonemapping unless you include `#include <tonemapping_fragment>` and colorspace. Wait built-in materials include. For ShaderMaterial, renderer applies tone mapping? I think ShaderMaterial does not automatically apply tone mapping/color space conversion; you must include chunks. In three, ShaderMaterial fragment shader is used as is, but WebGLProgram prepends defines and maybe includes? It does not append tonemapping. Actually ShaderMaterial has `toneMapped` property, and WebGLProgram parameters toneMapping? For ShaderMaterial, if material.toneMapped true, renderer may include tonemapping? Let's recall: WebGLProgram builds fragment shader with prefix including `#include <tonemapping_pars_fragment>`? For ShaderMaterial, prefixFragment includes `uniform mat4 viewMatrix; uniform vec3 cameraPosition;` etc, and if parameters.toneMapping !== NoToneMapping, it includes `getToneMappingFunction`? I think ShaderMaterial does not automatically apply tone mapping unless shader includes `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. Many custom ShaderMaterial examples add `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end. Need do that for ocean and sky to match. Use:
```
gl_FragColor = vec4(col,1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
Will these chunks compile in ShaderMaterial? Yes, ShaderChunk includes. Need `#include <tonemapping_pars_fragment>`? The chunk `tonemapping_fragment` uses `toneMapping` function defined in prefix? For ShaderMaterial, WebGLProgram may include tonemapping pars in prefix if toneMapping enabled. I think yes. To be safe, include `#include <tonemapping_pars_fragment>` at top? But duplicate if prefix includes? For ShaderMaterial, prefixFragment includes `#include <tonemapping_pars_fragment>`? Let's check three WebGLProgram: prefixFragment for ShaderMaterial includes:
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
...
ShaderChunk['colorspace_pars_fragment'],
...
```
I think yes for all materials? It includes. Then fragment can use `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. Good. If not, compile error? Need ensure. Alternative set `toneMapped: false` for ShaderMaterial and manually output sRGB? But then water not tone mapped, mismatch. Better include chunks. Many examples do. We'll use.

Need sky shader also include tonemapping/colorspace. Good.

Need maybe ocean ShaderMaterial `fog: false` because custom. `side: THREE.FrontSide`. Plane rotated normal up. Good.

Need sky sphere material `depthWrite:false`, `side:BackSide`, `fog:false`, `toneMapped:true`. Include chunks.

Need maybe renderer.setClearColor. Sky covers.

Need island material `MeshStandardMaterial({ vertexColors:true, roughness:0.95, metalness:0.0 })`. Add `flatShading:false`. Good.

Need maybe add a subtle water plane under island? no.

Need boat hull material. Use MeshStandardMaterial. Sail material side DoubleSide. Need maybe sail cast shadow. Good.

Need boat group at base. Add a small flag? not required. Could add mast and sail. At least 3 meshes. Good.

Need maybe boat wake/foam? Not required. Could add a small foam ring? no.

Need performance: ocean 256x256 = 65k vertices, fine. Island 128x128 = 16k. Shadows 2048. Leaves 56. Good.

Need TypeScript strict. Need be careful with possibly undefined. Use non-null assertions where needed. `const leavesMesh = new THREE.InstancedMesh(...)`; `leavesMesh.instanceColor` maybe null. We can skip instanceColor to avoid. Or use `if (leavesMesh.instanceColor) ...`. But setColorAt creates. Use:
```
const color = new THREE.Color();
...
leaves.setColorAt(i, color);
...
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
```
Fine.

Need geometry attributes. `const pos = geometry.attributes.position as THREE.BufferAttribute;` In TS, `geometry.attributes.position` type BufferAttribute | InterleavedBufferAttribute. Cast. `pos.getX(i)`. Good. For color array, use number[].

Need `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` colors number[] accepted. Good.

Need `curve` type. `new THREE.CatmullRomCurve3(points);` TubeGeometry. Good.

Need `const leafData: LeafData[] = [];` interface. `interface LeafData { position: THREE.Vector3; quaternion: THREE.Quaternion; scale: THREE.Vector3; phase: number; }` Use. For sway, temp objects. Need avoid allocations per frame? Could use temps. Fine but 56. Use preallocated `const _q = new THREE.Quaternion(); const _e = new THREE.Euler(); const _m = new THREE.Matrix4(); const _s = new THREE.Vector3();` But scale per leaf. Use `dummy.position.copy(leaf.position); dummy.quaternion.copy(leaf.quaternion).multiply(swayQuat); dummy.scale.copy(leaf.scale); dummy.updateMatrix(); leaves.setMatrixAt(i,dummy.matrix);` Need `dummy` Object3D. Good. Sway quaternion from Euler. Use `_swayEuler.set(swayX, 0, swayZ); _swayQuat.setFromEuler(_swayEuler);`. Then `dummy.quaternion.copy(leaf.quaternion).multiply(_swayQuat);`. Good.

Need leaves base matrices set initially before first render. In setup after data, loop setMatrixAt. Then animate updates. Good.

Need island group. `const island = new THREE.Group();` Add islandMesh. Add palms. Add rocks. Add leaves? If leaves added to island, then island group. But leaves world positions computed with island local coords (same). Fine. Add leaves to island. Expose island. `scene.add(island);`. Leaves exposed. Good.

Need palm trunk positions. For each palm, create group? Could add trunk mesh directly to island. Need crown top. Leaves positions. Good.

Need maybe trunk material shared. `const trunkMat = new THREE.MeshStandardMaterial({color:0x6b4a2f, roughness:0.9});` Use. Each trunk geometry unique. Cast/receive. Add to island.

Need leaf material. `new THREE.MeshStandardMaterial({ color:0xffffff, roughness:0.75, metalness:0.0, side:THREE.DoubleSide });` With instance colors. Good.

Need leaf geometry creation. Let's write:
```
function createLeafGeometry(): THREE.BufferGeometry {
 const geo = new THREE.PlaneGeometry(0.55, 2.6, 1, 10);
 geo.translate(0, 1.3, 0);
 const pos = geo.attributes.position as THREE.BufferAttribute;
 for (let i=0;i<pos.count;i++){
   const y = pos.getY(i);
   const t = THREE.MathUtils.clamp(y/2.6,0,1);
   const width = Math.sin(Math.PI*t) * (1.0 - 0.25*t) + 0.02;
   pos.setX(i, pos.getX(i)*width);
   pos.setZ(i, 0.35*t*t + 0.08*Math.sin(t*Math.PI));
 }
 geo.computeVertexNormals();
 return geo;
}
```
PlaneGeometry width 0.55, x ±0.275. width factor at mid ~1, width 0.55. Good. At base t=0 width 0.02 -> tiny. Tip 0.02. Good. z curve 0.35 at tip. Leaf curves. Normals. Good.

Need leaf orientation. `const up = new THREE.Vector3(0,1,0);` For each leaf:
```
const angle = (i / leavesPerPalm) * Math.PI*2 + palmIndex*0.9;
const dir = new THREE.Vector3(Math.cos(angle)*0.95, 0.12 + 0.18*Math.sin(i*1.7+palmIndex), Math.sin(angle)*0.95).normalize();
const q = new THREE.Quaternion().setFromUnitVectors(up, dir);
const twist = new THREE.Quaternion().setFromAxisAngle(up, angle*0.5 + i*0.3); // local Y? setFromUnitVectors maps up to dir; multiplying by local Y rotation twists around leaf axis. Good.
q.multiply(twist);
const scale = 0.85 + 0.25*Math.sin(i*2.1+palmIndex);
leafData.push({position: crown.clone().add(new THREE.Vector3(0,0.05,0)), quaternion:q, scale:new THREE.Vector3(scale,scale,scale), phase: palmIndex*1.7+i*0.8});
```
Need `up` constant. Good.

Need crown top maybe p3. Leaves at top. Good.

Need trunk curve points. Use deterministic random function? Could use Math.sin. For each palm:
```
const baseY = islandHeight(x,z)-0.15;
const height = 3.8 + 0.8*Math.sin(palmIndex*2.3);
const leanX = Math.cos(palmIndex*1.7)*0.9;
const leanZ = Math.sin(palmIndex*1.3)*0.9;
const p0 = new THREE.Vector3(x, baseY, z);
const p1 = new THREE.Vector3(x+leanX*0.15, baseY+height*0.35, z+leanZ*0.15);
const p2 = new THREE.Vector3(x+leanX*0.55, baseY+height*0.72, z+leanZ*0.55);
const p3 = new THREE.Vector3(x+leanX, baseY+height, z+leanZ);
const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
const trunk = new THREE.Mesh(new THREE.TubeGeometry(curve, 12, 0.13, 6, false), trunkMat);
trunk.castShadow = true; trunk.receiveShadow = true; island.add(trunk);
```
Tube radius constant 0.13. At top maybe too thick but okay. Could use `TubeGeometry` no taper. Fine.

Need palm positions maybe avoid rocks. Fine.

Need island vertex colors. Compute slope from normals. After computeVertexNormals, normal attr. For each vertex:
```
const h = pos.getY(i);
const ny = normal.getY(i);
const slope = 1 - ny;
let color = new THREE.Color();
if (h < 0.8) color.set(0xd8c08a);
else if (h < 2.2) color.lerpColors(sand, grass, smoothstep(0.8,2.2,h));
else color.copy(grass);
if (slope > 0.35) color.lerp(rock, smoothstep(0.35,0.8,slope));
// variation
const n = 0.5+0.5*Math.sin(pos.getX(i)*1.7+pos.getZ(i)*2.1);
color.offsetHSL(0, 0, (n-0.5)*0.05);
```
Need `Color.lerpColors` exists. Yes. `color.offsetHSL` exists. But repeated new Color per vertex 16k okay. Could use temp. Fine. Need color values. `const sand = new THREE.Color(0xd9c08a); ...` Note Color objects. `color.copy(sand).lerp(grass, ...)` etc. For slope rock. Good.

Need island geometry maybe 128 segments. 129*129=16641. Fine.

Need maybe add underwater sand ring? Island geometry extends below water. Ocean opaque hides. Good.

Need boat hull. Use SphereGeometry(1,24,16). Scale. But full sphere looks like blob. Add deck box on top. Could use `SphereGeometry(1, 24, 16, 0, Math.PI*2, 0, Math.PI*0.55)`? That creates top cap? Hmm. Full sphere scaled is okay as hull with deck covering top. Add deck box (1.4,0.12,3.4) at y=0.55. It will cover top. Hull white. Add cabin box (0.9,0.7,1.2) at y=0.95 z=-0.4. Add mast cylinder radius 0.05 height 3.2 at y=2.0 z=0.2. Sail triangle. Add boom cylinder maybe. Add cabin windows? Could add two small dark boxes on cabin sides. But not necessary. At least 3. We'll add 6 meshes. All cast.

Need sail geometry. Use BufferGeometry:
```
const sailGeo = new THREE.BufferGeometry();
const verts = new Float32Array([
  0.02, 0.9, 0.1,
  0.02, 3.1, 0.1,
  0.02, 1.0, 1.7
]);
sailGeo.setAttribute('position', new THREE.BufferAttribute(verts,3));
sailGeo.computeVertexNormals();
```
But triangle winding? DoubleSide. Good. Sail plane at x=0.02, y/z. Mast at z=0.2? Sail from mast to back. Fine. Material cream. Cast shadow. Maybe add a second sail? no.

Need boat group rotation. The sail plane normal X, visible from camera at +X+Z. Good.

Need boat hull maybe use `SphereGeometry(1, 24, 16)` scaled (0.8,0.45,2.0). Position y=0.1. Deck box at y=0.55. The sphere top at 0.55, deck at 0.55. Good. Group y = water+0.18, hull bottom -0.27. Fine.

Need maybe add a small outboard? no.

Need shadow camera. `sun.shadow.camera.left = -42; right=42; top=42; bottom=-42; near=1; far=260;` `sun.shadow.mapSize.set(2048,2048);` `sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.03;` Need `sun.shadow.camera.updateProjectionMatrix()`? after setting. DirectionalLight shadow camera auto? Call. Good.

Need sun position. `const sunDir = new THREE.Vector3(-0.55, 0.42, -0.72).normalize();` `sun.position.copy(sunDir).multiplyScalar(120);` target 0. Add sun to scene. Add sun.target? default target at 0 but if not added? DirectionalLight target is Object3D at 0, not in scene but matrixWorld identity? It works if target not added? Docs say target must be added to scene if changed. Default target at origin and matrixWorld identity, okay. But to be safe `scene.add(sun.target);`. Good.

Need sky sun uniform same. `uSunDir: { value: sunDir.clone() }`. Light direction from surface to sun = sunDir. In water spec reflect(-V,N) dot sunDir. Good.

Need maybe sun visible in sky at direction sunDir. Camera at (35,12,35) looking origin, view dir roughly (-0.69,-0.2,-0.69). SunDir (-0.55,0.42,-0.72) normalized. Dot with view? Sun is somewhat above. Visible near top center. Good.

Need camera lookAt. After setting position. `camera.lookAt(0,2,0);` No controls. Good.

Need resize. `function onResize(){ camera.aspect=window.innerWidth/window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth,window.innerHeight); }` Maybe setPixelRatio on resize? no.

Need animation loop. Use `renderer.setAnimationLoop(animate);` animate signature `(time: number) => void`? setAnimationLoop callback receives time, XRFrame. We can ignore. Use `const animate = () => { ... }` no args. TS accepts? setAnimationLoop(callback: XRFrameRequestCallback | null). A function with no args is assignable? In TS, function with fewer params okay. Good. But use clock. Fine.

Need first frame. `let firstFrame = true;` In animate after render. Good.

Need maybe `window.__ready` set after first render. Good.

Need no external assets. All procedural.

Need code only. Need ensure no syntax errors.

Let's draft full code.

Potential issue: ShaderMaterial with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` after gl_FragColor. In WebGL2/GLSL3? ShaderMaterial uses GLSL1 by default. `gl_FragColor` okay. Chunks use `gl_FragColor`. Good.

Need ocean vertex shader. Use template string with waveGLSL. Need ensure `pos` variable not conflict. Code:
```
const oceanVertexShader = `
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vHeight;
${waveGLSL}
void main() {
  vec3 pos = position;
  float h = 0.0;
  vec2 grad = vec2(0.0);
  ${waveGLSL?}
...
}
`;
```
If waveGLSL contains statements using `pos` and `grad`, can inject inside main. Define `const waveGLSL = WAVES.map(w => `...`).join('\n');` with lines:
```
float phase = k * dot(vec2(dx,dz), pos.xz) - omega * uTime + phase0;
h += amp * sin(phase);
grad += amp * k * cos(phase) * vec2(dx,dz);
```
But variable `phase` redeclared each line in same scope -> compile error. Use unique names or block. Use `{ float ph = ...; ... }` block each. Or use `float ph${i}`. Generate with index. Use:
```
const waveGLSL = WAVES.map((w,i)=>`
{
  float ph${i} = ${w.k.toFixed(6)} * dot(vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)}), pos.xz) - ${w.omega.toFixed(6)} * uTime + ${w.phase.toFixed(6)};
  h += ${w.amp.toFixed(6)} * sin(ph${i});
  grad += ${w.amp.toFixed(6)} * ${w.k.toFixed(6)} * cos(ph${i}) * vec2(${w.dx.toFixed(6)}, ${w.dz.toFixed(6)});
}`).join('\n');
```
Need `pos` defined before injection. In main:
```
vec3 pos = position;
float h=0.0;
vec2 grad=vec2(0.0);
${waveGLSL}
pos.y += h;
...
```
Good.

Need JS WAVES with normalized dirs. Define:
```
interface Wave { dx:number; dz:number; amp:number; wavelength:number; speed:number; phase:number; k:number; omega:number; }
function makeWave(dx,dz,amp,wavelength,speed,phase): Wave {
 const len=Math.hypot(dx,dz); dx/=len; dz/=len; const k=Math.PI*2/wavelength; return {dx,dz,amp,wavelength,speed,phase,k,omega:speed*k};
}
const WAVES = [ ... ];
```
Speed units? omega = speed*k. If speed 2.0, wavelength 22 k=.2856 omega=.571 rad/s period 11s. Good. Wave 2 speed 2.8 wavelength 13 k=.483 omega=1.35 period 4.6s. Wave 3 speed 3.4 wavelength 8.5 k=.739 omega=2.51 period 2.5s. Wave 4 speed 4.2 wavelength 5.2 k=1.208 omega=5.07 period 1.24s. Good. Amplitudes 0.55,0.32,0.18,0.10 sum 1.15 crest-to-trough 2.3. Requirement 0.5-2 maybe "about 0.5 to 2" crest-to-trough. 2.3 slightly high. Use 0.48+0.28+0.16+0.08=1.0 -> 2.0. Good. Set amp 0.48,0.28,0.16,0.08. Sum 1.0. Crest-to-trough 2.0. Good. Maybe visible. Use wavelengths 24,14,9,5.5. Directions: (1,0.35), (-0.6,1), (0.8,-0.7), (-1,-0.4). Speeds 1.8,2.4,3.1,4.0. Phases 0,1.7,3.1,4.4. Good.

Need heightAt exact. Use same. `const phase = w.k*(w.dx*x + w.dz*z) - w.omega*t + w.phase; h += w.amp*Math.sin(phase);`. Good.

Need ocean time uniform. `uTime: { value: 0 }`.

Need water fragment. Need `uniform vec3 uSunDirection;` etc. Use `cameraPosition` built-in. In ShaderMaterial, `cameraPosition` is provided. Good.

Fragment code:
```
uniform float uTime;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uZenithColor;
uniform vec3 uHorizonColor;
uniform vec3 uSunColor;
uniform vec3 uSunDirection;
uniform vec3 uFogColor;
uniform float uFogDensity;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vHeight;

void main() {
  vec3 N = normalize(vNormalW);
  vec3 V = normalize(cameraPosition - vWorldPos);
  float ndv = max(dot(N,V),0.0);
  float fresnel = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  vec3 R = reflect(-V, N);
  float up = clamp(R.y, 0.0, 1.0);
  vec3 skyRef = mix(uHorizonColor, uZenithColor, pow(up, 0.55));
  float sunDot = max(dot(R, uSunDirection), 0.0);
  vec3 spec = uSunColor * (pow(sunDot, 420.0) * 3.0 + pow(sunDot, 28.0) * 0.18);
  float r = length(vWorldPos.xz);
  float shore = smoothstep(16.5, 19.0, r) * (1.0 - smoothstep(20.5, 23.5, r));
  float shallowMix = clamp(0.18 + vHeight * 0.38 + shore * 0.55, 0.0, 1.0);
  vec3 waterCol = mix(uDeepColor, uShallowColor, shallowMix);
  // subtle depth variation
  waterCol *= 0.92 + 0.08 * sin(vWorldPos.x * 0.35 + vWorldPos.z * 0.27);
  vec3 col = mix(waterCol, skyRef, clamp(fresnel * 0.9, 0.0, 0.92));
  col += spec;
  float crestFoam = smoothstep(0.55, 0.95, vHeight) * 0.55;
  float foamPattern = 0.5 + 0.5 * sin(r * 5.0 - uTime * 2.2 + sin(vWorldPos.x * 0.8) * 2.0);
  float shoreFoam = shore * (0.25 + 0.45 * foamPattern);
  float foam = clamp(crestFoam + shoreFoam, 0.0, 0.85);
  col = mix(col, vec3(0.88, 0.95, 0.95), foam);
  float dist = length(cameraPosition - vWorldPos);
  float fogFactor = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
  col = mix(col, uFogColor, clamp(fogFactor, 0.0, 1.0));
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `smoothstep` with edge0<edge1. Good. `vHeight` max 1.0. Crest foam threshold 0.55. Good.

Potential issue: `cameraPosition` in fragment is world space. Good.

Need sky fragment. Use `vDir` normalized position. But sphere at origin, camera not at origin; direction from camera to sky point differs. For sun position, using position normalized means sun appears at direction from origin, not camera. Camera at 35,12,35, sky radius 900, parallax small. Fine. Could compute `vWorldDir = normalize(worldPosition - cameraPosition)` in vertex? Need cameraPosition in vertex. Use:
```
varying vec3 vWorldDir;
void main(){
 vec4 world = modelMatrix * vec4(position,1.0);
 vWorldDir = normalize(world.xyz - cameraPosition);
 gl_Position = projectionMatrix * viewMatrix * world;
}
```
This gives correct view direction. But sky sphere centered origin, camera inside. Good. Use. In fragment `vec3 dir = normalize(vWorldDir);`. Sun dot. Good.

Need sky sphere follows camera? Camera fixed. Fine.

Sky shader:
```
uniform vec3 uZenithColor; ...
varying vec3 vWorldDir;
void main(){
 vec3 dir=normalize(vWorldDir);
 float up = max(dir.y,0.0);
 vec3 col = mix(uHorizonColor, uZenithColor, pow(up,0.55));
 // horizon haze
 col = mix(col, uHorizonColor, smoothstep(0.12, -0.05, dir.y)); // smoothstep edge0>edge1 undefined? Use 1.0-smoothstep(-0.05,0.12,dir.y)
 float sunDot = max(dot(dir,uSunDirection),0.0);
 col += uSunColor * pow(sunDot, 1400.0) * 6.0;
 col += uSunColor * pow(sunDot, 18.0) * 0.28;
 // subtle clouds? maybe
 gl_FragColor=vec4(col,1.0);
 #include...
}
```
Need below horizon color. For dir.y<0, up=0, col horizon. Good. Sun disc. Maybe sun too small? pow 1400. At dot=1, 6.0. With ACES bright. Glow. Good.

Could add a few procedural clouds using fbm? Might be overkill. Maybe simple cloud bands:
```
float cloud = smoothstep(0.55,0.8, sin(dir.x*8.0+dir.z*5.0)*0.5+0.5) * smoothstep(0.0,0.2,dir.y) * (1.0-smoothstep(0.4,0.7,dir.y));
col = mix(col, vec3(1.0), cloud*0.15);
```
But no need. Game-like sky with gradient and sun. Fine.

Need maybe sun visible but sky sphere depthWrite false. If depthTest true, ocean drawn after? Render order: sky renderOrder=-1000, depthWrite false. It draws first, no depth. Then ocean draws. Good. Set `sky.renderOrder = -1000;` and material depthWrite false, depthTest false? If depthTest false, draws first. Good. Use depthTest:false, depthWrite:false. Then ocean covers. Fine.

Need renderer autoClear. Good.

Need island mesh receiveShadow. `islandMesh.receiveShadow = true;` castShadow maybe true? Island can cast shadow on itself? Set castShadow true? Large terrain casting shadows maybe expensive but okay. Requirement receives. Set castShadow false to save? Palm shadows on island. Island self-shadow not necessary. Set receive true, cast false. Rocks cast. Palms cast. Boat cast. Good.

Need ocean receiveShadow? ShaderMaterial no. Fine.

Need maybe add contact shadow under boat? Not required. Could add a dark transparent circle on water? But water shader opaque and boat shadow not. Maybe not.

Need boat at y = heightAt + 0.18. But boat group origin at waterline. Good.

Need boat pitch/roll. Need sample heightAt at front/back. Use `const sampleDist = 1.6;` Boat length 4. `const hF = heightAt(bx + forward.x * 1.6, bz + forward.y * 1.6, waveTime);` etc. `const pitch = Math.atan2(hB - hF, 3.2);` Wait if hB > hF, pitch positive. Positive X rotation lowers front (+Z) and raises back? For point +Z, y'=-sin => front down. If back higher, boat should bow down? Actually if back water higher, stern up, bow down. Positive pitch lowers bow. hB>hF => positive. Good. If front higher, hB-hF negative => bow up. Good.
Roll: right vector local +X. Positive Z rotation raises +X. If hR>hL, starboard up => positive. `Math.atan2(hR-hL, 1.6)`. Good.
Need yaw. `const yaw = -0.55 + Math.sin(waveTime*0.04)*0.08;` Boat local +Z forward. Fine.
Set `boat.position.set(bx, h + 0.18, bz);` `boat.rotation.set(pitch, yaw, roll, 'YXZ');` But Euler order YXZ with yaw around Y, pitch X, roll Z. Good.

Need boat drift. `const bx = 12 + Math.sin(waveTime*0.06)*0.35; const bz = 14 + Math.cos(waveTime*0.045)*0.3;` Distance max sqrt(12.35^2+14.3^2)=18.9 <25. Good.

Need leaves update. Use waveTime. `const wind = 0.08 + 0.02*Math.sin(waveTime*0.3);` For each leaf:
```
const swayX = Math.sin(waveTime*1.8 + leaf.phase) * 0.09 + Math.sin(waveTime*0.7 + leaf.phase*1.7)*0.03;
const swayZ = Math.cos(waveTime*1.5 + leaf.phase*1.3) * 0.07;
_swayEuler.set(swayX, 0, swayZ);
_swayQuat.setFromEuler(_swayEuler);
dummy.position.copy(leaf.position);
dummy.quaternion.copy(leaf.quaternion).multiply(_swayQuat);
dummy.scale.copy(leaf.scale);
dummy.updateMatrix();
leaves.setMatrixAt(i, dummy.matrix);
```
Need leaves.instanceMatrix.needsUpdate = true. Good.

Need maybe update leaves before first render? In setup set matrices. Animate updates. Fine.

Need `const dummy = new THREE.Object3D();` global. Good.

Need `const _swayEuler = new THREE.Euler(); const _swayQuat = new THREE.Quaternion();`.

Need maybe update boat before leaves. Fine.

Need renderer setAnimationLoop. Good.

Need code compile. Let's consider TypeScript types for `THREE.ShaderMaterial` uniforms. Fine.

Potential issue: `new THREE.PlaneGeometry(520, 520, 256, 256);` 256 segments each dimension = 257*257=66049 vertices. Good.

Potential issue: `geometry.rotateX(-Math.PI / 2);` after creation. Position y ~0. Good.

Potential issue: `oceanGeo.attributes.position` not used. Fine.

Potential issue: `oceanMesh.frustumCulled = false;` good.

Potential issue: `renderer.outputColorSpace = THREE.SRGBColorSpace;` available. Good.

Potential issue: `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

Potential issue: `sun.shadow.mapSize.set(2048, 2048);` Vector2 set. good.

Potential issue: `sun.shadow.camera.left` etc. DirectionalLightShadow camera is OrthographicCamera. TS type `Camera`? `sun.shadow.camera` type OrthographicCamera? In three types, DirectionalLightShadow.camera: OrthographicCamera. Good.

Potential issue: `scene.add(sun.target);` target Object3D. good.

Potential issue: `islandHeight` uses smoothstep function. Need define before use. Function declarations hoisted. Good.

Potential issue: `const palmPositions: Array<[number, number]> = [...]`; strict. Good.

Potential issue: `for (let p = 0; p < palmPositions.length; p++) { const [px,pz] = palmPositions[p]; ... }` With noUncheckedIndexedAccess? strict doesn't include noUncheckedIndexedAccess by default. Fine. If enabled? Not. Could use `const palm = palmPositions[p]; const px = palm[0];`. Fine.

Potential issue: `const leafData: LeafData[] = [];` interface. Good.

Potential issue: `leaves.setColorAt(i, color);` method exists. Good.

Potential issue: `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` good.

Potential issue: `const leafGeo = createLeafGeometry();` returns BufferGeometry. `new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` count >0. Good.

Potential issue: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` good.

Potential issue: `leaves.castShadow = true;` InstancedMesh castShadow. good.

Potential issue: `island.add(leaves);` If leaves positions are world coords and island at origin, fine. If island group has no transform. Good.

Potential issue: `scene.add(island);` and `scene.add(boat);` etc. Good.

Potential issue: sky sphere and fog. Sky material fog false. ShaderMaterial has fog property? `fog: false` accepted in parameters? ShaderMaterial parameters include fog? Yes Material has fog? ShaderMaterial has fog boolean. Good.

Potential issue: ShaderMaterial `toneMapped` property? Material has toneMapped. Good.

Potential issue: `#include <colorspace_fragment>` chunk name in three r152+ is `colorspace_fragment`. In older it was `encodings_fragment`. Current three uses colorspace_fragment. We assume modern. Good.

Potential issue: `#include <tonemapping_fragment>` uses `toneMapping` function. Good.

Potential issue: In ShaderMaterial, `#include` directives are resolved by WebGLProgram. Good.

Potential issue: GLSL `pow(up, 0.55)` with up 0 okay. `pow(sunDot, 1400.0)` high but okay. `pow(1.0 - ndv, 5.0)` okay.

Potential issue: Ocean vertex normal: `vNormalW = normalize(vec3(-grad.x, 1.0, -grad.y));` Since plane rotated, local normal up. Good. Model matrix identity. Good.

Potential issue: Ocean fragment `vNormalW` interpolated not normalized? normalize. Good.

Potential issue: Wave height at boat uses undisplaced x,z. Shader displaces y only. Good.

Potential issue: time() returns waveTime. Shader uTime updated same. Good.

Potential issue: first frame ready after render. Good.

Need maybe add `document.body.style.margin = '0';` etc. Good.

Need maybe `renderer.domElement.style.touchAction = 'none';` not needed.

Need maybe handle context lost? no.

Need maybe use `THREE.MathUtils.clamp` in JS. Good.

Need maybe use `Math.hypot`. Good.

Need maybe `const clock = new THREE.Clock();` start. In animate first dt maybe 0. Good.

Need maybe use `renderer.setAnimationLoop(animate);` after all setup. Good.

Need maybe expose `__ready` after first frame. Good.

Need maybe expose `__boat` group. Good.

Need maybe expose `__leaves` InstancedMesh. Good.

Need maybe expose `__island` Group. Good.

Need maybe expose `__sun` DirectionalLight. Good.

Need maybe expose `__ocean` object. Good.

Need maybe expose `__scene`, `__camera`, `__renderer`. Good.

Need maybe window as any. Good.

Let's think visual composition. Camera at (35,12,35) looking at (0,2,0). Island center, boat at (12,14) between camera and island? Camera at (35,35), boat at (12,14) closer to camera, island behind. Good. Boat visible in foreground right? Camera looks toward origin, boat at (12,14) along view direction roughly. It may be in center foreground. Island behind. Good. Sun direction (-0.55,0.42,-0.72) is behind island from camera, so sun visible above island. Nice. Ocean waves. Good.

Need island height at center 10.8, peak 5-15. Good. Island across ~39. Boat at 18.4 just outside. Good.

Need palm positions within island. At r=11 height 3.1. Good. Leaves crown height base+4 ~7. Island peak 10.8. Palms visible. Good.

Need maybe island geometry size 44, segments 128. At edges below water. Good.

Need maybe add a beach ring? Vertex colors sand near water. Good.

Need maybe water shore foam ring at r 16.5-23.5. Island shore at ~19.5. Good.

Need maybe boat at r=18.4 in shore foam ring, might have foam around boat. Nice.

Need maybe boat y follows waves. Good.

Need maybe boat pitch/roll sample. Good.

Need maybe boat stays within 25. Good.

Need maybe leaves sway update every frame. Good.

Need maybe all leaves one InstancedMesh. Yes.

Need maybe at least 30 instances. 7*8=56. Good.

Need maybe at least 5 palm trees. 7. Good.

Need maybe curved trunk. TubeGeometry along curve. Good.

Need maybe crown of leaves. Yes.

Need maybe island receives shadows. Mesh receiveShadow. Good.

Need maybe boat meshes cast shadows. Traverse. Good.

Need maybe sun shadow camera covers island and boat. ±42. Good.

Need maybe ocean at least 400x400 centered origin. 520. Good.

Need maybe ocean grid <=256. 256. Good.

Need maybe shadow map <=2048. 2048. Good.

Need maybe camera exactly (35,12,35) looking at (0,2,0). Yes.

Need maybe no OrbitControls. Good.

Need maybe renderer size window. Good.

Need maybe motion delta. Yes.

Need maybe no external assets. Yes.

Potential issue: The sky sphere with `depthTest: false` and renderOrder -1000 will draw over? It draws first, then ocean. But if depthTest false, it writes color but not depth. Ocean draws over. Good. Island draws over. Fine. But if sky drawn first and depthTest false, it covers entire screen. Then ocean. Good. Set `sky.frustumCulled = false;` maybe. Sphere radius 900, camera inside, bounding sphere contains camera? Frustum culling might cull? Sphere geometry bounding sphere radius 900 centered origin, camera inside, intersects frustum. Fine. Set false anyway.

Potential issue: Sky sphere material side BackSide, depthTest false. Good.

Potential issue: Ocean plane 520 extends beyond sky? Sky radius 900. Fine.

Potential issue: Fog far ocean blends to horizon. Ocean at 260 distance, fog density 0.0045 => factor 1-exp(-(0.0045^2)*(260^2)) = 1-exp(-1.37)=0.746. Not fully horizon. At 400? plane edge 260 from origin, camera at 50, max distance ~310. factor 0.86. Good. Could increase density 0.006 => at 260 factor 0.91. Use 0.0055. Scene fog density 0.0055. At island distance ~50 factor 0.07. Good. Use 0.0055. Ocean far blends. Good.

Need maybe sky horizon color match fog. Use fog color 0xbcd7e8, horizon 0xcfe8f5. Slight. Good.

Need maybe water deep color. Good.

Need maybe sun light color. `new THREE.DirectionalLight(0xfff1d0, 3.2)`. Hemisphere sky 0xbfe3ff ground 0x6b5a3e intensity 0.9. Ambient 0xffffff 0.15. With ACES exposure 0.95. Good.

Need maybe tone mapping exposure 1.0. Sky sun bright. Use 0.9. Good.

Need maybe renderer physically correct? no.

Need maybe shadows dark. Hemisphere fill. Good.

Need maybe add `sun.shadow.camera.updateProjectionMatrix();` after setting. Good.

Need maybe `sun.shadow.bias = -0.0005;` normalBias 0.02. Good.

Need maybe island material roughness 0.95. Good.

Need maybe boat hull material `metalness:0.05, roughness:0.35`. Good. White. Deck wood. Cabin white. Sail cream. Mast brown. Good.

Need maybe add a blue stripe on hull? Could add a torus? Not necessary. But game-like maybe add a thin box stripe. Could add `const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.65,0.12,3.2), blueMat);` at y=0.35? But hull sphere width varies. Might look odd. Skip.

Need maybe add cabin windows. Add two small dark boxes on cabin sides. But more meshes. Fine:
```
const windowMat = new THREE.MeshStandardMaterial({color:0x102a3a, roughness:0.2, metalness:0.1});
const win1 = new THREE.Mesh(new THREE.BoxGeometry(0.02,0.25,0.5), windowMat); win1.position.set(0.46,1.0,-0.4); ...
```
Cabin width 0.9, sides x ±0.45. Add. Cast shadow? small. Traverse sets. Good. But not necessary. Could add for detail. Keep code manageable.

Need maybe boat group at y. Good.

Need maybe sail casts shadow. Good.

Need maybe boat group meshes cast shadows. Traverse after adding all. `boat.traverse(obj => { if ((obj as THREE.Mesh).isMesh) { obj.castShadow = true; obj.receiveShadow = true; } });` Type cast. Or set each. Use traverse with `if (obj instanceof THREE.Mesh)`. Good.

Need maybe island group traverse for palms? Set individually. Leaves cast. Rocks. Good.

Need maybe `islandMesh.receiveShadow = true;` and `islandMesh.castShadow = false;`.

Need maybe `palmTrunk.receiveShadow = true;` cast true.

Need maybe leaves receiveShadow false. Fine.

Need maybe rocks cast/receive. Good.

Need maybe ocean `renderOrder = 0`. Sky -1000. Island default 0. Transparent? no. Depth handles.

Need maybe water is opaque and island below water hidden. Good.

Need maybe boat hull intersects water. Good.

Need maybe add a subtle horizon line? Sky and fog. Good.

Let's write code carefully.

Potential TypeScript issue with `THREE.Color` methods. `color.lerpColors(sand, grass, t)` exists? In three Color has `lerpColors(color1, color2, alpha)`. Yes. `color.copy(sand).lerp(grass, t)`. Use simpler.

Island color loop:
```
const colors: number[] = [];
const sand = new THREE.Color(0xd8c08a);
const grass = new THREE.Color(0x4f7a3a);
const rock = new THREE.Color(0x7a7468);
const tmpColor = new THREE.Color();
for (...) {
 const h = pos.getY(i);
 const ny = normal.getY(i);
 const slope = 1.0 - ny;
 tmpColor.copy(sand);
 if (h > 0.8) {
   const t = smoothstep(0.8, 2.4, h);
   tmpColor.lerp(grass, t);
 }
 if (slope > 0.3) {
   const t = smoothstep(0.3, 0.8, slope);
   tmpColor.lerp(rock, t * 0.85);
 }
 const variation = 0.5 + 0.5 * Math.sin(pos.getX(i) * 1.7 + pos.getZ(i) * 2.3);
 tmpColor.offsetHSL(0.0, 0.0, (variation - 0.5) * 0.06);
 colors.push(tmpColor.r, tmpColor.g, tmpColor.b);
}
```
At h<0.8 sand. At h>2.4 grass. Slope rock. Good. Underwater sand. Fine.

Need normal attr after computeVertexNormals. `const normal = geometry.attributes.normal as THREE.BufferAttribute;`. Good.

Need geometry position after displacement. `const pos = geometry.attributes.position as THREE.BufferAttribute;`. Loop setY. Then `geometry.computeVertexNormals();`. Then normal attr. Good.

Need island geometry `new THREE.PlaneGeometry(44, 44, 128, 128);` rotateX. Then loop. Good.

Need maybe `geometry.attributes.position.needsUpdate = true;` after setY? Before first render not necessary but set. `pos.needsUpdate = true;`. Good.

Need leaf geometry `geo.attributes.position as THREE.BufferAttribute`. After modify, `pos.needsUpdate = true;` compute normals. Good.

Need `PlaneGeometry` leaf has index. computeVertexNormals. Good.

Need create leaf data. Use `const crown = p3.clone();` p3 is top. Add small y. Good.

Need `const leafCount = palmPositions.length * 8;` 56. Good.

Need set matrices initially:
```
for (let i=0; i<leafData.length; i++) {
 const leaf=leafData[i];
 dummy.position.copy(leaf.position);
 dummy.quaternion.copy(leaf.quaternion);
 dummy.scale.copy(leaf.scale);
 dummy.updateMatrix();
 leaves.setMatrixAt(i, dummy.matrix);
}
leaves.instanceMatrix.needsUpdate = true;
```
Need dummy defined before. Good.

Need setColorAt. Use color HSL:
```
const leafColor = new THREE.Color();
leafColor.setHSL(0.26 + 0.04 * Math.sin(i * 1.7), 0.55, 0.32 + 0.08 * Math.sin(i * 2.3));
leaves.setColorAt(i, leafColor);
```
Color.setHSL expects h,s,l in working color space? It sets. Good. Material color white. Good.

Need maybe leaf material `vertexColors`? InstancedMesh instanceColor automatically used if present. Material doesn't need vertexColors. In three, instanceColor is used if defined. Good.

Need maybe `leaves.instanceColor` after setColorAt. Good.

Need maybe `leaves.computeBoundingSphere()`? Not necessary if frustumCulled false. Set false. Good.

Need maybe `leaves.matrixAutoUpdate` default. Good.

Need maybe island group add leaves. Good.

Need maybe `scene.add(island);` after leaves. Good.

Need maybe `const boat = new THREE.Group();` Add meshes. `boat.position.set(12,0,14);` initial. `scene.add(boat);`. Expose. Good.

Need maybe boat group rotation order. Set in animate. Good.

Need maybe boat initial y before first animate? animate sets. Good.

Need maybe first render after animate. Good.

Need maybe `renderer.setAnimationLoop(animate);` starts. Good.

Need maybe `window.addEventListener('resize', onResize);` before. Good.

Need maybe `onResize` uses renderer/camera defined. Function declaration hoisted but called after. Good.

Need maybe `const clock = new THREE.Clock();` before animate. Good.

Need maybe `let waveTime = 0;` before ocean object. Good.

Need maybe `const ocean = { heightAt..., time... }` uses waveTime. Good. Expose after. Good.

Need maybe `const oceanUniforms = { uTime: { value: 0 }, ... }`. Use `waveTime` update. Good.

Need maybe shader uses `uTime` in fragment for foam. Good.

Need maybe `uFogDensity` value scene.fog density. Use `const FOG_DENSITY = 0.0055;`. Scene fog. Ocean uniform. Good.

Need maybe `const FOG_COLOR = new THREE.Color(0xbcd7e8);`. Scene fog color. Ocean uniform. Sky horizon maybe separate. Good.

Need maybe `scene.fog = new THREE.FogExp2(FOG_COLOR.getHex(), FOG_DENSITY);` Color.getHex returns sRGB? Fine. Or `new THREE.FogExp2(0xbcd7e8, FOG_DENSITY)`. Use hex. Ocean uniform `uFogColor: { value: new THREE.Color(0xbcd7e8) }`. Good.

Need maybe `scene.background = null;` sky. Fine.

Need maybe renderer clear color. `renderer.setClearColor(0xbcd7e8, 1);` Good.

Need maybe camera far 2000. Sky radius 900. Good.

Need maybe `camera.near = 0.1; camera.far = 2000;`. Good.

Need maybe FOV 50. Good.

Need maybe `camera.position.set(35,12,35); camera.lookAt(0,2,0);`. Good.

Need maybe no controls. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);`. Good.

Need maybe append. Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';`. Good.

Need maybe `renderer.domElement.style.display = 'block';`. Good.

Need maybe `renderer.domElement.style.width = '100%'; ...` But setSize sets style width/height px. If we set 100%, resize? setSize sets. Fine. Use cssText. Good.

Need maybe `renderer.domElement.setAttribute('aria-label','3D ocean scene');` not needed.

Need maybe no HTML. Fine.

Let's consider if `#include <tonemapping_fragment>` in ShaderMaterial with `gl_FragColor` works. Yes.

Potential issue: In sky fragment, using `pow(sunDot, 1400.0)` may be expensive but fine. Could use smoothstep for disc: `float disc = smoothstep(0.9995, 0.9999, sunDot);` But pow okay. 1400 high. Use `pow(sunDot, 900.0) * 5.0`. Good.

Potential issue: Sun direction y=0.42, sun disc visible. Good.

Potential issue: Ocean spec uses `pow(sunDot, 420.0)` high. Good.

Potential issue: Water normal from waves only, at distance aliasing. Could use `flat`? no. 256 grid. Good.

Potential issue: Ocean plane 520 with 256 segments -> 2.03 units per quad. Shortest wavelength 5.5 -> ~2.7 quads per wave, undersampled. Waves may alias. Need at least 3 waves clearly visible. Shortest 5.5 with 2 units grid is marginal. Could reduce shortest wavelength to 7.5 or increase segments? Max 256. Plane 520/256=2.03. Wavelength 7.5 -> 3.7 quads. Better. Use wavelengths 26, 16, 10, 7.0. Amplitudes 0.48,0.28,0.16,0.08. Shortest 7 -> 3.45 quads. Still okay. Could use 240 segments? 520/240=2.17. 256 max. Use 7.5. Let's set 26, 16, 10, 7.5. Speeds 1.8,2.4,3.1,4.0. Good. Crest-to-trough 2.0. Visible. The 7.5 wave small amplitude 0.08. Main 26 amp 0.48. Good.

Need maybe ocean grid 256x256. Good.

Potential issue: Island geometry 44 with 128 segments -> 0.34 units. Good.

Potential issue: Boat at 18.4, island shore. Good.

Need maybe add a few birds? no.

Need maybe add clouds? no.

Let's write final code. Ensure single ts code block. No extra text. Need code only. We'll produce.

Double-check all requirements:
- Ocean large 520 centered origin. ShaderMaterial vertex waves 4. Normals, deep/shallow, Fresnel sky, spec sun, foam. Expose __ocean heightAt/time. Good.
- Boat primitives group 4 units, at 12,14, within 25, height follows, pitch/roll samples. Expose __boat, meshes cast shadows. Good.
- Island procedural centered, 44 across (diameter 44 within 30-50), peak 10.8, slopes, vertex colors. 7 palms, curved trunk, leaves one InstancedMesh 56, sway matrices needsUpdate. Expose __leaves, __island receives shadows. Good.
- Sky gradient dome with sun. DirectionalLight matching, shadows, shadow camera covers. Expose __sun. Hemisphere. Fog. ACES. sRGB. Good.
- Camera exactly. No controls. Renderer size/resize. setAnimationLoop. Delta. Expose scene/camera/renderer. __ready after first frame. No external. Good.

Need maybe "boat staying within 25 units of origin" yes.

Need maybe "heightAt returns vertical displacement shader applies at undisplaced position (x,z)" yes.

Need maybe "time() returns wave time shader uses right now" yes.

Need maybe "same wave function" generated from WAVES. Good.

Need maybe "boat y = heightAt + constant offset" yes.

Need maybe "pitch and roll follow wave slope sample front/behind/beside" yes.

Need maybe "all leaves of all palms as ONE InstancedMesh" yes.

Need maybe "sway them in wind by updating instance matrices every frame (instanceMatrix.needsUpdate = true)" yes.

Need maybe "island receives shadows" mesh receiveShadow true. Good.

Need maybe "boat meshes cast shadows" traverse. Good.

Need maybe "shadow camera covers island and boat" ±42. Good.

Need maybe "sun matching sky sun direction" same sunDir. Good.

Need maybe "visible sun position" sky shader sun disc. Good.

Need maybe "renderer.shadowMap.enabled" yes.

Need maybe "shadow maps <=2048" yes.

Need maybe "ocean grid <=256" yes.

Need maybe "camera aspect + renderer size on resize" yes.

Need maybe "motion delta/elapsed" yes.

Potential issue: `renderer.setAnimationLoop(animate);` animate uses clock.getDelta. Good.

Potential issue: first frame `__ready` set after render. Good.

Potential issue: `__ready` maybe set before first frame if animate not called? no.

Potential issue: If shader compile error, no ready. Need ensure compile.

Let's scrutinize GLSL. Ocean vertex:
```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vHeight;

${waveGLSL}

void main() {
  vec3 pos = position;
  float h = 0.0;
  vec2 grad = vec2(0.0);
  ${waveGLSL}
  pos.y += h;
  vHeight = h;
  vNormalW = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 world = modelMatrix * vec4(pos, 1.0);
  vWorldPos = world.xyz;
  gl_Position = projectionMatrix * viewMatrix * world;
}
```
WaveGLSL uses `pos` and `grad`, `h`, `uTime`. Good. But `waveGLSL` inserted both before main? I planned only inside main. Need not define outside. In template, only inside main. Good. The string `${waveGLSL}` inside main. Good.

But waveGLSL lines use `float ph0 = ...;` inside braces. Good.

Ocean fragment uses `cameraPosition` built-in. In ShaderMaterial fragment, `cameraPosition` is declared in prefix. Good.

Sky vertex uses `cameraPosition` in vertex. Is `cameraPosition` available in vertex shader for ShaderMaterial? Yes, WebGLProgram prefixVertex includes `uniform vec3 cameraPosition;`? I think yes. Actually `cameraPosition` is a built-in uniform in vertex and fragment? In three, `cameraPosition` is declared in prefixVertex? Let's recall WebGLProgram prefixVertex includes:
```
uniform mat4 modelMatrix;
uniform mat4 modelViewMatrix;
uniform mat4 projectionMatrix;
uniform mat4 viewMatrix;
uniform mat3 normalMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
...
```
Yes. Good.

Sky fragment uses `vWorldDir`. Good.

Need maybe sky material `side: THREE.BackSide`, `depthWrite:false`, `depthTest:false`. Good.

Potential issue: Sky sphere with depthTest false and renderOrder -1000. It will render first. But if depthTest false, it doesn't write depth. Good.

Potential issue: Ocean material `depthWrite:true` default. Good.

Potential issue: Island material vertexColors. Good.

Potential issue: `THREE.Float32BufferAttribute(colors, 3)` with colors number[]. Good.

Potential issue: `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.

Potential issue: `islandMesh.receiveShadow = true;` Good.

Potential issue: `palmTrunk.castShadow = true;` Good.

Potential issue: `leaves.castShadow = true;` InstancedMesh shadows with 56 instances. Good.

Potential issue: `leaves.instanceMatrix.needsUpdate = true;` every frame. Good.

Potential issue: `leaves.instanceColor` maybe needs update after setColorAt. Good.

Potential issue: `dummy.quaternion.copy(leaf.quaternion).multiply(_swayQuat);` This mutates dummy quaternion. Good. But `leaf.quaternion` base. Good.

Potential issue: `_swayEuler.set(swayX, 0, swayZ);` Euler order default XYZ. Good.

Potential issue: `dummy.scale.copy(leaf.scale);` Good.

Potential issue: `leaves.setMatrixAt(i, dummy.matrix);` Good.

Potential issue: `leaves.instanceMatrix.needsUpdate = true;` Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Euler order type. Good.

Potential issue: `boat.position.set(bx, h + 0.18, bz);` Good.

Potential issue: `const forward = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw));` Allocates each frame. Fine. Could preallocate. Not necessary.

Potential issue: `const right = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw));` Good.

Potential issue: `const hF = heightAt(bx + forward.x * 1.6, bz + forward.y * 1.6, waveTime);` Good.

Potential issue: `const pitch = Math.atan2(hB - hF, 3.2);` Good.

Potential issue: `const roll = Math.atan2(hR - hL, 1.6);` Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Good.

Potential issue: `const h = heightAt(bx, bz, waveTime);` Good.

Potential issue: `boat.position.y` set. Good.

Potential issue: boat group initial position before animate. Good.

Potential issue: `boat.traverse((obj) => { if (obj instanceof THREE.Mesh) { obj.castShadow = true; obj.receiveShadow = true; } });` Good.

Potential issue: `sailGeo.computeVertexNormals();` With 3 vertices, normal. DoubleSide. Good.

Potential issue: `sailGeo.setAttribute('position', new THREE.BufferAttribute(verts, 3));` Good.

Potential issue: `new THREE.BufferGeometry()` no index. Good.

Potential issue: `sailMesh.castShadow = true;` Traverse. Good.

Potential issue: `mast` cylinder. Good.

Potential issue: `cabin` box. Good.

Potential issue: `deck` box. Good.

Potential issue: `hull` sphere. Good.

Potential issue: `hull.scale.set(0.82, 0.48, 2.0);` Sphere radius 1, length 4. Good. Position y=0.12. Deck at 0.58. Good.

Potential issue: `boat.position.y = h + 0.18` means hull bottom at 0.18+0.12-0.48=-0.18 below water. Good.

Potential issue: `deck` y=0.58, size 1.35,0.12,3.3. Good.

Potential issue: `cabin` y=0.95, size 0.9,0.65,1.2, z=-0.35. Good.

Potential issue: `mast` y=2.0, height 3.0, z=0.25. Good. Sail from y 0.9 to 3.1. Good.

Potential issue: `sail` vertices x=0.03. Good.

Potential issue: `boom` maybe not. Fine.

Need maybe add a small flag? no.

Potential issue: `const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0.0, side: THREE.DoubleSide });` With instance colors. Good.

Potential issue: `leafGeo` PlaneGeometry width 0.55 height 2.6. After translate, y 0..2.6. Good.

Potential issue: `pos.setZ(i, 0.35 * t * t + 0.08 * Math.sin(t * Math.PI));` At t=0 z=0, t=1 z=0.35. Good.

Potential issue: `pos.setX(i, pos.getX(i) * width);` At base width 0.02, tip 0.02. Good.

Potential issue: `geo.computeVertexNormals();` Good.

Potential issue: `const leafData: LeafData[] = [];` Good.

Potential issue: `const up = new THREE.Vector3(0, 1, 0);` Good.

Potential issue: `const dir = new THREE.Vector3(...).normalize();` Good.

Potential issue: `const q = new THREE.Quaternion().setFromUnitVectors(up, dir);` If dir is exactly -up? Not. Good.

Potential issue: `const twist = new THREE.Quaternion().setFromAxisAngle(up, angle * 0.5 + i * 0.3);` This rotates around world Y, then q.multiply(twist) applies local? Actually q * twist rotates around local Y after q? Quaternion multiplication q * twist means apply twist first then q? In three, q.multiply(twist) = q * twist. For vector v, (q*twist)v = q(twist(v)). Twist around Y in local leaf coordinates before q. Since leaf local Y is its axis, twist around local Y. Good.

Potential issue: `leafData.push({ position: crown.clone().add(new THREE.Vector3(0, 0.05, 0)), ...})` Good.

Potential issue: `const scale = 0.85 + 0.25 * Math.sin(i * 2.1 + p * 1.3);` Could be 0.6-1.1. Good.

Potential issue: `phase: p * 1.7 + i * 0.8`. Good.

Potential issue: `const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Potential issue: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Potential issue: `leaves.frustumCulled = false;` Good.

Potential issue: `leaves.castShadow = true;` Good.

Potential issue: `island.add(leaves);` Good.

Potential issue: `for (let i=0; i<leafData.length; i++) { ... leaves.setColorAt(i, leafColor); }` Good.

Potential issue: `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` Good.

Potential issue: `const dummy = new THREE.Object3D();` defined before initial matrix loop. Good.

Potential issue: `const _swayEuler = new THREE.Euler(); const _swayQuat = new THREE.Quaternion();` Good.

Potential issue: `const leafData` used in animate. Good.

Potential issue: `const leaves` used in animate. Good.

Potential issue: `const boat` used. Good.

Potential issue: `const ocean` used. Good.

Potential issue: `const sunDir` used. Good.

Potential issue: `const sun` used. Good.

Potential issue: `const island` used. Good.

Potential issue: `const scene`, `camera`, `renderer` used. Good.

Potential issue: `const clock` used. Good.

Potential issue: `let waveTime = 0;` used. Good.

Potential issue: `let firstFrame = true;` used. Good.

Potential issue: `const animate = () => { ... }` uses `renderer.setAnimationLoop(animate);` Good.

Potential issue: `renderer.setAnimationLoop(animate);` after `window.addEventListener`. Good.

Potential issue: `onResize` function uses `renderer` and `camera` defined before? Function declaration can reference later const? It is called after initialization. But if function declaration before const, closure okay. We'll define after renderer/camera maybe. Simpler define after camera. Good.

Need maybe `window.addEventListener('resize', onResize);` after function. Good.

Need maybe `onResize();` initial? Renderer size set. Camera aspect set. No need. But call maybe. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` before append. Good.

Need maybe `renderer.setPixelRatio` before setSize. Good.

Need maybe `document.body.appendChild(renderer.domElement);` after style. Good.

Need maybe `document.body.style.margin = '0';` before. Good.

Need maybe `document.body.style.overflow = 'hidden';` Good.

Need maybe `renderer.domElement.style.cssText = 'display:block;width:100%;height:100%;';` But setSize sets width/height style in px, overriding? If cssText set after setSize, width 100% overrides. On resize setSize sets style width px, overriding 100%. That's okay. Could set cssText after append and not worry. Use `renderer.domElement.style.display = 'block';`. Body margin 0. Canvas size set by renderer. Good.

Need maybe `renderer.domElement.style.position = 'fixed'; renderer.domElement.style.inset = '0';` Not necessary. Body no margin. Canvas at top-left. Good.

Need maybe `document.body.appendChild(renderer.domElement);` Good.

Need maybe `renderer.setClearColor(0xbcd7e8, 1);` Good.

Need maybe `scene.fog = new THREE.FogExp2(0xbcd7e8, FOG_DENSITY);` Good.

Need maybe `scene.add(new THREE.HemisphereLight(...));` Good.

Need maybe `scene.add(new THREE.AmbientLight(0xffffff, 0.12));` Good.

Need maybe `sun.shadow.camera` update. Good.

Need maybe `sun.target.position.set(0,0,0);` default. Add target. Good.

Need maybe `sun.position.copy(sunDir).multiplyScalar(120);` Good.

Need maybe `sun.shadow.camera.near = 1; far = 300;` Good.

Need maybe `sun.shadow.camera.left = -42;` etc. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);` Good.

Need maybe `sun.shadow.bias = -0.0004;` Good.

Need maybe `sun.shadow.normalBias = 0.02;` Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` Good.

Need maybe `sun.castShadow = true;` default? DirectionalLight castShadow false by default. Set true. Good.

Need maybe `renderer.shadowMap.enabled = true;` Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping;` Good.

Need maybe `renderer.toneMappingExposure = 0.95;` Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;` Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);` Good.

Need maybe `camera.aspect = window.innerWidth / window.innerHeight;` Good.

Need maybe `camera.updateProjectionMatrix();` Good.

Need maybe `camera.position.set(35,12,35); camera.lookAt(0,2,0);` Good.

Need maybe `camera.near=0.1; far=2000;` Good.

Need maybe `new THREE.PerspectiveCamera(50, aspect, 0.1, 2000);` Good.

Need maybe `const scene = new THREE.Scene();` Good.

Need maybe `const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });` Good.

Need maybe `renderer.domElement` append. Good.

Need maybe `window as any` exposures. Good.

Need maybe `(window as any).__ready = true;` after first render. Good.

Potential issue: `window` in TS DOM lib. Fine.

Potential issue: `document.body` maybe null? In browser script at end body? The file likely loaded in body. But to be safe `document.body.appendChild`. If body null, error. Page has body. Fine. Could use `document.body!.appendChild`. Strict no null? `document.body` type HTMLElement, not null. Good.

Potential issue: `window.devicePixelRatio` maybe undefined? number. Good.

Potential issue: `THREE.SRGBColorSpace` exists. Good.

Potential issue: `THREE.ACESFilmicToneMapping` exists. Good.

Potential issue: `THREE.PCFSoftShadowMap` exists. Good.

Potential issue: `THREE.DynamicDrawUsage` exists. Good.

Potential issue: `THREE.DoubleSide` exists. Good.

Potential issue: `THREE.BackSide` exists. Good.

Potential issue: `THREE.Float32BufferAttribute` exists. Good.

Potential issue: `THREE.CatmullRomCurve3` exists. Good.

Potential issue: `THREE.TubeGeometry` exists. Good.

Potential issue: `THREE.DodecahedronGeometry` exists. Good.

Potential issue: `THREE.MathUtils.clamp` exists. Good.

Potential issue: `Color.offsetHSL` exists. Good.

Potential issue: `Color.lerp` exists. Good.

Potential issue: `Color.copy` exists. Good.

Potential issue: `Vector3.setFromUnitVectors`? Actually Quaternion.setFromUnitVectors. Good.

Potential issue: `Quaternion.setFromAxisAngle` exists. Good.

Potential issue: `Euler.set` exists. Good.

Potential issue: `Object3D.updateMatrix` exists. Good.

Potential issue: `InstancedMesh.setMatrixAt` exists. Good.

Potential issue: `InstancedMesh.setColorAt` exists. Good.

Potential issue: `InstancedMesh.instanceColor` type `InstancedBufferAttribute | null`. Good.

Potential issue: `instanceMatrix.needsUpdate` property. Good.

Potential issue: `geometry.attributes.position` type. Cast. Good.

Potential issue: `geometry.attributes.normal` type. Cast. Good.

Potential issue: `BufferAttribute.setY` exists. Good.

Potential issue: `BufferAttribute.setX`, setZ. Good.

Potential issue: `BufferAttribute.getY`, getX, getZ. Good.

Potential issue: `BufferAttribute.count` exists. Good.

Potential issue: `PlaneGeometry` after rotateX. Good.

Potential issue: `geometry.computeVertexNormals()` exists. Good.

Potential issue: `geometry.setAttribute` exists. Good.

Potential issue: `new THREE.BufferAttribute(verts, 3)` with Float32Array. Good.

Potential issue: `sailGeo.computeVertexNormals()` with non-indexed. Good.

Potential issue: `new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0 })` Good.

Potential issue: `new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 0.9 })` Good.

Potential issue: `new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0.0, side: THREE.DoubleSide })` Good.

Potential issue: `new THREE.MeshStandardMaterial({ color: 0xf2efe6, roughness: 0.8, side: THREE.DoubleSide })` Good.

Potential issue: `new THREE.MeshStandardMaterial({ color: 0x8a6a4a, roughness: 0.7 })` for mast. Good.

Potential issue: `new THREE.MeshStandardMaterial({ color: 0x1b4f72, roughness: 0.4, metalness: 0.1 })` for stripe? not.

Need maybe add a blue stripe? Could add a thin box at deck edge. Not necessary.

Let's maybe add a small cabin window for detail:
```
const windowMat = new THREE.MeshStandardMaterial({ color: 0x0d2433, roughness: 0.2, metalness: 0.2 });
const winGeo = new THREE.BoxGeometry(0.02, 0.22, 0.45);
const winL = new THREE.Mesh(winGeo, windowMat); winL.position.set(-0.46, 1.02, -0.35);
const winR = new THREE.Mesh(winGeo, windowMat); winR.position.set(0.46, 1.02, -0.35);
boat.add(winL, winR);
```
Cabin width 0.9 => sides ±0.45. Window x ±0.46. Good. Cast shadows. Fine.

Need maybe add a bowsprit? no.

Need maybe add a flag on mast? no.

Need maybe add a small blue stripe on hull using a torus? no.

Need maybe add a wake? no.

Need maybe add a few birds? no.

Need maybe add clouds? no.

Need maybe add underwater caustics? no.

Need maybe add island rocks. Good.

Rocks:
```
const rockMat = new THREE.MeshStandardMaterial({ color: 0x77736a, roughness: 0.95 });
const rockPositions = [[-14,6],[13,-8],[-9,-12],[15,5]];
for (let i=0; i<rockPositions.length; i++) {
 const [rx,rz] = rockPositions[i];
 const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(1,0), rockMat);
 const s = 0.6 + 0.4*Math.sin(i*2.1);
 rock.scale.set(s*1.4, s*0.8, s);
 rock.position.set(rx, islandHeight(rx,rz)+0.2, rz);
 rock.rotation.set(i*0.7, i*1.3, i*0.4);
 rock.castShadow = true; rock.receiveShadow = true;
 island.add(rock);
}
```
Need rock positions within island? r: 15.2, 15.3, 15, 15.8. Height at 15: falloff (1-0.769)^1.5=0.111*10.8=1.2 + noise. Rocks near shore. Good. Some may be in water if height low. Fine. At r=15.8 h ~0.9. Rock y ~1.1. Good.

Need maybe rock geometry shared? Could create one geometry and reuse. Use `const rockGeo = new THREE.DodecahedronGeometry(1,0);` outside loop. Good. Scale per mesh. Good.

Need maybe palm positions avoid rocks. Fine.

Need maybe island group add rocks. Good.

Need maybe island group add island mesh first. Good.

Need maybe leaves add after palms. Good.

Need maybe `island.add(leaves);` after leaves creation. Good.

Need maybe `scene.add(island);` after. Good.

Need maybe `const islandMesh = new THREE.Mesh(islandGeo, islandMat);` Good.

Need maybe `islandMesh.receiveShadow = true;` Good.

Need maybe `island.add(islandMesh);` Good.

Need maybe `const island = new THREE.Group();` before. Good.

Need maybe `island.name = 'island';` not necessary.

Need maybe `boat.name = 'boat';` not.

Need maybe `oceanMesh.name = 'ocean';` not.

Need maybe `leaves.name = 'leaves';` not.

Need maybe `sun.name = 'sun';` not.

Need maybe expose. Good.

Let's consider shadow map and sky. Directional light shadow camera ±42, but sun position 120 away. Shadow camera near 1 far 300. The light looks at origin. Island and boat within ±20. Good. Shadow map covers. Good.

Need maybe `sun.shadow.camera` left/right etc. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();` Good.

Need maybe `sun.shadow.mapSize.width` etc. set. Good.

Need maybe `renderer.shadowMap.enabled = true;` before render. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` Good.

Need maybe `renderer.shadowMap.autoUpdate = true;` default. Good.

Need maybe `sun.shadow.bias = -0.0003;` Good.

Need maybe `sun.shadow.normalBias = 0.02;` Good.

Need maybe `sun.shadow.radius = 2;` PCFSoft? radius ignored? fine.

Need maybe `sun.shadow.camera` covers boat at 18.4. Good.

Need maybe `sun.target` added. Good.

Need maybe `sun.position.copy(sunDir).multiplyScalar(120);` Good.

Need maybe `sunDir` normalized. Good.

Need maybe sky sun uniform uses same `sunDir`. Good.

Need maybe water sun uniform uses same. Good.

Need maybe `uSunDirection` value `sunDir.clone()`. Good.

Need maybe `uSunColor` value `new THREE.Color(0xfff1cf)`. Good.

Need maybe `uZenithColor` `new THREE.Color(0x2f6fa8)`. Good.

Need maybe `uHorizonColor` `new THREE.Color(0xcfe8f5)`. Good.

Need maybe `uFogColor` `new THREE.Color(0xbcd7e8)`. Good.

Need maybe `uDeepColor` `new THREE.Color(0x063b52)`. Good.

Need maybe `uShallowColor` `new THREE.Color(0x1fb6b0)`. Good.

Need maybe `uFogDensity` `FOG_DENSITY`. Good.

Need maybe ocean uniforms `uTime`. Good.

Need maybe sky uniforms `uSunDirection`, `uSunColor`, `uZenithColor`, `uHorizonColor`. Good.

Need maybe sky material `depthWrite:false`, `depthTest:false`, `side:THREE.BackSide`, `fog:false`. Good.

Need maybe sky mesh `renderOrder = -1000; frustumCulled = false;`. Good.

Need maybe sky sphere radius 900. Camera far 2000. Good.

Need maybe ocean plane 520. Sky 900. Good.

Need maybe fog far ocean. Good.

Need maybe island standard material fog true default. Good.

Need maybe boat standard material fog true. Good.

Need maybe leaves standard material fog true. Good.

Need maybe sky not fog. Good.

Need maybe ocean custom fog. Good.

Need maybe renderer clear color. Good.

Need maybe scene.background? Sky covers. If sky depthTest false and render first, covers. Good. But if sky material depthTest false and renderOrder -1000, it draws first. Then ocean. Good. If renderer clears, sky covers. Good.

Potential issue: Sky sphere with depthTest false and BackSide, camera inside. It will render backfaces. Good.

Potential issue: Sky sphere vertex `vWorldDir = normalize(world.xyz - cameraPosition);` For backfaces, world position on sphere. Good.

Potential issue: Sky fragment `dir.y` for below horizon. Good.

Potential issue: Sun disc may be behind island? It's sky, island draws over. Good.

Need maybe add a sun glow visible. Good.

Potential issue: Ocean spec uses sunDir but sun is behind island; spec on water maybe visible. Good.

Need maybe water Fresnel reflection of sky. Good.

Need maybe deep/shallow color. Good.

Need maybe foam near crests and shore. Good.

Need maybe waves clearly visible. Amplitudes sum 1.0, crest-to-trough 2.0. Good.

Need maybe wave time. Good.

Potential issue: `heightAt` at boat uses waveTime updated before boat. Good.

Potential issue: `time()` returns waveTime. Good.

Potential issue: If user calls heightAt with t different, works. Good.

Potential issue: Shader uses `uTime` same. Good.

Need maybe no external. Good.

Let's now produce final code. Ensure code block only. Use ```ts. No extra. Need not mention. Let's write.

Wait, one more thought: `ShaderMaterial` with `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`: In three r160, `colorspace_fragment` chunk is:
```
gl_FragColor = linearToOutputTexel( gl_FragColor );
```
`linearToOutputTexel` defined in prefix? For ShaderMaterial, WebGLProgram includes `colorspace_pars_fragment` and `getTexelEncodingFunction`? I think yes. Many custom shaders include these. Good.

Potential issue: If ShaderMaterial `toneMapped` default true, prefix includes tone mapping. Good.

Potential issue: Sky shader with `depthTest:false` and `toneMapped:true`. Good.

Potential issue: Ocean shader `fog:false` but custom fog. Good.

Potential issue: `ShaderMaterial` `uniforms` type. Good.

Potential issue: `uFogDensity` value number. Good.

Potential issue: `uTime` value number. Good.

Potential issue: `uSunDirection` value Vector3. Good.

Potential issue: `uDeepColor` value Color. Good.

Potential issue: `uZenithColor` etc. Good.

Potential issue: `uSunColor` value Color. Good.

Potential issue: `uHorizonColor` value Color. Good.

Potential issue: `uFogColor` value Color. Good.

Potential issue: `uShallowColor` value Color. Good.

Potential issue: `uSunDirection` in sky. Good.

Potential issue: `uSunColor` in sky. Good.

Potential issue: `uZenithColor` in sky. Good.

Potential issue: `uHorizonColor` in sky. Good.

Need maybe `skyMat` uniforms no uTime. Good.

Potential issue: `const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), skyMat);` Good.

Potential issue: `sky.renderOrder = -1000;` Good.

Potential issue: `scene.add(sky);` Good.

Potential issue: `scene.fog` set before materials? Materials fog default true, uses scene fog at render. Good.

Potential issue: `islandMat` vertexColors. Good.

Potential issue: `islandMesh.receiveShadow = true;` Good.

Potential issue: `islandMesh.castShadow = false;` default false. Good.

Potential issue: `palmTrunk.castShadow = true;` Good.

Potential issue: `palmTrunk.receiveShadow = true;` Good.

Potential issue: `rock.castShadow = true;` Good.

Potential issue: `rock.receiveShadow = true;` Good.

Potential issue: `leaves.castShadow = true;` Good.

Potential issue: `leaves.receiveShadow = false;` default false. Good.

Potential issue: `boat.traverse` sets receiveShadow true. Good.

Potential issue: `boat` group castShadow? Group no. Meshes yes.

Potential issue: `boat.position` initial. Good.

Potential issue: `boat.rotation.order`? Set in animate. Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` If Euler order set each frame, okay. Good.

Potential issue: `boat.position.y` uses h + 0.18. Good.

Potential issue: `const h = heightAt(bx, bz, waveTime);` Good.

Potential issue: `const forward = new THREE.Vector2(Math.sin(yaw), Math.cos(yaw));` Good.

Potential issue: `const right = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw));` Good.

Potential issue: `const hF = heightAt(bx + forward.x * 1.6, bz + forward.y * 1.6, waveTime);` Good.

Potential issue: `const hB = heightAt(bx - forward.x * 1.6, bz - forward.y * 1.6, waveTime);` Good.

Potential issue: `const hR = heightAt(bx + right.x * 0.8, bz + right.y * 0.8, waveTime);` Good.

Potential issue: `const hL = heightAt(bx - right.x * 0.8, bz - right.y * 0.8, waveTime);` Good.

Potential issue: `const pitch = Math.atan2(hB - hF, 3.2);` Good.

Potential issue: `const roll = Math.atan2(hR - hL, 1.6);` Good.

Potential issue: `boat.rotation.set(pitch, yaw, roll, 'YXZ');` Good.

Potential issue: `boat.position.set(bx, h + 0.18, bz);` Good.

Potential issue: `boat.position` y set after rotation? no matter.

Potential issue: `boat` stays within 25. Good.

Potential issue: `waveTime` updated before boat. Good.

Potential issue: `ocean.material.uniforms.uTime.value = waveTime;` Need cast material to ShaderMaterial. `const oceanMat = oceanMesh.material as THREE.ShaderMaterial;` Then update. Or `oceanMesh.material.uniforms` type Material doesn't have. Use `const oceanMat`. Good. In animate `oceanMat.uniforms.uTime.value = waveTime;`. Good.

Potential issue: `oceanMat` defined. Good.

Potential issue: `ocean` object uses heightAt. Good.

Potential issue: `oceanMat.uniforms.uTime.value` type any. Good.

Potential issue: `const oceanMesh = new THREE.Mesh(oceanGeo, oceanMat);` Good.

Potential issue: `oceanMesh.frustumCulled = false;` Good.

Potential issue: `scene.add(oceanMesh);` Good.

Potential issue: `oceanMesh.receiveShadow` not. Fine.

Potential issue: `oceanGeo.rotateX(-Math.PI / 2);` Good.

Potential issue: `const oceanGeo = new THREE.PlaneGeometry(520, 520, 256, 256);` Good.

Potential issue: `oceanGeo.rotateX(-Math.PI / 2);` Good.

Potential issue: `const oceanMat = new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader: oceanVertexShader, fragmentShader: oceanFragmentShader, side: THREE.FrontSide });` Good.

Potential issue: `oceanUniforms` object inferred. Good.

Potential issue: `uTime` value 0. Good.

Potential issue: `waveGLSL` string. Good.

Potential issue: `WAVES` array. Good.

Potential issue: `makeWave` function. Good.

Potential issue: `interface Wave` includes wavelength/speed maybe unused? We use k/omega. `wavelength` and `speed` stored but not used after. TS noUnusedLocals? Not enabled by strict? `noUnusedLocals` is not part of strict. But if tsc --strict only, noUnusedLocals false. Fine. Could omit wavelength/speed from interface? We need makeWave params. Store only dx,dz,amp,k,omega,phase. Simpler. Interface:
```
interface Wave { dx:number; dz:number; amp:number; k:number; omega:number; phase:number; }
```
makeWave computes. Good. No unused. Use.

Potential issue: `const WAVES: Wave[] = [ makeWave(...), ... ];` Good.

Potential issue: `waveGLSL` uses `w.k.toFixed(6)` etc. Good.

Potential issue: `w.dx.toFixed(6)` may produce "-0.600000". GLSL okay. Good.

Potential issue: `w.phase.toFixed(6)`. Good.

Potential issue: `w.amp.toFixed(6)`. Good.

Potential issue: `w.omega.toFixed(6)`. Good.

Potential issue: `w.k.toFixed(6)`. Good.

Potential issue: GLSL `vec2(-0.600000, 0.800000)` okay.

Potential issue: `dot(vec2(...), pos.xz)` okay.

Potential issue: `grad += ... * vec2(...)`. Good.

Potential issue: `h += ...`. Good.

Potential issue: `pos.y += h;`. Good.

Potential issue: `vNormalW = normalize(vec3(-grad.x, 1.0, -grad.y));`. Good.

Potential issue: `vWorldPos = world.xyz;`. Good.

Potential issue: `gl_Position = projectionMatrix * viewMatrix * world;`. Good.

Potential issue: `modelMatrix` available. Good.

Potential issue: `viewMatrix` available. Good.

Potential issue: `projectionMatrix` available. Good.

Potential issue: `position` attribute available. Good.

Potential issue: `cameraPosition` in fragment. Good.

Potential issue: `uTime` in fragment. Good.

Potential issue: `vHeight` varying. Good.

Potential issue: `vNormalW` varying. Good.

Potential issue: `vWorldPos` varying. Good.

Potential issue: `smoothstep` in GLSL. Good.

Potential issue: `pow(up, 0.55)` with up 0. Good.

Potential issue: `pow(sunDot, 420.0)` with sunDot 0. Good.

Potential issue: `exp` available. Good.

Potential issue: `length` available. Good.

Potential issue: `reflect` available. Good.

Potential issue: `normalize` available. Good.

Potential issue: `max` available. Good.

Potential issue: `clamp` available. Good.

Potential issue: `mix` available. Good.

Potential issue: `sin` available. Good.

Potential issue: `gl_FragColor` available. Good.

Potential issue: `#include` directives at line start? In template string, need newlines. We'll put:
```
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
The `#include` must be at beginning of line (after whitespace okay). Good.

Potential issue: Sky fragment same. Good.

Potential issue: `vWorldDir` varying. Good.

Potential issue: `world.xyz - cameraPosition` in vertex. Good.

Potential issue: `gl_Position = projectionMatrix * viewMatrix * world;`. Good.

Potential issue: `modelMatrix` available. Good.

Potential issue: `cameraPosition` available. Good.

Potential issue: `uSunDirection` etc. Good.

Potential issue: `pow(sunDot, 1400.0)` maybe precision. Use 900.0. Good.

Potential issue: `smoothstep(0.12, -0.05, dir.y)` invalid if edge0>edge1? GLSL smoothstep results undefined if edge0 >= edge1. Avoid. Use `1.0 - smoothstep(-0.05, 0.12, dir.y)`. Good.

Sky fragment:
```
float horizonBlend = 1.0 - smoothstep(-0.05, 0.12, dir.y);
col = mix(col, uHorizonColor, horizonBlend * 0.65);
```
At dir.y=0, smoothstep(-0.05,0.12,0)=~0.2? horizonBlend 0.8. Good. At up high, 0. Good. Below, 1. Good.

Need maybe `float up = max(dir.y, 0.0);` Good.

Need maybe sun glow. Good.

Need maybe `col += uSunColor * pow(sunDot, 900.0) * 5.0;` Good.

Need maybe `col += uSunColor * pow(sunDot, 18.0) * 0.25;` Good.

Need maybe `gl_FragColor = vec4(col, 1.0);` Good.

Potential issue: Sky colors linear and tone mapped. Good.

Potential issue: Ocean colors linear. Good.

Potential issue: Island colors linear. Good.

Potential issue: `new THREE.Color(0xd8c08a)` with color management. Good.

Potential issue: `tmpColor.offsetHSL` modifies. Good.

Potential issue: `colors.push(tmpColor.r, tmpColor.g, tmpColor.b);` Good.

Potential issue: `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));` Good.

Potential issue: `islandMat` vertexColors. Good.

Potential issue: `islandMesh` receiveShadow. Good.

Potential issue: `islandGeo.computeVertexNormals()` after displacement. Good.

Potential issue: `pos.needsUpdate = true;` before compute? Set after loop. Good.

Potential issue: `normal` attr after compute. Good.

Potential issue: `const normal = geometry.attributes.normal as THREE.BufferAttribute;` Good.

Potential issue: `const slope = 1.0 - normal.getY(i);` Normal y can be negative? Terrain mostly up. Good.

Potential issue: `smoothstep` JS function. Good.

Potential issue: `islandHeight` uses `smoothstep(18.0, 24.0, r)`. Good.

Potential issue: `Math.pow(Math.max(0, 1 - r / 19.5), 1.5)`. Good.

Potential issue: `const n = ...` Good.

Potential issue: `let h = 10.8 * falloff + n * falloff * 1.8;` Good.

Potential issue: `h -= 1.4 * smoothstep(18.0, 24.0, r);` Good.

Potential issue: At r=0 h=10.8 + n*1.8. n at 0: sin(1.3)*cos(-0.7)*0.55 + sin(2.1)*0.35 + cos(0)*0.18 = 0.963*0.765*0.55=0.405 +0.863*0.35=0.302 +0.18=0.887. h=10.8+1.597=12.397. Peak 12.4 within 5-15. Good. At r=19.5 falloff 0, h=-1.4*smoothstep(18,24,19.5). smoothstep t=(1.5/6)=0.25, 0.156, h=-0.219. Shore around 19.3. Good.

Potential issue: Island geometry 44 extends to r=31 at corners, h=-1.4. Ocean covers. Good.

Potential issue: Boat at r=18.4, island h maybe 0.1. Boat hull may intersect shore. But boat at water+0.18, hull bottom -0.18, island h 0.1, slight. Could move boat to (12.5,14.5) r=19.1? Requirement about (12,0,14). Keep. Island shore maybe 19.3. Boat just inside? r=18.4 <19.3, island h maybe 0.3. Boat might be on beach. Hmm. Need ensure boat floats next to island, not on it. We can adjust island radius smaller or boat position. Requirement boat at about (12,0,14) and island 30-50 across. If island radius 17.5 (diameter 35), boat at 18.4 outside. Let's set island falloff radius 17.8 instead of 19.5. Then at r=18.4 falloff 0, h=-1.4*smoothstep(16.5,22.5,18.4) ~ -0.2. Boat outside. Island across ~35.6, within 30-50. Good. Palm positions r up to 11, height at 11: falloff (1-11/17.8=0.382)^1.5=0.236*10.8=2.55. Good. At r=15: (0.157)^1.5=0.062*10.8=0.67, rocks near shore. Good. Island diameter 35.6. Boat at 18.4 just outside. Shore around 17.5. Good. Let's adjust islandHeight radius 17.8, subtract smoothstep(16.5,22.5,r). At r=18.4, falloff 0, subtract 1.4*smoothstep(16.5,22.5,18.4): t=1.9/6=0.316, smooth=0.235, h=-0.329. Boat floats. Good. Island shore around 17.2. Boat 1.2 units offshore. Good. Palm positions max r=11.05, height 2.55. Good. Island peak 12.4. Across 35.6. Good. Use radius 17.8. Great.

Need shore foam ring in ocean shader currently 16.5-23.5. Island shore ~17.2. Foam ring starts 16.5, good. Maybe adjust to 15.5-21.5. Use `smoothstep(15.5, 17.5, r) * (1.0 - smoothstep(19.0, 22.0, r))`. Island shore 17.2. Good. Boat at 18.4 in foam ring. Nice. Let's set shore = smoothstep(15.5,17.5,r)*(1-smoothstep(19.0,22.0,r)). Good.

Need island geometry size 44 still. Good.

Need palm positions maybe [-7,-4] r=8.06 h? falloff (1-0.453)^1.5=0.404*10.8=4.36. Good. [1,-11] r=11.05 h=2.55. Good. [4,10] r=10.77 h=2.75. Good. All >1.5. Good.

Need rocks positions r=15.2 h? falloff (1-0.854)^1.5=0.0557*10.8=0.60. Rock y=0.8. Near shore. Good. Some may be in water. Fine.

Need boat at 18.4, island h negative. Good.

Need island peak 12.4. Good.

Need maybe island across 35.6, within 30-50. Good.

Need maybe boat distance 18.4 <25. Good.

Need maybe camera view. Good.

Let's update islandHeight:
```
const falloff = Math.pow(Math.max(0, 1 - r / 17.8), 1.5);
...
h -= 1.4 * smoothstep(16.5, 22.5, r);
```
At r=17.8 falloff 0, subtract 1.4*smoothstep(16.5,22.5,17.8): t=1.3/6=0.2167 smooth=0.115, h=-0.161. Shore around 17.5. Good.

Need maybe island mesh edges below water. At r=22, h=-1.4. Good.

Need maybe ocean shore foam ring. Good.

Need maybe boat at 18.4 just outside. Good.

Need maybe palm at r=11 height 2.55. Good.

Need maybe island radius 17.8, diameter 35.6. Good.

Need maybe rocks at r=15.8 h? falloff (1-0.888)^1.5=0.0375*10.8=0.405. Rock y=0.6. Good.

Need maybe add a beach. Vertex colors. Good.

Potential issue: Boat at (12,14) r=18.44, island height -0.2. Good.

Need maybe boat stays within 25. Good.

Need maybe ocean height at boat. Good.

Now final code. Ensure no extra text. Let's produce. 