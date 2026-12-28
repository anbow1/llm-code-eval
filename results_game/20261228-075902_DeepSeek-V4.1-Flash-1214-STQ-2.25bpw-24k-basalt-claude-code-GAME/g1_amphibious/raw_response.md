```ts
import * as THREE from 'three';

// ---------- renders ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const FOG_COLOR = new THREE.Color(0xbfd3e6);
scene.background = FOG_COLOR.clone();
scene.fog = new THREE.Fog(FOG_COLOR, 55, 360);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1600);

const sun = new THREE.DirectionalLight(0xfff0d6, 3.0);
sun.position.set(60, 90, 40);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -30;
sun.shadow.camera.right = 30;
sun.shadow.camera.top = 30;
sun.shadow.camera.bottom = -30;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 260;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.radius = 3;
scene.add(sun);
scene.add(sun.target);
scene.add(new THREE.HemisphereLight(0xbcd8ff, 0x6a5a40, 0.35));

// sky dome (gradient + sun glow), also used to build the environment map
const SUN_DIR = new THREE.Vector3(60, 90, 40).normalize();
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { uSun: { value: SUN_DIR } },
  vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    varying vec3 vDir; uniform vec3 uSun;
    void main(){
      vec3 d = normalize(vDir);
      vec3 zen = vec3(0.16, 0.38, 0.72); vec3 hor = vec3(0.72, 0.82, 0.90);
      vec3 col = mix(hor, zen, pow(clamp(d.y, 0.0, 1.0), 0.55));
      if (d.y < 0.0) col = mix(hor, vec3(0.30, 0.34, 0.26), clamp(-d.y * 5.0, 0.0, 1.0));
      float sd = max(dot(d, normalize(uSun)), 0.0);
      col += vec3(1.0, 0.92, 0.78) * (pow(sd, 1200.0) * 9.0 + pow(sd, 30.0) * 0.22);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(1000, 32, 16), skyMat);
skyMesh.name = 'sky';
scene.add(skyMesh);
{
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), skyMat));
  scene.environment = pmrem.fromScene(envScene, 0.03).texture;
  pmrem.dispose();
}

// ---------- world ----------
const RIVER = 12, BANK = 45, FLAT = 60, BED = -4, BANK_TOP = 2;
// vehicle dimensions (metres), origin at bottom of the tracks
const HL = 6.6, HW = 2.2, HVOL = 18, HH = HVOL / (HL * HW), HX = HL / 2, HZ = HW / 2, HULL_BOTTOM = 0.37;

function bump(x: number, z: number): number {
  const a = Math.abs(x);
  if (a < FLAT) return 0;
  const fade = Math.min(1, (a - FLAT) / 5);
  return fade * (0.014 * Math.sin(x * 0.31 + 0.7) * Math.cos(z * 0.27) + 0.012 * Math.sin(x * 0.53 - z * 0.41 + 1.1));
}

function groundHeight(x: number, z: number): number {
  const a = Math.abs(x);
  if (a <= RIVER) return BED;
  if (a < BANK) return BED + (BANK_TOP - BED) * ((a - RIVER) / (BANK - RIVER));
  return BANK_TOP + bump(x, z);
}

function makeGroundTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 256; c.height = 256;
  const ctx = c.getContext('2d')!;
  const r = makeRng(4242);
  ctx.fillStyle = '#9a9a8e'; ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 3200; i++) {
    const g = (110 + r() * 110) | 0;
    ctx.fillStyle = `rgba(${g},${g + ((r() * 14) | 0)},${g - ((r() * 18) | 0)},0.35)`;
    ctx.beginPath(); ctx.ellipse(r() * 256, r() * 256, 1.5 + r() * 8, 1 + r() * 5, r() * 3.1, 0, 6.283); ctx.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(36, 36); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const terrainGeo = new THREE.PlaneGeometry(420, 420, 190, 190);
terrainGeo.rotateX(-Math.PI / 2);
{
  const p = terrainGeo.attributes.position as THREE.BufferAttribute;
  const col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    const y = groundHeight(x, z);
    p.setY(i, y);
    const n = 0.5 + 0.5 * Math.sin(x * 0.23 + z * 0.31) * Math.sin(x * 0.11 - z * 0.17 + 1.3);
    const n2 = 0.5 + 0.5 * Math.sin(x * 1.1 + z * 0.87);
    let r: number, g: number, b: number;
    if (y < 0.05) { r = 0.20; g = 0.19; b = 0.14; }
    else if (y < 1.0) {
      const t = clamp((y - 0.05) / 0.95, 0, 1);
      r = 0.36 * (1 - t) + (0.24 + 0.10 * n) * t;
      g = 0.29 * (1 - t) + (0.34 + 0.12 * n) * t;
      b = 0.19 * (1 - t) + (0.13 + 0.05 * n) * t;
    } else {
      r = 0.24 + 0.10 * n + 0.06 * n2; g = 0.34 + 0.12 * n + 0.03 * n2; b = 0.13 + 0.05 * n;
    }
    col[i * 3] = r; col[i * 3 + 1] = g; col[i * 3 + 2] = b;
  }
  terrainGeo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  terrainGeo.computeVertexNormals();
}
const terrain = new THREE.Mesh(terrainGeo, new THREE.MeshStandardMaterial({
  map: makeGroundTex(), vertexColors: true, roughness: 0.96, metalness: 0.0,
}));
terrain.name = 'terrain';
terrain.receiveShadow = true;
scene.add(terrain);

// water surface with animated waves, depth colour, reflections and bank foam
const waterGeo = new THREE.PlaneGeometry(72, 440, 110, 190);
waterGeo.rotateX(-Math.PI / 2);
{
  const p = waterGeo.attributes.position as THREE.BufferAttribute;
  const g = new Float32Array(p.count);
  for (let i = 0; i < p.count; i++) g[i] = Math.max(-4, Math.min(2, groundHeight(p.getX(i), p.getZ(i))));
  waterGeo.setAttribute('aGround', new THREE.BufferAttribute(g, 1));
}
const waterMat = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 }, uSunDir: { value: SUN_DIR }, uFogColor: { value: FOG_COLOR },
    uFogNear: { value: 55 }, uFogFar: { value: 360 },
  },
  vertexShader: `
    attribute float aGround;
    uniform float uTime;
    varying vec3 vWorld; varying float vGround; varying vec3 vNorm;
    float waveH(vec2 p, float t){
      return 0.018*sin(0.9*p.x - 1.1*t) + 0.014*sin(0.7*p.y - 1.3*t) + 0.010*sin(1.5*p.x + 1.1*p.y - 2.1*t)
           + 0.006*sin(3.1*p.x - 0.7*p.y + 2.3*t) + 0.004*sin(-2.2*p.x + 2.9*p.y + 3.1*t);
    }
    void main(){
      vec3 pos = position;
      pos.y = waveH(pos.xz, uTime);
      float e = 0.08;
      float hx = waveH(pos.xz + vec2(e, 0.0), uTime) - waveH(pos.xz - vec2(e, 0.0), uTime);
      float hz = waveH(pos.xz + vec2(0.0, e), uTime) - waveH(pos.xz - vec2(0.0, e), uTime);
      vNorm = normalize(vec3(-hx / (2.0 * e), 1.0, -hz / (2.0 * e)));
      vec4 wp = modelMatrix * vec4(pos, 1.0);
      vWorld = wp.xyz; vGround = aGround;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`,
  fragmentShader: `
    uniform float uTime; uniform vec3 uSunDir; uniform vec3 uFogColor; uniform float uFogNear; uniform float uFogFar;
    varying vec3 vWorld; varying float vGround; varying vec3 vNorm;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
      float a = hash(i), b = hash(i+vec2(1.0,0.0)), c = hash(i+vec2(0.0,1.0)), d = hash(i+vec2(1.0,1.0));
      return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
    void main(){
      if (vGround >= 0.0) discard;
      float depth = -vGround;
      vec3 N = normalize(vNorm);
      vec3 V = normalize(cameraPosition - vWorld);
      float fres = 0.02 + 0.80 * pow(1.0 - max(dot(N, V), 0.0), 4.0);
      vec3 body = mix(vec3(0.10, 0.26, 0.22), vec3(0.018, 0.065, 0.085), smoothstep(0.0, 2.6, depth));
      vec3 R = reflect(-V, N);
      vec3 sky = mix(vec3(0.50, 0.66, 0.80), vec3(0.15, 0.34, 0.66), pow(clamp(R.y, 0.0, 1.0), 0.55));
      vec3 col = mix(body * (0.65 + 0.45 * max(dot(N, uSunDir), 0.0)), sky, fres);
      vec3 Hh = normalize(uSunDir + V);
      col += vec3(1.0, 0.93, 0.8) * pow(max(dot(N, Hh), 0.0), 300.0) * 2.5;
      float n = noise(vWorld.xz * 0.9 + vec2(uTime * 0.25, -uTime * 0.18));
      float foam = smoothstep(0.85, 0.08, depth) * smoothstep(0.18, 0.62, n + 0.35 * sin(uTime * 1.7 + vWorld.x * 2.0));
      col = mix(col, vec3(0.80, 0.85, 0.84), clamp(foam, 0.0, 1.0) * 0.9);
      float fog = smoothstep(uFogNear, uFogFar, length(cameraPosition - vWorld));
      col = mix(col, uFogColor, fog);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const water = new THREE.Mesh(waterGeo, waterMat);
water.name = 'water';
scene.add(water);

// ---------- plants ----------
{
  const r = makeRng(31337);
  const dummy = new THREE.Object3D();
  // reeds along both waterlines
  const reedGeo = new THREE.ConeGeometry(0.03, 1, 5);
  reedGeo.translate(0, 0.5, 0);
  const reedMat = new THREE.MeshStandardMaterial({ color: 0x77823f, roughness: 0.9 });
  const N_REED = 520;
  const reeds = new THREE.InstancedMesh(reedGeo, reedMat, N_REED);
  reeds.name = 'reeds';
  for (let i = 0; i < N_REED; i++) {
    const side = i % 2 === 0 ? -1 : 1;
    const clumpZ = (r() - 0.5) * 280;
    const cz = Math.abs(clumpZ) < 2.5 ? clumpZ + 9 : clumpZ;
    const a = 33.1 + r() * 1.9;
    const x = side * a + (r() - 0.5) * 0.6, z = cz + (r() - 0.5) * 0.8;
    const gh = groundHeight(x, z);
    const h = 1.0 + r() * 1.1;
    dummy.position.set(x, gh - 0.12, z);
    dummy.rotation.set((r() - 0.5) * 0.25, r() * 6.28, (r() - 0.5) * 0.25);
    dummy.scale.set(0.8 + r() * 0.7, h, 0.8 + r() * 0.7);
    dummy.updateMatrix();
    reeds.setMatrixAt(i, dummy.matrix);
  }
  reeds.instanceMatrix.needsUpdate = true;
  reeds.castShadow = false;
  scene.add(reeds);

  // bushes on banks and flat land
  const bushGeo = new THREE.IcosahedronGeometry(1, 1);
  const bushMat = new THREE.MeshStandardMaterial({ color: 0x3a522a, roughness: 1.0 });
  for (let i = 0; i < 42; i++) {
    let a = 36 + r() * 40, z = (r() - 0.5) * 240;
    if (a < 66 && z > -10 && z < 32) z -= 60;
    const x = (r() < 0.5 ? -1 : 1) * a;
    const gh = groundHeight(x, z);
    const b = new THREE.Mesh(bushGeo, bushMat);
    b.position.set(x, gh + 0.35, z);
    b.scale.set(0.9 + r() * 1.1, 0.55 + r() * 0.55, 0.9 + r() * 1.1);
    b.rotation.y = r() * 6.28;
    b.castShadow = true; b.receiveShadow = true;
    scene.add(b);
  }

  // near trees (trunk + three stacked cones)
  const trunkGeo = new THREE.CylinderGeometry(0.16, 0.26, 3.6, 7);
  trunkGeo.translate(0, 1.8, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4a3a28, roughness: 0.95 });
  const folMats = [
    new THREE.MeshStandardMaterial({ color: 0x2d4520, roughness: 0.95 }),
    new THREE.MeshStandardMaterial({ color: 0x36521f, roughness: 0.95 }),
    new THREE.MeshStandardMaterial({ color: 0x283f24, roughness: 0.95 }),
  ];
  for (let i = 0; i < 28; i++) {
    let x = 0, z = 0;
    for (let k = 0; k < 12; k++) {
      const a = 52 + r() * 95;
      x = (r() < 0.5 ? -1 : 1) * a;
      z = (r() - 0.5) * 300;
      if (!(a < 88 && z > -10 && z < 32)) break;
    }
    const gh = groundHeight(x, z);
    const g = new THREE.Group();
    g.position.set(x, gh, z);
    g.rotation.y = r() * 6.28;
    const s = 0.8 + r() * 0.55;
    g.scale.setScalar(s);
    g.add(mesh(trunkGeo, trunkMat));
    const fm = folMats[(r() * 3) | 0];
    const c1 = mesh(new THREE.ConeGeometry(2.4, 3.4, 8), fm); c1.position.y = 4.2;
    const c2 = mesh(new THREE.ConeGeometry(1.85, 2.8, 8), fm); c2.position.y = 6.3;
    const c3 = mesh(new THREE.ConeGeometry(1.25, 2.3, 8), fm); c3.position.y = 8.0;
    g.add(c1, c2, c3);
    scene.add(g);
  }

  // far tree line as two instanced meshes
  const N_FAR = 180;
  const farConeGeo = new THREE.ConeGeometry(1, 1, 7); farConeGeo.translate(0, 0.5, 0);
  const farTrunkGeo = new THREE.CylinderGeometry(0.3, 0.42, 2.6, 6); farTrunkGeo.translate(0, 1.3, 0);
  const farFolMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1.0 });
  const farTrunkMat = new THREE.MeshStandardMaterial({ color: 0x463625, roughness: 1.0 });
  const farCones = new THREE.InstancedMesh(farConeGeo, farFolMat, N_FAR);
  const farTrunks = new THREE.InstancedMesh(farTrunkGeo, farTrunkMat, N_FAR);
  farCones.name = 'far_trees'; farTrunks.name = 'far_trunks';
  const cTmp = new THREE.Color();
  for (let i = 0; i < N_FAR; i++) {
    let x = 0, z = 0;
    for (let k = 0; k < 20; k++) {
      const ang = r() * 6.283;
      const rad = 130 + r() * 72;
      x = Math.cos(ang) * rad; z = Math.sin(ang) * rad;
      if (Math.abs(x) > 50 && Math.abs(x) < 205 && Math.abs(z) < 205) break;
    }
    const gh = groundHeight(x, z);
    const h = 9 + r() * 8, radC = 2.6 + r() * 2.2;
    dummy.position.set(x, gh + 1.8, z);
    dummy.rotation.set(0, r() * 6.28, 0);
    dummy.scale.set(radC, h, radC);
    dummy.updateMatrix();
    farCones.setMatrixAt(i, dummy.matrix);
    dummy.position.set(x, gh, z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    farTrunks.setMatrixAt(i, dummy.matrix);
    const v = 0.75 + r() * 0.5;
    cTmp.setRGB(0.16 * v, 0.27 * v, 0.13 * v);
    farCones.setColorAt(i, cTmp);
  }
  farCones.instanceMatrix.needsUpdate = true;
  farTrunks.instanceMatrix.needsUpdate = true;
  if (farCones.instanceColor) farCones.instanceColor.needsUpdate = true;
  scene.add(farCones, farTrunks);
}

