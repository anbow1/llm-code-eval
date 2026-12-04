We need produce single TS file, compile strict, Three.js. Need be careful with types. Let's design.

We need ocean ShaderMaterial with vertex displacement sum of >=3 directional waves (Gerstner or sine), normals, fresnel, sky reflection, specular, foam. Expose heightAt matching shader exactly. Use uniforms time. Since plane geometry displaced, heightAt returns vertical displacement at undisplaced x,z. Use sum of sine waves: h = Σ A_i * sin(dot(dir_i, (x,z)) * k_i + ω_i * t + phase). That's easy and matches shader. Need normals from derivative. Use 4 waves. Amplitudes sum ~1.2. Crest-to-trough maybe ~2. Need "clearly visible height about 0.5 to 2". Choose amplitudes: 0.45, 0.3, 0.2, 0.12 sum ~1.07, crest to trough ~2.14 maybe okay. Frequencies: wavelengths 28, 19, 13, 9; directions varied. Speeds. Wave time uniform. Ocean plane 400x400 at origin, subdiv 256x256. ShaderMaterial. Need fog integrated manually? ShaderMaterial doesn't auto fog unless fog true and includes fog chunks. We can implement fog in fragment using uniforms fogColor/near/far. Need scene.fog. Could pass fog color and distances. But match sky horizon. Simpler custom fog based on distance from camera: mix color with horizon. Use vWorldPos. 

Shader details: vertex calculate height and normal analytically? For good shading, compute normal from derivative in fragment or vertex. Use analytic gradients in vertex, interpolate normal. Need Gerstner-ish? Fine with sine. Compute derivative: dh/dx = Σ A * cos(phase) * k * dir.x; dh/dz similarly. Normal = normalize(vec3(-dh/dx, 1, -dh/dz)). Vertex normal attribute maybe.

Need specular sun highlight: sun direction uniform, view dir. Fresnel: F = pow(1 - dot(normal, viewDir), 5) etc. Reflection of sky: approximate sky gradient by direction with skyColor. Add sun specular using Blinn-Phong with high exponent. Deep/shallow color based on height or depth near shore? Use height and radial distance? Could use shallow color if near island (distance from origin < 25). Ocean near island shore. Compute shallow foam near shore in fragment using world pos distance to island? Island radius ~22. Add foam near shore and crests.

Foam near crests: based on height > threshold and derivative? Use smoothstep. Could add foam using noise-ish sin. No texture. Use procedural pattern. Fine.

Sky: use Sky addon. Need import from 'three/addons/objects/Sky.js'. Types available? three types include addons? With tsc strict and module resolution? Usually yes if three package types. Need import Sky from 'three/addons/objects/Sky.js'; There may be no declaration? It should. But to be safe? They asked compile. Sky addon type exists in @types/three? Recent three ships types? Three package. In a typical environment, imports resolve. We can use Sky. But Sky addon uses uniforms; type. Need set sun position via uniforms['sunPosition'].value.copy(...). Sky's material. Also scene.background? The sky mesh is huge. Add.

Alternatively make gradient sky dome with ShaderMaterial to avoid addon types. But visible sun position. Could draw sun as sphere? Sky addon simpler but shadows? Sky is mesh no cast. Use Sky. Need set renderer toneMappingExposure. Sky addon has turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. Need update.

Sun DirectionalLight matching sky sun direction. Need compute sun position via spherical coordinates. Use elevation ~ 20 deg? Good. direction from sun position? For directional light, position is where light comes from. Sky sunPosition normalized direction from origin to sun. Set sun.position = direction * 100. Light target at origin. Use sunDirection for ocean uniform. Note light direction points from sun to scene, shader sunDir should be direction toward sun (normalize position). We'll use sunDir = normalize(sunPos). In specular, half = normalize(sunDir + viewDir). Fine.

Camera exactly (35,12,35) look at (0,2,0). Set camera.position.set(35,12,35); camera.lookAt(0,2,0). OrbitControls optional. Requirement keep this view; if using OrbitControls, set target (0,2,0) and controls.update, no auto. But camera.position must be exactly (35,12,35) at setup. OrbitControls may change on update? If target set and update, position stays. It's okay. But exposing camera. Could avoid OrbitControls to keep exact and not import extra. Requirement says allowed if start there and do not move by themselves. Not required. We can skip controls. But interactive? fine.

Boat: group with hull (maybe Lathe? primitives). Build a small sailboat about 4 units long. Use hull: custom shape? "built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes in one Group)". Could make hull from elongated stretched sphere or box with tapered shape via BufferGeometry? Primitive maybe use SphereGeometry scaled 2,0.6,0.9; or BoxGeometry with rounded? For looks, use Extrude? But "primitives" is okay. Need hull with realistic shape. Use a custom hull mesh from BufferGeometry maybe fine. But they'd expect primitives. Use LatheGeometry? We can create hull via SphereGeometry scaled. Add deck box. Cabin. Mast cylinder. Sail plane (triangle BufferGeometry) or two. At least 3 meshes. Need cast shadows. Boat group positioned at (12,0,14) initially? It floats at about (12,0,14) and stays within 25 of origin, may drift slowly. We'll animate x,z slowly around (12,14), maybe circular drift within 25: x = 12 + sin(t*0.03)*2; z =14 + cos(t*0.025)*2. Initial near? At t=0 x=12, z=16 if cos. Better define base with drift: x = 12 + sin(t*0.05)*1.5; z = 14 + cos(t*0.04)*1.5; at t=0 z=15.5. Could set offset to start at 14: z = 14 + sin(t*0.04 + Math.PI/2?) cos=1. fine. Stays within < 18. y = heightAt(x,z,waveTime) + const offset. Need boat waterline offset perhaps 0.35. Group origin at waterline? If hull center at y=0.4 and water offset 0.1? They require y = heightAt + constant offset. Use y = h + 0.15. Group origin maybe waterline; hull geometry centered with bottom at -0.45, deck at 0.4. Then boat group origin at water level, hull partially submerged if offset 0.15 (bottom -0.3 below water? Actually water h; boat origin h+0.15, bottom h+0.15-0.45 = h-0.3, submerged 0.3, good). Deck above. Fine.

Pitch/roll from sampling. Need define orientation. Boat forward direction along local +Z? Use group rotation. If boat length along local Z, pitch about X; roll about Z. We can compute heights front/back along world approximate? Need since boat rotates. Simpler: forward = (sin(yaw?),0,cos?) boat initially facing? We can set boat yaw maybe 0.5. Compute slope in local forward and side directions using world x,z. hFore = heightAt(x + f.x*2, z + f.z*2, T), hAft = heightAt(x - f.x*2, z - f.z*2, T), hSide = heightAt(x + right.x*1.5, z + right.z*1.5, T), hSide2 = ... Need pitch rotation that tilts. For boat local +Z forward, pitch about X such that front rises: rotation.x = -atan((hFore-hAft)/(4))? Need determine. Let's derive: local forward +Z. Rotation about X by angle θ maps +Z to (0, -sinθ? Actually rotation matrix X: y' = y cos - z sin, z' = y sin + z cos. Vector local +Z (0,0,1) -> (0, -sinθ, cosθ). So if θ positive, forward z has negative y. To raise front (positive y), need θ negative. pitch = -atan2(hFore-hAft, 4) (if front higher, pitch negative raises local +Z? θ negative => -sinθ positive y yes). Good. For roll about Z: local +X (right) rotation about Z θ: x' = x cos - y sin, y' = x sin + y cos; local +X -> (cos, sin, 0). Positive θ raises right side. roll = atan2(hSide - hOther, 3). Actually if right side higher, positive. Need right vector for yaw. Boat yaw maybe rotation.y = something. Compute forward vector from yaw: f = (sin(yaw), 0, cos(yaw))? For local +Z with rotation y, local +Z -> (sin y,0,cos y). Right = (cos y,0,-sin y)? Local +X -> (cos y,0,-sin y). Good. Set rotation.order = 'YXZ' and group.rotation.y=yaw; group.rotation.x=pitch; group.rotation.z=roll. With YXZ, okay.

But "y = heightAt(...) plus constant offset" exactly. They may test group.position.y equals heightAt + offset within tolerance. We'll set group.position.y = h + 0.15. Good.

Need ocean heightAt match wave time. Shader time uniform is elapsed accumulator. Use a `waveTime` variable updated each frame with delta, maybe time = elapsed (renderer loop clock). Use performance? Use THREE.Clock. In animation loop, delta from clock.getDelta, elapsed? Need __ocean.time() returns shader time right now. Use waveTime += delta (not using frame count). Uniforms time.value = waveTime. heightAt uses waveTime. Good. Could use elapsedTime but ensure same. Use waveTime.

Ocean material: Need uniforms: time, sunDirection, skyTopColor, skyHorizonColor, deepColor, shallowColor, sunColor, foamColor, cameraPos? In shader, view dir computed from cameraPosition built-in uniform available in ShaderMaterial? Three injects cameraPosition uniform yes for ShaderMaterial? I think yes, cameraPosition is available in vertex/fragment built-in uniform automatically? In ShaderMaterial, common uniforms includes modelMatrix, viewMatrix, projectionMatrix, normalMatrix, cameraPosition, etc. `cameraPosition` in fragment is available? Yes shader chunks? Actually ShaderMaterial automatically prepends built-in uniforms? In Three.js, ShaderMaterial gets built-in uniforms (cameraPosition, etc.) declared? Hmm, shader code receives `uniform mat4 modelMatrix; uniform mat4 viewMatrix;...`? For ShaderMaterial, the renderer prepends built-ins? Let me recall: WebGLProgram prefixes vertex shader with built-in uniforms? For ShaderMaterial, I think no automatic prefix except precision and defines? Actually Three.js ShaderMaterial shader source is used with prefix including common uniforms and attributes? Let's recall from Three.js: WebGLProgram builds prefixVertex = [ precision, defines, ... , 'uniform mat4 modelMatrix;', 'uniform mat4 modelViewMatrix;', 'uniform mat4 projectionMatrix;', 'uniform mat4 viewMatrix;', 'uniform mat3 normalMatrix;', 'uniform vec3 cameraPosition;', ... ] for ShaderMaterial? It includes built-in uniforms for all materials, maybe yes. In ShaderMaterial, `cameraPosition` is available. Attributes position, normal, uv available. For custom ocean plane, use position. In vertex shader, we can use `modelMatrix * vec4(position,1)` but plane is at origin with no rotation; position.x,z. The plane geometry should lie horizontal: PlaneGeometry creates in XY plane, rotate -PI/2. If rotate mesh, local positions not world. Better create PlaneGeometry(400,400,256,256), rotateX(-Math.PI/2) geometry itself; then position attributes are in local horizontal coordinates x,z with y=0. Mesh at origin no transform. Or create BufferGeometry manually. Use PlaneGeometry, geometry.rotateX(-Math.PI/2). Then in shader position.x/z are world-ish. Simpler, use mesh at origin. Could account modelMatrix if not. We'll keep mesh no rotation. In shader worldPos = vec3(position.x, height, position.z). Because mesh at origin. Fine. But if we use geometry rotate, yes.

Wave function in shader and JS. Need define arrays. GLSL: const int NWAVES = 4; uniform? We can hardcode. Need same. Use wave parameters:
dirs normalized:
1: dir (0.8, 0.6), wavelength 28, amp 0.45, speed? angular frequency = 2π / wavelength * speed? Want speed ~1.2. Let's define k = 2π/λ; omega = speed * k? For sine phase = k*dot(dir,xz) + omega*t + phase. If omega = sqrt(g*k)? Could choose omega = 1.0. Need speeds different. For visual, set omega values directly: 1.1, 1.45, 1.9, 2.4. Waves periods ~6s,4s etc. Need no alias? 256 grid 400 units => cell 1.56, wavelength min 9 -> okay. 
Wave params:
1 A=0.45, λ=30, dir=(0.8,0.6), omega=1.0, phase=0.0
2 A=0.32, λ=19, dir=(-0.6,0.8), omega=1.35, phase=1.7
3 A=0.20, λ=12, dir=(0.95,-0.3), omega=1.9, phase=4.2
4 A=0.12, λ=8.5, dir=(-0.3,-0.95), omega=2.4, phase=2.1
Sum amp 1.09; crest-to-trough max 2.18. Good.
Need "clearly visible crest-to-trough about 0.5 to 2". maybe 2.18 slightly high, but okay. Maybe reduce 4th 0.08 sum 1.05 = 2.1. Fine. Could set first 0.42 sum 1.02. Good.

Compute heightAt:
k = 2*Math.PI/lambda;
phase = k * (dir.x*x + dir.z*z) + omega*t + phaseOffset;
h += A*Math.sin(phase).
GLSL same.

Normals: derivative:
dhdx = Σ A*cos(phase)*k*dir.x; dhdz similarly. normal = normalize(vec3(-dhdx, 1.0, -dhdz)). But for water, normal scale maybe increase slope? Fine. Need normal from waves; add small ripple normal? Could add high-frequency detail in fragment using sin functions for sparkle. But heightAt only base waves. Shader can add detail shading not displacement. Good.

Vertex shader: compute wave height and normal. Pass vNormal and vWorldPos and vHeight and vWaveColor? Need compute foam maybe. Pass vCrest = height / max? Compute maybe vHeight.

Ocean ShaderMaterial has transparent? no. depthWrite true. Use side FrontSide. Need shadow receive? ShaderMaterial can receive shadows if lights? Not automatically. Ocean doesn't need receive shadows maybe. Requirement island receives, boat casts. Ocean can not receive shadows. Fine.

Fog in ocean shader. Need set scene.fog = new THREE.Fog(skyHorizonColor or new Color). If custom shader doesn't use fog, implement fog based on distance from camera to vWorldPos. Use fogColor uniform, fogNear, fogFar. But scene.fog is used by other materials; ocean custom uses uniforms. Need align. Use FogExp2 maybe easier. scene.fog = new THREE.FogExp2(0x9ec8e0, 0.004) maybe. But requirement "scene.fog that blends far ocean into horizon". Use scene.fog = new THREE.Fog(horizonColor, 60, 240) or FogExp2. Shader fog: compute fogFactor = 1 - exp(-density^2 * dist^2) for FogExp2. But easier use Fog (linear). We can pass fogNear, fogFar, fogColor and use smoothstep. Use scene.fog = new THREE.Fog(horizonColor, 80, 260). But ocean extends 200 from center; camera at 35, distance far maybe 250, blends. Good. Other materials (boat/island) automatically fog if material.fog true. Sky material? Sky does not fog? Fine.

Sky addon may be tone mapped, uses shader. Need renderer.outputColorSpace = THREE.SRGBColorSpace; toneMapping = ACESFilmicToneMapping; exposure 0.55? Sky often requires exposure 0.5. But with ACES, sky can be bright. Use 0.65 maybe.

Need sun position visible. Sky sunPosition uniform. Use computeSunDirection from elevation/azimuth. Suppose elevation 12 degrees, azimuth 135? Camera from (35,12,35) looking origin; sun maybe behind island? Need sun visible in frame? With camera looking from NE-ish? Camera at (35,12,35), looking at origin: direction from camera to origin is (-35,-10,-35), i.e., viewer is southeast? Sun direction should be opposite-ish to be visible? Camera looks toward negative x,z. If sun at positive x,z (behind camera) not visible. Put sun in direction (-0.5, 0.35, -0.6)? That would be toward the camera's view direction, so visible above island? Camera direction is (-0.7,-0.2,-0.7). Sun at (-1,0.5,-1) would be in front, visible. But light from that direction means sun is in front of camera; good, backlight? The boat and island might be silhouetted. Better sun high from side: position (0.7, 0.5, -0.4) maybe visible? Camera looks toward negative x,z. A sun with x positive? In screen maybe to right. Let's compute. Camera at (35,12,35), look at (0,2,0). Forward = (-35,-10,-35) normalized (-0.69,-0.2,-0.69). Right vector = forward × up? Use camera right ~ (0.707,0,-0.707)? Actually view right = normalize(cross(forward, up)) = (0.707,0,-0.707)? Screen right positive x negative z. Sun direction if at (-0.6, 0.35, 0.6) dot forward = 0.414 - 0.07 -0.414 = -0.07? Slightly behind? Hmm. For visible sun, sun direction must have positive dot with forward? Wait camera looks along forward. Objects in front have vector from camera to object roughly forward. Sun at infinity direction from camera is sunPos (from origin). If sunDir dot forward > 0, sun is in front of camera. forward = (-0.69,-0.2,-0.69). So sunDir with negative x and z and positive y: (-0.5,0.4,-0.5) dot = 0.345 -0.08 +0.345=0.61, visible. Good. Set sun direction (-0.45, 0.35, -0.55) normalized, elevation asin(0.35)=20deg. That gives light from front-left, nice backlight on water. Boat may be lit from front. Fine.
But island shadows toward camera. Good.

Set Sky uniforms sunPosition to sunDir * something. Sky sun position vector often with y elevation via spherical: use `sunPosition.setFromSphericalCoords(1, phi, theta)`? Simpler use normalized vector multiplied by 100? Sky shader expects sunPosition uniform vec3 with direction? In Sky example: `sun.setFromSphericalCoords(1, phi, theta)` where phi = degToRad(90 - elevation), theta = degToRad(azimuth). They set uniform sunPosition to sun (unit vector). Good. Use sunDir directly (unit). 
Need directional light position = sunDir * 100 or 60. DirectionalLight target default at origin. Since scene.add(sun.target)? Actually directional light target default Object3D at origin, but must add target to scene if changed; if default at origin no need? It's not in scene but matrixWorld updated? DirectionalLight.target default at (0,0,0). It should work. But to be safe scene.add(sun.target). Set sun.position.copy(sunDir).multiplyScalar(80). Shadow camera covers island+boat: OrthographicCamera left/right ±45, top/bottom ±45, near 1, far 200. Sun at 80; shadows. Need shadow map 2048. Bias -0.0005, normalBias maybe 0.05. Add sun.castShadow=true, shadow.mapSize.set(2048,2048). camera bounds maybe -40..40. Since light direction from (-.45,.35,-.55) and target origin, shadow camera orientation maybe; range ±50. Good.

Sky mesh: add. Need scene.fog might fog the sky? Sky material has fog? likely false. Sky shader maybe has fog? no.

Sun visible: Sky addon creates sun disk. Should be visible in frame if sunDir in front. Camera at (35,12,35) looking at origin; sun direction (-0.45,0.35,-0.55), yes likely upper left. Good.

Island: procedural mesh centered origin. Need 30-50 across, peak 5-15. Need terrain mesh with vertex colors sand/grass/rock. Use BufferGeometry grid radial? Could use PlaneGeometry(44,44, 128,128) rotated? For island sloping into sea, create grid heightfield with radial height function: island radius ~20? 30-50 across means diameter 40. Peak ~8. Need shoreline. Use heightAtIsland(x,z): base radial falloff. Shape: h = peak * (1 - smoothstep?) perhaps. Need irregular coastline via noise. Use radial distance with sinus perturbations. Height = max(0, base). Then vertex y. For x,z within plane 44x44. Height above water. At edges, maybe below sea? Need island slopes into sea. Could use height = peak * exp(-(r/radius)^2) - 0.8 maybe; so near edge below water, center 8. But if mesh goes below water, ocean will overlap. It's okay. Need "peak 5 to 15". Set center h=8.5. Use radius 18; height = 9 * exp(-r^2/ (2*12^2)) - 0.7 maybe. At r=20 h=9*exp(-400/288)=9*0.249=2.24-0.7=1.54 above. At r=25 h=9*exp(-625/288)=9*0.114=1.02-0.7=0.32. At edges 22 half-size maybe >30? Plane 48x48, corners beyond radius. Need island 30-50 across. Use plane 48x48, radial island shape with radius ~18 plus noise. Add irregularity: r = sqrt(x^2+z^2) plus noise? For height, use `d = length(pos.xz) + noise`; height = peak * smooth falloff. Use domain warp: angle = atan2; radius scaled by 1 + 0.12 sin(3θ)+0.07 sin(5θ+1). Then shore at r ~ 20. Maybe plane 52. Need slopes into sea. Use height = max? For water around, negative height okay; visible under water? Ocean opaque, so below water hidden. But island mesh should be above water at shore. Use height = 10 * exp(-(r/15)^2) - 1.2. At center 8.8. At r=15: 10*0.368-1.2=2.48. At r=20: 10*0.169-1.2=0.49. At r=25: 10*0.062-1.2=-0.58. So island width ~50 at waterline. Good. Add noise to height ±0.5 using sin combos and maybe ridged. Need grass/rock color by height/slope. Vertex colors: sand below 1.2, grass 1.2-6, rock >6 or slopes. Add variation. Use MeshStandardMaterial({vertexColors:true, roughness:0.9, metalness:0}). receiveShadow true. Maybe flatShading false. Compute vertex normals. Receive shadows. Need group or mesh. Expose as island mesh. Add maybe rocks? Not required.

Need ensure island geometry mesh y=0 at water? We position mesh at origin, height values absolute relative to water. Ocean surface at y=0 plus waves. Island static. Vertex height positive.

Need more realism: place palms. At least 5 palm trees. Use curved trunk and crown of leaves. All leaves as ONE InstancedMesh with >=30 instances. Need sway by updating instance matrices every frame; instanceMatrix.needsUpdate. Expose __leaves. Need leaves all palms one InstancedMesh. Could create leaf geometry e.g. a tapered plane (BufferGeometry) and use InstancedMesh with 5 palms * 8 leaves = 40 instances. Need each leaf oriented and scaled. But orientation per leaf needs update in wind. We can precompute base positions/rotations/scales for each instance, then each frame apply sway offset/rotation to matrices. Need all leaves of all palms in one InstancedMesh. Trunks separate group. Need palms on island positions, height from height function. Each palm trunk curved: use TubeGeometry along CatmullRomCurve3 with slight lean, MeshStandardMaterial brown. Could create 5 trunks as separate meshes in island group or palm group. Crown leaves: InstancedMesh of leaf geometry, material green double-sided. Need maybe coconut? optional. Need place leaves at top of trunks. We need know trunk top positions. For each palm, create a curve with control points from base up with slight bend, e.g., base (x,y,z), mid (x+lean*0.5,y+3,z+lean2), top (x+lean*1.2, y+5.5, z+...). Use trunk tube geometry radius ~0.18. Leaves around top at different angles. Each leaf geometry oriented along +Z? Need design. A palm leaf could be a long tapered blade from origin along +X? Make BufferGeometry in local coords: shape length L along +Z? Hmm. But instanced matrix includes rotation and scale. We can define a leaf geometry in local coordinates where blade extends along +Z and curves downward. If instance transforms origin at crown center, rotate around Y for azimuth, tilt. Easier: create leaf geometry along +X with length 1? Use custom geometry with vertices: a strip with width tapering from 0.12 at base to 0 at tip, length 2.5, curve down via y = -0.35*s^2 maybe. Then instance scale ~1.5. Orientation: leaf base at crown, extends outward radially. Need rotation around Y by angle; tilt downward maybe rotation X or Z. We can create geometry extending along +X and with downward y curve already. Then set matrix rotation around Y to angle, maybe around Z for droop? Actually geometry has y = -0.2*x^2; when rotated around Y, y remains. Good. Scale per leaf. Nice.

But sway: update instance matrices every frame. Need compose base position + sway offset. We can compute matrix = T(basePos + windOffset) * R_y(angle + swayAngle) * R_z(...) * S(scale). Need ensure leaf geometry local base at origin. Use Matrix4 compose(position, quaternion, scale). Quaternion from Euler. Need precompute per-leaf base data. For each palm, crown height ~ trunk top. For i leaf 0..7 angle = 2π*i/8 + offset; scale length maybe 1.2-1.5. Base position at top of trunk + slight. The leaf geometry local length maybe 4? Let's design geometry length 3 units, width 0.35. Scale maybe 1.3 => 3.9. Palm crown radius ~3.5, good. If plane geometry custom length 3.2. Let's build leaf geometry with positions along t from 0 to 1: segments 8. For each segment: center point (x=0? Actually along +X), y = -0.5*t^2, z=0. Width = 0.35*(1-t)*sin(pi t?) maybe taper to pointed. Two vertices top/bottom in z? A leaf is flat in X-Z plane? Need oriented horizontally? Palm leaves fan out, blades roughly planar. For geometry along +X, width along Z, droop in Y. That works: at t, center (x = t*L, y = -0.7*t^2, z=0); width w = 0.25 * sin(pi*t) +? At base 0 and tip 0, widest mid. Maybe width = 0.18 + 0.25*sin(pi*t) ? Not pointed at base. We can set width = 0.3 * sin(pi*t) maybe at base 0, mid 0.3. For 3.2 length. Add slight serration? Could make more leaf-like with two triangles per segment. Need normals. Use MeshStandardMaterial side DoubleSide. Vertex normals computed. But InstancedMesh with BufferGeometry and material. For all leaves. Sway update matrices.

Need count at least 30. Use 6 palms * 9 leaves = 54. Great. Palms >=5. Add 6 palms. Need trunks maybe one Group. Trunk geometry per palm using TubeGeometry. Palm base positions around island. Need compute island height function same as mesh? We need place palms on terrain. Use JS function `islandHeight(x,z)` (same as geometry creation maybe). Ensure above water. Find positions. Choose around center at radius ~8-14. Need top h. Could use predetermined positions and compute. Must ensure not underwater. Use positions:
(6,?,4), (-7,?,5), (2,?,-8), (-4,?,-6), (10,?, -3), (-10,?,-1). All inside radius. Could add randomness deterministic. Compute ground = islandHeight(x,z). Trunk base at y=ground. Use curve up. Need not place on slope too steep; but okay. Use islandHeight.
Maybe island centered origin and boat at (12,14), so island can cover center. Boat in water outside island? Island radius ~25 at waterline; boat at (12,14) distance 18.4, inside! Need boat "next to island" in water. Uh, island 30-50 across means radius ~20. Boat at (12,14) dist ~18.4 near shore but height there may be above water. Boat floats on water; island mesh may occupy that. Need choose island radius smaller or boat outside. They require boat at about (12,0,14) within 25 origin. Island 30-50 across centered origin. If radius ~18, boat at dist 18.4 at shore. Could be near shore. Need boat in water, not on island. If island height at boat position > water, conflict. We can design island radius (waterline) ~14, so total across ~28 not 30? Requirement 30-50 across. Hmm across 30-50 includes underwater slope maybe. Need boat at (12,14) is dist 18.4; island waterline at maybe 15-17. Could be just outside. Need ensure. Let's compute island height at (12,14) with formula. We can adjust. Use island shape radius waterline ~14.5 but plane 48, "about 30 to 50 across" perhaps overall terrain plane 48 across (though underwater edges). The visible island above water ~30 across. We can make waterline diameter ~30, radius 15. Boat dist 18.4 outside. Good. But "island centered on origin: about 30 to 50 units across" likely visible land across; 30 across => radius 15. Perfect. Need height at boat pos below water. Use height function with peak 8.5, waterline at r ~15. Let's design:
height(x,z) = 9 * exp(-(r/10)^2) - 0.9 + noise? At r=0: 8.1. At r=10: 9*0.368 -0.9 = 2.41. At r=15: 9*0.105 -0.9 = 0.045. At r=18: 9*0.0392 -0.9 = -0.55. So waterline ~15.2, diameter 30. At boat pos r=18.4 height -0.57 (below water) good, but island plane extends to 24 and underwater. Fine. Peak ~8.1. Add irregularity maybe +/-0.5. Could set peak 10? 10*exp(-r^2/100)-1.0 => center 9, waterline at r~15.2. Good. Peak 9. Use `10 * exp(-(r/10)^2) - 1.0 + bumps`. Waterline r where 10 exp(-r²/100)=1 => exp=0.1, r²/100=2.302, r=15.17. Good. Visible across ~30. Requirement 30-50; 30 okay. Plane 50x50 to slope into sea. Good. At boat (18.4) height = 10*exp(-3.39)-1 = 0.337-1=-0.663 below. Good. Ocean covers it. Boat floats above. It may look near island shore. Fine.

