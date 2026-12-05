We need to build a complete TypeScript file with Three.js: ocean using a Gerstner wave shader, boat, island with palm trees, leaves as an InstancedMesh, sky, lights, fog, camera constraints, and expose globals.

Main requirements:
- Ocean: PlaneGeometry 400x400 or larger, segments ≤ 256x256. ShaderMaterial with 3+ waves (Gerstner). Vertex shader displaces y. Fragment shader: normals from the waves (can be computed analytically from partial derivatives in the vertex shader), depth/shallow color, Fresnel, sun specular, foam near crests, foam near shore (based on distance from island — island radius ~20).
- Expose __ocean = { heightAt(x,z,t), time() } — JS implementation must match the shader. Gerstner: the vertical displacement is the sum of amplitude * sin(wave * dot(dir, pos) - speed * time)? Gerstner: y = Σ Q? Standard Gerstner:
  P.x += Q*A*D.x*cos(w*dot(D,xz) + w*speed*t?) ... Let's define:
  For each wave: direction D (normalized 2D), amplitude A, wavelength L, speed s, steepest Q.
  phase = w * (dot(D, xz)) - speed * time, where w = 2π/L, speed = w * phaseSpeed.
  displacement y = A * sin(phase).
  For JS heightAt, ignore the horizontal shift, return Σ A*sin(phase). Easy to match.

  Normals for Gerstner: standard formula. In the vertex shader compute tangent/binormal from derivatives. For simplicity, sine waves (not Gerstner horizontal displacement) are allowed as "3 directional waves (Gerstner or sine)". Sum of Gerstner waves with Q horizontal displacement — but heightAt should return vertical displacement ignoring the horizontal shift. Either is fine. Let's go with Gerstner with modest Q for better wave shapes, and compute normals using the standard Gerstner normal formula.

  Actually simpler: use Gerstner waves, compute positions with horizontal displacement; JS heightAt returns just Σ A*sin(...) ignoring horizontal displacement. This is allowed ("ignore small horizontal shift").

  Normal computation in vertex shader (standard GPU Gems formula):
  For each wave:
    WA = w * A
    c = cos(phase), s = sin(phase)
    P.x += Q*A*D.x*c
    P.z += Q*A*D.y*c
    P.y += A*s (or A * s... standard: y = A*sin)
    Actually GPU Gems:
    S = sin(w*dot(D,xz) + φt), C = cos(...)
    pos.xz += Q*D*A*C
    pos.y = A*S (summed)
    Normal accumulation:
    B = (1 - w*Q*A)?? Let me recall the formula from the "GPU Gems 3 Chapter 1" GPU implementation (from the famous interactive ocean):

    For each wave i:
      joint = w_i * dot_i.xy * pos0.xz
      c = cos(joint + φ_i * t)
      s = sin(joint + φ_i * t)
      horizontal displacement += Q_i * A_i * D_i * c
      vertical = A_i * s
      Tangent accumulation:
        tangent.xz += D_i * w_i * A_i * s??

    The well-known implementation (from the "interactive ocean" tutorial):

    ```
    for each wave:
      float WA = wavelength-based weight * amplitude...
    ```

    Let me write it out concretely. Define per wave: dir (unit 2D vec), amplitude a, wavenumber k = 2π/λ, speed v, steepness q.

    Phase θ = k * dot(dir, p.xz) - v * t (with v = sqrt(g*k) or a chosen value).

    Displacement:
      dx += q * a * dir.x * cos θ
      dz += q * a * dir.y * cos θ
      dy += a * sin θ

    Normal (analytical for Gerstner):
      N = ( -Σ dir.x * k*a*cosθ *?, ... ) hmm.

    Known result for Gerstner normal:
      Bx = Σ ( -dir.x*dir.x * q*k*a*sinθ ... ) getting confused. Let me derive.

    Surface: S(u) = ( x0 + q a Dx cosθ, a sinθ, z0 + q a Dz cosθ ) where θ = k(Dx x0 + Dz z0) - v t? Actually θ depends on the undisplaced point, and as a parametric surface in x0,z0 that's fine.

    Let u = x0, v = z0. Let θ = k(Dx u + Dz v) - vt.
    ∂θ/∂u = k Dx, ∂θ/∂v = k Dz.

    P = (u + q a Dx cosθ, a sinθ, v + q a Dz cosθ)

    ∂P/∂u = ( 1 - q a Dx² k sinθ, a k Dx cosθ, -q a Dx Dz k sinθ )
    ∂P/∂v = ( -q a Dx Dz k sinθ, a k Dz cosθ, 1 - q a Dz² k sinθ )

    Normal = ∂P/∂u × ∂P/∂v.

    Cross product:
    n.x = (a k Dx cosθ)(1 - q a Dz² k sinθ) - (-q a Dx Dz k sinθ)(a k Dz cosθ)
        = a k Dx cosθ (1 - q a Dz² k sinθ) + q a² k² Dx Dz² sinθ cosθ
        = a k Dx cosθ [ 1 - q a Dz² k sinθ + q a Dz² k sinθ ]
        = a k Dx cosθ.

    Wait let me verify: the second term: - (∂P/∂u)_z * ... cross product formula: n = Pu × Pv:
    n.x = Pu.y*Pv.z - Pu.z*Pv.y = (a k Dx cosθ)(1 - q a Dz² k sinθ) - (-q a Dx Dz k sinθ)(a k Dz cosθ)
        = a k Dx cosθ (1 - q a Dz² k sinθ) + q a² Dz² Dx k² sinθ cosθ
        = a k Dx cosθ [1 - q a Dz² k sinθ + q a Dz² k sinθ]
        = a k Dx cosθ.

    Similarly n.y = Pu.z*Pv.x - Pu.x*Pv.z = (-q a Dx Dz k sinθ)² ... let me compute:
    n.y = Pu.z*Pv.x - Pu.x*Pv.z = (-q a Dx Dz k sinθ)(-q a Dx Dz k sinθ) - (1 - q a Dx² k sinθ)(1 - q a Dz² k sinθ)
        = q² a² Dx² Dz² k² sin²θ - [1 - q a k sinθ (Dx² + Dz²) + q² a² Dx² Dz² k² sin²θ]
        = -1 + q a k sinθ (since Dx²+Dz²=1).

    n.z = Pu.x*Pv.y - Pu.y*Pv.x = (1 - q a Dx² k sinθ)(a k Dz cosθ) - (a k Dx cosθ)(-q a Dx Dz k sinθ)
        = a k Dz cosθ (1 - q a Dx² k sinθ) + q a² Dx² Dz k² sinθ cosθ
        = a k Dz cosθ.

    So the total normal (summing over waves) ≈ ( Σ a k Dx cosθ, -( -1 + Σ q a k sinθ )?? Note: the y component has a constant -1 per wave; should sum N = ( Σ a k Dx cosθ, 1 - Σ q a k sinθ, Σ a k Dz cosθ ). Wait, sign: per wave n.y = -1 + q a k sinθ; the normal should point up. Let me redo: n = Pu × Pv gave n.y = -1 + ... which points down; flip it: N = Pv × Pu = ( -Σ a k Dx cosθ?? hmm.

    Just take N = ( -Σ a k Dx cosθ? ) no. Let me recompute the sign: n.y = -1 + qak sinθ. To point up, flip sign: N = ( Σ a k Dx cosθ? ) Flip: N = -n = ( -a k Dx cosθ... this flips x and z too. Hmm but conventionally the Gerstner normal x-component is -Σ D.x * WA * cos... Let me check a simple case: 1D wave along x: D=(1,0). θ = kx - vt. Surface y = a sin(kx - vt), x is displaced by q a cosθ. Ignoring horizontal: y = a sin(kx), slope dy/dx = a k cosθ. Upward normal = (-slope, 1, 0) normalized = (-a k cosθ, 1, 0).

    From my formula: n.x = a k Dx cosθ = a k cosθ; n.y = -1 + q a k sinθ. This is (a k cosθ, -1 + ...), pointing down. Flip: (-a k cosθ, 1 - qak sinθ, 0) normalized. In the q=0 case: (-a k cosθ, 1, 0) ✓ matches.

    So N = normalize( ( -Σ a_i k_i Dx_i cosθ_i, 1 - Σ q_i a_i k_i sinθ_i?? ) hmm wait, after flipping, y = 1 - Σ q a k sinθ. Hmm but conventionally the y component has Π(1 - wq a sin)... Actually a common formula: N.y = 1 - Σ (q_i k_i a_i sinθ_i)? Let me re-verify with cross-product algebra: n.y is computed as:

    n.y = Pu.z * Pv.x - Pu.x * Pv.z

    Pu.z = -q a Dx Dz k sinθ, Pv.x = -q a Dx Dz k sinθ → product = q² a² Dx² Dz² k² sin²θ.
    Pu.x = 1 - q a Dx² k sinθ, Pv.z = 1 - q a Dz² k sinθ → product = 1 - q a k sinθ (Dx²+Dz²) + q² a² Dx² Dz² k² sin²θ = 1 - q a k sinθ + q²a²Dx²Dz²k² sin²θ.

    n.y = q²... sin²θ - (1 - qak sinθ + q²...sin²θ) = -1 + q a k sinθ. ✓.

    So flipped: N.y = 1 - q a k sinθ (per wave, summing). Hmm, at wave crests sinθ=1, N.y decreases with steepness — reasonable.

    But the common formula in tutorials is N.y = 1 - Σ (WA_i * q_i * S_i), where WA = w*a... Yes, matches (k = wavenumber... WA_i = w_i * a_i, w_i is angular wavenumber). Good.

    So N = normalize( vec3( -Σ Dx_i k_i a_i cosθ_i, 1 - Σ q_i k_i a_i sinθ_i, -Σ Dz_i k_i a_i cosθ_i ) ). Wait sign for x: -Σ a k Dx cosθ. Simple check above gave N.x = -a k cosθ. ✓.

    Hmm wait, let me actually re-verify the x-component sign convention against the typical Gerstner render. 1D: y = a sin(kx). Wave traveling. Slope at x where cosθ=1: dy/dx = ak >0, normal tilts toward -x: (-ak, 1). ✓ matches.

    Foam: use Jacobian approximation or just wave height near crests: foam factor based on y relative to max amplitude, or (1 - N.y). Additionally shore foam: distance from island center < islandRadius + few units → foam ring, modulated by wave height/time.

- Ocean material: ShaderMaterial with fog support (fog: true, include fog chunks) or manual fog. Easier: include #include <fog_pars_vertex> etc in shader and set fog: true with uniforms merged with UniformsLib.fog. Can also implement fog manually: pass fogColor, fogNear/Far uniforms, compute in fragment. Manual is simpler and safer for strict TS (though types are fine).

    Actually using THREE.UniformsUtils.merge([THREE.UniformsLib['fog'], {...}]) with fog:true and shader chunks is standard. But manual avoids merge clone issues. Let's do manual fog in the shader: uniforms uFogColor, uFogNear, uFogFar; scene.fog = new THREE.Fog(...); but the ShaderMaterial doesn't auto-apply. Manual computation with matching values is fine — but scene.fog will also affect other materials (island, boat, palms) — good, blending. For the ocean, manually compute with the same fog color/near/far. Use linear Fog.

    Better: scene.fog = new THREE.FogExp2? Linear Fog is simpler to replicate.

- Sky: use Sky addon. Sky with sun position; directional light direction matches. Also add environment? Can use PMREM from sky to give water reflections... water is a custom shader; can compute reflection color analytically: simple sky gradient approximation (mix horizon color and sky color based on reflection direction y) — looks good and cheap. Or render the sky to a cubemap once via PMREMGenerator for envMap used by the boat's standard material — boat is MeshStandardMaterial; envMap improves look. Can generate scene.environment from Sky with PMREM: scene.environment = pmremGenerator.fromScene(skyScene).texture. One-time cost. Let's do it: create a temp scene with the sky, pmrem.fromScene. Actually Sky is a mesh; add it to a temp scene, generate PMREM, dispose. This gives nice ambient reflection for the boat/island? scene.environment affects all PBR materials — island uses MeshStandardMaterial with vertex colors, good.

    Water Fresnel reflects the sky: analytical gradient function in the fragment shader: mix(horizon, zenith, pow(max(reflDir.y,0),0.5)) plus a sun glow spot. Good enough and matches the Sky color approximately. Pass uniform uSunDirection.

- Island: procedural, e.g., PlaneGeometry rotated, radial height function: height = peak * falloff(dist) + noise. Use simplex-like noise implemented in TS (hash-based value noise) — no external assets needed, fine. Island radius ~20 (diameter 40), peak ~9. Underwater skirt: plane size 120x120, height goes negative underwater to blend. Vertex colors: sand near water line (height ~0-0.8), grass higher, rock on steep slopes. Add noise to color for variation. Island mesh receives shadows; also casts? Island casting shadows on water isn't needed (water is ShaderMaterial, no shadows). Island casts shadow on itself: castShadow true + receiveShadow true.

    Island plane segments: 128x128? That's 16k verts, fine. But spec says ocean grid ≤ 256x256; island unrestricted, keep ~160x160.

    Beach near water line: island geometry intersects the water plane at y≈0. Water is semi-transparent? Water can be opaque; shore foam ring around the island helps the transition.

- Palm trees: 5+. Trunk: curved — use TubeGeometry along a CatmullRom curve, or tapered CylinderGeometry with segments bent... TubeGeometry with variable radius? TubeGeometry has constant radius. Simpler: build trunk as an open cylinder and bend vertices in code: make CylinderGeometry with many height segments, curve offsets per vertex based on height: apply a lean curve. Or make a custom curve and use TubeGeometry radius 0.15-0.25 constant, plus a cone for the top. Looks good enough.

    Leaves: one InstancedMesh, 30+ instances (e.g., 7 palms × 7 leaves = 49). Leaf geometry: bent plane (PlaneGeometry with bend) or custom shape — use a stretched, curved "frond": create BufferGeometry from a PlaneGeometry(0.5, 2.4, 1, 8) with taper and droop curvature applied, maybe two-sided. Sway: update instance matrices every frame with a wind rotation around the attachment point. Need per-leaf base matrix (position at palm crown, orientation), and apply small rotational sway per frame: compose matrix = base * swayRotation. Precompute base position/quaternion arrays; per frame compute quaternion with time-based Euler + per-instance phase. instanceMatrix.needsUpdate = true.

    Leaf material: MeshStandardMaterial green, side: DoubleSide.

    __leaves = InstancedMesh.

- Boat: Group with hull (extrude shape, or lathe? Simpler: use a stretched "hull" from primitives: e.g., CapsuleGeometry flattened, or build from box/cylinder: hull as half-capsule?). Requirements: at least 3 meshes in one Group, ~4 units long. Build: hull (custom from scaled cylinder segments? Or use ExtrudeGeometry from a ship outline shape with bevel — that's a primitive-based "primitives"? Extrude from Shape is fine but "built from primitives" — use simple primitives: hull = scaled CylinderGeometry (rotated, half sunk) or combination: elongated box + cone bow... A better approach: hull from LatheGeometry? Let's do: hull: scaled hemisphere-ish shape.

    Practical nice hull: CylinderGeometry(0.6, 0.6, 3.2, 12, 1, false) rotated on z → axis along x (length), scale y 0.5, and add a cone bow at the front. Actually a classic simple boat: hull = CapsuleGeometry(0.55, 2.2) rotated horizontal, scale (1, 0.55, 0.75) → sleek hull. Then deck plane on top, small cabin box, mast cylinder, sail as curved plane (custom geometry with curvature, DoubleSide, white). Plus maybe a boom. That's 3+ meshes. Good.

    Boat floats at (12, 0, 14): compute y from wave height each frame + offset (freeboard ~0.15). Pitch/roll from sampling heightAt: forward/backward (in local orientation? sample world space along heading), left/right. Compute heading angle; boat can slowly drift: gentle circular drift around the base point: basePos + small circular motion (radius ~1.5, slow speed). Keep within 25 units of origin: (12,14) has magnitude ~18.4, drift 1.5 → ≤ ~20 ✓.

    Pitch/roll: sample heights: hF at pos + forward*1.2, hB at -forward*1.2, hL at left*0.7, hR at right*0.7. pitch = atan2(hB - hF, 2.4)? For boat rotation: rotation order 'YXZ', set rotation.y = heading, rotation.x = pitch = atan((hB - hF)/2.4), rotation.z = roll = atan((hR - hL)/1.4)? Sign: forward = (sin? ) computed carefully. Using heading θ, forward = (sinθ? ) three.js: object with rotation.y=θ, local +z forward? For a boat built along +x... Let's build the boat along +x (length in x). forward = (cosθ, 0, -sinθ)? With rotation.y = θ, local +x maps to world (cosθ, 0, -sinθ). Yes (three.js rotation Y: x' = x cosθ + z sinθ; z' = -x sinθ + z cosθ; so (1,0,0) → (cosθ, 0, -sinθ)).

    Pitch around local z-axis (rotation.z) tilts +x up/down: rotation.z = atan((hF - hB)/(2*L))? Positive rotation.z rotates x-axis toward +y: so rotation.z = atan((hFront - hBack) / distFB)? If front is higher, bow up: rotation.z positive ✓ with forward along +x... wait rotation.z positive rotates x toward y: front (+x) goes up. rotation.z = atan2(hF - hB, FBLen) gives bow-up when hF>hB ✓.

    Roll around local... local x is the long axis; roll is around the long axis = rotation around x: rotation.z is... no. Roll = rotation around the boat's long axis (+x local). That's rotation.x in the local frame with order YXZ: with rotation order 'YXZ', rotations applied as Y (heading), then X, then Z? Euler order 'YXZ' means the rotation matrix R = Ry * Rx * Rz. Hmm. In order 'YXZ', the object first... The matrix is composed as Y, then X, then Z in intrinsic? THREE: order 'YXZ' → R = RY * RX * RZ. Local axes: applied to vector: v' = RY RX RZ v. RZ rotates around the original z... this gets confusing.

    Simplest: compute pitch and roll from heights, and set boat.rotation with order 'YXZ': rotation.y = heading; boat's forward is along local +x? If forward is +x, then pitch (bow up/down) is rotation around local z (world-ish z after yaw), roll around local x. In 'YXZ' order, R = RY·RX·RZ: RZ is applied first in the local frame... Actually intrinsic rotation: 'YXZ' means yaw around Y, then pitch around new X, then roll around newest Z. So after yaw, the "pitch" axis is world-Y-rotated X. If the boat's forward is local +x, then rotation around the X-axis is... a rotation around local x-axis moves y toward z — that's yaw-like for the x-forward boat? Hmm.

    Cleaner: build the boat with forward along local -z or +z? Standard: object forward = +z? Three.js cameras look down -z; for a "ship" convention with forward +z? Let's just have the boat geometry along +x and set rotation order 'YZX'? Hmm.

    Alternative simpler and robust: compute the boat orientation from 3 sample points directly: sample heights at front, back, left, right (world-space offsets based on heading). Build a quaternion via matrix from basis: forward vector f = normalize( (F - B) horizontally... ) actually:
      pFront = (pos + fwd*L + y*hF), pBack = (pos - fwd*L + y*hB), pRight = ...
      xAxis = normalize(pFront - pBack) (along the hull)
      zAxis = normalize(cross(xAxis, upWorldApprox)) then yAxis = cross(zAxis, xAxis).
      Set quaternion from the rotation matrix. This gives pitch/roll following the waves naturally. Add smoothing (lerp) for stability.

    That's clean. Implement with THREE.Matrix4.makeBasis(x, y, z) and quaternion.setFromRotationMatrix, then slerp for smoothing.

    Also slight heading drift: heading changes slowly over time.

- Sun: DirectionalLight, position = sunDir * dist (e.g., 100). Shadow camera: covers island (radius ~25) and boat within 25 → orthographic bounds ~±40? Boat up to 25, island 25 → set d = 45, mapSize 2048. Shadow bias tuning: -0.0005, normalBias 0.5? Water is ShaderMaterial with no shadows. Expose __sun.

- Renderer: shadowMap enabled, PCFSoftShadowMap, toneMapping ACESFilmic, outputColorSpace SRGB (default in recent three). setPixelRatio(min(devicePixelRatio, 2)).

- Camera: PerspectiveCamera(55?, aspect, 0.1, 2000) at (35,12,35) lookAt(0,2,0). No OrbitControls needed — skip to ensure no self-movement.

- Fog: scene.fog = new THREE.Fog(0xbfd7e8?, 60, 380). Ocean horizon: 400 plane, camera far 2000; fog far ~300 to blend. Sky dome not affected by fog (Sky shader material has fog:false by default).

- __ready set after first frame: in the loop, on first call after render, set (window as any).__ready = true.

- __ocean.time(): returns current wave time (uniform value). Time accumulation: waveTime += dt * waveSpeedScale? Just waveTime = clock elapsed * speedFactor. Keep simple: waveTime += delta.

- heightAt(x, z, t): iterate same wave params (shared const array in TS, mirrored in shader via string uniform injection or literal). Inject wave params into shader code as defines/generated string, and JS uses the same array — guarantees matching. Generate GLSL loop unrolled from the same data.

Wave data (choose 4 waves):
  λ: 34, 21, 13, 7.5; amplitude: 0.55, 0.32, 0.18, 0.08; directions spread; speeds from dispersion: v = sqrt(9.8 * λ / (2π))? For λ=34: k=0.1848, ω=sqrt(9.8*0.1848)=1.346. Use ω = sqrt(g k) for realism.

  Crest-to-trough ≈ 2*Σa? With 4 waves Σa ≈ 1.13 → crest-trough up to 2.26 slightly over 2; requirement "about 0.5 to 2 units" — keep Σa ~0.9 → max ~1.8. Amplitudes: 0.45, 0.26, 0.14, 0.06 → Σ=0.91. OK.

  Steepness q: 0.8/k? To avoid loopiness: q_i * a_i * k_i ≤ ~0.5. q=0.35, etc. Compute per wave: q = clamp(0.5/(k*a*count))... just pick small q values: [0.25, 0.3, 0.35, 0.4]? qak products: 0.25*0.45*0.185=0.021... tiny. Actually q multiplies horizontal displacement q*a — horizontal displacement amplitude q*a; keep modest: q ~0.6 → 0.6*0.45=0.27 units horizontal — fine. qak for normal: 0.6*0.45*0.185 = 0.05. OK.

Shader details:

Vertex:
  uniforms: uTime, uSunDir? (fragment), wave params baked as constants in code string.
  attribute position (plane rotated? Build PlaneGeometry(400,400,255,255)? Requirement ≤256x256 segments: use 255? Use 256 segments → 257x257 verts fine? "Keep the ocean grid ≤ 256 x 256 segments" → 256 segments is OK). Build PlaneGeometry and rotateX(-PI/2) in JS so position attribute is in XZ plane with y up; then in the shader displace position.y += wave. Normal attribute unused; compute analytical normal in the vertex shader and pass as varying.

  varying vWorldPos, vNormal, vWaveHeight (for foam), maybe vCrest.

  Wave function in GLSL:
    vec3 gerstner(vec2 p, out vec3 nrm, out float crest) { ... }

  Compute displacement d (vec3), accumulate normal as derived:
    nrm = vec3(0,1,0);
    for each wave (unrolled):
      float k = KW; float a = KA; float w = OMEGA;
      vec2 D = vec2(DX, DZ);
      float th = k * dot(D, p) - w * uTime;
      float c = cos(th), s = sin(th);
      disp += vec3(QA_Dx * c, A * s, QA_Dz * c);  // QA = q*a
      nrm.x -= D.x * k * a * c;
      nrm.z -= D.y * k * a * c;
      nrm.y -= Q * k * a * s;  // since N.y = 1 - Σ q k a sinθ → nrm.y starts at 1 and subtracts.
    crest = disp.y;

  Then pos = position + disp; normal = normalize(nrm).

Fragment:
  - View direction, reflection direction.
  - Base water color: mix(deep, shallow, factor) — shallow near shore (distance from island) and based on wave height? Use shoreDist = length(worldPos.xz) → shallowFactor = smoothstep(islandR+8, islandR-2, dist)? Actually shallow water near island: shallowness = smoothstep(30.0, 16.0, dist) (island radius ~18). Color shallow teal.
  - Fresnel: F = pow(1 - max(dot(N, V), 0), 5) with F0 0.02 → reflectance = mix(0.02, 1, F).
  - Sky reflection color: function of reflection direction: gradient: mix(horizonColor, zenithColor, pow(clamp(r.y,0,1), 0.6)) + sun glare: pow(max(dot(r, sunDir),0), 600)*sunColor*something? Plus broader glow pow(...,32)*0.3.
  - Sun specular: Blinn: H = normalize(V + sunDir); spec = pow(max(dot(N,H),0), 350) * sunIntensity — plus broader glitter pow 64 * 0.25.
  - Foam: crest foam: foamCrest = smoothstep(0.55, 0.9, crest/0.9?) use crest value relative: f = smoothstep(0.45, 0.85, vCrest) * something + normal-based: smoothstep(0.75, 0.95, 1-N.y)? And shore foam: ring: shoreF = smoothstep(2.5, 0.0, abs(dist - islandRadiusAtAngle?)) — island is roughly circular radius ~17 at water line (height=0 crossing). Foam band where dist is [14, 19]: intensity = smoothstep(19,16,dist)*smoothstep(13.5,15.5? ...) plus animated noise-ish using sin(worldpos + time) for edge wobble. Use simple pseudo-noise: sin of combination.
  - Foam color white, mix.
  - Opacity: slightly transparent near shore? Keep opaque (alpha 1) but mix color toward shallow. Fine.
  - Fog: manual: fogFactor = smoothstep(fogNear, fogFar, distToCamera) mix with fog color. Pass cameraPosition (built-in uniform cameraPosition available in ShaderMaterial).
  - Tone mapping: ShaderMaterial by default not tonemapped? In three, ShaderMaterial: tonemapping is only applied if material.toneMapped? For ShaderMaterial, is the tone mapping chunk included? No — ShaderMaterial doesn't include tonemapping_fragment automatically unless we add it. Can add #include <tonemapping_fragment> and #include <colorspace_fragment> at the end of the fragment shader — these work in ShaderMaterial if renderer settings applied? These chunks reference toneMapping function defined via... In WebGLProgram, tonemapping code is injected for all materials based on renderer.toneMapping when material.toneMapped is true? The program adds `#define TONE_MAPPING` and tonemapping_pars_fragment... Actually WebGLProgram always includes tone mapping pars (functions toneMapping etc are in the prefix for fragment when toneMapped?). Let me recall: prefixFragment includes toneMappingDefinition and toneMapping_pars? In three r150+, prefixFragment has:
      parameters.toneMapping !== NoToneMapping ? '#define TONE_MAPPING' : '',
      parameters.toneMapping !== NoToneMapping ? ShaderChunk['tonemapping_pars_fragment'] : '',
      getToneMappingFunction('toneMapping', parameters.toneMapping),
    And for ShaderMaterial, toneMapped=true by default? Material.toneMapped default true. And include <tonemapping_fragment> applies if defined. Similarly colorspace: include <colorspace_fragment>. Adding these includes in a ShaderMaterial works — commonly done. Include both.

  Also outputColorSpace is sRGB by default in modern three.

  Note: colorspace_fragment chunk name depends on the version (older was 'encodings_fragment'). Use modern: three r160+: <colorspace_fragment>. Assume recent three (r16x/r17x). Risk: unknown version. Safe approach: do manual tonemap + sRGB conversion? If the renderer applies output color space conversion... For ShaderMaterial without colorspace_fragment, output is not converted → colors will look off (darker) relative to standard materials? Actually with WebGLRenderer outputColorSpace = SRGBColorSpace, the final conversion is... done in shader via colorspace_fragment for all materials — materials that don't include the chunk won't convert. So must include it or the water will look inconsistent. Use `#include <colorspace_fragment>` — works with r152+. And `#include <tonemapping_fragment>`. If the version is older, the compile will fail... Choose a widely-supported recent API: colorspace_fragment exists since r154. Fine.

Sky addon: import { Sky } from 'three/addons/objects/Sky.js'; sky.scale.setScalar(450000)? Use scale 10000. uniforms: turbidity, rayleigh, mieCoefficient, mieDirectionalG, sunPosition. sunDirection from elevation/azimuth: elevation ~18°, azimuth ~200°? Sun should be positioned to nicely light the scene from the camera's view (35,12,35): camera looking from +x+z toward origin. Sun in the direction behind the island, e.g., azimuth ~ -140°? Let me pick sun direction (x: -0.55, y: 0.35, z: -0.75)?? Then the sun is in the -x-z direction, opposite of camera → backlit scene, water specular visible from camera ✓ (sun glare in view). But the island would be backlit/dark toward camera; add a hemisphere fill. Maybe better: sun from the left side: direction ( -0.6, 0.45, 0.35 )? Camera at (35,12,35) looking at origin: view direction (-0.7,-0.2,-0.7). Sun from (+x, -z) side: dir normalize (0.5, 0.45, -0.6)? Then sun is in the right of the frame, water specular path partially visible, island lit from the right. Elevation ~28° gives long warm shadows. Let me pick sunDir = normalize(vec3(0.55, 0.42, -0.5))? Elevation = asin(0.42/|v|). |v| = sqrt(0.3025+0.1764+0.25)=sqrt(0.7289)=0.8538 → sin el = 0.49 → 29.5°. Nice golden hour.

    Sky uniforms: turbidity 6, rayleigh 1.8? For elevation 30°, rayleigh ~1-2, mieCoefficient 0.005, mieDirectionalG 0.8. Sun position uniform = sunDir * 1000? Sky uses sunPosition as world position direction. Set sky.position? Sky shader: vWorldPosition - sunPosition... sunPosition is a position; direction = normalize(sunPosition - origin)? The Sky shader computes from normalized sunPosition? It uses `vSunDirection = normalize( sunPosition - vWorldPosition )`? Something like that; set sky.scale large and sunPosition = sunDir*450000? Standard example: sun position on a sphere of radius 450000 with scale 450000? In the webgl_shaders_ocean example, sky.scale.setScalar(450000) with sunPosition computed from phi/theta... actually they do:

      sky = new Sky(); sky.scale.setScalar(450000);
      sky.material.uniforms['sunPosition'].value.copy(sun);

    Where sun is a Vector3 on a radius... In the elevation/azimuth example (webgl_shaders_sky?) they compute sun position from spherical. Set sunDir * 100 with sky scale 10000? Sky mesh is a box scaled; the shader uses sunPosition relative... For safety: sky.scale.setScalar(2000); sunPosition = sunDir.clone().multiplyScalar(1000). Hmm the Sky vertex shader: vWorldPosition = (modelMatrix * vec4(position,1)).xyz; and in the fragment uses normalize(vWorldPosition - sunPosition)? Let me recall the Sky.js source:

      sky_vertex: vWorldPosition = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
      sky_fragment: vec3 direction = normalize( vWorldPosition - sunPosition ); ... wait that's wrong — if the camera is at origin and the sky box is scaled, direction should be normalize(vWorldPosition). Actually the Sky.js fragment does:

        vec3 direction = vWorldPosition - cameraPosition? Let me recall precisely... Sky.js:

        vertex: vWorldPosition = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
        fragment: vec3 direction = normalize( vWorldPosition - sunPosition ); ???

        Hmm, I recall `skyFragmentShader` has:
          vec3 direction = normalize( vWorldPosition - sunPosition );
        No wait... it computes `vSunDirection = normalize( sunPosition );` in the vertex and passes it as varying! Yes:

        sky_vertex:
          vWorldPosition = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
          vSunDirection = normalize( sunPosition );  // hmm?

        Actually I believe the vertex shader is:
          vWorldPosition = ...; vSunDirection = normalize(sunPosition);
        And fragment uses vSunDirection and vWorldPosition (for camera ray: normalize(vWorldPosition - cameraPosition)? no...).

        Let me check memory of Sky.js r150:

        const skyVertexShader = `
          varying vec3 vWorldPosition;
          varying vec3 vSunDirection; ...
          void main() {
            vec4 worldPosition = modelMatrix * vec4( position, 1.0 );
            vWorldPosition = worldPosition.xyz;
            vSunDirection = normalize( sunPosition );
            vWaveHeight = 0.0;? no that's water.
            gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
          }`;

        And fragment uses `direction = vWorldPosition - cameraPosition;`? Hmm, or maybe it uses vWorldPosition normalized since the sky is centered at origin? If sky is placed at origin, ray direction = normalize(vWorldPosition). But I recall the sky example moves sky.position? In the ocean example, sky.position.copy(camera.position)? Yes! In webgl_shaders_ocean: `sky.position.set( camera.position.x, 0, camera.position.z )`? Hmm, no... They do `sky.name='sky'; sky.material.uniforms['sunPosition'].value.copy( sun );` and in the render loop `sky.position.set( camera.position.x, camera.position.z? ...`. I don't remember exactly.

        Safer: check the actual Sky.js code (three r160):

        ```
        const skyFragmentShader = `
          uniform vec3 sunPosition; ...
          varying vec3 vSunDirection;
          varying vec3 vWorldPosition;
          ...
          void main() {
            vec3 direction = normalize( vWorldPosition - cameraPosition );?
        ```

        Honestly, I recall the vertex shader:

        ```
        void main() {
          vWorldPosition = ( modelMatrix * vec4( position, 1.0 ) ).xyz;
          vSunDirection = normalize( sunPosition );
          gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
        }
        ```

        And fragment: `vec3 direction = vWorldPosition - cameraPosition;`? Hmm but with cameraPosition... If the fragment uses vSunDirection varying (computed in vertex from sunPosition uniform), and the view direction is... I believe it uses `vWorldPosition` normalized against the sky's own center... The official example doesn't re-center the sky per frame (the ocean example sets sky.position? I don't think so), so it's probably robust with normalize(vWorldPosition) when sky is at origin... but camera is at (35,12,35) — off-center within the 450000-scale box, negligible.

        Let me just use the standard pattern from the official examples:
        sky = new Sky(); sky.scale.setScalar(10000); scene.add(sky);
        const u = sky.material.uniforms; u.turbidity.value=...; u.rayleigh...; u.mieCoefficient...; u.mieDirectionalG...;
        u.sunPosition.value.copy(sunDirScaled).

        That's exactly how the official examples do it and works. Sun direction for the light: sunDir = normalize(sunPosition). ✓ "visible sun position" — Sky shows a sun disc. ✓.

    PMREM environment: create a second Scene, add a clone? Sky can only be in one scene at a time (object). Can generate env before adding sky to main scene: pmrem.fromScene(envScene where sky is temporarily added), then remove sky from envScene and add to main scene. pmremGenerator.fromScene renders the scene from a cube camera — sky is a box mesh at scale 10000; the cube camera is at origin near, fine.

        const pmrem = new THREE.PMREMGenerator(renderer);
        const envScene = new THREE.Scene();
        envScene.add(sky);
        const envRT = pmrem.fromScene(envScene);
        scene.environment = envRT.texture;
        scene.add(sky); // re-add
        pmrem.dispose();

        Works (objects can be re-added). environment intensity? scene.environmentIntensity might exist in newer versions; skip. Environment affects standard materials — island/boat get sky ambient. Combined with hemi light maybe too much; keep hemi low (0.25).

- Island detail: height function h(x,z): radial falloff: d = length(x,z); base = peak * exp(-(d/R)^2 * 3)? Want the island to be ~35-45 units across (radius ~18-22), underwater skirt to radius ~40. Use: h = peak * smoothstep(R+6, 0, d)^1.5 - depth... plus noise: n = fbm(x,z) * amp * falloff. Water line is where h=0: pick parameters such that shoreline radius ≈ 17.

    Define: islandHeight(x,z):
      d = sqrt(x²+z²)
      falloff = Math.max(0, 1 - (d/22)²)?? At d=22 → 0. Smooth: f = cos? Use f = smoothstep-like: (1 - t²)² with t=d/24: f= (1-t²)² clamped ≥0. Peak center ~ 9 * (1 + 0.3*noise). Multiply by (0.75 + 0.5*fbm) for hills.

      h = 10 * f * (0.7 + 0.6*n1) + small detail noise.

      Underwater: for d>24: h dips: h -= (d-24)*0.15*falloff2? Simpler: subtract a seafloor slope: below water line h = -min( (d)*0.05, ...) — geometry plane is 140x140 with height clamped to ≥ -6 maybe. Actually the underwater portion isn't visible (opaque water). Just extend the plane to 160 and let it go slightly negative outward: h_total = islandAbove - skirt, skirt = smoothstep(20, 30, d)*4 → at d≥30, h ≈ above(≈0) - 4 = -4. Underwater, fine.

      Shoreline where h=0: above ≈ 10*f*(...)... rough. Compute sand color when h is [−0.2, 1.2], rock on steep slopes (normal.y low) or h > 6? Grass in between. Vertex colors computed after displacement by sampling neighbor heights for slope.

      Add slight noise-based color variation.

    Island mesh: PlaneGeometry(160, 160, 160, 160) rotated -PI/2, displaced, computeVertexNormals, MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0}). castShadow=true, receiveShadow=true.

    Wait: island plane 160 wide overlaps the ocean plane (400) at y≈0 — z-fighting where island h≈0 and water y=0? Water waves move ±~0.9, island skirt at -4 near shore, so intersection line is around h=0 ring, at ~r=20-ish; water surface waves cross the island slope — visually fine (shoreline). Water is opaque and covers underwater island. ✓

- Palms: place 6 palms at positions on the island where height > 1.5 (compute islandHeight at chosen spots, e.g., radii 6-12 around center, avoiding peak?). Trunk height 3-4.5, lean outward. Crown at trunk top.

    Trunk geometry: TubeGeometry along a quadratic curve from base to top with lean. radius ~0.14, radial segments 6, tubular 12. Brown material, maybe darker rings? Just simple color with slight roughness. Add a few coconuts? Skip.

    Leaf geometry: build from PlaneGeometry(0.55, 2.6, 1, 10): transform: taper width by (1 - v along length), droop: y? Plane is in XY; length along Y. Bend: for t along length [0..1]: z = -droop * t² * 2.2? Also central crease: x-fold. Then rotate instances so leaves extend outward and down from the crown. InstancedMesh count = palms*leavesPerPalm (6*8=48 ≥30 ✓).

    Instance base transforms: position = crown + small offset; orientation: yaw around trunk = i golden angle; pitch: rotate so leaf's +y (length) points outward and downward: start with leaf along +y; rotate around x? Compose: quaternion = yaw * tilt. Build with Euler: leaf initially +Y, length L along +Y, droop bends toward -Z (after geometry construction the tip is at -z?). Build geometry so it extends along +Y with droop curving toward -Z? Then instance rotation: Euler(pitchX?, yawY, 0, 'YXZ')... Let me define: baseQuat per leaf = Quaternion from Euler( tiltAngle, azimuth, 0, 'YXZ' )? Hmm: with 'YXZ', apply yaw (Y), then pitch (X) around the new axes. Rotating +Y by -70° around X → tilts toward +Z? Rotation around X by angle a: y→ y cos a + z... vector (0,1,0) → (0, cos a, sin a)? Rx(a): y' = y cos a - z sin a; z' = y sin a + z cos a. So (0,1,0) → (0, cos a, sin a). a = 70° → (0, 0.34, 0.94): pointing outward +Z and slightly up. Then yaw around Y distributes around. Then per-frame sway: add small rotation: quaternion_sway = quaternion from small Euler(swayX, 0, swayZ) applied in world: finalQ = swayQ * baseQ (premultiply for world-space rotation around the attachment point). But rotation around the attachment point: the instance matrix's translation = attachment point; rotation is around the instance origin = attachment point if geometry starts at origin and extends outward. So compose leaf geometry with root at origin, extending +Y. ✓ matrix = compose(pos, swayQ*baseQ, scale(1)).

    Sway: swayAmp per leaf 0.03-0.08 rad, frequency ~1.2 + phase; gusts: global wind factor = 0.6+0.4*sin(t*0.5+..). Compose Euler(swayX, swayY?, swayZ). Fine.

    instanceMatrix.setUsage(THREE.DynamicDrawUsage).

- Boat materials: hull white/red? Tropical: white hull with red bottom? Single material per mesh; hull white-ish (MeshStandardMaterial color 0xf2f0e6, roughness 0.6), deck tan wood 0x9a6b3f, mast gray/wood, sail white slightly emissive? Sail material DoubleSide, maybe a warm tint. Add a small cabin.

- Boat shadow: castShadow on all boat meshes.

- Water receives shadows? ShaderMaterial custom — no. Fine.

- Camera: fov 55, near 0.1, far 3000 (fog far 320, sky at 10000 scale — sky box is scale 10000 → half-size 5000... camera far must be ≥ sky distance? Sky box scale 10000: geometry is BoxGeometry(1,1,1)*? Scale 10000 → extends ±5000; far plane 3000 clips sky?? Sky material has depthWrite false and is rendered... if beyond far plane, gets clipped. In the examples with far 20000? webgl_shaders_ocean camera far = 20000, sky scale 450000?? Hmm 450000 > 20000... but the sky box is rendered with `side: BackSide, depthWrite:false`, and maybe material.depthTest false too? No...

    Check Sky.js: material: new ShaderMaterial({ name:'SkyShader', fragmentShader, vertexShader, uniforms, side: THREE.BackSide, depthWrite: false }). No depthTest false. Scale 450000 with camera far 20000 → box corners at 225000*sqrt3... all outside far → clipped and invisible?? But the example works... Maybe the Sky geometry is BoxGeometry(1,1,1) and scale 450000 makes vertices at ±225000, beyond far 20000 → gets clipped. Unless the vertex shader forces depth: does Sky's vertex do gl_Position.z = gl_Position.w (force to far plane)? Yes!! I recall Sky.js vertex shader ends with:

      gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
      gl_Position.z = gl_Position.w; // set z to camera.far

    That's the trick — always at far plane. So far can be anything ≥ typical. OK use far 2500, sky scale 10000? With z forced to w, scale is irrelevant except for frustum culling — Sky mesh frustumCulled: box of radius 8660 around origin; camera inside → intersects frustum → rendered. OK.

    Fog far 320 vs camera far 2500 fine. Ocean 400x400: corners at 283 from origin; camera at (35,12,35): farthest ocean point ~ distance to (-200,-200) ≈ 337 → beyond fog far → fully fog color; matches sky horizon? Fog color should approximate the horizon sky color. Pick fog color from a sky-like haze: 0xcfe8f4? For warm sun elevation 30°, horizon is pale blue-white: 0xd8e8f0. Hmm with ACES tonemapping colors shift; pick 0xc9dfe8? Let's do a slightly warm haze: 0xd4e4ee.

    Actually water fog mixes toward fogColor, which should roughly match the horizon sky after tonemapping. ACES darkens/desaturates; scene.background is the sky (tonemapped). Mismatch is acceptable; pick fog color 0xbfd4e0... Let's do 0xc8dce8.

    Also water horizon: ocean is only 400 wide; beyond it, sky below horizon? Sky dome renders below horizon too (has a ground-ish darkening? Sky shader shows horizon glow below). With fog, the ocean edges blend to fog color; sky near horizon ~similar. Good enough.

- __ocean.heightAt must match: implement JS with the same wave array. Waves defined as JS array; GLSL generated from the same array via template string.

Wave definitions:
  const WAVES = [
    { dir: normalize(1, 0.35), amp: 0.45, len: 34, q: 0.55 },
    { dir: normalize(-0.7, 1), amp: 0.26, len: 21, q: 0.6 },
    { dir: normalize(0.2, -1), amp: 0.15, len: 12.5, q: 0.65 },
    { dir: normalize(-1, -0.4), amp: 0.07, len: 7, q: 0.7 },
  ];
  k = 2π/len; ω = sqrt(9.81 * k) (deep water); horizontal displacement q*a.

  Σa = 0.93 → max crest-trough 1.86 ✓ within 0.5-2.

  Directions: D=(dx,dz) normalized.

GLSL generation:

  const waveGLSL = WAVES.map(w => `
    {
      const float k = ${k.toFixed(6)};
      ... compute th, c, s
      disp += vec3(${(w.q*w.dx*w.amp).toFixed(6)} * c, ${w.amp} * s, ${(q*dz*a)} * c);
      nrm.x -= ${dx*k*a} * c;
      nrm.z -= ${dz*k*a} * c;
      nrm.y -= ${q*k*a} * s;
    }`).join('\n');

  Wait: disp.y uses a * s; horizontal uses (q*a*D) * c. Normal: N.x = -Σ D.x k a c; N.y = 1 - Σ q k a s; N.z = -Σ D.z k a c. ✓ (k here = wavenumber; ω only in the phase.)

JS heightAt: sum of a*sin(k*(dx*x+dz*z) - ω*t).

Boat sampling uses heightAt ✓ "must match the image" — since the boat uses heightAt, it matches by construction; and the shader uses the same constants ✓.

- Water uniforms: uTime, uSunDir, uFogColor (Color), uFogNear, uFogFar, uDeepColor, uShallowColor, uSkyZenith? Hardcode colors in the shader but as uniforms is nicer. Colors: deep 0x06455c? Tropical deep blue: 0x0b3d54? Shallow 0x2ba7a6 / turquoise 0x35c1c0. Sun color warm 0xffE0B0?

    Water fragment sketch:

      vec3 N = normalize(vNormal);
      vec3 V = normalize(cameraPosition - vWorldPos);
      float fresnel = pow(1.0 - max(dot(N,V),0.0), 5.0);
      fresnel = mix(0.02, 1.0, fresnel);
      // water base
      float shore = smoothstep(26.0, 15.0, length(vWorldPos.xz)); // 1 near island
      vec3 waterCol = mix(uDeep, uShallow, clamp(shore*0.85 + vCrest*0.25? , 0.,1.));
      // reflect sky
      vec3 R = reflect(-V, N);
      vec3 skyRefl = skyColor(R);
      vec3 col = mix(waterCol, skyRefl, fresnel);
      // sun spec
      vec3 H = normalize(V + uSunDir);
      float spec = pow(max(dot(N,H),0.0), 420.0)*1.6 + pow(max(dot(N,H),0.0), 48.0)*0.18;
      col += uSunColor * spec * (0.4+0.6*fresnel+..)? keep simple: col += uSunColor*spec;
      // foam
      float foam = crest foam + shore foam;
      col = mix(col, vec3(0.9,0.95,0.97)* (some light), foam);
      // fog
      float fogF = smoothstep(uFogNear, uFogFar, length(cameraPosition - vWorldPos));
      col = mix(col, uFogColor, fogF);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>

    skyColor(R):
      float y = clamp(R.y, 0.0, 1.0);
      vec3 c = mix(uHorizon, uZenith, pow(y, 0.55));
      float sd = max(dot(R, uSunDir), 0.0);
      c += uSunColor * (pow(sd, 800.0)*3.0 + pow(sd, 24.0)*0.25);
      return c;

    Crest foam: vCrest = disp.y (sum). foamCrest = smoothstep(0.5, 0.85, vCrest) * smoothstep(0.6,0.9, 1.0 - N.y)? Combine: use Jacobian-ish: f = smoothstep(0.55, 0.9, vCrest) * 0.6? Plus whitecaps by slope: smoothstep(0.75, 0.95, 1.0-N.y)*0.5. Also noise modulation: n = sin(worldPos.x*2.1+t)*sin(worldPos.z*1.7 - t*1.3)... use a simple hash noise for texture. Keep subtle.

    Shore foam: d = length(xz); band = smoothstep(21.0, 17.0, d) * smoothstep(13.0, 16.5, d); // ring 14-20
    Animate edge: band *= 0.6 + 0.4*sin(atan? ...) simpler: band *= (0.55 + 0.45*sin(d*3.0 - uTime*1.5 + sin(atan(vWorldPos.z, vWorldPos.x)*7.0)*1.2)); foam += band*...

    Need island shoreline radius: tune islandHeight so h=0 at r≈16-17, foam ring 13-20. Compute islandHeight and adjust constants: define island profile:

      function islandProfile(d) {
        // main dome
        const t = d / 20;
        let f = Math.max(0, 1 - t*t);
        f = f*f; // smooth at edges
        return f;
      }
      h = 11 * f * (0.72 + 0.55*fbm(x*0.06, z*0.06)) - skirt

      At center f=1: h ≈ 11*(0.72..1.27) → 8..14. Peak target 5-15 ✓ (~8-12).
      Shoreline (h=0) where f*(noise) ≈ small: f at d: (1-(d/20)²)². At d=17: t=0.85, 1-t²=0.2775, f=0.077 → h≈11*0.077*(~1.0)=0.85>0. At d=19: t=0.95, 1-t²=0.0975, f=0.0095→h≈0.1. At d=20: 0. So shoreline ≈ 19-20 with noise variation. Island across ≈ 38-40 ✓ within 30-50.

      Skirt: -smoothstep(18, 34, d)*5 → below water further out. At d=19: skirt≈ -smoothstep... (19-18)/16=0.0625 → smooth≈0.0116*? smoothstep(0.0625)=3t²-2t³=0.0113 → -0.056. OK small. So shoreline ~ d where h=0: 11*f*n ≈ smoothstep(...)*5. Roughly d≈19.5. Foam ring: band centered ~19: smoothstep(23,19,d)*smoothstep(15,18,d)? Let me set shore foam: inner = smoothstep(22.5, 19.0, d); outer = smoothstep(15.5, 18.0, d); foamShore = inner*outer. And shallow water color: shoreFactor = smoothstep(30.0, 17.0, d).

      Hmm but wave crest at the shore ring can exceed island height near the shoreline — water plane covers it; visually fine.

      Palm placement: choose positions with height > 1.2: e.g., (5, 3), (-6, 5), (2, -7), (-4, -4), (8, -2), (0, 7)? Compute y = islandHeight(x,z), ensure y > 1: with r ~6-8: f at d=7: t=0.35, 1-t²=0.8775, f=0.77 → h≈11*0.77*(0.72+0.55n) ≈ 8.5*(0.72..1.27)= 6..10.8. Plenty high — palms on mid-slope. OK y ≈ 6-9. Peak 11*1.27≈14 max ✓ (5-15).

      Wait, that makes the island pretty tall (8-14 units at r=7). Peak requirement 5-15 ✓. Fine — lush island.

      fbm: implement value noise: hash(ix,iz) → smooth interpolation, 3 octaves. Deterministic.

    Terrain coloring: for each vertex after displacement, compute approximate normal from geometry (computeVertexNormals then read normals), or compute slope from finite differences of islandHeight. Color:
      - h < 0.9 && slope low → sand (0xe8d9a8 / warmer 0xE7D8A7)
      - h < 0.35 → wet sand darker.
      - slope > threshold or h > 9 → rock (0x8a7f72)? Maybe rock only on steep: slope = 1 - normal.y.
      - else grass gradient (0x3f7a34 → drier 0x6f9440 with noise).
      Add slight random variation.

    Island receives shadows ✓ castShadow true (self-shadowing from palms/boat? Boat is far). Island shadow onto water — no. OK.

- Numbers: renderer.setAnimationLoop; clock = new THREE.Clock(); delta = clock.getDelta(); waveTime += delta; ocean uniforms uTime = waveTime. time() returns waveTime.

- Boat motion:
    Base (12, 14). Drift: pos.x = 12 + Math.sin(t*0.05)*1.2? Slowly: t*0.04. Heading = baseHeading + sin(t*0.03)*0.2.
    baseHeading facing away from island? Boat at (12,14), direction away from origin: angle = atan2(-z?, ...). Just pick heading = Math.atan2(14, 12)? whatever; boat forward direction is tangential: heading ≈ atan2(-12? ) set heading0 = Math.atan2(-14, 12)? Doesn't matter much. Use heading = 2.4 + small oscillation.

    Per frame:
      const t = waveTime;
      px = 12 + Math.sin(t*0.045)*1.4; pz = 14 + Math.cos(t*0.037)*1.4; // gentle wander, |pos| ≤ sqrt(13.4²+15.4²)+1.4 ≈ 21.8 < 25 ✓
      fwd = (cos h, 0, -sin h) (boat local +x maps here)
      side = (-sin h? ) local +z maps to (sin h, 0, cos h). Use side = (sin h, 0, cos h).
      hC = heightAt(px,pz,t)
      hF = heightAt(px+fwd.x*1.6, pz+fwd.z*1.6, t)
      hB = heightAt(px-fwd.x*1.6, ...)
      hR = heightAt(px+side.x*0.8, ...)
      hL = ...
      y = hC + 0.12 (freeboard offset — hull center)
      Basis: xAxis = normalize( (F-B) + vertical ): vec FB = (fwd*3.2, hF-hB, 0)... build:
        xA = new Vector3(fwd.x*3.2, hF - hB, fwd.z*3.2).normalize()
        zA = new Vector3(-side.x*1.6? ...

        Hmm: want zAxis ≈ horizontal perpendicular: zTmp = cross(xA, up)... then yAxis = cross(zTmp, xA). Do:
        zTmp = new Vector3().crossVectors(xA, UP).normalize() → this is "right-ish"? cross(x, up): x=(1,0,0), up=(0,1,0) → (0*0-0*1, 0*0-1*0, 1*1-0*0) = (0,0,1) ✓ perpendicular.
        But for roll, want to tilt z axis with wave: zAxis = normalize( cross(xA, (hR-hL adjusted)) )... simpler: build from 4 points:
        pB = (-fwd*1.6, hB+off), pF = (fwd*1.6, hF+off), pL = (-side*0.9, hL+off), pR = (side*0.9, hR+off) relative.
        xAxis = pF - pB; zAxis = pR - pL? Then yAxis = cross(zAxis?, ...). Let me define the boat local axes: +x forward, +y up, +z = local "right"? In a right-handed system with y up: x cross y = z? x×y=z: (1,0,0)×(0,1,0)=(0,0,1) ✓. So z = x cross y. Given xAxis (along hull), we want yAxis ≈ up tilted: yAxis = normalize(cross(zTmp?, ...)).

        Use: tmpUp from left-right gradient: rightVec = pR - pL = (side*1.8, hR-hL, 0). xAxis = pF - pB.
        yAxis = cross(rightVec?, ...). Want an orthonormal-ish basis:
        zAxisRaw = normalize(cross(xAxis, rightVec))? xAxis×rightVec: x=(1,0,0)×r=(0,0,1.8)... (1,0,0)×(0,0,1) = (0*1-0*0, 0*0-1*1, 0) = (0,-1,0) pointing down. So yAxis = normalize(cross(rightVec, xAxis)) gives (0,1,0)-ish ✓. Then zAxis = cross(xAxis, yAxis).
        makeBasis(xAxisNorm, yAxisNorm, zAxisNorm) → quaternion. Slerp with current boat quaternion, factor 1 - exp(-6*delta)? Use boat.quaternion.slerp(target, Math.min(1, 5*delta)).

      Also add slight engine bob? Skip.

    Note: boat.rotation not needed since we use quaternion.

    __boat = group.

- Palm leaves InstancedMesh castShadow = true (leaves casting shadows on island is nice). Trunks cast too.

- Island segments 150? PlaneGeometry(170,170,150,150).

- Extra polish: a few rocks? Not needed. Keep scope tight but polished.

- Tone mapping: ACESFilmic, exposure 0.65? Sky is bright; with ACES exposure ~0.55-0.7 for the sun area. Set renderer.toneMappingExposure = 0.6.

Water shader includes tonemapping_fragment which uses toneMapping() — with renderer's toneMapping ACES and toneMapped default true, the ShaderMaterial's program includes tone mapping ✓.

- Fog: THREE.Fog(color, 70, 340). Water uFogNear/Far same.

- Hemisphere light: sky color 0xbfd8e8? Ground 0x3a5a50? Intensity 0.5. Plus environment map maybe — env + hemi could overexpose; keep hemi 0.35, env from PMREM (Sky PMREM is bright). Actually Sky PMREM gives strong ambient; maybe skip hemisphere? Requirement: "add hemisphere or ambient fill light" — must include. Hemi 0.3.

    Also environment might wash out island colors; scene.environmentIntensity = 0.5 if available (r163+). To be safe, set material.envMapIntensity per material instead (MeshStandardMaterial has envMapIntensity). Set island material envMapIntensity 0.35, boat 0.6, palms 0.4. Safe across versions.

- Shadows: sun.shadow.camera left/right/top/bottom ±45, near 10, far 200, mapSize 2048. bias -0.0004, normalBias 0.6? For a terrain-scale scene, normalBias 0.5.

- Sun position: dir * 120. Target origin (default).

- Also "visible sun position" in sky: Sky addon renders a sun disc with the configured sunPosition ✓.

- Resize handler ✓.

- __ready after first render: let firstFrame = false; in loop after renderer.render: if (!ready) { (window as any).__ready = true; ready = true; }

TS strictness: everything typed. No unused vars (noUnusedLocals? tsc --strict doesn't include noUnusedLocals — only strict. But the template might run tsc --strict with noUnusedLocals? The requirement says tsc --strict; unused locals not flagged under strict. Still keep clean.)

Types for window globals: (window as any).__x = ... ✓.

Imports: THREE, Sky. Addons path 'three/addons/objects/Sky.js'.

Now write the water shader carefully.

Water vertex shader:

```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

void main() {
  vec3 pos = position; // plane already in XZ, y=0
  vec2 p = pos.xz;
  vec3 disp = vec3(0.0);
  vec3 nrm = vec3(0.0, 1.0, 0.0);
  ${WAVE_GLSL}
  pos += disp;
  vCrest = disp.y;
  vNormalW = normalize(nrm);
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

WAVE_GLSL generated:

```
{
  float th = ${k} * (${dx} * p.x + ${dz} * p.y) - ${omega} * uTime;
  float c = cos(th);
  float s = sin(th);
  disp.x += ${qdx} * c;
  disp.z += ${qdz} * c;
  disp.y += ${amp} * s;
  nrm.x -= ${nkx} * c;
  nrm.z -= ${nkz} * c;
  nrm.y -= ${nky} * s;
}
```
where qdx = q*a*dx, nkx = dx*k*a, nky = q*k*a.

Then normalize(nrm) — fine.

Fragment shader: as sketched. Add subtle normal-detail ripple? Could add small-scale procedural normal perturbation for glitter: n = normalize(n + 0.06*vec3(noiseish derivatives...)). Keep simple: two moving sin-based gradients:

```
float ripple(vec2 p, float t) { return sin(p.x*3.1 + t*1.7) * sin(p.y*2.7 - t*1.3); }
```
Perturbation: n.xz += 0.035 * vec2( d/dx approx )... Easier:
vec2 rp = vWorldPos.xz;
float r1 = sin(rp.x*2.3 + uTime*1.6) + sin(rp.y*3.1 - uTime*1.2) + sin((rp.x+rp.y)*1.7 + uTime*0.8);
Not a true gradient; approximate: n = normalize(n + vec3(0.05*sin(rp.x*4.7+uTime*2.0), 0.0, 0.05*cos(rp.y*4.3-uTime*1.7)));
Fine for sparkle.

But note: boat uses heightAt without these ripples — fine, small.

Foam noise: use a hash-based value noise in the fragment? Implement a small 2D noise:

```
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p){ ... bilinear ... }
float fbm2(vec2 p){ 2 octaves }
```

Foam mask:
```
float shoreBand = smoothstep(23.0, 19.5, d) * smoothstep(14.5, 18.0, d);
float edgeNoise = noise(vWorldPos.xz * 0.35 + vec2(uTime*0.25, -uTime*0.18));
shoreBand *= 0.5 + 0.9 * edgeNoise; // 0..~1.4 clamp
float shoreFoam = clamp(shoreBand, 0.0, 1.0) * (0.55 + 0.45*sin(d*2.2 - uTime*1.4 + edgeNoise*4.0));

float crestFoam = smoothstep(0.55, 0.95, vCrest) * smoothstep(0.35, 0.75, 1.0 - vNormalW.y + 0.35?)
```
Hmm 1-N.y is small (~0.05-0.15). For slope-based whitecap: slopeF = smoothstep(0.12, 0.3, 1.0 - vNormalW.y). Combine with crest: foam = clamp(crestFoam*slope stuff + shoreFoam). Let me define:

crestFoam = smoothstep(0.45, 0.85, vCrest) * (0.35 + 0.65*slopeF) * noiseMod.

Then final foam = clamp(shoreFoam + crestFoam*0.8, 0, 1). Foam color slightly shaded: vec3(0.92, 0.96, 0.98). Mix before or after specular? After water/sky mix, before fog: col = mix(col, foamCol, foam*0.85). Also reduce specular by foam: spec *= (1.0 - foam).

Sun spec color uniform uSunColor (warm white, e.g., 0xffe8c0 scaled).

Also sun glitter path: spec with high pow gives highlight.

Water color: deep uDeep = #0a3d52? Tropical: deep #084c61? shallow #29b3a6? Let me pick: deep = new THREE.Color(0x063c50)? Hmm richer: 0x07455e. shallow = 0x2fbdb2. Also slight subsurface tint at crests: add uSunColor * 0.08 * smoothstep for crest backlight? Skip.

Zenith color for reflection: 0x2e63b8? With ACES and sky... reflection gradient: horizon 0xcfe4f2, zenith 0x3a76c4.

Fog color 0xc3d9e6.

Now island height function in TS:

```
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function valueNoise(x: number, y: number): number {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x - ix, fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
  return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
}
function fbm(x: number, y: number): number {
  let v = 0, amp = 0.5, f = 1;
  for (let i = 0; i < 4; i++) { v += amp * valueNoise(x * f, y * f); f *= 2; amp *= 0.5; }
  return v; // 0..~1
}
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const t = d / 20;
  let f = Math.max(0, 1 - t * t);
  f = f * f;
  const n = fbm(x * 0.055 + 13.7, z * 0.055 + 7.3); // 0..1
  let h = 12.5 * f * (0.55 + 0.75 * n);
  h += f * (fbm(x * 0.22, z * 0.22) - 0.5) * 1.6; // detail
  h -= smoothstep01((d - 19) / 16) * 5.0; // skirt below sea
  return h;
}
```
smoothstep01 helper. At d=0: h = 12.5*(0.55..1.3)*1 + detail → ~7..16. Slightly over 15 possible; clamp peak: scale to 11: h = 11*f*(0.55+0.75n) → 6..14.3 + detail ±0.8 → ≤ ~15 ✓ (peak requirement 5-15; also "peak 5 to 15 units above the water" — max ~14 OK, min? Peak is highest point; fine).

Shoreline: 11*f*(0.55+0.75n) ≈ skirt. n avg 0.5 → factor ~0.925. f*10.2 = 5*ss((d-19)/16). At d=19: ss(0)=0 → need f>0: f(19)= (1-0.9025)²=0.0095 → h≈0.097>0. At d=20: f=0, skirt ss(1/16=0.0625)≈0.0113→ -0.056. So shoreline ≈ 19.3±noise. Island diameter ≈ 38-39 ✓.

Sandy beach zone: h in [−0.3, 1.3] with low slope → sand. Slope near shoreline: dh/dd at d=19: derivative of 11*f*0.925: df/dd = 2(1-t²)(-2t/20) = at t=0.95: 2*0.0975*(-0.095)= -0.0185 → dh ≈ 10.1*(-0.0185) ≈ -0.19/unit → gentle ✓ sand ring width ~ (1.3-0)/0.19 ≈ 7 units ring — nice beach.

Grass above h>1.5, rock on steep slopes (slope from normal) or high elevation? Add rock color blend where slope high: compute per-vertex normal via finite differences:

```
const e = 0.6;
const hx = islandHeight(x+e, z) - islandHeight(x-e, z);
const hz = islandHeight(x, z+e) - islandHeight(x, z-e);
slope = Math.hypot(hx, hz) / (2*e); // gradient magnitude
```
Color logic:
```
if (h < 0.55) wet/dry sand based on h
else if (slope > 0.55) rock-ish? Actually island slopes: gradient near beach ~0.2-0.4; steep inland maybe 0.6+.
grass = mix(greenA, greenB, noise)
sand → grass blend over h in [0.8, 2.0] with noise offset.
rock where slope > 0.7 blend.
```

Also underwater vertex colors irrelevant (covered), but for d>19.5 h<0: keep sand color (looks like seabed through shallow water near shore? Water is opaque — fine).

Palm placement: pick 6 candidate (x,z), compute y; ensure y > 2 else skip/retry. Candidates: (6.5, 4.5), (-7, 6), (3.5, -8), (-5.5, -6.5), (9, -3.5), (-1, 9.5), (0.5, -2)? Compute y for d≈7-9.5: f(8)= (1-0.16)²=0.7056 → h≈11*0.7056*(0.55+0.75n)... n varies 0.2-0.8 → factor 0.7-1.15 → h ≈ 5.5..8.9. All > 2 ✓. Add slight random y offset -0.2 to sit in ground.

Trunk curve: base at (x, y-0.3, z), lean direction outward from center + random. Top offset 1.2-2.2 units outward, height 3.2-4.6. Curve = CatmullRomCurve3([base, base+0.35*lean+..., top]) with mid control for curvature: points: p0 base, p1 = base + (0.4*h, 0.45*h?) let me do:
  dirOut = normalize(x, 0, z) (or random if near center), lean vector L = dirOut * leanAmt.
  p0 = (0, 0, 0) local? Build trunk in world coords directly with TubeGeometry using a curve in world space; mesh at origin. Simpler: build each trunk in local group? Just make TubeGeometry in world space and add the mesh.

  Curve points (local from palm base):
    a = base
    b = base + up*h*0.45 + L*0.25
    c = base + up*h*0.8 + L*0.65
    dtop = base + up*h + L
  CatmullRomCurve3([a,b,c,dtop]), TubeGeometry(curve, 10, radius 0.16 taper? constant 0.15, 7 radial). Trunk color 0x8a6b48, roughness 1.

  Crown position = dtop. Leaves attach there.

Leaf geometry construction:

```
function makeLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.6, 2.7, 1, 12);
  geo.translate(0, 1.35, 0); // root at origin, extends +Y
  const pos = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = y / 2.7; // 0..1 along length
    // taper
    const taper = Math.sin(Math.min(1, t * 1.15) * Math.PI) ** 0.7?
```
Hmm taper: width max at t≈0.25, → 0 at tip: w = (1 - t)^0.8 * (0.35 + 0.65*smoothstep? ) Let me do: widthFactor = Math.pow(1 - t, 0.75) * (0.35 + 0.65 * Math.min(1, t * 6)); (narrow at root too). x *= widthFactor.
    // droop: bend toward -Z? Later instance rotation tilts +Y toward horizontal; droop should curve the tip downward relative to the leaf plane. After instance tilt of -70° around X (leaf points outward slightly up), geometry -Z droop maps to... Let me define droop along -Z in geometry: z = -1.1 * t*t (tip curves toward -Z). Also midrib crease: z += Math.abs(x) * 0.35 (V cross-section, edges up). And slight tip recurve.

    pos.setZ(i, -1.0 * t * t + Math.abs(x) * 0.4);
  }
  geo.computeVertexNormals();
```
With instance pitch a≈65-80° around X: leaf direction (0,1,0)→(0,cos a, sin a). For a=75°: mostly +Z (outward), slightly up. Geometry -Z droop: local -Z maps to world: Rx(a): (0,0,-1) → (0, sin a *? ) Rx(a)·(0,0,-1) = (0, 0*cos a - (-1) sin a, 0*sin a + (-1) cos a) = (0, sin a, -cos a). At a=75°: (0, 0.966, -0.259)?? That's mostly up — wrong; droop would curl the tip upward. Want droop toward world -Y (down). So geometry droop should be along +Z? Check: Rx(a)·(0,0,1) = (0, -sin a, cos a) → at 75°: (0,-0.966, 0.259) mostly down ✓. So z droop = +1.0*t*t? But then the crease sign also flips; crease: edges lift relative to midrib: z += -|x|*0.4? Just make it consistent: midrib curves down; edges slightly up relative: z_edge = z_mid - 0.35*|x|? Hmm, crease direction is a cosmetic issue. Use z = 1.05*t*t - 0.35*Math.abs(x)*widthFactor? Fine, and tip recurve: + 0.3*t^3 * (curve up at tip)? Palm fronds recurve up at tip: z -= 0.5 * t^4? Let me do: z = 1.1*t*t - 0.55*Math.pow(t, 4) (droop then slight up at extreme tip). OK.

  Material: MeshStandardMaterial({ color 0x2e7d32? tropical green 0x388e3c, side: DoubleSide, roughness 0.9 }). Maybe vertex-color gradient darker at base? Keep single color; vary slightly via instance color? InstancedMesh supports setColorAt — can vary green per leaf. Use setColorAt with slight hue variation ✓ (instanceColor). Need material with vertexColors? No — instanceColor works with standard material automatically when set. ✓

Per-frame sway update:

```
const dummy = new THREE.Object3D();
For each leaf i: base info {pos: Vector3, quat: Quaternion, phase, amp}
  const swayX = amp * Math.sin(t * freq + phase) * gust;
  const swayZ = amp * 0.7 * Math.sin(t * freq * 0.83 + phase * 1.7) * gust;
  swayQuat.setFromEuler(swayEuler.set(swayX, 0, swayZ));
  q.multiplyQuaternions(swayQuat, baseQuat);
  dummy.position.copy(pos); dummy.quaternion.copy(q); dummy.scale.setScalar(scale);
  dummy.updateMatrix(); leaves.setMatrixAt(i, dummy.matrix);
leaves.instanceMatrix.needsUpdate = true;
```
gust = 0.7 + 0.3*sin(t*0.4) + 0.15*sin(t*1.1+2).

Base quat: Euler(tilt, azimuth, rollJitter?, 'YXZ')? With 'YXZ': R = Ry * Rx * Rz. Applied to +Y: Rz first? Intrinsic 'YXZ': yaw around world Y, then pitch around the new X, then roll around the newer Z. For leaves: want to pitch outward tilt ~ (65°..85° from vertical) then yaw to azimuth. Order: use Euler(tiltX, azimuthY, 0, 'YXZ')? In THREE, Euler order 'YXZ' means the rotation matrix = R_y(az) * R_x(tilt) * R_z(0)? Actually THREE's Euler with order 'YXZ' composes as intrinsic rotations in the order Y, then X, then Z: m = RY * RX * RZ. Vector transform: v' = RY RX RZ v. So tilt around X first, then yaw ✓ what we want. So euler = new THREE.Euler(tilt, az, 0, 'YXZ') — wait but with order 'YXZ' the first parameter is x (rotation.x = tilt), second y (az). ✓.

Tilt around 1.15-1.45 rad (66°-83°). Leaves slightly droop; also vary per leaf.

Leaf count: 7 palms × 7 leaves = 49 ✓ ≥30.

Also add coconuts: small spheres under crown (3 per palm) — extra meshes but not instanced... "all leaves of all palms as one InstancedMesh" — coconuts are not leaves; adding a few sphere meshes is fine but increases draw calls; 7 palms × 1 merged? Skip coconuts or add small icosahedron cluster as one InstancedMesh? Keep simple: skip coconuts. Actually coconuts add charm; use a single InstancedMesh for coconuts too (static). Add: InstancedMesh(sphere r0.12, brown, count=palms*3), static matrices. Cheap. OK include.

Boat detail meshes:
  - hull: CapsuleGeometry(0.55, 2.3, 6, 12) → total length 2.3+1.1=3.4 along Y; rotate z by 90° → along X. Scale (1, 0.6, 0.72)? After rotation, scaling axes: mesh.scale.set(1, 0.62, 0.75)? Capsule axis originally along Y; rotate mesh.rotation.z = Math.PI/2 → axis along X ✓. Then flat bottom: scale.y 0.62 (height), scale.z 0.75 (width). Hull length ≈ 3.4.
  - gunwale/deck: box (3.0, 0.1, 0.95) at y 0.28? Deck plank color wood.
  - cabin: box (0.9, 0.5, 0.8) at x -0.3, y 0.55, white.
  - mast: cylinder r0.045 h3.2 at x 0.7, y ~1.9.
  - sail: curved triangle: custom PlaneGeometry(1.6, 2.2, 8, 8) bent: billow along z: z = sin? Make a triangle-ish sail: use PlaneGeometry and taper columns toward top? Simpler: use a "curtain" sail: plane 1.5 wide × 2.0 tall, bend along vertical mast edge: billow = 0.35 * sin(pi * u) * (1 - v*0.3)? Parametrize: u along width (from mast 0→1), v height. bulge z = 0.4 * Math.sin(Math.PI * u) * (0.35 + 0.65*(1 - v))? Top narrower: also scale x by (1 - 0.45*v) to make a triangle-ish. Build manually with BufferGeometry or transform plane geometry. Do the transformation.
    Material white DoubleSide, slight warm.
  - boom: thin cylinder along X at sail foot.
  Position the sail at the mast.

  Boat group scale ~ length 4 units: hull 3.4 + bow? Add a cone bow: ConeGeometry(0.5, 0.9, 12) rotated to point +x at x=1.9? Cone points +Y by default; rotate z by -90° → points +x ✓ scale y? Match hull cross-section. Total length ~ 1.9+0.45 + stern 1.7 ≈ 4.05 ✓ "about 4 units long".

  Simpler alternative: skip cone; capsule gives rounded bow/stern; scale length to 3.9: CapsuleGeometry(0.55, 2.8) length 3.9. Then meshes: hull, deck, cabin, mast, sail, boom = 6 ✓. Add a bowsprit? Fine.

  castShadow on each mesh.

  Boat quaternion baseline: build geometry along +x with keel at y≈-0.25 so waterline at y=0 local: hull center at y=0.1? Set: hull center y = 0.18 (so bottom ~0.18-0.34=-0.16 underwater with freeboard offset 0.12 → net submersion ~0.04..? Let's compute: boat group y = hC + 0.12. Hull capsule radius 0.55 scaled y 0.62 → half-height 0.34. Hull center local y = 0.18 → world y = hC+0.3 → hull bottom = hC - 0.04 (just below surface ✓), deck top ~ hC+0.12+0.18+0.34+... deck local 0.45 → world hC+0.57 above water ✓ nice freeboard ~0.55.

Now Sky import path and usage typed: Sky class from addons; its material uniforms are typed any-ish (ShaderMaterial.uniforms is { [uniform: string]: IUniform }) ✓.

PMREM from scene with only sky: fromScene(envScene, 0.02?) default sigma 0. OK. Note: renderer must exist. envRT texture assigned to scene.environment.

Potential issue: PMREMGenerator.fromScene with a Sky using camera far? It uses its own camera (near 0.1? fromScene(scene, sigma, near, far) defaults near 0.1 far 100). Sky box scaled 10000 → outside far 100! But Sky's vertex forces gl_Position.z = w → depth = far... But positions still get clipped by the frustum? For z=w → z_ndc = 1, within clip range ✓. x,y within ±1 ✓. So sky renders in PMREM ✓ (this is how the official examples generate env? e.g., webgl_shaders_ocean does:

    renderTarget = pmremGenerator.fromScene( skyScene ); where skyScene contains only sky.

Yes, the official ocean example does exactly that. ✓)

Actually in the official example they keep a separate scene 'skyScene' with its own Sky instance? Let me recall... webgl_shaders_ocean:

```
const sky = new Sky();
sky.scale.setScalar( oceanWidth * 4? ...
const skyScene = new THREE.Scene();
skyScene.add( sky );
...
if ( needsUpdate ) {
  sky.material.uniforms['sunPosition'].value.copy( sun );
  water.material.uniforms['sunDirection'].value.copy( sun ).normalize();
  scene.add( water );
  if ( renderTarget !== undefined ) renderTarget.dispose();
  renderTarget = pmremGenerator.fromScene( skyScene );
  scene.environment = renderTarget.texture;
  water.material.uniforms['tDiffuse'].value = renderTarget.texture;?
```
Something like that. They re-render on GUI changes. For us: one-time at init with fixed sun. Then remove sky from skyScene and add to main scene — or make a second Sky for env? Just move it: envScene.add(sky) → fromScene → scene.add(sky) (removes from envScene automatically). ✓

Water reflection: analytically computed sky gradient (no tDiffuse needed) — good, keeps shader self-contained.

Renderer init: antialias true. powerPreference 'high-performance'.

Camera fov: 55. At (35,12,35) looking at (0,2,0): distance ~50; island 40 across fits nicely; boat at (12,14) is in view ✓ (between camera and island? camera at (35,35) looking toward origin; boat (12,14) is in the middle area ✓).

Fog near/far: 60 / 330.

Sun elevation ~30°, azimuth: sunDir = normalize(0.55, 0.5, -0.42)? Compute elevation: y/|v|: |v| = sqrt(0.3025+0.25+0.1764)=sqrt(0.7289)=0.8537 → el = asin(0.5857)=35.8°. Want ~28-32: y=0.45: |v|=sqrt(0.3025+0.2025+0.1764)= sqrt(0.6814)=0.8255 → sin=0.545 → 33°. Try (0.6, 0.42, -0.5): |v| = sqrt(0.36+0.1764+0.25)=sqrt(0.7864)=0.8868, sin=0.4736→28.3° ✓. Direction from origin toward sun: (0.6,0.42,-0.5) → sun in +x, -z quadrant → to the right of camera view (camera looks toward -x,-z). Sun visible in frame? Camera forward ≈ (-0.70,-0.2,-0.70); sun dir (0.677,0.474,-0.564): dot with forward = -0.474-0.095+0.395= -0.174 → slightly behind → sun disc not visible, but warm side-lighting + water specular path visible to the right. Hmm "visible sun position" means the sun in the sky is visible/configured. Would be nicer if sun is in view: pick sun in -x,+z?? Then backlit with island silhouette and bright specular path toward camera — dramatic! Sun dir toward (-0.45, 0.38, -0.8)? That's -x -z: forward dot = 0.315+0.076+0.56= 0.95?? Forward=(-0.707,-0.202,-0.707) normalized: dot with (-0.45,0.38,-0.8)/|..|: |v|=sqrt(0.2025+0.1444+0.64)=sqrt(0.9869)=0.9934 → dir≈(-0.453,0.383,-0.805). Dot = 0.320+(-0.077)+0.569= 0.812 → ~35° off axis → sun visible in frame upper-left-ish. Elevation asin(0.383)=22.5°. Nice golden hour with the sun in view, glitter path on the water toward the camera, island rim-lit. But the island's camera-facing side is in shadow → need fill: hemi 0.5 + environment. Backlit palms may look too dark. Compromise: sun (-0.25, 0.4, -0.88): dot = 0.177-0.081+0.622=0.718 → 44° off — still in frame edge? FOV 55° vertical, aspect wide → half-angle horizontal ~40°+. 44° might be at the edge. Elevation asin(0.4/0.99)=23.7°.

Let me pick sunDir = normalize(-0.35, 0.42, -0.84): |v| = sqrt(0.1225+0.1764+0.7056)= sqrt(1.0045)=1.0022 → (-0.349, 0.419, -0.838). Elevation 24.8°. Dot with forward (camera (35,12,35)→(0,2,0): f = (-35,-10,-35)/norm(48.7?) = (-0.718,-0.205,-0.718)): dot = 0.251 - 0.086 + 0.602 = 0.767 → 40° off-axis. Vertical half-fov 27.5°, horizontal half (aspect 16:9) ~44°. So sun near the left edge, probably visible. Camera roll: sun appears upper-left. Fine — "visible sun position" is satisfied reasonably; the Sky's sun disc is in the scene. Even if barely at the edge, the specular path is definitely visible. OK.

Hmm but backlighting makes the beach facing the camera dim. With environment (sky PMREM) + hemi 0.45, should look moody and nice. Let me raise the sun elevation a bit: (-0.38, 0.52, -0.77): |v|=sqrt(0.1444+0.2704+0.5929)=sqrt(1.0077)=1.0038 → (-0.3786,0.518,-0.767), elevation 31.2°. Dot with forward: 0.272-0.106+0.551=0.717 → 44°. Sun toward the edge. Compromise final: sunDir = (-0.42, 0.46, -0.78) normalized ≈ (-0.4189? ) |v| = sqrt(0.1764+0.2116+0.6084)= sqrt(0.9964)=0.9982 → (-0.4208, 0.4608, -0.7814). Elevation 27.4°, dot = 0.302-0.0945+0.561=0.769 → ~39.7°. Use this.

Sky params: turbidity 5.5, rayleigh 2.2? For sunset-ish, rayleigh 2-3, mieCoefficient 0.006, mieDirectionalG 0.85. Exposure 0.55.

Water uniform sun direction = sunDir normalized ✓ matches Sky.

Directional light: color 0xffe0b8? intensity 2.6 (physically correct lighting? renderer.useLegacyLights default false in recent → intensity in "candela-ish"? For directional, intensity ~3 with ACES works). Position sunDir*150. Shadow camera ±48, near 40, far 320. mapSize 2048.

Hemi: (0xbfd9e8 sky, 0x2e4a3f ground?, 0.5). Also small ambient? Hemi is enough.

Environment intensity: island 0.4, boat 0.5, trunk/leaves 0.45.

Now code structure:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------- helpers, noise ----------
// ---------- waves ----------
const GRAVITY = 9.81;
interface Wave { dx: number; dz: number; amp: number; k: number; omega: number; q: number; }
const WAVES: Wave[] = [...];

function heightAt(x,z,t) {...}

// shader gen
const waveGLSL = ...

// ---------- renderer/scene/camera ----------
// ---------- sky ----------
// ---------- lights ----------
// ---------- ocean ----------
// ---------- island ----------
// ---------- palms ----------
// ---------- boat ----------
// ---------- events, loop ----------
```

Strict TS: PlaneGeometry attributes typed BufferAttribute | InterleavedBufferAttribute — `geometry.getAttribute('position') as THREE.BufferAttribute`.

Note: `geo.attributes.position` typed as `BufferAttribute | InterleavedBufferAttribute`; use getAttribute and cast.

Water geometry: PlaneGeometry(400, 400, 256, 256); geo.rotateX(-Math.PI/2). Then position attribute y≈0, x,z spread.

Ocean mesh: frustumCulled = false? Plane 400 wide always in view; keep default (bounding sphere computed from pre-displacement geometry; displacement ±1 negligible). Fine.

ShaderMaterial fog false (manual). transparent false.

Water uniform colors as THREE.Color — but tone mapping applied to shader output: colors given as hex are in sRGB; with renderer outputColorSpace sRGB + working color space linear: `new THREE.Color(0x...)` in recent three is converted? Color hex set applies... In r152+, `Color.setHex` uses SRGBColorSpace by default and converts to working (linear)? Yes: with ColorManagement enabled (default), Color.setHex(hex) converts sRGB→linear-srgb working space. So uniform colors are linear ✓ matches shader lighting computations, and colorspace_fragment converts back ✓. Good.

Fog color for scene.fog: THREE.Fog accepts color — internally converted similarly. Fog applied in shader in linear space ✓. Manual water fog uses same uniform Color → consistent ✓.

Island vertex colors: set as linear? When setting vertex colors via Color set with hex, converted to linear ✓ then attribute values are linear; material vertexColors uses them as-is (linear) ✓.

Now boat height sampling and orientation code:

```ts
const boatState = { heading: 2.2 };
function updateBoat(t: number, dt: number): void {
  const px = 12 + Math.sin(t * 0.05) * 1.3;
  const pz = 14 + Math.cos(t * 0.041) * 1.3;
  const heading = 2.35 + Math.sin(t * 0.03) * 0.25;
  const fx = Math.cos(heading), fz = -Math.sin(heading);
  const sx = Math.sin(heading), sz = Math.cos(heading);
  const hC = heightAt(px, pz, t);
  const hF = heightAt(px + fx * 1.7, pz + fz * 1.7, t);
  const hB = heightAt(px - fx * 1.7, pz - fz * 1.7, t);
  const hR = heightAt(px + sx * 0.8, pz + sz * 0.8, t);
  const hL = heightAt(px - sx * 0.8, pz - sz * 0.8, t);
  boat.position.set(px, hC + 0.14, pz);
  // basis
  xAxis.set(fx * 3.4, hF - hB, fz * 3.4).normalize();
  rightV.set(sx * 1.6, hR - hL, sz * 1.6);
  yV.crossVectors(rightV, xAxis).normalize();
  zV.crossVectors(xA, yV).normalize();
  m.makeBasis(xA, yV, zV);
  targetQ.setFromRotationMatrix(m);
  boat.quaternion.slerp(targetQ, Math.min(1, dt * 6));
}
```

Check: xAxis along +x (forward). rightV along local +z? Local +z in world = (sin h, 0, cos h) ✓ (sx, sz). yV = rightV × xAxis: with flat water: rightV=(sx,0,sz), xAxis=(fx,0,fz)=(cos h,0,-sin h). cross = (0*fz - sz*0, sz*fx - sx*fz, sx*0 - 0*fx) = (0, sz*fx - sx*fz, 0). sz*fx - sx*fz = cos h cos h - sin h (-sin h) = 1 ✓ yV=(0,1,0) ✓. zV = xA × yV = (fx,0,fz)×(0,1,0) = (0*0 - fz*1, fz*0 - fx*0, fx*1 - 0) = (-fz, 0, fx) = (sin h, 0, cos h) ✓ matches local +z.

So makeBasis(x=forward, y=up, z=side) — and the boat geometry built along +x, with +z as one side. Hull is symmetric anyway.

Sail orientation: sail plane extends along +x (from mast), billow toward +z or -z; either fine.

Leaves sway and boat use clock time t = waveTime.

Resize:

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

Animation loop:

```ts
const clock = new THREE.Clock();
let ready = false;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms.uTime.value = waveTime;
  updateBoat(waveTime, dt);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!ready) { ready = true; (window as any).__ready = true; }
});
```

__ocean:

```ts
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveTime,
};
```

Expose __scene, __camera, __renderer, __boat, __island, __leaves, __sun.

Wave GLSL generation — beware template literals inside a single file; fine.

Numbers in GLSL need decimal point: use toFixed(6).

Now write the fragment shader fully:

```
uniform float uTime;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uHorizonColor;
uniform vec3 uZenithColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;

varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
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
float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 3; i++) {
    v += a * vnoise(p);
    p = p * 2.13 + 17.0;
    a *= 0.5;
  }
  return v;
}

vec3 skyColor(vec3 r) {
  float y = clamp(r.y, 0.0, 1.0);
  vec3 c = mix(uHorizonColor, uZenithColor, pow(y, 0.55));
  float sd = clamp(dot(r, uSunDir), 0.0, 1.0);
  c += uSunColor * (pow(sd, 900.0) * 2.0 + pow(sd, 20.0) * 0.18);
  return c;
}

void main() {
  vec3 N = normalize(vNormalW);
  // small-scale ripple detail
  vec2 rp = vWorldPos.xz;
  float rx = sin(rp.x * 3.7 + uTime * 1.9) + 0.6 * sin(rp.x * 7.3 - rp.y * 2.1 + uTime * 2.6);
  float rz = cos(rp.y * 3.3 - uTime * 1.6) + 0.6 * sin(rp.y * 6.7 + rp.x * 2.3 - uTime * 2.2);
  N = normalize(N + vec3(rx * 0.028, 0.0, rz * 0.028));

  vec3 V = normalize(cameraPosition - vWorldPos);
  float dist = length(cameraPosition - vWorldPos);

  float fres = pow(1.0 - max(dot(N, V), 0.0), 5.0);
  fres = clamp(0.02 + 0.98 * fres, 0.0, 1.0);

  float shore = smoothstep(30.0, 16.0, length(vWorldPos.xz));
  float depthMix = clamp(shore * 0.9 + smoothstep(-0.2, 0.8, vCrest) * 0.25, 0.0, 1.0);
  vec3 waterCol = mix(uDeepColor, uShallowColor, depthMix);

  // Subsurface glow toward the sun through crests
  float ss = pow(max(dot(V, -uSunDir), 0.0), 3.0) * smoothstep(0.0, 0.85, vCrest);
  waterCol += uShallowColor * ss * 0.35;

  vec3 R = reflect(-V, N);
  R.y = abs(R.y)?
```
Hmm reflect(-V,N) gives reflection direction with y mostly positive; keep. skyColor(R).

```
  vec3 col = mix(waterCol, skyColor(R), fres);

  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 360.0) * 2.2 + pow(ndh, 48.0) * 0.22;

  // foam
  float dC = length(vWorldPos.xz);
  float ang = atan(vWorldPos.z, vWorldPos.x);
  float foamN = fbm(rp * 0.35 + vec2(uTime * 0.22, -uTime * 0.17));
  float band = smoothstep(23.5, 19.5, dC) * smoothstep(14.0, 18.0, dC);
  float shoreFoam = band * (0.45 + 0.8 * foamN) * (0.6 + 0.4 * sin(dC * 2.4 - uTime * 1.5 + ang * 5.0 + foamN * 5.0));
  float slopeFoam = smoothstep(0.10, 0.28, 1.0 - vNormalW.y);
  float crestFoam = smoothstep(0.5, 0.9, vCrest) * (0.3 + 0.7 * slopeFoam) * (0.4 + 0.6 * foamN);
  float foam = clamp(shoreFoam + crestFoam, 0.0, 1.0);

  spec *= 1.0 - foam * 0.85;
  col += uSunColor * spec;
  vec3 foamCol = vec3(0.9, 0.94, 0.97) * (0.75 + 0.25 * foamN);
  col = mix(col, foamCol, foam * 0.9);

  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Wait — `#include <tonemapping_fragment>` operates on gl_FragColor: the chunk is `gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );` guarded by `#if defined( TONE_MAPPING )`. ✓ colorspace_fragment: `gl_FragColor = linearToOutputTexel( gl_FragColor );` ✓.

But gl_FragColor in three's ShaderMaterial: still supported (WebGL2 with GLSL3? ShaderMaterial defaults to GLSL1 syntax which is auto-converted? Three keeps GLSL1 style and prepends; gl_FragColor works fine).

vCrest max = Σa = 0.93. Crest foam smoothstep(0.5, 0.9) OK.

1 - vNormalW.y: typical magnitude? k*a: wave 1: k=0.185, a=0.45 → 0.083; wave 2: k=0.30, a=0.26 → 0.078; wave 3: k=0.503, a=0.15 → 0.075; wave 4: k=0.898, a=0.07 → 0.063. N.xz max sum ~0.3 → 1-N.y max ~0.043?? Hmm 1 - cos where tan ~0.3 → 1-0.958=0.042. So slopeFoam smoothstep(0.10,0.28,...) rarely fires. Lower thresholds: smoothstep(0.02, 0.09, 1-N.y). But we pass vNormalW before ripple perturbation? Pass the wave normal varying; use that. Adjust: slopeFoam = smoothstep(0.03, 0.10, 1.0 - vNormalW.y). With ripple perturbation added later only in fragment, fine.

Steepness q adds more: q*k*a: q~0.6: 0.6*0.083=0.05 per wave in N.y reduction at crests — combined with slope, whitecaps on steep crests. OK.

Also check Gerstner doesn't fold: Σ q*a*k*? Horizontal displacement amplitude Σ q a = 0.6*(0.45+0.26+0.15+0.07)*≈ 0.56 total — gentle.

Now island geometry generation:

```ts
const islandGeo = new THREE.PlaneGeometry(170, 170, 150, 150);
islandGeo.rotateX(-Math.PI / 2);
const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
const colors = new Float32Array(pos.count * 3);
for each vertex:
  x = pos.getX(i), z = pos.getZ(i);
  h = islandHeight(x, z);
  pos.setY(i, h);
  // slope
  const e = 0.7;
  const gx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
  const gz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
  const slope = Math.hypot(gx, gz);
  color selection...
pos.needsUpdate = true;
islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
islandGeo.computeVertexNormals();
```

Color logic (using THREE.Color instances, lerp):

```ts
const cSand = new THREE.Color(0xe8dcae);
const cWetSand = new THREE.Color(0xcbb27f);
const cGrassA = new THREE.Color(0x2f7a2f)? richer: 0x3c8a3a
const cGrassB = new THREE.Color(0x77a24a)? dry
const cRock = new THREE.Color(0x7d746a);
tmp color per vertex:
const nVar = fbm(x * 0.35 + 5, z * 0.35 + 9); // 0..1
let col: Color;
if (h < 0.15) col = wet sand? Actually underwater (h<0) → darker sand; above 0..:
  const beachT = smoothstep01((h - 0.35 - nVar * 0.4) / 1.1); // 0 sand → 1 grass
  col = cSand.clone().lerp(cGrass, beachT) where grass = grassA.lerp(grassB, nVar2)
  below water: col = cWetSand slightly darker with depth.
  rock: rockT = smoothstep01((slope - 0.55) / 0.5); col.lerp(cRock, rockT);
  Also high elevation: cold? Skip.
```

Implement with helper smoothstep01(clamped). Use pre-allocated temp colors to avoid GC — either works.

Edge of island plane (d up to 85*sqrt2≈120): h = -5 skirt constant → flat underwater, fine.

Also island vertex count 151² = 22801, islandHeight calls: 5 per vertex → 114k calls with fbm(4 octaves) → fine.

Palm construction:

```ts
function buildPalm(base: THREE.Vector3, outDir: THREE.Vector2, height: number, lean: number): { crown: THREE.Vector3 } {
  const up = new THREE.Vector3(0, 1, 0);
  const leanV = new THREE.Vector3(outDir.x, 0, outDir.y).multiplyScalar(lean);
  const p0 = base.clone();
  const p1 = base.clone().addScaledVector(up, height * 0.4).addScaledVector(leanV, 0.18);
  const p2 = base.clone().addScaledVector(up, height * 0.75).addScaledVector(leanV, 0.55);
  const p3 = base.clone().addScaledVector(up, height).addScaledVector(leanV, 1.0);
  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunkGeo = new THREE.TubeGeometry(curve, 12, 0.16, 7, false);
  const trunk = new THREE.Mesh(trunkGeo, trunkMat);
  trunk.castShadow = true; trunk.receiveShadow = true;
  palmGroup.add(trunk);
  return p3;
}
```

Leaf instancing:

```ts
const leafGeo = makeLeafGeometry();
const leafMat = new THREE.MeshStandardMaterial({ color 0x3f8f3f? , side: THREE.DoubleSide, roughness: 0.85 });
leafMat.envMapIntensity = 0.45;
const leafCount = palms.length * LEAVES_PER_PALM; // 7*7=49
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, leafCount);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
```

Per-leaf data array: { pos, baseQuat, phase, amp, scale }.

setColorAt: leaves.setColorAt(i, color) — must be called before first render; instanceColor.needsUpdate = true.

Update function per frame as described.

Coconuts: InstancedMesh(SphereGeometry(0.13, 8, 6), brownMat, palms.length * 3) static.

Boat build:

```ts
const boat = new THREE.Group();
const hullMat = new THREE.MeshStandardMaterial({ color: 0xf4f1e6, roughness: 0.55, metalness: 0.05 });
hullMat.envMapIntensity = 0.6;
const hull = new THREE.Mesh(new THREE.CapsuleGeometry(0.55, 2.7, 6, 14), hullMat);
hull.rotation.z = Math.PI / 2;
hull.scale.set(1, 1, 0.72)?
```
Wait after rotation.z=90°, the mesh's local axes are rotated; scale is applied before rotation? In three, scale is applied in the object's local space then rotation... matrix = T * R * S. Scale axes are the geometry's axes: capsule axis is along geometry Y. Scale (1, 1, 0.72) squishes geometry z (width) ✓, height y remains full radius 0.55. Then rotate so axis is along world x. Hull vertical half-height 0.55 → submergence: center y 0.18 → bottom -0.37?? With group offset 0.14: world bottom = hC+0.14+0.18-0.55 = hC-0.23 — deep. Flatten hull vertically: scale geometry y? Can't scale after rotation as desired... Use scale on geometry instead: hullGeo.scale(1, 0.62, 0.8) before rotation? Geometry scale: capsule axis y: scaling y shrinks length not height. Hmm: capsule along Y: radius in x,z; length in y. To flatten vertically post-rotation (axis→x): flatten world y = geometry z; flatten world z (width) = geometry x. So geometry.scale(0.72, 1, 0.6): width (x) 0.72, length (y) 1, height (z) 0.6. Then rotate mesh z=π/2: geometry x → world -y? Rotation z by +90°: x→y, y→-x. So geometry x (width 0.72·r) → world y (height) ✓; geometry z (0.6·r) → world z (width) ✓; geometry y (length) → world -x ✓ (axis along x).

So: hullGeo = CapsuleGeometry(0.55, 2.6, 6, 14); hullGeo.scale(0.72, 1, 0.62); hull.rotation.z = π/2; hull.position.y = 0.16. Half-height = 0.55*0.62 = 0.341. World: group y = hC + 0.14; hull center world y = hC + 0.30; bottom = hC - 0.04 ✓; top = hC + 0.64.

Deck: BoxGeometry(2.9, 0.08, 0.72) at y 0.42, x 0. Wood color 0x9c6b43. Hmm hull top is 0.50 (0.16+0.34); deck 0.44 inside hull top area — visible from above through open hull? Hull is a closed capsule — top is closed. Deck box at y=0.47 slightly above hull top curve center: hull top is y=0.16+0.341=0.50 at centerline. Deck 0.52 thickness 0.07 → sits like a center walkway. Fine, or make deck a slightly larger flat box at y 0.45 to look like a gunwale cover. Visually enough.

Cabin: Box(0.85, 0.42, 0.6) at (-0.45, 0.62, 0)? On top of deck: y = 0.52+0.21=0.73? Place cabin center y 0.7, white, plus a small dark box for windows? Skip windows... Add a roof? Keep cabin + mast + sail + boom.

Mast: CylinderGeometry(0.035, 0.05, 3.0, 8) at (0.55, 0.52+1.5=2.0? base at deck 0.5 → center y 2.0, top 3.5.

Sail: main triangle from mast: geometry: PlaneGeometry(1.5, 2.1, 10, 10) transformed:
  For each vertex: u = (x + 0.75)/1.5 (0 at mast side? Plane is centered), v = (y + 1.05)/2.1 (0 bottom, 1 top).
  Shape: taper toward top: newX = u * (1.5 * (1 - 0.55 * v))? So width shrinks at top → triangular-ish sail (luff along mast, leech slanted).
  Billow: newZ = 0.38 * sin(π * min(u,1)) * (1 - 0.4 * v)? plus curve.
  Then position: sail mesh position (0.55 + ? ) place sail geometry so luff (u=0 edge) is at x=0 local; mesh at mast x. Boom: CylinderGeometry(0.03,0.03,1.5) rotated z 90° at (0.55+0.75?, 0.55, 0)? Boom along x from mast: center x = 0.55+0.72, y = 0.56.

  Sail material: MeshStandardMaterial({ color: 0xf7f3e8, side: DoubleSide, roughness: 0.9 }) envMapIntensity 0.5. castShadow true. Sail casting shadow on water not visible but on deck ✓.

  Sail vertical placement: bottom at boom y 0.58: geometry v=0 at y=-1.05 → mesh y = 0.58+1.05 = 1.63.

Also small flag at mast top? Skip. Red trim on hull: add a thin box stripe? Skip.

Also add bowsprit? Skip.

Check boat total meshes: hull, deck, cabin, mast, sail, boom = 6 ✓.

Group name 'boat'. boat.position initial (12, ?, 14).

Scene graph: scene.add(ocean, island, palmGroup, boat, sky). sun + sun.target default origin.

Also island.receiveShadow = true; island.castShadow = true.

Check shadow coverage: sun dir (-0.42,0.46,-0.78)*150 → position (-63, 69, -117). Shadow camera ortho ±48 covers island r~25 and boat ~21 ✓ (from light's perspective). near 20 far 350. Light position distance 150; scene extent along light direction: island at origin, box ±48 around origin projected... set shadow camera near 40? Distance from light pos to origin = 150; island radius 25 → near = 150-40=110? Safe near 60, far 260. Actually ortho shadow camera positioned at light.position looking at target; near/far along that axis: objects within ±(size) of origin: near 150-60=90? Use near 50, far 300 — safe.

normalBias 0.4? For terrain acne: bias -0.0005, normalBias 0.5. PCFSoft.

Now double-check Sky uniform names: 'turbidity', 'rayleigh', 'mieCoefficient', 'mieDirectionalG', 'sunPosition', 'up'? Sky uniforms include 'up' (vec3). Setting sunPosition ✓.

renderer.outputColorSpace = THREE.SRGBColorSpace (default anyway).

Tone mapping ACESFilmic; exposure 0.55.

Fog: new THREE.Fog(0xc7dcec, 60, 330). Water uFogColor same color, near/far same.

Sky horizon color for water reflection approximates: uHorizonColor 0xd7e7f2, uZenithColor 0x2f66b0? With ACES these get darkened; fine.

Sun color uniform: 0xffd9a0 scaled intensity ~ (1.0, 0.85, 0.65)*? Keep 0xffdcae.

Deep 0x0a4156? Shallow 0x1fa9a0? Let me pick deep #0b3e54 hmm more tropical: deep #084657, shallow #21b0a8.

Also want subtle ambient occlusion-ish darkening in troughs: waterCol *= (0.85 + 0.3*smoothstep(-0.6,0.6,vCrest))? Depth mix already brightens crests. OK.

Water plane y position: 0. Ocean mesh at origin.

Island skirt at -5: at d 35, water depth 5 — opaque water hides. ✓

Camera near 0.1 far 2500.

One more requirement: "Ocean ... (at least 400 x 400 units, centered at origin)" ✓ PlaneGeometry(400,400).

"Expose the same wave function to JavaScript" ✓.

"heightAt returns vertical displacement your shader applies at the undisplaced position (x, z) at wave time t" ✓ sum of a*sin(k·p - ωt).

Boat "height follows water: y = heightAt(x, z, time()) plus constant offset" ✓ 0.14 offset. "pitch and roll follow wave slope (sample heightAt in front, behind, and beside the hull)" ✓.

Island "30-50 units across" ~38-40 ✓ "peak 5-15" ✓ max ~14.

Palm trees ≥5: 7 ✓. Leaves ≥30 instances: 49 ✓ one InstancedMesh ✓ sway with instanceMatrix.needsUpdate ✓.

__island: expose island mesh ✓ receives shadows ✓.

Sky: Sky addon ✓ visible sun ✓.

__sun: directional light ✓ shadows ✓ shadow camera covers island+boat ✓.

Hemisphere fill ✓.

scene.fog ✓ ACES ✓ sRGB ✓.

Camera exactly (35,12,35) lookAt(0,2,0) ✓ no controls.

Performance: ocean 256×256 segments ✓ (66k verts, vertex shader with 4 waves — fine). Shadow 2048 ✓.

Now, potential TS strict issues:
- `renderer.setAnimationLoop(cb)` ✓.
- Import Sky types ✓.
- `(window as any)` ✓.
- BufferAttribute casts ✓.
- No unused imports.

Edge: `THREE.CapsuleGeometry` exists ✓ (r140+).

Instance color: `leaves.setColorAt(i, c)` — after all set, `if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;`.

Now let me write makeLeafGeometry with careful math:

```ts
function makeLeafGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(0.62, 2.7, 1, 14);
  geo.translate(0, 1.35, 0);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const t = THREE.MathUtils.clamp(y / 2.7, 0, 1);
    const width = Math.pow(1 - t, 0.7) * (0.3 + 0.7 * Math.min(1, t * 5 + 0.15));
    const nx = x * width;
    const nz = 1.05 * t * t - 0.5 * t * t * t * t - 0.32 * Math.abs(nx);
    pos.setXYZ(i, nx, y, nz);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}
```

Check droop direction: instance tilt a around X maps +Y→(0,cos a, sin a); geometry +z droop → world (0, -sin a, cos a): at a≈1.25 rad (72°): (0,-0.95,0.31) mostly down ✓ tip curves downward.

Crease: -0.32*|nx| lifts edges? Edges get -z relative to midrib → in world, -z maps to (0, sin a, -cos a)·? Edges up-ish: at a=72°, (0, 0.95, -0.31)*0.32|nx| → edges higher ✓ V cross-section.

Base quat: Euler(tilt, az, 0, 'YXZ') — with 'YXZ' rotation.x = tilt applied around X ✓ then yaw.

Wait: THREE's Euler order 'YXZ' → matrix R = R_Y(y) R_X(x) R_Z(z)? THREE's Euler order string means the order of intrinsic rotations applied: for 'YXZ', rotation around Y, then around new X, then around new Z; equivalent matrix M = Ry * Rx * Rz. Vector: M v = Ry(Rx(Rz v)). So tilt (x) applied before yaw ✓ good.

But wait: I want the leaf to tilt outward from the crown: after Rx(tilt), leaf direction (0, cos tilt, sin tilt) — tilts toward +Z; then yaw az rotates around Y distributing ✓.

Sway: premultiply world-space rotation: qFinal = qSway * qBase ✓ rotate around attachment point (instance origin = geometry root at crown) ✓.

Leaf scale variation 0.8-1.15.

Crown: leaves attach at p3 (trunk top). Slight downward offset for attach: crown + (0,-0.05,0).

Trunk radius 0.16 constant; real palms taper — could use custom radius via TubeGeometry? TubeGeometry is constant radius. Acceptable. Or scale trunk mesh? Non-uniform scale would distort curve. Keep.

Add trunk rings texture? No.

Now palms: 7 positions:

```
const palmSpots: Array<[number, number]> = [
  [6.5, 4.5], [-7.5, 5.5], [3.5, -8.0], [-6.0, -6.0], [9.5, -3.0], [-1.5, 9.0], [1.0, -1.0]?
```
Last is near center (peak) — fine, h high. Maybe [0.5, 3.0]. Whatever, y computed; if y < 1.5, adjust y anyway (place at computed). All computed y will be ~4-13.

outDir = normalize(x, z) (outward); if length < 0.5 use (1,0).

height = 3.4 + rand*1.4 (use hash-based pseudo-random for determinism: r = hash2(i*7.3, i*3.1)).

lean = 0.8 + r2*1.2.

LEAVES_PER_PALM = 7; leafCount 49.

Az per leaf = j * (2π/7) + palmPhase + small rand. Tilt = 1.05 + r*0.45.

Wind sway amplitude 0.05 + r*0.04, freq 0.9 + r*0.8, phase rand*2π.

updateLeaves(t):

```ts
const gust = 0.75 + 0.25 * Math.sin(t * 0.45) + 0.12 * Math.sin(t * 1.3 + 1.7);
for (let i = 0; i < leafData.length; i++) {
  const L = leafData[i];
  const sx = L.amp * gust * Math.sin(t * L.freq + L.phase);
  const sz = L.amp * 0.8 * gust * Math.sin(t * L.freq * 0.77 + L.phase * 1.9 + 1.0);
  swayEuler.set(sx, 0, sz);
  swayQ.setFromEuler(swayEuler);
  tmpQ.multiplyQuaternions(swayQ, L.baseQuat);
  dummy.position.copy(L.pos);
  dummy.quaternion.copy(tmpQ);
  dummy.scale.setScalar(L.scale);
  dummy.updateMatrix();
  leaves.setMatrixAt(i, dummy.matrix);
}
leaves.instanceMatrix.needsUpdate = true;
```

Coconut instanced mesh static:

```ts
const cocoGeo = new THREE.SphereGeometry(0.13, 10, 8);
const cocoMat = new THREE.MeshStandardMaterial({ color: 0x6b4f2a, roughness: 0.9 });
const cocos = new THREE.InstancedMesh(cocoGeo, cocoMat, palmSpots.length * 3);
For each palm p, for k in 0..2: position = crown + offset (r 0.18, angles), y -0.15.
cocos.castShadow = true;
```

Now island height function detail — smoothstep01 helper:

```ts
function sstep(a: number, b: number, x: number): number {
  const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}
```

islandHeight:

```ts
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const t = d / 20;
  let f = Math.max(0, 1 - t * t);
  f *= f;
  if (f <= 0) return -sstep(19, 34, d) * 5.5;
  const n = fbm(x * 0.055 + 13.1, z * 0.055 + 7.7);
  let h = 11 * f * (0.5 + 0.85 * n);
  h += f * (fbm(x * 0.21 + 3.3, z * 0.21 + 8.8) - 0.5) * 1.8;
  h -= sstep(19, 34, d) * 5.5;
  return h;
}
```

n∈[0,1] mostly 0.3-0.7; peak: 11*(0.5+0.85*0.7)=11*1.095=12 +0.9 → ~13 ✓ <15. Min peak area: 11*0.755=8.3 ✓ >5.

Shoreline: 11 f (0.5+0.85n) ≈ 5.5 sstep(19,34,d). At d=19: RHS 0; LHS at n=0.5: 11*0.0095*0.925=0.097>0 → shore slightly past 19. At d=20: f=0 → h=-0? sstep(19,34,20)=sstep t=1/15=0.0667→ ss=0.0129*? t²(3-2t)=0.00444*2.867=0.0127 → -0.07. So shore ≈ 19.2-19.8 with noise. Foam band uses 19.5 center — matches (smoothstep(23.5,19.5,d)*smoothstep(14,18,d)) — foam inside waterline; slight overlap on beach? Water plane covers island where island h<0... water surface is at wave height ±0.9; where island h is 0..0.9 within band, water might poke above beach — that's the surf zone, looks natural with foam ✓.

Shallow color: shore = smoothstep(30,16,d) ✓.

Palm y: islandHeight at spots ~5-12 ✓.

Also want a few rocks on the beach? Skip (scope).

Water segment check: PlaneGeometry(400,400,256,256) — "≤ 256 x 256 segments" ✓.

Vertex shader wave loop unrolled via string — build:

```ts
function waveChunk(): string {
  return WAVES.map((w) => `{
    float th = ${w.k.toFixed(6)} * (${w.dx.toFixed(6)} * p.x + ${w.dz.toFixed(6)} * p.y) - ${w.omega.toFixed(6)} * uTime;
    float cs = cos(th);
    float sn = sin(th);
    disp.x += ${(w.q * w.amp * w.dx).toFixed(6)} * cs;
    disp.z += ${(w.q * w.amp * w.dz).toFixed(6)} * cs;
    disp.y += ${w.amp.toFixed(6)} * sn;
    nrm.x -= ${(w.dx * w.k * w.amp).toFixed(6)} * cs;
    nrm.z -= ${(w.dz * w.k * w.amp).toFixed(6)} * cs;
    nrm.y -= ${(w.q * w.k * w.amp).toFixed(6)} * sn;
  }`).join('\n');
}
```

Note: p is vec2 = position.xz; inside chunk using p.x, p.y ✓.

heightAt:

```ts
function heightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVES) {
    y += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t);
  }
  return y;
}
```

Wave creation:

```ts
function makeWave(dx: number, dz: number, amp: number, len: number, q: number): Wave {
  const l = Math.hypot(dx, dz);
  const k = (Math.PI * 2) / len;
  return { dx: dx / l, dz: dz / l, amp, k, omega: Math.sqrt(9.81 * k), q };
}
const WAVES: Wave[] = [
  makeWave(1.0, 0.35, 0.45, 34, 0.55),
  makeWave(-0.7, 1.0, 0.26, 21, 0.6),
  makeWave(0.25, -1.0, 0.15, 12.5, 0.65),
  makeWave(-1.0, -0.45, 0.07, 7.0, 0.7),
];
```

Crest-trough: max ~2*0.93=1.86 ✓.

Speeds: wave 1: k=0.1848, ω=1.346, c=ω/k=7.3 u/s — a bit fast but OK; visually fine.

Now assemble shader strings.

Water material:

```ts
const waterUniforms: { [k: string]: THREE.IUniform } = {
  uTime: { value: 0 },
  uSunDir: { value: sunDir.clone() },
  uSunColor: { value: new THREE.Color(0xffd9a8) },
  uDeepColor: { value: new THREE.Color(0x084657) },
  uShallowColor: { value: new THREE.Color(0x1fb3a6) },
  uHorizonColor: { value: new THREE.Color(0xd8e8f4) },
  uZenithColor: { value: new THREE.Color(0x2e66b4) },
  uFogColor: { value: new THREE.Color(0xc7dcec) },
  uFogNear: { value: 60 },
  uFogFar: { value: 330 },
};
```

Type: `{ [key: string]: THREE.IUniform }` fine.

Now the island color details:

```ts
const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 });
islandMat.envMapIntensity = 0.35;
```

Per-vertex color computation:

```ts
const cSand = new THREE.Color(0xeadfb0);
const cWet = new THREE.Color(0xc9b183);
const cGrassA = new THREE.Color(0x2f7d33);
const cGrassB = new THREE.Color(0x7fa63f);
const cRock = new THREE.Color(0x8b8177);
const tmpC = new THREE.Color();
const tmpG = new THREE.Color();
...
if (h < 0) {
  tmpC.copy(cWet).lerp(cSand, sstep(-3, -0.2, h)); // deeper → wet darker? invert
```
Hmm underwater: darker sand with depth: mix from cWet (h=0) to darker brown-ish? Let me do: tmpC.copy(cWet); underwater fine.

Simplify:

```ts
const nv = fbm(x * 0.33 + 5.1, z * 0.33 + 9.4);
const beachT = sstep(0.5 + nv * 0.9, 2.2 + nv * 0.9, h); // sand→grass over h
tmpG.copy(cGrassA).lerp(cGrassB, nv);
if (h < 0.05) tmpC.copy(cWet).lerp(cSand, sstep(-1.5, 0.05, h) * 0.4);
else tmpC.copy(cSand).lerp(tmpG, beachT);
const rockT = sstep(0.5, 1.0, slope) * sstep(0.4, 2.0, h);
tmpC.lerp(cRock, rockT * 0.8);
// slight variation
const v = 0.92 + 0.16 * hash2(x * 3.7, z * 3.7);? multiply
```

Slope magnitude: near beach gradient ~0.2; inland hills gradient could be 0.5-0.9. rockT where slope>0.5 and h>0.4 ✓.

hash2 with large coords fine.

Set colors: colors[i*3] = tmpC.r etc.

computeVertexNormals after displacement ✓.

Now light and shadow settings:

```ts
const sunDir = new THREE.Vector3(-0.42, 0.46, -0.78).normalize();
const sun = new THREE.DirectionalLight(0xffdfb0, 3.0);
sun.position.copy(sunDir).multiplyScalar(150);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50; right 50; top 50; bottom -50;
sun.shadow.camera.near = 40; far = 300;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.6;
scene.add(sun);
scene.add(sun.target); // target at origin default
(window as any).__sun = sun;
```

Hemi:

```ts
const hemi = new THREE.HemisphereLight(0xbdd7ea, 0x3d5a45, 0.5);
scene.add(hemi);
```

Sky:

```ts
const sky = new Sky();
sky.scale.setScalar(10000);
const skyU = sky.material.uniforms;
skyU['turbidity'].value = 6;
skyU['rayleigh'].value = 2.4;
skyU['mieCoefficient'].value = 0.006;
skyU['mieDirectionalG'].value = 0.85;
(skyU['sunPosition'].value as THREE.Vector3).copy(sunDir).multiplyScalar(1000);
```

Wait: Sky's sunPosition — does the shader normalize? Sky fragment uses vSunDirection = normalize(sunPosition) computed in vertex? If sunPosition length 1000 and normalized → direction ✓. But also 'up' uniform (0,1,0) default? Fine.

Env:

```ts
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
envScene.add(sky);
const envRT = pmrem.fromScene(envScene);
scene.environment = envRT.texture;
scene.add(sky);
pmrem.dispose();
```

Hmm fromScene signature: fromScene(scene, sigma=0, near=0.1, far=100). Sky's box at scale 10000 is way outside far=100, but vertex forces z=w so it still rasterizes ✓ (the official example relies on this? The official ocean example... let me recall exactly:

From webgl_shaders_ocean.html (r160):

```
sky = new Sky();
sky.scale.setScalar( 10000 );
scene.add( sky );
...
const skyScene = new THREE.Scene(); // hmm?
```

Actually I recall:

```
function updateSun() {
  ...
  sky.material.uniforms[ 'sunPosition' ].value.copy( sun );
  water.material.uniforms[ 'sunDirection' ].value.copy( sun ).normalize();
  if ( renderTarget !== undefined ) renderTarget.dispose();
  renderTarget = pmremGenerator.fromScene( skyScene );
  scene.environment = renderTarget.texture;
}
```

Where `const skyScene = new THREE.Scene(); skyScene.add( sky );`? Not 100% sure but the PMREM fromScene with Sky is a known pattern (also in webgl_shaders_sky? no). It works because of z=w forcing. Proceed.

Alternatively, skip env map to reduce risk; but env adds much to PBR look. Keep; even if sky somehow doesn't render to PMREM (black env), the hemi+directional still light the scene — acceptable fallback. Actually a black environment slightly darkens PBR ambient — minor.

Hmm, one risk: PMREMGenerator.fromScene with scene having no background → cubeRenderTarget cleared to transparent black; sky mesh renders if within clip. With z=w forcing, NDC z=1 exactly → within [-1,1] ✓. x,y: box vertices projected — with BackSide and camera at origin inside the box, all fine regardless of scale ✓.

Camera far for PMREM internal camera: fromScene uses near=0.1, far=100 — box at scale 10000: vertices at ±5000 → x/w could be huge? w = -z_view... For vertices behind? All 6 faces of box visible from inside; projection of a point (5000, 5000, -5000) with far plane: clip requires |x|≤w etc? x_clip = P·v; w_clip = -z_view = 5000; x_clip for x=5000: P00*5000 = (5000*f/aspect) which is ≫ w → clipped! Hmm — but with z forced to w after projection, x,y clipping still applies: vertices outside the lateral frustum get clipped per-triangle... Box corners project outside NDC xy? For a point on the +x face center (5000, 0, 0): view direction +x... camera looking various directions in the 6-face PMREM capture. Point (5000,0,0), camera at origin facing -z? PMREM camera faces 6 directions. For the face camera looking -z: point (5000,0,0) is at view (5000, 0, 0) → z_view=0 → w=0 → degenerate; triangles spanning... The sky box is huge relative to near/far but the projection only clips where z_view < -near? Actually vertices with w≤0 get clipped weirdly.

Hmm but the official examples do exactly this (I'm fairly sure webgl_shaders_ocean generates env from a scene containing the sky). Let me think again about whether Sky's vertex forces z=w: I recall from Sky.js:

```
gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
gl_Position.z = gl_Position.w; // set z to camera.far
```

Yes, that line exists in Sky.js. And the sky example with pmrem... In webgl_shaders_ocean they do `scene.add( sky )` and then `renderTarget = pmremGenerator.fromScene( scene )`? Maybe fromScene(scene) with the whole scene — but water etc might interfere. Hmm.

Alternative safer approach: build my own small env: use a gradient sphere? Or simply skip PMREM and rely on lights + a small AmbientLight. Honestly, the analytical water reflection handles the "hero" reflective element. PBR materials without env look OK with hemi+dir.

But env really helps boat/sail/island richness. Compromise: generate env from a simple gradient scene: a large sphere (BackSide) with a ShaderMaterial gradient matching sky colors + a bright sun spot? That definitely renders within near/far (sphere radius 50 < far 100, camera at origin ✓). Let me do that — deterministic and safe:

```ts
function makeSkyEnv(): THREE.Texture {
  const envScene = new THREE.Scene();
  const geo = new THREE.SphereGeometry(60, 32, 16);
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uSunDir: { value: sunDir.clone() },
      uHorizon: { value: new THREE.Color(0xd8e8f4) },
      uZenith: { value: new THREE.Color(0x2e66b4) },
      uGround: { value: new THREE.Color(0x5e7d86)? sea-ish 0x39525c },
      uSunColor: { value: new THREE.Color(0xffd9a8) },
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `... gradient + sun glow ...`,
  });
  const m = new THREE.Mesh(geo, mat);
  envScene.add(m);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const rt = pmrem.fromScene(envScene, 0.04);
  pmrem.dispose();
  geo.dispose(); mat.dispose();
  return rt.texture;
}
scene.environment = makeSkyEnv();
```

But wait — PMREM fromScene renders with the cube camera near 0.1 far 100: sphere radius 60 fully inside ✓.

Hmm, but then I could also use the real Sky addon for background... yes keep Sky addon for visible sky (requirement: "gradient sky dome or Sky addon"). Use Sky addon for background; my gradient sphere only for PMREM env. Slight mismatch acceptable, or match colors.

Actually — could test if Sky works with PMREM... can't test; go with gradient env (safe). But requirement mentions "sky: gradient sky dome or Sky addon with visible sun position" — I use Sky addon ✓ visible sun ✓.

Alternatively even simpler: use Sky addon mesh itself for the env via a second Sky instance in envScene:

```ts
const envSky = new Sky();
envSky.scale.setScalar(50); // small, within far=100? box ±25 ✓ vertices within frustum? corner (25,25,25): for camera facing -z... w = 25, x_clip = 25*P00... P00 = 1/(aspect*tan(fov/2))... fov 90? PMREM uses fov 90? If P00 ~1, x_clip ≈ 25 ≈ w → borderline clip.
```
Risky. Go with gradient sphere env.

Env fragment:

```
uniform vec3 uSunDir; uniform vec3 uHorizon; uniform vec3 uZenith; uniform vec3 uGround; uniform vec3 uSunColor;
varying vec3 vDir;
void main() {
  float y = vDir.y;
  vec3 c = y > 0.0 ? mix(uHorizon, uZenith, pow(y, 0.55)) : mix(uHorizon, uGround, pow(-y, 0.6));
  float sd = clamp(dot(vDir, uSunDir), 0.0, 1.0);
  c += uSunColor * (pow(sd, 350.0) * 4.0 + pow(sd, 16.0) * 0.35);
  gl_FragColor = vec4(c, 1.0);
}
```

Note: ShaderMaterial output for PMREM: PMREM renders to a half-float RT; tone mapping? ShaderMaterial not tonemapped unless include; raw linear values fine. Colors from THREE.Color are linear ✓.

PMREM's fromScene uses its own render with `renderer.toneMapping`? It temporarily sets renderer state; the material's tonemapping... ShaderMaterial defaults toneMapped=true → could apply ACES to env? For env generation, three sets `renderer.toneMapping = NoToneMapping`? PMREMGenerator._renderObjectToCubeTarget? It uses `_renderer.toneMapping = NoToneMapping`? I believe PMREMGenerator saves/clears toneMapping and outputColorSpace during generation (sets renderer.toneMapping = NoToneMapping? In recent versions, yes: this._renderer.toneMapping = NoToneMapping? Hmm, not sure; but the chunks are compiled per material — our ShaderMaterial without tonemapping include won't be tonemapped anyway ✓.)

OK.

Now, boat: ensure it stays within 25 units: pos = (12±1.3, 14±1.3) → max |pos| = sqrt(13.3² + 15.3²) = sqrt(176.9+234.1)= sqrt(411)=20.3 ✓.

Water uniform update: waterUniforms.uTime.value = waveTime.

__ocean.time() returns waveTime ✓.

Initial boat position set before first frame: updateBoat called in loop before render ✓.

Also set boat initial position/rotation to avoid first-frame at origin flash — the loop updates before render ✓.

Now let me write the sail geometry transform:

```ts
function makeSailGeometry(): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(1.5, 2.05, 12, 12);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const u = THREE.MathUtils.clamp((x + 0.75) / 1.5, 0, 1);
    const v = THREE.MathUtils.clamp((y + 1.025) / 2.05, 0, 1);
    const chord = 1.5 * (1 - 0.6 * v); // narrow at top
    const nx = u * chord;
    const nz = 0.42 * Math.sin(Math.PI * Math.min(u, 1)) * (1 - 0.35 * v);
    pos.setXYZ(i, nx, y, nz);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}
```

Sail mesh position: mast at x=0.55; sail luff at x=0.55: mesh.position.set(0.55, 0.58 + 1.025, 0.02)? Boom y 0.6; sail bottom v=0 at y=-1.025 local → mesh y = 0.6+1.025=1.625. Top at 1.625+1.025=2.65; mast top 3.5 — add a top? Sail covers 0.6..2.65, mast to 3.5, fine (or add a small triangle jib? Skip).

Billow direction +z; wind from side. OK.

Mast: position (0.55, 0.5+1.5=2.0? deck top 0.55; mast center y = 0.55+1.5=2.05, height 3.0 → top 3.55.

Boom: cylinder length 1.5 along x: rotation.z = π/2, position (0.55+0.75, 0.58, 0.02).

Cabin: (-0.5, 0.72, 0) size (0.9, 0.45, 0.62). Plus a small chimney? Skip.

Hull color: white; add red bottom stripe: second capsule slightly smaller? Skip — instead hull material two-tone via geometry groups? Keep single.

Maybe give hull a warmer cream 0xf2ead8 and deck wood 0x96683c, cabin white 0xf5f2ea, sail 0xf6f1e2.

Flag: small triangle at mast top: cone? Skip.

Boat meshes castShadow ✓; receiveShadow on deck too.

Now finalize exposure/light intensity for ACES: dir 3.0, hemi 0.55, env ~1.0 intensity contribution, exposure 0.6? Sky is very bright (HDR values ~ tens). Sky background with exposure 0.6 and ACES → nice. Water analytical sky color is LDR-ish (values ~0.1-1 + sun terms) — reflections will look dimmer relative to real sky. Boost water sky reflection color: multiply skyRefl by ~1.3? Tune: horizon color 0xd8e8f4 (linear ~0.7) — after ACES at exposure 0.6 → ~0.45 → mid blue. Real sky at horizon similar. OK.

Set renderer.toneMappingExposure = 0.65.

Fog color 0xc7dcec — in scene fog, standard materials use it in linear; water manual uses same Color ✓.

Sky horizon vs fog: Sky shader horizon color depends on parameters; approximate match is fine.

One more: ocean plane 400x400 but fog far 330 — corners at ~337 distance from camera → fully fogged before edge ✓. Below-horizon sky visible beyond ocean edge? Ocean edge at 200 from origin; beyond that, sky dome lower hemisphere (Sky shader renders darker below horizon? The Sky shader (Preedy sky) also computes atmosphere below horizon — appears as hazy bright). With fog blending water into fogColor at distance and sky horizon similar hue → seam mostly hidden. Also can extend fog far to 380 and make ocean 420? Requirement is at least 400 — make it 440x440? "at least 400 x 400" — use 440? Segments 256 → cell 1.7 units — waves λ 7 minimum OK (4 cells per wave, slightly coarse but fine). Keep 400 with fog far 340, camera far 2500. Ocean half-diagonal 283 < 340 → edges fully fogged? Distance from camera (35,35) to far corner (-200,-200): 335 → fogF≈1 ✓; to nearest edge point (200, 35): 165 → fogF = smoothstep(60,340,165)= t=0.375→ ss=0.32 — edge at 32% fog on the right side... beyond that (x>200) is sky. Hmm: at x=200 (right edge), distance 165, fog only 32% — visible seam where water ends against sky below horizon.

Fix: make ocean larger: 800x800? "At least 400x400" — 800 allowed! But vertex density drops (256 segments over 800 → 3.1 unit cells; λ=7 wave undersampled → aliasing/sparkle). Compromise: 600x600 (cells 2.34) with fog far 300, near 50: distance to far corner from camera: (300+35)*√2≈460 → fully fogged; nearest edge (300,35): 265 → fogF = smoothstep(50,300,265)= t=0.86 → 0.95 ✓ mostly hidden. λ=7 with 2.34 cells → 3 cells/wave — marginal; smallest wave amp 0.07 negligible aliasing. OK: ocean 600x600, 256 segments, fog 50→300.

Actually also consider wave sampling at distance: fine.

Fog: near 50 might fog the island (distance from camera to island center 50; near side of island ~25)? Island at origin, camera distance 50.6 → fogF at island ≈ smoothstep(50,300,50)=0 → no fog ✓ boat at (12,14): distance from camera ≈ sqrt(23²+1²+21²)=31 → none ✓.

Set uFogNear 50, uFogFar 300; scene.fog = new THREE.Fog(color, 50, 300).

Hmm wait, camera.far 2500 fine.

Sky scale 10000 with camera far 2500: z forced to w ✓ renders.

Also renderer.setClearColor irrelevant (sky covers).

Double-check `#include <colorspace_fragment>` availability: exists since r154 (renamed from encodings_fragment). If the environment's three version is older... The addons path 'three/addons/' implies three >= r148 with import maps; colorspace_fragment r154+. Most likely recent (r160+). Accept.

Also `renderer.outputColorSpace` default SRGB ✓ set explicitly with guard? Just set `renderer.outputColorSpace = THREE.SRGBColorSpace;` — property exists r152+. Fine.

`renderer.useLegacyLights` — don't touch (deprecated).

Intensity: with physically-correct lights (default since r155: useLegacyLights=false), DirectionalLight intensity 3 OK; Hemisphere 0.55 maybe dim — bump to 0.8? Hemi intensity semantics similar. Set hemi 0.7.

Also add a subtle AmbientLight? Hemi is enough.

Water sun spec: uSunColor * spec where spec max ~2.4 → HDR sparkle tonemapped nicely ✓.

Now palm trunk material shared; leaf material shared; coconut material shared.

Palm group added to scene (or island group?). Expose __island as island mesh; palms separate group — requirement says expose island as Mesh or Group; expose the island mesh itself. Palms as separate group is fine. Maybe put palms as children of island mesh? Island mesh at origin, geometry in world coords — adding palm group to scene is fine.

Also island should receive shadows from palms ✓ (receiveShadow true).

Water: no shadows needed.

Now leaf geometry normal computation after displacement ✓ DoubleSide lighting fine.

instanceColor: after setColorAt loop: `leaves.instanceColor!.needsUpdate = true;` — instanceColor typed InstancedBufferAttribute | null ✓.

Colors: base hsl variation: `tmpColor.setHSL(0.32 + (r-0.5)*0.04, 0.55, 0.32 + (r2-0.5)*0.1)`. setHSL in r152+ takes colorSpace param default SRGB? setHSL(h,s,l, colorSpace=SRGB) converts ✓ fine.

Now finalize boat update with temp vectors allocated once.

Also boat drift "may drift slowly" ✓.

Check: boat within 25 of origin ✓, floating at about (12,0,14) ✓ (y = wave + 0.14 ≈ 0±1).

Potential issue: heightAt used by boat ignores Gerstner horizontal displacement — spec says that's fine.

Now write the final code. Also don't forget: "create the WebGLRenderer yourself and append the canvas to document.body" ✓.

Strict null: `leaves.instanceColor` may be null → use optional.

Let me write it all out:

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

/* ---------------- deterministic noise ---------------- */
function hash2(x: number, y: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}
function valueNoise(x: number, y: number): number {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx);
  const uy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy);
  const b = hash2(ix + 1, iy);
  const c = hash2(ix, iy + 1);
  const d = hash2(ix + 1, iy + 1);
  return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
}
function fbm(x: number, y: number): number {
  let v = 0;
  let amp = 0.5;
  let f = 1;
  for (let i = 0; i < 4; i++) {
    v += amp * valueNoise(x * f, y * f);
    f *= 2.03;
    amp *= 0.5;
  }
  return v;
}
function sstep(a: number, b: number, x: number): number {
  const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

/* ---------------- waves ---------------- */
interface Wave { dx: number; dz: number; amp: number; k: number; omega: number; q: number; }
function makeWave(dx: number, dz: number, amp: number, len: number, q: number): Wave {
  const l = Math.hypot(dx, dz);
  const k = (Math.PI * 2) / len;
  return { dx: dx / l, dz: dz / l, amp, k, omega: Math.sqrt(9.81 * k), q };
}
const WAVES: Wave[] = [
  makeWave(1.0, 0.35, 0.45, 34.0, 0.55),
  makeWave(-0.7, 1.0, 0.26, 21.0, 0.6),
  makeWave(0.25, -1.0, 0.15, 12.5, 0.65),
  makeWave(-1.0, -0.45, 0.07, 7.0, 0.7),
];
function heightAt(x: number, z: number, t: number): number {
  let y = 0;
  for (const w of WAVES) y += w.amp * Math.sin(w.k * (w.dx * x + w.dz * z) - w.omega * t);
  return y;
}
```

Renderer/scene/camera, fog, sun dir constants...

Then ocean shader strings with waveChunk.

Island, palms, boat, loop, globals.

Also double check leaf instance matrix init before first render: call updateLeaves(0) once after creation ✓ (or in loop before render — loop does it ✓; but __leaves exposed before first update — fine).

One concern: `renderer.setAnimationLoop` callback receives time param; use clock.

Also handle `document.body` style margin? Page has no other HTML; canvas appended; default body margin 8px causes scrollbars — set renderer.domElement.style.display='block' and maybe body margin? "Page has no other HTML" — can set document.body.style.margin='0'; overflow hidden. That's styling not HTML — acceptable and helps. Also set canvas position fixed? Just margin 0 + display block + size = innerWidth/Height → fine.

Now write the fragment/vertex shaders fully, carefully with GLSL syntax.

Water vertex:

```
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  vec3 disp = vec3(0.0);
  vec3 nrm = vec3(0.0, 1.0, 0.0);
  ${waveChunk}
  pos += disp;
  vCrest = disp.y;
  vNormalW = normalize(nrm);
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

Fragment as sketched. `cameraPosition` is a built-in uniform available in ShaderMaterial ✓.

Verify foam shore band numbers against shoreline ~19.3: band = smoothstep(23.5, 19.5, d) * smoothstep(14.0, 18.0, d): at d=19: 0.94*0.93≈0.87; at d=16: 1*0.67; at d=13: 0; at d=22: 0.55*1. OK ring 13-23 centered ~18 ✓.

Shallow color smoothstep(30,16,d) ✓.

Now island: also make sure the island doesn't z-fight with water at the shoreline — water is displaced up to +0.9; island slope near shore gentle; intersection line wanders with waves — natural surf. Foam helps. OK.

Palm spots: ensure not on steep rock: all at d 6-10 where slope moderate ✓.

Also palm trunk base sunk: base y = islandHeight(x,z) - 0.25.

Leaf crown attach at trunk top p3.

Now boat temp vectors:

```ts
const _xF = new THREE.Vector3();
const _xR = new THREE.Vector3();
const _yV = new THREE.Vector3();
const _zV = new THREE.Vector3();
const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
```

updateBoat as derived.

Boat geometry group; add to scene; expose.

Globals: __scene, __camera, __renderer, __ocean, __boat, __island, __leaves, __sun.

__ready after first frame.

Resize listener.

Also `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;`

Tone mapping: `renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.65; renderer.outputColorSpace = THREE.SRGBColorSpace;`

Sky: also `sky.material.uniforms['up']`? Leave.

Recheck Sky uniform access typing: sky.material is Material type → need cast: `(sky.material as THREE.ShaderMaterial).uniforms`. Sky class extends Mesh with material typed as ShaderMaterial? In addon types, Sky is class extends Mesh<any>? The addon .d.ts: `export class Sky extends Mesh<BufferGeometry, ShaderMaterial>`? I think SkyMaterial typing exists: `class Sky extends Mesh<BufferGeometry, ShaderMaterial>`? Not certain. Safe: `const skyMat = sky.material as THREE.ShaderMaterial;` then uniforms. But if Sky's material is already typed ShaderMaterial, the cast is fine anyway. Use cast.

Actually in three's addon types (r150+), Sky is declared as `class Sky extends Mesh` with material: any? Either way the cast works.

PMREM env sphere: create after renderer.

Water: also `water.frustumCulled = false`? Bounding sphere radius ~283+; camera inside → intersects → fine, keep.

Island: castShadow true may cause peter-panning on gentle slopes with normalBias 0.6; use normalBias 0.3, bias -0.0003.

Leaves shadow: DoubleSide shadows can acne; shadowSide? Keep default.

Also palms on island cast long shadows at 27° sun ✓ nice.

Let me also add subtle vertex displacement noise to water? No.

Performance: fragment fbm 3 octaves + sin — fine.

Let me write the code now, complete and careful.

Additional detail — boat sail: also add a small jib sail? Adds charm; one more mesh with similar geometry smaller forward. Maybe skip to keep code tight. Actually a jib makes it look more "boat-like". Add: same sail geometry scaled 0.6, positioned forward from mast at x 0.55 pointing -x? Jib typically from bow to mast: luff at forestay near bow... skip — enough.

Wait, one more check on boat orientation basis: xAxis uses hF-hB over 3.4 length — pitch angle ~ atan(dh/3.4) ✓; roll from rightV y component over width 1.6: yV = rightV × xAxis — magnitude fine, normalized ✓.

Slerp factor: `1 - Math.exp(-8 * dt)` smooth.

Also boat bobbing: y uses hC + 0.14; maybe average of 4 samples for stability: y = (hC*2 + hF + hB + hL + hR)/6 + 0.14? Spec says y = heightAt(x,z,time()) + constant offset. Keep exactly hC + 0.14. ✓ Spec compliance.

Coconuts: positions around crown: for k: angle = k*2.1 + palmPhase; offset (cos*0.2, -0.18, sin*0.2).

Leaf data structure:

```ts
interface Leaf {
  pos: THREE.Vector3;
  quat: THREE.Quaternion;
  amp: number;
  freq: number;
  phase: number;
  scale: number;
}
const leafData: Leaf[] = [];
```

Build:

```ts
const palmDefs = [...spots];
palmDefs.forEach(([px, pz], pi) => {
  const r1 = hash2(pi * 12.9 + 1.7, pi * 7.3 + 4.2);
  const r2 = hash2(pi * 5.1 + 9.3, pi * 2.7 + 6.6);
  const r3 = hash2(pi * 8.4 + 3.1, pi * 4.9 + 8.8);
  const gy = islandHeight(px, pz);
  const base = new THREE.Vector3(px, gy - 0.25, pz);
  const outLen = Math.hypot(px, pz);
  const ox = outLen > 0.4 ? px / outLen : 1;
  const oz = outLen > 0.4 ? pz / outLen : 0;
  const h = 3.3 + r1 * 1.6;
  const lean = 0.7 + r2 * 1.3;
  const crown = buildTrunk(base, ox, oz, h, lean);
  crowns.push(crown);
  for (let j = 0; j < LEAVES_PER_PALM; j++) {
    const r4 = hash2(pi * 3.7 + j * 11.3, j * 5.9 + 2.2);
    const az = (j / LEAVES_PER_PALM) * Math.PI * 2 + r1 * 6.28 + (r4 - 0.5) * 0.5;
    const tilt = 1.02 + r4 * 0.5;
    const quat = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, az, 0, 'YXZ'));
    leafData.push({
      pos: crown.clone().add(new THREE.Vector3(0, -0.06, 0)),
      quat,
      amp: 0.045 + r4 * 0.05,
      freq: 0.8 + r4 * 0.9,
      phase: r4 * 6.28 + pi,
      scale: 0.8 + hash2(j * 7.7 + pi, pi * 3.3 + j) * 0.45,
    });
  }
});
```

Tilt 1.02-1.52 rad (58°-87°) ✓.

buildTrunk returns crown Vector3 and adds trunk mesh.

Now assemble everything. Also `const palmGroup = new THREE.Group(); scene.add(palmGroup);`

Trunk material: `new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 1 })`, envMapIntensity 0.4. Maybe add ring darkening via vertex colors? Skip.

Also trunk taper: could modify TubeGeometry vertices to scale radius along length — TubeGeometry vertices are ordered (tubularSegments+1) rings × (radialSegments+1). Taper: for each vertex, compute ring index → t → scale position toward curve point? Would need curve points. Doable: store curve; for i in vertices: ring = floor(i / (radial+1)); t = ring/tubular; center = curve.getPointAt(t); dir = pos - center; scale factor = 1 - 0.45*t; pos = center + dir*factor. This gives nice taper. Implement:

```ts
function taperedTube(curve: THREE.CatmullRomCurve3, radius: number, tubular: number, radial: number): THREE.TubeGeometry {
  const geo = new THREE.TubeGeometry(curve, tubular, radius, radial, false);
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  const center = new THREE.Vector3();
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    const ring = Math.floor(i / (radial + 1));
    const t = ring / tubular;
    curve.getPointAt(t, center);
    v.fromBufferAttribute(pos, i).sub(center);
    const s = 1 - 0.5 * t;
    v.multiplyScalar(s);
    pos.setXYZ(i, center.x + v.x, center.y + v.y, center.z + v.z);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}
```

getPointAt needs arc length — CatmullRomCurve3 supports getPointAt via getUtoTmapping ✓.

OK. Also trunk bottom radius slightly larger: s = (1 - 0.5t) * (1 + 0.3*(1-t)^3)? Minor; keep simple with slight base bulge: s = 1.15 - 0.55*t.

Now finalize water fragment's sun uniform: uSunDir normalized ✓.

Also water should show island shadow? No.

Edge case: `atan(vWorldPos.z, vWorldPos.x)` fine.

GLSL: declare `float ang = atan(vWorldPos.z, vWorldPos.x);` ✓.

Now write out the entire file. Also remember `(window as any).__ocean` etc.

Type notes: `const waterUniforms: Record<string, THREE.IUniform> = {...}` then `waterUniforms['uTime'].value = waveTime` — value typed any ✓.

ShaderMaterial:

```ts
const waterMat = new THREE.ShaderMaterial({
  uniforms: waterUniforms,
  vertexShader: waterVertex,
  fragmentShader: waterFragment,
});
```

fog default false ✓ manual.

Now let me also double-check the tonemapping include with ShaderMaterial: WebGLProgram only adds the tone mapping function and define if `parameters.toneMapping` is set — parameters.toneMapping = material.toneMapped ? renderer.toneMapping : NoToneMapping... Actually in WebGLPrograms.getParameters: `toneMapping: material.toneMapped ? renderer.toneMapping : NoToneMapping`? Hmm historically: `toneMapping: material.toneMapped && renderer.toneMapping !== NoToneMapping ? ... `. Either way with default toneMapped=true and ACES set → TONE_MAPPING defined and toneMapping() available ✓. colorspace_fragment uses linearToOutputTexel defined based on outputColorSpace for all materials ✓.

Good.

One more consideration: water `side: THREE.FrontSide` default; plane rotated -90° → normal +y ✓ visible from above.

Camera y=12 looking down slightly ✓.

Now island color: also tint grass darker with slope? Fine as is.

Let me write the final code. Aim for clarity + completeness.

Also: island geometry 150 segments over 170 units → 1.13 unit cells; shoreline detail OK.

Potential perf: islandHeight called ~5×22801 = 114k times, each with fbm(4 octaves × valueNoise) ≈ 114k*~40 flops... trivial.

Palm spots list (7):
[6.5, 4.5], [-7.5, 5.5], [3.5, -8.0], [-6.0, -6.0], [9.5, -3.0], [-1.5, 9.0], [0.5, -2.5]? Last d=2.55 → near peak h~12 — palm on mountaintop, fine (palms can be anywhere). Maybe replace with [11.0, 1.0] (d=11, f=(1-0.3025)²=0.486 → h≈11*0.486*(0.5+0.85n)≈5.35*(0.5..1.35)→ 2.7-7.2 ✓). Use [11, 1].

Check d=11 island height min: 11*0.486*0.5=2.67 + detail*f ±0.87 → ≥1.8 ✓ above water.

All good. Also confirm boat doesn't collide with island foam ring: boat at ~20 from origin; shore foam ring up to 23 — boat might be in the foam zone; visually fine (boat near shore).

Hmm boat at (12,14): d = 18.4 — inside the shore foam band (14-23)! Boat sits in the surf foam ring. Maybe push boat a bit further out: base (14, 17)? d = 22 — still in band edge. Requirement: floating at about (12, 0, 14), within 25 ✓. Foam band is 13-23 — (12,14) d=18.4 is mid-band. Foam there would look like boat is in the shore surf — actually plausible/nice? But the island shore is at ~19.3, so boat at 18.4 is basically beaching! Boat would be on land?? Island h at (12,14): d=18.44: f=(1-0.849)²=0.0228 → h≈11*0.0228*~1 = 0.25 >0 → boat at (12,14) is on a beach slope where island is above water! Problem.

Need shoreline smaller or boat further out. Options: shrink island: divide d by 17 instead of 20 → shore at ~16.3. Then boat at 18.4 is 2 units offshore — water depth there: island h at d=18.44 with R=17: t=1.08 → f=0 → h = -sstep(19,34,18.44)*5.5 = 0 → water ✓ but very close to shore. Better: R=16 → shore ~15.4; boat 18.4 → 3 units offshore; island across ~31 ✓ (30-50 requirement ✓ barely). Hmm "about 30 to 50 units across" — 31 OK but tight; noise varies ±2.

Alternatively move boat outward: base (14, 18) d=22.8, within 25 ✓, "about (12,0,14)" — 14,18 is "about"? Meh. Keep (12,14) and shrink island to R=16.5, skirt start 16: shore ≈ 15.9. Boat at 18.4: 2.5 units of water offshore. Water depth there: skirt: -sstep(16,31,18.4)*5.5: t=0.16 → ss=0.07 → -0.39. Shallow lagoon — fine, boat in shallow turquoise water near beach, with foam band 13-20... adjust foam band to hug shore 15.9: band center ~16: smoothstep(20,16.5,d)*smoothstep(12,15,d).

Also shallow water color smoothstep(26,14,d).

Recompute palm spots with R=16.5: f(8)= (1-(8/16.5)²)² = (1-0.235)²=0.585 → h≈11*0.585*(0.5+0.85n) = 6.4*(0.5..1.35)= 3.2..8.7 ✓. Spot [11,1]: f=(1-0.444)²=0.309 → h≈3.4*(0.5..1.35)=1.7..4.6 +detail → min ~1 — borderline; replace [11,1] with [9.5,-3] (already there) → use [8.5, 6.5]? d=10.7: f=(1-0.42)²=0.336 → 3.7*(0.5..)=1.85.. ✓ OK use [8.5, 6.5]? [-7.5,5.5] (d=9.3) already there. Final spots: [6.5,4.5], [-7.5,5.5], [3.5,-8], [-6,-6], [9.5,-3], [-1.5,9], [8.5,6.5]? Two close ([6.5,4.5] & [8.5,6.5]) fine (palm grove). Or [0.5,-9.5] (d=9.5). Use that.

Peak: d=0: 11*(0.5+0.85n)+detail → n~0.5 → 10.1 ±0.9 → ~9-11 ✓.

Shoreline ~15.9 → across ~32 ✓.

Foam band: inner smoothstep(20.5, 16.5, d), outer smoothstep(11.5, 15.0, d). At d=16: 0.875*0.93≈0.81 ✓.

Shallow color: smoothstep(26, 13.5, d).

Boat at 18.4: 2.5 offshore, in gentle waves ✓ foam edge nearby ✓ nice composition.

Drift ±1.3 → 17.1..19.7 — never on land (island 0 at >16.3) ✓ keep min drift: (12±1.3, 14±1.3) min d ≈ sqrt(10.7²+12.7²)=16.6 — borderline! At d=16.6 island h: f=(1-(16.6/16.5)²)→ negative → 0 → h = -sstep(16,31,16.6)*5.5 = -0.06 → water ✓ just barely. Wave crest there +0.9 vs island -0.06: water covers ✓. But boat near surf — OK, or reduce drift to 1.0 and shift base slightly outward: base (12.5, 14.5) d=19.2, drift 1.2 → min d ≈ 17.1. "About (12,0,14)" ✓ close enough. Use base (12.5, 14.5), drift amplitude 1.2.

Also update shore foam to avoid heavy foam exactly at boat: fine.

Now finalize numbers:
- Island R = 16.5 in islandHeight: t = d/16.5.
- Skirt: sstep(16, 31, d) * 5.5.
- Foam band as above.

Palm spot heights recheck with R=16.5, spots: [6.5,4.5] d=7.9 f=(1-0.229)²=0.594; [-7.5,5.5] d=9.3 f=(1-0.317)²=0.466; [3.5,-8] d=8.7 f=0.53; [-6,-6] d=8.49 f=0.556; [9.5,-3] d=9.96 f=0.386; [-1.5,9] d=9.12 f=0.487; [0.5,-9.5] d=9.51 f=0.44.
h ≈ 11*f*(0.5+0.85n): f=0.386 → 4.25*(0.5..1.35) = 2.1..5.7 ✓ all ≥ ~1.5 typically. Good.

Also island color sand zone h<~1.5 ring width: gradient near shore ~ dh/dd: at d=15: f=(1-0.826)²=0.0303; df/dd = 2(1-t²)(-2t/R) = 2*0.174*(-2*0.909/16.5)= -0.0384 → dh/dd ≈ 11*0.925*(-0.0384) = -0.39 → beach from h=1.5 to 0 spans ~4 units ✓ nice.

Slope-based rock: slope near shore 0.4; inland hills steeper. rockT = sstep(0.55, 1.1, slope) * sstep(0.5, 2.5, h).

OK — also "grass or rock higher" ✓.

Now write the code. Also don't forget `scene.add(water)`.

Water material `depthWrite: true` default ✓.

Let me write the fragment shader string with proper escaping (template literal; no backticks inside).

Also in the vertex shader, `position` is auto-declared by three for ShaderMaterial ✓ (built-in attributes position, normal, uv are prepended). Don't redeclare.

`modelMatrix`, `viewMatrix`, `projectionMatrix`, `cameraPosition` prepended ✓.

Now boat sail material shadow: DoubleSide shadow may cause artifacts; set material.shadowSide = THREE.FrontSide? Leave default; small object.

Also `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`.

Final check on requirement "boat ... about 4 units long": hull capsule length 2.6 + 2*0.55 = 3.7 scaled? Geometry capsule radius 0.55 length 2.6 → total 3.7 along axis; scale? Didn't scale length. 3.7 ≈ 4 ✓ ("about").

Mast height 3.0 above deck — boat total height fine.

Boat meshes: hull, deck, cabin, mast, boom, sail = 6 ✓.

Now let me write the file.

```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------------------------------------------------------------------------
// deterministic value noise
// ---------------------------------------------------------------------------
... (as above)

// ---------------------------------------------------------------------------
// ocean waves (shared by shader + JS)
// ---------------------------------------------------------------------------
...

// ---------------------------------------------------------------------------
// renderer / scene / camera
// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.65;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xc7dcec, 50, 300);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 2500);
camera.position.set(35, 12, 35);
camera.lookAt(0, 2, 0);

// sun direction
const sunDir = new THREE.Vector3(-0.42, 0.46, -0.78).normalize();
```

Sky + env + lights...

Ocean...

Island...

Palms...

Boat...

Loop + globals.

Note: scene.environment assignment.

Let me write the env sphere gradient function.

Also note: `new THREE.Fog(0xc7dcec, 50, 300)`.

Water fog uniforms should use the same color object? Separate Color instance fine.

Time to write the final answer. Careful with GLSL string assembly and TS types.

One more check — `THREE.InstancedMesh` constructor count etc ✓. `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)` ✓.

Sway Euler reused: `const _swayE = new THREE.Euler(); const _swayQ = new THREE.Quaternion(); const _tmpQ = new THREE.Quaternion(); const _dummy = new THREE.Object3D();`

updateLeaves:

```ts
function updateLeaves(t: number): void {
  const gust = 0.7 + 0.3 * Math.sin(t * 0.43) + 0.15 * Math.sin(t * 1.31 + 1.7);
  for (let i = 0; i < leafData.length; i++) {
    const L = leafData[i];
    _swayE.set(
      L.amp * gust * Math.sin(t * L.freq + L.phase),
      0,
      L.amp * 0.8 * gust * Math.sin(t * L.freq * 0.77 + L.phase * 1.9 + 1.0)
    );
    _swayQ.setFromEuler(_swayE);
    _tmpQ.multiplyQuaternions(_swayQ, L.quat);
    _dummy.position.copy(L.pos);
    _dummy.quaternion.copy(_tmpQ);
    _dummy.scale.setScalar(L.scale);
    _dummy.updateMatrix();
    leaves.setMatrixAt(i, _dummy.matrix);
  }
  leaves.instanceMatrix.needsUpdate = true;
}
```

Boat:

```ts
function updateBoat(t: number, dt: number): void {
  const px = 12.5 + Math.sin(t * 0.047) * 1.2;
  const pz = 14.5 + Math.cos(t * 0.039) * 1.2;
  const heading = 2.3 + Math.sin(t * 0.028) * 0.3;
  const fx = Math.cos(heading);
  const fz = -Math.sin(heading);
  const sx = Math.sin(heading);
  const sz = Math.cos(heading);
  const hC = heightAt(px, pz, t);
  const hF = heightAt(px + fx * 1.7, pz + fz * 1.7, t);
  const hB = heightAt(px - fx * 1.7, pz - fz * 1.7, t);
  const hR = heightAt(px + sx * 0.8, pz + sz * 0.8, t);
  const hL = heightAt(px - sx * 0.8, pz - sz * 0.8, t);
  boat.position.set(px, hC + 0.14, pz);
  _xF.set(fx * 3.4, hF - hB, fz * 3.4).normalize();
  _xR.set(sx * 1.6, hR - hL, sz * 1.6);
  _yV.crossVectors(_xR, _xF).normalize();
  _zV.crossVectors(_xF, _yV).normalize();
  _m.makeBasis(_xF, _yV, _zV);
  _q.setFromRotationMatrix(_m);
  boat.quaternion.slerp(_q, 1 - Math.exp(-8 * dt));
}
```

Check min distance: base (12.5,14.5) d=19.16 ± drift 1.2·√2 max ~1.7 → min ~17.5 ✓ water.

Heading 2.3 rad: forward = (cos 2.3, -sin 2.3) = (-0.666, -0.746) → pointing toward -x,-z — toward island! Boat would face island; drifting anyway (position parameterized, heading independent) — facing island is fine visually (beachcomber). Maybe tangential: heading = atan2? Tangent direction at (12.5,14.5): perpendicular to radial (0.652,0.757): tangent = (-0.757, 0.652) or (0.757,-0.652). Forward=(cos h, -sin h) = (0.757, -0.652)?? -sin h = -0.652 → sin h = 0.652, cos h = 0.757 → h = 0.71 rad. Use heading = 0.71 + sin(t*0.028)*0.3 → boat sailing along shore ✓ nice.

Globals and loop:

```ts
let waveTime = 0;
const clock = new THREE.Clock();
let ready = false;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.05);
  waveTime += dt;
  waterUniforms['uTime'].value = waveTime;
  updateBoat(waveTime, dt);
  updateLeaves(waveTime);
  renderer.render(scene, camera);
  if (!ready) {
    ready = true;
    (window as any).__ready = true;
  }
});
```

Resize:

```ts
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

Expose everything.

Now island construction code:

```ts
function islandHeight(x: number, z: number): number {
  const d = Math.hypot(x, z);
  const t = d / 16.5;
  let f = Math.max(0, 1 - t * t);
  f *= f;
  const skirt = sstep(16, 31, d) * 5.5;
  if (f <= 0.0001) return -skirt;
  const n = fbm(x * 0.06 + 13.1, z * 0.06 + 7.7);
  let h = 11 * f * (0.5 + 0.85 * n);
  h += f * (fbm(x * 0.22 + 3.3, z * 0.22 + 8.8) - 0.5) * 1.8;
  return h - skirt;
}
```

Geometry:

```ts
const islandGeo = new THREE.PlaneGeometry(170, 170, 150, 150);
islandGeo.rotateX(-Math.PI / 2);
{
  const pos = islandGeo.getAttribute('position') as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const cSand = new THREE.Color(0xecdcae);
  const cWet = new THREE.Color(0xc4ab7d);
  const cGrassA = new THREE.Color(0x2e7d33);
  const cGrassB = new THREE.Color(0x86a83e);
  const cRock = new THREE.Color(0x8b8177);
  const grass = new THREE.Color();
  const col = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    const h = islandHeight(x, z);
    pos.setY(i, h);
    const e = 0.7;
    const gx = (islandHeight(x + e, z) - islandHeight(x - e, z)) / (2 * e);
    const gz = (islandHeight(x, z + e) - islandHeight(x, z - e)) / (2 * e);
    const slope = Math.hypot(gx, gz);
    const nv = fbm(x * 0.33 + 5.1, z * 0.33 + 9.4);
    grass.copy(cGrassA).lerp(cGrassB, nv);
    if (h < 0.02) {
      col.copy(cWet).lerp(cSand, sstep(-2.5, 0.02, h) * 0.5);
    } else {
      col.copy(cSand).lerp(grass, sstep(0.45 + nv * 0.8, 2.1 + nv * 0.8, h));
    }
    col.lerp(cRock, sstep(0.55, 1.15, slope) * sstep(0.4, 2.2, h) * 0.85);
    const v = 0.9 + 0.2 * hash2(x * 3.1 + 7.7, z * 3.1 + 1.3);
    colors[i * 3] = col.r * v;
    colors[i * 3 + 1] = col.g * v;
    colors[i * 3 + 2] = col.b * v;
  }
  pos.needsUpdate = true;
  islandGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  islandGeo.computeVertexNormals();
}
const islandMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0 });
islandMat.envMapIntensity = 0.35;
const island = new THREE.Mesh(islandGeo, islandMat);
island.castShadow = true;
island.receiveShadow = true;
scene.add(island);
```

Note: PlaneGeometry 170 wide: edges at ±85; skirt at d≥31 is constant -5.5 → flat seabed at -5.5 ✓.

Water covers everything ✓.

Palms:

```ts
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 1.0 });
trunkMat.envMapIntensity = 0.4;
const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, metalness: 0, side: THREE.DoubleSide });
leafMat.envMapIntensity = 0.45;
```

Leaf color via instance colors (setHSL greens). Base material color white so instance colors show through.

```ts
const palmGroup = new THREE.Group();
scene.add(palmGroup);
const leafGeo = makeLeafGeometry();
const LEAVES_PER_PALM = 7;
const palmSpots: Array<[number, number]> = [
  [6.5, 4.5], [-7.5, 5.5], [3.5, -8.0], [-6.0, -6.0], [9.5, -3.0], [-1.5, 9.0], [0.5, -9.5],
];
const leafData: LeafData[] = [];
const crowns: THREE.Vector3[] = [];

function buildPalm(px: number, pz: number, seed: number): void {
  const r1 = hash2(seed * 12.9 + 1.7, seed * 7.3 + 4.2);
  const r2 = hash2(seed * 5.1 + 9.3, seed * 2.7 + 6.6);
  const gy = islandHeight(px, pz);
  const base = new THREE.Vector3(px, gy - 0.3, pz);
  const dl = Math.hypot(px, pz);
  const ox = dl > 0.5 ? px / dl : 1;
  const oz = dl > 0.5 ? pz / dl : 0;
  const h = 3.2 + r1 * 1.7;
  const lean = 0.7 + r2 * 1.4;
  const up = new THREE.Vector3(0, 1, 0);
  const lv = new THREE.Vector3(ox, 0, oz).multiplyScalar(lean);
  const p0 = base.clone();
  const p1 = base.clone().addScaledVector(up, h * 0.38).addScaledVector(lv, 0.16);
  const p2 = base.clone().addScaledVector(up, h * 0.74).addScaledVector(lv, 0.55);
  const p3 = base.clone().addScaledVector(up, h).addScaledVector(lv, 1.0);
  const curve = new THREE.CatmullRomCurve3([p0, p1, p2, p3]);
  const trunk = new THREE.Mesh(taperedTube(curve, 0.17, 12, 7), trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  palmGroup.add(trunk);
  crowns.push(p3.clone());
}
palmSpots.forEach(([px, pz], i) => buildPalm(px, pz, i + 1));
```

Then leaves instanced mesh from crowns:

```ts
const leaves = new THREE.InstancedMesh(leafGeo, leafMat, palmSpots.length * LEAVES_PER_PALM);
leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
leaves.castShadow = true;
const leafColor = new THREE.Color();
let li = 0;
crowns.forEach((crown, pi) => {
  const r1 = hash2(pi * 12.9 + 1.7, pi * 7.3 + 4.2);
  for (let j = 0; j < LEAVES_PER_PALM; j++) {
    const r4 = hash2(pi * 3.7 + j * 11.31, j * 5.97 + 2.24);
    const az = (j / LEAVES_PER_PALM) * Math.PI * 2 + r1 * Math.PI * 2 + (r4 - 0.5) * 0.6;
    const tilt = 1.0 + r4 * 0.55;
    const quat = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, az, 0, 'YXZ'));
    leafData.push({
      pos: crown.clone().add(new THREE.Vector3(0, -0.05, 0)),
      quat,
      amp: 0.05 + r4 * 0.055,
      freq: 0.8 + r4 * 0.9,
      phase: r4 * Math.PI * 2 + pi * 1.3,
      scale: 0.8 + hash2(j * 7.7 + pi * 3.1, pi * 3.3 + j * 1.7) * 0.45,
    });
    leafColor.setHSL(0.3 + (r4 - 0.5) * 0.05, 0.5 + r4 * 0.15, 0.3 + r4 * 0.12);
    leaves.setColorAt(li, leafColor);
    li++;
  }
});
if (leaves.instanceColor) leaves.instanceColor.needsUpdate = true;
scene.add(leaves);
```

setColorAt before adding; fine.

Coconuts:

```ts
const cocoGeo = new THREE.SphereGeometry(0.13, 10, 8);
const cocoMat = new THREE.MeshStandardMaterial({ color: 0x5f4526, roughness: 0.95 });
const cocos = new THREE.InstancedMesh(cocoGeo, cocoMat, crowns.length * 3);
const _dummy2 = new THREE.Object3D();
let ci = 0;
crowns.forEach((crown, pi) => {
  for (let k = 0; k < 3; k++) {
    const a = k * 2.09 + pi;
    _dummy2.position.set(crown.x + Math.cos(a) * 0.2, crown.y - 0.16, crown.z + Math.sin(a) * 0.2);
    _dummy2.updateMatrix();
    cocos.setMatrixAt(ci++, _dummy2.matrix);
  }
});
cocos.castShadow = true;
palmGroup.add(cocos);
```

Boat:

```ts
const boat = new THREE.Group();
const hullMat = new THREE.MeshStandardMaterial({ color: 0xf3ecdc, roughness: 0.5, metalness: 0.05 });
hullMat.envMapIntensity = 0.6;
const woodMat = new THREE.MeshStandardMaterial({ color: 0x9a6a3f, roughness: 0.8 });
woodMat.envMapIntensity = 0.5;
const sailMat = new THREE.MeshStandardMaterial({ color: 0xf6f0e0, roughness: 0.9, side: THREE.DoubleSide });
sailMat.envMapIntensity = 0.5;

const hullGeo = new THREE.CapsuleGeometry(0.55, 2.6, 6, 14);
hullGeo.scale(0.72, 1, 0.62);
const hull = new THREE.Mesh(hullGeo, hullMat);
hull.rotation.z = Math.PI / 2;
hull.position.y = 0.16;

const deck = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.09, 0.7), woodMat);
deck.position.y = 0.47;

const cabin = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.42, 0.6), hullMat);
cabin.position.set(-0.5, 0.72, 0);

