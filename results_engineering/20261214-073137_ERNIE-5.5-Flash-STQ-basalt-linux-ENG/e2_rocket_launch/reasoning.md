We need produce single TypeScript file. Need satisfy huge spec. Need careful implement. Need no external assets. Need one code block only. Need likely around 1000 lines. We need ensure tsc --strict zero errors. Need import three and addons. Need create renderer. Expose globals. Physics window.__rocket. Render loop step. Sky. Camera chase. Particles etc.

Need design.

Important: Only code block, no prose.

Need think architecture.

Imports:
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { Sky } from 'three/addons/objects/Sky.js';
Maybe OutputPass? Need tone mapping ACES done by renderer; bloom with composer needs OutputPass perhaps. Could use ShaderPass? Use OutputPass from addons to handle tone mapping? renderer.toneMapping ACES; composer uses renderer render target; OutputPass applies tone mapping. EffectComposer with RenderPass + UnrealBloom + OutputPass. OutputPass import. tsc strict with typings from three? The package may provide @types? We'll assume. But addon types exist in three package? Since three newer includes types? Typically `three` package lacks TS definitions, but these code exercises likely have @types/three. Use standard.

Need avoid type errors with WebGLRenderer etc. Need declare window.__rocket? Could use `(window as any).__rocket`. For functions. Need ensure no implicit any strict. All callbacks typed.

Need procedural textures via canvas. No external assets. Canvas textures.

Scene:
- scene = new THREE.Scene();
- fog = new THREE.FogExp2? aerial perspective custom sky. Use scene.fog = new THREE.Fog(0xbdc8d0, 200, 10000?) But fog impacts space. Need maybe use FogExp2 and change density with altitude. Or custom sky shader and scene.fog. For distant objects pale. Use fog exp2 density dynamic maybe.

- Sky addon: const sky = new Sky(); scale.setScalar(450000). Material uniforms turbidity, rayleigh, mieCoefficient, mieDirectionalG. For altitude drive. At high altitude, use black background and sky opacity? Sky addon renders atmosphere. At high alt maybe scale? We can adjust sky uniforms and scene background color, and fade sky material via transparent? Better custom sky shader maybe. But requirement atmospheric scattering sky. Could use Sky addon and modify. For high alt above 100 km, set sky visible false or material uniforms rayleigh ~? Scene background black. Set fog to none. Stars points appear. Need transition.

Sky at ground: sky.visible true, uniforms. scene.background maybe a color pale? Set scene.fog color. As altitude increases, sky opacity? Sky material is ShaderMaterial with `transparent`? Sky addon default material side BackSide and depthWrite false, maybe uniforms. We can fade `material.opacity`? Shader ignores opacity likely. Could set sky.visible false when alt > 65 km. Use background color interpolation from blue to black with altitude. But "sky from blue at ground to black at 100 km" and stars. Use background color dynamic. Also modify sky's uniforms: turbidity etc, maybe scale? At high altitude, sky not visible. Add stars points. Need ensure sky background not cover stars? Sky renders as mesh at far distance; stars points at radius perhaps 500000. If sky visible in front? Sky mesh with BackSide and depthWrite false, stars may be behind? Could hide sky at alt > 80 km. Transition okay.

But camera travels high. Scale? Sky mesh scale 450000 but camera altitude up to >100 km maybe, sky sphere radius 450000 enough. Need camera far. Set far 1e9? 450k. Use logarithmicDepthBuffer? Maybe near 0.1, far 2e7. Rocket at 100 km, camera near. Ocean horizon etc.

Geometry:
Ground plane size huge maybe 300000? Cape Canaveral local. Use large plane at y=0, concrete pad at y=0.2. Ocean behind? Need coastline. We can construct ground plane extending x from -...? Coordinate: rocket at origin, pad. Atlantic Ocean on horizon behind pad. Choose ocean plane huge on +Z? Camera low near pad looking up; camera maybe at (70,2,-100) looking at rocket, so behind rocket (+Z?) Need ocean in back. Let's define rocket at x=0,z=0. Pad and tower. Camera starts at (60, 2, -120) looking toward origin/rocket. Then ocean plane at z > maybe 8000 extends. Coastline at z=8000? But local pad at z=0, land extends to z=8000, ocean from z=8000 to +∞. Ground plane maybe 160000 x 160000, but ocean would cover? We can create land plane size x 200000, z from -200000 to 8000? Or a large plane with procedural shader can decide ocean? Easier separate ground plane 160000x160000 at y=0? Ocean plane y=-0.5 huge and extends z > 8000 but overlap? Use land plane width 200000 depth 16000 centered z=-8000 (so ends at z=0? Need horizon behind at z=8000). Let's set coastline at z=6000. Land plane width 200000 depth 16000 center z=-2000? from -10000 to 6000. Ocean plane size 500000 centered z=250000+? Or huge plane at y=-0.2 starting z=6000. A plane rotated; dimensions width 600000 depth 600000 center z=306000? Could make ocean plane size 1e6 centered z=506000, extends from 6000 to 1,006,000. But camera sees horizon. Use plane geometry with shader.

But pad at origin, low camera near pad (z=-100). Land extends to z=6000. The ocean horizon in distance. Need pale sky/fog.

Ground plane with procedural shader or canvas texture. Requirements procedural textures for concrete, ground and vegetation. Use canvas textures for ground? Can create canvas 512x512 with green/brown noise, repeat. For vegetation, instanced meshes? Need green scrub vegetation. Could make many low-poly shrubs/bushes using InstancedMesh, and ground texture. That's not texture for vegetation but okay. Better canvas texture for vegetation billboard? Could create simple shrub clusters with Icosahedron geometry instanced with green materials. Low buildings, roads.

Need pad: concrete box/cylinder. Flame trench: trench along z? A rectangular trench depression with dark walls, perhaps geometry. Use boxes. Tower lattice: use group of beams. Need many lattice beams, not too heavy. Lightning masts tall lattice around. Use cylinders and cross braces. Use LineSegments? Lattice towers from cylinders can be many meshes. Could use InstancedMesh for beams. But simple groups with meshes ~ hundreds okay. Need shadows.

Rocket:
Group. Body cylinder radius 1.85, height ~55? Total 70. Fairing nose. Interstage darker band. Engine section with nozzles. Markings canvas texture applied to body as material map. Need physically based materials. Body CylinderGeometry with map? Canvas texture drawn with flag, lettering "FALCON 9" maybe. Cylinder UV wraps. Use MeshStandardMaterial map, roughness. Need white body. Add interstage cylinder dark, band. Nose fairing: cone/ capsule? Use cylinder with cone top or LatheGeometry. 70m tall: body from y=3 to 58, interstage 58-61, fairing 61-70. Engine section 0-3. Nozzles 9 small cones at bottom? Falcon 9 has 9 engines, octaweb. Use 9 cone/cylinder nozzles around base. Need visible from low camera.

Rocket group position y = alt? The rocket base on pad? Physics alt is altitude of rocket (probably base? state alt). Set rocket.position.y = alt. But rocket model bottom at y=0. On pad ground y=0. Pad height maybe 0.5. Use pad top y=0.6; rocket base y = padTop + alt? For physics alt maybe from pad. Rocket group y=padTop + alt. state alt should be alt. Camera tracks. Trail points world positions of rocket. Trail y should be rocket base + alt? They specify world points. We'll use group position.

Trail array one per step() call. Keep same array object on reset: trail.length=0. `trail: Array<{x:number;y:number;z:number}>`.

Physics:
Constants.
window.__rocket object with methods and state.
Need simulation variables:
let simTime=0; alt=0; vel? They ask state vel (m/s) perhaps vertical velocity? "vel" maybe vertical velocity, speed magnitude. Use vy. horizontal vx? Need equations vertical and horizontal acceleration from thrust and gravity. Pitch angle. Need horizontal acceleration. But pitch defined angle thrust from vertical. We need horizontal velocity maybe not exposed except speed. State returns alt, vel vertical, acc net vertical, pitch, speed. Need integrate horizontal position x,z? Rocket world position along trajectory? Rocket should ascend and maybe drift horizontally due to gravity turn. The launch pad at x=0,z=0, horizontal acceleration causes downrange. Trail world points of rocket. Rocket position x/z should follow horizontal velocity. However camera and pad remain. Need rocket group x,z. We need horizontal position (downrange) integrated. Pitch from vertical in some direction. Use x direction (east?) and z? Let's choose horizontal direction +x. Pitch rotates thrust vector: vertical component cos(pitch), horizontal sin(pitch) along +x. Then horizontal acceleration = T/m * sin(pitch). Vertical acceleration = T/m * cos(pitch) - g. But "net vertical acceleration" state acc maybe vertical acceleration. Thrust limited to 3*m*g0. Thrust T = min(1.3*m0*g0, 3*m*g0) during burn. At liftoff T=1.3*m0*g0; as mass decreases, T constant? Spec: "Thrust: T = 1.3 * m0 * g0 (thrust-to-weight 1.3 at liftoff), limited to 3 * m * g0 (throttle) and zero after burn." Interpret nominal thrust constant 1.3 m0 g0 = 7,014,? 550000*9.81=5,395,500; *1.3=7,014,150 N. Limited to 3*m*g0 (max acceleration 3g). During burn as mass falls, cap may bind? At m0 cap 3*m0*g0=16.18MN > 7.01MN so no. At dry 220k cap 6.47MN < 7.01MN, so thrust limited to 6.47MN near end. So T = min(7.014e6, 3*m*g0) if t<200. At t>=200 zero. Mass linearly m0 to dry during burn: m = m0 + (dry-m0)*(t/200) for t<=200, dry after. Need if t > burn? dry.

Throttle limited to 3*m*g0. Good.

Gravity g(h).

Pitch: 0 at liftoff; after 10 s starts to grow reaching 0.5 rad at 150 s, never decreases. Need function pitch(t): if t<=10 0; if t>=150 0.5; else 0.5*(t-10)/(140) maybe smooth? "starts to grow" linear okay. Could use smoothstep? Reaching about. Use 0.5 * smoothstep? But never decreases. If smoothstep, derivative zero at ends. Fine. Simpler linear. At t 150 0.5. after constant. Note if reset.

Integration fixed substep at most 0.02. step(dt) advances simulated time by dt any dt, use substeps. Need "one per step() call" trail point. So each call push one point at end. Need substeps internal. For huge dt, cap? "any dt; use substeps inside" Could be huge; cap maybe 3600? We should handle. Need avoid infinite loop. If dt = 1e9, would loop 50 billion. But viewer dt max 1/30*speed. API could any dt. Could cap substeps? "any dt" means should advance by dt; impossible huge but maybe cap? We can process with fixed step, but if dt huge loop too long. Could if dt > 3600? But must advance. Could use max substeps? Better implement loop with substep count = ceil(dt/0.02), but if dt > maybe 10000, still 500k loops okay. For any dt maybe no. Use a safety cap? The spec demands any dt. We can do while remaining > 0 with h=min(0.02, remaining), but for dt enormous impossible. Could if dt > 100000 use bigger? But violates fixed substep. Usually tests small. We can cap? Maybe not. Use substep count and loop; fine.

Important if dt=0? trail push? step(0) maybe no advance but push? "one per step() call" so push even dt 0. Need not infinite.

Initial state: alt=0, vy=0, vx=0, x=0,z=0, t=0, pitch=0, acc maybe? state acc net vertical acceleration at t=0 = T/m - g = 1.3*g0 - g0 = 0.3*g0 = 2.943. But if on pad and thrust? Physics at t=0 if step? On pad cannot go below. If net positive, lifts. Need rocket cannot go below pad: if alt<0 set alt=0 and vy=max(0? Actually if descending and hits pad, stop). "cannot go below pad." Implement after integration if alt<0: alt=0; if vy<0 vy=0. But if on pad and net negative? T > weight so positive. After burn, descending; if alt hits 0, clamp.

Need state vel: vertical velocity. acc net vertical acceleration. speed = sqrt(vx^2+vy^2) maybe include z? horizontal only x. Trail world points with x,z? Rocket group x = downrange; z=0. But maybe horizontal direction z? Choose x. Trail points world x, y, z. z=0.

Thrust direction: vertical component cosθ, horizontal sinθ along +x. Horizontal acceleration = T/m * sinθ. Vertical acceleration = T/m * cosθ - g. Gravity only vertical. No drag. Good.

Camera:
- low camera near pad looking up at liftoff. Once rocket clears tower (alt > tower height ~90m? tower maybe 90m), viewer travels with it close within 100m. Need smooth camera. Camera target = rocket position + maybe offset. Camera position relative to rocket. At low start fixed near pad, look at rocket. Once alt > 90, chase. Need smooth transitions. Use camera state with desired pos and target, lerp with delta. Need camera near rocket within 100m. For chase, offset maybe (60, 25, -90) relative to rocket? Distance sqrt(60^2+25^2+90^2)=111 >100. Use (45,18,-70) distance 85. But as rocket ascends, camera follows. Need see coast and curve Earth. Camera should look at rocket. Could position behind/side. At high alt, offset rotate? Keep world axes. Rocket moves +x downrange. Camera relative (maybe -50, 20, -80) = 96. Good. Need within 100m. But if camera lerp lags, may be >100. Use strong smoothing. At t > tower clear, set desired camera = rocket pos + offset; camera lerp. But initial camera at (60,2,-120) distance to rocket base ~134. Once clear, within 100. Need ensure.

Smooth camera motion: use exponential smoothing with delta. For target, lookAt smoothed target. Could maintain camTarget vector lerp. Need when reset camera reset? likely.

But at high altitude, camera near rocket and looking at it, background space. Need see curve Earth. Camera offset relative to rocket and look at rocket, Earth below. Good. Could orient camera slightly downward? If look at rocket, horizon may be below. Need see coast/curve. Rocket at center, Earth below. Fine.

Camera initial low near pad looking up at liftoff. At t<10 speed 1. Rocket rises slowly. Once alt > 90, chase. Tower height maybe 90. Need tower 100m? Falcon 9 70m, tower maybe 90m. Use tower 95m.

Sky:
Use Sky addon. Need update uniforms based on altitude. `sky.material.uniforms` type any. Set turbidity etc. At ground. As altitude rises, maybe sky scale? We can change `sky.material.uniforms.rayleigh.value` etc. But sky sphere still. To fade, could set material.transparent true and opacity? ShaderMaterial doesn't use opacity unless shader. Could instead set `sky.visible = alt < 70000`. Scene background color interpolation. Need stars appear above 70 km. Stars Points with positions on sphere radius maybe 300000, material size attenuation false, opacity based altitude. Need stars visible above 100. Use PointsMaterial transparent, opacity. But if sky mesh is visible and depthWrite false, stars may render? Points at 300000, sky sphere 450000, sky is BackSide, camera inside; depth test? Sky depthWrite false but depthTest true? It renders background; stars may be occluded? Since sky depthWrite false, stars draw after? Render order? Set stars.renderOrder maybe 1? Sky renderOrder -1? Better hide sky above 70km, stars opacity ramps. At ground stars opacity 0. At 70km start. At 100km full. Need scene.background black at high. At ground background maybe sky handles. Use scene.background = new Color? If background color set, sky mesh covers. At high hide sky and background black. For transition, background color lerp from pale blue to black based alt. But if sky visible, background not visible. At alt 70 hide. Stars visible. Need at 70 maybe sky still blue? Could set sky.visible = alt < 65000; background color interpolation starts 50km. Stars opacity = smoothstep(70,100). Good.

Aerial perspective: scene.fog = new THREE.FogExp2(0xc3d2df, 0.00008?) At ground. At altitude reduce density. But fog affects sky? Sky material fog? ShaderMaterial fog false maybe. Stars? Points fog maybe false. Set fog density = 0.00012 * exp(-alt/20000)? At high zero. Need distant paler/bluer. Use FogExp2 color pale blue. At alt > 50000 density 0. Could set scene.fog = fog; update density. If no fog at high, okay. FogExp2 density units. For local scene 10km, density 0.00008 gives visibility ~12km. Good.

Lighting:
Sun directional light with shadows. Position maybe (100,200,-100) or from behind? Need launch photo. Sun from low? Use directional at (80,120,60) maybe. Shadow camera covering pad. As rocket ascends, shadow not relevant. Need light follows? Keep sun. Add hemisphere light. Add plume point light flickering at rocket base. Intensity based thrust. Add ambient.

Renderer:
new WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
setPixelRatio(Math.min(devicePixelRatio,2)); setSize; shadowMap enabled PCFSoft; toneMapping ACESFilmic; toneMappingExposure 1.0; outputColorSpace = SRGBColorSpace.
Append canvas. Need body margin 0, overflow hidden via style. No other HTML.

Postprocessing:
EffectComposer, RenderPass, UnrealBloomPass(new Vector2(w,h), strength 0.8, radius 0.5, threshold 0.8), OutputPass. Need renderer toneMapping? With OutputPass, renderer toneMapping maybe applied? Actually OutputPass applies tone mapping and color space. If renderer.toneMapping = ACESFilmicToneMapping, RenderPass renders linear? EffectComposer render targets maybe. OutputPass uses renderer.toneMapping. Fine. Need `composer.setSize`.

Bloom for flame. Emissive materials. Plume meshes with MeshBasicMaterial additive? Bloom threshold. Use sprites with additive blending. Need many particles. Need performance.

Particles:
- Steam/smoke clouds at pad. Use Points with custom ShaderMaterial? Soft particles via canvas texture sprite. Could create a soft circle canvas texture (radial gradient) and use THREE.Points with PointsMaterial map, transparent, depthWrite false, blending Normal/Additive? For smoke white, normal blending. Need many soft particles, positions updated. Could use two Points systems: steam (white, normal blending) and smoke (gray). Need billowing roll sideways along ground and rise. We can simulate CPU particles arrays, update positions each frame with delta. Need no external assets. Use canvas texture for soft particle. PointsMaterial size in world units with sizeAttenuation true. But PointsMaterial size is in pixels? With sizeAttenuation true, size in world units? Actually size is in pixels if sizeAttenuation false; if true, size scaled by 1/depth, roughly world? It uses size * scale / -mvPosition.z. It's not exact world units but okay. Could use ShaderMaterial to control world size. Simpler Points with size 40, sizeAttenuation true. At distance, okay. Need many particles maybe 600. Update positions CPU. Use BufferGeometry positions and colors? PointsMaterial vertexColors maybe. For steam white and smoke gray separate systems. Could use one with per-vertex color and alpha? PointsMaterial doesn't support per-point alpha. Could use ShaderMaterial with attributes size, alpha. Better custom shader for soft particles: vertex shader sets gl_PointSize = size * (300.0 / -mvPosition.z) maybe; fragment radial soft alpha. Need world size? Use size attribute in world units and projection: gl_PointSize = size * (uPixelRatio * uHeight / (2.0 * tan(fov/2))) / -mvPosition.z? More complex. Simpler use PointsMaterial with map and size 30, opacity. For large clouds, 30 px at near; at distance small. But rocket ascends, pad clouds remain. Fine.