// ---------- procedural paint textures ----------
function makeRng(seed: number): () => number {
  let s = seed >>> 0;
  return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
}
function makePaint(): { map: THREE.CanvasTexture; rough: THREE.CanvasTexture } {
  const c = document.createElement('canvas'); c.width = 256; c.height = 256;
  const ctx = c.getContext('2d')!;
  const r = makeRng(777);
  ctx.fillStyle = '#4c5630'; ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) {
    const x = r() * 256, y = r() * 256, rad = 2 + r() * 14, t = r();
    if (t < 0.45) ctx.fillStyle = `rgba(${(58 + r() * 28) | 0},${(70 + r() * 28) | 0},${(30 + r() * 18) | 0},0.18)`;
    else if (t < 0.72) ctx.fillStyle = `rgba(${(98 + r() * 25) | 0},${(106 + r() * 25) | 0},${(62 + r() * 20) | 0},0.12)`;
    else ctx.fillStyle = `rgba(${(38 + r() * 14) | 0},${(34 + r() * 12) | 0},${(22 + r() * 10) | 0},0.15)`;
    ctx.beginPath(); ctx.ellipse(x, y, rad, rad * (0.4 + r() * 0.9), r() * 3.14, 0, 6.283); ctx.fill();
  }
  for (let i = 0; i < 70; i++) {
    ctx.strokeStyle = `rgba(${(30 + r() * 20) | 0},${(28 + r() * 15) | 0},${(18 + r() * 10) | 0},${0.05 + r() * 0.1})`;
    ctx.lineWidth = 1 + r() * 3;
    const x = r() * 256, y = r() * 256;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (r() - 0.5) * 12, y + 20 + r() * 80); ctx.stroke();
  }
  const map = new THREE.CanvasTexture(c);
  map.wrapS = map.wrapT = THREE.RepeatWrapping; map.colorSpace = THREE.SRGBColorSpace; map.repeat.set(2, 2);
  const rc = document.createElement('canvas'); rc.width = 256; rc.height = 256;
  const rx = rc.getContext('2d')!;
  rx.fillStyle = '#b4b4b4'; rx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2000; i++) {
    const g = (135 + r() * 95) | 0;
    rx.fillStyle = `rgba(${g},${g},${g},0.25)`;
    rx.beginPath(); rx.arc(r() * 256, r() * 256, 2 + r() * 10, 0, 6.283); rx.fill();
  }
  const rough = new THREE.CanvasTexture(rc);
  rough.wrapS = rough.wrapT = THREE.RepeatWrapping; rough.repeat.set(2, 2);
  return { map, rough };
}
const paintTex = makePaint();
const paintMat = new THREE.MeshStandardMaterial({ map: paintTex.map, roughnessMap: paintTex.rough, roughness: 0.9, metalness: 0.12 });
const paintDarkMat = new THREE.MeshStandardMaterial({ map: paintTex.map, roughnessMap: paintTex.rough, roughness: 0.95, metalness: 0.1, color: 0xbfbfbf });
const steelMat = new THREE.MeshStandardMaterial({ color: 0x2c2d29, roughness: 0.55, metalness: 0.55 });
const rubberMat = new THREE.MeshStandardMaterial({ color: 0x191917, roughness: 0.92, metalness: 0.0 });
const darkMat = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.35, metalness: 0.3 });
const mudColor = new THREE.Color(0x5a452c);