const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 3.0, 8), woodMat);
mast.position.set(0.55, 2.0, 0.02);

const boom = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 1.45, 6), woodMat);
boom.rotation.z = Math.PI / 2;
boom.position.set(0.55 + 0.72, 0.6, 0.02);

const sail = new THREE.Mesh(makeSailGeometry(), sailMat);
sail.position.set(0.57, 1.63, 0.02);

boat.add(hull, deck, cabin, mast, boom, sail);
boat.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
boat.position.set(12.5, 0.2, 14.5);
scene.add(boat);
```

Wait hull rotation.z = π/2: geometry y axis → world? Rotation around z by +90°: x→y, y→-x. Geometry axis (length) along y → along -x ✓ axis along x. Geometry x (width scaled 0.72*0.55=0.396) → world y (height) — wait that makes hull height = 2*0.396=0.79?? Earlier I wanted vertical half 0.34: 0.55*0.62=0.341 was for geometry z scaled 0.62 → world z width 0.341 half → width 0.68. And geometry x scaled 0.72 → world y half 0.396 → hull vertical 0.79 total. Hmm I mixed up: I want vertical flatter than wide? Boats: beam (width) > height above water usually, but capsule is rounded; vertical half 0.396, horizontal half 0.341 — nearly equal, fine. Bottom: 0.16-0.396 = -0.236 local; world y = hC+0.14 → bottom at hC-0.096 ✓ submerged ~0.1. Top at 0.16+0.396=0.556 local → world hC+0.70. Deck 0.47+0.045=0.515 top — inside hull top 0.556 → deck hidden inside hull?! Hull top at centerline is 0.556; deck top 0.515 < 0.556 → deck buried. Raise deck to y 0.56: top 0.605 slightly above hull ✓ looks like a center deck strip. Cabin at 0.56+... Cabin center y = 0.605+0.21=0.815? Set cabin y 0.82. Mast base at deck: mast center y = 0.6+1.5=2.1. Boom y 0.64. Sail bottom 0.66 → mesh y = 0.66+1.025=1.685.

Hmm hull rounded top means deck box intersects hull sides — visually fine (wooden center deck).

Alternatively make hull more open-boat-like: skip perfection.

Also hull length: capsule length 2.6 + radius*2 = 3.7 ✓.

Sail geometry width 1.5 chord at bottom; boom 1.45 ✓.

Sail mesh at x 0.57 (mast 0.55) — luff edge along mast ✓ sail extends +x toward bow ✓ (bow at +x: hull symmetric, fine).

Sail billow +z.

Make sail shadow receive too.

OK.

Also `boat.traverse` castShadow — Group has isMesh undefined; guarded with cast ✓ but TS: `(o as THREE.Mesh).isMesh` fine.

Globals:

```ts
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ocean = {
  heightAt: (x: number, z: number, t: number): number => heightAt(x, z, t),
  time: (): number => waveTime,
};
(window as any).__boat = boat;
(window as any).__island = island;
(window as any).__leaves = leaves;
(window as any).__sun = sun;
```

waveTime declared before? `let waveTime = 0;` earlier; closure reads current value ✓ (time(): number => waveTime captures variable ✓).

Order: define waveTime before assigning globals — place globals after loop setup, fine, but `time` closure references waveTime variable regardless of order (TDZ only if called before declaration executed — called later) ✓. Still declare waveTime near the top for cleanliness.

Env sphere function before use.

Also water sun spec uses uSunDir; ensure normalized ✓ sunDir normalized.

Sky sunPosition: multiply by 1000.

I think the code is complete. Let me also double-check taperedTube's getPointAt(t, target) signature: getPointAt(u, optionalTarget) ✓ returns Vector3.

CatmullRomCurve3 getPointAt uses arc length mapping — needs getLengths; fine.

TubeGeometry(curve, tubularSegments=12, radius, radialSegments=7, closed=false) → vertex count (12+1)*(7+1)=104; ring = floor(i/(7+1)) = floor(i/8) → 0..12 ✓ t = ring/12 ✓.

makeSailGeometry as above.

makeLeafGeometry as above.

One more: leafMat color white + instanceColor → final = white * instanceColor ✓.

Also leaves receiveShadow? set receiveShadow = true for leaves (self-shadowing maybe acne; set true, small).

Water uniforms Record type; access waterUniforms.uTime — dot access on Record<string, IUniform> ✓.

GLSL strings: ensure no stray backticks/`${`.

Water fragment: include hash/vnoise/fbm; `for (int i = 0; i < 3; i++)` fine.

Also note: in fragment, using `vCrest` etc ✓.

Potential precision: default precision highp for fragment in ShaderMaterial? Three prepends precision highp ✓.

Now — sky colors vs fog: fog 0xc7dcec; water uFogColor same; water horizon reflection 0xd8e8f4 close ✓.

Also `scene.background`? Sky mesh covers; set background = fog color as fallback: scene.background = new THREE.Color(0xc7dcec)? Sky dome covers everything; but if Sky fails, background color. Set it — harmless (Sky renders on top? Sky is a mesh with depthWrite false, rendered... order: opaque objects sorted; background rendered first ✓). Set background color.

Hmm but scene.environment is set — background separate ✓.

Edge: `renderer.info` irrelevant.

Also double check `THREE.MathUtils.clamp` exists ✓.

Type `Array<[number, number]>` ✓.

Now, one subtle: requirement says ocean grid ≤ 256×256 — PlaneGeometry(600,600,256,256) ✓.

Wave visibility: crest-trough ~1.8 ✓.

I think we're ready to write the final. Also include comments sparingly.

Let me also reconsider the water fragment `shore` shallow mixing and crest brightening; fine.

Write GLSL carefully:

waterVertexShader:

```glsl
uniform float uTime;
varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

void main() {
  vec3 pos = position;
  vec2 p = pos.xz;
  vec3 disp = vec3(0.0);
  vec3 nrm = vec3(0.0, 1.0, 0.0);
  ${waveChunk}
  pos += disp;
  vCrest = disp.y;
  vNormalW = normalize(nrm);
  vec4 wp = modelMatrix * vec4(pos, 1.0);
  vWorldPos = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
```

waveChunk uses p.x, p.y ✓ and uTime ✓.

Fragment:

```glsl
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uDeepColor;
uniform vec3 uShallowColor;
uniform vec3 uHorizonColor;
uniform vec3 uZenithColor;
uniform vec3 uFogColor;
uniform float uFogNear;
uniform float uFogFar;
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vNormalW;
varying float vCrest;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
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
float fbm3(vec2 p) {
  float v = 0.0;
  float a = 0.55;
  for (int i = 0; i < 3; i++) {
    v += a * vnoise(p);
    p = p * 2.17 + 11.3;
    a *= 0.5;
  }
  return v;
}
vec3 skyRefl(vec3 r) {
  vec3 c = mix(uHorizonColor, uZenithColor, pow(clamp(r.y, 0.0, 1.0), 0.55));
  float sd = clamp(dot(r, uSunDir), 0.0, 1.0);
  c += uSunColor * (pow(sd, 700.0) * 1.6 + pow(sd, 18.0) * 0.16);
  return c;
}
void main() {
  vec3 N = normalize(vNormalW);
  vec2 rp = vWorldPos.xz;
  float rx = sin(rp.x * 3.7 + uTime * 1.9) + 0.6 * sin(rp.x * 7.1 - rp.y * 2.3 + uTime * 2.7);
  float rz = cos(rp.y * 3.3 - uTime * 1.6) + 0.6 * sin(rp.y * 6.7 + rp.x * 2.1 - uTime * 2.3);
  N = normalize(N + vec3(rx * 0.03, 0.0, rz * 0.03));

  vec3 toCam = cameraPosition - vWorldPos;
  float dist = length(toCam);
  vec3 V = toCam / dist;

  float fres = pow(1.0 - max(dot(N, V), 0.0), 5.0);
  fres = clamp(0.02 + 0.98 * fres, 0.0, 1.0);

  float dC = length(vWorldPos.xz);
  float shore = smoothstep(26.0, 13.5, dC);
  vec3 waterCol = mix(uDeepColor, uShallowColor, clamp(shore * 0.9 + smoothstep(-0.3, 0.8, vCrest) * 0.2, 0.0, 1.0));

  float sss = pow(max(dot(V, -uSunDir), 0.0), 3.0) * smoothstep(0.05, 0.85, vCrest);
  waterCol += uShallowColor * sss * 0.4;

  vec3 R = reflect(-V, N);
  vec3 col = mix(waterCol, skyRefl(R), fres);

  vec3 H = normalize(V + uSunDir);
  float ndh = max(dot(N, H), 0.0);
  float spec = pow(ndh, 340.0) * 2.4 + pow(ndh, 42.0) * 0.2;

  float foamN = fbm3(rp * 0.38 + vec2(uTime * 0.22, -uTime * 0.16));
  float ang = atan(vWorldPos.z, vWorldPos.x);
  float band = smoothstep(20.5, 16.5, dC) * smoothstep(11.5, 15.0, dC);
  float shoreFoam = band * (0.35 + 0.85 * foamN) * (0.62 + 0.38 * sin(dC * 2.3 - uTime * 1.4 + ang * 5.0 + foamN * 5.0));
  float slopeFoam = smoothstep(0.025, 0.09, 1.0 - vNormalW.y);
  float crestFoam = smoothstep(0.45, 0.88, vCrest) * (0.3 + 0.7 * slopeFoam) * (0.35 + 0.65 * foamN);
  float foam = clamp(shoreFoam * 0.9 + crestFoam, 0.0, 1.0);

  spec *= 1.0 - foam * 0.85;
  col += uSunColor * spec;

  vec3 foamCol = vec3(0.88, 0.93, 0.96) * (0.7 + 0.3 * foamN);
  col = mix(col, foamCol, foam * 0.9);

  float fogF = smoothstep(uFogNear, uFogFar, dist);
  col = mix(col, uFogColor, fogF);

  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
```

Wait `vec2 rp` and using rp.y — rp is vec2(xz) so rp.y = world z ✓ naming confusing but OK.

Note: `smoothstep(20.5, 16.5, dC)` — GLSL smoothstep with edge0 > edge1 is undefined?? GLSL spec: results are undefined if edge0 ≥ edge1! Many implementations handle reversed edges "as expected" via clamp formula, but spec says undefined. Safer: use `1.0 - smoothstep(16.5, 20.5, dC)`. Similarly JS sstep handles reversed via clamp formula ((x-a)/(b-a) negative → clamp 0? For a=26,b=13.5: (x-26)/(-12.5): at x=13.5 → 1; at x=26 → 0 ✓ works in JS with my sstep since division by negative flips — clamp still gives correct reversed result ✓). For GLSL, replace reversed smoothsteps:

- shore = 1.0 - smoothstep(13.5, 26.0, dC)
- band = (1.0 - smoothstep(16.5, 20.5, dC)) * smoothstep(11.5, 15.0, dC)

✓ fix those.

Also JS sstep(0.55, 1.15, slope) fine (a<b).

Env sphere fragment uses pow with clamp ✓.

Now env:

```ts
function createEnvironment(): THREE.Texture {
  const envScene = new THREE.Scene();
  const geo = new THREE.SphereGeometry(60, 32, 16);
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      uSunDir: { value: sunDir.clone() },
      uHorizon: { value: new THREE.Color(0xd8e8f4) },
      uZenith: { value: new THREE.Color(0x2e66b4) },
      uSea: { value: new THREE.Color(0x33525e) },
      uSun: { value: new THREE.Color(0xffd9a8) },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uSunDir;
      uniform vec3 uHorizon;
      uniform vec3 uZenith;
      uniform vec3 uSea;
      uniform vec3 uSun;
      varying vec3 vDir;
      void main() {
        vec3 c;
        if (vDir.y >= 0.0) {
          c = mix(uHorizon, uZenith, pow(vDir.y, 0.55));
        } else {
          c = mix(uHorizon, uSea, pow(-vDir.y, 0.6));
        }
        float sd = clamp(dot(vDir, uSunDir), 0.0, 1.0);
        c += uSun * (pow(sd, 300.0) * 3.0 + pow(sd, 14.0) * 0.3);
        gl_FragColor = vec4(c, 1.0);
      }
    `,
  });
  const mesh = new THREE.Mesh(geo, mat);
  envScene.add(mesh);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const rt = pmrem.fromScene(envScene, 0.05);
  pmrem.dispose();
  geo.dispose();
  mat.dispose();
  return rt.texture;
}
scene.environment = createEnvironment();
```

PMREM's fromScene renders with cube camera near 0.1 far 100 ✓ sphere r=60 ✓.

Note: `pmrem.fromScene(envScene, 0.05)` sigma blur small.

Now Sun and lights:

```ts
const sun = new THREE.DirectionalLight(0xffdcae, 3.2);
sun.position.copy(sunDir).multiplyScalar(150);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 40;
sun.shadow.camera.far = 300;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.4;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0xbdd8ea, 0x39544a, 0.7);
scene.add(hemi);
```

Sky:

```ts
const sky = new Sky();
sky.scale.setScalar(10000);
const skyMat = sky.material as THREE.ShaderMaterial;
skyMat.uniforms['turbidity'].value = 6;
skyMat.uniforms['rayleigh'].value = 2.2;
skyMat.uniforms['mieCoefficient'].value = 0.006;
skyMat.uniforms['mieDirectionalG'].value = 0.85;
(skyMat.uniforms['sunPosition'].value as THREE.Vector3).copy(sunDir).multiplyScalar(1000);
scene.add(sky);
```

Ocean mesh:

```ts
const oceanGeo = new THREE.PlaneGeometry(600, 600, 256, 256);
oceanGeo.rotateX(-Math.PI / 2);
const waterUniforms: Record<string, THREE.IUniform> = { ... };
const waterMat = new THREE.ShaderMaterial({ uniforms: waterUniforms, vertexShader, fragmentShader });
const ocean = new THREE.Mesh(oceanGeo, waterMat);
scene.add(ocean);
```

All set. Also `scene.background = new THREE.Color(0xc7dcec);`? With sky present, background hidden; set anyway? If set, and sky covers, fine. Actually keep — harmless. Hmm: background color renders even where sky is? Sky drawn after background overwrites ✓.

Let me write the final file now, ensuring all pieces are in order and no undefined references. Order:

1. imports
2. noise + sstep helpers
3. waves + heightAt + waveChunk
4. renderer, scene, camera, fog, background
5. sunDir, lights, sky, env
6. ocean
7. island (islandHeight used by palms — define islandHeight before island build ✓)
8. palms + leaves + coconuts
9. boat
10. globals, loop, resize

Note: createEnvironment uses renderer + sunDir ✓ define after renderer.

updateBoat/updateLeaves functions reference boat/leaves — define after those objects, or use function declarations hoisted referencing later consts (TDZ at call time — calls happen in loop after all defined ✓; function declarations hoisted, body executes later ✓ safe).

Let me write it.

Also check: `new THREE.IUniform` — it's an interface, use `{ value: ... }` with Record<string, THREE.IUniform> ✓.

For strict: `leaves.setColorAt(li, leafColor)` ✓.

`boat.traverse((o: THREE.Object3D) => {...})` param typed automatically.

`(o as THREE.Mesh).isMesh` — Mesh.isMesh is readonly true? Type `isMesh: boolean`? On Object3D it's undefined; cast fine.

Simpler: iterate boat.children and set castShadow on each (all are Meshes):

```ts
for (const child of boat.children) {
  child.castShadow = true;
  child.receiveShadow = true;
}
```
✓ cleaner.

Final: ensure `let waveTime = 0;` before __ocean assignment.

Also requirement: renderer canvas appended to body ✓; resize ✓.

Counting leaves instances: 7 palms * 7 = 49 ✓.

Now, potential visual issue: island plane 170×170 with flat -5.5 seabed outside d>31 — visible through water? Water opaque ✓.

Water depthWrite and island intersection ✓.

I'm fairly confident. Write it out.

One more GLSL check: in waveChunk, variable names th/cs/sn scoped inside braces `{ }` ✓ (GLSL ES 1.0 supports block scope ✓).

Also `p` is declared in vertex main ✓ chunk references it.

Numbers like `0.184799` need leading digit? GLSL requires digit before decimal point for values <1? Actually GLSL allows ".5"? Spec: floating-point digits required... To be safe, always write with leading zero: toFixed produces "0.184799" ✓. Negative: "-0.408..." fine.

omega values: wave1 k=2π/34=0.184799... toFixed(6) ✓.

Also make sure `q * amp * dx` computed in TS with full precision then toFixed(6) ✓.

heightAt matches GLSL: GLSL uses float32 precision vs JS float64 — tiny differences, acceptable ("must match the picture" within float precision).

Now write the answer.

Actually one more: the Sky addon's `up` uniform default (0,1,0) ✓.

Also Sky's rayleigh 2.2 with turbidity 6 gives nice blue; mie high → sun glow ✓.

Also camera.lookAt after position set ✓.

Let me also set `camera.lookAt(0, 2, 0)` exactly ✓.

Write the file.

Also small thing: `renderer.domElement.style.display = 'block';` plus body margin 0 ✓.

Leaf geometry: PlaneGeometry(0.62, 2.7, 1, 14) — width segments 1 → crease via |x| gives only 2 columns? With widthSegments=1, vertices only at edges x=±0.31; crease -0.32|nx| applied at edges only → straight-line cross-section, fine (V shape with 3 points? Only 2 columns → flat panels tilted, no midrib vertex). Use widthSegments 3 for better crease? PlaneGeometry(0.62, 2.7, 3, 14) → 4 columns; crease at each vertex ✓ better. Use 3.

Also droop uses t from y — after translate, y∈[0,2.7] ✓.

Width factor at t=0: (1)^0.7 * (0.3+0.7*min(1, 0.15)) = 0.405 → base width 0.25 ✓; max around t~0.15: (0.85)^0.7*(0.3+0.7*1)=~0.89*1.0=0.89 → 0.55 wide ✓; tip → 0 ✓.

nz at t=1: 1.05 - 0.5 - 0.32*|nx|(~0) = 0.55 → tip droops +z 0.55 relative... plus tip recurve -0.5t⁴ makes 0.55 net ✓ gentle.

Hmm droop magnitude: leaf length 2.7*scale~1 → tip z offset 0.55 — moderate ✓.

Now finalize. Also `leafGeo.computeVertexNormals()` after modification ✓.

Trunk taperedTube: also add slight radius variation noise? Skip.

Writing the final code block now. Keep it organized with comments. Length ~600 lines. Ensure no TS errors:

- `const skyMat = sky.material as THREE.ShaderMaterial;` — if Sky typed with ShaderMaterial already, cast OK.
- `sun.shadow.mapSize.set(2048, 2048)` ✓ Vector2.
- `new THREE.Fog(0xc7dcec, 50, 300)` ✓.
- `waterUniforms['uTime'].value = waveTime;` — IUniform.value any ✓.

Potential unused: `crowns` used ✓; `crowns` used for coconuts ✓.

`LeafData` interface defined.

In updateLeaves, `_dummy` Object3D reused ✓.

Edge: `leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage);` ✓.

Also initial matrices: call updateLeaves(0) once after setup so __leaves has valid matrices before first frame (loop does it anyway before render ✓ but set once for safety).

Boat initial quaternion identity fine.

Done — write it.

Wait, also double-check `THREE.PMREMGenerator` compile with strict ✓.

And `rt.texture` type Texture ✓.

Also ensure no `any` leaks that break strict — `(window as any)` allowed.

Final answer below.