Need plume:
- Rocket exhaust flame: cone/cylinder with additive material, core white-yellow, outer orange. Use meshes attached to rocket group? Plume should extend downward from nozzles. As air thins, grows longer/wider. Use group at rocket base, with cone geometry oriented downward. Need dynamic scale based altitude and throttle. Use `plumeGroup.position.y = -?` Actually rocket group origin at base; nozzles at y=0. Plume extends downward negative y. Create cone with height 1, radius 1, open? ConeGeometry(1,1,16,1,true) oriented along y with tip? ConeGeometry has tip at +y? Default cone height centered, tip at +height/2, base at -height/2. We want flame wide at nozzle top? Exhaust plume is narrow at nozzle, expands downward. Use CylinderGeometry(top radius small, bottom radius large, height 1) maybe. `new THREE.CylinderGeometry(0.35, 1, 1, 16, 1, true)` top at +0.5 small, bottom -0.5 large. Place group at y=-0.5? Need scale. Use mesh position y=-0.5*length? If geometry height 1 centered, top at y=+0.5. We want top at nozzle y=0, bottom at -length. Set mesh.position.y = -length/2, scale.y=length, scale.x/z=width. Top at 0. Good. Use additive MeshBasicMaterial color, transparent opacity, depthWrite false, blending Additive. Core smaller. Outer orange. Mach diamonds: small bright spheres/cones along plume, maybe 5 diamond shapes (octahedron) additive, positioned along length. Flicker scale/opacity with time. Light at rocket base.

Need plume grows with altitude: length = base 8 + alt/?? At ground maybe 10m, at 100km huge? As air thins, plume expands. Use length = 8 + 0.15*alt? At 100km 15008m huge, maybe too. Limit? "grows longer and wider as air thins" Use length = 8 + 120*(1-exp(-alt/30000))? At 100km ~128m. Width = 1.5 + 8*(1-exp(-alt/20000)). Maybe enough. At high, 100m. Could use alt/1000? At 100km 100m. Use length = 8 + Math.min(alt*0.004, 120) => 408 at 100km cap 120. Width = 1.2 + Math.min(alt*0.0006, 12). Good. Need visible.

Contrail:
Trail points from physics one per step call. Render as line? "visible white contrail behind rocket, drawn from trail points." Use THREE.Line with BufferGeometry positions, LineBasicMaterial white transparent. But line width 1. Need visible. Could use TubeGeometry dynamic? Simpler Line with many points. Need update geometry each frame from trail. But trail can grow huge; cap? Keep same array object; can't cap? Could keep all; at 10x speed 200s => 2000 points. Fine. At 30x 600 points. Good. Need line positions world. Use BufferAttribute with max maybe 10000, update drawRange. If trail > max, could still. Allocate 20000. But "trail array" can grow. For rendering, use last N? Requirement drawn from trail points. Use all up to max. Could create geometry with 20000. If more, maybe. Use `trailLine.geometry.setDrawRange(0, Math.min(trail.length, max))`. Update positions each frame. Need line visible white. At high alt, line in sky. Add second line? Could use LineBasicMaterial color 0xffffff transparent opacity 0.7. Bloom? no.

But trail points one per step call. At speed 10, 20 points/sec. Good.

Rocket markings canvas texture:
Create canvas 1024x512 maybe. Fill white. Draw black "FALCON 9" vertical? Cylinder UV wraps around. Need flag and lettering. Use canvas 1024x512; draw US flag rectangle, text "FALCON 9" and "SPACEX" maybe. Since no external fonts, canvas uses sans-serif. Apply map to body. Need texture colorSpace SRGB. anisotropy.

Concrete texture: canvas 512 noise gray, lines. Ground texture: green/brown noise. Vegetation maybe canvas? Could create shrub texture? Use instanced low-poly bushes. Requirement procedural textures for concrete, ground, vegetation. We can create a vegetation canvas texture for billboard shrubs? But no external. Use canvas texture with green blobs, apply to ground? Or create shrub material map from canvas. InstancedMesh with MeshStandardMaterial map? Icosahedron UV? Could use `MeshStandardMaterial({color:0x3f6b2a, roughness:1})` no texture. To satisfy, create canvas texture for vegetation and use on shrub material? Icosahedron has UVs? IcosahedronGeometry has uv. Use map with green noise. Good.

Roads and low buildings: create road planes dark gray, buildings boxes with roofs. Use simple.

Ocean: plane with MeshStandardMaterial color blue, roughness 0.2, metalness 0.0, maybe shader? Could use MeshPhysicalMaterial. Add subtle waves via canvas normal? No external. Could create canvas texture with blue noise and use as map. Or custom ShaderMaterial with gradient and specular? Simpler MeshStandardMaterial color 0x2b5f7a, roughness 0.15, metalness 0.1. Large plane. Horizon with fog.

Lightning masts: tall lattice towers around pad. Use cylinders. Need lattice. Could create function makeLatticeTower(height, width, color) group with 4 legs and cross braces. Use cylinders between points. Need helper cylinderBetween(a,b,r,mat). Many meshes. 3 masts at positions around pad maybe (-80,0,-80), (80,0,-80), (0,0,100)? Height 100m. Lattice with 4 legs tapering? Use 4 vertical cylinders and diagonal braces every 10m. Use `THREE.CylinderGeometry` and orient. Could use InstancedMesh for beams to reduce draw calls, but groups okay. Need shadows. 3 masts * ~40 beams = 120 meshes. Tower ~100 beams. Fine.

Launch tower: lattice next to rocket at x=-12? Tower height 95, width 8. Use makeLatticeTower(95, 8). Add umbilical arms maybe boxes extending to rocket at heights. Add elevator? Simple.

Pad: concrete slab 60x60x1 at y=0.5. Flame trench: a rectangular trench from pad center extending +z? Rocket at origin. Flame trench opening under rocket, extends toward camera? Use dark box hole? Can't subtract. Create trench walls and floor below? Ground plane at y=0, pad top y=1. Flame trench as dark rectangular area on pad with side walls. Use box geometry dark at y=0.2, size 12x0.4x40, plus walls. Since pad is solid, overlay dark plane at y=1.01 to look like opening. Add trench side walls. Good.

Steam particles:
Need spawn at pad, roll sideways out of trench along ground and rise. Use arrays of particles with pos, vel, age, life, size, type. At each frame, if thrust >0 and t< maybe, spawn. But if paused, no spawn? Render loop still updates particles? Could update with delta even paused? Fine. Need after burn maybe residual. Use fixed arrays. Use Points with BufferGeometry positions, colors? For steam white, smoke gray. Could use one Points with vertex colors and custom shader alpha per particle? Let's implement custom ShaderMaterial for particles with attributes `aSize`, `aAlpha`, `aColor`? Points with vertex colors and alpha attribute. Vertex shader:
attribute float aSize;
attribute float aAlpha;
attribute vec3 aColor;
varying float vAlpha;
varying vec3 vColor;
void main() {
 vec4 mv = modelViewMatrix * vec4(position,1.0);
 gl_PointSize = aSize * (uScale / -mv.z);
 gl_Position = projectionMatrix * mv;
 vAlpha = aAlpha;
 vColor = aColor;
}
Fragment:
float d = length(gl_PointCoord - 0.5);
float a = smoothstep(0.5, 0.0, d); // soft
a = pow(a, 1.5);
gl_FragColor = vec4(vColor, a * vAlpha);
Need `uScale` maybe renderer height * 0.5 / tan(fov/2) * pixelRatio? Actually gl_PointSize in pixels. For world size s at distance d, projected pixels = s * (height / (2*tan(fov/2))) / d. So uScale = height / (2*tan(fov/2)) * pixelRatio? renderer drawing buffer height. Use `uScale` updated on resize. Set `uScale = window.innerHeight * renderer.getPixelRatio() / (2*Math.tan(fov/2))`. But gl_PointSize max maybe. Use size in meters. For 20m at 100m distance, 20*? height 1000/(2*tan30)=866; /100=8.66*20=173 px. Good.

Need transparent, depthWrite false, blending Normal for smoke. For plume additive separate. Custom shader with `transparent: true`, `depthWrite:false`, `depthTest:true`. Need color space? ShaderMaterial output linear? Renderer tone mapping? ShaderMaterial not tone mapped unless include. Could use colors. Fine.

Particle system:
const MAX_PARTICLES=1200; arrays positions Float32Array(MAX*3), sizes, alphas, colors. Geometry attributes dynamic. Points. CPU arrays for velocity, age, life, active. Spawn ring buffer. Update each frame with dt (clamped maybe 0.05) even if paused? Use elapsed. For each active: age += dt; pos += vel*dt; vel.y += buoyancy? Steam rises. alpha = ...; size grows. If age>life deactivate alpha 0. Need spawn based on sim time? Use real dt and rocket thrust. If paused maybe no spawn? Could still existing. Use `if (!paused && simTime < 200 && simTime >? )`. But render loop step called before update? We'll update particles after step. Use thrust state from physics? Need access. Could expose internal? window.__rocket state doesn't include thrust. We can compute from simTime? Need simTime variable in closure accessible. Use `simT` variable. Spawn if simT < 200 and rocket alt < maybe 500? Actually steam at liftoff. Spawn rate high for first 20s, then less. Use accumulator. At each frame, spawn count = dt * rate. Rate 80/s at t<10, 30/s until 60, then 5/s. Also spawn along trench sideways. Positions around pad: x random -10..10, z random -20..20? Trench extends. Velocity sideways x/z, upward. Color white/gray. At high alt no pad steam visible but still. Could stop after t>60. But requirement large billowing clouds. At t<10 real time 10s, at speed 1, spawn 80/s => 800 particles. Good. At speed 10 after 10s, sim time advances 10x but real dt small; spawn based real dt? Need clouds at liftoff visible. If speed 10 after 10s, steam should still billow but time scale? Could spawn based sim dt? But particle update real time. Use spawn rate * dt * (speed?)? If speed 10, more sim time per real second, but clouds should evolve real time? The scene is time-scaled; particles should also speed? Requirement motion uses delta/elapsed. Could update particles with `dt * speed`? But render loop calls step(min(delta,1/30)*speed). Particles should probably use scaled dt too? But if speed 30, clouds evolve fast. We can update particles with scaled dt (clamped) maybe. But smoke should look. Use `pdt = Math.min(delta, 1/30) * speed`? At speed 30, 1s real =30s sim, clouds fast. Fine. But render delta maybe. Need not call step when paused; particles could still update? Maybe use real delta. Simpler update particles with `dt * (paused?0:speed)`? But paused should freeze? likely. Use simDelta = paused ? 0 : Math.min(delta,1/30)*speed. But if speed 30, particle positions jump. Clamp pdt to 0.1? Hmm.

Need plume flicker uses elapsed real time.

Contrail drift slowly: trail points fixed; could add slight drift? Requirement contrail stays and drifts slowly. Could update line positions with small sinusoidal offset based on age? But trail points are world points; drawn from them. Could modify rendered positions with drift offset based on index/time. But then not exactly trail points. Maybe okay "drawn from trail points" with drift. Simpler line static; "drifts slowly" maybe add small offset in shader? Could animate line material? Not necessary? Need implement. Could create a second line? We can update geometry positions each frame adding drift vector based on point index and elapsed: x += sin(...)*... But then line not exact. Maybe acceptable. Or keep static; contrail stays. "drifts slowly" maybe wind. We can add small horizontal offset to rendered positions based on age. But physics trail points remain. Let's do subtle: for each point i, age = simTime - t_i? We don't store time. Could use index. Offset x = Math.sin(i*0.1 + elapsed*0.05)* (i*0.02) maybe. But at high altitude, line. Fine.

Need `state().speed` current. Viewer choice keys 1,2,3 and buttons. Buttons: no other HTML? "page has no other HTML" but requirement three buttons. Contradiction? We can create buttons via JS and append to body? The page has no other HTML initially; we can create DOM buttons. That's allowed? It says page has no other HTML, but also three buttons. We need create buttons dynamically. Use document.createElement('button'), style, append. That adds HTML but generated. Should be okay. Need overlay. Create overlay div with mission data and speed. Buttons. No external fonts.

Need speed logic:
let viewerSpeed: number | null = null; default speed = simTime < 10 ? 1 : 10. If viewer choice set, use chosen. reset clears viewer choice. state().speed returns current. Need current speed function: if viewerSpeed !== null return viewerSpeed; else simTime <10 ?1:10. But after reset, viewer null. Keys 1,2,3 set x1,x10,x30. Buttons. Need update overlay.

Potential issue: state().speed should reflect current value. If viewer chose 30 at t<10, speed 30. Good.

Paused boolean property. Need window.__rocket.paused. Render loop checks. `paused` property on object. Could define object with paused false. In loop `if (!rocket.paused) rocket.step(...)`. But step method uses closure. Need expose object. We can create `const rocket = { ... }`; assign window.__rocket = rocket. `paused` mutable.

Need reset:
simTime=0; alt=0; vy=0; vx=0; downrange=0; trail.length=0; viewerSpeed=null; maybe reset rocket group position; camera? Should reset camera to initial? likely. Also clear particles? Not specified but maybe. Reset trail same array. Need "time 0, rocket on pad, trail emptied (keep same array object)". Do that. Also reset pitch. Need maybe reset camera. Could.

Step:
function step(dt: number) {
 if (!Number.isFinite(dt) || dt <= 0) { pushTrail(); return; } // if dt 0? maybe push.
 let remaining = dt;
 const maxStep = 0.02;
 while (remaining > 1e-12) {
   const h = Math.min(maxStep, remaining);
   integrate(h);
   remaining -= h;
 }
 pushTrail();
}
But "one per step() call" even if dt huge. Push at end. If dt=0, push. Need if dt negative? ignore? Could treat 0. Use if dt<0 dt=0.
Integrate:
const t = simTime;
const m = massAt(t);
const T = thrustAt(t,m);
const pitch = pitchAt(t);
const g = g0 * (R/(R+alt))^2;
const ax = (T/m)*Math.sin(pitch);
const ay = (T/m)*Math.cos(pitch) - g;
vx += ax*h;
vy += ay*h;
downrange += vx*h; // maybe use x
alt += vy*h;
simTime += h;
if (alt < 0) { alt=0; if (vy<0) vy=0; }
Need if on pad and net acceleration? At t=0, alt=0, vy=0, ay positive, after step alt positive. Fine.
But if after burn descending and alt hits 0, clamp. If alt=0 and vy<0 set 0. If alt=0 and ay negative, next step vy negative then alt negative clamp. Good.
Mass at t: if t < burn 200, m0 + (dry-m0)*(t/200). At t exactly 200 dry. Use t>=200 dry.
Thrust: if t>=200 0 else min(1.3*m0*g0, 3*m*g0). Note at t=0 T=7.014e6.
Pitch: t<=10 0; t>=150 0.5; else 0.5*(t-10)/140. Could smoothstep? Use smoothstep t. `const u=(t-10)/140; return 0.5*u*u*(3-2*u);` This reaches 0.5 at 150 and derivative 0. "starts to grow" yes. But at 10 derivative 0. Fine. Never decreases.
State acc: net vertical acceleration at current t? Should compute using current mass/thrust/pitch/gravity. `const m=massAt(simTime); const T=thrustAt(simTime,m); const pitch=pitchAt(simTime); const g=...; const acc=(T/m)*cos(pitch)-g;` But if on pad and alt=0? It's net vertical acceleration. Good. If after burn T=0, acc=-g. state speed = sqrt(vx^2+vy^2). vel = vy.
Need `state()` returns new object each call. Type.

Trail push: world point of rocket. Rocket group position x=downrange, y=padTop+alt, z=0. But physics alt relative pad. Trail should world points. Use `trail.push({x: downrange, y: PAD_TOP + alt, z: 0})`. Need keep same array. If rocket group position updated in render loop. Good.

Need update rocket group each frame from physics. `rocketGroup.position.set(downrange, PAD_TOP + alt, 0);` But if reset. Also rocket should maybe pitch? The rocket body should tilt with pitch? Real rocket pitches. We can rotate rocket group around z? If thrust vector from vertical in +x direction, rocket tilts +x. Rotation around z negative? A vector up (0,1) rotated around z by -pitch gives (sin pitch, cos pitch)?? Rotation z by angle θ: x' = x cosθ - y sinθ; y'= x sinθ + y cosθ. Up (0,1) -> (-sinθ, cosθ). To get +x, rotate z by -pitch. So rocketGroup.rotation.z = -pitch. But if group origin at base, rotation tilts. Good. But camera target. The plume attached rotates. Need rocket group position at base. Rotation around base. Fine. At high pitch 0.5 rad, rocket tilted. Camera offset maybe world. Good.

But trail points should be rocket base? yes.

Camera:
Need initial camera. `camera.position.set(55, 3, -110); camera.lookAt(0, 35, 0);` Low near pad looking up. FOV 55. Near 0.1 far 2e7. But at high alt, camera near rocket. Need far enough to see Earth curve. 2e7 (20,000 km) enough. Earth radius 6371 km; camera at 100 km, far 20,000 km. Good. Sky sphere 450000. Stars radius maybe 300000. Far 2e7.

Chase:
const towerClear = 95; if alt > towerClear maybe. But at t when alt > 95. Use chaseBlend = smoothstep(80,120,alt). Desired camera = rocket pos + offset rotated? Use offset maybe (-55, 25, -75) relative to rocket? Distance sqrt(3025+625+5625)=96.4. Good. But if rocket tilted, camera not rotate. Use world offset. At high alt, camera should be close. But initial camera far. Lerp with factor 1-exp(-delta*2). Need if reset, set camera initial. Use `camPos.lerp(desired, 1-Math.exp(-delta*3))`. At t<10 speed 1, smooth. Once chase, within 100 after some time. Could use faster. `const follow = alt > 80 ? 1 - Math.exp(-delta*4) : ...`. At alt 95, camera moves. Need look target = rocket pos + (0, 35, 0) maybe center of rocket. But rocket 70m tall, base at alt. Center y = base+35. Camera offset y maybe 20 above base? If look at center, camera at base+25, looking up. At high, see rocket. Use target = rocket pos + (0, 35, 0). Desired camera = rocket pos + (-55, 18, -75) (distance 96). Looking at center. At high alt, camera below center, sees rocket and Earth. Good. But if rocket tilted, target center maybe rotated? Use rocketGroup.localToWorld? Simpler base + (0,35,0). Fine.

Initial camera target maybe rocket center. At t<10, camera fixed? Requirement low camera near pad looking up at liftoff. Could keep fixed until clears tower, then chase. But if rocket rises, fixed camera looking at rocket center. Use camera position fixed initial until alt>80; target follows rocket. Then chase. Smooth. Need camera not go below ground. At high.

Maybe camera should be at (60, 2, -120), target rocket center. At alt 0, looking up. At alt 80, target high. Then chase.

Need camera near rocket within 100m. At alt just >80, camera still far (distance ~150) until lerp. Could set chase start at 60 and faster. But requirement once clears tower. Tower 95. Use alt>90. At 90, camera desired near. Lerp factor maybe 1-exp(-delta*8) to quickly. At speed 10, delta real 1/60, sim dt 0.166, alt increases. Camera catches. Good.

Need resize: camera.aspect, updateProjectionMatrix, renderer.setSize, composer.setSize, bloom resolution? UnrealBloomPass setSize maybe composer handles. Update particle uScale. Need `uScale` uniform reference. Use `particleMaterial.uniforms.uScale.value = ...`.