function tintGeo(geo: THREE.BufferGeometry, mudY: number): void {
  const p = geo.attributes.position as THREE.BufferAttribute;
  const col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    const k = clamp((mudY - y) / 0.35, 0, 1);
    const edge = clamp((Math.abs(x) - 3.1) / 0.27, 0, 1) * 0.25; // worn nose
    const r0 = 1 - 0.28 * k + edge * 0.5, g0 = 1 - 0.30 * k + edge * 0.5, b0 = 1 - 0.32 * k + edge * 0.45;
    col[i * 3] = r0; col[i * 3 + 1] = g0; col[i * 3 + 2] = b0;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
}

function mesh(geo: THREE.BufferGeometry, mat: THREE.Material, name?: string): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  if (name) m.name = name;
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

// ---------- vehicle ----------
const vehicle = new THREE.Group();
vehicle.name = 'vehicle';
vehicle.rotation.order = 'YZX';
scene.add(vehicle);

// hull: extruded side profile, width 2.2
const hullProf = new THREE.Shape();
hullProf.moveTo(-3.37, 0.50);
hullProf.lineTo(-3.37, 1.42);
hullProf.lineTo(-3.08, 1.61);
hullProf.lineTo(1.95, 1.61);
hullProf.lineTo(3.37, 0.62);
hullProf.lineTo(3.37, 0.42);
hullProf.lineTo(2.70, 0.37);
hullProf.lineTo(-3.25, 0.37);
hullProf.closePath();
const hullGeo = new THREE.ExtrudeGeometry(hullProf, { depth: HW, bevelEnabled: false, curveSegments: 1 });
hullGeo.translate(0, 0, -HW / 2);
tintGeo(hullGeo, 0.95);
const hullMat = paintMat.clone(); hullMat.vertexColors = true;
const hull = new THREE.Group();
hull.name = 'hull';
const hullBody = mesh(hullGeo, hullMat);
hull.add(hullBody);

