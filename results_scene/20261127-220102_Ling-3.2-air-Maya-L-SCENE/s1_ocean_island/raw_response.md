```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

/* ============================================================
   1. SINGLE STATE OBJECT + HELPERS
============================================================ */
const S = {
  renderer: null as THREE.WebGLRenderer | null,
  scene: null as THREE.Scene | null,
  camera: null as THREE.PerspectiveCamera | null,
  controls: null as OrbitControls | null,
  sun: null as THREE.DirectionalLight | null,
  oceanUniforms: null as { [k: string]: THREE.IUniform } | null,
  boat: null as THREE.Group | null,
  island: null as THREE.Mesh | null,
  leaves: null as THREE.InstancedMesh | null,
  leafData: [] as LeafDatum[],
  waveTime: 0,
  ready: false,
  pitch: 0,
  roll: 0,
};

interface WaveDef { dx: number; dz: number; amp: number; len: number; speed: number; }
interface LeafDatum { top: THREE.Vector3; az: number; elev: number; scale: number; phase: number; speed: number; }

/* Wave table — the single source of truth shared by GLSL and JS.
   Pure sine waves: h = amp * sin((dx*x + dz*z) * k + t * speed),  k = 2*pi/len. */
const OCEAN_WAVES: WaveDef[] = [
  { dx: 0.86,  dz: 0.51,  amp: 0.50, len: 46.0, speed: 0.85 },
  { dx: -0.57, dz: 0.82,  amp: 0.32, len: 27.0, speed: 1.20 },
  { dx: 0.31,  dz: -0.95, amp: 0.18, len: 15.0, speed: 1.60 },
  { dx: -0.93, dz: -0.37, amp: 0.10, len: 12.0, speed: 2.10 },
];
const TOTAL_AMP = OCEAN_WAVES.reduce((s, w) => s + w.amp, 0);

/* JS mirror of the shader wave sum — must match the GPU function exactly. */
function heightAt(x: number, z: number, t: number): number {
  let h = 0;
  for (let i = 0; i < OCEAN_WAVES.length; i++) {
    const w = OCEAN_WAVES[i];
    const k = (Math.PI * 2) / w.len;
    h += w.amp * Math.sin((w.dx * x + w.dz * z) * k + t * w.speed);
  }
  return h;
}

/* Deterministic value noise / fbm for the island heightfield. */
function hash2(ix: number, iy: number): number {
  const n = Math.sin(ix * 127.1 + iy * 311.7) * 43758.5453123;
  return n - Math.floor(n);
}
function vnoise(x: number, y: number): number {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x - ix, fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
  const a = hash2(ix, iy), b = hash2(ix + 1, iy), c = hash2(ix, iy + 1), d = hash2(ix + 1, iy + 1);
  return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
}
function fbm(x: number, y: number): number {
  let v = 0, amp = 0.5, f = 1;
  for (let i = 0; i < 4; i++) { v += amp * vnoise(x * f, y * f); f *= 2.03; amp *= 0.5; }
  return v;
}
function sstep(a: number, b: number, x: number): number {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

/* Island heightfield: radial grid (r, theta) -> height. */
function islandHeight(r: number, theta: number): number {
  const R = 17;
  const cx = Math.cos(theta), sz = Math.sin(theta);
  const n = fbm(cx * 1.9 + 7.3, sz * 1.9 + r * 0.09);
  const cone = 10.5 * Math.pow(Math.max(0, 1 - (r / R) * (r / R)), 1.5);
  let h = cone * (0.72 + 0.56 * n);
  h += (fbm(cx * 4.2 + 2.0, sz * 4.2 + r * 0.16) - 0.47) * 2.4 * Math.min(1, cone / 4);
  h -= sstep(15, 21, r) * 5.0; // slope down into the sea
  return h;
}
function islandColor(h: number, x: number, z: number): [number, number, number] {
  const n = fbm(x * 0.33 + 13.7, z * 0.33 + 3.1);
  let r = 0.86, g = 0.79, b = 0.60;                       // sand
  const g1 = sstep(0.45, 1.7, h);                        // grass band
  r += (0.30 - r) * g1; g += (0.52 - g) * g1; b += (0.24 - b) * g1;
  const r1 = sstep(6.0, 9.5, h);                         // rock near peak
  r += (0.52 - r) * r1; g += (0.50 - g) * r1; b += (0.47 - b) * r1;
  const u = sstep(0.15, -0.9, h);                        // darker below waterline
  r += (0.36 - r) * u; g += (0.44 - g) * u; b += (0.40 - b) * u;
  const v = 0.88 + 0.24 * n;
  return [r * v, g * v, b * v];
}

/* ============================================================
   2. CENTRALIZED MATERIALS + GEOMETRIES (created once)
============================================================ */
const MATS = {
  hull:    new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.7,  metalness: 0.05 }),
  deck:    new THREE.MeshStandardMaterial({ color: 0xc9a06b, roughness: 0.8 }),
  trim:    new THREE.MeshStandardMaterial({ color: 0xf2ead8, roughness: 0.6 }),
  mast:    new THREE.MeshStandardMaterial({ color: 0x5d4028, roughness: 0.75 }),
  sail:    new THREE.MeshStandardMaterial({ color: 0xf6efdd, roughness: 0.9,  side: THREE.DoubleSide }),
  jib:     new THREE.MeshStandardMaterial({ color: 0xeef0e2, roughness: 0.9,  side: THREE.DoubleSide }),
  flag:    new THREE.MeshStandardMaterial({ color: 0xd23c2e, roughness: 0.7,  side: THREE.DoubleSide }),
  trunk:   new THREE.MeshStandardMaterial({ color: 0x7c5a36, roughness: 1.0 }),
  leaf:    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.65, side: THREE.DoubleSide }),
  rock:    new THREE.MeshStandardMaterial({ color: 0x8f8d84, roughness: 0.95, flatShading: true }),
  coconut: new THREE.MeshStandardMaterial({ color: 0x5e4526, roughness: 0.9 }),
  island:  new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0 }),
};

function createLeafGeometry(): THREE.BufferGeometry {
  const L = 2.7, W = 0.5, SEG = 10;
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= SEG; i++) {
    const t = i / SEG;
    const z = t * L;
    const y = L * (0.38 * t - 0.85 * t * t);            // arc up then droop
    const w = W * Math.sin(Math.PI * Math.pow(t, 0.8)); // tapered blade
    const fold = (w / 2) * 0.45;
    pos.push(-w / 2, y, z - fold, w / 2, y, z - fold);  // V-fold ridge
    uv.push(0, t, 1, t);
  }
  for (let i = 0; i < SEG; i++) {
    const a = i * 2, b = a + 1, c = a + 2, d = a + 3;
    idx.push(a, b, c, b, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

function createTrunkGeometry(): THREE.BufferGeometry {
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0, -0.3, 0),
    new THREE.Vector3(0.16, 0.9, 0),
    new THREE.Vector3(0.5, 1.95, 0),
    new THREE.Vector3(0.95, 2.9, 0),
  ]);
  return new THREE.TubeGeometry(curve, 12, 0.13, 7, false);
}

function createSailGeometry(): THREE.BufferGeometry {
  const A = new THREE.Vector3(0, 2.32, 0);
  const B = new THREE.Vector3(0, 0.02, 0);
  const C = new THREE.Vector3(0, 0.10, -1.85);
  const M1 = new THREE.Vector3().addVectors(A, C).multiplyScalar(0.5); M1.x = 0.20;
  const M2 = new THREE.Vector3().addVectors(B, C).multiplyScalar(0.5); M2.x = 0.13;
  const p = [A, B, M2, A, M2, M1, M2, C, M1];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.flatMap(v => [v.x, v.y, v.z]), 3));
  g.computeVertexNormals();
  return g;
}

function createJibGeometry(): THREE.BufferGeometry {
  const A = new THREE.Vector3(0, 2.55, 0.78);
  const B = new THREE.Vector3(0, 0.85, 0.78);
  const C = new THREE.Vector3(0, 0.95, 2.15);
  const M1 = new THREE.Vector3().addVectors(A, C).multiplyScalar(0.5); M1.x = -0.14;
  const M2 = new THREE.Vector3().addVectors(B, C).multiplyScalar(0.5); M2.x = -0.10;
  const p = [A, C, M1, B, M2, C];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.flatMap(v => [v.x, v.y, v.z]), 3));
  g.computeVertexNormals();
  return g;
}

const GEOS = {
  leaf: createLeafGeometry(),
  trunk: createTrunkGeometry(),
  rock: new THREE.DodecahedronGeometry(1, 0),
  coconut: new THREE.SphereGeometry(0.13, 8, 6),
};

/* Shared temp objects for per-frame matrix composition (no GC churn). */
const _m = new THREE.Matrix4();
const _q1 = new THREE.Quaternion();
const _q2 = new THREE.Quaternion();
const _e1 = new THREE.Euler();
const _e2 = new THREE.Euler();
const _v1 = new THREE.Vector3();

/* ============================================================
   3. RENDERER / SCENE / CAMERA / CONTROLS
============================================================ */
function createRendererSceneCamera(): void {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.1;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  document.body.appendChild(renderer.domElement);
  renderer.domElement.style.display = 'block';
  S.renderer = renderer;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xd8edf2, 160, 460);
  S.scene = scene;

  const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 2000);
  camera.position.set(35, 12, 35);
  camera.lookAt(0, 2, 0);
  S.camera = camera;

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 2, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.minDistance = 10;
  controls.maxDistance = 160;
  controls.maxPolarAngle = Math.PI * 0.495;
  controls.update();
  S.controls = controls;
}

/* ============================================================
   4. LIGHTING + SKY + FOG
============================================================ */
const SUN_DIR = new THREE.Vector3(-0.45, 0.40, -0.79).normalize();

function createLightsAndSky(): void {
  const scene = S.scene!;

  const sun = new THREE.DirectionalLight(0xfff1d8, 2.6);
  sun.position.copy(SUN_DIR).multiplyScalar(140);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -48;
  sun.shadow.camera.right = 48;
  sun.shadow.camera.top = 48;
  sun.shadow.camera.bottom = -48;
  sun.shadow.camera.near = 40;
  sun.shadow.camera.far = 280;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  sun.shadow.camera.updateProjectionMatrix();
  scene.add(sun);
  scene.add(sun.target);
  S.sun = sun;

  const hemi = new THREE.HemisphereLight(0xbfdcec, 0x3f5a4a, 0.8);
  scene.add(hemi);

  // Gradient sky dome with a visible sun disc, matching SUN_DIR.
  const skyGeo = new THREE.SphereGeometry(800, 32, 16);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    uniforms: {
      uSunDir: { value: SUN_DIR.clone() },
      uZenith: { value: new THREE.Color(0x2f6fb8) },
      uHorizon: { value: new THREE.Color(0xd8edf2) },
      uSunColor: { value: new THREE.Color(0xfff1d6) },
    },
    vertexShader: /* glsl */`
      varying vec3 vDir;
      void main() {
        vDir = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uSunDir;
      uniform vec3 uZenith;
      uniform vec3 uHorizon;
      uniform vec3 uSunColor;
      varying vec3 vDir;
      void main() {
        vec3 d = normalize(vDir);
        float t = pow(clamp(d.y, 0.0, 1.0), 0.55);
        vec3 col = mix(uHorizon, uZenith, t);
        float s = max(dot(d, uSunDir), 0.0);
        col += uSunColor * pow(s, 3000.0) * 5.0;
        col += uSunColor * pow(s, 16.0) * 0.16;
        col = mix(col, uHorizon * 0.9, clamp(-d.y * 5.0, 0.0, 1.0));
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });
  const sky = new THREE.Mesh(skyGeo, skyMat);
  sky.frustumCulled = false;
  sky.renderOrder = -1;
  scene.add(sky);
}