Need animation loop:
let last = performance.now();
renderer.setAnimationLoop((time) => { const delta = Math.min((time-last)/1000, 0.1); last=time; if (!rocket.paused) rocket.step(Math.min(delta,1/30)*speed()); update visuals with delta, speed; composer.render(); if (!ready) { ready=true; (window as any).__ready=true; } });
But first frame ready after render. Need set after composer.render. Good.
Need speed() uses simTime. But if paused, no step. Render loop calls step(min(delta,1/30)*speed) when not paused. Exactly. Use `const s = speed(); if (!rocket.paused) rocket.step(Math.min(delta, 1/30) * s);` Note delta maybe. Good.
Need update visuals even paused? Use delta for camera smoothing maybe. If paused, camera can still smooth? Fine. Particles maybe freeze? Use pdt = rocket.paused ? 0 : Math.min(delta,1/30)*s. But if paused, no step, but camera smoothing. Good.

Need overlay update each frame. Use DOM text. Speed. Mission data T+ time, altitude km, velocity. Maybe velocity m/s and km/h? Requirement velocity. Show `VEL ${speed.toFixed(0)} m/s`. Altitude km. T+ format. Buttons active.

Need create overlay:
const overlay = document.createElement('div'); style.cssText = `position:fixed;left:12px;top:12px;...`; pointerEvents none? Buttons need pointer. Use overlay with data and buttons. Maybe separate controls. `document.body.appendChild(overlay)`. Buttons with text "x1", "x10", "x30". Add event listeners. Need style. No external fonts.

Need create renderer canvas first? Append. Then overlay. Body margin. Use `document.body.style.margin='0'; document.body.style.overflow='hidden';` and background black.

Need no external assets. All canvas.

Need geometry details.

Let's plan code structure:

Imports.

Constants:
const G0=9.81, EARTH_R=6371000, M0=550000, DRY=220000, BURN=200, PAD_TOP=1.2 maybe.

Renderer setup.
Scene, camera.
Sky, stars, sun, hemi, fog.
Materials/textures functions.
World creation.
Rocket creation.
Particles.
Trail line.
Physics.
UI.
Loop.

Need ensure strict types. Use explicit types for arrays, callbacks. Avoid implicit any. For `window as any` okay. For event listeners, `(e: KeyboardEvent)`. For buttons, `(e: Event)`? addEventListener callback no need param if not used. Use `() =>`.

Potential TS issues with `THREE.ShaderMaterial` uniforms types. Use `const uniforms = { uScale: { value: 1 } }` inferred. Fine.
`new THREE.BufferAttribute(this.positions, 3)` etc.
`geometry.setAttribute('aSize', new THREE.BufferAttribute(this.sizes,1));`
Need dynamic usage: `attr.setUsage(THREE.DynamicDrawUsage);` BufferAttribute has setUsage? Yes.
Need update `attr.needsUpdate = true`.

Canvas texture:
function makeCanvasTexture(width:number,height:number,draw:(ctx:CanvasRenderingContext2D)=>void): THREE.CanvasTexture { const canvas=document.createElement('canvas'); canvas.width=width; canvas.height=height; const ctx=canvas.getContext('2d'); if (!ctx) throw new Error('2d context'); draw(ctx); const tex=new THREE.CanvasTexture(canvas); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=4; return tex; }
Need renderer capabilities? `renderer.capabilities.getMaxAnisotropy()` after renderer. Use 4.

Ground texture: 512, fill base, random circles. Need deterministic? Use Math.random. Fine.
Concrete texture: gray noise, cracks.
Vegetation texture: green blobs.

Materials:
const groundMat = new THREE.MeshStandardMaterial({ map: groundTex, roughness:1, metalness:0 });
groundTex.wrapS=RepeatWrapping; wrapT; repeat.set(80,80) maybe. But plane 200000, repeat huge. Use repeat 100. Need texture.

Ocean material maybe MeshStandardMaterial with map? Create ocean canvas with blue gradient/noise. Or use MeshPhysicalMaterial. Use map repeat. Plane.

Sky:
const sky = new Sky(); sky.scale.setScalar(450000); scene.add(sky);
const skyUniforms = sky.material.uniforms; // type any? `sky.material` is ShaderMaterial? In @types/three Sky extends Mesh with material ShaderMaterial. Access uniforms. Set.
skyUniforms.turbidity.value = 10; rayleigh 2; mieCoefficient 0.005; mieDirectionalG 0.8.
Need `sky.material.uniforms` maybe property exists. Use `const skyMat = sky.material as THREE.ShaderMaterial;`.
Set `skyMat.uniforms['turbidity'].value = ...` to avoid property. Strict no index? `uniforms['turbidity']` okay.

Stars:
Create BufferGeometry positions on sphere radius 300000. Need random. 2000 stars. PointsMaterial size 2? sizeAttenuation false? If false size in pixels. Use size 1.5, transparent, opacity 0, depthWrite false, fog false. `material.fog = false` property? PointsMaterial has fog boolean. Set. `stars.renderOrder=2`. Add.
Need stars visible above 70. Update opacity = smoothstep(70000,100000,alt). At ground 0. But if sky visible, stars may be behind. Hide? Set stars.visible = alt > 60000. Material opacity. Good.
Need maybe stars positions relative to camera? If camera moves 100km, sphere radius 300000 centered at origin; still okay. At alt 100km, inside. At downrange maybe hundreds km, still. Fine.

Sun:
const sun = new THREE.DirectionalLight(0xfff2e0, 3.0); sun.position.set(120,180,80); sun.castShadow=true; shadow map 2048; camera left/right etc. Need target at (0,0,0). Add. As rocket ascends, shadow camera only pad. Fine.
Maybe sun position relative? Keep.
Hemi light 0x9fc4e8, 0x4a3a2a, 0.6.
Ambient maybe.

Fog:
const fog = new THREE.FogExp2(0xb9c9d8, 0.00006); scene.fog=fog.
At high update density = 0.00006 * Math.exp(-alt/25000) maybe. At 100km ~0.000001? Actually exp(-4)=0.018 => 1e-6. Good. At 70km 3.6e-6. Fine. Maybe set 0 above 80km.

World:
- ground plane: PlaneGeometry(200000, 16000) rotated -PI/2, position z=-2000? Need from z=-10000 to 6000. center z=-2000. y=-0.05. Material ground. receiveShadow.
But camera near pad at z=-110, ground extends. Good.
- ocean plane: PlaneGeometry(600000, 600000) rotated, position z=306000? If size 600000, center z=306000 gives near edge z=6000. y=-0.2. Material ocean. receiveShadow? no.
- beach strip maybe at z=5900, width 200000 depth 200, sand color. Add.
- roads: create plane strips dark. Maybe along x at z=-50? Use BoxGeometry thin. Roads around pad. Low buildings boxes.
- vegetation: InstancedMesh of IcosahedronGeometry(1,0) or Dodecahedron. Count 800. Place random x [-1500,1500], z [-1500,5500], avoid pad radius 100. Scale random 2-8, y scale. Material map vegetation. castShadow maybe false for perf. receiveShadow. Need matrix. Use dummy Object3D.
- low buildings: 20 boxes random around, sizes. Use MeshStandardMaterial colors. Add roofs. Could use InstancedMesh? Simple group.

Pad:
const padMat = concreteMat.
pad slab BoxGeometry(70,1.2,70) at y=0.6. receiveShadow.
Maybe circular? Box.
Flame trench: dark box/plane at y=1.22 size 14x0.1x50 at z=0? Actually rocket at center, trench extends +z? Use plane. Add side walls boxes at x ±7, y=1.5, z=0, size 1x2x50 dark concrete. Add trench floor dark at y=1.21.
Need pad top y=1.2. PAD_TOP=1.2.
Tower at x=-14,z=0. makeLatticeTower(95,7). Add arms at y 20,40,60,80 extending +x length 10. Use boxes.
Lightning masts at (-70,0,-70), (70,0,-70), (0,0,90) maybe. Height 110. Use lattice.
Need masts around pad. Add.

Lattice function:
function makeLatticeTower(height:number, width:number, material:THREE.Material): THREE.Group {
 const group=new THREE.Group();
 const legR=0.18;
 const half=width/2;
 // 4 legs slightly tapered? vertical
 const legGeo = new THREE.CylinderGeometry(legR, legR, height, 6);
 for (const sx of [-1,1]) for (const sz of [-1,1]) { const leg=new THREE.Mesh(legGeo, material); leg.position.set(sx*half, height/2, sz*half); leg.castShadow=true; group.add(leg); }
 // horizontal rings every 8m
 const ringGeo = new THREE.CylinderGeometry(0.12,0.12,1,5); // unit height? Need between points.
 // Use cylinderBetween helper with geometry unit height and scale.
 const braceMat = material;
 for (let y=0; y<height; y+=8) {
   const y2=Math.min(y+8,height);
   // horizontal at y
   addBeam(group, new Vector3(-half,y,-half), new Vector3(half,y,-half), 0.12, braceMat);
   ...
   // diagonals on 4 sides
   addBeam(... alternating)
 }
 return group;
}
Need helper addBeam(group, a,b,r,mat):
const dir = new THREE.Vector3().subVectors(b,a); const len=dir.length(); const geo = new THREE.CylinderGeometry(r,r,1,5); const mesh = new THREE.Mesh(geo,mat); mesh.position.copy(a).add(b).multiplyScalar(0.5); mesh.scale.y=len; mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize()); group.add(mesh); castShadow.
But creating geometry per beam expensive. Could reuse unit cylinder geometry and scale. Use global `beamGeo = new THREE.CylinderGeometry(1,1,1,5);` and scale x/z radius, y length. But radius scaling. `mesh.scale.set(r, len, r)`. Good. Use one geometry. Need material. Add. This reduces geometry. For legs, use same beamGeo scaled. But cylinder radius 1. Use mesh.scale.set(legR,height,legR). Good.
Need `addBeam` uses global beamGeo. Define before. Use `const beamGeo = new THREE.CylinderGeometry(1,1,1,5);` and `const beamMat = new THREE.MeshStandardMaterial({color:0x8a8f96, roughness:0.7, metalness:0.6});`. But material maybe. Use.
Need `mesh.castShadow = true;` for all. Many shadows. Fine.

Tower arms: boxes.

Rocket:
const rocketGroup = new THREE.Group(); scene.add.
Body: CylinderGeometry(1.85,1.85,55,32,1,false) at y=3+27.5=30.5? Engine section 0-3, body 3-58. Use body height 55 center 30.5. Material map bodyTex. Need map on cylinder. `MeshStandardMaterial({map: bodyTex, roughness:0.45, metalness:0.05})`. White.
Interstage: CylinderGeometry(1.9,1.9,3,32) at y=59.5? Body top 58. Interstage 58-61. Dark band maybe 1.8 height at 58? Add cylinder dark at y=58.5 height 1.2. Then interstage composite dark? Requirement visible interstage and darker band. Add interstage cylinder color 0x2b2b2b at y=59.5 height 3. Add band cylinder 0x111 at y=58.2 height 0.8.
Fairing: nose 61-70. Use LatheGeometry? Create profile points for nose: radius 1.85 at y=0, radius 1.85 at 5, then taper to 0 at 9. Lathe around y. Use LatheGeometry(points,32). Points Vector2(radius, y). Position y=61. Material white. Add.
Engine section: CylinderGeometry(1.85,1.85,3,32) at y=1.5, dark metal. Nozzles: 9 cones at y=0.2? Nozzle geometry CylinderGeometry(0.18,0.35,1.2,12,1,true) maybe. Place around radius 1.1 at angles. Cone open. Material dark metal, maybe emissive? Add. Nozzle bottom at y=0? If height 1.2 center y=0.6, bottom 0. Good. Rocket base at y=0. Nozzles extend to 0. Fine. Add 9.
Markings: body map. Need flag/lettering. Canvas 1024x512. Draw white background, black text "FALCON 9" maybe vertical? Since cylinder wraps, text appears around. Draw flag at x=100,y=100, text. Use `ctx.fillStyle='#111'; ctx.font='bold 80px Arial'; ctx.fillText('FALCON 9', 300, 180);` etc. Need readable. Add "SPACEX" maybe. Since no external fonts, Arial is system but not network. Fine.
Could add a small flag texture on a plane attached? Requirement markings drawn on canvas texture. Body map enough.
Need body material map with white. `map.colorSpace = SRGBColorSpace`.

Plume:
const plumeGroup = new THREE.Group(); rocketGroup.add(plumeGroup); plumeGroup.position.y = -0.1? Nozzles at 0, plume extends negative. Create core mesh CylinderGeometry(0.35,1,1,16,1,true) with top radius 0.35 bottom 1. Material MeshBasicMaterial color 0xfff2b0, transparent true, opacity 0.95, blending Additive, depthWrite false, side DoubleSide. Outer similar color 0xff7a1a opacity 0.5. Need scale. `core.position.y=-0.5` initially; scale set each frame. But if scale.y length, position.y = -length/2. Set in update.
Mach diamonds: group of 5 octahedron meshes with additive material, positions along y negative. Scale with length. Could create `diamondGroup` and update positions. Use `new THREE.OctahedronGeometry(0.5,0)` material. Place at y=-i*...; scale. But if plume length changes, update. Add.
Plume light: PointLight(0xffb060, 0, 300, 2) at rocket base? Add to scene, position rocket base. Intensity flicker. Need physically correct? Use intensity maybe 5000? Three r155 physically correct lights? PointLight intensity in candela; with tone mapping. Use 20000? At distance 100, illuminance. Need bright. Set intensity 50000? Could be too. Use 20000. Distance 400. Decay 2. Update. Also add a second light? One.
Need plume visible after burn? If t>=200 thrust 0, hide plume. `plumeGroup.visible = T>0`. Light intensity 0.

Contrail line:
const MAX_TRAIL=20000; positions Float32Array(MAX*3); geometry setAttribute; line material. `line.frustumCulled=false`. Add.
Update each frame:
const n=Math.min(trail.length, MAX_TRAIL); for i... positions. If trail length > MAX, use last MAX? But requirement all? Use last MAX. Could use all if <=. `const start = Math.max(0, trail.length-MAX_TRAIL);` fill. drawRange. Need line visible. Add drift: for i, point = trail[start+i]; age? use i. `const drift = Math.sin(i*0.05 + elapsed*0.1) * Math.min(20, i*0.05);` x += drift; z += cos... But at high altitude, drift. Might distort. Use small.
Need line positions y world. Good.

Particles:
Class? Could use plain object. Need strict. Define interface Particle arrays. Simpler:
const MAX_PARTICLES=1500;
const pPositions = new Float32Array(MAX*3);
const pSizes = new Float32Array(MAX);
const pAlphas = new Float32Array(MAX);
const pColors = new Float32Array(MAX*3);
const pVel = new Float32Array(MAX*3);
const pAge = new Float32Array(MAX);
const pLife = new Float32Array(MAX);
const pActive = new Uint8Array(MAX);
let pCursor=0;
let spawnAcc=0;
Geometry attributes. ShaderMaterial.
Need initialize alphas 0.
Spawn function:
function spawnParticle(x,y,z,vx,vy,vz,size,life,r,g,b) { const i=pCursor; pCursor=(pCursor+1)%MAX; ... pActive[i]=1; pAge[i]=0; ... colors; sizes; }
Update:
function updateParticles(dt:number, simT:number) {
 if (dt>0) {
   const rate = simT < 12 ? 90 : simT < 40 ? 35 : simT < 80 ? 8 : 0;
   spawnAcc += rate * dt;
   while (spawnAcc >=1) { spawnAcc-=1; spawn... }
   for i active: age+=dt; if age>life deactivate; else pos += vel*dt; vel.y += 0.6*dt? buoyancy; vel.x *= (1-0.2dt); size += growth*dt; alpha = ...; 
 }
 update attributes needsUpdate.
}
Need spawn positions: around trench. Trench extends z? Let's set trench along z from -25 to 25. Spawn at x random -8..8, y=PAD_TOP+0.5, z random -20..20. Velocity sideways: choose angle, speed 8-20, vy 2-8. For billowing roll sideways out of trench along ground then rise: initial vy small, vx/vz large. Add buoyancy after age. Use `pVel[i*3+1] += 1.5*dt` maybe. But if dt large. Clamp. Size 8-20, grows 2/s. Life 8-15. Color white/gray. For smoke maybe gray. Use color based random: steam white (0.9,0.92,0.95), smoke (0.55,0.55,0.55). At liftoff lots white.
Need spawn rate scaled? Use dt already scaled. If speed 30, dt maybe 0.5, rate 90 =>45 particles per frame. Fine. But pdt clamp? In loop `const simDelta = rocket.paused ? 0 : Math.min(delta,1/30)*speed();` updateParticles(simDelta, simTime). If speed 30, simDelta up to 1.0? Actually min(delta,1/30)=0.033*30=1.0. That's large, particles jump. Could clamp particle dt to 0.1? But then not time-scaled. Use `const pdt = Math.min(simDelta, 0.1);` for stability. Spawn uses pdt. Fine.

Need particle shader with `uScale`. Vertex:
uniform float uScale;
attribute float aSize;
attribute float aAlpha;
attribute vec3 aColor;
varying float vAlpha;
varying vec3 vColor;
void main() {
 vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
 gl_PointSize = aSize * (uScale / max(0.001, -mvPosition.z));
 gl_Position = projectionMatrix * mvPosition;
 vAlpha = aAlpha;
 vColor = aColor;
}
Fragment:
varying float vAlpha; varying vec3 vColor;
void main() {
 vec2 c = gl_PointCoord - vec2(0.5);
 float d = length(c);
 float a = smoothstep(0.5, 0.05, d);
 a = pow(a, 1.6);
 if (a * vAlpha < 0.003) discard;
 gl_FragColor = vec4(vColor, a * vAlpha);
}
Need color space? ShaderMaterial toneMapped? Set `toneMapped: false`? If false, colors not tone mapped. But bloom? Smoke not. Use `toneMapped: false` maybe. For plume additive, toneMapped false? Bloom. Fine.
Need `depthWrite:false`, `transparent:true`, `blending:THREE.NormalBlending`. For smoke. `depthTest:true`.
Need `uScale` update. `particleMaterial.uniforms.uScale.value = ...`.

Plume materials maybe MeshBasicMaterial toneMapped false? Bloom threshold. Use `toneMapped:false` for bright. But renderer tone mapping? MeshBasicMaterial toneMapped default true. Set false to keep bright. Bloom sees. Good.

Need update plume:
function updatePlume(alt:number, t:number, elapsed:number) {
 const m=massAt(t); const T=thrustAt(t,m); const active=T>0;
 plumeGroup.visible=active; plumeLight.intensity = active ? ... : 0;
 if (!active) return;
 const thin = 1 - Math.exp(-alt/25000); // 0..1
 const length = 8 + 120*thin; // at 100km 120
 const width = 1.2 + 10*thin;
 core.scale.set(width*0.45, length, width*0.45); core.position.y = -length/2;
 outer.scale.set(width, length*1.1, width); outer.position.y = -length*0.55;
 // flicker
 const flick = 0.85 + 0.15*Math.sin(elapsed*37.0) + 0.08*Math.sin(elapsed*91.0);
 core.material.opacity = 0.9*flick; outer.material.opacity=0.45*flick;
 // diamonds
 for i... position.y = -length*(0.15+0.15*i); scale...
 plumeLight.position.set(rocketGroup.position.x, rocketGroup.position.y+0.5, rocketGroup.position.z); intensity = (T/7e6)* (30000 + 20000*flick) maybe. Need physically. Use 30000.
}
Need plume group rotates with rocket. Good.