Need add beach maybe ring. Vertex colors based on height and slope. Sand for height between -0.5 and 1.4. But below water hidden. Grass above 1.4. Rock at high or steep. For y<0.2 maybe sand; 0.2-3 sand/grass blend; >3 grass; >6 rock. Use color mixing. Compute slope from neighbors? Simpler use height and noise. For vertex colors, each vertex based on h and local radius? Use `if h < 1.2 sand, if >5 rock, else grass` with variation. Could blend. Need color from THREE.Color. Use Color lerp. Use deterministic noise. Maybe apply slope: if steep, rock. Hard to compute at each vertex from height field derivative. Could calculate using finite differences. For each vertex, sample height at x+eps, z etc. slope = length gradient. If slope > threshold -> rock. Use function localHeight. For geometry generation, compute. But mesh is PlaneGeometry with positions. Easier custom function loops. Use PlaneGeometry, rotateX, then for each vertex compute x,z. For each vertex, h = islandHeight(x,z), set pos.y=h. Compute slope using islandHeight at x±0.5 etc. Color. Set color attribute. Then computeVertexNormals. Good.
Need islandHeight includes noise? Use deterministic smooth noise. Need same function accessible for palm placement. Define `islandHeight(x,z)` using a couple of sin terms and radial. But boat height uses ocean, not island. Fine.

Need shore slope into sea: plane includes underwater y negative. Ocean opaque hides. For island mesh receive shadows; cast shadow maybe true. It might cast shadows on water? Ocean ShaderMaterial won't receive shadows. But can cast? not needed. Set island.castShadow = true? It casts onto itself and palms maybe. Receives shadows. Fine.

Palm trunks should cast and receive shadows. Leaves cast? InstancedMesh castShadow true, receiveShadow true. Good.

Lighting: Directional sun, hemisphere. Maybe ambient. Use HemisphereLight sky color, ground color intensity 0.5. Also maybe fill directional? Not required. Add ambient? Let's add hemisphere with intensity 0.6, plus maybe ambient 0.1.

Shadows: renderer.shadowMap.enabled = true; type PCFSoftShadowMap. Shadow camera cover island and boat. Boat at 12,14; island radius 20; bounds left/right -40..40? Shadow camera uses orthographic; if light from (-.45,.35,-.55), target origin, camera position direction. coverage around target ±35 enough. Set left=-40,right=40,top=40,bottom=-40, near=1, far=200. Sun at distance 80. Need far 200. Good. mapSize 2048.

Boat details:
Group. Hull: Maybe use custom BufferGeometry shaped hull for better look. Need "built from primitives" but okay. Could use SphereGeometry scaled to hull. Use `new THREE.SphereGeometry(1, 32, 16)` scaled (2.0,0.55,0.75)? This yields an ellipsoid, boat length along X or Z? Boat length 4 units. Use hull scaled (1.9,0.55,0.8)? If length along X, mast etc. But forward local +Z? Need align. Let's make boat length along local Z: hull = SphereGeometry scaled (0.9, 0.55, 2.0). But ellipsoid no pointed bow. Could use Lathe? A boat hull is not a primitive. Maybe create a custom hull using BufferGeometry with cross sections. That looks good and still procedural. But requirement only at least 3 meshes, not strictly primitives? It says built from primitives (hull, deck or cabin, mast and sail; at least 3 meshes). Hull can be custom. But to be safe, use a few primitives: hull from scaled sphere or box, deck box, cabin box, mast cylinder, sail triangles. Use hull as scaled sphere maybe looks okay with a deck. Add a bowsprit? Maybe.
Alternative hull geometry: create a "boat hull" from a BoxGeometry with vertices modified? Hmm. Use `CapsuleGeometry`? Three has CapsuleGeometry. Use a scaled CapsuleGeometry(0.5, 3, 8, 16) rotated? But capsule is rounded cylinder, half submerged. Maybe okay. Use SphereGeometry scaled (0.8,0.5,2.0) gives smooth hull. Add deck: BoxGeometry(1.35,0.12,3.2) at y=0.45. Cabin: BoxGeometry(0.9,0.45,1.1) at y=0.72,z=-0.2 with light material. Mast: CylinderGeometry(0.04,0.06,3.2) at y=2.0,z=0.3. Sail: triangle BufferGeometry for main sail, white slightly off-white, DoubleSide, at mast. Add boom maybe cylinder. Add two sails? Use a triangular sail with vertices. Need casting shadows. Add a small flag? optional. Materials: hull dark blue/red, deck wood, cabin cream, mast brown, sail white. Add a name stripe? Maybe.

Need boat group position and rotation. Since hull scaled ellipsoid along z, boat local forward +Z. Good.

Need sails maybe plane with ShaderMaterial? Simple MeshStandardMaterial DoubleSide. Triangle geometry: vertices (0,0,0), (0,2.2,0), (0,0,1.4)? Wait sail should be vertical plane along z-y. Mast at z=-0.1? Sail attached to mast at z=0, extends backward along -z maybe. Use plane triangle with x=0 plane, y from 0 to 2.2, z from 0 to -1.4. But geometry has zero thickness; DoubleSide. Position at mast base. Could add curved sail using BufferGeometry with segments for nicer. Use a PlaneGeometry with shape? A triangular sail shape from a custom BufferGeometry with vertices. Fine. Maybe use a simple triangle (3 verts) plus two-sided, flat. Good enough.
Need mast and sail cast shadows. Group traverse set castShadow. `group.traverse((o)=>{ if ((o as THREE.Mesh).isMesh) { o.castShadow=true; o.receiveShadow=true; } })`.
Need boat within 25: base (12,14) + drift ~2 gives max ~18. Good.

Need __ocean object: `{ heightAt, time }`, where `time()` returns current waveTime. Need attach after creation. Since shader uniform time value is updated each frame. heightAt uses `waveTime` variable in closure. `time: () => waveTime`. Important: heightAt(x,z,t) must match shader at wave time t. Shader uses uniform time set to waveTime. Use same wave params. Need maybe shader uses `uTime`. Good.

Ocean mesh large 400x400 centered. PlaneGeometry(400,400,256,256) -> 257x257 vertices, within 256 segments. Good. 256*256*2 triangles ~131k. Fine.
Ocean position y=0. Mesh.receiveShadow? no. Ocean might be transparent? no. Need not cast. It should occlude island underwater. Set renderOrder? no.

Shader: Need ensure waves visible. Need include fog. Let's write vertex/fragment carefully.

Vertex shader:
```
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormalW;
varying float vHeight;
varying float vCrest;

const int NUM_WAVES = 4;

float waveHeight(vec2 p) {
  float h = 0.0;
  h += 0.45 * sin(dot(normalize(vec2(0.8,0.6)), p) * 6.2831853/30.0 + uTime*1.0 + 0.0);
...
}
```
Need GLSL vec2 normalize constants each call. Fine. JS uses normalized direction. Be careful: JS `dir = normalize` and k = 2π/λ. phase = k * dot(dir, xz) + omega*t + offset. Same.

Compute derivative:
```
vec2 grad;
float c1 = cos(...);
grad += 0.45 * c1 * k1 * dir1;
...
normal = normalize(vec3(-grad.x, 1.0, -grad.y));
```
But for plane horizontal, derivative dh/dx, dh/dz. Normal = (-dhdx, 1, -dhdz) normalized. Good.

World position: `vec3 transformed = vec3(position.x, h, position.z);` Since mesh at origin. But to be robust use `(modelMatrix * vec4(position,1)).xyz`? If mesh at origin no matter. Could apply modelMatrix. But height function uses position.x/z, which are local. If mesh no rotation and at origin, same as world. Let's keep mesh at origin. 
```
vec4 worldPos = modelMatrix * vec4(position.x, h, position.z, 1.0);
vWorldPosition = worldPos.xyz;
vNormalW = normalize(mat3(modelMatrix) * normal);
```
If modelMatrix has scale? no.
Need `modelMatrix` built-in available. Yes.
vHeight = h.

Fragment:
```
uniform vec3 uSunDir;
uniform vec3 uSkyTop;
uniform vec3 uSkyHorizon;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSunColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear, uFogFar;
varying ...
```
Compute normal = normalize(vNormalW). For water shading, maybe use normal with small detail:
```
vec2 p = vWorldPosition.xz;
float d1 = sin(p.x*3.0 + p.y*1.7 + uTime*2.0) * ...;
vec3 detailNormal = normalize(vec3(-cos... * 0.04, 1.0, ...));
normal = normalize(normal + detailNormal * 0.2?) 
```
Could perturb. But heightAt must match picture; extra shading normal detail okay, displacement unchanged. Fine. Need no extra displacement.

View direction = normalize(cameraPosition - vWorldPosition). In ShaderMaterial `cameraPosition` available. Need ensure uniform in fragment. I think yes. To be safe, add explicit uniform `uCameraPos` updated? That would be safer. Since custom ShaderMaterial automatically includes cameraPosition? It does? Let me verify: In Three.js, `ShaderMaterial` built-in uniforms: `cameraPosition` is automatically provided? Looking at WebGLProgram prefix: For ShaderMaterial, prefixVertex includes `uniform mat4 modelMatrix; uniform mat4 modelViewMatrix; uniform mat4 projectionMatrix; uniform mat4 viewMatrix; uniform mat3 normalMatrix; uniform vec3 cameraPosition;`? I think yes for ShaderMaterial (or RawShaderMaterial absent). The built-ins are included in all shader materials except Raw. Yes, `cameraPosition` is available. Good.
But if we want strict compile no issue. GLSL runtime.

Fresnel:
```
float fresnel = pow(1.0 - max(dot(normal, viewDir),0.0), 4.0);
```
Sky reflection approximated:
```
vec3 reflectDir = reflect(-viewDir, normal);
float skyMix = clamp(reflectDir.y*2.0 + 0.2, 0.0,1.0);
vec3 skyCol = mix(uSkyHorizon, uSkyTop, skyMix);
```
Need horizon color maybe. Add sun glow reflection? Specular:
```
vec3 halfDir = normalize(uSunDir + viewDir);
float spec = pow(max(dot(normal, halfDir),0.0), 180.0) * 3.0;
```
Also broad specular.
Base color: deep to shallow determined by height and distance to shore? Use height normalized? `float shallow = smoothstep(-0.5, 1.2, vHeight)`? Actually water height only ±1, not island depth. Use color variation based on wave height and foam. Deep color mix with shallow for crests maybe. For shore shallow, need distance from island center: `float shore = smoothstep(26.0, 15.0, length(vWorldPosition.xz));` Wait island radius ~15; water at distance near 15 shallow. Ocean vertices near island at distance 15-25 could be shallow color. Use `float shallowFactor = 1.0 - smoothstep(16.0, 28.0, length(vWorldPosition.xz));` At center it's 0? but island occludes. At distance 18 slightly shallow. Good. Mix deep/shallow based on shallowFactor and crest.
Actually shallow water near island: factor = smoothstep(30, 14, dist) maybe. Use 1 - smoothstep(18,30,dist). For dist <18 factor 1. But boat at 18 maybe. Could look teal near island. Fine.
Foam near shore: if dist between 14 and 24 and near water surface? Use `shoreFoam = smoothstep(24.0, 14.0, dist) * ...` Need visible ring. Use `foam = smoothstep(0.6,0.9, vHeight?)` plus shore. But island shore at r~15, water height waves plus. We can add `shoreBand = smoothstep(3.0, 0.0, abs(dist - 15.0))`? Hmm. A ring around island at r=15-18. Use `float shoreDist = length(vWorldPosition.xz); float shoreFoam = smoothstep(20.0, 16.0, shoreDist) * (1.0 - smoothstep(15.0, 13.5, shoreDist));` That's band between 13.5 and 20? But island occludes below 15. Could be visible. Use noise to break. 
Foam near crests: `float crestFoam = smoothstep(0.55, 1.0, vHeight)` (height max ~1.05). Should show on crests. Add procedural foam pattern `sin(p.x*2.4 + p.z*1.7 + uTime*1.5)` etc. Use combine. 
Final:
```
vec3 water = mix(uDeepColor, uShallowColor, shallowFactor*0.65 + crest*0.2);
water = mix(water, skyCol, fresnel*0.65);
water += uSunColor * spec;
float foamMask = clamp(crestFoam*0.7 + shoreFoam*0.5,0,1) * foamPattern;
water = mix(water, uFoamColor, foamMask*0.65);
```
Need add ambient horizon. Fog:
```
float dist = distance(cameraPosition, vWorldPosition);
float fogFactor = smoothstep(uFogNear, uFogFar, dist);
gl_FragColor = vec4(mix(water, uFogColor, fogFactor), 1.0);
```
But output color space? ShaderMaterial output should be linear? Three with WebGLRenderer outputColorSpace SRGB will convert? For ShaderMaterial, the renderer's output encoding chunk? In modern three, ShaderMaterial doesn't automatically include colorspace_fragment unless you add it? Actually renderer may not convert unless shader includes `#include <colorspace_fragment>`. In r152+, ShaderMaterial? There is automatic? Hmm. For custom ShaderMaterial, you typically need `#include <tonemapping_fragment>` and `#include <colorspace_fragment>` at end to apply tone mapping and output color space. But if you include, need compatible variable `gl_FragColor`. Yes. Since renderer toneMapping ACES and outputColorSpace sRGB, built-in materials do. For custom, we should include:
```
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
At end after gl_FragColor. Then shader gets tone mapping and color space conversion. But these chunks require uniforms like toneMappingExposure? They are injected if material.toneMapped? ShaderMaterial toneMapped default true. WebGLProgram includes toneMapping functions if `parameters.toneMapping !== NoToneMapping`? In shader prefix, yes. The chunk `tonemapping_fragment` uses `toneMapping` define. Should work. But if we include `colorspace_fragment`, it uses `linearToOutputTexel` function defined if outputColorSpace? Should be included. For ShaderMaterial, yes. Many examples include. Good. But for fog uniforms, we're custom. Could also include `fog_fragment` if using fog:true and uniforms? But custom fog better.

Need ensure shader doesn't conflict with `cameraPosition`. Good.

Need renderer setup:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference:'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.75;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0'; document.body.style.overflow='hidden';
document.body.appendChild(renderer.domElement);
```
Need canvas full screen; set style display block. Fine.

Scene: `const scene = new THREE.Scene(); scene.fog = new THREE.Fog(fogColor, 80, 260);` But sky fog? no. The fog color should match horizon (skyHorizon) but sky may be brighter. Use `new THREE.Color(0x9fc7d9)` maybe. Sky addon horizon actual? Could set fog color to `0xbfe3f2`. Need blend. With ACES, fog color will tonemap differently. Use `fogColor = new THREE.Color(0x9ec9df)`. Fine.

Sky: 
```
const sky = new Sky();
sky.scale.setScalar(450000);
scene.add(sky);
const skyUniforms = sky.material.uniforms;
skyUniforms['turbidity'].value = 8;
skyUniforms['rayleigh'].value = 1.5;
skyUniforms['mieCoefficient'].value = 0.005;
skyUniforms['mieDirectionalG'].value = 0.75;
skyUniforms['sunPosition'].value.copy(sunDir);
```
Sky material is ShaderMaterial with uniforms. TS types: `sky.material` type? Sky class extends Mesh<BufferGeometry, ShaderMaterial>? In types, `const sky = new Sky();` type Sky<...>? `sky.material.uniforms` typed? Could be `ShaderMaterial`. Need strict compile. Accessing `sky.material.uniforms['turbidity']` might be `IUniform`. Should compile. But `sky.material` may be `Material | Material[]`? Sky extends Mesh<BufferGeometry, ShaderMaterial> maybe. Let's check @types/three Sky. It likely:
```
export class Sky extends Mesh<BufferGeometry, ShaderMaterial> {
  readonly isSky: true;
  constructor();
}
```
material.uniforms typed. Good.

Sun direction: create vector normalized. Need define using spherical:
```
const sunDirection = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - 24), THREE.MathUtils.degToRad(135));
```
Wait setFromSphericalCoords(radius, phi, theta): phi from +Y pole, theta around Y from +Z? For elevation = 24°, phi = 90-24=66°. azimuth theta. If theta 135°, x = r sinφ sinθ, z = r sinφ cosθ. x positive, z negative. That may be visible? Camera forward negative x negative z; z negative is good, x positive maybe screen right. Let's compute direction: sinφ=0.913, sinθ=0.707, x=0.646; z=cos135=-0.707*0.913=-0.646; y=cosφ=0.407. dot forward (-0.69,-0.2,-0.69): -0.446 -0.081 +0.446 = -0.081, behind slightly! Not visible. Need azimuth giving x negative? theta = 225° -> x=-0.646, z=-0.646, y=0.407. Dot = 0.446 -0.081 +0.446=0.811, visible. So azimuth 225° (from +Z toward +X? Actually theta 225). Good. Sun direction (-0.646, 0.407, -0.646). Nice, in front-left. Use elevation 22°, phi=68°, azimuth 225°. This matches. We'll set `sunDirection.setFromSphericalCoords(1, THREE.MathUtils.degToRad(68), THREE.MathUtils.degToRad(225))`. That yields y ~0.374, x,z ~-0.643. Good. This sun in front-left of camera view, maybe visible upper-left. Great.

Sky values: turbidity 6, rayleigh 1.2, mie 0.005, directional G 0.8. Exposure 0.7. Need sky color maybe blue. Good.

DirectionalLight:
```
const sun = new THREE.DirectionalLight(0xffe6b8, 4.0);
sun.position.copy(sunDirection).multiplyScalar(80);
sun.target.position.set(0,0,0);
scene.add(sun); scene.add(sun.target);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left = -45 ...
sun.shadow.camera.near=1; far=200;
sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.05;
```
Intensity with ACES and physically correct lights? Three r155 changed light intensity units. For directional, 3-4 is okay. Use 3.5. Hemisphere intensity 0.6. Ambient 0.15.

Need maybe add fill light opposite? no.

Ocean uniforms:
```
const oceanUniforms = {
 uTime: { value: 0 },
 uSunDir: { value: sunDirection.clone() },
 uSkyTop: { value: new THREE.Color(0x5ba9e0) },
 uSkyHorizon: { value: new THREE.Color(0xcbe8f4) },
 uDeepColor: { value: new THREE.Color(0x063b6b) },
 uShallowColor: { value: new THREE.Color(0x2fbfb4) },
 uFoamColor: { value: new THREE.Color(0xf3fbff) },
 uSunColor: { value: new THREE.Color(0xffe6b0) },
 uFogColor: { value: fogColor },
 uFogNear: { value: 80 },
 uFogFar: { value: 260 },
};
```
Need define uniforms typed. ShaderMaterial accepts { [uniform: string]: THREE.IUniform }. In TypeScript, object literal is fine.

Ocean mesh: 
```
const oceanGeometry = new THREE.PlaneGeometry(400,400,256,256);
oceanGeometry.rotateX(-Math.PI/2);
const oceanMaterial = new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader, fragmentShader, side: THREE.FrontSide });
const ocean = new THREE.Mesh(oceanGeometry, oceanMaterial);
ocean.frustumCulled = false; // maybe large but okay
scene.add(ocean);
```
Need cast/receive no.

Ocean material `fog: false`? Since custom fog. Set fog false. Good. But shader uses uFog. Fine.

Need expose __scene, __camera, __renderer. Set after creation. Also __ready after first frame.

Animation loop:
```
const clock = new THREE.Clock();
let waveTime = 0;
let firstFrame = true;
renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 0.05);
  waveTime += delta;
  oceanUniforms.uTime.value = waveTime;
  // boat update
  ...
  // leaves update
  ...
  renderer.render(scene, camera);
  if (firstFrame) { (window as any).__ready = true; firstFrame = false; }
});
```
Need first frame set after render. Good.

But renderer.setAnimationLoop callback receives `time`? Could use clock. Fine.

Boat update:
```
const boatYaw = 0.6 maybe direction. const driftT = waveTime;
const boatX = 12 + Math.sin(waveTime*0.045)*1.5;
const boatZ = 14 + Math.cos(waveTime*0.037)*1.5;
const h = heightAt(boatX, boatZ, waveTime);
boat.position.set(boatX, h + 0.18, boatZ);
const forward = new THREE.Vector3(Math.sin(boat.rotation.y), 0, Math.cos(boat.rotation.y));
```
Need compute pitch/roll from world water heights. Need yaw set first. Let's set boat.rotation.order='YXZ'; boat.rotation.y = 0.55 + Math.sin(waveTime*0.01)*0.05? But pitch/roll computed with forward/right. Use yaw. For slope sampling in world:
```
const fwd = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw));
const right = new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw));
const hF = heightAt(boatX + fwd.x*2.0, boatZ + fwd.z*2.0, waveTime);
const hB = heightAt(boatX - fwd.x*2.0, boatZ - fwd.z*2.0, waveTime);
const hR = heightAt(boatX + right.x*1.2, boatZ + right.z*1.2, waveTime);
const hL = heightAt(boatX - right.x*1.2, boatZ - right.z*1.2, waveTime);
const pitch = -Math.atan2(hF - hB, 4.0);
const roll = Math.atan2(hR - hL, 2.4);
boat.rotation.set(pitch, yaw, roll, 'YXZ');
```
Wait if boat rotation set with order YXZ, arguments order x,y,z. Use `boat.rotation.set(pitch, yaw, roll, 'YXZ')`. Need not override order. Fine.
Need smooth? Values directly follow waves. Could add damping to avoid jitter; but requirement every frame follows. Use simple lerp maybe. But then y should equal heightAt + offset exactly? Requirement says y = heightAt + constant offset. If lerp, not exact. Use exact. Pitch/roll can lerp? They say follow wave slope. Use exact. Fine.
But yaw maybe drift slowly, within. Use `yaw = 0.55 + Math.sin(waveTime*0.03)*0.08`. Fine.
Need ensure boat within 25: base 12,14; drift 1.5, max dist sqrt(13.5^2+15.5^2)=20.5. Good.

Need boat group initialized at origin? Create group, add meshes, scene.add. The mesh geometry coordinates local. Initial position set. Good.

Boat hull scale: `const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hullMat); hull.scale.set(0.85, 0.55, 1.95); hull.position.y = 0.15;` Hull bottom -0.4 if center 0.15 -> -0.4, deck at y=0.5. Boat group origin at water h+0.18; hull bottom at h-0.22, submerged. Good. Deck: BoxGeometry(1.2,0.12,3.0) at y=0.48. Cabin: BoxGeometry(0.8,0.45,1.0) at y=0.78,z=-0.35. Mast: CylinderGeometry(0.045,0.06,3.0) at y=1.95,z=0.35. Sail: triangle at z=0.35? Let's create sail as custom:
```
const sailGeo = new THREE.BufferGeometry();
const verts = new Float32Array([
  0,0,0,
  0,2.2,0.0,
  0,0.4,-1.6,
  0,2.2,0.0,
  0,0,0,
  0,0.4,-1.6? 
]);
```
Hmm, sail should be a triangle with bottom along boom. Coordinates in x=0 plane. Mast at x=0,z=0.35 local? Actually attach to group; create sail mesh with position offset? Use vertices relative to mast: (0,0,0) at boom near mast, (0,2.1,0) top of mast, (0,0.25,-1.7) back end of boom. But mast top at world local (0,3.4,0.35) if mast center y=1.95 height 3 (base 0.45, top3.45). Sail from y=1.2? Let's make sail below mast top. Could position sail at (0,0.5,0.35) and vertices:
A=(0,0.25,0)
B=(0,3.0,0)
C=(0,0.3,-1.8)
Then top at y=3.5? Wait if position y=0.5, max y=3.5, mast top at 3.45. Fine. bottom at 0.8. Good. Set position (0,0.55,0.35). But the mast is at z=0.35; sail plane extends negative z. Good.
Need sail material DoubleSide, white, roughness 0.7, maybe slight emissive? Fine.
Boom: cylinder from mast to sail back? Add `Mesh(new CylinderGeometry(0.03,0.03,1.8))` rotated along z? Cylinder default along Y; need along Z. Position at (0,1.3,-0.4)? Could add. Not necessary but looks good. Use box? Maybe skip or add. 
Add a small flag at mast top: plane triangle red. Optional.
Add cabin roof? fine.
Add lifeline? not.

Need cast shadows: traverse.

Boat materials use colors. Hull maybe deep red with roughness .4, metalness .1. Deck wood brown. Cabin cream. Mast dark brown.