// ribbed glacis plate and ribs
const glacisAng = Math.atan2(0.62 - 1.61, 3.37 - 1.95);
{
  const gx0 = 1.95, gy0 = 1.61, gx1 = 3.37, gy1 = 0.62;
  const mx = (gx0 + gx1) / 2, my = (gy0 + gy1) / 2;
  const len = Math.hypot(gx1 - gx0, gy1 - gy0);
  const plate = mesh(new THREE.BoxGeometry(len, 0.04, 2.16), paintDarkMat);
  plate.position.set(mx + 0.01, my + 0.015, 0); plate.rotation.z = glacisAng;
  hull.add(plate);
  for (let i = 0; i < 7; i++) {
    const f = 0.1 + i * 0.13;
    const px = gx0 + (gx1 - gx0) * f, py = gy0 + (gy1 - gy0) * f;
    const rib = mesh(new THREE.BoxGeometry(0.12, 0.07, 2.1), paintMat);
    rib.position.set(px + 0.03, py + 0.045, 0); rib.rotation.z = glacisAng;
    hull.add(rib);
  }
}
// roof hatches
for (const zz of [-0.5, 0.5]) {
  const h = mesh(new THREE.BoxGeometry(0.78, 0.05, 0.72), paintDarkMat);
  h.position.set(-1.7, 1.635, zz);
  hull.add(h);
}
const dHatch = mesh(new THREE.CylinderGeometry(0.27, 0.28, 0.06, 16), paintDarkMat);
dHatch.position.set(1.35, 1.64, 0.5);
hull.add(dHatch);
// rear doors
for (const zz of [-0.55, 0.55]) {
  const d = mesh(new THREE.BoxGeometry(0.04, 0.86, 0.88), paintDarkMat);
  d.position.set(-3.37, 0.96, zz);
  hull.add(d);
}
// side skirts over the tracks
for (const zz of [-1.448, 1.448]) {
  const sk = mesh(new THREE.BoxGeometry(5.9, 0.52, 0.04), paintMat);
  sk.position.set(-0.15, 0.86, zz);
  hull.add(sk);
  const rail = mesh(new THREE.BoxGeometry(5.9, 0.04, 0.04), steelMat);
  rail.position.set(-0.15, 1.13, zz);
  hull.add(rail);
}
// headlight and periscopes, small details
const lamp = mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.14, 12), darkMat);
lamp.rotation.z = Math.PI / 2; lamp.position.set(2.6, 1.25, 0.75);
hull.add(lamp);
vehicle.add(hull);

// turret
const turret = new THREE.Group();
turret.name = 'turret';
turret.position.set(0.25, 1.61, 0);
{
  const coneGeo = new THREE.CylinderGeometry(0.24, 0.78, 0.40, 24);
  coneGeo.scale(1.12, 1, 1);
  tintGeo(coneGeo, -1);
  const coneMat = paintMat.clone(); coneMat.vertexColors = true;
  const cone = mesh(coneGeo, coneMat);
  cone.position.y = 0.20;
  turret.add(cone);
  const hatch = mesh(new THREE.CylinderGeometry(0.23, 0.24, 0.05, 16), paintDarkMat);
  hatch.position.set(-0.05, 0.425, 0.22);
  turret.add(hatch);
  const mantlet = mesh(new THREE.BoxGeometry(0.22, 0.2, 0.34), paintDarkMat);
  mantlet.position.set(0.66, 0.24, 0);
  turret.add(mantlet);
  const barrelGeo = new THREE.CylinderGeometry(0.045, 0.055, 1.65, 12);
  barrelGeo.rotateZ(-Math.PI / 2);
  barrelGeo.translate(1.28, 0.25, 0);
  const barrel = mesh(barrelGeo, paintDarkMat, 'gun_barrel');
  turret.add(barrel);
  const muzzle = mesh(new THREE.CylinderGeometry(0.065, 0.06, 0.22, 12), steelMat);
  muzzle.rotation.z = Math.PI / 2; muzzle.position.set(2.16, 0.25, 0);
  turret.add(muzzle);
}
vehicle.add(turret);

// antenna
const antennaGeo = new THREE.CylinderGeometry(0.014, 0.02, 1.6, 6);
antennaGeo.translate(0, 0.8, 0);
const antenna = mesh(antennaGeo, darkMat, 'antenna');
antenna.position.set(-2.9, 1.61, 0.72);
vehicle.add(antenna);