Need rocket update:
rocketGroup.position.set(downrange, PAD_TOP+alt, 0);
rocketGroup.rotation.z = -pitch;
But if rotation around base, body tilts. The plume extends along local -y, so tilted. Good.
Need trail point at base. Good.

Need camera target with rocket center. If rocket tilted, center maybe base + rotated (0,35,0). Could compute `const center = new THREE.Vector3(0,35,0).applyAxisAngle(zAxis, -pitch).add(rocketGroup.position);` But simpler. Use `rocketGroup.localToWorld(new Vector3(0,35,0))` but localToWorld requires updateMatrixWorld. Could. Use temp. At high pitch, center shifts. Camera target. But desired camera offset world. Fine.
Need avoid allocations per frame? okay.

Camera initial:
const camPos = new THREE.Vector3(55, 3, -110); camera.position.copy(camPos); const camTarget = new THREE.Vector3(0,35,0); camera.lookAt(camTarget);
In loop:
const base = rocketGroup.position;
const center = tempCenter.set(0,35,0).applyAxisAngle(zAxis, -pitch).add(base); // but applyAxisAngle mutates. Use temp.
const chase = alt > 90;
let desiredPos, desiredTarget;
if (!chase) { desiredPos = initialCamPos; desiredTarget = center; } else { desiredPos = tempDesired.copy(base).add(chaseOffset); desiredTarget=center; }
But if not chase, camera fixed at initial. At alt 90, switch. Lerp. Need `camPos.lerp(desiredPos, 1-Math.exp(-delta* (chase?6:2)))`. But if not chase, camera fixed. At chase, desired. Need camera position not below ground. Use.
`camTarget.lerp(desiredTarget, 1-Math.exp(-delta*8)); camera.position.copy(camPos); camera.lookAt(camTarget);`
At reset set camPos initial, camTarget center. Need reset function can access camera vars defined later? Physics object created after camera? We can define reset closure referencing variables declared later with let? Need order. We can create physics after all variables. Or reset function uses `resetCamera` function defined later? Function declarations hoisted. Simpler define physics near end after camera variables. But window.__rocket needed. Fine.

Need speed UI:
let viewerSpeed: number | null = null;
function currentSpeed(): number { if (viewerSpeed !== null) return viewerSpeed; return simTime < 10 ? 1 : 10; }
Need state speed. `speed: currentSpeed()`.
Buttons event set viewerSpeed. Need update active classes. `setSpeed(v:number)`.
Keys: '1','2','3'. Use e.key.
Need overlay text update:
const t = simTime; altKm = alt/1000; vel = vy; speed = currentSpeed(); `T+ ${formatTime(t)}  ALT ${altKm.toFixed(2)} km  VEL ${vy.toFixed(0)} m/s  x${speed}`. Maybe speed.
Need `formatTime`: mm:ss.
Need update each frame. Buttons active. Could update only when changed. Fine.

Need reset clears viewer choice, trail length 0, simTime 0, alt 0, vy 0, vx 0, downrange 0, camera reset, particles? Not required but maybe clear. Could reset particles alphas 0. But keep? Reset should rocket on pad trail emptied. Could clear particles too. Do.
Need reset also plume update? next frame.

Need `paused` property. When paused true, render loop no step. But particles? We'll freeze. UI still.

Need expose:
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocket;
Need after first frame ready.

Need compile strict. Potential issues:
- `sky.material.uniforms` type: `sky.material` maybe `ShaderMaterial` but @types Sky class has `material: ShaderMaterial`. Use `const skyMat = sky.material as THREE.ShaderMaterial;`.
- `renderer.outputColorSpace = THREE.SRGBColorSpace;` exists.
- `renderer.toneMapping = THREE.ACESFilmicToneMapping;`
- `renderer.shadowMap.type = THREE.PCFSoftShadowMap;`
- `composer` types.
- `UnrealBloomPass` constructor resolution Vector2.
- `OutputPass` import. In older three maybe OutputPass exists. Use.
- `EffectComposer` setPixelRatio? composer.setPixelRatio? EffectComposer has setPixelRatio. Use maybe.
- `renderer.setAnimationLoop((time: number) => {...})` callback type maybe `((time: number, frame?: XRFrame) => void) | null`. Our function with one param okay? Type compatibility: a function with fewer params is okay. Use `(time: number) => {}`.
- `performance.now()`.
- `document.body.appendChild`.
- `ctx` possibly null; throw.
- `CanvasRenderingContext2D` type available.
- `THREE.MathUtils.smoothstep`? Use own.
- `THREE.DynamicDrawUsage`.
- `BufferAttribute` needs `new THREE.BufferAttribute(pPositions,3)`; setUsage.
- `geometry.setAttribute('position', ...)`.
- `Points` material ShaderMaterial.
- `LineBasicMaterial` linewidth ignored.
- `Line` geometry drawRange.
- `InstancedMesh` setMatrixAt.
- `Object3D` dummy.
- `MeshStandardMaterial` map.
- `texture.repeat.set`.
- `texture.wrapS = THREE.RepeatWrapping`.
- `texture.colorSpace = THREE.SRGBColorSpace`.
- `renderer.capabilities.getMaxAnisotropy()`.
- `new THREE.CanvasTexture(canvas)`.

Need maybe `THREE.SRGBColorSpace` exists in newer. If @types older? likely. Could use `THREE.SRGBColorSpace`. Good.

Need handle `window.innerWidth` etc.

Need no external network. Canvas only.

Need code length. Let's write carefully.

Potential physics issue: At t=0, if step called with dt, rocket lifts. But `alt` is base altitude. `rocketGroup.position.y = PAD_TOP + alt`. Trail y. Good.

Need "mass falls linearly from m0 to dry during burn." At t>=200 dry. Thrust zero after burn. Good.

Need "limited to 3*m*g0 (throttle)" Use min. At t near 200, T cap. Good.

Need "Pitch ... reaching about 0.5 rad at 150 s, never decreases." Use smoothstep. At t<10 0. At t>=150 0.5. Good.

Need "vertical and horizontal acceleration from thrust component and gravity." We do. But state acc only vertical. speed includes horizontal. Good.

Need "fixed substep at most 0.02 s." We use while. For dt huge, loop. Could optimize by if remaining > 0.02. Fine.

Need "rocket cannot go below pad." Clamp alt. But if alt=0 and vy positive, okay. If after step alt<0, set alt=0 and vy=0. But if descending and hits pad, horizontal continues. Fine.

Need "trail one per step() call." We push after integration. If dt=0, push duplicate. Fine.

Need "paused boolean (when true, render loop does not call step())." We check. Good.

Need "Playback speed ... 1 for liftoff (t < 10 s) and then 10, unless viewer chose." currentSpeed uses simTime. If viewer chose, always. reset clears. Good.
Need "state().speed returns current value." yes.
Need "Show speed and mission data overlay." yes.

Need "Camera low near pad looking up at liftoff; once rocket clears tower viewer travels with it, close within about 100m." Our chase offset distance ~96. But camera smoothing may lag. At alt >90, desired. Use fast. At t with speed 10, alt increases quickly. Need within 100 eventually. Good.
Need "Smooth camera motion." lerp.

Need "Sky from blue at ground to black at 100 km. Stars above 70 and clearly above 100. Drive sky from altitude." We update background color and sky visibility. Need maybe at ground sky visible. At alt > 65000 hide. Background color interpolation from 0x9fc4e8 to black. At 100km black. Stars opacity smoothstep 70-100. Good.
Need "aerial perspective distant paler and bluer." Fog. Good.
Need "bloom for flame." composer.
Need "shadows from sun." renderer shadowMap, sun castShadow, meshes cast/receive.
Need "procedural textures concrete, ground, vegetation." yes.
Need "large billowing white steam and smoke clouds roll sideways out of flame trench along ground and then rise. Build from many soft particles." yes.
Need "Ascent plume grows longer/wider as air thins; contrail stays and drifts slowly." yes.
Need "No external assets." yes.

Need maybe launch pad at Cape Canaveral with ocean horizon behind pad. Our ocean at +z. Camera at z=-110 looking toward +z, ocean behind rocket. Good.

Need low buildings and roads. yes.

Need "Falcon-9-like rocket about 70m tall, 3.7m diameter, mass..." Our body radius 1.85 diameter 3.7, total 70. Good.

Need "engine section with nozzles" yes.

Need "markings flag and lettering drawn on canvas texture" yes.

Need "physically based materials" MeshStandard/Physical.

Need "flickering light from plume lights pad and rocket" PointLight.

Need "Mach diamonds welcome" yes.

Need "contrail visible white drawn from trail points" yes.

Need maybe trail line should be visible at high altitude against black. White. Good.

Need maybe line positions update with drift. Use `elapsed` real. Fine.

Need "trail emptied keep same array object" reset `trail.length=0`. Good.

Need "window.__rocket" object. We assign.

Need "After first frame rendered set __ready true." In loop after composer.render. Good.

Need maybe if composer fails? no.

Need code.

Let's write code with sections.

Potential issue with `makeLatticeTower` using global beamGeo and addBeam. Need define before function. Use `const beamGeo = new THREE.CylinderGeometry(1,1,1,5);` But if used for legs with scale radius, okay. `addBeam` creates mesh with geometry shared. For each beam, `mesh.scale.set(radius, length, radius);` But cylinder axis y. Quaternion. Position midpoint. Good.
Need `mesh.castShadow = true;` receive? no.
Need material maybe `towerMat`.

Potential issue `new THREE.CylinderGeometry(1,1,1,5)` with radial segments 5. Fine.

Need `addBeam` direction normalize mutates dir. If len 0 skip.
```
function addBeam(group: THREE.Group, a: THREE.Vector3, b: THREE.Vector3, radius: number, mat: THREE.Material): void {
 const dir = new THREE.Vector3().subVectors(b,a);
 const len = dir.length();
 if (len < 1e-6) return;
 const mesh = new THREE.Mesh(beamGeo, mat);
 mesh.position.copy(a).add(b).multiplyScalar(0.5);
 mesh.scale.set(radius, len, radius);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
 mesh.castShadow = true;
 group.add(mesh);
}
```
Need `mesh.position.copy(a).add(b).multiplyScalar(0.5);` This mutates mesh.position only. Good.

Lattice:
```
function makeLatticeTower(height:number,width:number,mat:THREE.Material): THREE.Group {
 const g=new THREE.Group();
 const h=width/2;
 const legR=0.18;
 for (const sx of [-1,1]) for (const sz of [-1,1]) {
   const a=new THREE.Vector3(sx*h,0,sz*h);
   const b=new THREE.Vector3(sx*h,height,sz*h);
   addBeam(g,a,b,legR,mat);
 }
 for (let y=0; y<height; y+=8) {
   const y2=Math.min(y+8,height);
   // horizontal at y on 4 sides
   addBeam(g,new THREE.Vector3(-h,y,-h),new THREE.Vector3(h,y,-h),0.1,mat);
   ...
   // diagonals alternate
   const flip = (Math.floor(y/8)%2===0)?1:-1;
   // side z=-h
   addBeam(g,new THREE.Vector3(-h,y,-h),new THREE.Vector3(h,y2,-h),0.09,mat);
   addBeam(g,new THREE.Vector3(h,y,-h),new THREE.Vector3(-h,y2,-h),0.09,mat);
   ...
 }
 return g;
}
```
This creates many beams. For 3 masts + tower ~ (95/8=12)* (4 horiz +8 diag)=144 per tower *4=576 meshes. Plus legs. Okay maybe 600 draw calls. Could be heavy but okay. Need performance. Could reduce segments 10m. 95/10=10. 4 towers 400. Fine. Use step 10. Good.

Need lightning masts maybe 3. Tower. 4 lattice. 400 meshes. Fine.

Need buildings maybe 30. Vegetation instanced 1000 one draw. Good.

Need shadows from 400 meshes may be heavy. Could set castShadow only for tower? 400 shadow draw calls. Might be okay. To optimize, set castShadow false for lattice? But requirement shadows. Pad/rocket cast. Lattice can cast. Maybe okay. Use 2048 shadow map. Fine.

Need rocket castShadow. Body etc.

Need sun shadow camera bounds: left -120 right 120 top 120 bottom -120 near 1 far 500. Position (120,180,80). Target (0,0,0). Good.

Need renderer physically correct? `renderer.useLegacyLights = false` maybe removed. Don't set.

Need `scene.add(sun.target);`.

Need ground receiveShadow.

Need ocean maybe no shadow.

Need `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));`

Need composer:
```
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene,camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.6, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass());
```
Need OutputPass maybe applies tone mapping. Renderer toneMapping ACES. Good.
Need composer.setSize on resize. `composer.setPixelRatio`? EffectComposer has setPixelRatio. Use `composer.setPixelRatio(renderer.getPixelRatio())` maybe. On init after renderer. On resize. But if setPixelRatio exists. Use.

Need `renderer.setSize(window.innerWidth, window.innerHeight); composer.setSize(...)`.

Need animate:
```
let lastTime = performance.now();
let firstFrame = true;
renderer.setAnimationLoop((time: number) => {
 const delta = Math.min((time - lastTime) / 1000, 0.1);
 lastTime = time;
 const sp = currentSpeed();
 if (!rocket.paused) {
   rocket.step(Math.min(delta, 1/30) * sp);
 }
 updateWorld(delta, sp);
 composer.render();
 if (firstFrame) { firstFrame=false; (window as any).__ready=true; }
});
```
Need updateWorld uses simTime. If paused, no step but update visuals with delta. For particles, use `const simDelta = rocket.paused ? 0 : Math.min(delta,1/30)*sp;` But if paused, existing particles freeze. Good. However camera smoothing should use delta even paused. updateWorld(delta, sp) can compute pdt. Need not step. Good.
Need `updateWorld` updates rocket position, plume, particles, trail, camera, sky, overlay.
Need if paused, rocket position still from state. Fine.
Need first frame after update and render. Good.

Need `delta` could be negative? no.

Need reset camera variables accessible. Define camera state before physics. We'll define all before physics.

Order:
1 imports/constants
2 renderer/scene/camera/lights/sky/stars/fog
3 textures/materials/helpers
4 world
5 rocket/plume
6 particles
7 trail
8 camera state variables
9 physics state variables and functions
10 UI
11 loop
Need physics reset references camera state and particles arrays defined. Good.

Need `speed` function uses simTime. Define before rocket object? `let simTime=0; let viewerSpeed: number|null=null; function currentSpeed...` before object. Good.

Need `state()` method uses `massAt`, etc. Define functions before object.

Need `step` method uses pushTrail. Define.

Need `reset` uses resetCamera function. Define `function resetCamera(): void { ... }` before object. It uses camera, camPos, camTarget, initialCamPos. Good.

Need particle reset function. Define.

Need UI buttons need setSpeed. Define before.

Need `rocket` object:
```
const rocket = {
  paused: false,
  reset(): void { ... },
  step(dt: number): void { ... },
  state(): { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number } { ... },
  trail: trail,
};
(window as any).__rocket = rocket;
```
Type inference okay. `trail` type `Array<{x:number;y:number;z:number}>`.
Need `paused` boolean mutable. Good.

Need `state` return type maybe explicit. Fine.

Need `step` method with `this`? no.

Need `pushTrail`:
```
function pushTrail(): void {
 const p = rocketGroup.position; // but rocketGroup defined before physics. yes.
 trail.push({ x: downrange, y: PAD_TOP + alt, z: 0 });
}
```
But rocketGroup position may not yet updated when step called? We use downrange/alt directly. Good. If step called before first render, trail y correct. Use downrange. Good.
Need trail array same object. yes.

Need `reset`:
```
simTime=0; alt=0; vy=0; vx=0; downrange=0; viewerSpeed=null; trail.length=0; resetParticles(); resetCamera(); updateSpeedButtons();
```
Need `updateSpeedButtons` defined later? Function declaration hoisted. But it references buttons maybe defined later with const? If reset called after init, okay. But function declaration can reference const in TDZ only if called before init. Reset not called before. Fine. However `resetCamera` uses `initialCamPos` const defined before. Good.
Need `resetParticles` uses arrays defined before. Good.

Need `currentSpeed` uses simTime. Good.

Need `state` acc uses `netVerticalAccel()`.
```
function netVerticalAccel(): number {
 const m = massAt(simTime);
 const T = thrustAt(simTime, m);
 const pitch = pitchAt(simTime);
 const g = gravityAt(alt);
 return (T / m) * Math.cos(pitch) - g;
}
```
At t=0, T/m=12.75? 7.014e6/550k=12.75; cos0; g=9.81 =>2.94. Good.
Need if after burn T=0, acc=-g. Good.

Need `speed` magnitude. `Math.hypot(vx, vy)`? Use Math.sqrt. `Math.hypot` okay. Return.

Need `integrate(h)`:
```
const m = massAt(simTime);
const T = thrustAt(simTime, m);
const pitch = pitchAt(simTime);
const g = gravityAt(alt);
const ax = (T/m) * Math.sin(pitch);
const ay = (T/m) * Math.cos(pitch) - g;
vx += ax*h;
vy += ay*h;
downrange += vx*h;
alt += vy*h;
simTime += h;
if (alt < 0) { alt=0; if (vy<0) vy=0; }
```
Need if alt=0 and vy negative, set. But if alt<0 due to step, set. Good.
Potential issue at t=0, if h small, alt positive. Fine.
Need if after burn descending and alt hits 0, vy=0. Good.
Need if `alt` becomes negative but vy positive? impossible. Fine.

Need `step(dt)`:
```
function step(dt:number): void {
 if (!Number.isFinite(dt) || dt <= 0) { pushTrail(); return; }
 let remaining = dt;
 while (remaining > 1e-12) {
   const h = Math.min(0.02, remaining);
   integrate(h);
   remaining -= h;
 }
 pushTrail();
}
```
If dt huge, loop. Fine.
Need if dt is Infinity? Number.isFinite false -> push. But "any dt" maybe Infinity not. Fine.
Need one per step call. yes.

Need `reset` trail emptied but same array. yes.

Need update rocket:
```
rocketGroup.position.set(downrange, PAD_TOP + alt, 0);
rocketGroup.rotation.z = -pitchAt(simTime);
```
But if paused and reset, okay.
Need if rocket group rotation around base, position base. Good.

Need trail line update. Use `trail` array. Need if trail length > MAX. Use start. For each i, point. Add drift:
```
const drift = Math.sin(i*0.08 + elapsed*0.15) * Math.min(30, i*0.08);
positions[j] = p.x + drift;
positions[j+1] = p.y;
positions[j+2] = p.z + Math.cos(i*0.06 + elapsed*0.12) * Math.min(20, i*0.05);
```
At high i, drift up to 30m. Contrail drifts. Fine.
Need line geometry drawRange. `trailGeom.setDrawRange(0, n);` `trailAttr.needsUpdate=true;`.
Need line visible if n>1.