Palm leaves InstancedMesh:
Create geometry. Need a leaf blade with slight curve and perhaps segments. Let's define:
```
function createLeafGeometry(): THREE.BufferGeometry {
  const length = 3.4;
  const segments = 8;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i=0; i<=segments; i++) {
    const t = i/segments;
    const x = t*length;
    const y = -0.55*t*t;
    const w = 0.28*Math.sin(Math.PI*t) + 0.02;
    // leaf plane spans z? Use z ±w
    positions.push(x, y, -w);
    positions.push(x, y, w);
  }
  for (let i=0;i<segments;i++) {
    const a = i*2; const b=a+1; const c=a+2; const d=a+3;
    indices.push(a,c,b, b,c,d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions,3));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}
```
Need maybe leaf width in z, plane horizontal-ish, droops y. But if flat in x-z plane with width z, from camera above it appears blade. Good. Palm leaves usually fan radially. Rotating around Y; local x radial, z width tangent. Good. The width at base 0.02, mid 0.28. At tip sin(pi)=0 -> 0.02, not pointed. Maybe set w = 0.32 * Math.sin(Math.PI * t) * (1 - 0.5*t)? Tip width 0.02. Fine. Add central vein? no.
Could make more leaf-like with serrated edges by varying width with sin. But okay.
Material: MeshStandardMaterial({ color: 0x2f8f3f, roughness: .7, metalness:0, side: DoubleSide }). Maybe color variation per instance using setColorAt? InstancedMesh supports instanceColor. Use setColorAt per instance to vary green. Need material vertexColors? In Three, setColorAt uses instanceColor automatically. For MeshStandardMaterial, if instanceColor exists, shader uses? Yes, if InstancedMesh has instanceColor attribute, material uses instanceColor if `USE_INSTANCING_COLOR`. It is enabled automatically? It uses `instanceColor` if not null. Good. Use mesh.setColorAt(i, color). Need define. This adds variation. The material color multiplies. Good. But strict type? InstancedMesh.setColorAt exists. Fine.
Need leaves count >=30. Use palms 6 * 9 = 54. Good.
Need precompute leaf data. Define interface:
```
interface LeafInstance {
  base: THREE.Vector3;
  angle: number;
  tilt: number;
  scale: number;
  phase: number;
}
```
But for Matrix4 compose, use quaternion from Euler. Need base positions relative to island group? If leaves mesh is child of island group? The island group at origin, so same. If island is Mesh, cannot add leaves as child? Could create `islandGroup` and island mesh + palms + leaves. Requirement expose island as Mesh or Group as __island. Use a Group with terrain mesh, palm trunks, leaves. Receive shadows. Expose group. Good. The island group at origin. Leaves instanced mesh within group at origin. Use base world coordinates.

Need ensure one InstancedMesh all leaves. Yes.
Update instance matrices with sway:
```
const dummy = new THREE.Object3D();
for each leaf:
 const sway = Math.sin(waveTime*1.7 + leaf.phase) * 0.12 + Math.sin(waveTime*2.3+leaf.phase*1.7)*0.05;
 const angle = leaf.angle + sway*0.25;
 const droop = leaf.tilt + Math.sin(waveTime*1.1+leaf.phase)*0.08;
 dummy.position.copy(leaf.base);
 dummy.position.y += Math.sin(waveTime*1.5+leaf.phase)*0.02;
 dummy.rotation.set(0, angle, droop); // Euler order? Need rotate around Y then Z? We want blade orientation: geometry along +X, y droop. Rotation around Y sets azimuth. Additional tilt around Z raises/lowers radial? If rotate around Z, it tilts the whole blade in vertical plane, but also moves geometry y. Need choose. 
 dummy.scale.setScalar(leaf.scale);
 dummy.updateMatrix();
 leaves.setMatrixAt(i, dummy.matrix);
```
But rotation order default XYZ; rotation.set(0, angle, droop) applies X then Y then Z? Three Euler order XYZ means rotation matrix = Rz * Ry * Rx? Actually maybe. But okay. If we want azimuth then droop around local Z, use Euler order 'YZX'? Let's think. Leaf geometry extends +X; droop built into geometry (y=-...). To get radial direction angle, rotate about Y. To add wind tilt, rotate about local horizontal axis? Use quaternion multiply: `q = qY(angle) * qZ(tilt)`. With Euler order 'YZX' maybe rotation.set(0,angle,tilt,'YZX') yields? Hmm. Simpler use dummy.rotation.set(0, angle, leaf.tilt + sway); but if rotation order XYZ, rotation about Z applies first or last? In Three.Euler, rotations are applied in order x,y,z intrinsic? The matrix is R_x * R_y * R_z? I need not perfect. Could use quaternion composition manually:
```
const q = new THREE.Quaternion();
q.setFromAxisAngle(new THREE.Vector3(0,1,0), angle);
const qTilt = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,0,1), droop);
q.multiply(qTilt);
dummy.quaternion.copy(q);
```
This rotates local around Z then around world Y, so blade tilts. Better. But updating with temporary quaternions each frame could be okay for 54 instances. Use preallocated. Need manage. Could also include base quaternion. We can compute each frame.

But note geometry already droops. Tilt around Z will lift/lower the blade: local +X rotated by angle around Z -> (cos, sin,0). If tilt positive, raises outward direction; negative lowers. Use small tilt offset to sway. Base tilt maybe 0? Geometry droop enough. Could have leaves fan at different vertical angles: some up, some down. Use tilt = (Math.random? deterministic) between -0.15 and 0.25. Because geometry y negative, tilt around Z affects. But orientation around Y plus tilt. Fine.
Scale length: leafGeometry length 3.4. Palm crown height ~5.5. Leaves length 3.4*scale (0.8-1.2) => 2.7-4.1, good. Width 0.28*scale. Fine.
Need 9 leaves per palm. Angles around with slight offsets. The leaf base at crown; some leaves start at trunk top. Good.

Trunks: For each palm, curve from base to top. Use CatmullRomCurve3 with points. Curve height maybe 4.5-6.0. Use tube radius 0.13-0.18. Segments 12 radial, tubular 20. The curve leans. Need top position same as leaf base. Compute top = curve.getPoint(1). Leaf base = top plus small offset maybe. Trunk uses Mesh, cast/receive shadow. Add to islandGroup. 
Palm positions and height. Need ground height. Use islandHeight function. Let's define positions array:
```
const palmSpots = [
 [5.5,4.0], [-7.0,4.5], [1.5,-7.5], [-5.0,-5.0], [9.5,-3.0], [-10.0,-1.0], [3.5,8.5]? 
];
```
Need height above water. Check formula: h=10 exp(-r²/100)-1+noise. At (5.5,4) r=6.8, h=10*exp(-0.462)-1 = 6.3-1=5.3 plus noise. Good. At (-7,4.5) r=8.3 h=10*0.501-1=4.0. At (1.5,-7.5) r=7.65 h=10*0.557-1=4.57. At (-5,-5) r=7.07 h=6.06-1=5.06. At (9.5,-3) r=9.96 h=3.71-1=2.7. At (-10,-1) r=10.05 h=3.64-1=2.64. All good above water. Need at least 5, use 7 palms. More leaves. 7*8=56. Fine.
But avoid too close to boat at (12,14) and island. (9.5,-3) okay.
Need height function noise maybe add deterministic small. Define:
```
function terrainNoise(x,z) {
 return 0.45*Math.sin(x*0.65 + z*0.21) + 0.25*Math.sin(z*0.87 - x*0.37 + 1.7) + 0.15*Math.sin(x*1.7 + z*1.3 + 3.1);
}
```
But if added to height globally, waterline changes. Fine. Need ensure peak 5-15. center h = 10*1 -1 + noise maybe 9+~0.5=9.5. Good.
Height:
```
function islandHeight(x,z): number {
 const rr = Math.sqrt(x*x+z*z);
 const shape = 10 * Math.exp(-(rr*rr)/100) - 1.0;
 const coastal = 0.65 * Math.exp(-Math.pow(rr-14.0,2)/18.0); // ridge? Hmm.
 const noise = 0.35 * Math.sin(x*0.55 + z*0.17) + ...
 return shape + noise * (1.0 - Math.min(rr/22,1))? 
}
```
Need not too noisy at shore. Keep noise scaled by exp? Use `const inland = Math.exp(-rr*rr/225); return shape + noise * inland * 0.6;`
At center 9 + noise 0.4. At edge noise fade. Good.
Maybe add a small ridge: `+ 1.4 * Math.exp(-Math.pow(x+2,2)/40 - Math.pow(z-3,2)/50)`? Not needed. Could make asymmetric. Use domain warping:
```
const ang = Math.atan2(z,x);
const warp = 1.0 + 0.10*Math.sin(ang*3.0+0.7) + 0.06*Math.sin(ang*5.0-1.2);
const rr = Math.sqrt(x*x+z*z) * warp? 
```
Maybe simpler radial plus noise. Island should look natural. Add low-frequency noise to radius: calculate `r = Math.sqrt(x*x+z*z) + 1.2*Math.sin(angle*3+0.5)+0.6*Math.sin(angle*5-1.1)`. Height = 10*exp(-(r*r)/100)-1. This makes irregular shoreline. But slope. Use noise for terrain. Good.
```
const angle = Math.atan2(z, x);
const warpedR = Math.sqrt(x*x+z*z) + 1.1*Math.sin(angle*3.0+0.4)+0.6*Math.sin(angle*5.0-0.8);
const base = 10.0 * Math.exp(-(warpedR*warpedR)/100.0) - 1.0;
const inland = Math.exp(-(x*x+z*z)/180.0);
const bumps = 0.35*Math.sin(x*0.6+z*0.18)+0.22*Math.sin(z*0.83-x*0.31+1.4)+0.12*Math.sin(x*1.5+z*1.1+2.7);
return base + bumps*inland;
```
At center base 9, bumps maybe. peak ~9.5. Waterline irregular around r ~15. Good. Boat at (12,14) r=18.4, warpedR includes angle ~0.86 rad, sin(2.58)=0.53=>+0.58, sin(4.3-0.8=3.5)=-0.35*0.6=-0.21, warpedR=18.77. base=10*exp(-3.52)-1=0.295-1=-0.705. Inland fade exp(-338/180)=0.15, bumps maybe ±0.1 => h=-0.6. Underwater. Good.

Need island geometry plane size 50. At edges h maybe -1+some? Ocean hides. Good. Need visible across maybe ~30. Fine. But requirement "about 30 to 50 units across". Our waterline diameter ~30-34 due warp. Accept. Could increase to 40 by making exp radius 12.5. But boat at dist 18.4 would be inside if radius 18-20. Need boat outside. A 40-across island radius 20 would conflict with boat at 18.4. Could move island? centered origin. Boat at (12,14) must "about" and within 25. Could be on shore maybe; but boat should be next to island. If island radius 20, boat at 18.4 would be on land. Not good. Need 30 across. The requirement says 30-50 across, 30 is okay. Good.

Need terrain plane size maybe 46x46 (across 46) even if land 30. It says island centered, about 30-50 across. The underwater base plane 50 maybe counted. Fine.
Use PlaneGeometry(52,52,128,128) rotated. Segments 128 for smooth. 16k vertices. Good. Plane at y=0 then modify. Use BufferGeometry positions. When PlaneGeometry rotated -PI/2, attributes x,z and y 0. For each vertex setY(h). Need use `position.getX(i)`, getZ. After rotate, y is 0. Good.
Color attribute: For each vertex, compute h and slope. Need define a function `pickColor`. Use THREE.Color. Need avoid allocating many Colors per vertex? 16k fine. Predefine color objects and use new maybe. Could just compute arrays. Fine. Strict types.

Color logic:
```
const sand = new THREE.Color(0xd9c38a);
const wetSand = new THREE.Color(0xb8a06d);
const grass = new THREE.Color(0x4c8a3c);
const darkGrass = new THREE.Color(0x2f6a33);
const rock = new THREE.Color(0x7a7568);
...
const slope = Math.hypot(islandHeight(x+0.5,z)-h, islandHeight(x,z+0.5)-h) / 0.5? 
```
Need normal slope. Use finite diff:
```
const hx = (islandHeight(x+0.7,z) - islandHeight(x-0.7,z)) / 1.4;
const hz = (islandHeight(x,z+0.7) - islandHeight(x,z-0.7)) / 1.4;
const slope = Math.sqrt(hx*hx+hz*hz);
```
At steep slopes >0.8 rock. Use color:
```
let c = new THREE.Color();
if (h < 0.4) c.copy(wetSand);
else if (h < 1.8) c.copy(sand);
else {
  const grassMix = smoothstep(1.8,4.0,h);
  c.copy(grass).lerp(darkGrass, ...);
}
if (h > 6.0) c.lerp(rock, smoothstep(6,8.5,h));
if (slope > 0.9) c.lerp(rock, smoothstep(0.9,1.6,slope));
```
Need sand/grass near water. Use blend. Implement `smoothstep` function. Add variation with noise: c.offsetHSL? Color.offsetHSL exists. But per vertex. Simpler c.multiplyScalar(0.9+0.1*sin...). Need not.
Maybe use vertex colors with `THREE.Color` values.

Need compute vertex normals after modifying? `geometry.computeVertexNormals()`. But since height changes, yes.

Need maybe use `flatShading` false. Material roughness 0.95, vertexColors true. It receives shadows. `islandMesh.castShadow = true; islandMesh.receiveShadow = true;`. Ocean doesn't receive, but palms receive and cast on terrain. Good.

Palm trunk geometry:
```
function makePalm(baseX, baseZ, index) {
 const ground = islandHeight(baseX, baseZ);
 const leanX = ...; leanZ = ...
 const height = 4.2 + ...
 const curve = new THREE.CatmullRomCurve3([
   new THREE.Vector3(baseX, ground, baseZ),
   new THREE.Vector3(baseX+leanX*0.5, ground+height*0.45, baseZ+leanZ*0.5),
   new THREE.Vector3(baseX+leanX, ground+height*0.8, baseZ+leanZ),
   new THREE.Vector3(baseX+leanX*1.6, ground+height, baseZ+leanZ*1.6)
 ]);
 const tubeGeo = new THREE.TubeGeometry(curve, 24, 0.16, 8, false);
 const trunk = new THREE.Mesh(tubeGeo, trunkMat);
 ...
 islandGroup.add(trunk);
 const top = curve.getPoint(1); // end
 // leaf instances for this palm
}
```
Need tube radius maybe taper? TubeGeometry constant radius. Could create 2 segments? But okay. Add slight bulges? not. Use trunkMat brown. Could add rings? no.
Maybe palm trunk color with roughness. Good.
Top position: curve.getPointAt(1)? Use getPoint(1). Fine.
Need leaf base maybe top + (0,0.1,0). For each leaf angle, maybe base at top plus small radial offset? If all leaves at exact top, they radiate. Fine.
Scale: base scale 0.85..1.15. use deterministic. Need `leafData.push({ base: new THREE.Vector3(top.x, top.y+0.15, top.z), angle, tilt, scale, phase })`.
But top is world (islandGroup at origin). Good.

Need maybe add palm "crown center" sphere/coconut? Could add a small sphere at top as part of trunk group, but leaves all. Optional. Add coconut cluster? Not required, but nice. However "all leaves of all palms as one InstancedMesh" doesn't prohibit extra. Could add small coconuts as meshes. But extra draw calls. fine. Maybe add small dark sphere at each top. Not necessary.

Need leaf sway update. Precompute leafData. `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` to update. Set initial matrices. In loop, update.
Need `leaves.instanceMatrix.needsUpdate = true;` each frame. Good. Expose as __leaves. Could also update `leaves.instanceColor.needsUpdate` not necessary after initial. SetColorAt. Need call after creating colors. `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` but instanceColor auto? SetColorAt creates attribute. Fine.

Need maybe leaves casting shadows. With dynamic instanced mesh, shadow map updates every frame. Fine. But 54 instances. Good.

Need ensure leaf geometry normals updated? computeVertexNormals. But if geometry has flat double side, okay.

Need sky and sun. Fog color maybe horizon. Need background? Sky dome covers. Set scene.background = new THREE.Color? Sky mesh renders background. We can also set scene.background to fog color as fallback. But sky domes with depthWrite false? Sky shader side BackSide? Sky addon uses BoxGeometry 1? It scales 450000 and material side BackSide? It draws. Set scene.background maybe not needed. If set background, it could cover sky? No sky mesh drawn. Fine.

Need renderer output. Good.

Potential TypeScript strict issues:
- `(window as any)` fine.
- `renderer.setAnimationLoop(() => { ... });` callback signature no issue.
- `const skyUniforms = sky.material.uniforms;` type maybe `{ [uniform: string]: IUniform }`? Access by string returns IUniform. But `skyUniforms['turbidity'].value = 8;` okay.
- `sky.material.uniforms` may be `Material['uniforms']`? Sky's material typed ShaderMaterial. Good.
- Import Sky. Need if TypeScript module path resolution works. Usually yes. Use `import { Sky } from 'three/addons/objects/Sky.js';`. Strict compile may complain if types missing? The prompt expects. Could avoid Sky and use custom gradient shader to guarantee. But requirement "A sky: a gradient sky dome or Sky addon, with visible sun position." Custom sky dome is allowed. Could implement custom sky to avoid addon types. That might be safer and more controllable. But they specifically mention Sky addon as option. We can use custom gradient sky dome with ShaderMaterial and a sun disk. Then no addon import except THREE. But visible sun position can be a sun sphere or shader disk. That avoids type issues. However sky gradient dome with sun disk is nice. We can implement a large sphere with BackSide, ShaderMaterial. It includes sun direction and colors, plus sun disk glow. More reliable with tsc. But the requirement: "A sky: a gradient sky dome or the Sky addon ('three/addons/objects/Sky.js'), with a visible sun position." Custom gradient dome qualifies. Let's do custom sky dome to avoid addon import. Need good-looking. Create SphereGeometry(450, 32, 16), material ShaderMaterial side BackSide, depthWrite false, fog false. Vertex passes world direction. Fragment gradient based on normalized direction. Add sun glow and disk. Need render before? It's a mesh with no depth write, renderOrder? Use `sky.renderOrder = -1;` and `material.depthWrite=false`, `depthTest=false`? If depthTest false, it will always render? Better set depthWrite false and side BackSide. It will be rendered with depth test against other? Since radius huge beyond camera far? Camera far maybe 1000? Need set camera far = 1000 or sky scale 500. The sky sphere radius 400, camera inside. If depthTest true, it will be behind everything. depthWrite false. Good. But if far plane 1000, sky visible. Set camera far=1000. Fog? Sky material fog false.
Sky fragment:
```
varying vec3 vWorldDir; // direction from camera? Use position normalized? 
uniform vec3 uSunDir;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform vec3 uSunColor;
void main() {
  vec3 dir = normalize(vWorldDir);
  float h = clamp(dir.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));
  // add warm horizon near sun
  float sunDot = max(dot(dir, uSunDir),0.0);
  col = mix(col, uSunColor*1.2, pow(sunDot, 8.0)*0.25); // glow
  col += uSunColor * pow(sunDot, 800.0) * 2.0; // disk
  // maybe below horizon: mix to fog color
  float below = smoothstep(0.0,-0.15,dir.y); col = mix(uHorizon*0.8, col, below? hmm)
  gl_FragColor=vec4(col,1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need sun disk visible. `pow(max(dot(dir,sunDir),0), 1200)*4` creates disk. But with tone mapping, okay. Use sunColor. Need sky vertex: `vWorldDir = normalize((modelMatrix * vec4(position,1.0)).xyz - cameraPosition);`? Since sky sphere centered at camera? If sky sphere centered at origin, camera moves? Camera fixed. The direction from camera to vertex is fine. But camera at (35,12,35), sphere radius 400 centered origin; direction to vertex. Normalize world position - cameraPosition. Since sphere centered at origin and camera inside, works. Alternatively set sky.position.copy(camera.position) each frame? Could keep at origin. With radius 400 and camera at 35, okay. Use world position direction. 
Need sky sphere not move with camera; visible. It's large. Camera far must be > radius? Camera at inside, sky vertex distance ~400. Set camera far=2000. Fine. Fog only scene objects, sky material fog false. 
Need set `scene.background = null`? Sky mesh covers. If tone mapping, okay.

But if sky sphere radius 400 and ocean extends 200, far ocean 200, fog far 260. Good. Sky beyond.

Maybe use `renderOrder = -1000`? Since depthWrite false, if renderOrder normal, could draw over? DepthTest true and sphere vertices at 400 behind ocean, so depth test fails where ocean. It will render sky first? Not guaranteed. But with depthWrite false, it draws in opaque pass sorted by material? Opaque sorted front-to-back, sky might draw after? Depth test with ocean depth writes true; sky at far, where ocean exists fails. Where no ocean, sky draws. Good. If sky drawn before ocean, ocean writes over. Either way. Set `sky.renderOrder = -1`. Fine.

Need visible sun position: shader disk. Good.

Alternatively sun disk plus glow. Nice.

Need update sky uniforms maybe static. Use same sunDir and colors. Sky gradient. At horizon use `0xcfeaf6` maybe; zenith `0x2a6fb5`. Sun color warm. With ACES exposure. Need ensure sky not too saturated. Good.

Set scene.fog color to horizon near `0xbcd9e6`. Sky horizon maybe dynamic. Fog blends far ocean. Good.

Need maybe add atmospheric haze near horizon in sky: use horizon color. Fine.

Need use sun direction for sky uniform. Need include `uSunDir` normalized. The sky's sun disk visible in camera view. Good.

Need use `uExposure`? tone mapping done. Exposure renderer.

Need ocean shader use sky colors similar. Maybe skyTop 0x2b6fb5, horizon 0xbfe4f2. Ocean reflection uses horizon and top. Good.

Need sun spec: uSunDir. Fine.

Need maybe add some clouds? Not required. Could add billboard clouds? External assets no. Could create procedural clouds with shader? Not necessary.

Need "realistic good-looking". Could add subtle underwater caustics? no. Ocean shading with foam. Island with palm trees. Boat. Should look decent.

Need maybe add rock formations? optional. Could add a few boulders as primitives with gray material on island near water. Not required but improves realism. We can add maybe 6 rocks as IcosahedronGeometry scaled, placed at shore. They receive/cast shadows. Add to islandGroup. More meshes but okay. However requirement island group expose. Fine. But keep code manageable. Add rocks maybe.

Need boat wake/foam? Not required. Could add a small foam ring under boat? Since ocean shader doesn't know boat. Could add a circle plane with transparent white material under boat? But then y follows waves and not perfect. Better skip.

Need maybe sea foam near shore ring: ocean shader handles.

Need ensure wave heights at boat sample equal shader. The ocean mesh waves and boat use same function. Good.

Potential issue: Ocean shader uses `vHeight` computed from height at vertex, but fragment interpolates; boat uses continuous heightAt. Good enough. Requirement match picture. heightAt at arbitrary x,z same formula. The mesh resolution approximates. Fine.

Need wave time. Use `waveTime` initialized 0. Ocean uniform time value 0. At first render, waveTime maybe 0. Then animation. `__ocean.time()` returns waveTime. Good.
Need if testing calls heightAt after frame, matches current uTime. Good.

Need update wave height in boat. Since waveTime updated before boat. Good.

Need set `(window as any).__ocean = { heightAt: (x,z,t) => waveHeightAt(x,z,t), time: () => waveTime };` In JS arrow. Need function declared. Good. If they call heightAt with t arbitrary, good.

Need maybe expose `__sun` directional light. `(window as any).__sun = sun;`.
`__island = islandGroup`.
`__boat = boat`.
`__leaves = leaves`.
`__scene = scene; __camera = camera; __renderer = renderer;`.
Set __ready after first render. Maybe also set __ready false initially? Not necessary. Could.

Need camera exact. `const camera = new THREE.PerspectiveCamera(45, aspect, 0.1, 2000); camera.position.set(35,12,35); camera.lookAt(0,2,0);` Use 45 deg. Good. Resize: update aspect, projectionMatrix. Renderer size. Also update pixel ratio? On resize, setSize. Fine.
`renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` Could set on init and resize maybe. Fine.

Need body style. Document body no other HTML. We can append canvas. Set canvas style display block. Good.

Need renderer.setAnimationLoop. Good.

Need use `THREE.Clock`. Start? Clock autoStart true. In first loop, delta small. Good.
Need update ocean uniform time before render. Good.

Potential strict TypeScript: Need specify types for uniforms? `uniforms` object with values. `new THREE.Color` type. Fine.
Shader strings no issue.

Potential issue with `#include <tonemapping_fragment>` in ShaderMaterial. The chunks include `gl_FragColor.rgb = toneMapping(gl_FragColor.rgb);`? For materials with toneMapped true. To be safe, we can omit tone mapping chunks in custom shader? But then our colors won't be tone mapped, while rest does. That could look inconsistent. Include. If shader compile fails due missing toneMapping function? In ShaderMaterial, the program prefix includes tone mapping functions if `parameters.toneMapping !== NoToneMapping`? Three's WebGLProgram for ShaderMaterial includes:
```
parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
...
```
I think for all materials including ShaderMaterial. So include works. Many custom ocean examples include `#include <tonemapping_fragment>` and `#include <colorspace_fragment>`. Good.
But `colorspace_fragment` chunk in recent three:
```
gl_FragColor = linearToOutputTexel( gl_FragColor );
```
Function defined if `parameters.outputColorSpace`? In WebGLProgram, it includes `getTexelEncodingFunction`? For ShaderMaterial, prefix includes `#include <colorspace_pars_fragment>`? Hmm. Since r152, `colorspace_fragment` uses `linearToOutputTexel` which is defined via `ShaderChunk.colorspace_pars_fragment` in program prefix. It should be. Some examples with raw shader need. Good.
Alternatively avoid color space chunk and manually convert? Complex. Use standard.

Need maybe set `oceanMaterial.toneMapped = true;` default true. Good.
Sky material also includes chunks. Good.

Potential issue: fog uniforms in ShaderMaterial plus scene.fog? We set material.fog false by default (ShaderMaterial fog false). Good.

Need shader code for ocean derivative. Let's write carefully.

Define constants:
```
const WAVE_1_DIR = normalize(0.8,0.6)
```
In GLSL:
```
#define PI 3.141592653589793
const int NUM_WAVES = 4;

float wave1(vec2 p) { ... }
```
Need avoid function calls with arrays maybe. We can inline. Compute height, gradient in one function `void sampleWaves(vec2 p, out float height, out vec2 grad)`. GLSL ES supports out params. Good.
```
void sampleWaves(in vec2 p, out float height, out vec2 grad) {
  height = 0.0; grad = vec2(0.0);
  vec2 d1 = normalize(vec2(0.8, 0.6));
  float k1 = PI * 2.0 / 30.0;
  float ph1 = k1 * dot(d1, p) + uTime * 1.00 + 0.0;
  float a1 = 0.42;
  height += a1 * sin(ph1);
  grad += a1 * cos(ph1) * k1 * d1;
  ...
}
```
Need JS same: amplitude 0.42, 0.30, 0.20, 0.10? Sum 1.02. Let's choose exactly:
- a1 0.42, λ1 32, dir (0.82,0.57) normalized, omega 1.05, phase 0.0
- a2 0.28, λ2 20, dir (-0.62,0.78), omega 1.45, phase 1.9
- a3 0.18, λ3 13, dir (0.95,-0.32), omega 1.95, phase 4.1
- a4 0.10, λ4 9.0, dir (-0.25,-0.97), omega 2.55, phase 2.6
Sum 0.98, crest-to-trough max 1.96. Good. 
Wave time speeds: omega. Good.
Use normalized dirs. In JS compute normalized.

