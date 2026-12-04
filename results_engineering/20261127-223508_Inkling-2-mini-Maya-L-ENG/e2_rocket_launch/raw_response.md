```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ============================== constants ==============================
const G0 = 9.81;
const R_EARTH = 6371000;
const M0 = 550000;
const M_DRY = 220000;
const BURN_TIME = 200;
const PAD_TOP = 1.5;
const TOWER_H = 78;
const RANGE_Z = 12000; // ground canvas span

const SUN_DIR = new THREE.Vector3(0.72, 0.40, 0.30).normalize();
const WIND = new THREE.Vector3(2.3, 0.35, 0.9);

const KT = new Date(); // silence unused

// ============================== canvas texture helpers ==============================
function makeCanvas(w: number, h: number) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return { c, ctx: c.getContext('2d')! };
}

function makeCanvasTexture(w: number, h: number, draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void) {
  const { c, ctx } = makeCanvas(w, h);
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

// soft round smoke texture
const softTex = makeCanvasTexture(128, 128, (ctx) => {
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0.0, 'rgba(255,255,255,1)');
  g.addColorStop(0.35, 'rgba(255,255,255,0.75)');
  g.addColorStop(0.7, 'rgba(255,255,255,0.25)');
  g.addColorStop(1.0, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
});

// concrete
const concreteTex = makeCanvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#b5b4ae'; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 5200; i++) {
    const x = Math.random() * w, y = Math.random() * h;
    const g = 150 + Math.random() * 50;
    ctx.fillStyle = `rgba(${g},${g},${g - 6},${0.12 + Math.random() * 0.2})`;
    ctx.fillRect(x, y, 1 + Math.random() * 3, 1 + Math.random() * 3);
  }
  // expansion joints
  ctx.strokeStyle = 'rgba(60,60,58,0.55)'; ctx.lineWidth = 3;
  for (let i = 1; i < 4; i++) {
    ctx.beginPath(); ctx.moveTo(0, i * 128); ctx.lineTo(w, i * 128); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(i * 128, 0); ctx.lineTo(i * 128, h); ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(45,45,42,0.3)'; ctx.lineWidth = 1.5;
  for (let i = 0; i < 9; i++) {
    // cracks
    let x = Math.random() * w, y = Math.random() * h;
    ctx.beginPath(); ctx.moveTo(x, y);
    for (let j = 0; j < 6; j++) { x += (Math.random() - 0.5) * 60; y += (Math.random() - 0.5) * 60; ctx.lineTo(x, y); }
    ctx.stroke();
  }
  // stains
  for (let i = 0; i < 5; i++) {
    const x = Math.random() * w, y = Math.random() * h, r = 20 + Math.random() * 45;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(40,38,34,0.35)'); g.addColorStop(1, 'rgba(40,38,34,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  }
});
concreteTex.wrapS = concreteTex.wrapT = THREE.RepeatWrapping;
concreteTex.repeat.set(3, 3);

// ground: green scrub with patches
const groundTex = makeCanvasTexture(2048, 2048, (ctx, w, h) => {
  ctx.fillStyle = '#5d7a40'; ctx.fillRect(0, 0, w, h);
  const palette = ['#4e6b36', '#6b8148', '#55703e', '#7d8c50', '#5a7647', '#4a6334', '#6f7f45'];
  for (let i = 0; i < 460; i++) {
    const x = Math.random() * w, y = Math.random() * h, r = 20 + Math.random() * 150;
    ctx.fillStyle = palette[(Math.random() * palette.length) | 0];
    ctx.globalAlpha = 0.16 + Math.random() * 0.2;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.4 + Math.random() * 0.7), Math.random() * Math.PI, 0, 7);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
  for (let i = 0; i < 9000; i++) {
    const x = Math.random() * w, y = Math.random() * h;
    const l = Math.random();
    ctx.fillStyle = l > 0.5 ? 'rgba(40,60,30,0.5)' : 'rgba(120,140,80,0.4)';
    ctx.fillRect(x, y, 1 + Math.random() * 2, 1 + Math.random() * 2);
  }
});
groundTex.anisotropy = 8;

// rocket body: white + flag + lettering (drawn at u=0.5 and u=0.25 so lift-off & chase views both see markings)
function drawRocketMarkings(ctx: CanvasRenderingContext2D, uu: number, w: number, top: number) {
  const cx = uu * w;
  // flag
  const fw = 200, fh = 118, fy = top;
  ctx.save();
  ctx.translate(cx - fw / 2, fy);
  // stripes
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#c0293c' : '#f4f2ee';
    ctx.fillRect(0, (fh / 13) * i, fw, fh / 13 + 1);
  }
  // canton
  ctx.fillStyle = '#23356f';
  ctx.fillRect(0, 0, fw * 0.52, fh * 0.58);
  ctx.fillStyle = '#f4f2ee';
  for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) {
    ctx.beginPath(); ctx.arc(12 + c * (fw * 0.52 / 5), 12 + r * (fh * 0.58 / 4.4), 3.4, 0, 7); ctx.fill();
  }
  ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 2; ctx.strokeRect(0, 0, fw, fh);
  ctx.restore();
  // lettering (vertical reading bottom -> top)
  ctx.save();
  ctx.translate(cx, top + 250 + 90);
  ctx.rotate(-Math.PI / 2);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '700 92px "Arial Narrow", Arial, sans-serif';
  ctx.fillStyle = '#2b3a52';
  ctx.fillText('FALCON-9', 0, 0);
  ctx.restore();
  // small line
  ctx.save();
  ctx.translate(cx, top + 250 + 330);
  ctx.rotate(-Math.PI / 2);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '600 26px Arial, sans-serif';
  ctx.fillStyle = '#8a93a2';
  ctx.fillText('CAPE CANAVERAL  ·  USA', 0, 0);
  ctx.restore();
}
const rocketTex = makeCanvasTexture(2048, 1024, (ctx, w, h) => {
  ctx.fillStyle = '#f6f7f9'; ctx.fillRect(0, 0, w, h);
  // panel horizontal lines
  ctx.strokeStyle = 'rgba(120,130,145,0.22)'; ctx.lineWidth = 2;
  for (let y = 128; y < h; y += 128) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
  // vertical seams
  for (let x = 0; x < w; x += 256) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
  // subtle grime
  for (let i = 0; i < 300; i++) {
    ctx.fillStyle = `rgba(110,115,125,${Math.random() * 0.05})`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 8, 2 + Math.random() * 6);
  }
  drawRocketMarkings(ctx, 0.5, w, 90);
  drawRocketMarkings(ctx, 0.25, w, 90);
});

// ============================== renderer / scene ==============================
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.72;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x04060c);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 5, 120000);
camera.position.set(-34, 6, 44);

// environment for PBR
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.06).texture;

const fog = new THREE.FogExp2(0xc3d5e8, 0.00018);
scene.fog = fog;

// lights
const sun = new THREE.DirectionalLight(0xfff1dd, 3.4);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 50;
sun.shadow.camera.far = 4200;
sun.shadow.camera.left = -130; sun.shadow.camera.right = 130;
sun.shadow.camera.top = 130; sun.shadow.camera.bottom = -130;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 1.5;
scene.add(sun);
scene.add(sun.target);

const hemi = new THREE.HemisphereLight(0x9db8e8, 0x5a6b47, 0.55);
scene.add(hemi);

// composer
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.55, 0.45, 0.82);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ============================== sky + stars ==============================
const skyUniforms = {
  uZenith: { value: new THREE.Color(0x2b63c4) },
  uHorizon: { value: new THREE.Color(0xc3d5e8) },
  uBelow: { value: new THREE.Color(0x9aa8b8) },
  uSunDir: { value: SUN_DIR.clone() },
  uSunColor: { value: new THREE.Color(0xffe9c4) },
};
const sky = new THREE.Mesh(
  new THREE.SphereGeometry(39000, 32, 16),
  new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: skyUniforms,
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uBelow;
      uniform vec3 uSunDir; uniform vec3 uSunColor;
      varying vec3 vDir;
      void main() {
        vec3 dir = normalize(vDir);
        vec3 col;
        if (dir.y >= 0.0) {
          float t = pow(clamp(dir.y, 0.0, 1.0), 0.5);
          col = mix(uHorizon, uZenith, t);
        } else {
          float t = clamp(-dir.y * 4.0, 0.0, 1.0);
          col = mix(uHorizon, uBelow, t);
        }
        float s = max(dot(dir, normalize(uSunDir)), 0.0);
        col += uSunColor * (pow(s, 900.0) * 3.0 + pow(s, 22.0) * 0.13 + pow(s, 4.0) * 0.05);
        gl_FragColor = vec4(col, 1.0);
      }`,
  })
);
sky.frustumCulled = false;
sky.renderOrder = -10;
scene.add(sky);