Need sky update:
```
const altKm = alt/1000;
const skyFade = smoothstep(55000, 80000, alt); // 0 ground 1 high
sky.visible = alt < 70000;
const bg = new THREE.Color(0x9fc4e8).lerp(new THREE.Color(0x000000), smoothstep(30000,100000,alt));
scene.background = bg; // but scene.background type Color|Texture|null. Assign Color.
```
Need avoid new Color each frame? Use temp colors. Define `const bgGround = new THREE.Color(0x9fc4e8); const bgSpace = new THREE.Color(0x000000); const bgColor = new THREE.Color();` update `bgColor.copy(bgGround).lerp(bgSpace, smoothstep(30000,100000,alt)); scene.background = bgColor;` But scene.background expects Color; same object okay. At ground sky covers. At high black.
Need sky uniforms maybe adjust:
```
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['rayleigh'].value = 2.0 * (1.0 - smoothstep(40000,90000,alt)) + 0.1;
skyMat.uniforms['turbidity'].value = 10.0 * (1.0 - smoothstep(20000,70000,alt)) + 1.0;
```
But if sky hidden, no matter. At ground. Good.
Need fog density:
```
fog.density = 0.00007 * Math.exp(-alt/18000);
if (alt > 80000) fog.density=0;
```
Need `scene.fog = fog`; update.
Need stars:
```
const starOpacity = smoothstep(70000,100000,alt);
stars.visible = starOpacity > 0.001;
(stars.material as THREE.PointsMaterial).opacity = starOpacity;
```
Need stars material transparent. Good.
Need maybe stars size. Good.

Need camera:
```
const center = tempCenter.set(0,35,0).applyAxisAngle(zAxis, -pitchAt(simTime)).add(rocketGroup.position);
const chase = alt > 90;
const desiredPos = chase ? tempDesired.copy(rocketGroup.position).add(chaseOffset) : initialCamPos;
const desiredTarget = center;
const posLerp = 1 - Math.exp(-delta * (chase ? 7 : 2));
camPos.lerp(desiredPos, posLerp);
camTarget.lerp(desiredTarget, 1 - Math.exp(-delta * 8));
camera.position.copy(camPos);
camera.lookAt(camTarget);
```
Need `chaseOffset` maybe (-55, 18, -75). Distance 96.4. But if rocket at high, camera offset world. Good.
Need if not chase, camPos lerps to initial (already). At chase, camera moves. At reset, camPos initial. Good.
Need camera near rocket within 100 after chase. At alt 90, desired. But camera may be at initial (55,3,-110), rocket at (downrange maybe 100, 90,0). Distance ~? 200. Lerp fast. At speed 10, within a second. Good.
Need if alt > 90 but camera still far, maybe >100 for a moment. Accept.

Need `tempCenter` etc. Define `const zAxis = new THREE.Vector3(0,0,1);` `applyAxisAngle` expects axis normalized. Good.
Need `chaseOffset` maybe `new THREE.Vector3(-55, 18, -75)`. If rocket moves +x, camera behind -x. Good.

Need plume update uses `rocketGroup.position` after update. Good.
Need light position. `plumeLight.position.set(rocketGroup.position.x, rocketGroup.position.y + 1, rocketGroup.position.z);` If rocket tilted, base. Good.
Need intensity. `const throttle = T / (1.3*M0*G0);` maybe. `plumeLight.intensity = active ? (25000 + 20000*flick) * (0.4 + 0.6*throttle) : 0;` At high T cap, throttle. Good.
Need `plumeLight.distance = 500;` maybe. Decay 2. At pad, lights. Good.

Need particle spawn uses `simTime` and `T`? Could compute active. Use `const m=massAt(simTime); const T=thrustAt(simTime,m);` in updateParticles. If T>0 and simTime<80. Rate. Good.
Need spawn positions relative to rocket? At pad only. If rocket has moved downrange, steam at pad. Use fixed pad. Good.
Need if t>80 no spawn. Existing particles continue. Good.
Need update particle positions with gravity? Steam rises. Use buoyancy. Smoke. Good.
Need alpha:
```
const ageN = pAge[i]/pLife[i];
pAlphas[i] = Math.max(0, (1-ageN)) * 0.55 * Math.min(1, pAge[i]*2);
```
At age 0 alpha 0 then grows. Size grows. Good.
Need colors. Set at spawn.
Need `pSizes[i] += 2.0*dt` maybe. Store growth? Could use fixed. `pSizes[i] = Math.min(80, pSizes[i] + 3.0*dt);` But initial size. Good.
Need velocity drag: `pVel[ix] *= Math.max(0, 1 - 0.15*dt);` etc. Buoyancy `pVel[iy] += 1.2*dt;` But if dt large, okay. Clamp.
Need if age>life set active 0 alpha 0. Good.
Need update attributes every frame. `posAttr.needsUpdate = true;` etc. Could set only if active. Fine.
Need `pPositions` initial zeros; alphas 0. Points at origin invisible. Good.

Need spawn accumulator:
```
spawnAcc += rate * dt;
let guard=0;
while (spawnAcc >= 1 && guard < 200) { spawnAcc -=1; spawn...; guard++; }
if (guard>=200) spawnAcc=0;
```
Need rate maybe 120. At dt 1, 120. Fine.
Need spawn function uses Math.random. Good.
Spawn:
```
const side = Math.random()*Math.PI*2;
const speed = 6 + Math.random()*16;
const x = (Math.random()-0.5)*12;
const z = (Math.random()-0.5)*40;
const y = PAD_TOP + 0.8 + Math.random()*2;
const vx = Math.cos(side)*speed;
const vz = Math.sin(side)*speed*0.6;
const vy = 1 + Math.random()*4;
const size = 6 + Math.random()*14;
const life = 7 + Math.random()*10;
const white = Math.random() < 0.65;
const r = white ? 0.92 : 0.55; ...
spawnParticle(x,y,z,vx,vy,vz,size,life,r,g,b);
```
Need roll sideways out of trench along ground then rise. Initial vy low. Good.
Need maybe spawn at z trench. Good.

Need create particle shader material:
```
const particleMaterial = new THREE.ShaderMaterial({
 uniforms: { uScale: { value: 1 } },
 vertexShader: `...`,
 fragmentShader: `...`,
 transparent: true,
 depthWrite: false,
 depthTest: true,
 blending: THREE.NormalBlending,
});
```
Need `vertexColors`? We use custom attribute. No.
Need geometry attributes names. `aColor` vec3. Good.
Need `uScale` update on resize:
```
const fovRad = THREE.MathUtils.degToRad(camera.fov);
particleMaterial.uniforms.uScale.value = (window.innerHeight * renderer.getPixelRatio()) / (2 * Math.tan(fovRad/2));
```
Actually gl_PointSize in physical pixels? renderer drawing buffer height = innerHeight*pixelRatio. Use. Good.
Need on resize update.

Need `renderer.getPixelRatio()`.