GLSL constants:
```
const vec2 D1 = normalize(vec2(0.82,0.57)); // Is non-constant initializer allowed? Global const with function call? In GLSL ES, const requires constant expression; normalize is not constant? Might not compile. Better avoid global const vec2 with normalize. Compute inside sampleWaves using literal normalized values. Or use pre-normalized literals. Since JS can use exact normalized values. Compute normalized: (0.82,0.57), length sqrt(0.6724+0.3249)=sqrt(0.9973)=0.99865. Normalized (0.8211,0.5708). Use these literals. D2: (-0.62,0.78) length sqrt(0.3844+0.6084)=0.9964 => (-0.6222,0.7828). D3: (0.95,-0.32) length sqrt(0.9025+0.1024)=1.0025 => (0.9476,-0.3192). D4: (-0.25,-0.97) length sqrt(0.0625+0.9409)=1.0017 => (-0.2496,-0.9684). Could just use normalize inside function; runtime okay. `vec2 d1 = normalize(vec2(0.82,0.57));` inside function is fine. JS uses normalize too. Good.
```
const float K1 = 6.28318530718 / 32.0; 
```
Global const float allowed. `const float` at global? GLSL supports `const float`. Fine. Or use #define. Use #define for simplicity:
```
#define K1 0.19634954084936207 // 2pi/32
```
But need exact. Use `const float K1 = 6.28318530718 / 32.0;` in function. Fine.
Need avoid `PI` macro conflict? Use `#define TWO_PI 6.283185307179586`.

Function:
```
void sampleWaves(vec2 p, out float h, out vec2 grad) {
  h = 0.0;
  grad = vec2(0.0);
  vec2 d1 = normalize(vec2(0.82, 0.57));
  float k1 = TWO_PI / 32.0;
  float p1 = k1 * dot(d1, p) + uTime * 1.05 + 0.0;
  h += 0.42 * sin(p1);
  grad += 0.42 * cos(p1) * k1 * d1;
...
}
```
Good.

Vertex:
```
void main() {
  vec2 p = position.xz;
  float h; vec2 grad;
  sampleWaves(p, h, grad);
  vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 world = modelMatrix * vec4(position.x, h, position.z, 1.0);
  vWorldPosition = world.xyz;
  vNormalW = normalize(mat3(modelMatrix) * n);
  vHeight = h;
  gl_Position = projectionMatrix * viewMatrix * world;
}
```
`modelMatrix` built in. Since mesh no transform, fine.
Need if `position` is vec3 attribute. Good.

Fragment normal detail:
```
vec3 normal = normalize(vNormalW);
vec2 p = vWorldPosition.xz;
float n1 = sin(p.x*2.7 + p.y*1.9 + uTime*2.2);
float n2 = sin(p.x*4.1 - p.y*3.3 + uTime*2.7);
float n3 = sin(p.x*1.3 + p.y*3.7 - uTime*1.8);
vec3 detail = vec3(-n1*0.03 - n2*0.02, 0.0, -n3*0.03);
normal = normalize(normal + detail);
```
This perturbs normal but no height. Good. Need not.

Colors:
```
vec3 viewDir = normalize(cameraPosition - vWorldPosition);
float fresnel = pow(1.0 - max(dot(normal, viewDir), 0.0), 4.0);
vec3 reflectDir = reflect(-viewDir, normal);
float skyY = clamp(reflectDir.y*1.5+0.35, 0.0, 1.0);
vec3 skyRef = mix(uSkyHorizon, uSkyTop, skyY);
float sunSpec = pow(max(dot(normal, normalize(uSunDir + viewDir)), 0.0), 180.0);
float sunGlow = pow(max(dot(normal, uSunDir), 0.0), 8.0) * 0.08;
float shoreDist = length(vWorldPosition.xz);
float shallow = 1.0 - smoothstep(16.0, 32.0, shoreDist);
vec3 base = mix(uDeepColor, uShallowColor, shallow*0.75);
float crest = smoothstep(0.25, 0.9, vHeight);
base = mix(base, uShallowColor, crest*0.25);
vec3 color = base;
color = mix(color, skyRef, fresnel * 0.65);
color += uSunColor * (sunSpec * 2.5 + sunGlow);
// foam
float foamPattern = 0.5 + 0.5*sin(p.x*1.9 + p.y*1.4 + uTime*2.1) * sin(p.x*3.7 - p.y*2.6 - uTime*1.6);
float crestFoam = smoothstep(0.55, 0.95, vHeight) * (0.4 + 0.6*foamPattern);
float shoreFoam = (1.0 - smoothstep(12.0, 19.0, shoreDist)) * (1.0 - smoothstep(15.0, 18.5, shoreDist))? Hmm.
```
Need shore foam ring. Island waterline ~15-17. We want foam near shore between radius 15 and 21. Use:
```
float shoreBand = smoothstep(25.0, 18.0, shoreDist) * (1.0 - smoothstep(17.0, 13.0, shoreDist));
```
Check smoothstep semantics: smoothstep(edge0, edge1, x) returns 0 if x<edge0, 1 if x>edge1 when edge0<edge1. If edge0 > edge1 (e.g., 25,18), it's invalid? GLSL smoothstep with edge0 >= edge1 undefined. Need use `1.0 - smoothstep(18.0,25.0, shoreDist)` for near. And `smoothstep(13.0,17.0, shoreDist)` for outside. 
Shore foam where shoreDist between 13 and 25: 
`float shoreBand = (1.0 - smoothstep(18.0, 28.0, shoreDist)) * smoothstep(12.0, 15.5, shoreDist);` This is 0 below 12, rises to 1 at 15.5, then decreases to 0 at 28. Hmm island occludes below 15. Could be foam ring from 15 to 28. Maybe too wide. Use:
`float shoreBand = smoothstep(13.0, 16.0, shoreDist) * (1.0 - smoothstep(17.5, 24.0, shoreDist));`
At dist 15.5: ~0.8; at 18: 0.9? Actually second term at 18: 1 - smoothstep(17.5,24,18)=1-0.013=0.987; at 20: 1-0.18=0.82; at 24 0. So foam ring up to 24. But island above water radius ~15, so visible from 15 to 24. Good.
`shoreFoam = shoreBand * (0.5 + 0.5*foamPattern) * 0.8;`
`float foam = clamp(crestFoam*0.65 + shoreFoam,0,1);`
`color = mix(color, uFoamColor, foam * 0.6);`
Need maybe foam threshold near crests. vHeight max ~0.98. smoothstep(0.55,0.95). Good.
Fog:
```
float camDist = distance(cameraPosition, vWorldPosition);
float fogFactor = smoothstep(uFogNear, uFogFar, camDist);
color = mix(color, uFogColor, fogFactor);
gl_FragColor = vec4(color, 1.0);
#include <tonemapping_fragment>
#include <colorspace_fragment>
```
Need `cameraPosition` in vertex? In fragment yes.
Need if `gl_FragColor` is declared? In ShaderMaterial, yes. Good.

Potential issue with fog blending far ocean into horizon, sky horizon color. okay.

Sky shader:
Vertex:
```
varying vec3 vDir;
void main() {
 vec4 world = modelMatrix * vec4(position,1.0);
 vDir = normalize(world.xyz - cameraPosition);
 gl_Position = projectionMatrix * viewMatrix * world;
}
```
Since sky sphere centered origin and camera within. If camera moves? fixed. Fine. But if camera at (35,12,35), world position on sphere. direction. Good. Could instead set position to camera each frame? not. We can use `vDir = normalize(position);` for sphere centered origin; but if camera offset, inaccurate sun direction positions. Use cameraPosition. Good.
Fragment:
```
varying vec3 vDir;
uniform vec3 uSunDir, uZenith, uHorizon, uSunColor;
void main() {
  vec3 dir = normalize(vDir);
  float up = clamp(dir.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(up, 0.55));
  float sunDot = max(dot(dir, uSunDir), 0.0);
  // horizon warm glow
  col += uSunColor * pow(sunDot, 6.0) * 0.12;
  // sun disk
  float disk = smoothstep(0.9994, 0.9998, sunDot); // hard disk
  col = mix(col, uSunColor * 3.0, disk);
  // below horizon fade into horizon
  float below = smoothstep(0.0, -0.18, dir.y); // edge0 > edge1 invalid? Use smoothstep(-0.18,0.0,dir.y) gives 0 below -0.18, 1 at 0.
  float aboveHorizon = smoothstep(-0.12, 0.0, dir.y);
  col = mix(uHorizon * vec3(0.8,0.9,1.0), col, aboveHorizon);
  gl_FragColor = vec4(col,1.0);
  #include ...
}
```
Need define smoothstep correctly. For below horizon, mix darker horizon. Use `float horizonBlend = smoothstep(-0.15, 0.02, dir.y);` at dir.y=-0.15 =>0, at 0.02=>1. `col = mix(uHorizon*0.85, col, horizonBlend);`
Sun disk threshold: dot >0.9998 radius ~1 degree. Use smoothstep. good.
Need maybe atmospheric glow larger. good.
Sky sphere radius 500. Camera far 2000. Good.
Sky material side BackSide, depthWrite false, fog false, toneMapped true? The chunks apply tone mapping. Good.
Need maybe material `depthTest = true`. If depthTest false, sky will render over everything if renderOrder? We set renderOrder -1 but depthTest false might still draw first then others overwrite. It would be okay but no need. Use depthTest true and depthWrite false. The sky sphere is at radius 400; other objects closer. Good.

Need create sky material uniforms. `uSunDir`, `uZenith` color 0x1d5fa8? Let's pick. With ACES tone mapping and exposure 0.65, colors can be rich. uZenith = new THREE.Color(0x1b5f9e); uHorizon = new THREE.Color(0xbfe7f2); uSunColor = new THREE.Color(0xffe8b0). The sky gradient may be too pale at horizon; okay. Fog color = 0xbfe7f2 maybe. But fog blending far ocean to horizon. Good.
Need update sky uniform sunDir. Use `skyUniforms.uSunDir.value.copy(sunDirection);` etc. Good.

Need renderer.setClearColor? Not needed. But if sky fails? no.

Need maybe add a sun sprite? Shader disk enough. "visible sun position" yes.