// running gear
const ROAD_Y = 0.30, TRACK_Z = 1.21, BELT_W = 0.42;
const wheelXs = [-2.05, -1.23, -0.41, 0.41, 1.23, 2.05];
function makeWheelGeo(radius: number, width: number): THREE.BufferGeometry {
  const g = new THREE.CylinderGeometry(radius, radius, width, 22);
  g.rotateX(Math.PI / 2);
  return g;
}
const tyreGeo = makeWheelGeo(0.3, 0.34);
const hubGeo = makeWheelGeo(0.13, 0.36);
for (const side of ['L', 'R'] as const) {
  const zs = side === 'L' ? -TRACK_Z : TRACK_Z;
  for (let i = 0; i < 6; i++) {
    const w = new THREE.Group();
    w.name = 'wheel_' + side + (i + 1);
    w.position.set(wheelXs[i], ROAD_Y, zs);
    w.add(mesh(tyreGeo, rubberMat));
    w.add(mesh(hubGeo, steelMat));
    vehicle.add(w);
  }
  // sprocket (front), idler (rear), three support rollers
  const sp = mesh(makeWheelGeo(0.29, 0.36), steelMat, 'sprocket_' + side);
  sp.position.set(2.63, 0.36, zs); vehicle.add(sp);
  const id = mesh(makeWheelGeo(0.27, 0.36), steelMat, 'idler_' + side);
  id.position.set(-2.63, 0.36, zs); vehicle.add(id);
  for (const rx of [-0.9, 0, 0.9]) {
    const ro = mesh(makeWheelGeo(0.11, 0.34), steelMat);
    ro.position.set(rx, 0.60, zs); vehicle.add(ro);
  }
  // belt ring (stadium shape with hole)
  const outer = new THREE.Shape();
  outer.absarc(2.63, 0.36, 0.36, -Math.PI / 2, Math.PI / 2, false);
  outer.lineTo(-2.63, 0.72);
  outer.absarc(-2.63, 0.36, 0.36, Math.PI / 2, 3 * Math.PI / 2, false);
  outer.lineTo(2.63, 0.0);
  const hole = new THREE.Path();
  hole.absarc(2.63, 0.36, 0.30, -Math.PI / 2, Math.PI / 2, false);
  hole.lineTo(-2.63, 0.66);
  hole.absarc(-2.63, 0.36, 0.30, Math.PI / 2, 3 * Math.PI / 2, false);
  hole.lineTo(2.63, 0.06);
  outer.holes.push(hole);
  const beltGeo = new THREE.ExtrudeGeometry(outer, { depth: BELT_W, bevelEnabled: false, curveSegments: 6 });
  beltGeo.translate(0, 0, zs - BELT_W / 2);
  const belt = mesh(beltGeo, steelMat, 'track_' + side);
  vehicle.add(belt);
  // visible track links
  const linkGeo = new THREE.BoxGeometry(0.17, 0.07, BELT_W + 0.04);
  const NL = 30;
  for (let i = 0; i < NL; i++) {
    const s = (i / NL) * 2 * (2 * 2.63 + Math.PI * 0.36);
    let px: number, py: number, rot = 0;
    if (s < 5.26) { px = -2.63 + s; py = -0.015; }
    else if (s < 5.26 + Math.PI * 0.36) { const a = -Math.PI / 2 + (s - 5.26) / 0.36; px = 2.63 + 0.375 * Math.cos(a); py = 0.36 + 0.375 * Math.sin(a); rot = a + Math.PI / 2; }
    else if (s < 5.26 + Math.PI * 0.36 + 5.26) { px = 2.63 - (s - 5.26 - Math.PI * 0.36); py = 0.735; }
    else { const a = Math.PI / 2 + (s - 5.26 - Math.PI * 0.36 - 5.26) / 0.36; px = -2.63 + 0.375 * Math.cos(a); py = 0.36 + 0.375 * Math.sin(a); rot = a + Math.PI / 2; }
    const link = mesh(linkGeo, steelMat);
    link.position.set(px, py, zs); link.rotation.z = rot;
    vehicle.add(link);
  }
}

// trim vane at the nose (folded on land, raised while swimming)
const trimVane = new THREE.Group();
trimVane.name = 'trim_vane';
trimVane.position.set(2.02, 1.60, 0);
{
  const vg = new THREE.BoxGeometry(1.15, 0.06, 1.72);
  vg.translate(0.575, 0, 0);
  trimVane.add(mesh(vg, paintDarkMat));
  const rg = new THREE.BoxGeometry(1.0, 0.08, 1.76);
  rg.translate(0.30, 0.055, 0);
  trimVane.add(mesh(rg, paintMat));
}
trimVane.rotation.z = -0.61;
vehicle.add(trimVane);

// wake: bow wave, foam trail, churned track water, spray
function makeFoamTex(seed: number): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = 256; c.height = 256;
  const ctx = c.getContext('2d')!;
  const r = makeRng(seed);
  for (let i = 0; i < 230; i++) {
    const x = r() * 256, y = r() * 256, rad = 10 + r() * 24;
    const g = ctx.createRadialGradient(x, y, 0, x, y, rad);
    const a = 0.35 + r() * 0.5;
    g.addColorStop(0, `rgba(240,246,244,${a})`);
    g.addColorStop(1, 'rgba(240,246,244,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, rad, 0, 6.283); ctx.fill();
  }
  ctx.globalCompositeOperation = 'destination-in';
  const mask = ctx.createRadialGradient(128, 128, 55, 128, 128, 126);
  mask.addColorStop(0, 'rgba(0,0,0,1)');
  mask.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = mask;
  ctx.fillRect(0, 0, 256, 256);
  ctx.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
const bowTex = makeFoamTex(11), churnTex = makeFoamTex(22), trailTex = makeFoamTex(33);
bowTex.repeat.set(1, 1); churnTex.repeat.set(1.4, 1); trailTex.repeat.set(1.2, 1);
function foamMat(tex: THREE.Texture, opacity: number): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({
    map: tex, color: 0xe8efed, roughness: 1, metalness: 0, transparent: true, opacity, depthWrite: false,
  });
}
const wake = new THREE.Group();
wake.name = 'wake';
wake.visible = false;
{
  const flat = (w: number, h: number) => new THREE.PlaneGeometry(w, h).rotateX(-Math.PI / 2);
  // bow wave planes spreading from the nose
  for (const sgn of [-1, 1]) {
    const m = new THREE.Mesh(flat(5.0, 1.05), foamMat(bowTex, 0.9));
    m.position.set(0.8, 0.10, 1.25 * sgn);
    m.rotation.y = 0.36 * sgn;
    m.renderOrder = 2;
    wake.add(m);
  }
  // churned water behind the tracks
  for (const sgn of [-1, 1]) {
    const m = new THREE.Mesh(flat(3.8, 1.3), foamMat(churnTex, 0.9));
    m.position.set(-3.1, 0.11, 1.21 * sgn);
    m.renderOrder = 2;
    wake.add(m);
  }
  // prop wash behind the stern
  const wash = new THREE.Mesh(flat(2.8, 2.6), foamMat(churnTex, 0.85));
  wash.position.set(-3.7, 0.12, 0);
  wash.renderOrder = 2;
  wake.add(wash);
  // long foam trail
  const trail = new THREE.Mesh(flat(11, 6.5), foamMat(trailTex, 0.65));
  trail.position.set(-8.5, 0.075, 0);
  trail.renderOrder = 1;
  wake.add(trail);
  // spray
  const NP = 90;
  const pg = new THREE.BufferGeometry();
  pg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NP * 3), 3));
  const spray = new THREE.Points(pg, new THREE.PointsMaterial({
    color: 0xdde7e5, size: 0.075, transparent: true, opacity: 0.65, depthWrite: false, sizeAttenuation: true,
  }));
  spray.name = 'spray';
  spray.frustumCulled = false;
  spray.renderOrder = 3;
  wake.add(spray);
  (wake as any).userData.NP = NP;
}
scene.add(wake);

// ---------- physics ----------
const FIXED = 1 / 120;
const G = 9.81, RHO = 1000;
const V_LAND = 65 / 3.6, V_WATER = 7 / 3.6, A_LAND = 3.2, A_WATER = 1.6;
const B_LAND = 3.0 / (V_LAND * V_LAND), B_WATER = (A_WATER - 0.1 * V_WATER) / (V_WATER * V_WATER);
const K_GND = 3.0e6, C_GND = 9.0e4;

