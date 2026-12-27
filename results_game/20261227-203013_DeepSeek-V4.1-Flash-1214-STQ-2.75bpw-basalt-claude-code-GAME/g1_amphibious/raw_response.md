```ts
import * as THREE from 'three';

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------
const G = 9.81;
const RHO = 1000;
const DT = 1 / 120;

const VEH_MASS = 13200;
const VEH_LEN = 6.74;
const VEH_WID = 2.94;
const HULL_BOTTOM = 0.37;
const HULL_VOL = 18;
const HULL_H = HULL_VOL / (VEH_LEN * VEH_WID);

function clamp(v: number, a: number, b: number): number {
  return v < a ? a : v > b ? b : v;
}
function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}
function smoothstep(a: number, b: number, x: number): number {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

// ---------------------------------------------------------------------------
// World functions
// ---------------------------------------------------------------------------
function groundHeight(x: number, z: number): number {
  void z;
  const ax = Math.abs(x);
  if (ax <= 12) return -4;
  if (ax >= 45) return 2;
  return -4 + (6 * (ax - 12)) / 33;
}

let wavesOn = true;
function waveY(x: number, z: number, t: number): number {
  if (!wavesOn) return 0;
  return (
    0.018 * Math.sin(0.45 * x + 0.18 * z + 1.3 * t) +
    0.012 * Math.sin(-0.32 * x + 0.5 * z + 1.9 * t + 1.0) +
    0.008 * Math.sin(0.8 * x - 0.7 * z + 2.6 * t + 2.1)
  );
}

// ---------------------------------------------------------------------------
// Renderer / scene / camera / lights
// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.95;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fc1d8);
scene.fog = new THREE.Fog(0xb8ccd6, 110, 430);

const sunDir = new THREE.Vector3(-0.48, 0.72, 0.50).normalize();
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { sunDir: { value: sunDir } },
  vertexShader: 'varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: [
    'varying vec3 vDir; uniform vec3 sunDir;',
    'void main(){',
    '  vec3 d = normalize(vDir);',
    '  float h = clamp(d.y, 0.0, 1.0);',
    '  vec3 zen = vec3(0.10, 0.28, 0.62);',
    '  vec3 hor = vec3(0.66, 0.76, 0.80);',
    '  vec3 col = mix(hor, zen, pow(h, 0.55));',
    '  float sd = max(dot(d, sunDir), 0.0);',
    '  col += vec3(1.0, 0.88, 0.68) * pow(sd, 1200.0) * 8.0;',
    '  col += vec3(1.0, 0.82, 0.60) * pow(sd, 10.0) * 0.22;',
    '  if (d.y < 0.0) col = mix(hor, vec3(0.26, 0.32, 0.24), clamp(-d.y * 4.0, 0.0, 1.0));',
    '  gl_FragColor = vec4(col, 1.0);',
    '  #include <tonemapping_fragment>',
    '  #include <colorspace_fragment>',
    '}',
  ].join('\n'),
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(720, 32, 16), skyMat);
sky.frustumCulled = false;
scene.add(sky);
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
envScene.add(new THREE.Mesh(new THREE.SphereGeometry(50, 24, 12), skyMat));
const envSun = new THREE.Mesh(new THREE.SphereGeometry(3, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffffff }));
envSun.material.color.setRGB(9, 8, 6);
envSun.position.copy(sunDir).multiplyScalar(40);
envScene.add(envSun);
scene.environment = pmrem.fromScene(envScene, 0.04, 0.1, 200).texture;
pmrem.dispose();


const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1200);
camera.position.set(-62, 6.5, 9.5);
camera.lookAt(-55, 3, 0);

const hemi = new THREE.HemisphereLight(0xbdd7ee, 0x4a5a3a, 0.55);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff1dc, 2.6);
sun.position.copy(sunDir).multiplyScalar(70);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -28;
sun.shadow.camera.right = 28;
sun.shadow.camera.top = 28;
sun.shadow.camera.bottom = -28;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 180;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
scene.add(sun);
scene.add(sun.target);

// ---------------------------------------------------------------------------
// Procedural noise texture
// ---------------------------------------------------------------------------
function makeNoiseTexture(base: [number, number, number], amp: number, size: number, seed: number): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const ctx = c.getContext('2d')!;
  const img = ctx.createImageData(size, size);
  let st = seed >>> 0;
  const rnd = (): number => { st = (st * 1664525 + 1013904223) >>> 0; return st / 4294967296; };
  const n = 12;
  const grid: number[] = [];
  for (let i = 0; i < n * n; i++) grid.push(rnd());
  const g = (yy: number, xx: number): number => (((yy % n) + n) % n) * n + (((xx % n) + n) % n);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const gx = (x / size) * n, gy = (y / size) * n;
      const x0 = Math.floor(gx), y0 = Math.floor(gy);
      const fx = gx - x0, fy = gy - y0;
      const v = lerp(lerp(grid[g(y0, x0)], grid[g(y0, x0 + 1)], fx), lerp(grid[g(y0 + 1, x0)], grid[g(y0 + 1, x0 + 1)], fx), fy);
      const k = 1 + (v - 0.5) * amp + (rnd() - 0.5) * amp * 0.35;
      const o = (y * size + x) * 4;
      img.data[o] = clamp(base[0] * k, 0, 255);
      img.data[o + 1] = clamp(base[1] * k, 0, 255);
      img.data[o + 2] = clamp(base[2] * k, 0, 255);
      img.data[o + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function lcg(seed: number): () => number {
  let st = seed >>> 0;
  return (): number => { st = (st * 1664525 + 1013904223) >>> 0; return st / 4294967296; };
}

const noiseTex = makeNoiseTexture([208, 208, 208], 0.42, 128, 3);
const groundTex = makeNoiseTexture([214, 208, 196], 0.5, 256, 11);
groundTex.repeat.set(70, 70);

// ---------------------------------------------------------------------------
// Ground
// ---------------------------------------------------------------------------
function buildGround(): THREE.Mesh {
  const xs = 140, zs = 64;
  const xMin = -220, xMax = 220, zMin = -200, zMax = 200;
  const cols = xs + 1, rows = zs + 1;
  const n = cols * rows;
  const pos = new Float32Array(n * 3);
  const col = new Float32Array(n * 3);
  const uv = new Float32Array(n * 2);
  let p = 0, c = 0, u = 0;
  for (let j = 0; j < rows; j++) {
    const z = lerp(zMin, zMax, j / zs);
    for (let i = 0; i < cols; i++) {
      const x = lerp(xMin, xMax, i / xs);
      const h = groundHeight(x, z);
      pos[p++] = x; pos[p++] = h; pos[p++] = z;
      const vary = 0.86 + 0.14 * Math.sin(x * 0.37 + z * 0.21) * Math.sin(z * 0.13 - x * 0.07) + 0.08 * Math.sin(x * 1.7 + z * 1.1);
      const grass: number[] = [0.20 * vary, 0.31 * vary, 0.11 * vary];
      const mud: number[] = [0.27 * vary, 0.21 * vary, 0.13 * vary];
      const bed: number[] = [0.13, 0.15, 0.12];
      const gr = smoothstep(-0.4, 0.6, h);
      let r = lerp(mud[0], grass[0], gr), gg = lerp(mud[1], grass[1], gr), b = lerp(mud[2], grass[2], gr);
      const bd = smoothstep(-1.8, -0.25, h);
      r = lerp(bed[0], r, bd); gg = lerp(bed[1], gg, bd); b = lerp(bed[2], b, bd);
      col[c++] = r; col[c++] = gg; col[c++] = b;
      uv[u++] = x / 440 + 0.5; uv[u++] = z / 440 + 0.5;
    }
  }
  const idx: number[] = [];
  for (let j = 0; j < zs; j++) {
    for (let i = 0; i < xs; i++) {
      const a = j * cols + i, b = a + 1, d = a + cols, e = d + 1;
      idx.push(a, d, b, b, d, e);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, map: groundTex, roughness: 0.96, metalness: 0, envMapIntensity: 0.45 });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.receiveShadow = true;
  return mesh;
}
scene.add(buildGround());

// ---------------------------------------------------------------------------
// Water
// ---------------------------------------------------------------------------
const WCOLS = 61, WROWS = 121;
const waterGeo = new THREE.BufferGeometry();
{
  const n = WCOLS * WROWS;
  const pos = new Float32Array(n * 3);
  const col = new Float32Array(n * 3);
  const uv = new Float32Array(n * 2);
  let p = 0, c = 0, u = 0;
  for (let j = 0; j < WROWS; j++) {
    const z = lerp(-200, 200, j / (WROWS - 1));
    for (let i = 0; i < WCOLS; i++) {
      const x = lerp(-37.5, 37.5, i / (WCOLS - 1));
      pos[p++] = x; pos[p++] = 0; pos[p++] = z;
      const d = -groundHeight(x, z);
      const dd = smoothstep(0.15, 3.2, d);
      let r = lerp(0.16, 0.025, dd), g = lerp(0.21, 0.105, dd), b = lerp(0.15, 0.12, dd);
      const foam = 1 - smoothstep(0.05, 0.22, d);
      r = lerp(r, 0.72, foam); g = lerp(g, 0.76, foam); b = lerp(b, 0.74, foam);
      col[c++] = r; col[c++] = g; col[c++] = b;
      uv[u++] = x / 16; uv[u++] = z / 16;
    }
  }
  const idx: number[] = [];
  for (let j = 0; j < WROWS - 1; j++) {
    for (let i = 0; i < WCOLS - 1; i++) {
      const a = j * WCOLS + i, b = a + 1, d = a + WCOLS, e = d + 1;
      idx.push(a, d, b, b, d, e);
    }
  }
  waterGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  waterGeo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  waterGeo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  waterGeo.setIndex(idx);
  waterGeo.computeVertexNormals();
}
const waterMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.07, metalness: 0.0, envMapIntensity: 1.35 });
const water = new THREE.Mesh(waterGeo, waterMat);
water.receiveShadow = true;
scene.add(water);
function updateWater(t: number): void {
  const pos = waterGeo.attributes.position as THREE.BufferAttribute;
  const arr = pos.array as Float32Array;
  let p = 0;
  for (let j = 0; j < WROWS; j++) {
    const z = lerp(-200, 200, j / (WROWS - 1));
    for (let i = 0; i < WCOLS; i++) {
      const x = lerp(-37.5, 37.5, i / (WCOLS - 1));
      arr[p + 1] = waveY(x, z, t);
      p += 3;
    }
  }
  pos.needsUpdate = true;
  waterGeo.computeVertexNormals();
}

// ---------------------------------------------------------------------------
// Vehicle model
// ---------------------------------------------------------------------------
const vehicle = new THREE.Group();
vehicle.name = 'vehicle';
scene.add(vehicle);

const paintMap = makeNoiseTexture([210, 210, 206], 0.42, 128, 5);
const dryPaint = new THREE.Color(0x4e5732);
const wetPaint = new THREE.Color(0x343b22);
const hullMat = new THREE.MeshStandardMaterial({ color: dryPaint.clone(), map: paintMap, roughness: 0.68, metalness: 0.2, envMapIntensity: 0.9 });
const skirtMat = new THREE.MeshStandardMaterial({ color: 0x434c2c, map: paintMap, roughness: 0.72, metalness: 0.18, envMapIntensity: 0.9 });
const darkMetal = new THREE.MeshStandardMaterial({ color: 0x34382f, map: paintMap, roughness: 0.55, metalness: 0.65, envMapIntensity: 1.0 });
const trackMat = new THREE.MeshStandardMaterial({ color: 0x3d382d, map: paintMap, roughness: 0.82, metalness: 0.45, envMapIntensity: 0.8 });
const rubberMat = new THREE.MeshStandardMaterial({ color: 0x24241f, roughness: 0.92, metalness: 0.0 });
const mudMat = new THREE.MeshStandardMaterial({ color: 0x4a3d29, roughness: 0.96, metalness: 0.0 });
const grilleMat = new THREE.MeshStandardMaterial({ color: 0x262a26, roughness: 0.6, metalness: 0.55 });
const trimMat = new THREE.MeshStandardMaterial({ color: 0x4b5430, map: paintMap, roughness: 0.7, metalness: 0.2 });

function addMesh(parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, x: number, y: number, z: number, name?: string): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  if (name) m.name = name;
  parent.add(m);
  return m;
}
function addBox(parent: THREE.Object3D, w: number, h: number, d: number, mat: THREE.Material, x: number, y: number, z: number, name?: string): THREE.Mesh {
  return addMesh(parent, new THREE.BoxGeometry(w, h, d), mat, x, y, z, name);
}

// --- Hull group (watertight body, y 0.37..1.2785, x +-3.37, z +-1.45) ------
const hull = new THREE.Group();
hull.name = 'hull';
vehicle.add(hull);
const prof = new THREE.Shape();
prof.moveTo(-3.2, HULL_BOTTOM);
prof.lineTo(3.05, HULL_BOTTOM);
prof.lineTo(3.37, 0.62);
prof.lineTo(1.55, HULL_TOP);
prof.lineTo(-3.30, HULL_TOP);
prof.lineTo(-3.37, 0.62);
prof.closePath();
const hullGeo = new THREE.ExtrudeGeometry(prof, { depth: 2.22, bevelEnabled: false, curveSegments: 1 });
hullGeo.translate(0, 0, -1.11);
hullGeo.computeVertexNormals();
addMesh(hull, hullGeo, hullMat, 0, 0, 0);
// side skirts over the tracks
for (const sgn of [-1, 1]) {
  const z = sgn * 1.42;
  addBox(hull, 2.1, 0.42, 0.06, skirtMat, -1.85, 0.86, z);
  addBox(hull, 1.5, 0.42, 0.06, skirtMat, 0.12, 0.86, z);
  addBox(hull, 1.7, 0.42, 0.06, skirtMat, 1.8, 0.86, z);
  addBox(hull, 5.9, 0.16, 0.04, mudMat, -0.1, 0.44, sgn * 1.115);
}
// ribbed front plate
for (let i = 0; i < 4; i++) {
  const t = 0.2 + i * 0.19;
  const pxr = 1.55 + 1.82 * t + 0.34 * 0.022;
  const pyr = HULL_TOP - 0.6585 * t + 0.94 * 0.022;
  const rib = addBox(hull, 0.085, 0.032, 2.26, hullMat, pxr, pyr, 0);
  rib.rotation.z = Math.atan2(-0.6585, 1.82);
}
// hatches, grille, rear doors, headlights
addMesh(hull, new THREE.CylinderGeometry(0.27, 0.27, 0.05, 22), skirtMat, 0.95, HULL_TOP + 0.02, -0.5);
addMesh(hull, new THREE.CylinderGeometry(0.24, 0.24, 0.05, 22), skirtMat, -1.75, HULL_TOP + 0.02, 0.25);
addBox(hull, 0.9, 0.035, 1.7, grilleMat, -2.55, HULL_TOP + 0.014, 0);
for (let i = 0; i < 5; i++) addBox(hull, 0.05, 0.04, 1.6, darkMetal, -2.85 + i * 0.15, HULL_TOP + 0.035, 0);
addBox(hull, 0.05, 0.5, 0.62, skirtMat, -3.335, 0.9, -0.38);
addBox(hull, 0.05, 0.5, 0.62, skirtMat, -3.335, 0.9, 0.38);
addMesh(hull, new THREE.CylinderGeometry(0.09, 0.09, 0.12, 14), darkMetal, 3.05, 0.95, -0.62).rotation.z = Math.PI / 2;
addBox(hull, 0.06, 0.05, 0.3, grilleMat, -3.3, 1.22, 0);

// --- Trim vane (hinged at the nose, raised when swimming) ------------------
const trimVane = new THREE.Group();
trimVane.name = 'trim_vane';
trimVane.position.set(3.3, 0.66, 0);
const tvPlate = addBox(trimVane, 1.2, 0.045, 2.05, trimMat, 0.6, 0, 0);
tvPlate.castShadow = true;
for (let i = 0; i < 3; i++) addBox(trimVane, 0.04, 0.055, 2.05, trimMat, 0.25 + i * 0.35, 0.02, 0);
trimVane.rotation.z = 2.75;
vehicle.add(trimVane);

// --- Turret and gun --------------------------------------------------------
const turret = new THREE.Group();
turret.name = 'turret';
turret.position.set(-0.05, HULL_TOP, 0);
vehicle.add(turret);
addMesh(turret, new THREE.CylinderGeometry(0.30, 0.62, 0.44, 28), hullMat, 0, 0.22, 0);
addMesh(turret, new THREE.CylinderGeometry(0.21, 0.23, 0.10, 20), skirtMat, -0.18, 0.49, 0);
addMesh(turret, new THREE.CylinderGeometry(0.17, 0.17, 0.03, 18), skirtMat, -0.18, 0.555, 0);
addBox(turret, 0.22, 0.09, 0.2, darkMetal, 0.28, 0.47, 0);

const gun = new THREE.Group();
gun.name = 'gun_barrel';
gun.position.set(-0.05, 1.50, 0);
gun.rotation.z = 0.035;
const barrel = addMesh(gun, new THREE.CylinderGeometry(0.042, 0.05, 1.6, 14), darkMetal, 1.3, 0, 0);
barrel.rotation.z = -Math.PI / 2;
const sleeve = addMesh(gun, new THREE.CylinderGeometry(0.085, 0.1, 0.42, 16), darkMetal, 0.62, 0, 0);
sleeve.rotation.z = -Math.PI / 2;
vehicle.add(gun);

const antenna = addMesh(vehicle, new THREE.CylinderGeometry(0.007, 0.014, 0.95, 6), darkMetal, -0.47, HULL_TOP + 0.44 + 0.475, 0.15, 'antenna');
antenna.rotation.x = 0.06;
antenna.castShadow = false;

// --- Running gear ----------------------------------------------------------
function beltShape(outerR: number, innerR: number): THREE.Shape {
  const sh = new THREE.Shape();
  sh.moveTo(-2.8, 0.36 - outerR);
  sh.lineTo(2.8, 0.36 - outerR);
  sh.absarc(2.8, 0.36, outerR, -Math.PI / 2, Math.PI / 2, false);
  sh.lineTo(-2.8, 0.36 + outerR);
  sh.absarc(-2.8, 0.36, outerR, Math.PI / 2, (3 * Math.PI) / 2, false);
  const hole = new THREE.Path();
  hole.moveTo(-2.8, 0.36 - innerR);
  hole.lineTo(2.8, 0.36 - innerR);
  hole.absarc(2.8, 0.36, innerR, -Math.PI / 2, Math.PI / 2, false);
  hole.lineTo(-2.8, 0.36 + innerR);
  hole.absarc(-2.8, 0.36, innerR, Math.PI / 2, (3 * Math.PI) / 2, false);
  sh.holes.push(hole);
  return sh;
}
const beltGeo = new THREE.ExtrudeGeometry(beltShape(0.36, 0.28), { depth: 0.34, bevelEnabled: false, curveSegments: 10 });
beltGeo.translate(0, 0, -0.17);
const dummy = new THREE.Object3D();

function makeTrack(side: number, name: string): THREE.Group {
  const grp = new THREE.Group();
  grp.name = name;
  grp.position.set(0, 0, side * 1.3);
  addMesh(grp, beltGeo, trackMat, 0, 0, 0);
  const pts: { x: number; y: number; a: number }[] = [];
  for (let x = -2.72; x <= 2.721; x += 0.11) {
    pts.push({ x, y: 0.015, a: 0 });
    pts.push({ x, y: 0.705, a: 0 });
  }
  for (let k = 0; k <= 9; k++) {
    const a = -Math.PI / 2 + (k / 9) * Math.PI;
    pts.push({ x: 2.8 + Math.cos(a) * 0.345, y: 0.36 + Math.sin(a) * 0.345, a: a + Math.PI / 2 });
  }
  for (let k = 0; k <= 9; k++) {
    const a = Math.PI / 2 + (k / 9) * Math.PI;
    pts.push({ x: -2.8 + Math.cos(a) * 0.345, y: 0.36 + Math.sin(a) * 0.345, a: a + Math.PI / 2 });
  }
  const linkGeo = new THREE.BoxGeometry(0.075, 0.04, 0.36);
  const links = new THREE.InstancedMesh(linkGeo, trackMat, pts.length);
  for (let i = 0; i < pts.length; i++) {
    const q = pts[i];
    dummy.position.set(q.x, q.y, 0);
    dummy.rotation.set(0, 0, q.a);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    links.setMatrixAt(i, dummy.matrix);
  }
  links.castShadow = true;
  grp.add(links);
  vehicle.add(grp);
  return grp;
}
makeTrack(-1, 'track_L');
makeTrack(1, 'track_R');

function makeWheel(name: string, x: number, z: number, r: number, w: number): THREE.Group {
  const grp = new THREE.Group();
  grp.name = name;
  grp.position.set(x, 0.36, z);
  const tyre = addMesh(grp, new THREE.CylinderGeometry(r, r, w, 22), rubberMat, 0, 0, 0);
  tyre.rotation.x = Math.PI / 2;
  const hub = addMesh(grp, new THREE.CylinderGeometry(r * 0.46, r * 0.46, w + 0.025, 12), skirtMat, 0, 0, 0);
  hub.rotation.x = Math.PI / 2;
  for (let k = 0; k < 5; k++) {
    const a = (k / 5) * Math.PI * 2;
    addBox(grp, r * 0.18, r * 0.18, w + 0.04, darkMetal, Math.cos(a) * r * 0.24, Math.sin(a) * r * 0.24, 0).rotation.z = a;
  }
  vehicle.add(grp);
  return grp;
}
for (let i = 1; i <= 6; i++) {
  const x = 2.1 - (i - 1) * 0.84;
  makeWheel(`wheel_L${i}`, x, -1.3, 0.3, 0.22);
  makeWheel(`wheel_R${i}`, x, 1.3, 0.3, 0.22);
}
for (const sgn of [-1, 1]) {
  // front drive sprocket and rear idler
  for (const [x, r] of [[2.8, 0.27], [-2.8, 0.27]] as [number, number][]) {
    const spr = addMesh(vehicle, new THREE.CylinderGeometry(r, r, 0.2, 18), darkMetal, x, 0.36, sgn * 1.3);
    spr.rotation.x = Math.PI / 2;
    const hub = addMesh(vehicle, new THREE.CylinderGeometry(r * 0.5, r * 0.5, 0.24, 10), skirtMat, x, 0.36, sgn * 1.3);
    hub.rotation.x = Math.PI / 2;
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * Math.PI * 2;
      addBox(vehicle, 0.09, 0.06, 0.2, darkMetal, x + Math.cos(a) * (r + 0.02), 0.36 + Math.sin(a) * (r + 0.02), sgn * 1.3).rotation.z = a;
    }
  }
  for (const x of [-1.2, 0, 1.2]) {
    const rol = addMesh(vehicle, new THREE.CylinderGeometry(0.09, 0.09, 0.2, 12), darkMetal, x, 0.62, sgn * 1.24);
    rol.rotation.x = Math.PI / 2;
  }
}

// ---------------------------------------------------------------------------
// Wake (visible only while swimming and moving)
// ---------------------------------------------------------------------------
const wake = new THREE.Group();
wake.name = 'wake';
wake.visible = false;
scene.add(wake);
const wakeMat = new THREE.MeshBasicMaterial({ color: 0xdce6e4, transparent: true, opacity: 0.5, depthWrite: false });
const wakeGeo = new THREE.SphereGeometry(1, 14, 8);
interface WakePart { m: THREE.Mesh; sx: number; sy: number; sz: number; ph: number; }
const wakeParts: WakePart[] = [];
function addWake(x: number, z: number, sx: number, sy: number, sz: number, ph: number): void {
  const m = new THREE.Mesh(wakeGeo, wakeMat);
  m.position.set(x, 0.02, z);
  m.scale.set(sx, sy, sz);
  m.renderOrder = 2;
  wake.add(m);
  wakeParts.push({ m, sx, sy, sz, ph });
}
addWake(1.75, -1.2, 0.85, 0.05, 0.55, 0.0);
addWake(1.75, 1.2, 0.85, 0.05, 0.55, 1.3);
addWake(0.8, -1.45, 0.9, 0.05, 0.4, 2.1);
addWake(0.8, 1.45, 0.9, 0.05, 0.4, 3.3);
addWake(-2.0, -1.0, 1.5, 0.055, 0.5, 0.7);
addWake(-2.0, 1.0, 1.5, 0.055, 0.5, 1.9);
addWake(-3.6, -0.75, 1.7, 0.055, 0.65, 2.6);
addWake(-3.6, 0.75, 1.7, 0.055, 0.65, 4.0);
addWake(-5.4, 0, 2.4, 0.055, 0.9, 5.1);
addWake(-2.6, 0, 2.0, 0.07, 1.25, 0.3);

// ---------------------------------------------------------------------------
// Surroundings: trees, bushes, reeds
// ---------------------------------------------------------------------------
{
  const rnd = lcg(90210);
  const trunkGeo = new THREE.CylinderGeometry(0.15, 0.28, 3.4, 6);
  trunkGeo.translate(0, 1.7, 0);
  const coneGeo = new THREE.ConeGeometry(2.1, 6.4, 8);
  coneGeo.translate(0, 3.4 + 3.2, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4a3a28, roughness: 0.95 });
  const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, metalness: 0 });
  const N_TREES = 240;
  const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, N_TREES);
  const crowns = new THREE.InstancedMesh(coneGeo, leafMat, N_TREES);
  const cCol = new THREE.Color();
  for (let i = 0; i < N_TREES; i++) {
    const side = i % 2 === 0 ? 1 : -1;
    let x: number, z: number;
    if (i < 170) {
      x = side * (47 + rnd() * 130);
      z = -190 + rnd() * 380;
    } else {
      // far tree line along the edges of the map
      const edge = rnd();
      if (edge < 0.6) { x = side * (165 + rnd() * 40); z = -195 + rnd() * 390; }
      else { x = side * (50 + rnd() * 155); z = (rnd() < 0.5 ? -1 : 1) * (170 + rnd() * 25); }
    }
    const s = 0.65 + rnd() * 0.75;
    const y = groundHeight(x, z);
    dummy.position.set(x, y - 0.1, z);
    dummy.rotation.set(0, rnd() * 6.28, 0);
    dummy.scale.set(s, s * (0.85 + rnd() * 0.4), s);
    dummy.updateMatrix();
    trunks.setMatrixAt(i, dummy.matrix);
    crowns.setMatrixAt(i, dummy.matrix);
    const shade = 0.75 + rnd() * 0.45;
    cCol.setRGB(0.10 * shade, 0.19 * shade, 0.075 * shade);
    crowns.setColorAt(i, cCol);
  }
  trunks.castShadow = true;
  crowns.castShadow = true;
  crowns.instanceColor!.needsUpdate = true;
  scene.add(trunks);
  scene.add(crowns);

  const bushGeo = new THREE.IcosahedronGeometry(1, 1);
  bushGeo.scale(1.35, 0.85, 1.35);
  bushGeo.translate(0, 0.55, 0);
  const bushMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92 });
  const N_BUSH = 120;
  const bushes = new THREE.InstancedMesh(bushGeo, bushMat, N_BUSH);
  for (let i = 0; i < N_BUSH; i++) {
    const side = rnd() < 0.5 ? 1 : -1;
    const x = side * (40 + rnd() * 110);
    const z = -150 + rnd() * 300;
    const y = Math.max(groundHeight(x, z), 0.4);
    const s = 0.6 + rnd() * 1.0;
    dummy.position.set(x, y - 0.15, z);
    dummy.rotation.set(0, rnd() * 6.28, 0);
    dummy.scale.set(s, s * (0.7 + rnd() * 0.5), s);
    dummy.updateMatrix();
    bushes.setMatrixAt(i, dummy.matrix);
    const shade = 0.7 + rnd() * 0.5;
    cCol.setRGB(0.09 * shade, 0.17 * shade, 0.06 * shade);
    bushes.setColorAt(i, cCol);
  }
  bushes.castShadow = true;
  bushes.instanceColor!.needsUpdate = true;
  scene.add(bushes);

  const reedGeo = new THREE.ConeGeometry(0.04, 1.6, 4);
  reedGeo.translate(0, 0.8, 0);
  const reedMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  const N_REED = 380;
  const reeds = new THREE.InstancedMesh(reedGeo, reedMat, N_REED);
  for (let i = 0; i < N_REED; i++) {
    const side = i % 2 === 0 ? 1 : -1;
    const x = side * (32.4 + rnd() * 3.6);
    const z = -140 + rnd() * 280;
    const y = groundHeight(x, z);
    const s = 0.75 + rnd() * 0.6;
    dummy.position.set(x, y - 0.05, z);
    dummy.rotation.set((rnd() - 0.5) * 0.25, rnd() * 6.28, (rnd() - 0.5) * 0.25);
    dummy.scale.set(0.8 + rnd() * 0.6, s, 0.8 + rnd() * 0.6);
    dummy.updateMatrix();
    reeds.setMatrixAt(i, dummy.matrix);
    const shade = 0.75 + rnd() * 0.45;
    cCol.setRGB(0.36 * shade, 0.34 * shade, 0.15 * shade);
    reeds.setColorAt(i, cCol);
  }
  reeds.instanceColor!.needsUpdate = true;
  scene.add(reeds);
}

// ---------------------------------------------------------------------------
// Physics state
// ---------------------------------------------------------------------------
const VMAX = 65 / 3.6;
const I_COEF = { x: 0.861, y: 4.506, z: 3.927 };

let px = -55, py = 2, pz = 0;
let qx = 0, qy = 0, qz = 0, qw = 1;
let vx = 0, vy = 0, vz = 0;
let wx = 0, wy = 0, wz = 0; // body-frame angular velocity
let mass = VEH_MASS;
let simT = 0;
let fixedSteps = 0;
let acc = 0;
let throttle = 0;
let steer = 0;
let autopilot = true;
let autoDone = false;
let autoDoneWall = 0;
let autoInteg = 0;
let wheelAngle = 0;
let submerged = 0;
let afloat = false;
let touching = false;
let wetness = 0;
let curHeading = 0, curPitch = 0, curRoll = 0;

// Buoyancy cells over the hull box (local coordinates)
const NX = 14, NY = 6, NZ = 4;
const CELL_DX = VEH_LEN / NX;
const CELL_DY = HULL_H / NY;
const CELL_DZ = VEH_WID / NZ;
const CELL_VOL = HULL_VOL / (NX * NY * NZ);
const cellX = new Float32Array(NX * NY * NZ);
const cellY = new Float32Array(NX * NY * NZ);
const cellZ = new Float32Array(NX * NY * NZ);
for (let i = 0; i < NX; i++) {
  for (let j = 0; j < NY; j++) {
    for (let k = 0; k < NZ; k++) {
      const idx = (i * NY + j) * NZ + k;
      cellX[idx] = -VEH_LEN / 2 + (i + 0.5) * CELL_DX;
      cellY[idx] = HULL_BOTTOM + (j + 0.5) * CELL_DY;
      cellZ[idx] = -VEH_WID / 2 + (k + 0.5) * CELL_DZ;
    }
  }
}
const HULL_TOP = HULL_BOTTOM + HULL_H;

// Ground contact points: six per track
const contactX = [-3.05, -1.83, -0.61, 0.61, 1.83, 3.05];
const contactZ = [-1.3, 1.3];
const SPRING_K = 3.0e6;
const SPRING_C = 6.0e4;

function updateEuler(): void {
  const r00 = 1 - 2 * (qy * qy + qz * qz);
  const r10 = 2 * (qx * qy + qz * qw);
  const r11 = 1 - 2 * (qx * qx + qz * qz);
  const r12 = 2 * (qy * qz - qx * qw);
  const r20 = 2 * (qx * qz - qy * qw);
  curPitch = Math.asin(clamp(r10, -1, 1));
  curHeading = Math.atan2(-r20, r00);
  curRoll = Math.atan2(-r12, r11);
}

function setAttitude(h: number, p: number, r: number): void {
  const cy = Math.cos(h / 2), sy = Math.sin(h / 2);
  const cp = Math.cos(p / 2), sp = Math.sin(p / 2);
  const cr = Math.cos(r / 2), sr = Math.sin(r / 2);
  // q = qY(h) * qZ(p) * qX(r)
  const ix = cp * sr, iy = sp * sr, iz = sp * cr, iw = cp * cr;
  qx = cy * ix + sy * iz;
  qy = cy * iy + sy * iw;
  qz = cy * iz - sy * ix;
  qw = cy * iw - sy * iy;
  const n = Math.hypot(qx, qy, qz, qw) || 1;
  qx /= n; qy /= n; qz /= n; qw /= n;
  updateEuler();
}

function computeSubmerged(): number {
  const r01 = 2 * (qx * qy - qz * qw), r02 = 2 * (qx * qz + qy * qw);
  const r11 = 1 - 2 * (qx * qx + qz * qz), r12 = 2 * (qy * qz - qx * qw);
  const r21 = 2 * (qy * qz + qx * qw), r22 = 1 - 2 * (qx * qx + qy * qy);
  let vol = 0;
  for (let i = 0; i < cellX.length; i++) {
    const lx = cellX[i], ly = cellY[i], lz = cellZ[i];
    const wy2 = py + r01 * lx + r11 * ly + r12 * lz;
    const wz2 = pz + r21 * lx + r22 * lz;
    const wx2 = px + (1 - 2 * (qy * qy + qz * qz)) * lx + r02 * lz;
    const hw = waveY(wx2, wz2, simT);
    const f = clamp((hw - wy2) / CELL_DY + 0.5, 0, 1);
    vol += f * CELL_VOL;
  }
  return vol;
}

function substep(): void {
  const r00 = 1 - 2 * (qy * qy + qz * qz), r01 = 2 * (qx * qy - qz * qw), r02 = 2 * (qx * qz + qy * qw);
  const r10 = 2 * (qx * qy + qz * qw), r11 = 1 - 2 * (qx * qx + qz * qz), r12 = 2 * (qy * qz - qx * qw);
  const r20 = 2 * (qx * qz - qy * qw), r21 = 2 * (qy * qz + qx * qw), r22 = 1 - 2 * (qx * qx + qy * qy);
  const fwdX = r00, fwdY = r10, fwdZ = r20;
  const rgtX = r02, rgtY = r12, rgtZ = r22;

  const v_f = vx * fwdX + vy * fwdY + vz * fwdZ;
  const v_lat = vx * rgtX + vy * rgtY + vz * rgtZ;

  let Fx = 0, Fy = -mass * G, Fz = 0;
  let tx = 0, ty = 0, tz = 0;

  // --- Buoyancy -------------------------------------------------------------
  const cyLocal = HULL_BOTTOM + HULL_H * 0.5;
  const cyWorld = py + r11 * cyLocal;
  const yExt = Math.abs(r10) * (VEH_LEN / 2) + Math.abs(r11) * (HULL_H / 2) + Math.abs(r12) * (VEH_WID / 2) + 0.06;
  if (cyWorld - yExt > 0.05) {
    submerged = 0;
  } else if (cyWorld + yExt < -0.05) {
    submerged = HULL_VOL;
    const Fb = RHO * G * HULL_VOL;
    const fbX = r10 * Fb, fbY = r11 * Fb, fbZ = r12 * Fb;
    Fy += Fb;
    tx = cyLocal * fbZ;
    ty = 0;
    tz = -cyLocal * fbX;
  } else {
    let vol = 0;
    for (let i = 0; i < cellX.length; i++) {
      const lx = cellX[i], ly = cellY[i], lz = cellZ[i];
      const wx2 = px + r00 * lx + r01 * ly + r02 * lz;
      const wy2 = py + r10 * lx + r11 * ly + r12 * lz;
      const wz2 = pz + r20 * lx + r21 * ly + r22 * lz;
      const hw = waveY(wx2, wz2, simT);
      const f = clamp((hw - wy2) / CELL_DY + 0.5, 0, 1);
      if (f <= 0) continue;
      vol += f * CELL_VOL;
      const Fb = f * CELL_VOL * RHO * G;
      const fbX = r10 * Fb, fbY = r11 * Fb, fbZ = r12 * Fb;
      Fy += Fb;
      tx += ly * fbZ - lz * fbY;
      ty += lz * fbX - lx * fbZ;
      tz += lx * fbY - ly * fbX;
    }
    submerged = vol;
  }
  const sw = submerged / HULL_VOL;

  if (sw > 0) {
    Fy -= mass * 1.7 * sw * vy;
    tx -= I_COEF.x * mass * 1.6 * sw * wx;
    ty -= I_COEF.y * mass * 0.8 * sw * wy;
    tz -= I_COEF.z * mass * 1.6 * sw * wz;
    const Fl = -mass * 2.0 * sw * v_lat;
    Fx += Fl * rgtX; Fy += Fl * rgtY; Fz += Fl * rgtZ;
    const Ff = sw * mass * (throttle * 0.35 - 0.15 * v_f - 0.0155 * v_f * Math.abs(v_f));
    Fx += Ff * fwdX; Fy += Ff * fwdY; Fz += Ff * fwdZ;
  }

  // --- Ground contacts ------------------------------------------------------
  const wwx = r00 * wx + r01 * wy + r02 * wz;
  const wwy = r10 * wx + r11 * wy + r12 * wz;
  const wwz = r20 * wx + r21 * wy + r22 * wz;
  let touch = false;
  for (let s = 0; s < 2; s++) {
    const cz = contactZ[s];
    for (let m = 0; m < 6; m++) {
      const cx = contactX[m];
      const lxW = r00 * cx + r02 * cz;
      const lyW = r10 * cx + r12 * cz;
      const lzW = r20 * cx + r22 * cz;
      const wx2 = px + lxW, wy2 = py + lyW, wz2 = pz + lzW;
      const gh = groundHeight(wx2, wz2);
      const pen = gh - wy2;
      if (pen <= 0) continue;
      touch = true;
      const vpy = vy + (wwz * lxW - wwx * lzW);
      let Fn = SPRING_K * pen - SPRING_C * vpy;
      if (Fn < 0) Fn = 0;
      Fy += Fn;
      const fbX = r10 * Fn, fbY = r11 * Fn, fbZ = r12 * Fn;
      tx += -cz * fbY;
      ty += cz * fbX - cx * fbZ;
      tz += cx * fbY;
    }
  }
  touching = touch;

  // --- Drive / friction -----------------------------------------------------
  if (touch) {
    let Fg = throttle * 5.5 * mass - mass * 0.18 * v_f;
    if (Math.abs(throttle) < 0.02 && Math.abs(v_f) < 0.5) {
      const hold = clamp((-mass * v_f) / DT * 0.5, -0.9 * mass * G, 0.9 * mass * G);
      Fg += hold;
    }
    Fg += (-mass * (v_f - clamp(v_f, -VMAX, VMAX))) / 0.05;
    let Fl = -mass * 6.0 * v_lat;
    const lmax = 0.8 * mass * G;
    if (Fl > lmax) Fl = lmax; else if (Fl < -lmax) Fl = -lmax;
    Fx += Fg * fwdX + Fl * rgtX;
    Fy += Fg * fwdY + Fl * rgtY;
    Fz += Fg * fwdZ + Fl * rgtZ;
    tx -= I_COEF.x * mass * 1.5 * wx;
    tz -= I_COEF.z * mass * 1.5 * wz;
  }

  // --- Steering ------------------------------------------------------------
  const yawRate = -steer * (touch ? 0.9 : 0.13);
  ty += (I_COEF.y * mass * (yawRate - wy)) / 0.3;

  // --- Integrate -----------------------------------------------------------
  vx += (Fx / mass) * DT;
  vy += (Fy / mass) * DT;
  vz += (Fz / mass) * DT;

  const Ix = I_COEF.x * mass, Iy = I_COEF.y * mass, Iz = I_COEF.z * mass;
  const nwx = wx + (DT * (tx - (wy * Iz * wz - wz * Iy * wy))) / Ix;
  const nwy = wy + (DT * (ty - (wz * Ix * wx - wx * Iz * wz))) / Iy;
  const nwz = wz + (DT * (tz - (wx * Iy * wy - wy * Ix * wx))) / Iz;
  wx = nwx; wy = nwy; wz = nwz;

  px += vx * DT;
  py += vy * DT;
  pz += vz * DT;

  const hx = 0.5 * DT;
  const nqx = qx + hx * (qw * wx + qy * wz - qz * wy);
  const nqy = qy + hx * (qw * wy + qz * wx - qx * wz);
  const nqz = qz + hx * (qw * wz + qx * wy - qy * wx);
  const nqw = qw - hx * (qx * wx + qy * wy + qz * wz);
  const qn = Math.hypot(nqx, nqy, nqz, nqw) || 1;
  qx = nqx / qn; qy = nqy / qn; qz = nqz / qn; qw = nqw / qn;
  updateEuler();

  simT += DT;
  fixedSteps++;
  wheelAngle += (v_f / 0.3) * DT;

  if (sw > 0.2) wetness = Math.min(1, wetness + DT * 0.8);
  else wetness = Math.max(0, wetness - DT * 0.02);

  afloat = !touching && submerged > 0.05;

  if (autopilot) runAutopilot(v_f, DT);
}

function wrapAngle(a: number): number {
  while (a > Math.PI) a -= 2 * Math.PI;
  while (a < -Math.PI) a += 2 * Math.PI;
  return a;
}

function runAutopilot(v_f: number, dt: number): void {
  updateEuler();
  const goalX = 60, goalZ = 0;
  const dxT = goalX - px, dzT = goalZ - pz;
  const dist = Math.hypot(dxT, dzT);
  let vTarget: number;
  if (px > 58.5 || dist < 1.5) vTarget = 0;
  else if (Math.abs(px) < 35.5) vTarget = 1.88;
  else vTarget = 4.5;
  if (vTarget > 0 && px > 51) vTarget = Math.min(vTarget, Math.max(0.6, (goalX - px) * 0.5));
  const hDes = Math.atan2(-dzT, dxT);
  const e = wrapAngle(hDes - curHeading);
  steer = clamp(-2.2 * e, -1, 1);
  if (vTarget <= 0) {
    autoInteg = 0;
    throttle = clamp(-v_f * 2.0, -1, 1);
    steer *= 0.2;
  } else {
    const err = vTarget - v_f;
    autoInteg = clamp(autoInteg + err * dt * 0.8, -0.4, 1.2);
    throttle = clamp(0.6 * err + 1.0 * autoInteg, -1, 1);
  }
  if (px >= 59.5 && Math.abs(v_f) < 0.15 && Math.abs(wy) < 0.15 && !autoDone) {
    autoDone = true;
    autoDoneWall = (typeof performance !== 'undefined' ? performance.now() : 0);
  }
}

// ---------------------------------------------------------------------------
// Sync drawn vehicle to physics
// ---------------------------------------------------------------------------
const wheelMeshes: THREE.Object3D[] = [];
for (let i = 1; i <= 6; i++) {
  const wl = vehicle.getObjectByName(`wheel_L${i}`);
  const wr = vehicle.getObjectByName(`wheel_R${i}`);
  if (wl) wheelMeshes.push(wl);
  if (wr) wheelMeshes.push(wr);
}

function syncVehicle(): void {
  vehicle.position.set(px, py, pz);
  vehicle.quaternion.set(qx, qy, qz, qw);
  for (const w of wheelMeshes) {
    w.rotation.set(0, 0, -wheelAngle);
  }
  const hSpeed = Math.hypot(vx, vz);
  wake.visible = afloat && hSpeed > 0.12;
  if (wake.visible) {
    wake.position.set(px, 0.03, pz);
    wake.rotation.set(0, curHeading, 0);
  }
}

// ---------------------------------------------------------------------------
// Game API
// ---------------------------------------------------------------------------
interface ResetOpts {
  x?: number; y?: number; z?: number; heading?: number; pitch?: number; roll?: number;
  mass?: number; waves?: boolean; autopilot?: boolean;
}
interface ControlOpts { throttle?: number; steer?: number; }

function reset(opts: ResetOpts = {}): void {
  const o = opts || {};
  px = o.x ?? -55;
  pz = o.z ?? 0;
  mass = o.mass ?? VEH_MASS;
  wavesOn = o.waves ?? true;
  autopilot = o.autopilot ?? true;
  simT = 0;
  fixedSteps = 0;
  acc = 0;
  vx = 0; vy = 0; vz = 0;
  wx = 0; wy = 0; wz = 0;
  throttle = 0; steer = 0;
  wheelAngle = 0;
  autoDone = false;
  autoDoneWall = 0;
  autoInteg = 0;
  wetness = 0;
  touching = false;
  setAttitude(o.heading ?? 0, o.pitch ?? 0, o.roll ?? 0);
  const gh = groundHeight(px, pz);
  if (o.y !== undefined && o.y !== null) {
    py = o.y;
  } else {
    const draft = (HULL_H * Math.min(mass, VEH_VOL_MAX)) / 18000;
    const yRest = -HULL_BOTTOM - draft;
    py = gh < yRest - 0.05 ? yRest : gh;
  }
  submerged = computeSubmerged();
  afloat = !touching && submerged > 0.05;
  syncVehicle();
  snapCamera();
}
const VEH_VOL_MAX = 18000;

function step(dt: number): void {
  if (!(dt > 0)) return;
  acc += dt;
  let guard = 0;
  while (acc >= DT - 1e-9 && guard < 100000) {
    substep();
    acc = Math.max(0, acc - DT);
    guard++;
  }
  syncVehicle();
}

function state() {
  return {
    t: fixedSteps * DT,
    x: px, y: py, z: pz,
    heading: curHeading, pitch: curPitch, roll: curRoll,
    vx, vy, vz,
    mass,
    submergedVolume: submerged,
    afloat,
    wheelAngle,
  };
}

const game = {
  paused: false,
  vehicle,
  reset,
  control(c: ControlOpts) {
    if (!c) return;
    if (c.throttle !== undefined) throttle = clamp(c.throttle, -1, 1);
    if (c.steer !== undefined) steer = clamp(c.steer, -1, 1);
  },
  step,
  state,
  groundHeight,
};
(window as any).__game = game;
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

// ---------------------------------------------------------------------------
// Camera, keys, HUD, loop
// ---------------------------------------------------------------------------
const camPos = new THREE.Vector3(-62, 6.5, 9.5);
const camLook = new THREE.Vector3(-55, 3, 0);
const desiredLookTmp = new THREE.Vector3();
function desiredCamera(outPos: THREE.Vector3, outLook: THREE.Vector3): void {
  const ch = Math.cos(curHeading), sh = Math.sin(curHeading);
  const ox = -2.8, oy = 3.4, oz = 10.0;
  outPos.set(px + ox * ch + oz * sh, py + oy, pz - ox * sh + oz * ch);
  const lx = 0.2, ly = 0.9;
  outLook.set(px + lx * ch, py + ly, pz - lx * sh);
  const minY = Math.max(groundHeight(outPos.x, outPos.z), 0.0) + 0.55;
  if (outPos.y < minY) outPos.y = minY;
}
function snapCamera(): void {
  desiredCamera(camPos, camLook);
  camera.position.copy(camPos);
  camera.lookAt(camLook);
}
reset({});

const keys = { w: false, a: false, s: false, d: false };
window.addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  if (k === 'r') { reset({}); return; }
  if (k === 'w' || k === 'a' || k === 's' || k === 'd') {
    keys[k as 'w' | 'a' | 's' | 'd'] = true;
    autopilot = false;
  }
});
window.addEventListener('keyup', (e) => {
  const k = e.key.toLowerCase();
  if (k === 'w' || k === 'a' || k === 's' || k === 'd') keys[k as 'w' | 'a' | 's' | 'd'] = false;
});

const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;left:12px;bottom:10px;font:13px monospace;color:#e8eef0;text-shadow:0 1px 2px #000;pointer-events:none;';
document.body.appendChild(hud);

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

let afloatSmooth = 0;
let lastWall = performance.now();
let firstFrame = true;
renderer.setAnimationLoop(() => {
  const now = performance.now();
  const dtWall = Math.min(0.1, Math.max(0.001, (now - lastWall) / 1000));
  lastWall = now;
  if (!autopilot && !game.paused) {
    throttle = (keys.w ? 1 : 0) - (keys.s ? 1 : 0);
    steer = (keys.d ? 1 : 0) - (keys.a ? 1 : 0);
  }
  if (!game.paused) step(dtWall);
  syncVehicle();
  if (autopilot && autoDone && now - autoDoneWall > 4000) reset({});
  desiredCamera(camPos, camLook);
  const k = 1 - Math.exp(-dtWall * 3.0);
  camera.position.lerp(camPos, k);
  camLook.lerp(desiredLookTmp, k);
  camera.lookAt(camLook);

  // visuals driven by simulation time (drawing never stops)
  const simNow = fixedSteps * DT;
  updateWater(simNow);
  sun.position.set(px + sunDir.x * 70, py + sunDir.y * 70, pz + sunDir.z * 70);
  sun.target.position.set(px, py, pz);
  sun.target.updateMatrixWorld();
  hullMat.color.copy(dryPaint).lerp(wetPaint, wetness);
  hullMat.roughness = lerp(0.68, 0.24, wetness);
  afloatSmooth += ((afloat ? 1 : 0) - afloatSmooth) * Math.min(1, dtWall * 2.5);
  trimVane.rotation.z = lerp(2.75, 1.30, smoothstep(0, 1, afloatSmooth));
  const hs = Math.hypot(vx, vz);
  const wakeAmt = wake.visible ? clamp(hs / 1.6, 0.25, 1) : 0;
  wakeMat.opacity = 0.32 + 0.3 * wakeAmt;
  for (let i = 0; i < wakeParts.length; i++) {
    const wp = wakeParts[i];
    const p = 1 + 0.12 * wakeAmt * Math.sin(simNow * 5.5 + wp.ph);
    wp.m.scale.set(wp.sx * (0.6 + 0.4 * wakeAmt), wp.sy, wp.sz * (0.6 + 0.4 * wakeAmt) * p);
  }
  const sp = Math.hypot(vx, vy, vz) * 3.6;
  const draught = submerged / (VEH_LEN * VEH_WID);
  hud.textContent = `${sp.toFixed(1)} km/h  draught ${draught.toFixed(2)} m  ${afloat ? 'afloat' : 'on tracks'}`;
  renderer.render(scene, camera);
  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

```