Need UI:
```
const overlay = document.createElement('div');
overlay.style.cssText = `position:fixed;left:12px;top:12px;z-index:10;color:#fff;font:12px/1.4 monospace;background:rgba(0,0,0,0.45);padding:8px 10px;border-radius:6px;pointer-events:none;text-shadow:0 1px 2px #000;`;
const data = document.createElement('div'); ...
const controls = document.createElement('div'); controls.style.cssText='margin-top:6px;display:flex;gap:6px;pointer-events:auto;';
const buttons: HTMLButtonElement[] = [];
const labels = ['x1','x10','x30']; const values=[1,10,30];
...
button.addEventListener('click', () => setSpeed(v));
```
Need overlay pointerEvents none but controls auto. Good.
Need `setSpeed(v)` sets viewerSpeed, update buttons. Function declaration uses buttons const? If defined before buttons? We can define after buttons. But reset calls updateSpeedButtons; function declaration hoisted, but buttons const initialized before reset called. Fine. However `setSpeed` function references `buttons` const declared later? Function body executed after init. Fine. But `updateSpeedButtons` also. Need define after buttons. `reset` function defined before buttons? It calls updateSpeedButtons at runtime after init. Fine. But if `reset` called during initialization? No. Good.
Need `updateSpeedButtons`:
```
function updateSpeedButtons(): void {
 for (let i=0;i<buttons.length;i++) {
   const active = viewerSpeed !== null ? viewerSpeed === values[i] : (i===0 && simTime<10) || (i===1 && simTime>=10);
   buttons[i].style.background = active ? '#2b7fff' : 'rgba(255,255,255,0.15)';
 }
}
```
But default speed at t<10 x1, after x10. Buttons active. Good.
Need update overlay each frame. `data.textContent = ...`. Use speed. Maybe show paused. `T+ ${formatTime(simTime)} | ALT ${(alt/1000).toFixed(2)} km | VEL ${vy.toFixed(0)} m/s | x${sp}`. Good.
Need formatTime:
```
function formatTime(t:number): string { const m=Math.floor(t/60); const s=t-m*60; return `${m.toString().padStart(2,'0')}:${s.toFixed(1).padStart(4,'0')}`; }
```
Need `padStart` okay.
Need if t huge. Fine.

Need `updateSpeedButtons` called when speed changes automatically? At t crosses 10, default active changes. Could call each frame? Cheap. Or in updateOverlay. Do `updateSpeedButtons()` each frame maybe. Fine.

Need `setSpeed` updates viewerSpeed and buttons. Good.
Need keydown:
```
window.addEventListener('keydown', (e: KeyboardEvent) => {
 if (e.key === '1') setSpeed(1);
 else if (e.key === '2') setSpeed(10);
 else if (e.key === '3') setSpeed(30);
});
```
Need prevent? no.

Need resize:
```
function onResize(): void {
 const w=window.innerWidth, h=window.innerHeight;
 camera.aspect=w/h; camera.updateProjectionMatrix();
 renderer.setSize(w,h);
 composer.setSize(w,h);
 const fovRad=...
 particleMaterial.uniforms.uScale.value=...
}
window.addEventListener('resize', onResize);
```
Need call onResize after all defined? It references particleMaterial. Define after particleMaterial. But renderer/composer created earlier. We can define onResize after particleMaterial and call. Or define function and add listener after. Good.
Need initial size set before composer? We create renderer setSize, composer. Then later onResize. Fine.

Need `renderer.setAnimationLoop` after all.

Need maybe `scene.background` initial. Set `scene.background = new THREE.Color(0x9fc4e8);` But sky covers. At high update. Good.

Need `scene.fog` with FogExp2. `scene.fog = fog;` Type `Fog | FogExp2 | null`. Good.

Need create stars positions:
```
const starCount=2500;
const starPos=new Float32Array(starCount*3);
for i: const u=Math.random()*2-1; const theta=Math.random()*Math.PI*2; const r=300000; const s=Math.sqrt(1-u*u); starPos[...] = Math.cos(theta)*s*r; y=u*r; z=Math.sin(theta)*s*r;
```
Need stars all around. PointsMaterial size 1.6, sizeAttenuation:false, transparent true, opacity 0, depthWrite false, fog false. `stars.frustumCulled=false`. Add. `stars.renderOrder=3`. Good.
Need if sky visible, stars may render over? Set stars.visible false until alt>60000. At 70 opacity. Good.

Need sky material uniforms. `skyMat.uniforms['turbidity'].value`. Need maybe `skyMat.uniforms['sunPosition']`? Sky addon uses sunPosition uniform. Default? Sky addon has `sunPosition` uniform. Need set to sun direction? The Sky addon default sunPosition maybe (0,1,0)? Actually Sky example sets sunPosition. We should set. `skyMat.uniforms['sunPosition'].value.copy(sun.position).normalize();` But sun.position is directional light position. Need after sun. Use `const sunDir = new THREE.Vector3(120,180,80).normalize();` Set. Good.
Need `sky.scale.setScalar(450000);` Add.

Need sun position maybe (120,180,80). `sun.target.position.set(0,0,0);` Add target. Good.
Need shadow camera:
```
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-150; right=150; top=150; bottom=-150; near=1; far=600;
sun.shadow.bias=-0.0005;
```
Need `sun.shadow.camera.updateProjectionMatrix()`? Not necessary but can.
Need `sun.castShadow=true`.

Need world materials. Let's write.

Texture functions:
```
function makeCanvasTexture(w:number,h:number,draw:(ctx:CanvasRenderingContext2D)=>void): THREE.CanvasTexture { ... tex.wrapS=tex.wrapT=THREE.RepeatWrapping; ...}
```
For body texture, don't repeat? Could set wrap clamp. We can set after. For ground repeat. For body, `wrapS=ClampToEdgeWrapping; wrapT=ClampToEdgeWrapping;` But cylinder UV wraps; clamp okay. Actually texture wraps around cylinder; clamp edge may seam. Use RepeatWrapping with repeat 1. Fine.
Need `tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());` after renderer. Good.

Concrete texture:
```
const concreteTex = makeCanvasTexture(512,512,(ctx)=>{
 ctx.fillStyle='#9a9a96'; ctx.fillRect(0,0,512,512);
 for (let i=0;i<9000;i++){ const g=120+Math.random()*80; ctx.fillStyle=`rgba(${g},${g},${g},0.25)`; const s=1+Math.random()*3; ctx.fillRect(Math.random()*512,Math.random()*512,s,s); }
 ctx.strokeStyle='rgba(60,60,60,0.25)'; ctx.lineWidth=2; for (let i=0;i<20;i++){ ctx.beginPath(); let x=Math.random()*512,y=Math.random()*512; ctx.moveTo(x,y); for(let j=0;j<4;j++){x+=(Math.random()-0.5)*80;y+=(Math.random()-0.5)*80;ctx.lineTo(x,y);} ctx.stroke(); }
});
concreteTex.repeat.set(4,4);
```
Ground:
```
const groundTex = makeCanvasTexture(512,512,(ctx)=>{ fill #4b5a2a; for 12000 random green/brown; ...});
groundTex.repeat.set(120,20); // plane 200000x16000; repeat x 120, y 20.
```
Vegetation:
```
const vegTex = makeCanvasTexture(256,256,(ctx)=>{ fill #2f4a1e; for 2000 blobs green; });
```
Ocean:
```
const oceanTex = makeCanvasTexture(512,512,(ctx)=>{ fill #1d4f6b; for 5000 lines rgba...; });
oceanTex.repeat.set(80,80);
```
Need ocean plane huge, repeat 80.

Materials:
```
const groundMat = new THREE.MeshStandardMaterial({map:groundTex, roughness:1, metalness:0});
const oceanMat = new THREE.MeshStandardMaterial({map:oceanTex, color:0x9fc7d8, roughness:0.25, metalness:0.15});
```
Color multiplies map. Maybe too. Use color 0xffffff.
Concrete mat map, roughness 0.9.
Tower mat metal.
Building mats.

Need body texture:
```
const bodyTex = makeCanvasTexture(1024,512,(ctx)=>{
 ctx.fillStyle='#f4f4f2'; ctx.fillRect(0,0,1024,512);
 // subtle panel lines
 ctx.strokeStyle='rgba(0,0,0,0.08)'; ...
 // flag at 80,80
 const fw=180, fh=100; ctx.fillStyle='#fff'; ctx.fillRect(80,80,fw,fh); ctx.fillStyle='#b22234'; for (let i=0;i<7;i++) ctx.fillRect(80,80+i*(fh/7),fw,fh/14); ctx.fillStyle='#3c3b6e'; ctx.fillRect(80,80,fw*0.45,fh*0.55); ctx.fillStyle='#fff'; for (let i=0;i<5;i++) for(let j=0;j<3;j++) ctx.fillRect(86+i*14,86+j*12,3,3);
 // text
 ctx.fillStyle='#111'; ctx.font='bold 74px Arial'; ctx.fillText('FALCON 9', 330, 180);
 ctx.font='bold 42px Arial'; ctx.fillText('SPACEX', 330, 240);
 ctx.font='28px Arial'; ctx.fillText('CAPE CANAVERAL', 330, 290);
 // vertical? 
});
bodyTex.wrapS=THREE.RepeatWrapping; bodyTex.wrapT=THREE.ClampToEdgeWrapping;
```
Need flag drawing. Good.

Need body material map. `map: bodyTex`. The cylinder side UV maps full texture around. Text may appear mirrored? Cylinder UV orientation. Fine.

Need rocket fairing Lathe:
```
const fairingPts: THREE.Vector2[] = [];
for (let i=0;i<=10;i++){ const y=i/10*9; let r=1.85; if (i>5) r=1.85*Math.pow(1-(i-5)/5,0.7); fairingPts.push(new THREE.Vector2(Math.max(0.001,r), y)); }
const fairingGeo = new THREE.LatheGeometry(fairingPts, 32);
const fairing = new THREE.Mesh(fairingGeo, bodyMat); fairing.position.y=61; ...
```
Need LatheGeometry points y from 0 to 9. Position 61. Top 70. Good. At i=10 r=0.001. Good.
Need body cylinder height 55 from 3 to 58. center 30.5. Good.
Interstage 58-61 height 3 center 59.5. Dark. Band at 58.2 height 0.8. Fairing starts 61. Good.
Engine section 0-3 center 1.5. Nozzles at 0. Good.
Need body castShadow. `mesh.castShadow=true; mesh.receiveShadow=true;`.
Need rocket group add.

Need engine nozzles:
```
const nozzleGeo = new THREE.CylinderGeometry(0.18,0.34,1.1,12,1,true);
const nozzleMat = new THREE.MeshStandardMaterial({color:0x2a2a2a, metalness:0.8, roughness:0.35, side:THREE.DoubleSide});
for (let i=0;i<9;i++){ const a=i/9*Math.PI*2; const r= i===8?0:1.0; ... } 
```
Falcon 9 octaweb: 8 around +1 center. Use 8 around radius 1.05 and one center. Nozzle height 1.1 center 0.55. Add. Maybe nozzle bottom at 0. Good.
Need engine section cylinder radius 1.85 height 3 at 1.5. Nozzles inside? They extend below. Good.

Need plume group add to rocket. `plumeGroup.position.y = 0;` core etc. Use geometry. Need materials:
```
const coreMat = new THREE.MeshBasicMaterial({color:0xfff6c8, transparent:true, opacity:0.95, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide, toneMapped:false});
const outerMat = new THREE.MeshBasicMaterial({color:0xff7a18, transparent:true, opacity:0.5, blending:THREE.AdditiveBlending, depthWrite:false, side:THREE.DoubleSide, toneMapped:false});
```
Need `toneMapped` property exists on Material. Yes.
Core geometry `new THREE.CylinderGeometry(0.35,1,1,16,1,true)`. Outer same.
Need `core.renderOrder=5`, outer 4. Add.
Mach diamonds:
```
const diamondMat = new THREE.MeshBasicMaterial({color:0xfff2b0, transparent:true, opacity:0.9, blending:THREE.AdditiveBlending, depthWrite:false, toneMapped:false});
const diamonds: THREE.Mesh[] = [];
for (let i=0;i<5;i++){ const d=new THREE.Mesh(new THREE.OctahedronGeometry(0.55,0), diamondMat); d.renderOrder=6; plumeGroup.add(d); diamonds.push(d); }
```
Need scale. Update.
Need plume light scene add, not rocket. `const plumeLight = new THREE.PointLight(0xffb060, 0, 500, 2);` `scene.add(plumeLight);` castShadow false.
Need maybe point light physically correct intensity. Good.

Need update plume:
```
const m = massAt(simTime); const T = thrustAt(simTime,m); const active = T>0 && simTime < BURN; // thrust zero after
plumeGroup.visible = active;
plumeLight.intensity = 0;
if (!active) return;
const thin = 1 - Math.exp(-alt/22000);
const length = 8 + 130*thin;
const width = 1.3 + 11*thin;
const flick = 0.82 + 0.12*Math.sin(elapsed*43.0) + 0.06*Math.sin(elapsed*97.0+1.7);
core.scale.set(width*0.45, length, width*0.45);
core.position.y = -length*0.5;
outer.scale.set(width, length*1.08, width);
outer.position.y = -length*0.54;
(core.material as THREE.MeshBasicMaterial).opacity = 0.85*flick;
(outer.material as THREE.MeshBasicMaterial).opacity = 0.42*flick;
for i: const f=0.18+i*0.14; d.position.y = -length*f; const s=0.6+0.4*Math.sin(elapsed*30+i); d.scale.setScalar(s*(1+thin*0.5)); (d.material as ...).opacity=0.8*flick;
plumeLight.position.set(rocketGroup.position.x, rocketGroup.position.y+0.8, rocketGroup.position.z);
plumeLight.intensity = (18000 + 22000*flick) * (0.5 + 0.5*Math.min(1, T/(1.3*M0*G0)));
```
Need if T cap near end, intensity. Good.
Need `core.material` type Material | Material[]. Cast. Fine.

Need `updateParticles` uses T. Good.

Need update world:
```
function updateWorld(delta:number, speed:number): void {
 const pitch = pitchAt(simTime);
 rocketGroup.position.set(downrange, PAD_TOP + alt, 0);
 rocketGroup.rotation.z = -pitch;
 updatePlume(delta? no, elapsed);
 const simDelta = rocket.paused ? 0 : Math.min(delta,1/30)*speed;
 updateParticles(Math.min(simDelta,0.12), simTime);
 updateTrail(elapsed);
 updateCamera(delta, pitch);
 updateSky();
 updateOverlay(speed);
}
```
Need elapsed variable. Define `let elapsed = 0;` In loop `elapsed += delta;`. Or use time/1000. Use `const elapsed = time/1000;` But updateWorld needs. Pass elapsed. `updateWorld(delta, speed, elapsed)`.
Need `updatePlume(elapsed)`.
Need `updateParticles` uses simTime. Good.
Need if paused, simDelta=0 but camera still. Good.
Need updateTrail uses elapsed. Good.
Need updateSky uses alt. Good.
Need updateOverlay uses speed. Good.

Need `updateCamera` uses delta. If paused, camera still smooth. Good.

Need `updateSky` uses `scene.background` and fog. Need `scene.background` maybe Color. At high, sky hidden. Good.
Need `sky.visible = alt < 70000;` But at alt 69km, sky visible, stars opacity maybe 0. At 70, hidden. Good.
Need background color at 70 maybe still blue? `smoothstep(30000,100000,alt)` at 70 =? (70-30)/70=0.571 smoothstep ~0.61, color mix 61% black, dark blue. At 70 stars start. Good. At 100 black. Fine.
Need sky uniforms. At alt high hidden. Good.

Need `smoothstep` helper:
```
function smoothstep(edge0:number, edge1:number, x:number): number {
 const t = Math.min(1, Math.max(0, (x-edge0)/(edge1-edge0)));
 return t*t*(3-2*t);
}
```
Need if edge1==edge0? no.

Need `formatTime`.

Need `updateOverlay`:
```
const sp = speed;
dataEl.textContent = `T+ ${formatTime(simTime)}  ALT ${(alt/1000).toFixed(2)} km  VEL ${vy.toFixed(0)} m/s  x${sp}`;
updateSpeedButtons();
```
Need if paused maybe show. Not required. Could append ` [PAUSED]` if paused. Good.

Need `setSpeed`:
```
function setSpeed(v:number): void { viewerSpeed=v; updateSpeedButtons(); }
```
Need buttons array values. Good.

Need `reset` calls `updateSpeedButtons` and maybe overlay. Good.

Need `resetParticles`:
```
function resetParticles(): void {
 pAlphas.fill(0); pActive.fill(0); pAge.fill(0); pLife.fill(0); spawnAcc=0; pCursor=0;
 pSizes.fill(0);
 posAttr.needsUpdate=true; alphaAttr.needsUpdate=true; sizeAttr.needsUpdate=true;
}
```
Need `pPositions` maybe not reset. Fine.
Need `resetCamera`:
```
function resetCamera(): void {
 camPos.copy(initialCamPos);
 camTarget.set(0,35,0);
 camera.position.copy(camPos);
 camera.lookAt(camTarget);
}
```
Need initialCamPos const. Good.

Need `rocketGroup` defined before reset? yes. reset doesn't use rocketGroup except camera. Fine.

Need `trail` line update after reset. Good.

Need `window.__rocket` assigned after object. Need `(window as any).__ready` after first frame. Good.

Potential issue: `renderer.setAnimationLoop` callback time may be undefined? Type number. Good.

Need `composer.render()` uses delta? no.

Need `OutputPass` with renderer toneMapping. Good.

Need `UnrealBloomPass` threshold. Good.

Need maybe `renderer.toneMappingExposure = 1.0;`.

Need no HTML other than generated. Good.

Need code compile with strict. Let's scrutinize types.

Imports:
```
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Sky } from 'three/addons/objects/Sky.js';
```
If @types/three version has OutputPass. likely.

Constants.

Renderer:
```
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#000';
document.body.appendChild(renderer.domElement);
```
Need `powerPreference` type okay.

Scene:
```
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fc4e8);
const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 20000000);
camera.position.set(55,3,-110);
camera.lookAt(0,35,0);
```
Need far 20,000,000. Good.

Sky:
```
const sky = new Sky();
sky.scale.setScalar(450000);
scene.add(sky);
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['turbidity'].value = 10;
...
```
Need `skyMat.uniforms['sunPosition'].value` is Vector3. Set after sun? Could set with new Vector3. Use:
```
skyMat.uniforms['sunPosition'].value = new THREE.Vector3(120,180,80).normalize();
```
But uniform value type any. Fine.
Need `skyMat.uniforms['rayleigh'].value`. Good.

Stars:
```
const starCount = 2500;
...
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPos,3));
const starMat = new THREE.PointsMaterial({ color:0xffffff, size:1.6, sizeAttenuation:false, transparent:true, opacity:0, depthWrite:false, fog:false });
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled=false;
stars.renderOrder=3;
stars.visible=false;
scene.add(stars);
```
Need `fog` property in PointsMaterialParameters? yes. `sizeAttenuation` yes.
Need `starMat.opacity` update.

Lights:
```
const sun = new THREE.DirectionalLight(0xfff1dd, 3.2);
sun.position.set(120,180,80);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-150; ...
sun.shadow.bias=-0.0004;
scene.add(sun);
scene.add(sun.target);
const hemi = new THREE.HemisphereLight(0xa9c8e8, 0x4a3b2a, 0.7);
scene.add(hemi);
```
Need `sun.shadow.camera.near` etc. Good.
Need `sun.target.position.set(0,0,0);` default. Add.

Fog:
```
const fog = new THREE.FogExp2(0xb9c9d8, 0.00007);
scene.fog = fog;
```
Need scene.fog type. Good.

Textures/materials. Need `renderer.capabilities.getMaxAnisotropy()` after renderer. Good.

Helper `makeCanvasTexture`. Need `ctx` non-null. Use:
```
const ctx = canvas.getContext('2d');
if (!ctx) throw new Error('Canvas 2D context unavailable');
```
Return.

Need `const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());` Use in texture.

Ground etc.

Potential issue `CanvasTexture` colorSpace property. Good.

World:
```
const groundGeo = new THREE.PlaneGeometry(200000, 16000);
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI/2;
ground.position.set(0, -0.05, -2000);
ground.receiveShadow = true;
scene.add(ground);
```
PlaneGeometry width x, height y; after rotate, height maps z. Center z=-2000, extends z -10000 to 6000. Good.
Ocean:
```
const oceanGeo = new THREE.PlaneGeometry(600000,600000);
const ocean = new THREE.Mesh(oceanGeo, oceanMat);
ocean.rotation.x = -Math.PI/2;
ocean.position.set(0, -0.2, 306000);
scene.add(ocean);
```
Extends z 6000 to 606000. Good.
Beach:
```
const beach = new THREE.Mesh(new THREE.PlaneGeometry(200000,300), new THREE.MeshStandardMaterial({color:0xc9b98a, roughness:1}));
beach.rotation.x=-Math.PI/2; beach.position.set(0,0.02,5850); scene.add(beach);
```
Need beach at z 5700-6000. Good.

Roads:
```
const roadMat = new THREE.MeshStandardMaterial({color:0x2b2b2b, roughness:0.9});
function addRoad(x:number,z:number,w:number,d:number,rot=0): void { const m=new THREE.Mesh(new THREE.PlaneGeometry(w,d), roadMat); m.rotation.x=-Math.PI/2; m.rotation.z=rot; m.position.set(x,0.03,z); m.receiveShadow=true; scene.add(m); }
addRoad(0,-60,12,300); addRoad(-100,0,300,10); ...
```
Need rotation order: plane rotated x then z? `m.rotation.set(-Math.PI/2,0,rot)`? Euler order XYZ. If rotation.x=-PI/2, rotation.z rotates in plane? Actually after x rotation, local z? Simpler use BoxGeometry thin for roads, no rotation issues. Use BoxGeometry(w,0.05,d) at y=0.03. Good.
```
function addRoad(x,z,w,d) { const m=new THREE.Mesh(new THREE.BoxGeometry(w,0.06,d), roadMat); m.position.set(x,0.03,z); m.receiveShadow=true; scene.add(m); }
```
Good.

Buildings:
```
const buildingMats = [new MeshStandardMaterial({color:0x8a8f94,...}), ...];
for i<24: const w=10+rand*30, d=10+rand*30, h=4+rand*10; const b=new Mesh(new BoxGeometry(w,h,d), mat); b.position.set(x,h/2,z); b.castShadow=true; b.receiveShadow=true; scene.add(b); // roof maybe
```
Need avoid pad radius 120. Place x random -1200..1200, z -1200..5000, if distance from origin <150 skip. Good.
Need low buildings around. Good.

Vegetation:
```
const vegGeo = new THREE.IcosahedronGeometry(1,0);
const vegMat = new THREE.MeshStandardMaterial({map:vegTex, color:0x6b8a4a, roughness:1});
const vegCount=1200;
const veg = new THREE.InstancedMesh(vegGeo, vegMat, vegCount);
const dummy = new THREE.Object3D();
for i: let x,z; do random until outside pad; scale...
dummy.position.set(x, 0.5*sy, z); dummy.scale.set(sx,sy,sz); dummy.rotation.y=Math.random()*Math.PI; dummy.updateMatrix(); veg.setMatrixAt(i,dummy.matrix);
veg.instanceMatrix.needsUpdate=true; veg.receiveShadow=true; scene.add(veg);
```
Need `InstancedMesh` material map. Icosahedron UV? It has uv. Good.
Need maybe castShadow false for perf. receiveShadow true. Good.
Need vegetation green scrub. Good.

Pad:
```
const padMat = new THREE.MeshStandardMaterial({map:concreteTex, roughness:0.95, metalness:0.0});
const pad = new THREE.Mesh(new THREE.BoxGeometry(70,1.2,70), padMat);
pad.position.set(0,0.6,0); pad.castShadow=true; pad.receiveShadow=true; scene.add(pad);
```
Top y=1.2. PAD_TOP=1.2.
Trench:
```
const trenchMat = new THREE.MeshStandardMaterial({color:0x1a1a1a, roughness:1});
const trench = new THREE.Mesh(new THREE.BoxGeometry(14,0.2,50), trenchMat); trench.position.set(0,1.21,0); scene.add(trench);
const wallMat = new THREE.MeshStandardMaterial({map:concreteTex, color:0x777777, roughness:1});
for sx of [-1,1] { const wall=new Mesh(new BoxGeometry(1.2,2.5,50), wallMat); wall.position.set(sx*7.6,1.6,0); wall.castShadow=true; wall.receiveShadow=true; scene.add(wall); }
```
Need trench plane at top. Good.

Tower:
```
const towerMat = new THREE.MeshStandardMaterial({color:0x8f949a, metalness:0.6, roughness:0.55});
const tower = makeLatticeTower(95,7,towerMat); tower.position.set(-14,0,0); scene.add(tower);
for (const y of [20,40,60,80]) { const arm = new Mesh(new BoxGeometry(12,0.8,1.2), towerMat); arm.position.set(-8,y,0); arm.castShadow=true; scene.add(arm); }
```
Need arm from tower to rocket. Tower at -14, width 7 => right edge -10.5. Arm center -8 length 12 extends -14 to -2. Good.
Lightning masts:
```
const mastPositions = [new Vector3(-70,0,-70), new Vector3(70,0,-70), new Vector3(0,0,90)];
for p: const mast=makeLatticeTower(110,4,towerMat); mast.position.copy(p); scene.add(mast);
```
Need maybe masts cast shadows. Good.

Need beamGeo and addBeam defined before makeLatticeTower. We'll place helpers before world.

Rocket. Need bodyMat with map. `const bodyMat = new THREE.MeshStandardMaterial({map: bodyTex, roughness:0.42, metalness:0.05});`
Need body cylinder. `const bodyGeo = new THREE.CylinderGeometry(1.85,1.85,55,32,1,false);` `body.position.y=30.5`.
Need `body.castShadow=true; body.receiveShadow=true;`.
Interstage etc.
Need fairing. `const fairing = new THREE.Mesh(fairingGeo, bodyMat);` position y=61. cast.
Need band. `const bandMat = new THREE.MeshStandardMaterial({color:0x151515, roughness:0.6, metalness:0.2});`
Need interstage maybe dark gray. `const interstageMat = new THREE.MeshStandardMaterial({color:0x2b2b2b, roughness:0.7, metalness:0.2});`
Engine section `engineMat = new MeshStandardMaterial({color:0x3a3a3a, metalness:0.7, roughness:0.4})`.
Nozzles.
Need rocketGroup add all. `scene.add(rocketGroup);`
Need rocketGroup position initial. Later.

Plume. Need `const plumeGroup = new THREE.Group(); rocketGroup.add(plumeGroup);` But plume should be behind? It's child, rotates. Good.
Need core/outer. Need geometry. `const plumeGeo = new THREE.CylinderGeometry(0.35,1,1,16,1,true);` Use same for both. `const core = new THREE.Mesh(plumeGeo, coreMat);` etc. Add.
Need `core.renderOrder=5`.
Need diamonds. `const diamondGeo = new THREE.OctahedronGeometry(0.55,0);` shared. `const diamondMat = ...`.
Need `const diamonds: THREE.Mesh[] = [];`.
Need plumeLight scene.

Particles. Need arrays. Need `const pPosAttr = new THREE.BufferAttribute(pPositions,3); pPosAttr.setUsage(THREE.DynamicDrawUsage);` etc. Need geometry. `const particleGeo = new THREE.BufferGeometry(); particleGeo.setAttribute('position', pPosAttr); ...` Need `aColor` attribute. ShaderMaterial. Points. `const particles = new THREE.Points(particleGeo, particleMaterial); particles.frustumCulled=false; scene.add(particles);`
Need maybe renderOrder 2. Good.

Trail. Need `const MAX_TRAIL = 20000; const trailPositions = new Float32Array(MAX_TRAIL*3); const trailAttr = new THREE.BufferAttribute(trailPositions,3); trailAttr.setUsage(THREE.DynamicDrawUsage); const trailGeo = new THREE.BufferGeometry(); trailGeo.setAttribute('position', trailAttr); trailGeo.setDrawRange(0,0); const trailMat = new THREE.LineBasicMaterial({color:0xffffff, transparent:true, opacity:0.75, depthWrite:false}); const trailLine = new THREE.Line(trailGeo, trailMat); trailLine.frustumCulled=false; scene.add(trailLine);`
Need line visible. Good.

Camera state:
```
const initialCamPos = new THREE.Vector3(55,3,-110);
const camPos = initialCamPos.clone();
const camTarget = new THREE.Vector3(0,35,0);
const chaseOffset = new THREE.Vector3(-55,18,-75);
const tempCenter = new THREE.Vector3();
const tempDesired = new THREE.Vector3();
const zAxis = new THREE.Vector3(0,0,1);
```
Need `camPos` and `camTarget` let? const vectors mutable. Good.
Need resetCamera uses. Good.

Physics variables:
```
let simTime=0;
let alt=0;
let vy=0;
let vx=0;
let downrange=0;
let viewerSpeed: number | null = null;
const trail: Array<{x:number;y:number;z:number}> = [];
```
Need `trail` before object. Good.

Functions massAt, thrustAt, pitchAt, gravityAt, netVerticalAccel, integrate, pushTrail, stepSim, currentSpeed.

Need `const BURN_TIME=200;` etc.

Potential issue `massAt(t)` if t<0? no.
```
function massAt(t:number): number {
 if (t >= BURN_TIME) return DRY_MASS;
 return M0 + (DRY_MASS - M0) * (t / BURN_TIME);
}
```
At t=0 M0. At t=200 dry. Good.
Thrust:
```
function thrustAt(t:number,m:number): number {
 if (t >= BURN_TIME) return 0;
 return Math.min(1.3*M0*G0, 3*m*G0);
}
```
At t=0 min 7.014e6, 16.18e6 =>7.014. At dry cap 6.476e6. Good.
Pitch:
```
function pitchAt(t:number): number {
 if (t <= 10) return 0;
 if (t >= 150) return 0.5;
 const u=(t-10)/140;
 return 0.5*u*u*(3-2*u);
}
```
At 150 0.5. Never decreases. Good.
Gravity:
```
function gravityAt(h:number): number { const r=EARTH_R/(EARTH_R+Math.max(0,h)); return G0*r*r; }
```
Need h nonnegative. Good.

Integrate uses `const m = massAt(simTime);` etc. Need if `T/m` with m>0. Good.
```
function integrate(h:number): void {
 const m = massAt(simTime);
 const T = thrustAt(simTime,m);
 const pitch = pitchAt(simTime);
 const g = gravityAt(alt);
 const ax = (T/m)*Math.sin(pitch);
 const ay = (T/m)*Math.cos(pitch) - g;
 vx += ax*h;
 vy += ay*h;
 downrange += vx*h;
 alt += vy*h;
 simTime += h;
 if (alt < 0) { alt = 0; if (vy < 0) vy = 0; }
}
```
Need if alt=0 and vy negative, alt<0? If vy negative, alt becomes negative, clamp. Good.
Need if alt=0 and vy=0 and ay negative, next step alt negative, clamp. Good.
Need if alt=0 and vy positive, no clamp. Good.

Step:
```
function stepSim(dt:number): void {
 if (!Number.isFinite(dt) || dt <= 0) { pushTrail(); return; }
 let remaining = dt;
 while (remaining > 1e-12) {
   const h = Math.min(0.02, remaining);
   integrate(h);
   remaining -= h;
 }
 pushTrail();
}
```
Need if dt very small <1e-12, push. Fine.
Need "fixed substep at most 0.02" yes.

Push:
```
function pushTrail(): void {
 trail.push({ x: downrange, y: PAD_TOP + alt, z: 0 });
}
```
Need trail one per step. Good.

Current speed:
```
function currentSpeed(): number {
 if (viewerSpeed !== null) return viewerSpeed;
 return simTime < 10 ? 1 : 10;
}
```

State:
```
state(): { t:number; alt:number; vel:number; acc:number; pitch:number; speed:number } {
 return { t: simTime, alt, vel: vy, acc: netVerticalAccel(), pitch: pitchAt(simTime), speed: Math.sqrt(vx*vx+vy*vy) };
}
```
Need property `speed` conflicts with playback speed? state speed is magnitude. Good.

Rocket object:
```
const rocket = {
 paused: false,
 reset(): void { ... },
 step(dt: number): void { stepSim(dt); },
 state(): { ... } { ... },
 trail,
};
```
Need type of `trail` property. Good.
Need `reset` uses `resetParticles`, `resetCamera`, `updateSpeedButtons`. These functions defined later? Function declarations hoisted. `resetParticles` function declaration. `resetCamera` function declaration. `updateSpeedButtons` function declaration. But `buttons` const defined later. At runtime after init. Good.
Need `reset` also `rocketGroup.position.set(0,PAD_TOP,0); rocketGroup.rotation.z=0;` maybe. Do.
Need `plumeGroup.visible=false`? next update. Fine.
Need `trail.length=0`.
Need `viewerSpeed=null`.
Need `simTime=0; alt=0; vy=0; vx=0; downrange=0;`.
Need `resetParticles(); resetCamera(); updateSpeedButtons();`.
Need `paused`? reset doesn't change paused? likely keep. Could set false? Not specified. Keep.
Need assign `(window as any).__rocket = rocket;` after object. Good.

Need UI after physics? Buttons need setSpeed. Could define UI before rocket? Doesn't matter. But reset references updateSpeedButtons. Function declarations hoisted. `buttons` const must be initialized before any reset call. We won't call reset during init. Good.

Need update functions. `updateSpeedButtons` uses `buttons` and `values`. Define after UI. Function declaration hoisted. Fine.

Need `resetParticles` uses `pAlphas` etc. Defined before. Good.

Need `updateTrail`:
```
function updateTrail(elapsed:number): void {
 const n = Math.min(trail.length, MAX_TRAIL);
 const start = Math.max(0, trail.length - MAX_TRAIL);
 for (let i=0;i<n;i++) {
   const p = trail[start+i];
   const drift = Math.sin(i*0.08 + elapsed*0.12) * Math.min(25, i*0.06);
   const driftZ = Math.cos(i*0.06 + elapsed*0.1) * Math.min(18, i*0.04);
   trailPositions[i*3] = p.x + drift;
   trailPositions[i*3+1] = p.y;
   trailPositions[i*3+2] = p.z + driftZ;
 }
 trailGeo.setDrawRange(0, n);
 trailAttr.needsUpdate = true;
 trailLine.visible = n > 1;
}
```
Need if n=0 drawRange 0. Good.
Need line material opacity maybe. Good.

Need `updateParticles`:
```
function updateParticles(dt:number, t:number): void {
 if (dt > 0) {
   const m = massAt(t);
   const T = thrustAt(t,m);
   let rate = 0;
   if (T > 0) {
     if (t < 12) rate = 110;
     else if (t < 40) rate = 35;
     else if (t < 80) rate = 8;
   }
   spawnAcc += rate * dt;
   let guard = 0;
   while (spawnAcc >= 1 && guard < 250) {
     spawnAcc -= 1;
     spawnSteam();
     guard++;
   }
   if (guard >= 250) spawnAcc = 0;
   for (let i=0;i<MAX_PARTICLES;i++) {
     if (!pActive[i]) continue;
     pAge[i] += dt;
     if (pAge[i] >= pLife[i]) { pActive[i]=0; pAlphas[i]=0; continue; }
     const ix=i*3;
     pVel[ix] *= Math.max(0, 1 - 0.18*dt);
     pVel[ix+2] *= Math.max(0, 1 - 0.18*dt);
     pVel[ix+1] += 1.1*dt;
     pPositions[ix] += pVel[ix]*dt;
     pPositions[ix+1] += pVel[ix+1]*dt;
     pPositions[ix+2] += pVel[ix+2]*dt;
     pSizes[i] = Math.min(90, pSizes[i] + 3.0*dt);
     const ageN = pAge[i]/pLife[i];
     pAlphas[i] = Math.max(0, 1-ageN) * 0.55 * Math.min(1, pAge[i]*2.0);
   }
 }
 pPosAttr.needsUpdate = true;
 pSizeAttr.needsUpdate = true;
 pAlphaAttr.needsUpdate = true;
}
```
Need `spawnSteam` uses pCursor etc. Define:
```
function spawnSteam(): void {
 const i = pCursor;
 pCursor = (pCursor+1)%MAX_PARTICLES;
 const angle = Math.random()*Math.PI*2;
 const sp = 5 + Math.random()*16;
 const x = (Math.random()-0.5)*12;
 const z = (Math.random()-0.5)*44;
 const y = PAD_TOP + 0.6 + Math.random()*2.5;
 const vx = Math.cos(angle)*sp;
 const vz = Math.sin(angle)*sp*0.7;
 const vy = 0.5 + Math.random()*3.5;
 const size = 5 + Math.random()*12;
 const life = 7 + Math.random()*10;
 const white = Math.random() < 0.68;
 const r = white ? 0.92 : 0.52;
 const g = white ? 0.94 : 0.52;
 const b = white ? 0.97 : 0.55;
 pActive[i]=1; pAge[i]=0; pLife[i]=life; pSizes[i]=size; pAlphas[i]=0;
 pPositions[i*3]=x; ...; pVel...
 pColors...
}
```
Need color attribute update? We set pColors and `pColorAttr.needsUpdate` in update? We don't set needsUpdate in update. Need set in spawn or update. In updateParticles set `pColorAttr.needsUpdate = true;` every frame. Add. Or spawn sets. Do in update.
Need `pColorAttr` defined. Good.

Need `resetParticles` sets attributes needsUpdate. Good.

Need `updateSky`:
```
function updateSky(): void {
 const a = alt;
 sky.visible = a < 70000;
 const fade = smoothstep(30000, 100000, a);
 bgColor.copy(bgGround).lerp(bgSpace, fade);
 scene.background = bgColor;
 fog.density = a > 80000 ? 0 : 0.00007 * Math.exp(-a/18000);
 const starOpacity = smoothstep(70000,100000,a);
 stars.visible = starOpacity > 0.001;
 starMat.opacity = starOpacity;
 skyMat.uniforms['rayleigh'].value = 2.0 * (1.0 - smoothstep(40000,90000,a)) + 0.05;
 skyMat.uniforms['turbidity'].value = 10.0 * (1.0 - smoothstep(20000,70000,a)) + 0.5;
}
```
Need `bgColor` const. `bgGround`, `bgSpace`. Define before. `scene.background = bgColor;` Type okay. But assigning same Color object each frame. Fine.
Need `fog.density` property. Good.
Need `starMat.opacity`. Good.

Need `updateCamera`:
```
function updateCamera(delta:number, pitch:number): void {
 const center = tempCenter.set(0,35,0).applyAxisAngle(zAxis, -pitch).add(rocketGroup.position);
 const chase = alt > 90;
 const desiredPos = chase ? tempDesired.copy(rocketGroup.position).add(chaseOffset) : initialCamPos;
 const posT = 1 - Math.exp(-delta * (chase ? 7 : 2));
 camPos.lerp(desiredPos, posT);
 camTarget.lerp(center, 1 - Math.exp(-delta * 8));
 camera.position.copy(camPos);
 camera.lookAt(camTarget);
}
```
Need `tempCenter` reused. `center` is tempCenter. `camTarget.lerp(center, ...)`. Good.
Need if delta=0, no. Good.
Need if chase and camera desired within 100. Good.
Need maybe clamp camera y > 1.5. If initial y=3. At chase y base+18. Good.
Need `camera.lookAt(camTarget)`. Good.

Need `updateOverlay`:
```
function updateOverlay(speed:number): void {
 const km = alt/1000;
 dataEl.textContent = `T+ ${formatTime(simTime)}  ALT ${km.toFixed(2)} km  VEL ${vy.toFixed(0)} m/s  x${speed}${rocket.paused ? '  PAUSED' : ''}`;
 updateSpeedButtons();
}
```
Need `rocket` defined before updateOverlay? Function declaration hoisted, runtime after. Good.
Need `dataEl` const defined before loop. Good.

Need `updateWorld`:
```
function updateWorld(delta:number, speed:number, elapsed:number): void {
 const pitch = pitchAt(simTime);
 rocketGroup.position.set(downrange, PAD_TOP + alt, 0);
 rocketGroup.rotation.z = -pitch;
 updatePlume(elapsed);
 const simDelta = rocket.paused ? 0 : Math.min(delta, 1/30) * speed;
 updateParticles(Math.min(simDelta, 0.12), simTime);
 updateTrail(elapsed);
 updateCamera(delta, pitch);
 updateSky();
 updateOverlay(speed);
}
```
Need `updatePlume` uses simTime/alt. Good.
Need if paused, particles freeze. Good.
Need `elapsed` real. Good.

Need `updatePlume`:
```
function updatePlume(elapsed:number): void {
 const m = massAt(simTime);
 const T = thrustAt(simTime,m);
 const active = T > 0;
 plumeGroup.visible = active;
 if (!active) { plumeLight.intensity = 0; return; }
 const thin = 1 - Math.exp(-alt/22000);
 const length = 8 + 130*thin;
 const width = 1.3 + 11*thin;
 const flick = 0.82 + 0.12*Math.sin(elapsed*43.0) + 0.06*Math.sin(elapsed*97.0+1.7);
 core.scale.set(width*0.45, length, width*0.45);
 core.position.y = -length*0.5;
 outer.scale.set(width, length*1.08, width);
 outer.position.y = -length*0.54;
 (core.material as THREE.MeshBasicMaterial).opacity = 0.85*flick;
 (outer.material as THREE.MeshBasicMaterial).opacity = 0.42*flick;
 for (let i=0;i<diamonds.length;i++) {
   const d = diamonds[i];
   const f = 0.18 + i*0.14;
   d.position.y = -length*f;
   const s = 0.6 + 0.4*Math.sin(elapsed*30.0 + i*1.7);
   d.scale.setScalar(s*(1+thin*0.6));
   (d.material as THREE.MeshBasicMaterial).opacity = 0.8*flick;
 }
 plumeLight.position.set(rocketGroup.position.x, rocketGroup.position.y + 0.8, rocketGroup.position.z);
 const throttle = Math.min(1, T/(1.3*M0*G0));
 plumeLight.intensity = (18000 + 22000*flick) * (0.5 + 0.5*throttle);
}
```
Need `plumeLight` defined. Good.
Need `core` and `outer` const. Good.
Need `diamonds` array. Good.
Need `d.material` shared; setting opacity each loop same. Fine.

Need `updateSpeedButtons`:
```
function updateSpeedButtons(): void {
 for (let i=0;i<buttons.length;i++) {
   const chosen = viewerSpeed !== null ? viewerSpeed === speedValues[i] : (i === 0 ? simTime < 10 : i === 1 ? simTime >= 10 : false);
   buttons[i].style.background = chosen ? 'rgba(43,127,255,0.9)' : 'rgba(255,255,255,0.14)';
   buttons[i].style.color = chosen ? '#fff' : '#ddd';
 }
}
```
Need `speedValues` const. Good.
Need `buttons` const. Good.

Need UI creation:
```
const overlay = document.createElement('div');
...
const dataEl = document.createElement('div');
dataEl.style.cssText = 'font:12px/1.5 monospace;white-space:pre;';
overlay.appendChild(dataEl);
const controls = document.createElement('div');
controls.style.cssText = 'margin-top:6px;display:flex;gap:6px;pointer-events:auto;';
const speedValues = [1,10,30];
const speedLabels = ['x1','x10','x30'];
const buttons: HTMLButtonElement[] = [];
for (let i=0;i<3;i++) {
 const b=document.createElement('button');
 b.textContent=speedLabels[i];
 b.style.cssText='...';
 b.addEventListener('click', () => setSpeed(speedValues[i]));
 controls.appendChild(b); buttons.push(b);
}
overlay.appendChild(controls);
document.body.appendChild(overlay);
```
Need `setSpeed` function declaration later. At runtime click after init. Good.
Need `overlay.style.pointerEvents='none'` but controls auto. Good.
Need `dataEl` white-space pre. Good.
Need `button` style font. Good.

Need `setSpeed`:
```
function setSpeed(v:number): void { viewerSpeed = v; updateSpeedButtons(); }
```
Need keydown after. Good.

Need resize function after particleMaterial. Need `const particleMaterial` defined before onResize. We'll define onResize after particles. It references composer, camera, renderer, particleMaterial. Good.
Need call `onResize();` after adding listener. But onResize uses `particleMaterial` defined. Good.
Need initial renderer size already. Composer created. Good.

Need animation loop at end. Need `let lastTime = performance.now(); let firstFrame = true;`
```
renderer.setAnimationLoop((time: number) => {
 const delta = Math.min(Math.max(0, (time - lastTime)/1000), 0.1);
 lastTime = time;
 const sp = currentSpeed();
 if (!rocket.paused) {
   rocket.step(Math.min(delta, 1/30) * sp);
 }
 elapsed += delta;
 updateWorld(delta, sp, elapsed);
 composer.render();
 if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
});
```
Need `let elapsed = 0;` before. Good.
Need if paused, step not called. Good.
Need render loop calls step(min(delta,1/30)*speed). Exactly. Good.
Need if `delta` 0 first? lastTime set before. Good.
Need first frame ready after composer.render. Good.

Need expose scene/camera/renderer before loop. Good.

Potential issue `OutputPass` with renderer toneMapping and composer. Fine.

Need maybe `renderer.setAnimationLoop` callback `time` can be DOMHighResTimeStamp. Good.

Need `document.body.appendChild(renderer.domElement);` before overlay. Good.

Need no external assets. Good.

Need check strict errors:
- `skyMat.uniforms['turbidity'].value` type any. okay.
- `scene.background = bgColor;` scene.background type `Color | Texture | null`. okay.
- `starMat.opacity` property. okay.
- `pColorAttr.needsUpdate`. okay.
- `buttons[i].style.background` okay.
- `speedValues[i]` possibly undefined? With noUncheckedIndexedAccess? `tsc --strict` does not enable noUncheckedIndexedAccess by default. So okay. If enabled? Not. Good.
- `trail[start+i]` possibly undefined? noUnchecked not. Good.
- `diamonds[i]` possibly undefined? no.
- `pPositions[i*3]` number. good.
- `ctx` non-null after check. good.
- `const ctx = canvas.getContext('2d'); if (!ctx) throw...` Type narrowed. good.
- `renderer.domElement` HTMLCanvasElement. good.
- `document.body` non-null. good.
- `window.devicePixelRatio`. good.
- `performance.now()`. good.
- `THREE.MathUtils.degToRad` exists. Could use `camera.fov * Math.PI/180`. Use own to avoid. `const fovRad = camera.fov * Math.PI / 180;`.
- `particleMaterial.uniforms.uScale.value` any. okay.
- `composer.setPixelRatio` exists? EffectComposer has setPixelRatio. If not, TS error. I think yes. To be safe, avoid composer.setPixelRatio. Only setSize. Renderer pixel ratio set. EffectComposer uses renderer pixel ratio? It creates render targets based on size * pixelRatio? EffectComposer constructor sets `this._pixelRatio = renderer.getPixelRatio();` and setSize uses. If renderer pixel ratio changes? We set before composer. On resize pixel ratio same. So no need. Avoid.
- `composer.setSize` exists. yes.
- `UnrealBloomPass` constructor. yes.
- `OutputPass` import. yes.
- `Sky` import. yes.
- `THREE.SRGBColorSpace` exists. yes.
- `texture.colorSpace` exists. yes.
- `MeshBasicMaterial` `toneMapped` property in parameters? `MeshBasicMaterialParameters` extends MaterialParameters with toneMapped? I think yes. If not, TS error. Material has toneMapped. Parameters likely include. Could avoid setting toneMapped in constructor and set after: `coreMat.toneMapped = false;` But property exists. To be safe, set after creation. But constructor parameter `toneMapped` is in MaterialParameters? In @types/three, MaterialParameters includes `toneMapped?: boolean`. likely. Use.
- `PointsMaterial` `fog` parameter. yes.
- `LineBasicMaterial` `depthWrite` parameter. yes.
- `ShaderMaterial` `depthWrite` etc. yes.
- `BufferAttribute.setUsage` exists. yes.
- `InstancedMesh` `instanceMatrix.needsUpdate`. yes.
- `Object3D.rotation.y`. yes.
- `dummy.updateMatrix()`. yes.
- `mesh.quaternion.setFromUnitVectors`. yes.
- `new THREE.Vector3(0,1,0)` each addBeam. Could global up. Fine.
- `mesh.scale.set(radius, len, radius)` with shared geometry. good.
- `mesh.position.copy(a).add(b).multiplyScalar(0.5);` `copy` returns Vector3, add, multiply. good.
- `dir.normalize()` after len. good.
- `const flip` unused? Avoid unused? `noUnusedLocals` not part of strict? `strict` doesn't include noUnusedLocals. But could. Avoid unused. In lattice, don't use flip. Use alternating diagonals simply both. No unused.
- `const skyFade` unused? avoid.
- `const speedLabels` used. good.
- `const maxAniso` used. good.
- `const starGeo` etc used.
- `const hemi` used? scene.add. good.
- `const beach` used. good.
- `const roadMat` used. good.
- `const buildingMats` used. good.
- `const vegGeo` etc used.
- `const tower` used. good.
- `const mastPositions` used.
- `const arm` used.
- `const trench` etc used.
- `const wallMat` used.
- `const body` etc used.
- `const fairingPts` used.
- `const engine` etc.
- `const nozzleGeo` used.
- `const core` etc.
- `const plumeGeo` used.
- `const diamondGeo` used.
- `const pPosAttr` etc used.
- `const particleGeo` used.
- `const trailGeo` etc.
- `const initialCamPos` etc.
- `const tempDesired` used.
- `const bgGround` etc.
- `const fog` used.
- `const skyMat` used.
- `const starMat` used.
- `const sun` used.
- `const hemi` used.
- `const ground` etc.
- `const ocean` etc.
- `const pad` etc.
- `const towerMat` used.
- `const bodyMat` used.
- `const interstageMat` etc.
- `const bandMat` used.
- `const engineMat` used.
- `const nozzleMat` used.
- `const coreMat`, outerMat, diamondMat used.
- `const plumeLight` used.
- `const particleMaterial` used.
- `const particles` used.
- `const trailLine` used.
- `const overlay`, dataEl, controls, buttons used.
- `const speedValues` used.
- `const speedLabels` used.
- `let spawnAcc` used.
- `let pCursor` used.
- `let elapsed` used.
- `let lastTime`, firstFrame used.
- `const rocket` used.
- `const trail` used.
- `const MAX_TRAIL` used.
- `const MAX_PARTICLES` used.
- `const PAD_TOP` used.
- `const BURN_TIME` etc used.
- `const G0`, `EARTH_R`, `M0`, `DRY_MASS` used.
- `const zAxis` used.
- `const chaseOffset` used.
- `const camPos`, camTarget used.
- `const tempCenter` used.
- `const initialCamPos` used.
- `const bgColor` used.
- `const bgGround`, bgSpace used.
- `const fog` used.
- `const sky` used.
- `const stars` used.
- `const sun` used.
- `const hemi` used.
- `const renderer` etc.
Need no unused `skyFade`.

Potential issue `updateSpeedButtons` uses `speedValues` declared later? Function declaration hoisted but `speedValues` const declared later. At runtime after init. But `updateSpeedButtons` might be called in `setSpeed` click after. Fine. `reset` not called before. Good.
Potential issue `setSpeed` function declaration used in button event before declaration? Function declarations hoisted. Good.
Potential issue `reset` method calls `updateSpeedButtons` before `buttons` initialized if user somehow calls window.__rocket.reset immediately after script? The script executes synchronously and assigns window.__rocket near end before UI? We need order: If we assign window.__rocket before UI initialization, a test could call reset before buttons initialized? But JS single-thread, script runs to completion before external code. Unless assignment triggers? no. So fine. But to be safe, assign window.__rocket after UI and all. We'll assign near end before loop. Good.
Need `reset` method references `updateSpeedButtons` which references buttons. By time external call, initialized. Good.

Need `window.__rocket` assignment after UI. Good.

Need maybe `window.__scene` etc before loop. Good.

Need `onResize` call after UI? It doesn't use UI. Fine.

Need `renderer.setAnimationLoop` after all. Good.

Need maybe `document.body.appendChild(overlay)` after canvas. Good.

Need `body` no other HTML. Good.

Need code block only. Final answer must be single ```ts code block and nothing else. We'll output.