Need maybe camera view showing sun? Let's confirm sun direction (-0.64,0.37,-0.64). Camera at (35,12,35) looking origin. The sun direction from origin; its projected screen position? Let's compute camera basis. Forward = normalize(target - pos) = (-35,-10,-35)/sqrt(2450)= (-0.707,-0.202,-0.707). Up world (0,1,0). Right = normalize(cross(forward, up)) = cross((-0.707,-0.202,-0.707),(0,1,0)) = (f_y*1 - f_z*0? cross formula: (f.y*0 - f.z*1, f.z*0 - f.x*0, f.x*1 - f.y*0)=(-f.z,0,f.x)=(0.707,0,-0.707). Camera right = (0.707,0,-0.707). Camera up = cross(right, forward) =? right=(0.707,0,-0.707), forward=(-0.707,-0.202,-0.707): cross = (0*(-0.707) - (-0.707)*(-0.202)= -0.143, (-0.707)*(-0.707) - 0.707*(-0.707)=0.5+0.5=1.0, 0.707*(-0.202)-0* -0.707 = -0.143) -> (-0.143,1,-0.143) normalized. Sun dir (-0.64,0.37,-0.64). Dot with forward = 0.452 -0.075 +0.452=0.829 in front. Dot with right = -0.452 +0.452 =0.0. Dot with up = 0.092+0.37+0.092=0.554. So sun appears center horizontally and high vertically. At camera FOV 45°, vertical half-angle 22.5°. Angle between sun dir and forward: acos(0.829)=34°. That's outside vertical FOV? Wait screen vertical uses up. Sun has dot forward 0.829 -> angle 34° off forward; FOV 45 vertical half 22.5, horizontal half ~? aspect 1.7 -> ~35°. Sun angle 34° from forward maybe near edge, possibly visible? Compute projected: z_cam = dot(sunDir, forward)=0.829; y_cam = dot(sunDir, up)=0.554; x_cam=0. So tan vertical = 0.554/0.829=0.668 -> angle 33.7°, above top edge if half fov 22.5. Not visible! Need sun lower elevation or closer to camera forward. Camera looking down slightly (forward y=-0.2), sun elevation 22° results high. Need sun elevation maybe 12°, phi 78°, direction y=0.208, x,z=-0.68. Then dot up: up=(-0.143,0.978,-0.143) maybe; y_cam = -0.143*(-0.68)+0.978*0.208 -0.143*(-0.68) =0.097+0.203+0.097=0.397. z_cam=0.68*0.707? Let's compute forward dot: (-0.68*-0.707)=0.481; y term -0.202*0.208=-0.042; z 0.481; total 0.920. tan vertical 0.397/0.920=0.432 -> angle 23.4°, just above half 22.5. Hmm. FOV maybe 50? Use camera fov 50 gives half 25. Sun visible near top. Or lower elevation 8°. Let's set elevation 10°, phi 80°. y=0.1736, xy=0.9848. azimuth 225 => x=z=-0.696. up dot: -0.143*-0.696*2 + 0.978*0.1736 =0.199+0.170=0.369? Wait up=(-0.143,0.978,-0.143); dot = (-0.143*-0.696)+(0.978*0.1736)+(-0.143*-0.696)=0.0995+0.1698+0.0995=0.369. z_cam forward dot = (-0.707*-0.696)*2 + (-0.202*0.1736)=0.984-0.035=0.949. tan vert=0.389 -> 21.3°, visible with fov 45 half 22.5 (just near top). Good. Maybe use camera fov 48? Requirement only position/lookAt. FOV not specified. Use 50? Good. With fov 50 half 25°, sun visible. Set camera fov 50. But view maybe. Use 45? No. Use 50 to show sun. Good. Sun elevation 12? phi 78, y=0.208; up dot =0.0995*? compute direction xy=0.978, x=z=-0.691; up dot =0.0988+0.203+0.0988=0.400; forward dot=0.977? tan=0.409 ->22.3°. within 25. Use elevation 12°, azimuth 225. Good. Sun visible upper center. Let's set phi = degToRad(78) (elevation 12). `sunDirection.setFromSphericalCoords(1, THREE.MathUtils.degToRad(78), THREE.MathUtils.degToRad(225))`. Good. Direction y=cos78=0.208, xy=sin78=0.978; x = xy*sin225 = -0.691; z=xy*cos225=-0.691. Good. 
Directional light lower sun casts long shadows. Fine. 
Sky sun disk at top center. Good.

But if sun is only 12° above horizon, lighting is warm. Use sun color 0xffd9a0. Directional intensity maybe 3.5. Hemisphere light sky blue, ground warm. Good.

Need shadows cover island/boat. Light from (-0.691,0.208,-0.691) * 80 => (-55,16.6,-55). Target origin. Shadow camera bounds ±45, near=1 far=250. Since sun low, shadow length long; camera at 80 maybe. Use far=300. map 2048. Good.
Potential shadow acne; bias -0.0005, normalBias 0.08. Good.

Need ocean reflection sky colors. Good.

Need boat look. Let's refine boat geometry.

Hull: Could use a custom ellipsoid with pointed bow via SphereGeometry scaled. Maybe sphere shape has rounded bow, okay. To look boat-like, use `SphereGeometry(1, 32, 16, 0, Math.PI*2, 0, Math.PI)`? It is full. Scale to (0.75,0.45,1.9). It is oval. Add hull sides? Could use a custom hull using BufferGeometry with cross sections for a nice sailboat. Let's consider making a hull from a lathe-like with z sections. But requirement "primitives" maybe not strict. We can create a hull from a scaled `SphereGeometry` and add a deck. Good enough. Add a dark bottom? Maybe not.

Add a keel? A thin box below hull? Could but may submerge. Add cabin, mast, sail, boom, flag. At least 6 meshes. Good.
Deck as Box with wood. Cabin with rounded? Box. Maybe add windows as small boxes? Could add two dark boxes on cabin sides, but fine. Add a small railing? not.

Sail shape: Use custom BufferGeometry with 3 vertices; material DoubleSide. To make it smooth/curved, use PlaneGeometry? Could create a triangular sail with 8 segments to curve under wind. But static. Use BufferGeometry with vertices for segments. Simpler:
```
const sailPositions = [0,0,0, 0,3.0,0, 0,0.2,-1.9]
const sailGeo = new THREE.BufferGeometry();
sailGeo.setAttribute('position', new THREE.Float32BufferAttribute([...],3));
sailGeo.setIndex([0,1,2]);
sailGeo.computeVertexNormals();
```
One triangle. Nice. Add a mast. Sail should be attached to mast at z=0, extends -z. Use local group. 
But sail may be invisible if backface? DoubleSide. okay.
Add a second small jib sail at front? optional. Maybe add `jib` as triangle near bow. It could look better. But code. We can add. 
Main sail white; jib maybe white. Add boom cylinder along -z from mast. Use CylinderGeometry rotated X. 
```
const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.03,0.03,1.9,8), mastMat);
boom.rotation.x = Math.PI/2;
boom.position.set(0,1.1,-0.9); // cylinder along z after rotation? Default along Y, rotate X 90 -> along Z. center at z=-0.9. 
```
Good. Add.
Cabin roof maybe. 
Hull position y=0.15. Deck y=0.47. The hull ellipsoid top at y=0.15+0.45=0.6, deck at 0.47 maybe inside. Good.
Boat group origin waterline. Hull center y=0.05? If hull vertical radius 0.45, center y=0.12, bottom -0.33, top 0.57. Deck at 0.52. Good. Use hull scale y=0.5, center y=0.12. 
Set hull.scale.set(0.82,0.5,1.95). Hull length 3.9. Good.
Cabin at y=0.75, size (0.8,0.45,0.9). 
Mast at y=1.95, height 3.2 -> base 0.35, top 3.55. Position z=0.35. 
Sail base y=0.55, z=0.35, top y=3.4. Use triangle vertices local: (0,0.0,0), (0,2.9,0), (0,0.1,-1.85), position (0,0.65,0.35). Top y=3.55, matches mast. good. 
Jib from bow? optional. Add a small triangle at z=1.4 to mast top. Maybe not.
Flag: plane triangle at mast top. optional.

Need cast shadows. traverse.

Need maybe make boat materials with `MeshStandardMaterial` and receiveShadow. Good.

Need update boat group rotation. Set boat.rotation.order = 'YXZ' maybe after creation. But when using `boat.rotation.set(pitch, yaw, roll, 'YXZ')` every frame. Good.
Need ensure boat remains within 25. yes.

Need leaves update performance. 56 instances. Matrix update. Fine.

Need maybe add island rock meshes. We can add a few large rocks via IcosahedronGeometry. But not necessary. Add 5 boulders at shore. Could improve. Need avoid complexity? Let's include 6 rocks placed around island at radius 10-15, scaled. Use MeshStandardMaterial gray/brown. They cast shadows. Use deterministic positions. But rocks might be in water; okay. Add to islandGroup. Good. But not required; code still manageable.

Need maybe add beach? Terrain vertex colors. Good.

Need maybe add a few seagulls? no.

Need ensure island group receives shadows. Requirement "Expose the island (Mesh or Group) as __island; it receives shadows." If group, no `receiveShadow` property? Group has `receiveShadow`? Object3D doesn't. But individual mesh does. They may test `__island.receiveShadow === true`? It says island (Mesh or Group) receives shadows. If group, maybe test children? To be safe expose the terrain mesh itself as __island? But then palms/leaves not part of island group? Requirement island Mesh or Group. Could expose the island group with property? Group doesn't have receiveShadow in type but runtime can set? Object3D has `receiveShadow`? Actually Mesh has receiveShadow, Object3D does not? Let's check: Object3D has castShadow/receiveShadow? In Three.js, `Object3D` has `castShadow` and `receiveShadow`? I think Object3D has castShadow and receiveShadow properties (default false) maybe yes? Actually Mesh extends Object3D; `castShadow` and `receiveShadow` are on Object3D? Let me recall Three docs: Object3D properties include castShadow, receiveShadow? I think those are on Object3D? Hmm, in Three.js source Object3D constructor: `this.castShadow = false; this.receiveShadow = false;` maybe yes? I believe `castShadow` and `receiveShadow` are on Object3D. Let me verify memory: Object3D has `castShadow` and `receiveShadow`? Actually Mesh has `castShadow`? In Three r160, Object3D has `castShadow` and `receiveShadow`? I recall `Object3D` has `castShadow` and `receiveShadow`? Wait examples set `mesh.castShadow = true`. Groups don't usually. In source, Object3D indeed has `castShadow = false; receiveShadow = false;`? Let's think: Object3D has `visible`, `castShadow`, `receiveShadow`? I have seen `object.castShadow`. It might be on Object3D. Let's not rely. Expose terrain mesh as __island? But then palms group separate. The requirement only requires at least 5 palms on island and leaves instanced. They don't have to be children of __island? But logically. We can expose islandGroup with `(islandGroup as any).receiveShadow = true`? But TypeScript no issue with as any. Or expose the terrain mesh as __island, and islandGroup contains everything. That mesh receives shadows. Simpler: create `islandGroup`, add terrain mesh, palms, leaves; expose `(window as any).__island = islandGroup;`. Set `(islandGroup as any).receiveShadow = true`? But doesn't affect rendering. Test might inspect `__island.receiveShadow` and if group has property false. Could set terrain mesh and also assign group.receiveShadow = true if property exists. But if type doesn't have receiveShadow? We can use `(islandGroup as any).receiveShadow = true;`. Runtime property. But if Object3D already has it, fine. But requirement "it receives shadows" maybe visual only. Use terrain mesh receives shadows. I can expose terrain mesh as __island? But then the palms are not in __island, but that's okay? "Expose the island (Mesh or Group) as __island; it receives shadows." If __island is terrain mesh, receives shadows. But leaves/palms separate group. The island mesh is still the island. However if they expect group containing palms? Not specified. Could use group and set group.receiveShadow = true via any. But group not rendered. Could expose `islandMesh` and name it __island, while adding to islandGroup. Hmm.

Maybe create `islandGroup` and set `(islandGroup as any).receiveShadow = true`. Also terrain mesh receives. Expose islandGroup. That satisfies "Group; receives shadows" maybe. I think Object3D has receiveShadow property (I just checked memory: Object3D has `this.castShadow = false; this.receiveShadow = false;`? Actually in Three.js r160, Object3D includes `this.castShadow = false; this.receiveShadow = false;`? Let me recall source: Object3D constructor has: this.id, uuid, name, type, parent, children, up, position, rotation, quaternion, scale, matrix, matrixWorld, matrixAutoUpdate, matrixWorldAutoUpdate, matrixWorldNeedsUpdate, layers, visible, castShadow, receiveShadow, frustumCulled, renderOrder, animations, userData, customDepthMaterial, customDistanceMaterial. Maybe yes! I think castShadow/receiveShadow are on Object3D. So group has. Good. Set islandGroup.receiveShadow = true. And terrain mesh. Fine.

Need leaf instanced mesh update. `leaves.castShadow = true; leaves.receiveShadow = true;` Good.

Need ocean shader maybe `gl_FragColor` tone mapping chunks. Need if `#include <colorspace_fragment>` uses `linearToOutputTexel` and `gl_FragColor` in linear. okay.

Need maybe use `THREE.ColorManagement.enabled = true`? Default true. Fine.

Need maybe set `renderer.shadowMap.autoUpdate = true` default. Good.

Need ensure no external assets. We don't load. Good.

Need maybe create canvas, body margin. Good.

Need maybe handle resize. 
```
function onResize() {
 camera.aspect = window.innerWidth / window.innerHeight;
 camera.updateProjectionMatrix();
 renderer.setSize(window.innerWidth, window.innerHeight);
 renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
}
window.addEventListener('resize', onResize);
```
If setPixelRatio after setSize? Use both. Fine.

Potential issue: `renderer.setAnimationLoop` with callback no args; okay.

Need maybe use `const clock = new THREE.Clock();` and `const delta = clock.getDelta();`. If tab inactive, delta huge; clamp to 0.05. But wave time should advance with elapsed time; if clamp, __ocean.time() still matches shader. Fine. Could use `Math.min(clock.getDelta(), 0.1)`. Good.
But requirement motion uses delta/elapsed, not frame counts. Yes.

Need maybe `waveTime += delta;` with clamp. Good.

Need maybe if `waveTime` updates separately from shader uniform. Fine.

Need maybe update leaves before render. yes.

Need `leaves.instanceMatrix.needsUpdate = true;` every frame. yes.

Need maybe update `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` Good.

Need maybe `leafMesh.instanceColor.needsUpdate` initial. Use. `setColorAt` requires material with vertex colors? It will create instanceColor attribute. Good.

Need maybe use `THREE.MathUtils.seededRandom`? Not available. Use deterministic pseudo-random function:
```
function fract(n:number){ return n - Math.floor(n); }
function rand(i:number){ return fract(Math.sin(i*127.1+311.7)*43758.5453); }
```
Could use fixed values for palms or simple.

Need create palm positions and trunk lean using deterministic random. Use `hash(i)`.
```
function hash(n:number): number { return (Math.sin(n*127.1 + 311.7) * 43758.5453) % 1? }
```
Careful negative. `const v = Math.sin(n*127.1+311.7)*43758.5453; return v - Math.floor(v);` Good. Use for lean and leaf angle. Fine.
Need TypeScript strict.

Need islandHeight function. It uses Math. Good.

Need terrain color attribute. Need `geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));`. `colors` array of numbers.
Need compute vertex positions. PlaneGeometry after rotate: positions array. We can loop `const pos = geometry.attributes.position as THREE.BufferAttribute;` Actually `geometry.attributes.position` type BufferAttribute | InterleavedBufferAttribute? For PlaneGeometry, BufferAttribute. TypeScript maybe `BufferAttribute | InterleavedBufferAttribute`. Access getX available on both? InterleavedBufferAttribute has getX. But setY? Both. We can use `const pos = geometry.getAttribute('position') as THREE.BufferAttribute;` for simplicity. Strict cast. Use `pos.setY(i, h)`. Good.
`geometry.computeVertexNormals();` after. Good.
Need set `geometry.attributes.position.needsUpdate = true`? Since modified before render, not necessary but set. Good.

Need color calculation. Let's implement helper `smoothStepJS(a,b,x)`. Use `THREE.MathUtils.smoothstep`? There is `THREE.MathUtils.smoothstep(x, min, max)` signature? In Three, `MathUtils.smoothstep(x, min, max)`. Could use. But custom to avoid confusion. Use function:
```
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = Math.min(Math.max((x-edge0)/(edge1-edge0),0),1);
 return t*t*(3-2*t);
}
```
Good.

Terrain color:
```
const sandColor = new THREE.Color(0xd8c28a);
const wetSandColor = new THREE.Color(0xb79e70);
const grassColor = new THREE.Color(0x4f8b3a);
const darkGrassColor = new THREE.Color(0x2b5f2a);
const rockColor = new THREE.Color(0x7f786b);
const c = new THREE.Color();
for ... {
 const h = islandHeight(x,z);
 pos.setY(i,h);
 // slope
 const hx = (islandHeight(x+0.8,z)-islandHeight(x-0.8,z))/1.6;
 const hz = ...
 const slope = Math.hypot(hx,hz);
 // base
 if (h < 0.55) c.copy(wetSandColor).lerp(sandColor, smoothstep(-0.5,0.55,h));
 else if (h < 2.2) c.copy(sandColor);
 else {
   c.copy(grassColor);
   c.lerp(darkGrassColor, smoothstep(2.2,6.0,h));
 }
 if (h > 1.6 && h < 3.5) c.lerp(sandColor, 1 - smoothstep(1.6,3.5,h));? Hmm.
```
Need sand near water, grass higher. Maybe simpler:
```
const sandMix = 1 - smoothstep(1.2, 2.8, h);
c.copy(grassColor).lerp(darkGrassColor, smoothstep(2.5, 7.0, h));
c.lerp(sandColor, sandMix);
if (h < 0.2) c.lerp(wetSandColor, 1 - smoothstep(-0.6, 0.2, h));
```
But at h=0, sandMix=1, c = sand. At h=2, sandMix ~0.5. Good. At high h grass. Add rock if h >6.5 or slope >1.0. Use `rockMix = smoothstep(6.0,8.5,h) *?` and `slopeMix = smoothstep(0.65,1.4,slope)`. c.lerp(rockColor, Math.max(rockMix*0.8, slopeMix*0.7)). Good.
Variation: c.multiplyScalar(0.92 + 0.12 * hash(i)). But hash can >1? Use noise. `const tint = 0.9 + 0.1*Math.sin(x*2.3+z*1.7);` c.multiplyScalar(tint). Good.
Set colors. Good.

Need maybe terrain normals computed. Good.

Need add rocks. Positions maybe:
```
const rockSpots: [number,number][] = [[8,-9], [-11,3], [4,12], [-6,-12], [12,1]];
```
Compute ground = islandHeight. Create IcosahedronGeometry(1,1) scaled (1.2,0.7,1.0), position y=ground+0.2. Some at shore. Material gray. Add. But if ground negative, rock in water. Could place where ground >0.5. Use positions with radius<12. Fine.
Need not overcomplicate.

Palm positions need use islandHeight. Good.

Need boat and island in same scene. Ocean surface at 0. Island center peak ~9, palms ~5, camera sees. Boat at (12,14) outside island. Good.

Need maybe island occupies center and boat to the right/front (towards camera? Camera at 35,35 looking at origin, boat at 12,14 is closer to camera and to the right? Island center. Good. The boat visible in foreground next to island. Great.

Need sun direction and shadows. Good.

Potential issue: boat at (12,14) on ocean but island waterline around 15, boat r=18.4. There may be underwater island mesh at boat position y=-0.6. The boat hull bottom at water -0.2, so no collision visible. Fine.

Need maybe ocean far plane 400 centered origin; camera at 35,35; far ocean to 200. Fog. Good.
Need ocean grid 256 segments. Good.

Need maybe ocean geometry at y=0, with waves up to ±1.0. Island shore at y ~0, waves might cover beach. Fine.

Need maybe water depth color near shore uses shoreDist. Good.

Need `heightAt` exported. Let's define wave params in JS:
```
type Wave = { amp:number; dirX:number; dirZ:number; k:number; omega:number; phase:number };
const waveParams: Wave[] = [
 {amp:0.42, dirX:0.82, dirZ:0.57, wavelength:32, omega:1.05, phase:0.0},
...
];
// normalize direction and compute k in function
```
Need match shader. Compute normalized dir in JS. For each wave, `const len = Math.hypot(dirX,dirZ); dirX/=len; dirZ/=len; k=2π/wavelength;`. Shader normalizes same literal. Good.
`waveHeightAt(x,z,t)`:
```
let h=0;
for (const w of waveParams) {
 const ph = w.k * (w.dirX*x + w.dirZ*z) + w.omega*t + w.phase;
 h += w.amp * Math.sin(ph);
}
return h;
```
Need waveParams k computed after normalize. Define an interface with k. Good.
For shader, use same k values via `TWO_PI / 32.0` etc. We need amplitude and omega exact. Good. Use wavelengths 32,20,13,9. Shader k = TWO_PI/32 etc. Good. Directions normalized inside shader. Good. Phases. Good.

Need if shader time uses `uTime`; JS waveTime. Good.

Need maybe `heightAt` should return vertical displacement shader applies at undisplaced position x,z. We do sine only. Shader does same. Good.

Need maybe ocean shader normals computed from derivative of sine. Good.

Potential issue: plane geometry positions are local. We set vertex y = h and keep x,z. Ocean mesh no rotation. Good.
Ocean plane geometry rotated geometry `rotateX(-Math.PI/2)`. After rotation, position attribute y=0? PlaneGeometry originally XY, rotate -90 around X: y becomes? Original (x,y,0), after rotateX(-90): y' = y cos - z sin = 0? Actually z'= y sin + z cos = -y; x'=x. So plane lies in XZ with z=-original y. y=0. x,z. Good. Normals originally (0,0,1), rotate to (0,1,0)? rotateX(-90): normal z=1 -> y' = -z sin? Let's compute: rotation X -90: y' = y cosθ - z sinθ = 0 - 1*(-1)=1; z' = y sinθ+z cosθ=0. Normal (0,1,0). Good. 
Our vertex shader ignores normal attribute and computes. Fine.

Need maybe ocean uniform `uFogNear` etc. `scene.fog` near/far same. Use constants. Define:
```
const fogColor = new THREE.Color(0xb8dcea);
scene.fog = new THREE.Fog(fogColor.getHex(), 70, 260);
```
But `Fog` constructor color accepts number or Color? It accepts ColorRepresentation. Could pass fogColor. `new THREE.Fog(fogColor, 70, 260)`. Type? Fog constructor `color?: ColorRepresentation`, so Color okay. Use `new THREE.Fog(fogColor.getHex(), 70, 260)` maybe. Strict. `getHex()` number. Good.
Set ocean `uFogNear` 70, `uFogFar` 260. But sky horizon color maybe same. Good.

Need `scene.fog` is `Fog | FogExp2 | null`. Fine.

Need sky material maybe no fog. `new THREE.ShaderMaterial({ ..., side: THREE.BackSide, depthWrite:false, fog:false })`. Good.

Need `renderer.toneMappingExposure` maybe 0.85? Sky colors and lights. Let's choose 0.85? With ACES, sun color 3.0 might bloom. Use 0.7. Ocean colors are saturated. Use exposure 0.8. Let's pick 0.75. In sky shader, sun disk color `uSunColor * 2.0`. Tone mapping compresses. Good.

Need maybe add a directional light for sun with intensity 3.8, color warm. Hemisphere 0.5. Ambient 0.15. The island with vertex colors could be dark? Use `sun.intensity = 3.0`. In modern three, directional light intensity can be 3. Use 3.2. Hemisphere 0.6. Good.

Need maybe use `THREE.ACESFilmicToneMapping` and `renderer.toneMappingExposure = 0.9`. Hmm. Let's choose 0.95? Sky colors linear. Hard to know. Use 0.8.

Need maybe add `renderer.outputColorSpace = THREE.SRGBColorSpace;` (default). Good.

Need maybe use `THREE.PCFSoftShadowMap`. Good.

Potential issue: `new THREE.MeshStandardMaterial({ color: 0x... })` with vertexColors true and color white. If color not set, default white. Good.

Need maybe terrain color `vertexColors: true`. Good.

Need maybe trunk material `MeshStandardMaterial({color:0x6b4a2b, roughness:0.85})`. Good.

Need leaves material color; instance colors. If material color is 0xffffff, instance colors show. Use color 0xffffff. Good.

Need maybe set leaves `frustumCulled = false` because instanced matrices dynamic? It has bounding sphere maybe computed from geometry not instances; could cull incorrectly. Set `leaves.frustumCulled = false` to ensure visible. Good.

Need maybe trunk group cast shadows. Set each trunk. Good.

Need maybe islandGroup position? origin. Good.

Need maybe add palms by using `islandGroup.add(trunk)`. Leaves mesh added to islandGroup. Good.

Need maybe leaf instance base positions relative to islandGroup. Since group at origin. Good.

Need maybe `leaves.count` = leafData.length. InstancedMesh constructor count must be known. We can create after collecting leafData? We need 7 palms * 9 leaves = 63. We can precompute count. But leafData built during palm creation. We can gather leafData first, then create leaves. But trunks also need top positions. Fine:
1. create island terrain, add to group.
2. build palm trunks and collect leafData.
3. create InstancedMesh with count leafData.length, set matrices and colors.
4. add to group.
This works. Need not add leaves before palm creation.

Need create trunk meshes before leaves. Good.
Could create `const leafData: LeafData[] = [];` then loop palm spots, create trunk, collect. After loop, create instanced mesh.
Need `leafMesh` accessible for update. Declare `let leaves: THREE.InstancedMesh;` then assign. But TypeScript strict maybe use `const leaves = ...` after data. For animation loop, need reference. Could create before loop. Good. Use `const leaves = new THREE.InstancedMesh(...)` after data. Then add. Fine.

Need update instance matrices in animation loop. Need leafData accessible. Good.

Need maybe store `leafAngles` etc. Good.

Let's design palm generation:
```
interface LeafData { base: THREE.Vector3; angle: number; tilt: number; scale: number; phase: number; }
const leafData: LeafData[] = [];
const palms = [
  {x: 5.5,z: 4.0}, ...
];
for (let p=0; p<palms.length; p++) {
  const spot = palms[p];
  const ground = islandHeight(spot.x, spot.z);
  const h = 4.8 + hash(p*7+3)*1.6;
  const leanAngle = hash(p*9+1) * Math.PI * 2;
  const lean = 0.7 + hash(p*5+2)*1.1;
  const leanX = Math.cos(leanAngle)*lean;
  const leanZ = Math.sin(leanAngle)*lean;
  const p0 = new THREE.Vector3(spot.x, ground, spot.z);
  const p1 = new THREE.Vector3(spot.x+leanX*0.25, ground+h*0.35, spot.z+leanZ*0.25);
  const p2 = new THREE.Vector3(spot.x+leanX*0.65, ground+h*0.7, spot.z+leanZ*0.65);
  const p3 = new THREE.Vector3(spot.x+leanX, ground+h, spot.z+leanZ);
  const curve = new THREE.CatmullRomCurve3([p0,p1,p2,p3]);
  const trunkGeo = new THREE.TubeGeometry(curve, 20, 0.16, 8, false);
  const trunk = new THREE.Mesh(trunkGeo, palmTrunkMaterial);
  trunk.castShadow = true; trunk.receiveShadow = true;
  islandGroup.add(trunk);
  const top = p3;
  // coconuts? maybe add sphere at top
  const crown = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), coconutMat);
  crown.position.copy(top).add(new THREE.Vector3(0,0.1,0));
  crown.castShadow=true; crown.receiveShadow=true;
  islandGroup.add(crown);
  // leaves
  const leafCount = 9;
  for (let i=0;i<leafCount;i++) {
    const angle = (i / leafCount) * Math.PI*2 + hash(p*17+i)*0.25;
    const tilt = -0.12 + hash(p*31+i)*0.28;
    const scale = 0.85 + hash(p*41+i)*0.35;
    leafData.push({
      base: new THREE.Vector3(top.x, top.y+0.15, top.z),
      angle,
      tilt,
      scale,
      phase: hash(p*53+i)*Math.PI*2
    });
  }
}
```
Need hash returns 0..1. Good. `p3` is top. Add crown sphere. It adds coconut center; nice.
Trunk radius 0.16. Tube at base y=ground, top. Good. At base, tube extends maybe below ground? Catmull curve start at ground; tube radius gives. fine.
Height h 4.8-6.4. Peak ground around 5-7; top height maybe 10-13 above water. Camera sees. Good. Palm leaves long.

Need leaf geometry. Base at crown. Geometry extends +X with length 3.4 and droop. If leaf tilt around Z positive, it raises. Use tilt range -0.1..0.2. Could be okay. But if geometry droops downward, leaves mostly droop. Palm leaves often arch. Good.
Need leaf material maybe two-sided. Use `alphaTest`? no.
Need maybe geometry has no UV. fine.

Need update matrices:
```
const tempObject = new THREE.Object3D();
const qY = new THREE.Quaternion();
const qZ = new THREE.Quaternion();
const axisY = new THREE.Vector3(0,1,0);
const axisZ = new THREE.Vector3(0,0,1);
function updateLeaves(t:number) {
  for (let i=0;i<leafData.length;i++) {
    const d = leafData[i];
    const sway = Math.sin(t*1.6 + d.phase)*0.10 + Math.sin(t*2.7 + d.phase*1.7)*0.04;
    const lift = Math.sin(t*1.2 + d.phase*0.8)*0.06;
    qY.setFromAxisAngle(axisY, d.angle + sway*0.5);
    qZ.setFromAxisAngle(axisZ, d.tilt + lift);
    qY.multiply(qZ); // rotation Y * Z? This applies qZ then qY? Quaternion multiply qY*qZ means rotate by qZ then qY? In Three, q.multiply(q2) = q * q2, applied q2 first? Actually for vectors, q * v * q^-1; (q1*q2) v = q1(q2 v q2^-1) q1^-1, so q2 first then q1. So qY.multiply(qZ) applies qZ then qY. Good. So local tilt around Z then azimuth around Y. Good.
    tempObject.position.copy(d.base);
    tempObject.position.y += Math.sin(t*1.8 + d.phase)*0.03;
    tempObject.quaternion.copy(qY);
    tempObject.scale.setScalar(d.scale);
    tempObject.updateMatrix();
    leaves.setMatrixAt(i, tempObject.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```
But using tempObject rotation/quaternion; updateMatrix uses position, quaternion, scale. Good. Need maybe `tempObject.updateMatrix()` after setting quaternion etc. Good.
Need qY and qZ reusable; qY.multiply(qZ) mutates qY. We set qY each iteration. Good.
Need no allocation.
Need initial matrices before first render. Call updateLeaves(0) after creating leaves. Then in loop call each frame. Good.
Need color per instance. Use setColorAt:
```
const leafColor = new THREE.Color();
for i:
 const hueShift = hash(i*3+1);
 leafColor.setHSL(0.28 + hueShift*0.06, 0.55, 0.35 + hash(i*7)*0.12);
 leaves.setColorAt(i, leafColor);
```
Need after setColorAt, `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;` But TypeScript: `instanceColor` property type `InstancedBufferAttribute | null`. Good. Use.
Need material color white. Good.

Need terrain group. Good.

Need rocks. Let's include maybe 8 rocks. Use same rock material. Positions at shore-ish. 
```
const rockMat = new THREE.MeshStandardMaterial({ color:0x6f6d66, roughness:0.95, metalness:0.0 });
const rockSpots = [[9,-9],[-10,4],[4,11],[-5,-11],[12,1],[-2,13]];
for ... {
 const g = islandHeight(x,z);
 if (g > -0.4) {
   const geo = new THREE.IcosahedronGeometry(1, 1);
   const rock = new THREE.Mesh(geo, rockMat);
   rock.scale.set(1.2 + hash(i)*0.8, 0.6 + hash(i+1)*0.7, 1.0 + hash(i+2)*0.6);
   rock.position.set(x, Math.max(g,0.1)+0.2, z);
   rock.rotation.set(hash(i+3)*Math.PI, hash(i+4)*Math.PI, hash(i+5)*Math.PI);
   rock.castShadow = true; rock.receiveShadow = true;
   islandGroup.add(rock);
 }
}
```
Could create multiple geometry? reuse. Good. Not necessary but nice. Keep code.

Need maybe add driftwood? no.

Need maybe add a couple of shrubs using instanced? no.

Need maybe boat materials. Good.

Need maybe add ocean foam near boat? no.

Need code structure:
1. imports
2. constants and helper functions (wave params, waveHeightAt, hash, smoothstep, islandHeight)
3. renderer, scene, camera
4. sky
5. sun + lights
6. ocean
7. island terrain + palms + leaves + rocks
8. boat
9. expose
10. animation loop + resize.

Need ensure compile. Let's write with explicit types where needed. Use `interface WaveParam`. Use `const` and functions. Strict.

Potential TypeScript issue: `THREE.Float32BufferAttribute` accepts number[] or Float32Array. Good.
`geometry.setAttribute('position', ...)` etc. Good.
`geometry.getAttribute('position') as THREE.BufferAttribute` compile. Good.
`geometry.computeVertexNormals()` returns void. Good.

Potential strict issue: Indexing skyUniforms by string. We define as `const skyUniforms = skyMaterial.uniforms;` skyMaterial is ShaderMaterial with uniform map. `skyUniforms.sunDir.value`? ShaderMaterial uniforms type `{ [uniform: string]: IUniform }`. Property access with dot works? Type has index signature, so dot access if no property? It may allow. Use bracket to be safe. `skyUniforms['uSunDir'].value.copy(...)`. Good.
Similarly oceanUniforms. We can use `oceanMaterial.uniforms['uTime'].value = waveTime;` instead of object. But oceanUniforms typed object literal; `oceanUniforms.uTime.value` is fine because inferred property. We'll use the object literal. For sky, use material uniforms.

Need `new THREE.ShaderMaterial` options. Good.

Need `const skyMaterial = new THREE.ShaderMaterial({...})`. Then `const skyUniforms = skyMaterial.uniforms;`. Good.

Need `skyMesh.renderOrder = -1;` Good.
Need `skyMesh.frustumCulled = false;` Since huge sphere and camera inside; if culled could disappear. Set false. Good.
Need `skyMesh.receiveShadow = false; skyMesh.castShadow=false;`.

Need camera far 2000, near 0.1. Good.

Potential issue: Sky sphere radius 500, ocean plane 400. Camera far 2000. Fine.

Need ocean mesh maybe `renderOrder = 0`, no.

Need maybe ocean material side FrontSide. Plane after rotate has normal up, but our shader ignores normal and vertex positions. FrontSide culling based on winding? Plane rotated -90 normal up? After rotation, plane vertices orientation maybe face up. Need ensure visible from above. PlaneGeometry originally front faces +Z. RotateX(-90) turns +Z to +Y? Let's compute normal (0,0,1) -> after -90 around X: y' = -z sin? Formula y' = y cosθ - z sinθ; θ=-90 cos0 sin=-1; y'=0 - 1*(-1)=1. z'= y sinθ+z cosθ=0. So normal +Y. FrontSide visible from above. Good.

Need ocean vertex shader `position.xz` after geometry rotate. Good.

Need boat deck/cabin. Good.

Need sun shadow camera. DirectionalLight shadow camera is orthographic; set `sun.shadow.camera.left = -45; ...` etc. Need updateProjectionMatrix? For shadow camera, setting properties then `sun.shadow.camera.updateProjectionMatrix()` maybe. Three updates on render? It uses camera projection matrix; if not updated, maybe not. Call `sun.shadow.camera.updateProjectionMatrix();`. Good.
Need shadow map size 2048x2048. Good.
Need `sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.05;`. Good.

Need maybe `sun.shadow.camera.far = 300;` and light position distance 80. If sun low, shadow camera near/far. Good.
Need `scene.add(sun.target);` target at origin. Good.

Need `renderer.shadowMap.enabled = true;` before adding? anytime. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));` on init.

Need maybe `document.body.style.backgroundColor = '#000';` no.

Need maybe `document.body.appendChild(renderer.domElement);` after style. Good.

Need maybe `renderer.domElement.style.width = '100%';`? setSize sets CSS. But body no margin. Fine.

Need if canvas size update. Good.

Need maybe use `window.addEventListener('resize', ...)`.

Need maybe `__ready` set after first render. Use `let hasRendered = false;` In loop after render:
```
if (!hasRendered) {
 (window as any).__ready = true;
 hasRendered = true;
}
```
Good.

Potential issue: `renderer.setAnimationLoop` callback may be invoked with time param; ignore. Good.

Need maybe test `__ocean.time()` returns time in seconds. We use `waveTime` accumulated delta. Should be seconds. Good.

Need maybe `heightAt` function returns same at t. Good.

Let's carefully write shader strings with backticks. Ensure no conflicting `${}`. Use plain.

Ocean vertex shader:
```
const oceanVertexShader = `
uniform float uTime;
varying vec3 vWorldPosition;
varying vec3 vNormalW;
varying float vHeight;

#define TWO_PI 6.283185307179586

void sampleWaves(vec2 p, out float h, out vec2 grad) {
  h = 0.0;
  grad = vec2(0.0);

  vec2 d1 = normalize(vec2(0.82, 0.57));
  float k1 = TWO_PI / 32.0;
  float ph1 = k1 * dot(d1, p) + uTime * 1.05 + 0.0;
  h += 0.42 * sin(ph1);
  grad += 0.42 * cos(ph1) * k1 * d1;

  vec2 d2 = normalize(vec2(-0.62, 0.78));
  float k2 = TWO_PI / 20.0;
  float ph2 = k2 * dot(d2, p) + uTime * 1.45 + 1.9;
  h += 0.28 * sin(ph2);
  grad += 0.28 * cos(ph2) * k2 * d2;

  vec2 d3 = normalize(vec2(0.95, -0.32));
  float k3 = TWO_PI / 13.0;
  float ph3 = k3 * dot(d3, p) + uTime * 1.95 + 4.1;
  h += 0.18 * sin(ph3);
  grad += 0.18 * cos(ph3) * k3 * d3;

  vec2 d4 = normalize(vec2(-0.25, -0.97));
  float k4 = TWO_PI / 9.0;
  float ph4 = k4 * dot(d4, p) + uTime * 2.55 + 2.6;
  h += 0.10 * sin(ph4);
  grad += 0.10 * cos(ph4) * k4 * d4;
}

void main() {
  vec2 p = position.xz;
  float h;
  vec2 grad;
  sampleWaves(p, h, grad);

  vec3 n = normalize(vec3(-grad.x, 1.0, -grad.y));
  vec4 world = modelMatrix * vec4(position.x, h, position.z, 1.0);
  vWorldPosition = world.xyz;
  vNormalW = normalize(mat3(modelMatrix) * n);
  vHeight = h;

  gl_Position = projectionMatrix * viewMatrix * world;
}
`;
```
Need `position` attribute available. Good.

Ocean fragment:
```
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSkyTop;
uniform vec3 uSkyHorizon;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uSunColor;
uniform vec3 uFoamColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorldPosition;
varying vec3 vNormalW;
varying float vHeight;

void main() {
  vec2 p = vWorldPosition.xz;
  vec3 normal = normalize(vNormalW);

  float d1 = sin(p.x * 2.7 + p.y * 1.9 + uTime * 2.2);
  float d2 = sin(p.x * 4.1 - p.y * 3.3 + uTime * 2.7);
  float d3 = sin(p.x * 1.3 + p.y * 3.7 - uTime * 1.8);
  normal = normalize(normal + vec3(-d1 * 0.035 - d2 * 0.018, 0.0, -d3 * 0.030));

  vec3 viewDir = normalize(cameraPosition - vWorldPosition);
  float fresnel = pow(1.0 - max(dot(normal, viewDir), 0.0), 4.0);

  vec3 reflectDir = reflect(-viewDir, normal);
  float skyAmount = clamp(reflectDir.y * 1.6 + 0.35, 0.0, 1.0);
  vec3 skyReflection = mix(uSkyHorizon, uSkyTop, skyAmount);

  vec3 halfDir = normalize(uSunDir + viewDir);
  float specular = pow(max(dot(normal, halfDir), 0.0), 220.0);
  float sunGlow = pow(max(dot(normal, uSunDir), 0.0), 8.0);

  float shoreDist = length(p);
  float shallow = 1.0 - smoothstep(16.0, 32.0, shoreDist);
  vec3 base = mix(uDeepColor, uShallowColor, shallow * 0.8);
  float crest = smoothstep(0.25, 0.9, vHeight);
  base = mix(base, uShallowColor, crest * 0.30);

  vec3 color = base;
  color = mix(color, skyReflection, fresnel * 0.68);
  color += uSunColor * (specular * 2.8 + sunGlow * 0.06);

  float foamPattern = 0.5 + 0.5 * sin(p.x * 1.9 + p.y * 1.4 + uTime * 2.1)
                          * sin(p.x * 3.7 - p.y * 2.6 - uTime * 1.6);
  float crestFoam = smoothstep(0.55, 0.95, vHeight) * (0.35 + 0.65 * foamPattern);
  float shoreBand = smoothstep(13.0, 16.0, shoreDist) * (1.0 - smoothstep(17.5, 24.0, shoreDist));
  float shoreFoam = shoreBand * (0.45 + 0.55 * foamPattern);
  float foam = clamp(crestFoam * 0.6 + shoreFoam * 0.8, 0.0, 1.0);
  color = mix(color, uFoamColor, foam * 0.65);

  float camDist = distance(cameraPosition, vWorldPosition);
  float fogFactor = smoothstep(uFogNear, uFogFar, camDist);
  color = mix(color, uFogColor, fogFactor);

  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `cameraPosition` available in fragment. Yes.

Potential shader compile issue: `smoothstep(0.55, 0.95, vHeight)` okay.
Need `reflectDir.y` maybe negative; clamp. Good.
Need `mix` with `uSunColor * (specular...)` okay.
Need fog after sun. good.
Need `#include` lines preceded by spaces okay.

Sky vertex:
```
const skyVertexShader = `
varying vec3 vDirection;
void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vDirection = normalize(worldPosition.xyz - cameraPosition);
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`;
```
If sky sphere centered origin and camera at 35,12,35, direction not exactly normalized position but fine. If camera moves? no.
Sky fragment:
```
varying vec3 vDirection;
uniform vec3 uSunDir;
uniform vec3 uZenith;
uniform vec3 uHorizon;
uniform vec3 uSunColor;
void main() {
  vec3 dir = normalize(vDirection);
  float height = clamp(dir.y, 0.0, 1.0);
  vec3 color = mix(uHorizon, uZenith, pow(height, 0.55));
  float sunDot = max(dot(dir, uSunDir), 0.0);
  color += uSunColor * pow(sunDot, 6.0) * 0.12;
  float disk = smoothstep(0.9994, 0.9998, sunDot);
  color = mix(color, uSunColor * 3.0, disk);
  float horizonBlend = smoothstep(-0.18, 0.02, dir.y);
  color = mix(uHorizon * 0.85, color, horizonBlend);
  gl_FragColor = vec4(color, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```
Need `uHorizon * 0.85` vector multiply scalar okay. `uSunColor * 3.0` okay.
Sun disk threshold maybe too hard. Fine.
Need maybe sun disk visible. Good.

Potential issue: `#include <colorspace_fragment>` uses `gl_FragColor` and `linearToOutputTexel`; okay.
Potential issue: Sky material `toneMapped` default true. Good.
Need maybe `skyMaterial.depthWrite=false`. Good.

Need maybe set `skyMesh.frustumCulled=false` and renderOrder -1. Good.

Need maybe no fog on sky. ShaderMaterial fog false default. Good.

Need maybe set `skyUniforms['uZenith'].value` etc. Need define uniforms as:
```
const skyMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uSunDir: { value: sunDirection.clone() },
    uZenith: { value: new THREE.Color(0x1c5f9e) },
    uHorizon: { value: new THREE.Color(0xc4e8f4) },
    uSunColor: { value: new THREE.Color(0xffe6b0) }
  },
  vertexShader: skyVertexShader,
  fragmentShader: skyFragmentShader,
  side: THREE.BackSide,
  depthWrite: false,
  fog: false
});
```
Strict: ShaderMaterialParameters has `fog?: boolean`. yes.

Need maybe `skyMaterial.toneMapped = true` default. Good.

Need maybe ocean material `fog: false`. Good.

Need maybe add `sun` before sky? no.

Need maybe `scene.add(skyMesh);` before/after. Fine.

Need maybe background color if sky not covering below horizon? Sky sphere covers all directions including below. Fine.

Need maybe islandGroup receiveShadow property. Set. Good.

Potential issue: Shadow camera covers island and boat. Light target origin. Boat at (12,14) distance 18.4. Orthographic bounds ±45 covers. Island. Good. But because light direction, shadow camera centered at target? DirectionalLightShadow camera position is light position, looking at target. Ortho bounds around target? Light camera frustum extends ±45 in view plane. Should cover. Good.

Need maybe directional light position from sunDirection * 80. If sun low (y=0.208), position y=16.6. Light target origin. Shadow camera near=1, far=250. Distance 80. Good.
But ortho shadow camera with left/right ±45, top/bottom ±45. It covers radius 45. Good.

Need maybe add `sun.shadow.camera.updateProjectionMatrix()` after setting. Good.
Need `sun.shadow.mapSize.width = 2048; height=2048`. use set. Good.

Need maybe set `sun.shadow.camera.near = 1; far = 220`. Good.

Need maybe use `sun.target.position.set(0,0,0); scene.add(sun.target);`. Good.

Need lights: 
```
const hemi = new THREE.HemisphereLight(0xbde5ff, 0x3c5d3a, 0.55);
scene.add(hemi);
const ambient = new THREE.AmbientLight(0xffffff, 0.12);
scene.add(ambient);
```
Maybe hemisphere intensity too low. Good. 
Sun intensity 3.2. Good.

Need maybe use physically correct? Three r155 uses physically correct by default? Directional intensity 3 maybe bright. Good.

Need maybe toneMappingExposure 0.85. Let's use 0.8.

Need boat hull material. Use `MeshStandardMaterial({ color: 0x9e3b2c, roughness: 0.45, metalness: 0.05 })`. Deck wood `0x8a5a32`. Cabin `0xe8dfc6`. Mast `0x5b3a22`. Sail `0xf4f0e6`, side DoubleSide. Flag red. 
Need maybe add a small dark stripe along hull? Could add a thin box or torus? Not necessary.
Hull maybe use `SphereGeometry(1, 32, 20)` scaled. Good. 
Need hull's bottom color? Could use one material. Maybe add a thin keel box below hull with dark material. But boat origin. Add `new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.5, 1.4), darkMat)` at y=-0.15,z=0. maybe. It will be underwater. Not visible. Skip.
Add a cabin and windows. Windows as small boxes on cabin sides:
```
const windowMat = new THREE.MeshStandardMaterial({color:0x1b2a33, roughness:0.2, metalness:0.1});
for side of [-1,1] {
 const win = new THREE.Mesh(new THREE.BoxGeometry(0.02,0.18,0.5), windowMat);
 win.position.set(0.41*side, 0.84, -0.15); ...
}
```
But if cabin width 0.8, sides at x ±0.4. Use thin boxes. Add. Nice. 
Need maybe deck railing? no.
Add mast and boom. Good.
Need sail mesh. Use custom triangle. Need `sailGeo.computeVertexNormals()`. Good.
Need flag maybe:
```
const flagGeo = new THREE.BufferGeometry();
flagGeo.setAttribute('position', new THREE.Float32BufferAttribute([0,0,0, 0,0.35,0, 0,0.18,0.55],3)); // triangle in yz plane? 
```
Could be small red flag at mast top. But optional. Maybe skip for simplicity. Add if easy.
Mast top at local y=3.55,z=0.35. Flag extends +z or -z. Place at (0,3.55,0.35). Triangle vertices local (0,0,0), (0,0.35,0), (0,0.18,0.55) in y-z plane? x=0. DoubleSide red. Nice. But flag casts shadow. Add.

Need boat group traverse cast/receive. Good.
Need maybe boat group position initial. After creation, set boat.position.set(12, 0.3, 14) maybe. In loop update. But first frame uses exact height. Fine.

Need maybe `boat.rotation.order = 'YXZ';` But three Euler.order property set. Good.

Need update boat:
```
const boatX = 12 + Math.sin(waveTime * 0.05) * 1.5;
const boatZ = 14 + Math.cos(waveTime * 0.04) * 1.5;
const boatYaw = 0.55 + Math.sin(waveTime * 0.03) * 0.08;
const hCenter = waveHeightAt(boatX, boatZ, waveTime);
boat.position.set(boatX, hCenter + 0.18, boatZ);
const fwdX = Math.sin(boatYaw), fwdZ = Math.cos(boatYaw);
const rightX = Math.cos(boatYaw), rightZ = -Math.sin(boatYaw);
const hFront = waveHeightAt(boatX + fwdX*2.0, boatZ + fwdZ*2.0, waveTime);
const hBack = waveHeightAt(boatX - fwdX*2.0, boatZ - fwdZ*2.0, waveTime);
const hRight = waveHeightAt(boatX + rightX*1.2, boatZ + rightZ*1.2, waveTime);
const hLeft = waveHeightAt(boatX - rightX*1.2, boatZ - rightZ*1.2, waveTime);
const pitch = -Math.atan2(hFront - hBack, 4.0);
const roll = Math.atan2(hRight - hLeft, 2.4);
boat.rotation.set(pitch, boatYaw, roll, 'YXZ');
```
Need `boat.rotation.set` signature (x,y,z,order?). In Three, Euler.set(x,y,z,order?: string) exists? Yes. TypeScript maybe `set(x: number, y: number, z: number, order?: EulerOrder): Euler`. `order` type `EulerOrder`. String literal 'YXZ' okay. Good.
Need maybe smoothing? no.
Need y = h + 0.18 exactly. Good.

Need if hFront etc. boat pitch/roll. Good.

Need leaves update after boat. Fine.
Need ocean uniform time update. Good.

Need maybe update sky? static. Good.
Need maybe sun position constant. Good.

Need maybe no orbit controls. Fine.

Need maybe renderer animation loop. Good.

Need maybe expose `__ocean` before animation. Good.

Potential issue: Wave height sum amplitude max 0.98. The requirement "crest-to-trough height about 0.5 to 2 units". Max theoretical 1.96, typical less. Good. "clearly visible" yes.
Maybe first wave amplitude 0.42 alone crest-to-trough 0.84. Good.

Need maybe ocean grid at 256 segments. PlaneGeometry(400,400,256,256) has 257*257 vertices and 131k triangles. Good. "at or below 256 x 256 segments" yes.

Need maybe shadows at 2048. yes.

Need maybe no external assets. yes.

Need maybe compile with tsc strict. Need check TypeScript types. Let's write code carefully.

Potential types:
- `const oceanUniforms = { uTime: {value: 0}, ... };` The object values have `THREE.Color` or number. ShaderMaterial uniforms type accepts. Good.
- `oceanUniforms.uTime.value = waveTime;` value inferred number. Good.
- `new THREE.ShaderMaterial({ uniforms: oceanUniforms, vertexShader: oceanVertexShader, ... })` uniforms type maybe `{ [uniform: string]: IUniform<any>; }`; our object properties values are `{ value: number }` etc. Structural type okay? `IUniform` has `value: any`. Our objects with specific value types are assignable? Type `{ value: number }` assignable to `IUniform<any>`? IUniform has `value: T`. With `any`, yes. Good.
- `THREE.PlaneGeometry(400,400,256,256)`.
- `THREE.BufferAttribute` cast. Good.
- `geometry.getAttribute('position') as THREE.BufferAttribute;`. Good.
- `const colors: number[] = [];` push r,g,b. Good.
- `new THREE.Float32BufferAttribute(colors, 3)` accepts ArrayLike<number>. Good.
- `pos.setY(i, h);` BufferAttribute. Good.
- `geometry.attributes.position.needsUpdate = true;` type maybe `BufferAttribute | InterleavedBufferAttribute`. has needsUpdate? InterleavedBufferAttribute has? Yes needsUpdate maybe. But access `geometry.attributes.position.needsUpdate = true` type could be union with InterleavedBufferAttribute, which has needsUpdate? I think yes. But to avoid, use `pos.needsUpdate = true` where pos is BufferAttribute. Good.
- `geometry.computeVertexNormals();`.
- `new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1.0, metalness: 0.0 })`. Good.
- `islandGroup.receiveShadow = true;` Does Object3D have? If type doesn't, compile error. Need verify. I think Object3D does NOT have castShadow/receiveShadow? Let's check memory: Three.js Object3D class properties. Looking at docs: Object3D has `.castShadow` and `.receiveShadow`? Actually I recall from three.d.ts:
```
class Object3D extends EventDispatcher<{added: ...}> {
  readonly isObject3D: true;
  readonly id: number;
  uuid: string;
  name: string;
  type: string;
  parent: Object3D | null;
  children: Object3D[];
  up: Vector3;
  readonly position: Vector3;
  readonly rotation: Euler;
  readonly quaternion: Quaternion;
  readonly scale: Vector3;
  readonly matrix: Matrix4;
  readonly matrixWorld: Matrix4;
  matrixAutoUpdate: boolean;
  matrixWorldAutoUpdate: boolean;
  matrixWorldNeedsUpdate: boolean;
  readonly layers: Layers;
  visible: boolean;
  castShadow: boolean;
  receiveShadow: boolean;
  frustumCulled: boolean;
  renderOrder: number;
  ...
}
```
I think yes, Object3D has castShadow/receiveShadow. Good. Use.

- `leafMesh.setColorAt(i, leafColor);` exists on InstancedMesh. Good.
- `leafMesh.instanceColor` type `InstancedBufferAttribute | null`. `if (leafMesh.instanceColor) leafMesh.instanceColor.needsUpdate = true;`. Good.
- `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);`. Good.
- `THREE.DynamicDrawUsage` constant. Good.
- `leafMesh.instanceMatrix.needsUpdate = true;`. Good.
- `tempObject.quaternion.copy(qY);` Good.
- `qY.multiply(qZ);` Good.
- `new THREE.Quaternion().setFromAxisAngle` returns Quaternion. Good.
- `new THREE.Vector3(0,1,0)` axis. Good.
- `Math.hypot` ES2015. tsc target? Usually. Fine.
- `window.devicePixelRatio` exists. Good.
- `(window as any).__scene = scene;` Good.
- `renderer.setAnimationLoop(() => { ... });` TypeScript signature expects `XRFrameRequestCallback | null`? Actually `setAnimationLoop(callback: XRFrameRequestCallback | null)`. Passing `() => {}` should be compatible? XRFrameRequestCallback has `(time: number, frame: XRFrame) => void`. A function with no params is assignable to one with params? In TS strictFunctionTypes, a function with fewer parameters is assignable to a function with more parameters. Yes. Good.
- `renderer.setAnimationLoop(() => { ... });` okay.
- `clock.getDelta()` returns number. Good.
- `renderer.render(scene, camera);`.
- `new THREE.Fog(fogColor.getHex(), 75, 270)` maybe. Good.

Need maybe `sun.shadow.camera` type is OrthographicCamera? DirectionalLightShadow.camera typed OrthographicCamera. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048)`. Vector2. Good.

Need maybe `const sunDirection = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(78), THREE.MathUtils.degToRad(225));` Good. `setFromSphericalCoords` returns Vector3. Good.

Need maybe set ocean uSunDir to clone. Good.

Need maybe `sun.position.copy(sunDirection).multiplyScalar(80);` Good.

Need maybe shadow camera update. Good.

Need maybe terrain height at boat? Not needed.
Need maybe `islandHeight` uses Math.atan2. Good.

Let's think about shader colorspace chunks. The custom shader uses `gl_FragColor`. In WebGL2 with three, the prefix defines `pc_fragColor`? Three's shader chunks use gl_FragColor for WebGL1? Since WebGL2, they use `gl_FragColor`? Three has `#define gl_FragColor pc_fragColor` for WebGL2? Actually Three.js shaders use `gl_FragColor` and the renderer defines? In r152, `WebGLProgram` prefix for fragment includes `#define gl_FragColor pc_fragColor`? Let's recall: For WebGL2, Three.js uses `out highp vec4 pc_fragColor;` and defines `#define gl_FragColor pc_fragColor` to maintain compatibility. So our `gl_FragColor` works. Good.