interface ResetOpts { x?: number; y?: number; z?: number; heading?: number; pitch?: number; roll?: number; mass?: number; waves?: boolean; autopilot?: boolean; }
interface GameState { t: number; x: number; y: number; z: number; heading: number; pitch: number; roll: number; vx: number; vy: number; vz: number; mass: number; submergedVolume: number; afloat: boolean; wheelAngle: number; }

const sim: GameState = { t: 0, x: -55, y: 2, z: 0, heading: 0, pitch: 0, roll: 0, vx: 0, vy: 0, vz: 0, mass: 13200, submergedVolume: 0, afloat: false, wheelAngle: 0 };
let omegaX = 0, omegaY = 0, omegaZ = 0;
let throttle = 0, steer = 0, autopilot = true, wavesOn = true, autopilotDone = false;
let acc = 0, steps = 0, contacts = 0;

// buoyancy cells
const NX = 12, NY = 6, NZ = 6, NC = NX * NY * NZ;
const cdx = HL / NX, cdy = HH / NY, cdz = HW / NZ;
const cellX = new Float64Array(NC), cellY = new Float64Array(NC), cellZ = new Float64Array(NC), cellV = new Float64Array(NC);
for (let ix = 0, k = 0; ix < NX; ix++) for (let iy = 0; iy < NY; iy++) for (let iz = 0; iz < NZ; iz++, k++) {
  cellX[k] = -HX + cdx * (ix + 0.5);
  cellY[k] = HULL_BOTTOM + cdy * (iy + 0.5);
  cellZ[k] = -HZ + cdz * (iz + 0.5);
  cellV[k] = cdx * cdy * cdz;
}

// ground contact points under the two tracks
const CPX = [-2.6, -0.87, 0.87, 2.6], NPC = 8;
const cpX = new Float64Array(NPC), cpZ = new Float64Array(NPC);
for (let i = 0; i < 4; i++) { cpX[i] = CPX[i]; cpZ[i] = -TRACK_Z; cpX[i + 4] = CPX[i]; cpZ[i + 4] = TRACK_Z; }

function clamp(v: number, lo: number, hi: number): number { return v < lo ? lo : v > hi ? hi : v; }

function waveHeight(x: number, z: number, t: number): number {
  if (!wavesOn) return 0;
  return 0.018 * Math.sin(0.9 * x - 1.1 * t) + 0.014 * Math.sin(0.7 * z - 1.3 * t) + 0.010 * Math.sin(1.5 * x + 1.1 * z - 2.1 * t);
}

interface ForceResult { fx: number; fy: number; fz: number; tx: number; ty: number; tz: number; subVol: number; contacts: number; }

function computeForces(): ForceResult {
  const m = sim.mass;
  const ch = Math.cos(sim.heading), sh = Math.sin(sim.heading);
  const cp = Math.cos(sim.pitch), sp = Math.sin(sim.pitch);
  const cr = Math.cos(sim.roll), sr = Math.sin(sim.roll);
  // R = Ry(heading) * Rz(pitch) * Rx(roll)
  const r00 = ch * cp, r01 = -ch * sp * cr + sh * sr, r02 = ch * sp * sr + sh * cr;
  const r10 = sp, r11 = cp * cr, r12 = -cp * sr;
  const r20 = -sh * cp, r21 = sh * sp * cr + ch * sr, r22 = -sh * sp * sr + ch * cr;

  let fx = 0, fy = -m * G, fz = 0, tx = 0, ty = 0, tz = 0;
  let subVol = 0;
  const t = sim.t;

  // buoyancy cells
  const hy = 0.5 * (Math.abs(r10) * cdx + Math.abs(r11) * cdy + Math.abs(r12) * cdz);
  for (let k = 0; k < NC; k++) {
    const lx = cellX[k], ly = cellY[k], lz = cellZ[k];
    const ox = r00 * lx + r01 * ly + r02 * lz;
    const oy = r10 * lx + r11 * ly + r12 * lz;
    const oz = r20 * lx + r21 * ly + r22 * lz;
    const wy = sim.y + oy;
    const lo = wy - hy, hi = wy + hy;
    let frac: number;
    if (hi <= -0.06) {
      frac = 1; // fully under the calm water level
    } else if (lo >= 0.06) {
      continue; // fully above any wave crest
    } else {
      const wh = waveHeight(sim.x + ox, sim.z + oz, t);
      if (hi <= wh) frac = 1;
      else if (lo >= wh) continue;
      else frac = clamp((wh - lo) / (2 * hy), 0, 1);
    }
    if (frac <= 0) continue;
    const f = RHO * G * cellV[k] * frac;
    subVol += cellV[k] * frac;
    fy += f;
    tx += -oz * f;
    tz += ox * f;
  }

  // hull damping (heave and rotation)
  const ms = m / 13200;
  fy -= 22000 * ms * sim.vy;
  const wbx = r00 * omegaX + r10 * omegaY + r20 * omegaZ;
  const wby = r01 * omegaX + r11 * omegaY + r21 * omegaZ;
  const wbz = r02 * omegaX + r12 * omegaY + r22 * omegaZ;
  const dr = 42000 * ms * wbx, dy = 40000 * ms * wby, dp = 260000 * ms * wbz;
  tx -= dr * r00 + dy * r01 + dp * r02;
  ty -= dr * r10 + dy * r11 + dp * r12;
  tz -= dr * r20 + dy * r21 + dp * r22;

  // ground contact springs/dampers
  let nContacts = 0;
  const e = 0.05;
  for (let i = 0; i < NPC; i++) {
    const lx = cpX[i], lz = cpZ[i];
    const ox = r00 * lx + r02 * lz;
    const oy = r10 * lx + r12 * lz;
    const oz = r20 * lx + r22 * lz;
    const wx = sim.x + ox, wy = sim.y + oy, wz = sim.z + oz;
    const gh = groundHeight(wx, wz);
    const pen = gh - wy;
    if (pen <= 0) continue;
    nContacts++;
    const gx = (groundHeight(wx + e, wz) - groundHeight(wx - e, wz)) / (2 * e);
    const gz = (groundHeight(wx, wz + e) - groundHeight(wx, wz - e)) / (2 * e);
    let nx = -gx, ny = 1, nz = -gz;
    const nl = Math.sqrt(nx * nx + ny * ny + nz * nz);
    nx /= nl; ny /= nl; nz /= nl;
    const vpx = sim.vx + (omegaY * oz - omegaZ * oy);
    const vpy = sim.vy + (omegaZ * ox - omegaX * oz);
    const vpz = sim.vz + (omegaX * oy - omegaY * ox);
    const vn = vpx * nx + vpy * ny + vpz * nz;
    let N = K_GND * pen * ny - C_GND * vn;
    if (N < 0) N = 0;
    const fxn = N * nx, fyn = N * ny, fzn = N * nz;
    fx += fxn; fy += fyn; fz += fzn;
    tx += oy * fzn - oz * fyn;
    ty += oz * fxn - ox * fzn;
    tz += ox * fyn - oy * fxn;
  }
  contacts = nContacts;

  // propulsion and drag
  const wetFrac = clamp(subVol / HVOL, 0, 1);
  const w = clamp((wetFrac - 0.2) / 0.3, 0, 1); // 0 land mode, 1 water mode
  const speed = Math.sqrt(sim.vx * sim.vx + sim.vz * sim.vz);
  if (speed > 1e-6) {
    const lin = 0.1 * w + 0.2 * (1 - w) * Math.min(1, speed / 0.2);
    const quad = (B_LAND * (1 - w) + B_WATER * w) * speed * speed;
    const fmag = m * (lin + quad) / speed;
    fx -= fmag * sim.vx;
    fz -= fmag * sim.vz;
  }

  // lateral grip when on tracks
  if (nContacts > 0) {
    const latX = sh, latZ = ch; // horizontal right vector
    const vLat = sim.vx * latX + sim.vz * latZ;
    const grip = m * 5.0 * (nContacts / NPC) * (1 - w);
    fx -= grip * vLat * latX;
    fz -= grip * vLat * latZ;
  }

  // track thrust, differential for steering
  const thrL = clamp(throttle + steer * 0.4, -1, 1);
  const thrR = clamp(throttle - steer * 0.4, -1, 1);
  const fwdX = ch, fwdZ = -sh;
  const wSpeedFwd = sim.vx * fwdX + sim.vz * fwdZ;
  for (let tr = 0; tr < 2; tr++) {
    const zSide = tr === 0 ? -TRACK_Z : TRACK_Z;
    const thrT = tr === 0 ? thrL : thrR;
    let cnt = 0;
    for (let i = 0; i < NPC; i++) {
      const isRight = i >= 4;
      if ((tr === 1) === isRight) {
        const lx = cpX[i], lz = cpZ[i];
        const ox = r00 * lx + r02 * lz, oy = r10 * lx + r12 * lz, oz = r20 * lx + r22 * lz;
        if (groundHeight(sim.x + ox, sim.z + oz) - (sim.y + oy) > 0) {
          cnt++;
          // thrust applied at contact point
          const f = thrT * m * A_LAND * (1 - w) / 8;
          const fxf = f * fwdX, fzf = f * fwdZ;
          fx += fxf; fz += fzf;
          ty += oz * fxf - ox * fzf;
        }
      }
    }
    // water jet through the tracks
    if (w > 0) {
      const f = thrT * m * A_WATER * w * 0.5;
      const ox = r02 * zSide, oz = r22 * zSide;
      const fxf = f * fwdX, fzf = f * fwdZ;
      fx += fxf; fz += fzf;
      ty += oz * fxf - ox * fzf;
    }
    void cnt; void wSpeedFwd;
  }

  const afloat = nContacts === 0 && subVol > 0.1 && m <= RHO * HVOL + 1;
  sim.submergedVolume = subVol;
  sim.afloat = afloat;
  return { fx, fy, fz, tx, ty, tz, subVol, contacts: nContacts };
}