Before final, let's consider if code too long but okay. Need ensure no syntax errors.

Let's draft full code mentally.

Potential issue with `makeCanvasTexture` return and `tex.anisotropy`. Good.

Potential issue `concreteTex.repeat.set(4,4);` but used on pad BoxGeometry; UV per face. okay.

Potential issue `groundTex.repeat.set(120,20);` plane 200000x16000. Texture repeats 120 across x, 20 across z. Good.

Potential issue `oceanTex.repeat.set(80,80);` huge. good.

Potential issue body texture `wrapS=RepeatWrapping` and `wrapT=ClampToEdgeWrapping`; `needsUpdate` not needed. good.

Potential issue `new THREE.CylinderGeometry(1.85,1.85,55,32,1,false)` openEnded false. good.

Potential issue fairing LatheGeometry points with y. `new THREE.LatheGeometry(fairingPts, 32);` Points Vector2. good.

Potential issue `fairing.position.y=61;` top 70. good.

Potential issue rocket total height 70. body top 58, interstage 61, fairing 70. good.

Potential issue nozzle geometry openEnded true. good.

Potential issue plume core cylinder openEnded true. good.

Potential issue `core.scale.set(width*0.45, length, width*0.45);` geometry height 1, radius top 0.35 bottom 1. Scaling x/z width*0.45 means bottom radius 0.45*width. Outer bottom radius width. Good. Top radius core 0.1575*width. Fine.