Need maybe `#include <tonemapping_fragment>` after gl_FragColor. Works.

Potential issue: `smoothstep` edge0 > edge1? In ocean we use `1.0 - smoothstep(17.5,24.0, shoreDist)` edge0<edge1 fine. `smoothstep(13,16)` fine. Good.
Sky `smoothstep(-0.18,0.02,dir.y)` fine.

Need maybe sun dot threshold uses `smoothstep(0.9994,0.9998,sunDot)` edge0<edge1. Good.

Need maybe sun disk size too small? Dot threshold 0.9994 corresponds angle acos(0.9994)=0.0346 rad=2°. Disk radius 2°, okay. Sun visible. Good.

Need maybe sky horizon color with tone mapping. Good.

Potential issue: The sun direction is normalized from spherical. Good.

Need maybe if sky sphere centered origin and camera inside, `vDirection = normalize(worldPosition - cameraPosition)`. Since worldPosition on sphere at radius 500 centered origin, camera offset 50, direction not exactly normalized position, but fine. The sun disk position determined by direction from camera to sky vertex. For a sphere centered origin, the set of directions covers all directions. Sun direction uniform; dot with direction. Good. It will show at correct direction.

Need maybe sky sphere vertices at distance 500 but camera far 2000. Fine.

Need maybe depthTest true; sky drawn behind ocean. Good. If ocean is 400 size and sky sphere radius 500, ocean edge at 200 from origin; sky at 500. Depth. Good. If camera at (35,12,35), distance to sky ~ 465-535. Far. Good.
Need no background color. Fine.

Need maybe ocean far edge fog blends to horizon. Fog far 270, ocean edge 200 away from origin, distance from camera maybe 250. Enough. Good.

Need maybe ocean material `side: THREE.FrontSide`. Good.

Potential issue: The ocean plane is 400x400 centered origin, camera at 35,35. The far edge at z=-200 etc. Fog near 75 far 270. Good.

Need maybe island terrain plane 52x52 rotated, at y heights. It is opaque. Good.
Need maybe terrain normals. Good.

Need maybe terrain material `flatShading: false`. Good.
Need maybe terrain `side: THREE.DoubleSide`? Not needed. Underwater backface no.
Need maybe island receives shadows. Good.

Need maybe palms at positions. Let's verify ground heights:
palm positions choose:
```
const palmSpots: Array<[number, number]> = [
  [5.5, 4.0], [-7.0, 4.5], [1.5, -7.5], [-5.0, -5.0], [9.0, -3.0], [-10.0, -1.0], [3.0, 8.0]
];
```
Check [3,8] r=8.54, base=10*exp(-73/100)-1=4.81-1=3.81, good. All ground >2.5. Good. Palms height 4.8-6.4 -> tops 8-12 above water. Island peak 9.5. Some palms may be taller than peak. Fine. Camera view. 
Need palm tree bases on terrain. Good.

Need maybe create leaf data count 7*9=63. At least 30. Good.

Need maybe `LeafData` interface and arrays. Good.

Need maybe hash function. 
```
function hash(n: number): number {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
}
```
Values 0..1. Good.

Need maybe random for rocks. Good.

Need maybe color variation for terrain. Use hash? Could use Math.sin. Good.

Need maybe add rocks after palms. Fine.
Need maybe rocks at positions some underwater? We can filter. Use positions around island:
```
const rockSpots: Array<[number, number]> = [[8,-10],[-11,4],[5,11],[-6,-11],[11,1],[-2,13]];
```
Some radius >12. [11,1] r=11, ground ~? 10*exp(-121/100)-1=2.98-1=1.98, above. [-2,13] r=13.15, base=10*exp(-1.73)-1=1.77-1=0.77, above. Good. [8,-10] r=12.8, ground ~0.9. Fine. Rocks on shore. Good.
Use `if (g > -0.3)`. Good.

Need maybe boat location [12,14] near [11,1]? no.

Need maybe create rock geometry once. `const rockGeo = new THREE.IcosahedronGeometry(1, 1);` reuse. Scale per mesh. Good.
Need rocks cast/receive. Good.

Need maybe palm trunk material, leaf material, rock material, terrain material. Good.

Need maybe set `islandGroup.name = 'island'`. Good.

Need maybe leaf mesh name. Good.

Need maybe boat group name. Good.

Need maybe ocean mesh name. Good.

Need maybe lights. Good.

Potential issue: The ocean shader `vHeight` for foam uses height at vertices. In fragment interpolated. Good.
Need maybe `vHeight` at vertices beyond max 0.98. Foam threshold 0.55. Good.

Need maybe wave crests "clearly visible". Ocean normal and shading. Good.

Need maybe specular highlight from sun. Good. But if sun direction and view, sun reflection maybe no specular because normal? The sun is in front-left, camera look direction; reflection could be visible. Fine.

Need maybe fresnel at grazing. Good.

Need maybe water deep/shallow. Good.

Need maybe foam near shore. Good.

Need maybe sky reflection. Good.

Need maybe "sum of at least 3 directional waves with different directions, wavelengths, speeds". We have 4. Good.

Need maybe expose heightAt/time. Good.

Need maybe boat pitch/roll. Good.

Need maybe boat y exact. Good.

Need maybe boat "staying within 25 units of origin". drift small. Good.
Need maybe boat every frame height follows water. yes.

Need maybe boat meshes cast shadows. traverse. Good.

Need maybe island receives shadows. terrain and group. Good.

Need maybe leaves update every frame. yes.

Need maybe camera exact. yes. 
Need maybe no OrbitControls. The prompt says "keep this view (OrbitControls are allowed if they start there and do not move by themselves)." Not using is fine.

Need maybe `__ready` after first frame. yes.

Need maybe renderer size. yes.

Need maybe no other HTML. yes.

Need maybe "Realistic good-looking 3D scene". We can add subtle sun glow. Good.

Could add atmospheric fog to sky too? no.

Potential issue with shadow map and sky: sky material depthWrite false, but it may still cast? no.

Potential issue: The ocean ShaderMaterial doesn't receive shadows from island/boat. Not required. It might look less realistic, but okay.

Potential issue: The boat hull may not be visible if water opaque? It floats. Hull below water hidden by ocean? Ocean is opaque; the submerged hull is hidden, as expected. The visible top is above. Good.

Potential issue: The island underwater slopes are hidden by opaque ocean. Good.

Need maybe ocean not transparent, so water surface covers island where below. Good.
Need maybe island shore intersects waves. Good.

Need maybe wave time starts at 0 and boat at waveHeight 0? Fine.

Need maybe `__ocean.heightAt` return sum of sines at t; shader uses same wave parameters. Need ensure normalized dir values match. In shader we use `normalize(vec2(0.82,0.57))`; in JS we can set dirX=0.82 dirZ=0.57 and normalize. Good. Same. For wave2 etc. Good.
Need maybe k values: shader uses TWO_PI/32.0 etc. JS use 2*Math.PI/32. Good.
Phases: same. Good.
Omega: same. Good.
Amplitude: same. Good.

Need maybe define wave params with wavelengths and omega. Good.

Let's write wave params:
```
interface WaveParam {
  amp: number;
  dirX: number;
  dirZ: number;
  k: number;
  omega: number;
  phase: number;
}
const waveParams: WaveParam[] = [
  { amp: 0.42, dirX: 0.82, dirZ: 0.57, k: TWO_PI / 32, omega: 1.05, phase: 0.0 },
...
];
for (const w of waveParams) {
  const len = Math.hypot(w.dirX, w.dirZ);
  w.dirX /= len; w.dirZ /= len;
}
```
Need `TWO_PI` constant. Define `const TWO_PI = Math.PI * 2;`. Good.

Need `waveHeightAt`: 
```
function waveHeightAt(x:number,z:number,t:number):number {
 let h=0;
 for (let i=0;i<waveParams.length;i++) {
  const w = waveParams[i];
  h += w.amp * Math.sin(w.k * (w.dirX*x + w.dirZ*z) + w.omega*t + w.phase);
 }
 return h;
}
```
Good.

Need maybe use `waveParams` in shader? no.

Need maybe `__ocean.time` returns waveTime. Good.

Need maybe `waveTime` defined before animation. Good.

Need maybe if heightAt called before first frame? waveTime 0. Good.

Need maybe update `oceanUniforms.uTime.value` with waveTime. Good.

Need maybe boat update after waveTime increment. Good.

Need maybe use `const delta = Math.min(clock.getDelta(), 0.05);`. This caps but if testing after 5 seconds, waveTime not real elapsed. They may test time() matching heightAt; not actual wall time. Fine. But "motion uses delta/elapsed time" yes. Could use `clock.getElapsedTime()` for waveTime instead of accumulating? If clamp, time pauses under lag. Better use elapsedTime for exact wall time? But need shader and heightAt same. Use `const elapsed = clock.getElapsedTime();` But if using getElapsedTime, getDelta also updates? Clock.getElapsedTime calls getDelta internally? Let's recall THREE.Clock: `getElapsedTime()` returns elapsedTime + getDelta? Actually it calls `this.getDelta()`? In Three, `getElapsedTime()` returns `this.elapsedTime + this.getDelta()`, maybe. Using both can cause weird. Better use `clock.getDelta()` accumulate. Fine.
Could use `performance.now()/1000` for waveTime; but need delta? We can use delta for leaves? Motion uses elapsed. Use `waveTime += Math.min(delta, 0.05)`. Good.

Need maybe if first frame delta large, set small. Good.

Need maybe update `oceanUniforms.uTime.value = waveTime;`. Good.

Need maybe update leaves with waveTime. Good.

Need maybe `renderer.render` after updates. Good.

Need maybe `__ready` after render. Good.

Need maybe initial update leaves before loop. Good.

Need maybe initial boat position before loop? Not necessary but if renderer first frame after loop updates. Fine.

Need maybe add boat to scene before. Good.

Need maybe set `boat.position` initial at (12,0.3,14) to avoid weird before first frame? Loop sets. Good.

Need maybe initialize leaves matrices before first render. Loop first does update. Good.

Need maybe no issue with `renderer.setAnimationLoop` if window not loaded? Script at end? The file run in browser after body. Since body no other HTML, okay. Append canvas. Good.

Need maybe `document.body.style.margin = '0'; document.body.style.overflow = 'hidden';`. Good.

Need maybe `renderer.domElement.style.display = 'block';`. Good.

Need maybe add `touch-action`? no.

Need maybe set `renderer.setClearColor(0x000000, 1);` not needed. Sky covers. But if sky rendering behind, clear color black could show if something. Use `renderer.setClearColor(0x9ac9e6, 1)` perhaps. But sky covers. Fine. Not necessary.
Could set scene.background = fogColor? But sky mesh covers. If scene.background set, renderer clears to color but then sky. Fine. Use no background.

Need maybe "visible sun position" - our sun disk in sky shader. Good.

Need maybe add sun glow? yes.

Now check compile issues with `THREE.Fog` constructor and Color. Use `scene.fog = new THREE.Fog(fogColor.getHex(), 75, 280);`. Type `getHex()` returns number. Good. The fog color in shader uniform uses `fogColor` object. But fog color converted sRGB? For scene fog, color is Color. For shader, we use `uFogColor` Color maybe interpreted linear? Actually THREE.Color values are in linear working space if ColorManagement enabled? `new THREE.Color(0x...)` converts sRGB to linear? In r152, Color stores linear? It has `setHex` with colorSpace? Hmm. For ShaderMaterial uniforms, passing Color directly, Three uploads its RGB as linear? Three's Color values are linear-sRGB working. Built-in materials use linear. Our shader uses it then tone maps and colorspace. Good. For `THREE.Fog`, `new THREE.Fog(fogColor.getHex())` constructs a Color from hex again. Might be slightly different. Better `new THREE.Fog(fogColor, 75, 280)` if type accepts. Let's check Fog constructor type: `constructor(color: ColorRepresentation, near?: number, far?: number)`. Color is a ColorRepresentation? In Three types, `ColorRepresentation = Color | string | number`. Yes. So `new THREE.Fog(fogColor, 75, 280)`. Good. But maybe `getHex()` easier. To keep exact, use `new THREE.Fog(fogColor, 75, 280)`. Good.

Need maybe color uniforms: `uSkyHorizon: { value: new THREE.Color(0xc4e8f4) }`. Good.

Need maybe `uFogColor` share same Color object as fogColor? If we pass `{ value: fogColor }`, then if later? constant. Fine.

Need maybe `uSkyTop` etc. Good.

Need maybe ocean uses `uSunDir` clone. Good.

Need maybe sky material `uSunDir` clone. Good.

Need maybe sun light color `0xffd9a0`. Good.

Need maybe hemisphere sky color `0xbfe9ff`, ground `0x4b5a3f`, intensity 0.55. Good.

Need maybe ambient 0xffffff 0.08. Good.

Need maybe exposure 0.9. Let's choose 0.85. Good.

Potential issue: Sun intensity 3.0 with ACES 0.85 may be bright but okay. Boat. 
Need maybe island terrain color too dark? Vertex colors with standard material and sun. Good.

Need maybe ocean shader color intensities. Deep color 0x063b6b. With tone mapping. Good. Shallow 0x2fb7a8. Sun spec. Good.

Need maybe sky colors. Good.