/* ============================================================
   5. OCEAN (GPU waves) + ISLAND + PALMS + BOAT
============================================================ */
function buildWaveGLSL(): string {
  let body = '';
  for (const w of OCEAN_WAVES) {
    const k = ((Math.PI * 2) / w.len).toFixed(6);
    const amp = w.amp.toFixed(6);
    const sp = w.speed.toFixed(6);
    const dx = w.dx.toFixed(6);
    const dz = w.dz.toFixed(6);
    body += `h += ${amp} * sin((${dx} * p.x + ${dz} * p.y) * ${k} + t * ${sp});\n`;
    body += `{ float c = ${amp} * ${k} * cos((${dx} * p.x + ${dz} * p.y) * ${k} + t * ${sp}); ddx += c * ${dx}; ddz += c * ${dz}; }\n`;
  }
  return body;
}

function createOcean(): void {
  const geo = new THREE.PlaneGeometry(400, 400, 256, 256);
  geo.rotateX(-Math.PI / 2);

  const uniforms: { [k: string]: THREE.IUniform } = {
    uTime:         { value: 0 },
    uSunDir:       { value: SUN_DIR.clone() },
    uSunColor:     { value: new THREE.Color(0xfff1d6) },
    uDeepColor:    { value: new THREE.Color(0x0a4258) },
    uShallowColor: { value: new THREE.Color(0x2fa39a) },
    uHorizonColor: { value: new THREE.Color(0xd8edf2) },
    uZenithColor:  { value: new THREE.Color(0x2f6fb8) },
    uFoamColor:    { value: new THREE.Color(0xeef7f6) },
    uFogColor:     { value: new THREE.Color(0xd8edf2) },
    uFogNear:      { value: 160 },
    uFogFar:       { value: 460 },
  };
  S.oceanUniforms = uniforms;

  const mat = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: /* glsl */`
      uniform float uTime;
      varying vec3 vWorldPos;
      varying vec3 vNormalW;
      varying float vCrest;
      void main() {
        vec3 pos = position;
        vec2 p = pos.xz;
        float t = uTime;
        float h = 0.0;
        float ddx = 0.0;
        float ddz = 0.0;
        ${buildWaveGLSL()}
        pos.y += h;
        vCrest = h / ${TOTAL_AMP.toFixed(6)};
        vNormalW = normalize(vec3(-ddx, 1.0, -ddz));
        vec4 wp = modelMatrix * vec4(pos, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uDeepColor;
      uniform vec3 uShallowColor;
      uniform vec3 uHorizonColor;
      uniform vec3 uZenithColor;
      uniform vec3 uSunColor;
      uniform vec3 uSunDir;
      uniform vec3 uFoamColor;
      uniform vec3 uFogColor;
      uniform float uTime;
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
        f = f * f * (3.0 - 2.0 * f);
        float a = hash21(i);
        float b = hash21(i + vec2(1.0, 0.0));
        float c = hash21(i + vec2(0.0, 1.0));
        float d = hash21(i + vec2(1.0, 1.0));
        return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
      }

      void main() {
        vec3 N = normalize(vNormalW);
        // micro ripple detail for close-up sparkle
        float rx = cos(vWorldPos.x * 2.2 + uTime * 1.7) * 0.055 + cos(vWorldPos.x * 4.7 - uTime * 2.3) * 0.02;
        float rz = cos(vWorldPos.z * 2.6 - uTime * 1.4) * 0.055 + cos(vWorldPos.z * 5.3 + uTime * 1.9) * 0.02;
        N = normalize(vec3(N.x + rx, 1.0, N.z + rz));

        vec3 V = normalize(cameraPosition - vWorldPos);
        float fres = 0.028 + 0.972 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
        vec3 R = reflect(-V, N);
        R.y = abs(R.y) + 0.02;
        vec3 skyRef = mix(uHorizonColor, uZenithColor, pow(clamp(R.y, 0.0, 1.0), 0.55));

        float r = length(vWorldPos.xz);
        float shallowF = smoothstep(26.0, 15.0, r);
        vec3 water = mix(uDeepColor, uShallowColor, shallowF * 0.85);
        water += uShallowColor * 0.15 * max(vCrest, 0.0);

        vec3 col = mix(water, skyRef, clamp(fres, 0.0, 1.0));

        // sun specular (Blinn-Phong)
        vec3 H = normalize(V + uSunDir);
        float ndh = max(dot(N, H), 0.0);
        col += uSunColor * (pow(ndh, 480.0) * 1.5 + pow(ndh, 60.0) * 0.06);

        // foam: crest whitecaps + animated surf ring around the island
        float n1 = vnoise(vWorldPos.xz * 1.35 + vec2(uTime * 0.30, -uTime * 0.22));
        float crestFoam = smoothstep(0.60, 0.95, vCrest + n1 * 0.25 - 0.12) * (0.35 + 0.65 * n1);
        float ang = atan(vWorldPos.z, vWorldPos.x);
        float wob = sin(ang * 7.0 + 1.7) * 1.3 + sin(ang * 3.0 - 0.6) * 1.1 + (n1 - 0.5) * 2.0;
        float sd = r + wob;
        float band = smoothstep(14.0, 15.5, sd) * (1.0 - smoothstep(16.5, 20.0, sd));
        float rings = 0.5 + 0.5 * sin(sd * 1.8 - uTime * 1.5 + n1 * 3.0);
        float shoreFoam = band * (0.30 + 0.70 * rings) * (0.6 + 0.4 * n1);
        float foam = clamp(crestFoam + shoreFoam, 0.0, 1.0);
        col = mix(col, uFoamColor, foam * 0.9);

        // manual fog so the far ocean melts into the horizon
        float dist = length(cameraPosition - vWorldPos);
        float fogF = smoothstep(uFogNear, uFogFar, dist);
        col = mix(col, uFogColor, fogF);

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
  });

  const mesh = new THREE.Mesh(geo, mat);
  mesh.frustumCulled = false; // vertices displaced on GPU
  S.scene!.add(mesh);
}

function createIsland(): void {
  const radial = 110, rings = 46, maxR = 26;
  const vertCount = (rings + 1) * (radial + 1);
  const pos = new Float32Array(vertCount * 3);
  const col = new Float32Array(vertCount * 3);
  const idx: number[] = [];
  let p = 0;
  for (let i = 0; i <= rings; i++) {
    const rr = maxR * Math.pow(i / rings, 1.25);
    for (let j = 0; j <= radial; j++) {
      const th = (j / radial) * Math.PI * 2;
      const x = Math.cos(th) * rr, z = Math.sin(th) * rr;
      const h = islandHeight(rr, th);
      pos[p] = x; pos[p + 1] = h; pos[p + 2] = z;
      const c = islandColor(h, x, z);
      col[p] = c[0]; col[p + 1] = c[1]; col[p + 2] = c[2];
      p += 3;
    }
  }
  for (let i = 0; i < rings; i++) {
    for (let j = 0; j < radial; j++) {
      const a = i * (radial + 1) + j;
      const b = a + radial + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();

  const mesh = new THREE.Mesh(geo, MATS.island);
  mesh.receiveShadow = true;
  mesh.castShadow = true;
  S.scene!.add(mesh);
  S.island = mesh;

  // A few shoreline rocks for extra detail.
  const rockSpots = [0.9, 2.0, 3.9, 5.1];
  for (let i = 0; i < rockSpots.length; i++) {
    const a = rockSpots[i];
    const r = 14.5 + (i * 0.7) % 1.6;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    const h = islandHeight(r, a);
    const rock = new THREE.Mesh(GEOS.rock, MATS.rock);
    const s = 0.5 + hash2(i * 3.1, 7.7) * 0.8;
    rock.scale.set(s, s * 0.7, s);
    rock.position.set(x, h + s * 0.15, z);
    rock.rotation.set(hash2(i, 1.0) * 3, hash2(i, 2.0) * 3, hash2(i, 3.0) * 3);
    rock.castShadow = true;
    rock.receiveShadow = true;
    S.scene!.add(rock);
  }
}

function createPalms(): void {
  const scene = S.scene!;
  const spots = [
    { a: 0.45, r: 11.5 }, { a: 1.35, r: 13.0 }, { a: 2.25, r: 10.0 },
    { a: 3.35, r: 13.8 }, { a: 4.35, r: 12.0 }, { a: 5.35, r: 10.8 },
  ];
  const LEAVES_PER_PALM = 9;
  const inst = new THREE.InstancedMesh(GEOS.leaf, MATS.leaf, spots.length * LEAVES_PER_PALM);
  inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  inst.castShadow = true;

  const color = new THREE.Color();
  let li = 0;
  for (let pi = 0; pi < spots.length; pi++) {
    const sp = spots[pi];
    const x = Math.cos(sp.a) * sp.r, z = Math.sin(sp.a) * sp.r;
    const h = islandHeight(sp.r, sp.a);
    const leanA = pi * 2.39996 + 0.7;
    const dirX = Math.cos(leanA), dirZ = Math.sin(leanA);
    const s = 0.9 + hash2(pi * 5.3, 1.1) * 0.3;
    const base = new THREE.Vector3(x, h - 0.25, z);

    // Curved trunk: one shared geometry, rotated per palm.
    const trunk = new THREE.Mesh(GEOS.trunk, MATS.trunk);
    trunk.position.copy(base);
    trunk.rotation.y = -leanA;
    trunk.scale.setScalar(s);
    trunk.castShadow = true;
    scene.add(trunk);

    // Crown anchor point (top of the curved trunk).
    const top = new THREE.Vector3(
      base.x + dirX * 0.95 * s,
      base.y + 2.9 * s,
      base.z + dirZ * 0.95 * s
    );

    // Coconuts tucked under the crown.
    for (let c = 0; c < 3; c++) {
      const nut = new THREE.Mesh(GEOS.coconut, MATS.coconut);
      const ca = c * 2.1 + pi;
      nut.position.set(top.x + Math.cos(ca) * 0.22, top.y - 0.18, top.z + Math.sin(ca) * 0.22);
      nut.castShadow = true;
      scene.add(nut);
    }

    // Fronds: azimuth ring, outer droop + inner upright, per-leaf phase for wind.
    for (let k = 0; k < LEAVES_PER_PALM; k++) {
      const az = (k / LEAVES_PER_PALM) * Math.PI * 2 + hash2(pi, k) * 0.5;
      const upright = k >= LEAVES_PER_PALM - 3;
      const elev = upright ? 0.85 + hash2(k, pi) * 0.25 : 0.10 + hash2(k * 2, pi) * 0.30;
      const scale = s * (0.9 + hash2(pi * 7.7, k * 1.3) * 0.4);
      S.leafData.push({ top, az, elev, scale, phase: hash2(pi * 3.3, k * 9.1) * Math.PI * 2, speed: 1.1 + hash2(k, pi * 2.2) * 0.7 });
      color.setHSL(0.29 + hash2(k, pi) * 0.06, 0.55, 0.30 + hash2(pi, k * 4.4) * 0.10);
      inst.setColorAt(li, color);
      li++;
    }
  }
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  scene.add(inst);
  S.leaves = inst;
}

function createBoat(): void {
  const g = new THREE.Group();

  // Hull: capsule squashed flat, axis along Z (~4 units long).
  const hullGeo = new THREE.CapsuleGeometry(0.85, 2.3, 6, 16);
  hullGeo.rotateX(Math.PI / 2);
  hullGeo.scale(1, 0.62, 1);
  const hull = new THREE.Mesh(hullGeo, MATS.hull);
  hull.position.y = 0.12;
  g.add(hull);

  // Deck cap.
  const deckGeo = new THREE.CapsuleGeometry(0.78, 2.1, 6, 16);
  deckGeo.rotateX(Math.PI / 2);
  deckGeo.scale(0.95, 0.30, 1.02);
  const deck = new THREE.Mesh(deckGeo, MATS.deck);
  deck.position.y = 0.52;
  g.add(deck);

  // Cabin + roof.
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.6, 1.25), MATS.trim);
  cabin.position.set(0, 0.85, -0.55);
  g.add(cabin);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.09, 1.4), MATS.hull);
  roof.position.set(0, 1.2, -0.55);
  g.add(roof);

  // Mast, boom, rudder.
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.075, 3.3, 8), MATS.mast);
  mast.position.set(0, 2.4, 0.62);
  g.add(mast);
  const boomGeo = new THREE.CylinderGeometry(0.035, 0.035, 1.9, 8);
  boomGeo.rotateX(Math.PI / 2);
  const boom = new THREE.Mesh(boomGeo, MATS.mast);
  boom.position.set(0, 0.92, -0.33);
  g.add(boom);
  const rudder = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.5, 0.35), MATS.hull);
  rudder.position.set(0, 0.1, -2.0);
  g.add(rudder);

  // Mainsail, jib, pennant.
  const sail = new THREE.Mesh(createSailGeometry(), MATS.sail);
  sail.position.set(0.07, 0.85, 0.62);
  g.add(sail);
  const jib = new THREE.Mesh(createJibGeometry(), MATS.jib);
  g.add(jib);
  const flagGeo = new THREE.BufferGeometry();
  flagGeo.setAttribute('position', new THREE.Float32BufferAttribute([0, 4.05, 0.62, 0, 3.92, 0.62, 0, 3.98, 0.98], 3));
  flagGeo.computeVertexNormals();
  const flag = new THREE.Mesh(flagGeo, MATS.flag);
  g.add(flag);

  g.traverse(o => { if ((o as THREE.Mesh).isMesh) o.castShadow = true; });
  g.rotation.order = 'YXZ';
  S.scene!.add(g);
  S.boat = g;
}

/* ============================================================
   6. PER-FRAME UPDATES
============================================================ */
function updateBoat(t: number, dt: number): void {
  const g = S.boat;
  if (!g) return;
  // Slow circular drift; stays well within 25 units of the origin.
  const x = 12 + Math.sin(t * 0.045) * 2.0;
  const z = 14 + Math.cos(t * 0.033) * 1.6;
  const e = 1.1;
  const h = heightAt(x, z, t);
  const gx = (heightAt(x + e, z, t) - heightAt(x - e, z, t)) / (2 * e);
  const gz = (heightAt(x, z + e, t) - heightAt(x, z - e, t)) / (2 * e);
  const yaw = -2.35 + Math.sin(t * 0.11) * 0.05;
  const sF = gx * Math.sin(yaw) + gz * Math.cos(yaw);   // slope along bow/stern
  const sR = gx * Math.cos(yaw) - gz * Math.sin(yaw);   // slope along starboard
  const tPitch = -Math.atan(sF);
  const tRoll = Math.atan(sR);
  const k = Math.min(1, dt * 2.5);
  S.pitch += (tPitch - S.pitch) * k;
  S.roll += (tRoll - S.roll) * k;
  g.position.set(x, h + 0.08, z);
  g.rotation.set(S.pitch, yaw, S.roll);
}

function updateLeaves(t: number): void {
  const im = S.leaves;
  if (!im) return;
  for (let i = 0; i < S.leafData.length; i++) {
    const d = S.leafData[i];
    const sway = Math.sin(t * d.speed + d.phase) * 0.09 + Math.sin(t * 0.45 + d.phase * 1.7) * 0.04;
    const az = d.az + sway;
    const elev = d.elev + Math.cos(t * d.speed * 0.85 + d.phase) * 0.05;
    _q1.setFromEuler(_e1.set(0, az, 0));
    _q2.setFromEuler(_e2.set(-elev, 0, 0));
    _q1.multiply(_q2);
    _m.compose(d.top, _q1, _v1.set(d.scale, d.scale, d.scale));
    im.setMatrixAt(i, _m);
  }
  im.instanceMatrix.needsUpdate = true;
}

/* ============================================================
   7. RESIZE + ANIMATION LOOP
============================================================ */
function onResize(): void {
  if (!S.camera || !S.renderer) return;
  S.camera.aspect = window.innerWidth / window.innerHeight;
  S.camera.updateProjectionMatrix();
  S.renderer.setSize(window.innerWidth, window.innerHeight);
}

const clock = new THREE.Clock();

function animate(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  S.waveTime += dt;
  const t = S.waveTime;

  if (S.oceanUniforms) S.oceanUniforms.uTime.value = t;
  updateBoat(t, dt);
  updateLeaves(t);
  if (S.controls) S.controls.update();

  S.renderer!.render(S.scene!, S.camera!);

  if (!S.ready) {
    S.ready = true;
    (window as any).__ready = true;
  }
}

/* ============================================================
   8. INIT — runs once, after everything above is defined
============================================================ */
function init(): void {
  createRendererSceneCamera();
  createLightsAndSky();
  createOcean();
  createIsland();
  createPalms();
  createBoat();

  // Exposed handles for testing / inspection.
  (window as any).__scene = S.scene;
  (window as any).__camera = S.camera;
  (window as any).__renderer = S.renderer;
  (window as any).__sun = S.sun;
  (window as any).__boat = S.boat;
  (window as any).__island = S.island;
  (window as any).__leaves = S.leaves;
  (window as any).__ocean = { heightAt, time: () => S.waveTime };

  window.addEventListener('resize', onResize);
  S.renderer!.setAnimationLoop(animate);
}

init();
```