// stars
const STAR_COUNT = 2000;
const starPos = new Float32Array(STAR_COUNT * 3);
for (let i = 0; i < STAR_COUNT; i++) {
  let x = 0, y = 0, z = 0;
  do { x = Math.random() * 2 - 1; y = Math.random() * 2 - 1; z = Math.random() * 2 - 1; }
  while (x * x + y * y + z * z > 1 || x * x + y * y + z * z < 0.01);
  const inv = 39500 / Math.sqrt(x * x + y * y + z * z);
  starPos[i * 3] = x * inv; starPos[i * 3 + 1] = y * inv; starPos[i * 3 + 2] = z * inv;
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
const starMat = new THREE.PointsMaterial({ color: 0xffffff, size: 2.4, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false, fog: false });
const stars = new THREE.Points(starGeo, starMat);
stars.frustumCulled = false;
stars.renderOrder = 20;
scene.add(stars);

// ============================== sun / shadow rig ==============================
const sunTarget = new THREE.Object3D();
sun.target = sunTarget;

// ============================== ground ==============================
const farGround = new THREE.Mesh(
  new THREE.PlaneGeometry(80000, 160000),
  new THREE.MeshStandardMaterial({ color: 0x4f6c3a, roughness: 0.96, metalness: 0 })
);
farGround.rotation.x = -Math.PI / 2;
farGround.position.set(-37000, -1.0, 0);
farGround.receiveShadow = true;
farGround.material.polygonOffset = true;
farGround.material.polygonOffsetFactor = 2;
farGround.material.polygonOffsetUnits = 2;
scene.add(farGround);

const nearGround = new THREE.Mesh(
  new THREE.PlaneGeometry(9600, 12000),
  new THREE.MeshStandardMaterial({ map: groundTex, roughness: 0.95, metalness: 0 })
);
nearGround.rotation.x = -Math.PI / 2;
nearGround.position.set(-1800, 0.05, 0);
nearGround.receiveShadow = true;
nearGround.material.polygonOffset = true;
nearGround.material.polygonOffsetFactor = -2;
nearGround.material.polygonOffsetUnits = -2;
nearGround.material.envMapIntensity = 0.25;
scene.add(nearGround);

// ocean
const waterUniforms = {
  uTime: { value: 0 },
  uSunDir: { value: SUN_DIR.clone() },
  uDeep: { value: new THREE.Color(0x0e3a56) },
  uLight: { value: new THREE.Color(0x1e5d7e) },
  uHaze: { value: new THREE.Color(0xc3d8e6) },
  uSunColor: { value: new THREE.Color(0xfff2d0) },
  uFogColor: { value: new THREE.Color(0xc3d5e8) },
  uFogDensity: { value: 0.00018 },
};
const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(77000, 160000),
  new THREE.ShaderMaterial({
    uniforms: waterUniforms,
    fog: false,
    vertexShader: `
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: `
      uniform float uTime; uniform vec3 uSunDir; uniform vec3 uDeep; uniform vec3 uLight; uniform vec3 uHaze;
      uniform vec3 uSunColor; uniform vec3 uFogColor; uniform float uFogDensity;
      varying vec3 vWorldPos;
      void main() {
        vec3 V = normalize(cameraPosition - vWorldPos);
        float w1 = sin(vWorldPos.x * 0.18 + uTime * 0.9) * sin(vWorldPos.z * 0.23 - uTime * 0.7);
        float w2 = sin(vWorldPos.x * 0.43 - uTime * 1.3 + vWorldPos.z * 0.31);
        vec3 n = normalize(vec3((w1 * 0.6 + w2 * 0.4) * 0.16, 1.0, (w2 * 0.7 - w1 * 0.5) * 0.14));
        vec3 L = normalize(uSunDir);
        vec3 R = reflect(-L, n);
        float spec = pow(max(dot(R, V), 0.0), 160.0) * 1.6;
        float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
        vec3 base = mix(uDeep, uLight, 0.35 + 0.33 * w1);
        vec3 col = mix(base, uHaze, clamp(fres, 0.0, 1.0) * 0.8);
        col += uSunColor * spec;
        float dist = length(cameraPosition - vWorldPos);
        float f = 1.0 - exp(-pow(uFogDensity * dist, 2.0));
        col = mix(col, uFogColor, clamp(f, 0.0, 1.0));
        gl_FragColor = vec4(col, 1.0);
      }`,
  })
);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(41500, -2.0, 0);
scene.add(ocean);

// roads
const roadMat = new THREE.MeshStandardMaterial({ color: 0x34383d, roughness: 0.92, metalness: 0 });
roadMat.polygonOffset = true; roadMat.polygonOffsetFactor = -4; roadMat.polygonOffsetUnits = -4;
const roadHighway = new THREE.Mesh(new THREE.PlaneGeometry(12, 13000), roadMat);
roadHighway.rotation.x = -Math.PI / 2;
roadHighway.position.set(-2600, 0.14, 0);
roadHighway.receiveShadow = true;
scene.add(roadHighway);
const roadSide = new THREE.Mesh(new THREE.PlaneGeometry(5600, 8), roadMat);
roadSide.rotation.x = -Math.PI / 2;
roadSide.position.set(200, 0.14, 1500);
roadSide.receiveShadow = true;
scene.add(roadSide);
const roadPad = new THREE.Mesh(new THREE.PlaneGeometry(2700, 7), roadMat);
roadPad.rotation.x = -Math.PI / 2;
roadPad.position.set(-1250, 0.14, 0);
roadPad.receiveShadow = true;
scene.add(roadPad);

// center dashes
function makeDashes(count: number, length: number, along: 'z' | 'x', fixed: number, start: number) {
  const geo = new THREE.BoxGeometry(along === 'z' ? 0.4 : 4.2, 0.06, along === 'z' ? 4.2 : 0.4);
  const mat = new THREE.MeshStandardMaterial({ color: 0xd8d8d0, roughness: 0.8 });
  mat.polygonOffset = true; mat.polygonOffsetFactor = -6; mat.polygonOffsetUnits = -6;
  const inst = new THREE.InstancedMesh(geo, mat, count);
  const dummy = new THREE.Object3D();
  for (let i = 0; i < count; i++) {
    const s = start + (i + 0.5) * (length / count);
    if (along === 'z') dummy.position.set(fixed, 0.18, s); else dummy.position.set(s, 0.18, fixed);
    dummy.updateMatrix();
    inst.setMatrixAt(i, dummy.matrix);
  }
  inst.instanceMatrix.needsUpdate = true;
  scene.add(inst);
}
makeDashes(140, 13000, 'z', -2600, -6500);
makeDashes(60, 5600, 'x', 1500, -2600);

// buildings
{
  const bGeo = new THREE.BoxGeometry(1, 1, 1);
  const bMat = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0.05, color: 0xffffff });
  const count = 70;
  const inst = new THREE.InstancedMesh(bGeo, bMat, count);
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  const paletteB = ['#d8d5cc', '#c7cdd4', '#b8b0a4', '#9aa3a8', '#e0dccf', '#cfc8b8'];
  let placed = 0;
  while (placed < count) {
    const x = -6000 + Math.random() * 8400;
    const z = -5500 + Math.random() * 11000;
    if (Math.hypot(x, z) < 300) continue;
    if (Math.abs(x + 2600) < 70) continue;
    if (Math.abs(z - 1500) < 60) continue;
    if (Math.abs(z) < 70 && x < 250) continue;
    const w = 10 + Math.random() * 45;
    const d = 10 + Math.random() * 45;
    const hgt = 4 + Math.random() * 14 + (Math.random() < 0.06 ? 20 : 0);
    dummy.position.set(x, hgt / 2, z);
    dummy.scale.set(w, hgt, d);
    dummy.rotation.y = (Math.random() - 0.5) * 0.25;
    dummy.updateMatrix();
    inst.setMatrixAt(placed, dummy.matrix);
    col.set(paletteB[(Math.random() * paletteB.length) | 0]);
    inst.setColorAt(placed, col);
    placed++;
  }
  inst.castShadow = true;
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  scene.add(inst);
}

// ============================== pad / tower / masts ==============================
const padMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.9, metalness: 0.02 });
padMat.envMapIntensity = 0.2;
const pad = new THREE.Mesh(new THREE.BoxGeometry(44, 1.5, 44), padMat);
pad.position.set(0, 0.75, 0);
pad.castShadow = true;
pad.receiveShadow = true;
scene.add(pad);

// flame trench slot
const trench = new THREE.Mesh(
  new THREE.BoxGeometry(3.4, 0.3, 45.5),
  new THREE.MeshStandardMaterial({ color: 0x0b0b0a, roughness: 0.95 })
);
trench.position.set(0, 1.52, 0);
scene.add(trench);

// tower (lattice, instanced)
const towerGroup = new THREE.Group();
scene.add(towerGroup);
{
  const box = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshStandardMaterial({ color: 0xb9bfc7, roughness: 0.55, metalness: 0.45 });
  const items: { x: number; y: number; z: number; sx: number; sy: number; sz: number; rz?: number; rx?: number; ry?: number }[] = [];
  const cx = -9, cz = 0;
  // legs
  for (const [dx, dz] of [[-2.2, -2.2], [2.2, -2.2], [-2.2, 2.2], [2.2, 2.2]] as const) {
    items.push({ x: cx + dx, y: PAD_TOP + TOWER_H / 2, z: cz + dz, sx: 0.42, sy: TOWER_H, sz: 0.42 });
  }
  // rungs + braces
  for (let lvl = 1; lvl < 13; lvl++) {
    const y = PAD_TOP + lvl * 6;
    // 4 rungs
    items.push({ x: cx, y, z: cz - 2.2, sx: 4.85, sy: 0.22, sz: 0.22 });
    items.push({ x: cx, y, z: cz + 2.2, sx: 4.85, sy: 0.22, sz: 0.22 });
    items.push({ x: cx - 2.2, y, z: cz, sx: 0.22, sy: 0.22, sz: 4.85 });
    items.push({ x: cx + 2.2, y, z: cz, sx: 0.22, sy: 0.22, sz: 4.85 });
    // diagonals on two faces
    items.push({ x: cx, y: y - 3, z: cz - 2.2, sx: 0.16, sy: 6.6, sz: 0.16, rx: 0, rz: 0.72 });
    items.push({ x: cx, y: y - 3, z: cz - 2.2, sx: 0.16, sy: 6.6, sz: 0.16, rx: 0, rz: -0.72 });
    items.push({ x: cx, y: y - 3, z: cz + 2.2, sx: 0.16, sy: 6.6, sz: 0.16, rx: 0, rz: 0.72 });
    items.push({ x: cx, y: y - 3, z: cz + 2.2, sx: 0.16, sy: 6.6, sz: 0.16, rx: 0, rz: -0.72 });
  }
  const inst = new THREE.InstancedMesh(box, mat, items.length);
  const dummy = new THREE.Object3D();
  items.forEach((it, i) => {
    dummy.position.set(it.x, it.y, it.z);
    dummy.scale.set(it.sx, it.sy, it.sz);
    dummy.rotation.set(it.rx ?? 0, it.ry ?? 0, it.rz ?? 0);
    dummy.updateMatrix();
    inst.setMatrixAt(i, dummy.matrix);
  });
  inst.instanceMatrix.needsUpdate = true;
  inst.castShadow = true;
  towerGroup.add(inst);

  // platform + arm
  const platform = new THREE.Mesh(new THREE.BoxGeometry(5.6, 1.4, 5.6), new THREE.MeshStandardMaterial({ color: 0x8d939c, roughness: 0.6, metalness: 0.4 }));
  platform.position.set(cx, PAD_TOP + TOWER_H - 0.7, 0);
  platform.castShadow = true;
  towerGroup.add(platform);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(6.4, 1.5, 1.4), new THREE.MeshStandardMaterial({ color: 0xcfd4da, roughness: 0.45, metalness: 0.35 }));
  arm.position.set(-5.6, 43, 0);
  arm.castShadow = true;
  towerGroup.add(arm);
  const arm2 = new THREE.Mesh(new THREE.BoxGeometry(5.4, 1.2, 1.2), arm.material.clone());
  arm2.position.set(-6.2, 30, 0);
  arm2.castShadow = true;
  towerGroup.add(arm2);
}

// lightning masts
const beaconMat = new THREE.MeshStandardMaterial({ color: 0x661111, emissive: 0xff2211, emissiveIntensity: 2, roughness: 0.4 });
const beacons: THREE.Mesh[] = [];
{
  const mastMat = new THREE.MeshStandardMaterial({ color: 0x9aa2ab, roughness: 0.5, metalness: 0.6 });
  for (const [mx, mz] of [[-62, -46], [62, -46], [-62, 46], [62, 46]] as const) {
    const g = new THREE.Group();
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 1.7, 108, 8), mastMat);
    pole.position.y = 54;
    pole.castShadow = true;
    g.add(pole);
    const cross = new THREE.Mesh(new THREE.BoxGeometry(6.5, 0.35, 0.35), mastMat);
    cross.position.y = 88;
    g.add(cross);
    const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.65, 10, 8), beaconMat.clone());
    beacon.position.y = 109;
    g.add(beacon);
    beacons.push(beacon);
    g.position.set(mx, 0, mz);
    scene.add(g);
  }
}

// ============================== rocket ==============================
const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const whiteMat = new THREE.MeshStandardMaterial({ map: rocketTex, roughness: 0.34, metalness: 0.12, envMapIntensity: 0.5 });
const plainWhite = new THREE.MeshStandardMaterial({ color: 0xf2f3f5, roughness: 0.4, metalness: 0.08, envMapIntensity: 0.5 });
const engineMat = new THREE.MeshStandardMaterial({ color: 0x4a4e55, roughness: 0.55, metalness: 0.65, envMapIntensity: 0.5 });
const darkBandMat = new THREE.MeshStandardMaterial({ color: 0x1d1f22, roughness: 0.6, metalness: 0.4 });
const interstageMat = new THREE.MeshStandardMaterial({ color: 0x4a443c, roughness: 0.62, metalness: 0.45, envMapIntensity: 0.4 });
const nozzleMat = new THREE.MeshStandardMaterial({ color: 0x3b3f45, roughness: 0.35, metalness: 0.85, side: THREE.DoubleSide, envMapIntensity: 0.7 });

{
  // engine section
  const eng = new THREE.Mesh(new THREE.CylinderGeometry(1.86, 1.86, 5.2, 40), engineMat);
  eng.position.y = 4.15;
  eng.castShadow = true;
  rocketGroup.add(eng);

  // black band
  const band = new THREE.Mesh(new THREE.CylinderGeometry(1.88, 1.88, 0.9, 40), darkBandMat);
  band.position.y = 2.35;
  rocketGroup.add(band);

  // nozzles
  const nozzleGeo = new THREE.CylinderGeometry(0.34, 0.78, 2.4, 22, 1, true);
  const nozzlePositions: [number, number][] = [[0, 0], [1.05, 0], [-1.05, 0], [0, 1.05], [0, -1.05]];
  // rotate diagonally for looks
  const pos2: [number, number][] = [[0, 0]];
  for (let k = 0; k < 4; k++) {
    const a = (k / 4) * Math.PI * 2 + Math.PI / 4;
    pos2.push([Math.cos(a) * 1.05, Math.sin(a) * 1.05]);
  }
  for (const [nx, nz] of pos2) {
    const noz = new THREE.Mesh(nozzleGeo, nozzleMat);
    noz.position.set(nx, 1.2, nz);
    noz.castShadow = true;
    rocketGroup.add(noz);
  }

  // body
  const body = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 46, 48), whiteMat);
  body.position.y = 29.8; // spans 6.8 .. 52.8
  body.castShadow = true;
  rocketGroup.add(body);

  // interstage
  const inter = new THREE.Mesh(new THREE.CylinderGeometry(1.87, 1.87, 2.1, 40), interstageMat);
  inter.position.y = 51.6;
  inter.castShadow = true;
  rocketGroup.add(inter);

  // nose fairing (lathe)
  const profile: THREE.Vector2[] = [];
  const nosePts = [[1.85, 0], [1.8, 2], [1.55, 6], [1.15, 10.5], [0.6, 13.5], [0.22, 16.1], [0.02, 17.2]];
  for (const [r, yy] of nosePts) profile.push(new THREE.Vector2(r, yy));
  const nose = new THREE.Mesh(new THREE.LatheGeometry(profile, 32), plainWhite);
  nose.position.y = 52.75;
  nose.castShadow = true;
  rocketGroup.add(nose);

  // grid fins
  const finMat = new THREE.MeshStandardMaterial({ color: 0x33373d, roughness: 0.6, metalness: 0.5 });
  for (let k = 0; k < 4; k++) {
    const a = (k / 4) * Math.PI * 2 + Math.PI / 4;
    const fin = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.6, 0.08), finMat);
    fin.position.set(Math.cos(a) * 1.9, 44.5, Math.sin(a) * 1.9);
    fin.rotation.y = -a + Math.PI / 2;
    rocketGroup.add(fin);
  }

  // tip beacon
  const beaconTop = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 8), beaconMat.clone());
  beaconTop.position.y = 70.0;
  rocketGroup.add(beaconTop);
  beacons.push(beaconTop);
}

// plume cone (shader) + core
const plumeUniforms = {
  uTime: { value: 0 },
  uIntensity: { value: 1 },
};
const plumeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.DoubleSide,
  uniforms: plumeUniforms,
  vertexShader: `
    varying vec2 vUv;
    varying float vYin;
    void main() {
      vUv = uv;
      vYin = position.y + 0.5;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    uniform float uTime; uniform float uIntensity;
    varying vec2 vUv; varying float vYin;
    void main() {
      float t = clamp(vYin, 0.0, 1.0);  // 1 = nozzle, 0 = tip
      float band = 0.5 + 0.5 * sin(t * 40.0 - uTime * 24.0);
      band = smoothstep(0.5, 0.95, band);
      float core = smoothstep(0.35, 1.0, t);
      vec3 col = mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.93, 0.72), 0.30 + 0.70 * band * core + 0.30 * t);
      col *= 1.1 + 2.1 * band * core;
      float a = (0.32 + 0.62 * t) * uIntensity + 0.42 * band * core * uIntensity;
      a *= smoothstep(0.0, 0.16, t);
      gl_FragColor = vec4(col * a, a);
    }`,
});
const plumeMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 1.5, 1, 20, 8, true), plumeMat);
plumeMesh.frustumCulled = false;
rocketGroup.add(plumeMesh);

const plumeCore = new THREE.Mesh(
  new THREE.CylinderGeometry(0.38, 0.52, 1, 14, 1, true),
  new THREE.MeshBasicMaterial({ color: 0xfff6e0, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })
);
plumeCore.frustumCulled = false;
rocketGroup.add(plumeCore);

const nozzleLight = new THREE.PointLight(0xffb066, 0, 300, 2);
nozzleLight.position.set(0, 0.6, 0);
rocketGroup.add(nozzleLight);

// ============================== particles ==============================
interface P {
  x: number; y: number; z: number;
  vx: number; vy: number; vz: number;
  age: number; life: number;
  s0: number; s1: number;
  r: number; g: number; b: number;
  r2: number; g2: number; b2: number;
  a0: number;
  buoy: number; drag: number;
  drift: boolean;
}

class PointsSystem {
  data: P[] = [];
  cap: number;
  geometry: THREE.BufferGeometry;
  points: THREE.Points;
  pos: Float32Array;
  size: Float32Array;
  alpha: Float32Array;
  colorArr: Float32Array;

  constructor(capacity: number, blending: THREE.Blending) {
    this.cap = capacity;
    this.pos = new Float32Array(capacity * 3);
    this.size = new Float32Array(capacity);
    this.alpha = new Float32Array(capacity);
    this.colorArr = new Float32Array(capacity * 3);
    this.geometry = new THREE.BufferGeometry();
    this.geometry.setAttribute('position', new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage));
    this.geometry.setAttribute('aSize', new THREE.BufferAttribute(this.size, 1).setUsage(THREE.DynamicDrawUsage));
    this.geometry.setAttribute('aAlpha', new THREE.BufferAttribute(this.alpha, 1).setUsage(THREE.DynamicDrawUsage));
    this.geometry.setAttribute('aColor', new THREE.BufferAttribute(this.colorArr, 3).setUsage(THREE.DynamicDrawUsage));
    const mat = new THREE.ShaderMaterial({
      uniforms: { uMap: { value: softTex } },
      transparent: true,
      depthWrite: false,
      blending,
      vertexShader: `
        attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
        varying float vAlpha; varying vec3 vColor;
        void main() {
          vAlpha = aAlpha; vColor = aColor;
          vec4 mv = modelViewMatrix * vec4(position, 1.0);
          gl_PointSize = min(aSize * (340.0 / max(-mv.z, 0.5)), 512.0);
          gl_Position = projectionMatrix * mv;
        }`,
      fragmentShader: `
        uniform sampler2D uMap;
        varying float vAlpha; varying vec3 vColor;
        void main() {
          float a = texture2D(uMap, gl_PointCoord).a * vAlpha;
          if (a < 0.004) discard;
          gl_FragColor = vec4(vColor, a);
        }`,
    });
    this.points = new THREE.Points(this.geometry, mat);
    this.points.frustumCulled = false;
    this.points.renderOrder = 30;
    scene.add(this.points);
    this.write();
  }

  spawn(p: P) {
    if (this.data.length < this.cap) this.data.push(p);
  }

  write() {
    const n = this.data.length;
    for (let i = 0; i < n; i++) {
      const p = this.data[i];
      const k = p.age / p.life;
      const eased = 1 - (1 - k) * (1 - k);
      this.pos[i * 3] = p.x; this.pos[i * 3 + 1] = p.y; this.pos[i * 3 + 2] = p.z;
      this.size[i] = p.s0 + (p.s1 - p.s0) * eased;
      this.alpha[i] = p.a0 * THREE.MathUtils.smoothstep(k, 0, 0.1) * (1 - k);
      this.colorArr[i * 3] = p.r + (p.r2 - p.r) * eased;
      this.colorArr[i * 3 + 1] = p.g + (p.g2 - p.g) * eased;
      this.colorArr[i * 3 + 2] = p.b + (p.b2 - p.b) * eased;
    }
    this.geometry.setDrawRange(0, n);
    (this.geometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
    (this.geometry.getAttribute('aSize') as THREE.BufferAttribute).needsUpdate = true;
    (this.geometry.getAttribute('aAlpha') as THREE.BufferAttribute).needsUpdate = true;
    (this.geometry.getAttribute('aColor') as THREE.BufferAttribute).needsUpdate = true;
  }

  update(dt: number) {
    if (dt <= 0 && this.data.length === 0) return;
    if (dt > 0) {
      for (let i = this.data.length - 1; i >= 0; i--) {
        const p = this.data[i];
        p.age += dt;
        if (p.age >= p.life) {
          this.data[i] = this.data[this.data.length - 1];
          this.data.pop();
          continue;
        }
        if (p.drag > 0) {
          const d = Math.max(0, 1 - p.drag * dt);
          p.vx *= d; p.vy *= d; p.vz *= d;
        }
        if (p.buoy > 0 && p.age > 1.4) p.vy += p.buoy * dt;
        if (p.vy > 14) p.vy = 14;
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
        if (p.drift) { p.x += WIND.x * dt; p.y += WIND.y * dt; p.z += WIND.z * dt; }
        if (p.y < 1.0 && p.buoy >= 0) { p.y = 1.0; if (p.vy < 0) p.vy = 0; }
      }
      this.write();
    }
  }

  clear() { this.data.length = 0; this.write(); }
}

const smoke = new PointsSystem(950, THREE.NormalBlending);
const plumePts = new PointsSystem(400, THREE.AdditiveBlending);
const contrail = new PointsSystem(880, THREE.NormalBlending);

// ============================== physics + API ==============================
const g0 = G0, R = R_EARTH;

let simT = 0;
let posX = 0, posY = 0, vx = 0, vy = 0;
let lastAcc = 0;
let viewerChoice: number | null = null;
const trail: { x: number; y: number; z: number }[] = [];
const TRAIL_CAP = 900;

function massAt(t: number) {
  return M0 + (M_DRY - M0) * THREE.MathUtils.clamp(t / BURN_TIME, 0, 1);
}
function thrustAt(t: number) {
  if (t >= BURN_TIME) return 0;
  return Math.min(1.3 * M0 * g0, 3 * massAt(t) * g0);
}
function pitchAt(t: number) {
  if (t <= 10) return 0;
  if (t <= 150) return 0.5 * Math.pow((t - 10) / 140, 1.2);
  return 0.5 + 0.15 * Math.min(1, (t - 150) / 50);
}
function gravityAt(alt: number) {
  return g0 * Math.pow(R / (R + alt), 2);
}
function currentSpeed() {
  return viewerChoice !== null ? viewerChoice : (simT < 10 ? 1 : 10);
}

const api = {
  reset() {
    simT = 0; posX = 0; posY = 0; vx = 0; vy = 0; lastAcc = 0;
    viewerChoice = null;
    trail.length = 0;
    smoke.clear(); plumePts.clear(); contrail.clear();
    api.paused = false;
  },
  step(dt: number) {
    if (dt <= 0) return;
    let remaining = dt;
    while (remaining > 1e-9) {
      const h = Math.min(0.02, remaining);
      const m = massAt(simT);
      const thrust = thrustAt(simT);
      const pitch = pitchAt(simT);
      const grav = gravityAt(posY);
      const aT = thrust / m;
      const accX = aT * Math.sin(pitch);
      const accY = aT * Math.cos(pitch) - grav;
      vy += accY * h;
      vx += accX * h;
      posX += vx * h;
      posY += vy * h;
      if (posY < 0) { posY = 0; if (vy < 0) vy = 0; }
      simT += h;
      lastAcc = accY;
      remaining -= h;
    }
    trail.push({ x: posX, y: PAD_TOP + posY, z: 0 });
    if (trail.length > TRAIL_CAP) trail.splice(0, trail.length - TRAIL_CAP);
  },
  state() {
    return {
      t: simT,
      alt: posY,
      vel: vy,
      acc: lastAcc,
      pitch: pitchAt(simT),
      speed: currentSpeed(),
    };
  },
  trail,
  paused: false,
};
// eslint-disable-next-line @typescript-eslint/no-this-alias
const rocket = api;
(window as any).__rocket = rocket;

// ============================== overlay UI ==============================
const overlay = document.createElement('div');
overlay.style.cssText = 'position:fixed; top:12px; left:12px; z-index:10; font-family:ui-monospace,Menlo,Consolas,monospace; color:#fff; background:rgba(8,14,24,0.6); border:1px solid rgba(255,255,255,0.16); border-radius:12px; padding:12px 14px; backdrop-filter:blur(8px); min-width:236px;';
document.body.appendChild(overlay);

const titleEl = document.createElement('div');
titleEl.style.cssText = 'font-size:10px; letter-spacing:2px; color:#9fc1e8; margin-bottom:6px;';
titleEl.textContent = 'CAPE CANAVERAL · RANGE';
overlay.appendChild(titleEl);

const tplusEl = document.createElement('div');
tplusEl.style.cssText = 'font-size:26px; font-weight:700; color:#ffe9b0; letter-spacing:1px;';
overlay.appendChild(tplusEl);

const missionEl = document.createElement('div');
missionEl.style.cssText = 'font-size:12px; line-height:1.65; color:#e8edf4; margin-top:4px;';
overlay.appendChild(missionEl);

const btnRow = document.createElement('div');
btnRow.style.cssText = 'display:flex; gap:6px; margin-top:10px; flex-wrap:wrap; align-items:center;';
overlay.appendChild(btnRow);

function makeBtn(label: string, onClick: () => void) {
  const b = document.createElement('button');
  b.textContent = label;
  b.style.cssText = 'padding:4px 9px; font-size:11px; font-family:inherit; color:#dce6f2; background:rgba(255,255,255,0.10); border:1px solid rgba(255,255,255,0.25); border-radius:6px; cursor:pointer;';
  b.addEventListener('click', onClick);
  return b;
}
const pauseBtn = makeBtn('❚❚', () => { rocket.paused = !rocket.paused; });
const btn1 = makeBtn('x1', () => { viewerChoice = 1; });
const btn10 = makeBtn('x10', () => { viewerChoice = 10; });
const btn30 = makeBtn('x30', () => { viewerChoice = 30; });
const resetBtn = makeBtn('Reset', () => { rocket.reset(); });
btnRow.append(pauseBtn, btn1, btn10, btn30, resetBtn);

const hintEl = document.createElement('div');
hintEl.style.cssText = 'font-size:9px; color:#7e8fa5; margin-top:7px; letter-spacing:1px;';
hintEl.textContent = 'KEYS 1/2/3 = SPEED · SPACE = PAUSE';
overlay.appendChild(hintEl);

window.addEventListener('keydown', (e) => {
  if (e.code === 'Digit1') viewerChoice = 1;
  else if (e.code === 'Digit2') viewerChoice = 10;
  else if (e.code === 'Digit3') viewerChoice = 30;
  else if (e.code === 'Space') { rocket.paused = !rocket.paused; e.preventDefault(); }
});

function fmtT(t: number) {
  const m = Math.floor(t / 60);
  const s = t - m * 60;
  return `${String(m).padStart(2, '0')}:${s.toFixed(1).padStart(4, '0')}`;
}

let lastOverlayText = '';
function updateOverlay(st: { t: number; alt: number; vel: number; acc: number; pitch: number; speed: number }) {
  const speedNow = st.speed;
  const txt = [
    `T+ ${fmtT(st.t)}${rocket.paused ? '   ❚❚ PAUSED' : ''}`,
    `Altitude  ${(st.alt / 1000).toFixed(1)} km`,
    `Velocity  ${(Math.hypot(st.acc && 0, 0), 0)}`, // placeholder replaced below
    `Pitch     ${(st.pitch * 180 / Math.PI).toFixed(1)}°`,
    `Speed     x${speedNow}`,
  ];
  // real velocity (total speed) is what we want; recompute below
  void txt;
  const velKmS = (Math.hypot(vx, vy) / 1000).toFixed(2);
  const lines = [
    `T+ ${fmtT(st.t)}${rocket.paused ? '   · PAUSED' : ''}`,
    `Altitude   ${(st.alt / 1000).toFixed(1)} km`,
    `Velocity   ${velKmS} km/s`,
    `Pitch      ${(st.pitch * 180 / Math.PI).toFixed(1)}°`,
    `Speed      x${speedNow}`,
  ];
  const full = lines.join('|');
  if (full !== lastOverlayText) {
    lastOverlayText = full;
    tplusEl.textContent = lines[0];
    missionEl.innerHTML = lines.slice(1).map((l) => `<div>${l.replace(/  /g, '&nbsp;&nbsp;')}</div>`).join('');
  }
  pauseBtn.textContent = rocket.paused ? '▶' : '❚❚';
  const active = (b: HTMLButtonElement, on: boolean) => {
    b.style.background = on ? 'rgba(120,180,255,0.40)' : 'rgba(255,255,255,0.10)';
    b.style.borderColor = on ? '#9ecbff' : 'rgba(255,255,255,0.25)';
  };
  active(btn1, speedNow === 1);
  active(btn10, speedNow === 10);
  active(btn30, speedNow === 30);
}

// ============================== camera controller ==============================
const camPos = new THREE.Vector3(-34, 6, 44);
const camLook = new THREE.Vector3(0, 30, 0);
const tmpA = new THREE.Vector3();
const tmpB = new THREE.Vector3();
const nozzleWorld = new THREE.Vector3();

function updateCamera(elapsed: number, delta: number, st: { t: number; alt: number; pitch: number }, speedVec: THREE.Vector3, burning: boolean, _adv: number) {
  const rocketPos = tmpA.set(posX, PAD_TOP + st.alt, 0);

  // phase A: low camera near pad
  const swayX = Math.sin(elapsed * 0.13) * 2.5;
  const swayY = Math.sin(elapsed * 0.085) * 1.1;
  const A_POS = new THREE.Vector3(-34 + swayX, 6 + swayY, 44);
  const A_LOOK = new THREE.Vector3(posX * 0.45 + Math.sin(elapsed * 0.1) * 1.5, 26 + st.alt * 0.32, 0);

  // phase B: chase
  const velDir = speedVec.lengthSq() > 0.01 ? speedVec.clone().normalize() : new THREE.Vector3(0, 1, 0);
  const B_POS = rocketPos.clone().addScaledVector(velDir, -92).add(new THREE.Vector3(0, -6, 24));
  const B_LOOK = rocketPos.clone().addScaledVector(velDir, 34);

  const blend = THREE.MathUtils.smoothstep(st.alt, 80, 150);
  const targetPos = A_POS.lerp(B_POS, blend);
  const targetLook = A_LOOK.lerp(B_LOOK, blend);

  const kPos = 1 - Math.exp(-4.2 * delta);
  const kLook = 1 - Math.exp(-5.0 * delta);
  camPos.lerp(targetPos, kPos);
  camLook.lerp(targetLook, kLook);
  camera.position.copy(camPos);
  camera.lookAt(camLook);
}

// ============================== particles spawn helpers ==============================
let plumeAccum = 0, smokeAccum = 0;

function spawnPlumeParticles(count: number, thin: number) {
  const thrustDir = new THREE.Vector3(Math.sin(pitchAt(simT)), Math.cos(pitchAt(simT)), 0);
  rocketGroup.localToWorld(nozzleWorld.set(0, 0.15, 0));
  for (let i = 0; i < count; i++) {
    const jitter = () => (Math.random() - 0.5) * 4.2;
    const sp = (36 + Math.random() * 26) * (1 + 2.3 * thin);
    const dur = 0.75 + Math.random() * 0.85 + 1.1 * thin;
    plumePts.spawn({
      x: nozzleWorld.x + (Math.random() - 0.5) * 1.4,
      y: nozzleWorld.y + (Math.random() - 0.5) * 1.4,
      z: nozzleWorld.z + (Math.random() - 0.5) * 1.4,
      vx: -thrustDir.x * sp + jitter(),
      vy: -thrustDir.y * sp + jitter(),
      vz: -thrustDir.z * sp + jitter(),
      age: 0, life: dur,
      s0: 1.8 + Math.random() * 1.4 + thin * 2.4,
      s1: 6.5 + Math.random() * 4 + thin * 9,
      r: 1.0, g: 0.82, b: 0.5,
      r2: 0.78, g2: 0.78, b2: 0.82,
      a0: 0.85,
      buoy: 0, drag: 0.25,
      drift: false,
    });
  }
}

function spawnSmokeParticles(count: number, alt: number) {
  for (let i = 0; i < count; i++) {
    const bigBase = Math.random() < 0.28;
    let x: number, y: number, z: number, vx2: number, vy2: number, vz2: number, life: number;
    if (bigBase) {
      const a = Math.random() * Math.PI * 2;
      const rr = 15 + Math.random() * 9;
      x = Math.cos(a) * rr; z = Math.sin(a) * rr; y = 1.4 + Math.random() * 2.5;
      vx2 = Math.cos(a) * (5 + Math.random() * 7); vz2 = Math.sin(a) * (5 + Math.random() * 7);
      vy2 = 1.5 + Math.random() * 3.2;
      life = 5.5 + Math.random() * 4.5;
    } else {
      const side = Math.random() < 0.5 ? -1 : 1;
      x = (Math.random() - 0.5) * 3;
      y = 1.6 + Math.random() * 2.2;
      z = side * (20 + Math.random() * 4);
      vx2 = (Math.random() - 0.5) * 2.5;
      vy2 = 1.2 + Math.random() * 2.6;
      vz2 = side * (13 + Math.random() * 14);
      life = 5.5 + Math.random() * 4.5;
    }
    const warmth = Math.random() * 0.1;
    smoke.spawn({
      x, y, z, vx: vx2, vy: vy2, vz: vz2,
      age: 0, life,
      s0: 7 + Math.random() * 5,
      s1: 30 + Math.random() * 18,
      r: 0.96 - warmth, g: 0.95 - warmth, b: 0.94 - warmth,
      r2: 0.58, g2: 0.56, b2: 0.55,
      a0: 0.62,
      buoy: 4.5 + Math.random() * 2.5,
      drag: 0.62,
      drift: false,
    });
  }
  void alt;
}

function spawnContrailPoint() {
  rocketGroup.localToWorld(nozzleWorld.set(0, 0.4, 0));
  contrail.spawn({
    x: nozzleWorld.x, y: nozzleWorld.y, z: nozzleWorld.z,
    vx: 0, vy: 0, vz: 0,
    age: 0, life: 130,
    s0: 2.0, s1: 22,
    r: 0.95, g: 0.95, b: 0.97,
    r2: 0.95, g2: 0.95, b2: 0.97,
    a0: 0.5,
    buoy: 0, drag: 0,
    drift: true,
  });
}

// ============================== main loop ==============================
const clock = new THREE.Clock();
let firstFrame = false;

function loop() {
  const delta = Math.min(clock.getDelta(), 0.05);
  const elapsed = clock.elapsedTime;

  // physics
  let advanced = 0;
  if (!rocket.paused) {
    const sp = currentSpeed();
    const dt = Math.min(delta, 1 / 30) * sp;
    rocket.step(dt);
    advanced = dt;
  }
  const st = rocket.state();
  const alt = st.alt;
  const burning = thrustAt(st.t) > 0 && st.t < BURN_TIME;
  const thin = THREE.MathUtils.clamp(alt / 25000, 0, 1);
  const thrustFrac = burning ? thrustAt(st.t) / (1.3 * M0 * G0) : 0;

  // rocket transform
  rocketGroup.position.set(posX, PAD_TOP + alt, 0);
  rocketGroup.rotation.z = -st.pitch;

  // plume visuals
  plumeUniforms.uTime.value = elapsed;
  plumeUniforms.uIntensity.value = burning ? 0.9 + 0.1 * Math.sin(elapsed * 33.7) : 0;
  const flicker = 0.75 + 0.25 * (Math.sin(elapsed * 33.7) * 0.5 + Math.sin(elapsed * 17.3 + 1.7) * 0.3 + Math.sin(elapsed * 91.1 + 0.3) * 0.2);
  nozzleLight.intensity = burning ? 5000 * flicker * (0.45 + 0.55 * thrustFrac) : 0;
  const plumeLen = 9.5 * (1 + 3.4 * thin);
  const plumeWid = 1.5 * (1 + 1.7 * thin);
  plumeMesh.visible = burning;
  plumeCore.visible = burning;
  if (burning) {
    plumeMesh.scale.set(plumeWid, plumeLen, plumeWid);
    plumeMesh.position.set(0, 0.15 - plumeLen / 2, 0);
    plumeCore.scale.set(plumeWid * 0.35, 4.6 * (1 + 1.6 * thin), plumeWid * 0.35);
    plumeCore.position.set(0, 0.15 - 2.3 * (1 + 1.6 * thin), 0);
    (plumeCore.material as THREE.MeshBasicMaterial).opacity = 0.55 + 0.45 * flicker;
  }

  // spawn particles + advance
  if (advanced > 0) {
    if (burning) {
      plumeAccum += 210 * advanced;
      const plumeCount = Math.floor(plumeAccum);
      plumeAccum -= plumeCount;
      if (plumeCount > 0) spawnPlumeParticles(plumeCount, thin);

      const smokeRate = 150 * Math.max(0.12, 1 - alt / 380);
      smokeAccum += smokeRate * advanced;
      const smokeCount = Math.floor(smokeAccum);
      smokeAccum -= smokeCount;
      if (smokeCount > 0) spawnSmokeParticles(smokeCount, alt);

      spawnContrailPoint();
    }
    smoke.update(advanced);
    plumePts.update(advanced);
    contrail.update(advanced);
  }

  // atmosphere / sky by altitude
  const at = THREE.MathUtils.clamp(alt / 100000, 0, 1);
  const ease = at * at * (3 - 2 * at);
  const lerpC = (a: number, b: number, k: number, out: THREE.Color) => {
    out.setHex(a).lerp(tmpColorA.setHex(b), k);
    return out;
  };
  const tmpColorA = new THREE.Color();
  (skyUniforms.uZenith.value as THREE.Color).copy(lerpC(0x2b63c4, 0x010208, ease, skyUniforms.uZenith.value as THREE.Color));
  (skyUniforms.uHorizon.value as THREE.Color).copy(lerpC(0xc3d5e8, 0x070d1f, ease, skyUniforms.uHorizon.value as THREE.Color));
  (skyUniforms.uBelow.value as THREE.Color).copy(lerpC(0x9aa8b8, 0x02040a, ease, skyUniforms.uBelow.value as THREE.Color));
  fog.color.copy(skyUniforms.uHorizon.value as THREE.Color);
  fog.density = 0.00018 * Math.exp(-alt / 9000) + 0.0000002;
  hemi.intensity = 0.55 - 0.37 * ease;
  waterUniforms.uFogColor.value.copy(fog.color);
  waterUniforms.uFogDensity.value = fog.density;
  waterUniforms.uTime.value = elapsed;
  starMat.opacity = THREE.MathUtils.clamp((alt - 60000) / 40000, 0, 1) * 0.95;

  // sun follows rocket for stable shadows
  sunTarget.position.set(posX, 0, 0);
  sunTarget.updateMatrixWorld();
  sun.position.copy(sunTarget.position).addScaledVector(SUN_DIR, 2400);

  // stars follow camera
  stars.position.copy(camera.position);
  sky.position.copy(camera.position);

  // beacons blink
  const tNow = elapsed;
  beacons.forEach((b, i) => {
    const m = b.material as THREE.MeshStandardMaterial;
    m.emissiveIntensity = (tNow * 1.2 + i * 0.7) % 1.6 > 0.8 ? 2.4 : 0.25;
  });

  // camera
  const speedVec = new THREE.Vector3(vx, vy, 0);
  updateCamera(elapsed, delta, st, speedVec, burning, advanced);

  // overlay
  updateOverlay(st);

  composer.render();

  if (!firstFrame) {
    firstFrame = true;
    (window as any).__ready = true;
  }
}
renderer.setAnimationLoop(loop);

// ============================== expose + resize ==============================
(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});
```