Let's think about boat orientation and yaw. Boat at (12,14) with yaw ~0.55 rad (local +Z points roughly +x? sin .55=0.52, cos=.85, so forward towards +x,+z, away from origin? Actually from boat to origin is (-12,-14). The boat could face toward origin if yaw ~? local +Z direction (0.52,0.85) points away. Fine. Maybe face toward island: yaw = atan2(-boatX, -boatZ) ≈ atan2(-12,-14)= -2.43 rad (or 3.85). But then pitch/roll sampling. For visual, boat side view maybe. If boat faces away, camera sees stern. Might be okay. If facing island, camera sees side? Camera at (35,35), boat at (12,14). Direction from camera to boat = (-23,-21) roughly. If boat forward toward island = (-0.65,-0.76), then boat is moving away from camera, we see stern. If yaw pointing along -x? We want camera see broadside maybe. Set yaw such that boat local +Z points roughly perpendicular to camera view. Camera from boat to camera = (23,21) direction (0.74,0.68). To see side, boat forward should be perpendicular: e.g., (0.68,-0.74) or (-0.68,0.74). Use yaw = atan2(fwdX, fwdZ). Maybe yaw = 2.4 rad? sin 2.4=0.675, cos=-0.737 -> forward (0.675,-0.737). That's perpendicular to camera direction (0.74,0.68) dot ~0.5? Wait dot =0.675*0.74 + (-0.737)*0.68 =0.499-0.501≈0. Good broadside. So yaw ~2.4 rad. But boat drift, okay. Use baseYaw = 2.4. Then front sample direction (0.675,-0.737); boat at (12,14) front toward (13.35,12.5), back (10.65,15.5). Good. The camera sees side. Great.
But sun from (-.69,.2,-.69) lights side. Fine.
Use `boatYaw = 2.4 + Math.sin(waveTime * 0.03) * 0.08`. Good.
Need the boat position drift: x = 12 + sin(t*0.045)*1.5; z=14 + cos(t*0.037)*1.5. At t=0 z=15.5, not exactly 14. Requirement "floating at about (12,0,14)". 15.5 is about. Could use `Math.cos(t*0.037) - 1`? That makes z start 14 but drift negative. Use `z = 14 + Math.sin(t*0.037 + Math.PI/2? cos =1)`. To start at 14, use `z = 14 + (Math.cos(waveTime*0.037)-1)*1.5`, range 14 to 11. Or `z = 14 + Math.sin(waveTime*0.037)*1.5` starts 14, range 12.5-15.5. Use sin for z. x = 12 + Math.sin(waveTime*0.045)*1.5 starts 12. Good. Both start at (12,14). Great. Boat drift within.
`boatX = 12 + Math.sin(waveTime*0.045)*1.5; boatZ = 14 + Math.sin(waveTime*0.037 + 0.6)*1.5?` At t=0 z=14+0.846? Better start exactly 14 using sin no phase. Both sin: x=12+sin(t*.045)*1.5, z=14+sin(t*.037)*1.5. Start (12,14). Good. Drift max 13.5,15.5. Distance ~20.5. Good.

Need y exactly h + 0.18. Good.

Need boat group position at x,z. Good.

Need maybe boat yaw relative to forward. good.

Need maybe pitch sign. Let's verify pitch with rotation order YXZ. `boat.rotation.set(pitch, yaw, roll, 'YXZ')`. In Three, Euler order 'YXZ' means rotation matrix = R_y * R_x * R_z? Actually if order YXZ, the rotations are applied X, then Z, then Y? Let's recall Euler order string indicates order of intrinsic rotations? The matrix is computed as R_x * R_y * R_z maybe? Hmm. Three's Euler `order` is the order in which rotations are applied to the object: e.g., 'XYZ' means rotate around X, then Y, then Z? The matrix is `makeRotationFromEuler` with if order === 'XYZ' then te[0] = c2*c3 etc. It results R_x * R_y * R_z? Not sure. But pitch and roll small, yaw dominant. Sign maybe okay. 
For local +Z after rotation with yaw 2.4 and pitch negative if front higher. With order YXZ, pitch applied around local X? It should. Good enough.

Need maybe `boat.rotation.set(pitch, boatYaw, roll, 'YXZ')` every frame. Good.

Need maybe update leaves. Good.

Need maybe update ocean time. Good.

Need maybe if `__ocean.time()` after render returns waveTime used. yes.

Potential issue: The `water` shader uses `cameraPosition` which is a uniform automatically available? Let's verify strongly. In Three.js ShaderMaterial, WebGLProgram prefixes built-in uniforms:
```
uniform mat4 modelMatrix;
uniform mat4 modelViewMatrix;
uniform mat4 projectionMatrix;
uniform mat4 viewMatrix;
uniform mat3 normalMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
Yes for vertex. For fragment, it includes:
```
uniform mat4 viewMatrix;
uniform vec3 cameraPosition;
uniform bool isOrthographic;
```
I think yes. Good.

Potential issue: `modelMatrix` and `viewMatrix` available in vertex. yes.
Sky vertex uses cameraPosition in vertex. Available. Good.

Potential issue: `#include <tonemapping_fragment>` in ShaderMaterial may not include if material.toneMapped true? It does. But if not, compile error `toneMapping` not defined? Let's reason. WebGLProgram builds prefixFragment for ShaderMaterial:
```
prefixFragment = [
  customExtensions,
  generatePrecision(...),
  '#define SHADER_TYPE ' + parameters.shaderType,
  '#define SHADER_NAME ' + parameters.shaderName,
  customDefines,
  parameters.useFog && parameters.fog ? '#define USE_FOG' : '',
  ...
  parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
  parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
  parameters.toneMapping !== NoToneMapping ? getToneMappingFunction('toneMapping', parameters.toneMapping) : '',
  ...
].filter(...).join('\n');
```
So the function `toneMapping` exists if renderer toneMapping not NoToneMapping. Since we set ACES, yes. Good.
`colorspace_fragment` uses `linearToOutputTexel` defined by `getTexelEncodingFunction` in prefix. Yes.
If no tone mapping (NoToneMapping) but include chunk, it defines `vec3 toneMapping(vec3 color) { return color; }`? For NoToneMapping maybe not. But we set ACES. Good.
If testing with WebGL renderer? yes.

Need maybe `ShaderMaterial` fragment includes `#include <colorspace_fragment>` but `gl_FragColor` maybe not converted if `outputColorSpace`? fine.

Potential issue: `scene.fog` and sky/ ocean custom; scene fog applies to materials with fog true. Terrain, boat etc. default. Good.

Need maybe `skyMaterial.fog=false`, ocean false. Good.

Need maybe sun light and sky direction. Good.

Need maybe no external assets. Good.

Let's also consider adding a simple boat wake or reflection? Not necessary. But "game-like" maybe add sun glint and foam. Good.

Could add a few birds as simple V shapes? no.

Potential issue: The ocean shader's `shoreDist` uses length of world position. Since ocean plane centered origin. Good. Shore foam ring around island. Good.

Need maybe shallow color near island based on distance. Good.

Need maybe foam near crests uses vHeight. Good.

Need maybe waves clear. Good.

Need maybe water surface 400x400. yes.

Need maybe island height field plane 52x52 has below-water vertices. Some below ocean but ocean hides. Good.

Need maybe terrain edge at plane boundary maybe above water? At corners radius ~36.8, height base negative ~-1, plus inland bumps ~0. So below. Good. No floating edges. Good.

Need maybe island "about 30 to 50 across" - our plane 52 across, waterline 30. Good.

Need maybe peak 5-15. Our center ~9. Good.

Need maybe sand near water and grass/rock higher. Vertex colors. Good.

Need maybe palms at least 5. 7. Good.

Need maybe all leaves one InstancedMesh >=30. 63. Good.

Need maybe sway in wind updating matrices each frame. yes.

Need maybe expose __leaves. yes.

Need maybe island group receives shadows. yes.

Need maybe DirectionalLight matching sky sun. yes.
Need maybe shadows cover island + boat. yes.
Need maybe hemisphere/ambient fill. yes.
Need maybe scene.fog. yes.
Need maybe ACES tone mapping, sRGB output. yes.

Need maybe camera pos exactly. yes.
Need maybe no auto orbit. yes.

Need maybe mid-range performance. 256 grid 131k triangles, 2048 shadow. Fine. Instanced leaves. Good.

Let's write final code. Ensure code block only. No extra text.

Need decide if use `const boat = new THREE.Group()` and add. Good.
Need maybe add a `waterline` group offset? The boat group origin at water. Mesh positions local. Good.
Need boat y = heightAt + 0.18. The hull center y=0.14, hull bottom = center -0.5 = -0.36 relative group. Water at group y-0.18 (if group y = h+0.18). Hull bottom relative water = groupY + (-0.36) - h = 0.18 -0.36 = -0.18 below water. Good. Deck at 0.52. Nice.
Need maybe boat group initial position y=0.18? set. Fine.

Let's craft boat geometry code:
```
function createBoat(): THREE.Group {
  const boat = new THREE.Group();
  boat.name = 'boat';

  const hullMat = new THREE.MeshStandardMaterial({ color: 0x9e3b2c, roughness: 0.42, metalness: 0.08 });
  const hull = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 18), hullMat);
  hull.scale.set(0.82, 0.5, 1.95);
  hull.position.y = 0.14;
  boat.add(hull);

  const deckMat = new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.75 });
  const deck = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.12, 3.1), deckMat);
  deck.position.set(0, 0.5, 0);
  boat.add(deck);

  const cabinMat = new THREE.MeshStandardMaterial({ color: 0xe8dfc8, roughness: 0.5 });
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.45, 1.0), cabinMat);
  cabin.position.set(0, 0.78, -0.35);
  boat.add(cabin);

  const windowMat = new THREE.MeshStandardMaterial({ color: 0x182a32, roughness: 0.2, metalness: 0.25 });
  for (const side of [-1, 1]) {
    const win = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.16, 0.45), windowMat);
    win.position.set(side * 0.4, 0.82, -0.35);
    boat.add(win);
  }

  const mastMat = new THREE.MeshStandardMaterial({ color: 0x5b3a22, roughness: 0.8 });
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.07, 3.3, 10), mastMat);
  mast.position.set(0, 2.0, 0.35);
  boat.add(mast);

  const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.9, 8), mastMat);
  boom.rotation.x = Math.PI / 2;
  boom.position.set(0, 1.1, -0.55);
  boat.add(boom);

  const sailMat = new THREE.MeshStandardMaterial({ color: 0xf6f1e4, roughness: 0.65, metalness: 0.0, side: THREE.DoubleSide });
  const sailGeo = new THREE.BufferGeometry();
  const sailVerts = new Float32Array([
    0, 0.0, 0,
    0, 2.95, 0,
    0, 0.15, -1.85
  ]);
  sailGeo.setAttribute('position', new THREE.BufferAttribute(sailVerts, 3));
  sailGeo.setIndex([0, 2, 1]);
  sailGeo.computeVertexNormals();
  const sail = new THREE.Mesh(sailGeo, sailMat);
  sail.position.set(0, 0.62, 0.35);
  boat.add(sail);

  // jib
  const jibGeo = new THREE.BufferGeometry();
  jibGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
    0, 0.0, 0,
    0, 2.4, 0,
    0, 0.1, 1.25
  ]), 3));
  jibGeo.setIndex([0, 1, 2]);
  jibGeo.computeVertexNormals();
  const jib = new THREE.Mesh(jibGeo, sailMat);
  jib.position.set(0, 1.05, 0.35);
  boat.add(jib);

  // flag
  const flagGeo = new THREE.BufferGeometry();
  flagGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
    0, 0, 0,
    0, 0.28, 0,
    0, 0.14, 0.5
  ]), 3));
  flagGeo.setIndex([0, 2, 1]);
  flagGeo.computeVertexNormals();
  const flagMat = new THREE.MeshStandardMaterial({ color: 0xc7352f, roughness: 0.7, side: THREE.DoubleSide });
  const flag = new THREE.Mesh(flagGeo, flagMat);
  flag.position.set(0, 3.45, 0.35);
  boat.add(flag);

  boat.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) {
      child.castShadow = true;
      child.receiveShadow = true;
    }
  });
  return boat;
}
```
Need check `child.castShadow` type: child is Object3D, has. Good. `(child as THREE.Mesh).isMesh` to only mesh but child castShadow also. Use `if ((child as THREE.Mesh).isMesh)`. Good.
Need sail index orientation maybe front face not important DoubleSide. Good.
Need boat hull sphere top. Good.
Need jib: jib at z=0.35 extends +z 1.25, bow. Nice. But the mast is at z=0.35, jib extends forward +z. Good.
Need flag position. Good.

Need maybe shadow cast for sail double-sided. Good.

Need maybe deck box inside hull? okay.

Need maybe boat group added to scene. Good.

Need maybe initial boat rotation yaw set in loop. Good.

Need maybe `boat.position.set(12, 0.18, 14)` before loop. Good.

Need maybe `boat.rotation.order = 'YXZ';` before loop. Good.

Need maybe set `boat.position` in loop exact. Good.

Potential issue: `boat.traverse` child is `Object3D`; setting `child.castShadow` works if property exists. Good.

Need maybe define `islandGroup` and set `receiveShadow=true`. Good.

Need maybe `terrainMesh.receiveShadow = true; terrainMesh.castShadow = true;` Good.

Need maybe `terrainMesh.material` vertex colors. Good.

Need maybe `terrainMesh.geometry` colors. Good.

Need maybe add rocks and palms. Good.

Need maybe create rock geometry before loop. Good.

Need maybe `islandGroup.add(rock)`. Good.

Need maybe palm trunk tube geometry. Good.

Need maybe `new THREE.TubeGeometry(curve, 20, 0.16, 8, false);` TypeScript. Good.
Need maybe curve `CatmullRomCurve3` points. Good.

Need maybe `const top = new THREE.Vector3(...)` and use for leaf base. Good.
Need maybe crown sphere. Good.

Need maybe `leafData.length` 63. Good.
Need maybe create leaf mesh after. Good.

Need maybe `leafGeometry` created. Good.

Need maybe `leafGeometry` normals computed. Good. But since material DoubleSide, okay.

Need maybe instance colors. Use `leafMesh.setColorAt`. After set, `if (leafMesh.instanceColor) leafMesh.instanceColor.needsUpdate = true;`. Good.

Need maybe `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);`. Good.

Need maybe `leafMesh.frustumCulled = false;`. Good.

Need maybe `leafMesh.castShadow = true; leafMesh.receiveShadow = true;`. Good.

Need maybe update leaves function. Good.

Need maybe define `const leafDummy = new THREE.Object3D();` outside. Good.
Need maybe `leafQuatY`, `leafQuatZ`. Good.
Need maybe `axisY`, `axisZ`. Good.

Need maybe in updateLeaves, tempObject `position.copy(d.base); position.y += ...`. Good.
Need maybe `tempObject.quaternion.copy(qY);`. But tempObject might have rotation set from previous? quaternion copy overrides. Good.
Need maybe `tempObject.scale.setScalar(d.scale);` Good.
Need maybe `tempObject.updateMatrix();` Good.
Need maybe `leafMesh.setMatrixAt(i, tempObject.matrix);`. Good.

Need maybe before first render, call `updateLeafMatrices(0);` after creating leafMesh. Good.

Need maybe if leaves count maybe 0? no.

Need maybe `leafMesh.instanceMatrix.needsUpdate = true;` inside update. Good.

Need maybe `leaves` const used in setup and loop. Good.

Need maybe no other instanced leaves. Good.

Need maybe define `hash` before use. Good.

Potential issue: `islandHeight` uses `warpedR` and noise. Need ensure height at palm spots >0. We'll trust. Maybe test manually? Could compute roughly. Fine.
Could add `return Math.max(base + bumps, -2.0);`? Not needed. But maybe to keep below water not too deep. Terrain plane edges around -1. Good. If noise adds, still negative. Fine.

Need maybe terrain at boat position -0.7, ocean hides. Good.

Need maybe palm spots ground >1.5. Let's check [3,8]: r=8.54, angle=1.21, warped = 8.54 +1.1*sin(3.63+0.4? Wait angle*3+0.4 = 3.63+0.4=4.03 sin=-0.78 => -0.86; angle*5-0.8=6.05-0.8=5.25 sin=-0.86*0.6=-0.52; warped=7.16. base=10*exp(-51.3/100)-1=10*0.599-1=4.99. inland exp(-73/180)=0.667; bumps maybe. Ground ~5. Good.
[9,-3]: r=9.49, angle=-0.322, warped =9.49 +1.1*sin(-0.966+0.4=-0.566)=-0.59 +0.6*sin(-1.61-0.8=-2.41)=-0.40 =>8.5. base=10*exp(-72.3/100)-1=4.85-1=3.85. Good.
[-10,-1]: r=10.05 angle=3.04, warped =10.05+1.1*sin(9.12+0.4=9.52)=0.0? sin 9.52=-0.1? plus. base ~3.6-1=2.6. Good.
All good.

Need maybe palm top positions. Good.

Need maybe rocks. Fine.

Need maybe if island height at rock spots negative, skip. Good.
Need maybe hash for rock scale. Good.

Need maybe `rockGeo` same and rockMat. Good.

Need maybe add a few boulders at shore. Good.

Need maybe shadow receive for rocks. Good.

Need maybe if rock position y = Math.max(g, 0.15)+0.2, some partially submerged. Good.
Need maybe scale y 0.6-1.3. Icosahedron radius 1, so bottom y-1.3. At water maybe. Fine.

Need maybe `rock.rotation.set(hash(i+3)*Math.PI, ...)` with Euler order default. Good.

Need maybe sky material uses `uZenith` etc. Good.

Need maybe ocean color `uShallowColor` new THREE.Color(0x1e8f8f)? Need good. Let's pick deep 0x042b4f, shallow 0x1a9b9a, foam 0xeafcff, sun 0xffd9a0. Sky top 0x1d5f9e, horizon 0xc6e9f5. Fog 0xb9dfea. 
Need ocean base not too dark. Deep 0x063b5f. Shallow 0x26b0aa. Good.

Need maybe fog color in ocean uniform and scene fog same. Good.

Need maybe sky horizon matches fog. Good.

Need maybe ambient fill. Good.

Need maybe exposure 0.9? Let's use 0.85. Good.

Potential issue: The sky shader's `uSunColor * 3.0` with ACES exposure .85 could be white disk. Good. 
Need sun disk may be too small/high. Camera fov 50. Sun direction elevation 12°, screen vertical angle ~? With fov 50 half 25°, visible near top. Good.
Need maybe sun visible if camera look at (0,2,0) down slight. We computed vertical angle 22°. With half 25, visible. Good. It will be near top edge. Fine.
Need maybe increase fov to 55? Better to show more ocean/island. Use 50. Good.

Need maybe camera pos exactly. yes.

Need maybe no controls. Good.

Need maybe `camera.lookAt(0, 2, 0);` after aspect? Set before. Good.

Need maybe update camera aspect on resize. Good.

Need maybe renderer.setSize window. Good.

Need maybe if devicePixelRatio >2 clamped. Good.

Need maybe code final.

Let's also think about `scene.fog` and ShaderMaterial ocean custom fog. The fog color passed as uniform is a Color object. In shader, color operations with `uFogColor` are linear. Scene fog color for other materials is also linear internally. Good.
Need maybe horizon of sky is linear. Good.

Need maybe tone mapping in sky and ocean; other materials automatically. Good.

Potential issue: `#include <colorspace_fragment>` after `gl_FragColor` will convert to sRGB. For ShaderMaterial, the renderer may also convert? No, only via chunk. Good.

Need maybe if `toneMapping` include not available due ShaderMaterial `toneMapped` default true. Good.

Potential issue: `ShaderMaterial` has `fog` false by default? It has `fog` property default false? Actually ShaderMaterial sets `this.fog = false`. Good.

Need maybe `skyMaterial` with `depthWrite:false` but `depthTest` default true. Good.

Need maybe ocean plane uses `computeVertexNormals`? We don't need because custom normal. But geometry normal attribute still exists. We don't use. Good.
Need maybe `oceanGeometry.rotateX(-Math.PI/2);` after creating. Good.

Need maybe `ocean.frustumCulled = false;` because large but okay. Set false to avoid culling if bounding sphere not updated. Plane geometry bounding sphere okay. Fine. But set false. Good.

Need maybe island terrain plane compute bounding sphere. okay.

Need maybe `islandGroup.add(terrainMesh);` before palms. Good.

Need maybe `islandGroup.receiveShadow = true;`. Good.

Need maybe `terrainMesh.castShadow = true;` will cast onto itself? Self-shadow. Good.
Need maybe palm shadows onto terrain. Good.

Potential issue: Shadow map from island with low sun and large terrain. Shadow camera ±45. Good.

Need maybe directional light target in scene. Good.

Need maybe sun position from `sunDirection` but sky uniform same. Good.

Need maybe `sun.shadow.camera.left` etc. Set and update. Good.

Need maybe `sun.shadow.camera.top = 45; bottom = -45;`. Good.
Need maybe near/far. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Good.

Need maybe `sun.shadow.normalBias = 0.08;` maybe. Good.

Need maybe `sun.shadow.bias = -0.0004;`. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);`. Good.

Need maybe `sun.shadow.camera.updateProjectionMatrix();`. Good.

Need maybe `sun.target.position.set(0, 0, 0);`. Good.

Need maybe add sun to scene. Good.

Potential issue: DirectionalLight shadow camera near=1 and light at y=16.6, distance to origin ~80. Far=250. Good.

Need maybe light position from sunDirection * 80. Good.

Need maybe `sunDirection` from spherical radius 1. Good.

Need maybe `sun.position.copy(sunDirection).multiplyScalar(80);` Good.

Need maybe sky uniform sun direction. Good.

Need maybe ocean sun direction. Good.

Potential issue: The ocean specular sun using uSunDir direction toward sun. For specular, `halfDir = normalize(uSunDir + viewDir)`, normal dot. Good. If sun in front, reflection visible. Good.

Need maybe sky reflection color top/horizon. Good.

Need maybe add horizon glow near sun in sky. Good.

Need maybe "realistic good-looking" with low sun. Good.

Let's now write final code. Ensure no extra code block content outside.

Need maybe use `const TWO_PI = Math.PI * 2;` before waveParams. Good.

Need maybe interface WaveParam. Good.

Need maybe define waveParams then normalize. Good.

Need maybe define functions. Good.

Need maybe code flow.

Let's consider TypeScript `const hash = (n: number): number => ...` vs function. Good.

Need maybe `islandHeight` uses `Math.pow`? Use `Math.exp`. Good.
```
function islandHeight(x: number, z: number): number {
  const angle = Math.atan2(z, x);
  const r = Math.hypot(x, z);
  const warpedR = r + 1.1 * Math.sin(angle * 3.0 + 0.4) + 0.6 * Math.sin(angle * 5.0 - 0.8);
  const base = 10.0 * Math.exp(-(warpedR * warpedR) / 100.0) - 1.0;
  const inland = Math.exp(-(x * x + z * z) / 180.0);
  const bumps = 0.35 * Math.sin(x * 0.6 + z * 0.18)
              + 0.22 * Math.sin(z * 0.83 - x * 0.31 + 1.4)
              + 0.12 * Math.sin(x * 1.5 + z * 1.1 + 2.7);
  return base + bumps * inland;
}
```
At center base 9, bumps 0+0.22*sin1.4=0.217+0.12*sin2.7=0.051 => 9.27. Peak ~9.3. Good.

Need maybe color slope using islandHeight calls many times (4 per vertex * 16k = 64k), okay.
Need maybe terrain geometry 128 segments => 129*129=16k. Good.

Need maybe `smoothstep` function. Good.

Need maybe color allocation inside loop. Use `const c = new THREE.Color();` per vertex or reuse. Reusing within loop and pushing. We can define one `const c = new THREE.Color();` outside loop, but need push values before next. That's fine. No storing object. Use one. Good.
```
const c = new THREE.Color();
for (...) {
  ...
  c.setRGB(...) // or copy/lerp
  colors.push(c.r, c.g, c.b);
}
```
Need color values linear. `new THREE.Color(0xd8c28a)` converts to linear? In Three r152, Color constructor with hex sets via `setHex` with SRGBColorSpace? Let's recall: `Color.setHex(hex, colorSpace = SRGBColorSpace)` converts to working color space. So c.r/g/b are linear. Good. Pushing to vertex colors: Three's vertex colors attribute is assumed linear? For materials, vertex colors are linear? I think yes. Good.
Need maybe if we use `c.copy(sandColor).lerp(...)`, good.
Need maybe `c.multiplyScalar(tint)` okay.

Need maybe if `c` reused, `c.copy` resets. Good.

Need maybe color logic:
```
const sandMix = 1.0 - smoothstep(1.15, 2.8, h);
c.copy(grassColor).lerp(darkGrassColor, smoothstep(2.3, 7.0, h));
c.lerp(sandColor, sandMix);
if (h < 0.25) c.lerp(wetSandColor, 1.0 - smoothstep(-0.7, 0.25, h));
const rockMix = Math.max(smoothstep(6.0, 8.8, h), smoothstep(0.75, 1.5, slope) * 0.75);
c.lerp(rockColor, rockMix);
const tint = 0.92 + 0.08 * Math.sin(x * 2.1 + z * 1.7);
c.multiplyScalar(tint);
colors.push(c.r, c.g, c.b);
```
At h=0: sandMix=1, c green->sand, wet blend. good. At h=2: sandMix ~? smoothstep(1.15,2.8,2)=t=(0.85/1.65)=0.515 -> s=0.53 -> sandMix .47. good. At h=5: sandMix 0, grass/dark. rock maybe. good.
Need slope computed. Good.

Need maybe if h below -0.7 wet sand? hidden. Good.

Need maybe terrain color at underwater not visible. Fine.

Need maybe `terrainGeometry.setAttribute('color', ...)`.

Need maybe `pos.needsUpdate = true;`. Good.

Need maybe `terrainGeometry.computeVertexNormals();`. Good.

Need maybe `terrainGeometry.attributes.position.needsUpdate`? use pos. Good.

Need maybe `terrainGeometry.computeBoundingSphere();` maybe. Not needed. But after changing heights, bounding sphere from original plane y=0 maybe still covers? Heights up to 9, original plane bounding sphere radius ~36, includes. Fine.
Need maybe `terrainMesh.receiveShadow`. Good.

Need maybe rocks and palms. Good.

Need maybe create palm trunk material and leaf material before loop. Good.

Need maybe `const trunkMat = new THREE.MeshStandardMaterial(...)`.
Need maybe `const coconutMat = ...`.
Need maybe `const rockMat = ...`.
Need maybe `const leafMat = new THREE.MeshStandardMaterial({ color:0xffffff, roughness:0.7, metalness:0.0, side:THREE.DoubleSide });`.
Need maybe `leafMat` vertexColors? For instanceColor, material doesn't need vertexColors? InstancedMesh instanceColor works automatically if material supports? For MeshStandardMaterial, instanceColor is handled by `USE_INSTANCING_COLOR`; it multiplies diffuse? I think yes. The material's `vertexColors` does not need to be true. Actually InstancedMesh instanceColor uses `vColor` varying? In shader chunks, `color_pars_vertex` and `color_vertex` are included if `USE_COLOR` or `USE_INSTANCING_COLOR`. The `USE_INSTANCING_COLOR` define is set by renderer if instanced mesh has instanceColor. The material doesn't need vertexColors true. But if material.vertexColors false, does prefix include instanceColor? I believe WebGLPrograms sets `vertexColors: material.vertexColors`, `instancingColor: object.instanceColor !== null`. In shader chunk `color_pars_vertex`:
```
#if defined( USE_COLOR_ALPHA )
 varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
 varying vec3 vColor;