function autopilotControl(): void {
  const ch = Math.cos(sim.heading), sh = Math.sin(sim.heading);
  const vf = sim.vx * ch - sim.vz * sh;
  const remaining = 60 - sim.x;
  if (remaining > 0.1) {
    const vTarget = Math.min(6.5, Math.sqrt(Math.max(0, 2 * 1.8 * (remaining - 0.1))));
    throttle = clamp(2.5 * (vTarget - vf), -1, 1);
    const desiredHeading = Math.atan2(sim.z, Math.max(0.5, remaining));
    steer = clamp(2.0 * (sim.heading - desiredHeading), -1, 1);
    autopilotDone = false;
  } else {
    throttle = clamp(-3.0 * vf, -1, 1);
    steer = clamp(2.0 * sim.heading, -1, 1);
    if (Math.abs(vf) < 0.03 && Math.abs(sim.heading) < 0.02) { autopilotDone = true; throttle = 0; steer = 0; }
  }
}

function stepFixed(): void {
  const m = sim.mass;
  if (autopilot) autopilotControl();
  const F = computeForces();
  sim.vx += (F.fx / m) * FIXED;
  sim.vy += (F.fy / m) * FIXED;
  sim.vz += (F.fz / m) * FIXED;
  sim.x += sim.vx * FIXED;
  sim.y += sim.vy * FIXED;
  sim.z += sim.vz * FIXED;

  // attitude from angles
  const ch = Math.cos(sim.heading), sh = Math.sin(sim.heading);
  const cp = Math.cos(sim.pitch), sp = Math.sin(sim.pitch);
  const cr = Math.cos(sim.roll), sr = Math.sin(sim.roll);
  const r00 = ch * cp, r01 = -ch * sp * cr + sh * sr, r02 = ch * sp * sr + sh * cr;
  const r10 = sp, r11 = cp * cr, r12 = -cp * sr;
  const r20 = -sh * cp, r21 = sh * sp * cr + ch * sr, r22 = -sh * sp * sr + ch * cr;

  const Iroll = 0.9336 * m, Iyaw = 4.506 * m, Ipitch = 4.0 * m;
  const tbx = r00 * F.tx + r10 * F.ty + r20 * F.tz;
  const tby = r01 * F.tx + r11 * F.ty + r21 * F.tz;
  const tbz = r02 * F.tx + r12 * F.ty + r22 * F.tz;
  const abx = tbx / Iroll, aby = tby / Iyaw, abz = tbz / Ipitch;
  omegaX += (r00 * abx + r01 * aby + r02 * abz) * FIXED;
  omegaY += (r10 * abx + r11 * aby + r12 * abz) * FIXED;
  omegaZ += (r20 * abx + r21 * aby + r22 * abz) * FIXED;

  sim.heading += omegaY * FIXED;
  sim.pitch += (omegaX * sh + omegaZ * ch) * FIXED;
  sim.roll += (omegaX * ch * cp + omegaY * sp - omegaZ * sh * cp) * FIXED;

  const vf = sim.vx * Math.cos(sim.heading) - sim.vz * Math.sin(sim.heading);
  sim.wheelAngle += vf * FIXED / 0.3;
  steps++;
  sim.t = steps * FIXED;
  acc = 0;
}