Potential issue plume position y negative. core position -length/2, top at 0. good.

Potential issue diamonds position y negative. good.

Potential issue `plumeGroup.visible = active;` active T>0. After burn false. good.

Potential issue `plumeLight` intensity maybe huge. okay.

Potential issue `pColors` attribute needs update. We'll set in updateParticles. Good.

Potential issue `pSizes` attribute. good.

Potential issue `pAlphas` attribute. good.

Potential issue `pActive` not attribute. good.

Potential issue `pPositions` initial zeros and alphas 0. good.

Potential issue `particleMaterial` shader uses `attribute vec3 aColor;` but geometry attribute named `aColor`. good. `aSize`, `aAlpha`. good.
Need `uniform float uScale;` in vertex. good.
Need `varying` in fragment. good.
Need `gl_PointCoord`. good.
Need `discard`. good.
Need `gl_FragColor`. good.

Potential issue ShaderMaterial with `transparent: true` and `depthWrite:false`. good.

Potential issue `particleMaterial.uniforms.uScale.value` update. good.

Potential issue `onResize` uses `renderer.getPixelRatio()`. good.

Potential issue `composer.setSize` after renderer. good.

Potential issue `renderer.setPixelRatio` on resize? If devicePixelRatio changes, not. Could set in onResize: `renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));` then setSize. But composer? Do. On resize:
```
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(w,h);
composer.setSize(w,h);
```
Need composer pixel ratio maybe uses renderer. fine.
Need particle uScale uses renderer.getPixelRatio. good.

Potential issue `renderer.setSize` with updateStyle default true. good.

Potential issue `scene.background = bgColor` but sky visible. good.

Potential issue `sky.visible` false at high. good.

Potential issue stars visible at alt > 70. good.

Potential issue `starMat.opacity` at 100 =1. good.

Potential issue `fog.density` at high 0. good.

Potential issue `scene.fog` remains but density 0. good.

Potential issue camera far 20,000,000. Sky sphere 450,000. stars 300,000. good.

Potential issue ground plane 200000, ocean 600000. Camera at high sees Earth curve? We don't have actual Earth sphere, just flat ground/ocean. Requirement "curve of Earth" from near rocket. Our flat ground won't show curve. Need add Earth curvature? Hmm. At high altitude, camera near rocket looking at rocket; below is flat ground plane extending 200km, ocean 600km. It may look flat, not curve. Requirement says "view of coast, curve of Earth and then space". Need implement Earth curvature or a large sphere? We have physics Earth radius but scene ground flat. Could add a huge sphere segment? Need realistic. We can create an Earth sphere with radius 6,371,000 centered at (0,-R,0) so surface at y=0 near pad. But our local ground plane would z-fight. Could use a large sphere with radius R, but camera near surface. At altitude, horizon curve. Need replace flat ground? We can add a huge sphere with MeshStandardMaterial? But procedural texture on sphere? Could use a sphere with radius R, position y=-R, and material maybe blue/green? But local pad on top. The sphere surface at origin y=0. At distance, curvature. However our flat ground plane extends 200km and would cover sphere near. At high altitude, flat plane may be visible as a disk edge. Could hide ground/ocean when alt > some? Or use sphere as Earth and hide local planes at high? Need realistic. But requirement local Florida coast. We can create an Earth sphere with radius R and a local ground patch? The sphere with radius 6371000, camera at 100km, horizon distance ~1130km. The sphere would show curve. But local ground plane 200km may be okay near. At high, flat plane edge at 100km? Ground plane extends 200km x, 16km z; ocean 600km. At 100km altitude, you'd see edges. Could make ground/ocean huge enough? 600km ocean, ground 200km. At 100km, horizon 1130km, edges visible. Could scale local ground to 2000km? But then pad details. Use large sphere for Earth and local patch? Hmm.

Alternative: create a large sphere with radius R, material with procedural texture? But no UV mapping for local. Could use a custom shader for Earth with blue oceans/green land? But local pad on top. Need not perfect. At high altitude, hide local ground/ocean and show Earth sphere. At low, show local. Transition. Add Earth sphere radius R, position (0,-R,0), material MeshStandardMaterial color blue? But from ground, sphere surface at y=0, would cover local? If sphere visible at ground, it would be under local planes. At high, show. Need stars. Could add `earthSphere` with radius R, 64 segments, material maybe `MeshStandardMaterial({color:0x2b5f7a, roughness:0.8})`, but no land. Could use vertex colors? Or shader with procedural continents? Requirement no external. Could create canvas texture for Earth map? But sphere UV. Use canvas 1024x512 with blue ocean and green/brown land blobs. That would show curve and coast? At high. Need local pad at origin on sphere. The sphere top at y=0. At ground, local plane covers. At high, earth sphere visible. Need hide local ground/ocean when alt > maybe 20km? But then at 20km, local disappears, Earth sphere. Could be okay. But camera near rocket at 20km, sees Earth. Need local coast maybe not. Could keep local until 50km. At high, earth sphere. Need avoid z-fighting at ground: earth sphere surface at y=0, local ground at -0.05, so local above. Good. At high, local planes still there but small. Could hide when alt > 30000. Use `ground.visible = alt < 30000; ocean.visible = alt < 30000;` But then at 30km, Earth sphere. Need Earth sphere visible always? At ground, it's under local. At high, visible. Good.
Need Earth sphere material with map. Create earth texture canvas 1024x512: fill blue, draw green/brown blobs for continents, white poles. Use SphereGeometry(R, 64, 32) with scale? Sphere radius 6,371,000. Position y=-R. Camera far 20,000,000 enough. At ground, sphere inside? Camera at y=3, sphere surface at 0, camera above. Good. But sphere geometry huge, near plane 0.1, far 20e6. Fine. However shadow? no. Material MeshStandardMaterial map, roughness 1. Need sun light. At high, Earth lit. Good. But sphere with radius 6.371e6 and camera near surface, depth precision? logarithmicDepthBuffer maybe. Could set `logarithmicDepthBuffer: true` in renderer to handle huge. But with near 0.1 far 20e6, z-fighting. Use logarithmicDepthBuffer true. Does WebGLRenderer support? yes. Might affect. Use `logarithmicDepthBuffer: true`. But with postprocessing? okay. Or set near 1, far 20e6. At pad, near 1 okay. Use near 0.5. For Earth sphere, depth. Use logarithmic. Good.
Need Earth sphere not cast/receive. Add. `earthSphere.visible = true` always. At ground local covers. At high, visible. Need hide local at alt > 25000? But at 25km, Earth sphere. Good.
Need local ground/ocean visibility update in updateSky or updateWorld. `ground.visible = alt < 30000; ocean.visible = alt < 30000; beach.visible = alt < 30000;` But roads/buildings/vegetation remain? At high, tiny. Could hide all local? Maybe group localWorld. Create `const localWorld = new THREE.Group(); scene.add(localWorld);` Add ground/ocean/beach/roads/buildings/vegetation/pad? Pad should remain? At high, pad tiny. Could keep. But local ground hidden. If ground hidden, pad floats? At high not visible. Fine. But at 30km, pad visible on Earth sphere? It would be at y=0, okay. Could keep pad. Simpler hide ground/ocean/beach only. Vegetation/buildings remain tiny. At high, not noticeable. But ground hidden, buildings float? At 30km, tiny. Fine.
Need Earth sphere visible at ground under local. It may be visible through? local ground covers. Good.
Need Earth texture. Add function. This improves curve. Need "curve of Earth". Good.

Need Earth sphere radius huge. `new THREE.SphereGeometry(EARTH_R, 64, 32);` 64 segments. Position y=-EARTH_R. Material map earthTex. But sphere UV map. Good.
Need `earthSphere.rotation.y` maybe. Not.
Need earth texture repeat? Sphere UV. Use clamp. `earthTex.wrapS=RepeatWrapping; wrapT=ClampToEdgeWrapping;` repeat 1. Good.
Need earth material `MeshStandardMaterial({map:earthTex, roughness:1, metalness:0})`. At high, sun. Good.
Need Earth sphere receiveShadow false. `frustumCulled=false`? Huge sphere, camera inside? Actually camera above surface, outside sphere? Camera at y=100km, sphere center -R, radius R, camera distance from center R+100km > R, outside. Good. Frustum culling with huge bounding sphere okay. Set frustumCulled=false to avoid. Good.
Need Earth sphere visible at ground? It is below local. Good.
Need local ground/ocean hidden at alt > 30000. But at 30km, Earth sphere surface. Good.
Need beach etc. Add to local group? Could create `const localGroundGroup = new THREE.Group();` and add ground/ocean/beach/roads/buildings/vegetation? But pad/tower should stay? At high, local group hidden maybe pad disappears. But rocket at high, pad not visible anyway. Could hide entire local world except pad? Simpler hide ground/ocean/beach only. Buildings/vegetation at 30km tiny. Fine.
Need `ground.visible`, `ocean.visible`, `beach.visible` update. Good.

Need Earth sphere at ground may be visible at horizon beyond local ground? Local ground extends to z=6000, ocean to 600000. Earth sphere beyond. At horizon, ocean plane extends 600km, then Earth sphere. Could see edge at 600km? At ground, horizon due to Earth curvature ~? At 2m, 5km. But our flat ocean extends 600km, so no curve at ground. But local view with fog hides. Fine. At high, local hidden, Earth sphere.

Need Earth texture with continents. Good.

Need update `ground.visible = alt < 30000;` etc in updateSky or updateWorld. Add in updateSky:
```
const localVisible = alt < 30000;
ground.visible = localVisible;
ocean.visible = localVisible;
beach.visible = localVisible;
```
Need ground/ocean/beach defined before updateSky. yes.
Need earthSphere always visible. At ground, local covers. At high, visible. Good.
Need if local hidden, roads/buildings/vegetation still. Could also hide `localDetails` group. Maybe create `const localDetails = new THREE.Group();` add roads/buildings/vegetation. Hide at alt > 30000. But pad/tower? Keep? At high not visible. Could hide all local except pad? Simpler create `const localDetails = new THREE.Group(); scene.add(localDetails);` add roads, buildings, vegetation. In updateSky `localDetails.visible = localVisible;`. Pad/tower remain but tiny. Fine. Need add roads/buildings/vegetation to localDetails instead of scene. But functions add to scene currently. Could create group and add. Let's do for details. Ground/ocean/beach separate. Pad/tower remain. At high, pad at origin maybe visible as tiny. Fine.

Need Earth sphere with radius R and position y=-R. At ground, top at y=0. Local pad top 1.2. Good.

Need camera far 20,000,000. Earth sphere radius 6.371e6. At alt 100km, distance to far side ~12.7e6 <20e6. Good.

Need renderer logarithmicDepthBuffer true. Add to WebGLRenderer params. `logarithmicDepthBuffer: true`. Good.

Potential issue logarithmicDepthBuffer with postprocessing? fine.

Need updateSky hide local. Good.

Need maybe `earthSphere` material map and `earthTex.colorSpace`. good.

Need code length increases.

Let's consider `Sky` addon at high altitude: sky sphere scale 450000, camera at 100km, inside. Hide at 70. Good.

Need stars radius 300000, camera at 100km, inside. Good.

Need Earth sphere at high. Good.

Need "aerial perspective" fog. Good.

Need "pale hazy sky near horizon" sky turbidity. good.

Need "Atlantic Ocean on horizon behind pad" ocean plane. good.

Need "roads and low buildings around" local details. good.

Need "green scrub vegetation" instanced. good.

Need "concrete pad with flame trench" yes.

Need "lattice launch/umbilical tower next to rocket" yes.

Need "tall lattice lightning-protection masts around pad" yes.

Need "white body visible interstage darker band engine nozzles nose fairing markings" yes.

Need "physically based materials" yes.

Need "shadows from sun" yes.

Need "bloom for flame" yes.

Need "procedural textures concrete ground vegetation" yes.

Need "liftoff blinding white-yellow core fading orange, Mach diamonds, flickering light, large billowing white steam/smoke" yes.

Need "plume grows longer/wider as air thins" yes.

Need "contrail stays and drifts slowly" yes.

Need "camera low near pad looking up; once clears tower travels with it close within 100m; smooth" yes.

Need "sky blue to black at 100km; stars above 70 clearly above 100; drive from altitude" yes.

Need "trail visible white contrail drawn from trail points" yes.

Need "No external assets" yes.

Need "window.__rocket" methods. yes.

Need "state().speed returns current value" yes.

Need "reset clears viewer choice" yes.

Need "paused boolean" yes.

Need "render loop calls step(min(delta,1/30)*speed) when not paused" yes.

Need "After first frame rendered __ready true" yes.

Need "Size renderer from window innerWidth/Height and handle resize camera aspect + renderer size" yes.

Need "Use renderer.setAnimationLoop" yes.

Need "Motion delta/elapsed not frame counts" yes.

Need "Expose __scene __camera __renderer" yes.

Potential issue `window.__rocket` type. We assign any. good.

Need maybe `window.__ready` after first frame. good.

Need code final. Let's write carefully.

One more thought: `THREE.FogExp2` density property. good.

One more: `scene.background = bgColor;` but `bgColor` is Color. good.

One more: `skyMat.uniforms['sunPosition'].value = new THREE.Vector3(...).normalize();` This replaces uniform value. good.

One more: `skyMat.uniforms['rayleigh'].value` maybe uniform exists. Sky addon uniforms: turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition, up. yes.

One more: `skyMat.uniforms['turbidity']`. good.

One more: `sun.shadow.camera` is OrthographicCamera. properties. good.

One more: `sun.shadow.mapSize.set` Vector2. good.

One more: `renderer.shadowMap.type = THREE.PCFSoftShadowMap;` good.

One more: `renderer.outputColorSpace = THREE.SRGBColorSpace;` good.

One more: `composer.addPass(new OutputPass());` good.

One more: `UnrealBloomPass` strength etc. good.

One more: `EffectComposer` render targets. good.

One more: `renderer.setAnimationLoop` with `composer.render()`; if composer uses renderer toneMapping. good.

Potential issue `OutputPass` applies tone mapping but renderer.toneMapping also? RenderPass renders scene with renderer toneMapping? Actually WebGLRenderer applies tone mapping in material shaders when rendering to screen or render target? If rendering to render target, tone mapping may still apply? In three, tone mapping is applied in shader if renderer.toneMapping != NoToneMapping, regardless target? OutputPass also applies. Could double tone map. Standard practice with EffectComposer: set renderer.toneMapping = ACESFilmicToneMapping and add OutputPass; RenderPass renders to target with tone mapping? I think WebGLRenderer's tone mapping is applied in material shaders only when rendering to screen? Actually `WebGLProgram` includes toneMapping if `renderer.toneMapping` and material.toneMapped. It doesn't know target. So RenderPass would tone map, then OutputPass tone maps again. In three examples, they set renderer.toneMapping = ACESFilmicToneMapping and use OutputPass; OutputPass applies tone mapping and color space, and renderer's toneMapping is used by OutputPass. But RenderPass materials may also tone map? I recall EffectComposer sets renderer.toneMapping = NoToneMapping? Let's check. In three.js, when rendering to render target, tone mapping is not applied? The renderer's `getRenderTarget` maybe. Actually WebGLRenderer has `toneMapping` uniform in shader; it applies if `material.toneMapped` and `renderer.toneMapping !== NoToneMapping`. It doesn't check target. But EffectComposer examples often set renderer.toneMapping = ACESFilmicToneMapping and OutputPass. Maybe RenderPass uses renderer with toneMapping but OutputPass also? Hmm. To avoid double, could set renderer.toneMapping = ACESFilmicToneMapping and not use OutputPass? But color space? EffectComposer render targets are linear; final pass to screen needs color space conversion. UnrealBloomPass doesn't. OutputPass does tone mapping and color space. If renderer toneMapping also, maybe double. In three r152, OutputPass uses renderer.toneMapping. The RenderPass may render with toneMapping? I think WebGLRenderer only applies tone mapping when rendering to screen? Let's not worry. Standard examples use OutputPass with renderer.toneMapping. Good.

Need maybe `renderer.toneMappingExposure`. good.

Potential issue `MeshBasicMaterial` toneMapped false with OutputPass? fine.

Need final code. Let's produce. Ensure code block only.