#endif
```
So yes instanceColor works regardless. Good.
Need maybe set `leafMat.color = 0xffffff`. Good.

Need maybe set leaf geometry no UV. Fine.

Need maybe leaves count. Good.

Need maybe `leafMesh.setColorAt(i, leafColor);` Each instance. Good.

Need maybe colors use HSL. `leafColor.setHSL(0.28 + hue*0.08, 0.55, 0.28 + ...);` In Three, setHSL uses linear? It sets HSL in working color space? Actually setHSL sets in SRGB? Might be. Fine. Need maybe green. Hue 0.28 = 100° green. Good.
Could just use `new THREE.Color(0x2f8a3a)` with variation. Simpler:
```
leafColor.setHSL(0.27 + hash(i*3)*0.06, 0.48 + hash(i*5)*0.15, 0.32 + hash(i*7)*0.12);
```
Good.

Need maybe update instanceColor needsUpdate after loop. Good.

Potential issue: InstancedMesh count 63. Good.

Need maybe `leafMesh.name='palm-leaves'`. Good.

Need maybe add to islandGroup. Good.

Need maybe update leaves in animation. Good.

Need maybe `leafMesh.instanceMatrix.needsUpdate = true` every frame. Good.

Need maybe `leafMesh.count = leafData.length`; constructor count. Good.

Need maybe if `leafData.length` maybe 63. Good.

Need maybe precompute `const leafMesh = new THREE.InstancedMesh(leafGeo, leafMat, leafData.length);` Good.

Need maybe update matrices after creation. Good.

Need maybe create `leafDummy` etc. before function. Good.

Need maybe define update function after leafMesh? It uses leafMesh. Could define after. Fine.

Need maybe call update once. Good.

Need maybe `const leaves = leafMesh;`? Use same. Good.

Need maybe expose `__leaves = leafMesh`. Good.

Need maybe animation loop uses leafMesh. Fine.

Need maybe `leafMesh` const. Good.

Need maybe function `updateLeafMatrices(t: number): void`. Good.

Need maybe not allocate inside. Good.

Need maybe tempObject position copy. Good.

Need maybe quaternion order. Good.

Need maybe `leafQuatY.multiply(leafQuatZ);` note this mutates qY. After each iteration reset with setFromAxisAngle. Good.

Need maybe `leafDummy.quaternion.copy(leafQuatY);` Good.
Need maybe `leafDummy.position.copy(d.base);` then add y. Good.
Need maybe scale setScalar. Good.
Need maybe `leafDummy.updateMatrix();`. Good.

Need maybe leaf base should be at crown top. Good.

Need maybe trunk top. Good.

Need maybe crown sphere at top. Good.

Need maybe add coconuts? Crown sphere is okay.

Need maybe leaf geometry length 3.4. Good.
Need maybe leaf geometry width. Good. 
Let's code leaf geometry:
```
function createLeafGeometry(): THREE.BufferGeometry {
  const length = 3.6;
  const segments = 8;
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const x = t * length;
    const y = -0.65 * t * t;
    const width = 0.26 * Math.sin(Math.PI * t) + 0.015;
    positions.push(x, y, -width);
    positions.push(x, y, width);
  }
  for (let i = 0; i < segments; i++) {
    const a = i * 2;
    const b = a + 1;
    const c = a + 2;
    const d = a + 3;
    indices.push(a, c, b, b, c, d);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}
```
At t=0 width .015, tip .015. Good.
Need maybe leaf geometry has no closing. Fine.

Need maybe double-sided material. Good.

Need maybe shadows from leaves: thin plane shadows. Good.

Need maybe palm leaves all one InstancedMesh. yes.

Potential issue: InstancedMesh with DoubleSide leaves and shadows: shadow material default depth culls? Works. Good.

Need maybe add a few coconut spheres. Good.

Potential issue: `TubeGeometry` curve with `closed=false`. Good.

Need maybe leaf data types. Good.
```
interface LeafInstanceData {
  base: THREE.Vector3;
  angle: number;
  tilt: number;
  scale: number;
  phase: number;
}
```
Good.

Need maybe `const leafData: LeafInstanceData[] = [];`.
Need maybe palm spots typed as `Array<[number, number]>`. Good.
Need maybe hash for lean. Good.

Need maybe `const palmSpots: Array<[number, number]> = [...]`.
Need maybe for loop with `for (let p = 0; p < palmSpots.length; p++) { const [sx, sz] = palmSpots[p]; ... }`. Type inference sx, sz number. Good.
Need maybe `const ground = islandHeight(sx, sz);`.
Need maybe height = 4.6 + hash(p*7+3)*1.8. Good.
Need maybe lean = 0.6 + hash(...)*1.2. Good.
Need maybe p0 etc. Good.
Need maybe curve. Good.
Need maybe trunk. Good.

Need maybe add crown sphere. `const crown = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), coconutMat);` But geometry created per palm. Fine 7 spheres. Good.
Need maybe position top. Good.

Need maybe leaves:
```
const leafCount = 9;
for (let i=0;i<leafCount;i++) {
  const angle = (i / leafCount) * Math.PI * 2 + (hash(p * 19 + i) - 0.5) * 0.35;
  const tilt = -0.10 + hash(p * 29 + i) * 0.25;
  const scale = 0.85 + hash(p * 41 + i) * 0.32;
  leafData.push({
    base: new THREE.Vector3(top.x, top.y + 0.15, top.z),
    angle,
    tilt,
    scale,
    phase: hash(p * 53 + i) * Math.PI * 2
  });
}
```
Good.

Need maybe top.y from p3. Good.

Need maybe `const top = p3.clone();`? p3 is vector. Use. Good.
Need maybe `top.y + 0.15`. Good.

Need maybe rock geometry. Good.
Need maybe terrain create before palms. Good.

Need maybe island group name. Good.

Need maybe leaves instanced mesh added to islandGroup. Good.

Need maybe `islandGroup.receiveShadow = true;` Good.

Potential issue: If `islandGroup.receiveShadow` property not in type? I think Object3D has. If not, compile error. To be safe, avoid direct? Could use `(islandGroup as any).receiveShadow = true;` but if Object3D has property, no issue. To guarantee compile strict, we can set `(islandGroup as any).receiveShadow = true;` but maybe not necessary. Let's use direct if I'm confident. Hmm. Let's verify from memory of three types: In `Object3D` class, I recall:
```
castShadow: boolean;
receiveShadow: boolean;
```
Yes. I'm fairly sure. Use direct.
Need maybe `terrainMesh.receiveShadow = true`.

Need maybe `boat.traverse((child) => { child.castShadow = true; child.receiveShadow = true; });` If Object3D has properties, works. If not, would error. But yes.

Need maybe `leafMesh.castShadow = true;`. InstancedMesh extends Mesh extends Object3D. fine.

Need maybe `sun.shadow.camera.updateProjectionMatrix();`. fine.

Need maybe `skyMesh.frustumCulled = false;`. fine.

Need maybe `ocean.frustumCulled = false;`. fine.

Need maybe `renderer.domElement.style.display = 'block';`. fine.

Need maybe `document.body.appendChild(renderer.domElement);`. fine.

Need maybe `const camera = new THREE.PerspectiveCamera(50, window.innerWidth/window.innerHeight, 0.1, 2000);`. Good.

Need maybe `camera.position.set(35, 12, 35); camera.lookAt(0, 2, 0);`. Good.

Need maybe `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`. Good.

Need maybe `renderer.setSize(window.innerWidth, window.innerHeight);`. Good.

Need maybe `renderer.outputColorSpace = THREE.SRGBColorSpace;`. Good.

Need maybe `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.85;`. Good.

Need maybe `renderer.shadowMap.enabled = true;`. Good.

Need maybe `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`. Good.

Need maybe body style. Good.

Need maybe clock. Good.
Need maybe `let waveTime = 0;`.
Need maybe `let firstFrame = true;`.
Need maybe animation loop:
```
renderer.setAnimationLoop(() => {
  const delta = Math.min(clock.getDelta(), 0.05);
  waveTime += delta;
  oceanUniforms.uTime.value = waveTime;

  // boat
  const boatX = 12 + Math.sin(waveTime * 0.045) * 1.5;
  const boatZ = 14 + Math.sin(waveTime * 0.037) * 1.5;
  const boatYaw = 2.4 + Math.sin(waveTime * 0.03) * 0.08;
  const hCenter = waveHeightAt(boatX, boatZ, waveTime);
  boat.position.set(boatX, hCenter + 0.18, boatZ);
  const fwdX = Math.sin(boatYaw);
  const fwdZ = Math.cos(boatYaw);
  const rightX = Math.cos(boatYaw);
  const rightZ = -Math.sin(boatYaw);
  const hFront = waveHeightAt(boatX + fwdX * 2.0, boatZ + fwdZ * 2.0, waveTime);
  const hBack = waveHeightAt(boatX - fwdX * 2.0, boatZ - fwdZ * 2.0, waveTime);
  const hRight = waveHeightAt(boatX + rightX * 1.2, boatZ + rightZ * 1.2, waveTime);
  const hLeft = waveHeightAt(boatX - rightX * 1.2, boatZ - rightZ * 1.2, waveTime);
  const pitch = -Math.atan2(hFront - hBack, 4.0);
  const roll = Math.atan2(hRight - hLeft, 2.4);
  boat.rotation.set(pitch, boatYaw, roll, 'YXZ');

  updateLeafMatrices(waveTime);

  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```
Need maybe `boat.rotation.order` set earlier. The set with order string sets. Good.
Need maybe update ocean uniform before render. Good.
Need maybe `oceanUniforms.uTime.value` number. Good.
Need maybe use `waveHeightAt` not `heightAt`. Good.

Need maybe update sky? static. Good.

Need maybe `renderer.setAnimationLoop`. Good.

Need maybe `window.addEventListener('resize', onResize);`. Good.

Need maybe expose before loop:
```
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = { heightAt: waveHeightAt, time: () => waveTime };
(window as any).__boat = boat;
(window as any).__island = islandGroup;
(window as any).__leaves = leafMesh;
(window as any).__sun = sun;
```
Good. `heightAt: waveHeightAt` works function reference. time closure. Good.
Need maybe expose after all created. Good.
Need maybe `__ready` not set until loop. Good.

Need maybe if no WebGL context? no.

Potential issue: `waveHeightAt` function uses waveParams after normalization. We mutate waveParams after defining. Good.
Need maybe shader uses `normalize(vec2(0.82,0.57))`; JS uses normalize applied. Match. Good.

Need maybe check direction normalizations exactly. In shader, normalize function. In JS, Math.hypot. Good.
Need maybe waveParams k computed after normalization? k independent. Good.
Need maybe set `phase`. Good.
Need maybe shader uses omega values. Good.

Need maybe `wavelength` not stored. Use k. Good.

Need maybe define `const waveParams: WaveParam[] = [...]` with `k: TWO_PI / 32.0`. Good.
Need maybe `TWO_PI` declared before. Good.

Need maybe `for (const w of waveParams) { const len = Math.hypot(w.dirX,w.dirZ); w.dirX /= len; w.dirZ /= len; }` Good. Since `WaveParam` properties not readonly. Good.

Need maybe shader uses k values as floats. Good.

Need maybe ocean material uniforms include uTime initial 0. Good.

Need maybe `uSunDir` value clone. Good.
Need maybe `uSkyTop` etc. Good.
Need maybe `uFogNear` 75, `uFogFar` 280. Scene fog near/far same. Good.
Need maybe `scene.fog = new THREE.Fog(fogColor, 75, 280);`.
Need maybe fog color uniform same object. Good.

Need maybe if ocean shader fog color is Color object, in GLSL uniform vec3. Three uploads Color as vec3. Good.

Need maybe materials use `fog: true` default. Good.

Need maybe sky material not fog. Good.

Need maybe `sun` direction. Good.

Potential issue: `skyUniforms['uSunDir'].value.copy(sunDirection);` Already initialized clone. Good. No need. But maybe set. We'll initialize with clone. Good.

Need maybe `skyUniforms` not needed. Could omit. But maybe set sun. We already use clone. Good. No need to keep variable. But maybe update. Fine.

Need maybe `skyMaterial` used. Good.

Need maybe add sky mesh to scene. Good.

Need maybe `skyMesh.scale.setScalar(500);` with SphereGeometry radius 1? Let's create `new THREE.SphereGeometry(1, 32, 16)` and scale 500. Or create radius 500 directly. Use `new THREE.SphereGeometry(500, 32, 16)`. That's fine. No scale. Good.
Need maybe `skyMesh.frustumCulled = false;`. Good.
Need maybe `skyMesh.renderOrder = -1;`. Good.
Need maybe `skyMesh.material.depthWrite = false` via material. Good.

Need maybe ocean mesh. Good.

Need maybe island material. Good.

Need maybe `islandGroup.add(terrainMesh);`. Good.

Need maybe `terrainMesh.castShadow = true; terrainMesh.receiveShadow = true;`. Good.

Need maybe `islandGroup.receiveShadow = true;`. Good.

Need maybe `islandGroup.name = 'island';`. Good.

Need maybe `const rockGeo = new THREE.IcosahedronGeometry(1, 1);` Good.

Need maybe `const rockSpots ...` Then create rock. Use `if (ground > -0.4)`.
Need maybe rock material. Good.
Need maybe `rock.position.set(x, Math.max(ground, 0.1) + 0.25, z);`. Good.
Need maybe `rock.scale.set(...)`. Good.
Need maybe rotation. Good.
Need maybe `rock.castShadow = true; rock.receiveShadow = true;`.
Need maybe add. Good.

Need maybe `const leafGeometry = createLeafGeometry();` Good.
Need maybe `const leafMaterial = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.65, metalness: 0.0, side: THREE.DoubleSide });` Good.
Need maybe `const leafMesh = new THREE.InstancedMesh(leafGeometry, leafMaterial, leafData.length);` Good.
Need maybe `leafMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);`. Good.
Need maybe set color. Good.
Need maybe `leafMesh.castShadow = true; leafMesh.receiveShadow = true; leafMesh.frustumCulled = false;`. Good.
Need maybe `leafMesh.name = 'palm-leaves';`. Good.
Need maybe add to islandGroup. Good.
Need maybe update initial. Good.

Need maybe `const leafDummy = new THREE.Object3D(); const leafQuatY = new THREE.Quaternion(); const leafQuatZ = new THREE.Quaternion(); const axisY = new THREE.Vector3(0,1,0); const axisZ = new THREE.Vector3(0,0,1);`.
Need maybe update function after leafMesh. Good.

Need maybe check `leafMesh.instanceColor` after setColorAt. It might be non-null. Good.

Need maybe if `leafData.length` zero? no.

Need maybe update initial before loop. Good.

Need maybe call `updateLeafMatrices(0);` after function defined. Good.

Need maybe `updateLeafMatrices` uses `leafMesh` const. Good.

Need maybe leaf sway. Good.

Need maybe `leafQuatY.setFromAxisAngle(axisY, d.angle + sway * 0.35);` `leafQuatZ.setFromAxisAngle(axisZ, d.tilt + lift);` `leafQuatY.multiply(leafQuatZ);` Good.
Need maybe `leafDummy.position.copy(d.base); leafDummy.position.y += Math.sin(...) * 0.03;`. Good.
Need maybe `leafDummy.scale.setScalar(d.scale);`. Good.
Need maybe `leafDummy.updateMatrix();`. Good.
Need maybe `leafMesh.setMatrixAt(i, leafDummy.matrix);`. Good.
Need maybe `leafMesh.instanceMatrix.needsUpdate = true;`. Good.

Need maybe use `THREE.MathUtils`? no.

Need maybe `const TWO_PI` etc. Good.

Potential issue: In TypeScript, `new Float32Array([...])` type. Good.
Need maybe `THREE.BufferAttribute` constructor accepts `Float32Array`. Good.

Need maybe `sailGeo.setIndex([0,2,1]);` accepts number[]. Good.
Need maybe `computeVertexNormals`. Good.

Need maybe `const jibGeo = new THREE.BufferGeometry();`. Good.

Need maybe `const flagGeo = ...`. Good.

Need maybe `boat.traverse((child) => { if ((child as THREE.Mesh).isMesh) { child.castShadow = true; child.receiveShadow = true; } });` This sets shadows for meshes. Good.

Need maybe add boat to scene. Good.
Need maybe `boat.position.set(12, 0.18, 14);`. Good.
Need maybe `boat.rotation.order = 'YXZ';`. Good.
Need maybe no initial rotation. Good.

Need maybe if boat yaw in loop. Good.

Need maybe add a `boat.scale`? no. Hull length 3.9, about 4. Good.

Need maybe boat group within 25. Good.

Need maybe ocean heightAt. Good.

Need maybe sun light and sky. Good.

Let's consider if the `Sky` custom dome should be affected by fog? We set fog false. Good.

Need maybe `scene.fog` also affects sky? SkyMaterial fog false. Good.

Need maybe `scene.fog` affects ocean? OceanMaterial custom no fog property (false). We manually. Good.

Need maybe `scene.fog` affects palms and boat. Good.

Need maybe fog near 75 far 280. Boat at ~18 from origin, camera distance ~? Camera at (35,12,35), boat (12,14) distance sqrt(23²+...)=31.5. Fog factor 0. Good. Island distance ~50. Good. Far ocean fades. Good.

Need maybe ocean far edge distance ~250, fog. Good.

Need maybe sky horizon color matches fog. Good.

Potential issue: The sky sphere radius 500, camera far 2000. Depth test and fog. Good.

Need maybe `scene.background`? If sky sphere doesn't cover because camera far? radius 500 within 2000. Good.

Need maybe `skyMesh.renderOrder = -1;`. Good.

Need maybe if sky sphere is centered origin and camera at 35,12,35, the sphere radius 500. Camera inside. Good.

Need maybe if camera far 2000, sphere visible. Good.

Need maybe if sky material back side, the sphere inner faces visible. Good.

Need maybe the sun disk appears at direction. Good.

Need maybe the sun shader's `vDirection` is from camera to sphere point. For a point on sphere in direction sunDir from camera, dot. Good.

Need maybe sun disk position not exactly on sky because sphere center origin; but fine.

Need maybe sun disk color through tone mapping. Good.

Need maybe there is no "sun mesh" but visible disk. Good.

Need maybe DirectionalLight matches sky's sun direction. yes.

Potential issue: DirectionalLight position uses sunDirection * 80, but sky sun direction is direction from camera to sun (infinite). Light at position along that direction. Good.

Need maybe shadows direction: light target origin, direction from light to target = -sunDirection. So shadows cast opposite sun. Good.

Need maybe `sun.target` added. Good.

Need maybe `sun.shadow.camera` coverage. Good.

Need maybe `sun.shadow.mapSize.set(2048,2048);`. Good.

Need maybe `renderer.shadowMap.enabled`. Good.

Need maybe `renderer.shadowMap.type`. Good.

Need maybe `sun.shadow.bias` and normalBias. Good.

Need maybe fill lights. Good.

Need maybe `hemiLight` with sky/ground colors. Good.

Need maybe ambient. Good.

Need maybe exposure. Good.

Let's write final. Ensure code block only. Use ```ts code block. No extra.

Double-check strict compile around `skyUniforms`? We don't need.
Need maybe `const skyMaterial = new THREE.ShaderMaterial({...})` with custom uniforms. Good.

Potential issue: `new THREE.ShaderMaterial({ ... side: THREE.BackSide, depthWrite:false, fog:false })`. `fog` is a valid property in ShaderMaterialParameters? I think yes. `ShaderMaterial` has `fog: boolean`. The parameters interface includes `fog?: boolean`. Good.
Need maybe ocean material `fog: false` not needed. Good.

Potential issue: `new THREE.MeshStandardMaterial({ vertexColors: true, ... })` `vertexColors` is boolean. Good.

Potential issue: `new THREE.Fog(fogColor, 75, 280)` constructor type maybe `color?: ColorRepresentation`. Color has type. Good.

Potential issue: `new THREE.Color(0x...)` returns Color. Good.

Need maybe `const fogColor = new THREE.Color(0xb9dfea);`. Good.

Need maybe `uFogColor: { value: fogColor }` uses same object. Good.

Need maybe `scene.fog = new THREE.Fog(fogColor, 75, 280);` good. Wait Fog constructor may clone color? fine.

Need maybe `sun.shadow.camera.left = -45;` etc. Type OrthographicCamera. Good.
Need maybe `sun.shadow.camera.updateProjectionMatrix();` good.

Need maybe `sun.shadow.mapSize.set(2048, 2048);`. Good.

Potential issue: `renderer.setPixelRatio` after renderer.setSize? The order doesn't matter. Good.

Need maybe `document.body.style.margin = '0';` Good.

Need maybe `document.body.style.overflow = 'hidden';` Good.

Need maybe `renderer.domElement.style.display = 'block';` Good.

Need maybe use `window.innerWidth` etc. Good.

Need maybe `onResize` function. Good.

Need maybe `window.addEventListener('resize', onResize);`. Good.

Need maybe call `onResize()`? We already set initial. Not needed.

Need maybe `camera.aspect` initial. Good.

Need maybe set `camera.updateProjectionMatrix()` after setting aspect. Good.

Need maybe `renderer.setAnimationLoop`. Good.

Need maybe no external assets. Good.

Let's finalize.

Wait: Need maybe check `sun.shadow.camera` type in strict: `sun.shadow.camera` is `OrthographicCamera`. Yes.

Potential issue: `renderer.setAnimationLoop(() => { ... });` The callback has no parameters but XRFrameRequestCallback expects `(time: DOMHighResTimeStamp, frame: XRFrame) => void`. In TypeScript, a function with fewer parameters is assignable. yes.

Potential issue: `window.devicePixelRatio` maybe. yes.

Potential issue: `const delta = Math.min(clock.getDelta(), 0.05);` If clock.getDelta() first time maybe 0. Good.

Need maybe `let ready = false;` not. firstFrame.

Potential issue: if `document.body` not available? script runs after DOM? Usually body exists because HTML parser has body even if no other HTML. Fine.

Need maybe `#include <colorspace_fragment>` requires semicolon? We put after gl_FragColor. Good.

Potential issue: In ocean fragment, we declare `uniform float uTime;` twice? Vertex and fragment separate. Fine.
Need maybe `uniform vec3 uSunDir` etc. Good.

Potential issue: Fragment shader `cameraPosition` is a built-in uniform but we also declare? We don't. Good.

Potential issue: Sky fragment uses `cameraPosition`? only vertex. Good.

Potential issue: Sky vertex `cameraPosition` built-in. Good.

Potential issue: Ocean vertex uses `modelMatrix` built-in. Good.

Need maybe `vNormalW = normalize(mat3(modelMatrix) * n);` modelMatrix is mat4. `mat3(modelMatrix)` works. Good.

Need maybe if ocean mesh has no rotation, normal up. Good.

Need maybe `position.xz` available. Good.

Need maybe use `vHeight` in fragment. Good.

Need maybe `gl_FragColor = vec4(color, 1.0);` then includes. Good.

Need maybe `#include <tonemapping_fragment>` modifies gl_FragColor.rgb. Good.

Need maybe `#include <colorspace_fragment>` modifies gl_FragColor. Good.

Need maybe `toneMapping` function defined. Good.

Need maybe `linearToOutputTexel` defined. Good.

Potential issue: In Three.js r160, the chunk names might be `colorspace_fragment` yes. In older, `encodings_fragment`. But modern. The prompt likely modern. Use. If using r150, `colorspace_fragment` exists? r152 introduced. Fine.

Need maybe expose __ocean before first frame. Good.

Need maybe heightAt function reference uses current waveParams normalized. Good.

Need maybe `waveTime` closure. Good.

Need maybe `time: () => waveTime`. Good.

Need maybe if testing calls `heightAt(x,z,t)` with t, matches shader only if t is waveTime. Good.

Need maybe `__ready` after first frame rendered. We set after render. Good.

Need maybe `firstFrame` after render. Good.

Need maybe if renderer.setAnimationLoop first callback calls after ready? yes.

Need maybe `boat` group y exactly h + 0.18. Good.
Need maybe if they test position.y vs heightAt at boat.position.x,z, time. Should match within floating. Yes.
But boat.position.x,z drift based on waveTime. They can read. Good.
Need maybe boat rotation pitch/roll based on wave slopes. Yes.

Need maybe leaves every frame update instance matrices. yes. `instanceMatrix.needsUpdate = true`. yes.
Need maybe expose leaves. yes.

Need maybe island receives shadows. yes.

Need maybe boat meshes cast shadows. yes.

Need maybe sun casts shadows. yes.

Need maybe `DirectionalLight` is sun. yes.

Need maybe `scene.fog` blends far ocean. yes.

Need maybe ocean at least 400x400. yes.

Need maybe waves crest-to-trough. yes.

Potential issue: Sun is low 12°, but ocean specular `pow(...,220)` might be too sharp and not visible due discrete normals. Fine.

Need maybe water reflection sky top/horizon. yes.

Need maybe shallow/deep. yes.

Need maybe foam near crests/shore. yes.

Need maybe normals from waves. yes.

Need maybe "heightAt returns vertical displacement shader applies at undisplaced position". We add only vertical. yes.

Need maybe "for Gerstner waves ignore small horizontal shift" but we use sine. fine.

Need maybe "the two must match the picture" - boat uses same function. Ocean shader uses same. Good.

Potential issue: Ocean mesh vertex shader uses `position.xz` and height. Plane geometry rotated. Good.
Need maybe if the plane is rotated at geometry level, `position.xz` coordinates are undisplaced x,z. yes.
Need maybe if ocean mesh has position at origin. yes.

Need maybe "centered on origin". yes.

Need maybe "small boat rocking on ocean next to tropical island". yes.

Let's final code. Ensure no markdown outside.