function syncVisuals(): void {
  vehicle.position.set(sim.x, sim.y, sim.z);
  vehicle.rotation.set(sim.roll, sim.heading, sim.pitch, 'YZX');
  for (let i = 0; i < 6; i++) {
    const wl = vehicle.getObjectByName('wheel_L' + (i + 1));
    const wr = vehicle.getObjectByName('wheel_R' + (i + 1));
    if (wl) wl.rotation.z = -sim.wheelAngle;
    if (wr) wr.rotation.z = -sim.wheelAngle;
  }
  for (const n of ['sprocket_L', 'sprocket_R', 'idler_L', 'idler_R']) {
    const o = vehicle.getObjectByName(n);
    if (o) o.rotation.z = -sim.wheelAngle * 1.1;
  }
  waterMat.uniforms.uTime.value = sim.t;
  // wet paint while swimming, dry on land
  const wet = sim.afloat;
  const rough = wet ? 0.40 : 0.88;
  hullMat.roughness = rough; paintMat.roughness = rough;
  const tint = wet ? 0.80 : 1.0;
  hullMat.color.setScalar(tint); paintMat.color.setScalar(tint);
  trimVane.rotation.z = wet ? 1.02 : -0.61;
  bowTex.offset.set(sim.t * 0.35 % 1, Math.sin(sim.t * 0.7) * 0.15);
  churnTex.offset.set(-sim.t * 0.9 % 1, sim.t * 0.4 % 1);
  trailTex.offset.set(sim.t * 0.28 % 1, 0);
  const swimming = sim.afloat && sim.submergedVolume > 0.5 && (Math.abs(sim.vx) + Math.abs(sim.vz)) > 0.02;
  wake.position.set(sim.x, 0.03 + waveHeight(sim.x, sim.z, sim.t), sim.z);
  wake.rotation.y = sim.heading;
  wake.visible = swimming;
  if (swimming) {
    const spray = wake.getObjectByName('spray') as THREE.Points;
    const p = spray.geometry.attributes.position as THREE.BufferAttribute;
    const NP = (wake as any).userData.NP as number;
    const speed = Math.hypot(sim.vx, sim.vz);
    for (let i = 0; i < NP; i++) {
      let q = (sim.t * (0.5 + speed * 0.35) + i * 0.137) % 1;
      if (q < 0) q += 1;
      const sgn = i % 2 === 0 ? -1 : 1;
      const bx = 2.2 - (i % 4) * 0.5;
      const x = bx - q * (3.2 + (i % 3) * 0.8);
      const y = 0.08 + 1.1 * 4 * q * (1 - q) * (0.55 + 0.45 * Math.sin(i * 2.3));
      const z = sgn * (0.8 + 0.5 * Math.sin(i * 1.9)) + 0.22 * Math.sin(i * 3.1 + q * 7);
      p.setXYZ(i, x, y, z);
    }
    p.needsUpdate = true;
  }
  updateCamera();
}

function updateCamera(): void {
  const ch = Math.cos(sim.heading), sh = Math.sin(sim.heading);
  const ox = -0.8, oy = 2.8, oz = 10.8;
  const cx = sim.x + ox * ch + oz * sh;
  const cz = sim.z - ox * sh + oz * ch;
  const cy = Math.max(sim.y + oy, groundHeight(cx, cz) + 1.0, 1.2);
  camera.position.set(cx, cy, cz);
  camera.lookAt(sim.x + 0.2, sim.y + 1.1, sim.z);
  sun.position.set(sim.x + 60, 90, sim.z + 40);
  sun.target.position.set(sim.x, sim.y, sim.z);
  sun.target.updateMatrixWorld();
}

function reset(o: ResetOpts = {}): void {
  sim.t = 0; steps = 0; acc = 0;
  sim.vx = 0; sim.vy = 0; sim.vz = 0;
  omegaX = 0; omegaY = 0; omegaZ = 0;
  sim.x = o.x ?? -55; sim.z = o.z ?? 0;
  sim.heading = o.heading ?? 0; sim.pitch = o.pitch ?? 0; sim.roll = o.roll ?? 0;
  sim.mass = o.mass ?? 13200;
  wavesOn = o.waves ?? true;
  autopilot = o.autopilot ?? true;
  autopilotDone = false;
  doneAt = -1;
  throttle = 0; steer = 0;
  sim.wheelAngle = 0;
  const d = (sim.mass / RHO) / (HL * HW); // draught of the hull box at rest
  const restY = -(d + HULL_BOTTOM);
  sim.y = o.y !== undefined ? o.y : Math.max(groundHeight(sim.x, sim.z), restY);
  computeForces();
  syncVisuals();
}

const api = {
  paused: false,
  vehicle,
  reset,
  control(c: { throttle?: number; steer?: number }): void {
    if (c.throttle !== undefined) throttle = clamp(c.throttle, -1, 1);
    if (c.steer !== undefined) steer = clamp(c.steer, -1, 1);
  },
  step(dt: number): void {
    if (!(dt > 0)) return;
    acc += dt;
    let n = Math.floor((acc + 1e-9) / FIXED);
    if (n > 7200) n = 7200;
    for (let i = 0; i < n; i++) stepFixed();
    acc -= n * FIXED;
    if (acc < 0) acc = 0;
    syncVisuals();
  },
  state(): GameState { return { ...sim, t: steps * FIXED + acc }; },
  groundHeight,
};
(window as any).__game = api;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// HUD line: speed, draught, afloat or on tracks
const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;left:14px;bottom:12px;font:600 14px/1.4 ui-monospace,monospace;color:#eef6ff;background:rgba(12,24,34,0.55);padding:6px 10px;border-radius:6px;pointer-events:none;text-shadow:0 1px 2px rgba(0,0,0,0.6);';
document.body.appendChild(hud);
function updateHud(): void {
  const kmh = Math.hypot(sim.vx, sim.vz) * 3.6;
  const draught = sim.submergedVolume / (HL * HW);
  hud.textContent = `speed ${kmh.toFixed(1)} km/h | draught ${draught.toFixed(2)} m | ${sim.afloat ? 'afloat' : 'on tracks'}`;
}

// keys: W A S D take over from the autopilot, R restarts
const held = new Set<string>();
function applyKeys(): void {
  throttle = (held.has('w') ? 1 : 0) - (held.has('s') ? 1 : 0);
  steer = (held.has('d') ? 1 : 0) - (held.has('a') ? 1 : 0);
}
window.addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  if (k === 'r') { reset(); return; }
  if (k === 'w' || k === 'a' || k === 's' || k === 'd') {
    held.add(k); autopilot = false; applyKeys();
  }
});
window.addEventListener('keyup', (e) => {
  const k = e.key.toLowerCase();
  if (held.delete(k)) applyKeys();
});

let doneAt = -1;
api.reset();
syncVisuals();
updateHud();

let last = performance.now();
let firstFrame = true;
renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dt = Math.min((now - last) / 1000, 0.1);
  last = now;
  if (!api.paused) api.step(dt);
  // restart the crossing a few seconds after the autopilot finishes (never inside step)
  if (autopilot && autopilotDone) {
    if (doneAt < 0) doneAt = sim.t;
    else if (sim.t - doneAt > 5) { reset(); doneAt = -1; }
  } else {
    doneAt = -1;
  }
  updateHud();
  renderer.render(scene, camera);
  if (firstFrame) { firstFrame = false; (window as any).__ready = true; }
});

```