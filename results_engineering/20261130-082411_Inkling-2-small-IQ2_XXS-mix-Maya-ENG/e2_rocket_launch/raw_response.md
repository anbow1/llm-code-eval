```ts
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ---------------------------------------------------------------------------
// CONSTANTS
// ---------------------------------------------------------------------------
const G0 = 9.81;
const RE = 6_371_000;
const M0 = 550_000;
const DRY = 220_000;
const BURN = 200;
const T0 = 1.3 * M0 * G0;
const PAD_BASE = 1.75; // rocket base y at liftoff
const PAD_TOP = 1.6;   // slab top

// ---------------------------------------------------------------------------
// RENDERER / SCENE / CAMERA
// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.62;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfd8dc, 1500, 42000);

const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.5, 1.3e6);
camera.position.set(46, 6.2, 40);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

// Environment lighting (PBR reflections)
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---------------------------------------------------------------------------
// SUN / SKY / LIGHTS
// ---------------------------------------------------------------------------
const sunDir = new THREE.Vector3().setFromSphericalCoords(
  1,
  THREE.MathUtils.degToRad(90 - 24),
  THREE.MathUtils.degToRad(105)
);

const sky = new Sky();
sky.scale.setScalar(6.5e5);
sky.frustumCulled = false;
sky.material.uniforms['turbidity'].value = 8;
sky.material.uniforms['rayleigh'].value = 2.0;
sky.material.uniforms['mieCoefficient'].value = 0.005;
sky.material.uniforms['mieDirectionalG'].value = 0.8;
sky.material.uniforms['sunPosition'].value.copy(sunDir);
scene.add(sky);

// Space dome (fades in with altitude)
const spaceDomeMat = new THREE.MeshBasicMaterial({
  color: 0x01030a, transparent: true, opacity: 0,
  side: THREE.BackSide, depthWrite: false, fog: false,
});
const spaceDome = new THREE.Mesh(new THREE.SphereGeometry(5.2e5, 32, 18), spaceDomeMat);
spaceDome.frustumCulled = false;
spaceDome.renderOrder = 1;
scene.add(spaceDome);

// Stars (two sizes, fade in above ~65 km)
function makeStars(count: number, size: number, color: number): THREE.Points {
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const u = Math.random() * 2 - 1;
    const th = Math.random() * Math.PI * 2;
    const s = Math.sqrt(1 - u * u);
    const r = 4.3e5;
    pos[i * 3] = Math.cos(th) * s * r;
    pos[i * 3 + 1] = u * r;
    pos[i * 3 + 2] = Math.sin(th) * s * r;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({
    color, size, sizeAttenuation: false, transparent: true,
    opacity: 0, depthWrite: false, fog: false,
  });
  const pts = new THREE.Points(g, m);
  pts.frustumCulled = false;
  pts.renderOrder = 2;
  scene.add(pts);
  return pts;
}
const stars1 = makeStars(3200, 1.5, 0xffffff);
const stars2 = makeStars(280, 2.8, 0xcfe0ff);

const sunLight = new THREE.DirectionalLight(0xfff1dd, 2.6);
sunLight.position.copy(sunDir).multiplyScalar(240);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -48;
sunLight.shadow.camera.right = 48;
sunLight.shadow.camera.top = 60;
sunLight.shadow.camera.bottom = -10;
sunLight.shadow.camera.near = 20;
sunLight.shadow.camera.far = 520;
sunLight.shadow.bias = -0.0006;
scene.add(sunLight);
scene.add(sunLight.target);

const hemi = new THREE.HemisphereLight(0xbcd2de, 0x3f4a38, 0.65);
scene.add(hemi);

// ---------------------------------------------------------------------------
// CANVAS TEXTURES
// ---------------------------------------------------------------------------
function makeCanvas(w: number, h: number, fn: (ctx: CanvasRenderingContext2D, w: number, h: number) => void): HTMLCanvasElement {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const ctx = c.getContext('2d')!;
  fn(ctx, w, h);
  return c;
}
function tex(c: HTMLCanvasElement, repeatX = 1, repeatY = 1, srgb = true): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeatX, repeatY);
  t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const concreteCanvas = makeCanvas(256, 256, (ctx, w, h) => {
  ctx.fillStyle = '#9a9a92'; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 2400; i++) {
    const g = 120 + Math.random() * 90;
    ctx.fillStyle = `rgba(${g},${g},${g - 4},0.4)`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1 + Math.random() * 2);
  }
  for (let i = 0; i < 10; i++) { // stains
    const x = Math.random() * w, y = Math.random() * h, r = 15 + Math.random() * 45;
    const gr = ctx.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(60,60,56,0.35)'); gr.addColorStop(1, 'rgba(60,60,56,0)');
    ctx.fillStyle = gr; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  ctx.strokeStyle = 'rgba(60,60,58,0.55)'; ctx.lineWidth = 1.2;
  for (let i = 0; i < 6; i++) { // cracks
    ctx.beginPath();
    let x = Math.random() * w, y = Math.random() * h;
    ctx.moveTo(x, y);
    for (let j = 0; j < 6; j++) { x += (Math.random() - 0.5) * 60; y += (Math.random() - 0.5) * 60; ctx.lineTo(x, y); }
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(70,70,66,0.7)'; ctx.lineWidth = 2; // expansion joints
  ctx.beginPath(); ctx.moveTo(w / 2, 0); ctx.lineTo(w / 2, h); ctx.moveTo(0, h / 2); ctx.lineTo(w, h / 2); ctx.stroke();
});
const concreteTex = tex(concreteCanvas, 2, 1.4);

const groundCanvas = makeCanvas(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#465a36'; ctx.fillRect(0, 0, w, h);
  const greens = ['#3c4f2f', '#4f6238', '#566b3e', '#5d6b40', '#42523a', '#39482c'];
  for (let i = 0; i < 1500; i++) {
    ctx.fillStyle = greens[(Math.random() * greens.length) | 0];
    ctx.globalAlpha = 0.45 + Math.random() * 0.4;
    const x = Math.random() * w, y = Math.random() * h;
    ctx.beginPath();
    ctx.ellipse(x, y, 4 + Math.random() * 22, 3 + Math.random() * 12, Math.random() * Math.PI, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
  for (let i = 0; i < 70; i++) { // dry sandy patches
    ctx.fillStyle = '#6f6a44'; ctx.globalAlpha = 0.5;
    ctx.beginPath();
    ctx.ellipse(Math.random() * w, Math.random() * h, 3 + Math.random() * 10, 2 + Math.random() * 6, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
});
const groundTex = tex(groundCanvas, 170, 130);

const asphaltCanvas = makeCanvas(128, 128, (ctx, w, h) => {
  ctx.fillStyle = '#2e2e30'; ctx.fillRect(0, 0, w, h);
  for (let i = 0; i < 700; i++) {
    const g = 30 + Math.random() * 60;
    ctx.fillStyle = `rgba(${g},${g},${g},0.5)`;
    ctx.fillRect(Math.random() * w, Math.random() * h, 1.5, 1.5);
  }
});
const asphaltTex = tex(asphaltCanvas, 6, 1);

function drawFlag(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number) {
  const stripeH = h / 13;
  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#a8352a' : '#e8e6df';
    ctx.fillRect(x, y + i * stripeH, w, stripeH + 0.5);
  }
  ctx.fillStyle = '#26355c';
  ctx.fillRect(x, y, w * 0.42, stripeH * 7);
  ctx.fillStyle = '#e8e6df';
  for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) {
    ctx.beginPath();
    ctx.arc(x + w * 0.045 + c * w * 0.062, y + stripeH * 0.6 + r * stripeH * 1.25, w * 0.011, 0, Math.PI * 2);
    ctx.fill();
  }
}
const rocketCanvas = makeCanvas(1024, 1024, (ctx, w, h) => {
  ctx.fillStyle = '#f2f3ef'; ctx.fillRect(0, 0, w, h);
  // subtle vertical panel seams
  ctx.fillStyle = 'rgba(0,0,0,0.05)';
  for (let i = 0; i < 40; i++) ctx.fillRect(Math.random() * w, 0, 1.5, h);
  // horizontal panel lines
  ctx.fillStyle = 'rgba(0,0,0,0.14)';
  for (let y = 96; y < h; y += 110) ctx.fillRect(0, y, w, 3);
  // dark band near the top (interstage side)
  ctx.fillStyle = '#16181b'; ctx.fillRect(0, 18, w, 46);
  for (let side = 0; side < 2; side++) {
    const ox = side * 512;
    // flag
    drawFlag(ctx, ox + 66, 132, 190, 128);
    // vertical FALCON 9 lettering
    ctx.save();
    ctx.translate(ox + 176, 640);
    ctx.rotate(-Math.PI / 2);
    ctx.font = '900 138px "Arial Black", Arial, sans-serif';
    ctx.fillStyle = '#141414';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('FALCON 9', 0, 0);
    ctx.restore();
    // small print
    ctx.font = '600 26px Arial, sans-serif';
    ctx.fillStyle = '#3a3a3a';
    ctx.textAlign = 'center';
    ctx.fillText('CAPE CANAVERAL · LC-39A', ox + 256, 1000);
  }
});
const rocketTex = tex(rocketCanvas, 1, 1);
rocketTex.wrapS = THREE.RepeatWrapping; rocketTex.wrapT = THREE.ClampToEdgeWrapping;

// soft radial texture (smoke sprites, cloud sprites, mach diamonds)
const softCanvas = makeCanvas(128, 128, (ctx, w, h) => {
  const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.35, 'rgba(255,255,255,0.75)');
  g.addColorStop(0.75, 'rgba(255,255,255,0.18)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
});
const softTex = new THREE.CanvasTexture(softCanvas);
softTex.colorSpace = THREE.SRGBColorSpace;

// contrail gradient (across ribbon width)
const contrailCanvas = makeCanvas(16, 64, (ctx, w, h) => {
  const g = ctx.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#000000');
  g.addColorStop(0.5, '#ffffff');
  g.addColorStop(1, '#000000');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
});
const contrailAlpha = new THREE.CanvasTexture(contrailCanvas);

// ---------------------------------------------------------------------------
// GROUND / OCEAN / BEACH / ROADS / BUILDINGS / SCRUB
// ---------------------------------------------------------------------------
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(500_000, 400_000),
  new THREE.MeshStandardMaterial({ map: groundTex, roughness: 0.96, metalness: 0.0 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = 0;
ground.receiveShadow = true;
scene.add(ground);

const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(420_000, 420_000),
  new THREE.MeshStandardMaterial({ color: 0x14415a, roughness: 0.16, metalness: 0.72, envMapIntensity: 0.8 })
);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(900 + 210_000, 0.1, 0);
scene.add(ocean);

const beach = new THREE.Mesh(
  new THREE.BoxGeometry(80, 0.24, 400_000),
  new THREE.MeshStandardMaterial({ color: 0xcabd93, roughness: 0.95 })
);
beach.position.set(880, 0.08, 0);
scene.add(beach);

function road(w: number, l: number, x: number, z: number, rotY = 0) {
  const r = new THREE.Mesh(
    new THREE.BoxGeometry(w, 0.32, l),
    new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: 0.9 })
  );
  r.position.set(x, 0.16, z);
  r.rotation.y = rotY;
  r.receiveShadow = true;
  scene.add(r);
}
road(7, 170, -105, 0, Math.PI / 2);   // east-west from pad
road(6.5, 210, -60, -95, 0);          // north-south
road(6.5, 150, -60, 95, 0);           // north-south branch

const bldgWhite = new THREE.MeshStandardMaterial({ color: 0xe9e9e4, roughness: 0.6 });
const bldgGrey = new THREE.MeshStandardMaterial({ color: 0xb9bebF, roughness: 0.7 });
function building(w: number, h: number, d: number, x: number, z: number, mat: THREE.Material, roofMat?: THREE.Material) {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  b.position.set(x, h / 2, z);
  b.castShadow = true; b.receiveShadow = true;
  scene.add(b);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(w + 0.6, 0.5, d + 0.6), roofMat ?? bldgGrey);
  roof.position.set(x, h + 0.25, z);
  scene.add(roof);
  return b;
}
building(26, 6.5, 12, -55, -38, bldgWhite);            // low blockhouse
building(11, 4, 8, -28, 42, bldgWhite);
const hang = building(34, 26, 22, -105, -12, new THREE.MeshStandardMaterial({ color: 0xdfe4e8, roughness: 0.55 }));
const stripe = new THREE.Mesh(new THREE.BoxGeometry(34.2, 3.5, 22.2), new THREE.MeshStandardMaterial({ color: 0x2a4d7a, roughness: 0.6 }));
stripe.position.set(-105, 15, -12); scene.add(stripe); void hang;
// spherical fuel tanks
for (const [tx, tz] of [[-38, 28], [-46, 18], [-38, 18]]) {
  const tank = new THREE.Mesh(new THREE.SphereGeometry(3.6, 20, 14), new THREE.MeshStandardMaterial({ color: 0xf0f0ea, roughness: 0.35, metalness: 0.1 }));
  tank.position.set(tx, 3.6, tz);
  tank.castShadow = true;
  scene.add(tank);
}
// small comms masts
for (const [mx, mz, mh] of [[-20, -52, 14], [26, 58, 11]]) {
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.4, mh, 8), bldgGrey);
  mast.position.set(mx, mh / 2, mz);
  mast.castShadow = true;
  scene.add(mast);
}

// scrub vegetation (instanced)
{
  const geo = new THREE.IcosahedronGeometry(0.55, 0);
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 });
  const scrub = new THREE.InstancedMesh(geo, mat, 650);
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  const palette = [0x3a4f2c, 0x465a33, 0x2f4226, 0x55663a, 0x4d5230];
  let placed = 0, guard = 0;
  while (placed < 650 && guard++ < 5000) {
    const r = 46 + Math.pow(Math.random(), 1.6) * 1700;
    const a = Math.random() * Math.PI * 2;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (x > 880) continue;                      // ocean
    if (Math.abs(z) < 4.5 && x < -20 && x > -200) continue; // road corridor
    dummy.position.set(x, 0.35, z);
    dummy.scale.set(0.7 + Math.random() * 1.9, 0.35 + Math.random() * 0.75, 0.7 + Math.random() * 1.9);
    dummy.rotation.y = Math.random() * Math.PI * 2;
    dummy.updateMatrix();
    scrub.setMatrixAt(placed, dummy.matrix);
    col.setHex(palette[(Math.random() * palette.length) | 0]).multiplyScalar(0.8 + Math.random() * 0.5);
    scrub.setColorAt(placed, col);
    placed++;
  }
  scrub.count = placed;
  scrub.instanceMatrix.needsUpdate = true;
  if (scrub.instanceColor) scrub.instanceColor.needsUpdate = true;
  scene.add(scrub);
}

// ---------------------------------------------------------------------------
// LAUNCH PAD: slabs, flame trench, mount, tower, lightning masts
// ---------------------------------------------------------------------------
const concreteMat = new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.9, metalness: 0.02 });
const darkSteel = new THREE.MeshStandardMaterial({ color: 0x3a3a40, roughness: 0.55, metalness: 0.7 });

// two slabs separated by a 7 m trench along z
for (const sx of [-1, 1]) {
  const slab = new THREE.Mesh(new THREE.BoxGeometry(18.5, PAD_TOP, 26), concreteMat);
  slab.position.set(sx * (3.5 + 9.25), PAD_TOP / 2, 0);
  slab.castShadow = true; slab.receiveShadow = true;
  scene.add(slab);
}
// trench floor + deflectors
const pit = new THREE.Mesh(new THREE.BoxGeometry(7, 0.25, 26), new THREE.MeshStandardMaterial({ color: 0x1d1d20, roughness: 1 }));
pit.position.set(0, 0.12, 0);
scene.add(pit);
for (const sz of [-1, 1]) {
  const defl = new THREE.Mesh(new THREE.BoxGeometry(6.4, 1.5, 2.3), darkSteel);
  defl.position.set(0, 0.95, sz * 1.35);
  defl.rotation.x = -sz * 0.72;
  defl.castShadow = true;
  scene.add(defl);
}
// launch mount posts
for (const px of [-1.05, 1.05]) {
  const post = new THREE.Mesh(new THREE.BoxGeometry(0.65, 1.15, 0.8), darkSteel);
  post.position.set(px, PAD_TOP + 0.57, 0);
  post.castShadow = true;
  scene.add(post);
}
// asphalt apron around pad
const apron = new THREE.Mesh(new THREE.BoxGeometry(64, 0.3, 44), new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: 0.95 }));
apron.position.set(0, 0.15, 0);
apron.receiveShadow = true;
scene.add(apron);

// --- lattice launch/umbilical tower ---
const tower = new THREE.Group();
const steelMat = new THREE.MeshStandardMaterial({ color: 0xb9bdc4, roughness: 0.5, metalness: 0.62 });
const redMat = new THREE.MeshStandardMaterial({ color: 0xb23a2c, roughness: 0.55, metalness: 0.35 });
const towerX = 6.0, towerZ = 0, towerBase = PAD_TOP, towerH = 54;
{
  const legGeo = new THREE.CylinderGeometry(0.22, 0.26, towerH, 10);
  for (const lx of [-1.5, 1.5]) for (const lz of [-1.5, 1.5]) {
    const leg = new THREE.Mesh(legGeo, steelMat);
    leg.position.set(towerX + lx, towerBase + towerH / 2, towerZ + lz);
    leg.castShadow = true;
    tower.add(leg);
  }
  const beamMat = steelMat;
  const diagLen = Math.hypot(3, 3);
  for (let y = towerBase + 1.5; y < towerBase + towerH - 1; y += 3) {
    const useRed = (Math.floor((y - towerBase) / 3) % 4) === 2;
    const m = useRed ? redMat : beamMat;
    // horizontal beams on 4 faces
    for (const s of [-1, 1]) {
      const bx = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.22, 3.0), m);
      bx.position.set(towerX + s * 1.5, y, towerZ); bx.castShadow = true; tower.add(bx);
      const bz = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.22, 0.2), m);
      bz.position.set(towerX, y, towerZ + s * 1.5); bz.castShadow = true; tower.add(bz);
    }
    // diagonal braces (alternating)
    const sign = (Math.floor((y - towerBase) / 3) % 2) === 0 ? 1 : -1;
    for (const s of [-1, 1]) {
      const d1 = new THREE.Mesh(new THREE.BoxGeometry(0.16, diagLen, 0.16), m);
      d1.position.set(towerX + s * 1.5, y + 1.5, towerZ);
      d1.rotation.x = sign * (Math.PI / 4);
      tower.add(d1);
      const d2 = new THREE.Mesh(new THREE.BoxGeometry(0.16, diagLen, 0.16), m);
      d2.position.set(towerX, y + 1.5, towerZ + s * 1.5);
      d2.rotation.z = -sign * (Math.PI / 4);
      tower.add(d2);
    }
  }
  // top platform + crane mast
  const top = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.35, 4.4), steelMat);
  top.position.set(towerX, towerBase + towerH + 0.17, towerZ);
  top.castShadow = true; tower.add(top);
  const crane = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.34, 5.5, 8), redMat);
  crane.position.set(towerX, towerBase + towerH + 3.1, towerZ);
  crane.castShadow = true; tower.add(crane);
  // umbilical arms reaching toward the rocket
  const armMat = new THREE.MeshStandardMaterial({ color: 0xe8e4d8, roughness: 0.5 });
  for (const ay of [PAD_BASE + 14, PAD_BASE + 47]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.55, 0.55), armMat);
    arm.position.set(towerX - 1.5 - 1.7 + 1.2, ay, 0);
    arm.castShadow = true; tower.add(arm);
  }
  // red aviation beacon
  const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.32, 10, 8),
    new THREE.MeshStandardMaterial({ color: 0x330000, emissive: 0xff2222, emissiveIntensity: 2.4 }));
  beacon.position.set(towerX, towerBase + towerH + 6.2, towerZ);
  tower.add(beacon);
}
scene.add(tower);

// --- lightning masts ---
function mast(x: number, z: number, h: number) {
  const g = new THREE.Group();
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.62, h, 12),
    new THREE.MeshStandardMaterial({ color: 0xdde2e6, roughness: 0.5, metalness: 0.35 }));
  shaft.position.y = PAD_TOP + h / 2;
  shaft.castShadow = true;
  g.add(shaft);
  for (const f of [0.36, 0.68]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.55 * (1 - f * 0.4), 0.07, 6, 16),
      new THREE.MeshStandardMaterial({ color: 0xc7ccd2, roughness: 0.5, metalness: 0.4 }));
    ring.rotation.x = Math.PI / 2;
    ring.position.y = PAD_TOP + h * f;
    g.add(ring);
  }
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.3, 2.6, 8),
    new THREE.MeshStandardMaterial({ color: 0xdde2e6, roughness: 0.4, metalness: 0.5 }));
  tip.position.y = PAD_TOP + h + 1.3;
  g.add(tip);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6),
    new THREE.MeshStandardMaterial({ color: 0x220000, emissive: 0xff3311, emissiveIntensity: 2.0 }));
  lamp.position.y = PAD_TOP + h + 2.7;
  g.add(lamp);
  g.position.set(x, 0, z);
  scene.add(g);
}
mast(-26, -19, 58); mast(26, -19, 62); mast(-26, 19, 60); mast(26, 19, 57);

// ---------------------------------------------------------------------------
// ROCKET (origin at nozzle base)
// ---------------------------------------------------------------------------
const rocketGroup = new THREE.Group();
{
  const whiteMat = new THREE.MeshStandardMaterial({
    map: rocketTex, roughness: 0.32, metalness: 0.06, envMapIntensity: 0.6,
  });
  const whitePlain = new THREE.MeshStandardMaterial({
    color: 0xf2f3ef, roughness: 0.3, metalness: 0.06, envMapIntensity: 0.6,
  });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x26262b, roughness: 0.5, metalness: 0.55, envMapIntensity: 0.4 });
  const darkerMat = new THREE.MeshStandardMaterial({ color: 0x17181b, roughness: 0.55, metalness: 0.3 });

  // engine skirt
  const skirt = new THREE.Mesh(new THREE.CylinderGeometry(1.88, 1.94, 2.4, 28), darkMat);
  skirt.position.y = 2.35; rocketGroup.add(skirt);
  // nozzles (8 outer + 1 center)
  const nozGeo = new THREE.CylinderGeometry(0.30, 0.68, 1.7, 14);
  const nozMat = new THREE.MeshStandardMaterial({ color: 0x3d3d44, roughness: 0.35, metalness: 0.85 });
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const n = new THREE.Mesh(nozGeo, nozMat);
    n.position.set(Math.cos(a) * 1.12, 0.88, Math.sin(a) * 1.12);
    rocketGroup.add(n);
  }
  const nC = new THREE.Mesh(nozGeo, nozMat); nC.position.set(0, 0.88, 0); rocketGroup.add(nC);
  // stage 1
  const s1 = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 40, 30), whiteMat);
  s1.position.y = 3.55 + 20; rocketGroup.add(s1);
  // interstage (dark) — the "darker band"
  const inter = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 2.3, 30), darkerMat);
  inter.position.y = 43.55 + 1.15; rocketGroup.add(inter);
  // stage 2
  const s2 = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 9, 30), whitePlain);
  s2.position.y = 45.85 + 4.5; rocketGroup.add(s2);
  // fairing (lathe)
  const pts: THREE.Vector2[] = [];
  const FH = 15.2, R = 1.85;
  for (let i = 0; i <= 30; i++) {
    const t = i / 30;
    const r = R * Math.pow(Math.max(0, 1 - Math.pow(t, 2.35)), 0.62);
    pts.push(new THREE.Vector2(Math.max(r, 0.02), t * FH));
  }
  const fairing = new THREE.Mesh(new THREE.LatheGeometry(pts, 30), whitePlain);
  fairing.position.y = 54.85;
  rocketGroup.add(fairing);

  rocketGroup.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; } });
}
rocketGroup.position.set(0, PAD_BASE, 0);
scene.add(rocketGroup);

// engine glow disc (flickers at liftoff)
const glowMat = new THREE.MeshBasicMaterial({ color: 0xff8a2a, transparent: true, opacity: 0.9 });
const glowDisc = new THREE.Mesh(new THREE.CircleGeometry(0.62, 20), glowMat);
glowDisc.rotation.x = Math.PI / 2;
glowDisc.position.y = 0.16;
rocketGroup.add(glowDisc);

// ---------------------------------------------------------------------------
// FLAME PLUME (shader cone) + MACH DIAMONDS
// ---------------------------------------------------------------------------
const plumeUniforms = {
  uTime: { value: 0 },
  uOn: { value: 1 },
  uGain: { value: 1.0 },
};
const plumeMat = new THREE.ShaderMaterial({
  uniforms: plumeUniforms,
  vertexShader: `
    varying vec2 vUv;
    varying vec3 vNormal;
    varying vec3 vView;
    void main() {
      vUv = uv;
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vNormal = normalize(mat3(modelMatrix) * normal);
      vView = normalize(cameraPosition - wp.xyz);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`,
  fragmentShader: `
    uniform float uTime;
    uniform float uOn;
    uniform float uGain;
    varying vec2 vUv;
    varying vec3 vNormal;
    varying vec3 vView;
    void main() {
      float axial = vUv.y; // 0 at one end, 1 at other (symmetric profile)
      float flick = 0.78 + 0.22 * sin(uTime * 39.0 + axial * 17.0)
                  + 0.12 * sin(uTime * 63.0 + axial * 33.0);
      // white-hot core -> orange -> deep orange tip
      vec3 col = mix(vec3(1.0, 0.98, 0.92), vec3(1.0, 0.72, 0.22), smoothstep(0.15, 0.55, axial));
      col = mix(col, vec3(0.92, 0.36, 0.08), smoothstep(0.55, 1.0, axial));
      // mach diamond banding
      float banding = 1.0 + 0.45 * max(0.0, sin(axial * 34.0 - uTime * 22.0)) * smoothstep(0.75, 0.25, axial);
      col *= banding;
      // soft silhouette edges
      float edge = abs(dot(normalize(vNormal), normalize(vView)));
      float a = uOn * flick * pow(edge, 0.85);
      a *= smoothstep(0.0, 0.10, axial) * (1.0 - smoothstep(0.62, 1.0, axial));
      gl_FragColor = vec4(col * (1.5 * uGain) * flick, a);
    }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
});
const plumeGroup = new THREE.Group();
const plumeOuterGeo = new THREE.CylinderGeometry(0.72, 1.55, 1, 22, 1, true);
const plumeOuter = new THREE.Mesh(plumeOuterGeo, plumeMat);
plumeOuter.position.y = -0.5;
plumeGroup.add(plumeOuter);
const plumeInnerUniforms = { uTime: plumeUniforms.uTime, uOn: plumeUniforms.uOn, uGain: { value: 1.8 } };
const plumeInnerMat = plumeMat.clone();
plumeInnerMat.uniforms = plumeInnerUniforms as any;
const plumeInner = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.88, 1, 16, 1, true), plumeInnerMat);
plumeInner.position.y = -0.46;
plumeGroup.add(plumeInner);
rocketGroup.add(plumeGroup);

const machGroup = new THREE.Group();
const machSprites: THREE.Sprite[] = [];
for (let i = 0; i < 3; i++) {
  const sm = new THREE.SpriteMaterial({
    map: softTex, color: 0xffd9a0, transparent: true, opacity: 0.7,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  const s = new THREE.Sprite(sm);
  s.position.y = -2.2 - i * 1.75;
  s.scale.set(1.15 - i * 0.32, 0.62 - i * 0.16, 1);
  machGroup.add(s);
  machSprites.push(s);
}
rocketGroup.add(machGroup);

// flickering fire light
const fireLight = new THREE.PointLight(0xffc078, 0, 0, 2);
fireLight.position.set(0, 1.2, 0);
rocketGroup.add(fireLight);

// ---------------------------------------------------------------------------
// SMOKE PARTICLES (shader points)
// ---------------------------------------------------------------------------
const MAXP = 850;
const pPos = new Float32Array(MAXP * 3);
const pVel = new Float32Array(MAXP * 3);
const pSize = new Float32Array(MAXP);
const pSize0 = new Float32Array(MAXP);
const pGrow = new Float32Array(MAXP);
const pAge = new Float32Array(MAXP);
const pLife = new Float32Array(MAXP);
const pAlpha = new Float32Array(MAXP);
const pBaseA = new Float32Array(MAXP);
const pTint = new Float32Array(MAXP);
let pActive = 0;

const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(pSize, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aAlpha', new THREE.BufferAttribute(pAlpha, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aTint', new THREE.BufferAttribute(pTint, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setDrawRange(0, 0);
const smokeUniforms = { uScale: { value: 600 } };
const smokeMat = new THREE.ShaderMaterial({
  uniforms: smokeUniforms,
  vertexShader: `
    attribute float aSize;
    attribute float aAlpha;
    attribute float aTint;
    uniform float uScale;
    varying float vAlpha;
    varying float vTint;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = aSize * uScale / max(1.0, -mv.z);
      gl_Position = projectionMatrix * mv;
      vAlpha = aAlpha;
      vTint = aTint;
    }`,
  fragmentShader: `
    varying float vAlpha;
    varying float vTint;
    void main() {
      vec2 uv = gl_PointCoord - vec2(0.5);
      float d = length(uv);
      float a = smoothstep(0.5, 0.08, d);
      a = pow(a, 1.35) * vAlpha;
      if (a < 0.012) discard;
      vec3 col = mix(vec3(0.92, 0.92, 0.90), vec3(1.0, 0.78, 0.52), vTint);
      gl_FragColor = vec4(col, a);
    }`,
  transparent: true, depthWrite: false,
});
const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled = false;
smokePoints.renderOrder = 5;
scene.add(smokePoints);

function spawnPuff() {
  if (pActive >= MAXP) return;
  const i = pActive++;
  const side = Math.random() < 0.5 ? -1 : 1;
  const i3 = i * 3;
  pPos[i3] = (Math.random() - 0.5) * 2.4;
  pPos[i3 + 1] = 0.9 + Math.random() * 1.3;
  pPos[i3 + 2] = side * (12.2 + Math.random() * 1.2);
  pVel[i3] = -0.8 + (Math.random() - 0.5) * 1.8;
  pVel[i3 + 1] = 0.5 + Math.random() * 1.1;
  pVel[i3 + 2] = side * (6.5 + Math.random() * 6.5);
  pSize0[i] = 2.6 + Math.random() * 3.4;
  pGrow[i] = 2.4 + Math.random() * 1.8;
  pSize[i] = pSize0[i];
  pAge[i] = 0;
  pLife[i] = 5.5 + Math.random() * 4.5;
  pBaseA[i] = 0.55 + Math.random() * 0.3;
  pAlpha[i] = 0;
  pTint[i] = Math.random() * 0.35;
}
function killPuff(i: number) {
  const last = --pActive;
  if (i !== last) {
    const a = i * 3, b = last * 3;
    pPos[a] = pPos[b]; pPos[a + 1] = pPos[b + 1]; pPos[a + 2] = pPos[b + 2];
    pVel[a] = pVel[b]; pVel[a + 1] = pVel[b + 1]; pVel[a + 2] = pVel[b + 2];
    pSize[i] = pSize[last]; pSize0[i] = pSize0[last]; pGrow[i] = pGrow[last];
    pAge[i] = pAge[last]; pLife[i] = pLife[last]; pAlpha[i] = pAlpha[last];
    pBaseA[i] = pBaseA[last]; pTint[i] = pTint[last];
  }
}
function clearPuffs() { pActive = 0; smokeGeo.setDrawRange(0, 0); }
function updateSmoke(dt: number) {
  for (let i = 0; i < pActive; i++) {
    pAge[i] += dt;
    if (pAge[i] >= pLife[i]) { killPuff(i); i--; continue; }
    const i3 = i * 3;
    pVel[i3 + 1] += 0.55 * dt;             // buoyancy
    const drag = Math.max(0, 1 - 0.32 * dt);
    pVel[i3] *= drag; pVel[i3 + 1] *= drag; pVel[i3 + 2] *= drag;
    pPos[i3] += pVel[i3] * dt;
    pPos[i3 + 1] += pVel[i3 + 1] * dt;
    pPos[i3 + 2] += pVel[i3 + 2] * dt;
    if (pPos[i3 + 1] < 0.45) { pPos[i3 + 1] = 0.45; pVel[i3 + 1] *= -0.15; }
    pSize[i] = pSize0[i] + pGrow[i] * pAge[i];
    const f = pAge[i] / pLife[i];
    pAlpha[i] = pBaseA[i] * Math.pow(Math.sin(Math.PI * f), 0.75);
  }
  (smokeGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('aSize') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('aAlpha') as THREE.BufferAttribute).needsUpdate = true;
  (smokeGeo.getAttribute('aTint') as THREE.BufferAttribute).needsUpdate = true;
  smokeGeo.setDrawRange(0, pActive);
}

// ---------------------------------------------------------------------------
// CONTRAIL RIBBON (from rocket trail points)
// ---------------------------------------------------------------------------
const MAXC = 220;
const contrailPos = new Float32Array(MAXC * 2 * 3);
const contrailUv = new Float32Array(MAXC * 2 * 2);
const contrailGeo = new THREE.BufferGeometry();
contrailGeo.setAttribute('position', new THREE.BufferAttribute(contrailPos, 3).setUsage(THREE.DynamicDrawUsage));
contrailGeo.setAttribute('uv', new THREE.BufferAttribute(contrailUv, 2).setUsage(THREE.DynamicDrawUsage));
{
  const idx = new Uint16Array((MAXC - 1) * 6);
  for (let i = 0; i < MAXC - 1; i++) {
    const b = i * 2, o = i * 6;
    idx[o] = b; idx[o + 1] = b + 1; idx[o + 2] = b + 2;
    idx[o + 3] = b + 1; idx[o + 4] = b + 3; idx[o + 5] = b + 2;
  }
  contrailGeo.setIndex(new THREE.BufferAttribute(idx, 1));
}
contrailGeo.setDrawRange(0, 0);
const contrailMat = new THREE.MeshBasicMaterial({
  color: 0xf5fbff, transparent: true, opacity: 0.82,
  alphaMap: contrailAlpha, side: THREE.DoubleSide,
  depthWrite: false, fog: true,
});
const contrail = new THREE.Mesh(contrailGeo, contrailMat);
contrail.frustumCulled = false;
contrail.renderOrder = 4;
scene.add(contrail);

// ---------------------------------------------------------------------------
// CLOUD LAYER (high-altitude, drifting)
// ---------------------------------------------------------------------------
const cloudSprites: THREE.Sprite[] = [];
for (let i = 0; i < 7; i++) {
  const sm = new THREE.SpriteMaterial({
    map: softTex, color: 0xffffff, transparent: true,
    opacity: 0.32 + Math.random() * 0.15, depthWrite: false, fog: true,
  });
  const s = new THREE.Sprite(sm);
  const cx = 2000 + Math.random() * 6000;
  s.position.set(cx, 700 + Math.random() * 900, (Math.random() - 0.5) * 9000);
  s.scale.set(5000 + Math.random() * 4500, 1100 + Math.random() * 900, 1);
  cloudSprites.push(s);
  scene.add(s);
}

// ---------------------------------------------------------------------------
// PHYSICS SIMULATION + window.__rocket
// ---------------------------------------------------------------------------
const sim = { t: 0, m: M0, h: 0, x: 0, vx: 0, vy: 0, acc: G0 * 0.3, pitch: 0 };
const trail: { x: number; y: number; z: number }[] = [];
let viewerSpeed: number | null = null;

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  const f = Math.min(1, (t - 10) / 140);
  return 0.5 * f * f * (3 - 2 * f); // smoothstep → 0.5 rad at t = 150 s, monotone
}
function effectiveSpeed(): number {
  if (viewerSpeed !== null) return viewerSpeed;
  return sim.t < 10 ? 1 : 10;
}

const rocketApi = {
  paused: false,
  trail,
  reset(): void {
    sim.t = 0; sim.m = M0; sim.h = 0; sim.x = 0; sim.vx = 0; sim.vy = 0;
    sim.acc = G0 * 0.3; sim.pitch = 0;
    trail.length = 0;
    viewerSpeed = null;
    rocketApi.paused = false;
  },
  step(dt: number): void {
    if (!(dt > 0) || !isFinite(dt)) return;
    const n = Math.max(1, Math.ceil(dt / 0.02));   // substeps ≤ 0.02 s
    const h = dt / n;
    for (let i = 0; i < n; i++) {
      const mass = sim.t < BURN ? M0 - (M0 - DRY) * (sim.t / BURN) : DRY;
      const g = G0 * Math.pow(RE / (RE + sim.h), 2);
      let thrust = T0;
      const maxT = 3 * mass * g;
      if (thrust > maxT) thrust = maxT;
      if (sim.t >= BURN) thrust = 0;
      const pitch = pitchAt(sim.t);
      const aT = thrust / mass;
      const ay = aT * Math.cos(pitch) - g;
      const ax = aT * Math.sin(pitch);
      sim.vx += ax * h;
      sim.vy += ay * h;
      sim.x += sim.vx * h;
      sim.h += sim.vy * h;
      if (sim.h < 0) { sim.h = 0; if (sim.vy < 0) sim.vy = 0; }
      sim.m = mass; sim.acc = ay; sim.pitch = pitch; sim.t += h;
    }
    trail.push({ x: sim.x, y: sim.h + PAD_BASE, z: 0 });
  },
  state() {
    return {
      t: sim.t,
      alt: sim.h,
      vel: Math.hypot(sim.vx, sim.vy),
      acc: sim.acc,
      pitch: sim.pitch,
      speed: effectiveSpeed(),
    };
  },
};
(window as any).__rocket = rocketApi;

function thrustFraction(): number {
  if (sim.t >= BURN) return 0;
  return 1;
}

// ---------------------------------------------------------------------------
// POST-PROCESSING (bloom)
// ---------------------------------------------------------------------------
const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.5, 0.6, 0.82);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------------------------------------------------------------------------
// HUD OVERLAY
// ---------------------------------------------------------------------------
const hud = document.createElement('div');
hud.id = 'hud';
hud.innerHTML = `
  <div class="t">FALCON 9 · CAPE CANAVERAL</div>
  <div class="big" id="hTime">T+00:00</div>
  <div class="row"><span>ALT</span><span id="hAlt">0 m</span></div>
  <div class="row"><span>VEL</span><span id="hVel">0 m/s</span></div>
  <div class="row"><span>ACC</span><span id="hAcc">2.9 m/s²</span></div>
  <div class="row"><span>TIME WARP</span><span id="hWarp">×1</span></div>
  <div class="btns">
    <button id="b1">×1</button><button id="b10">×10</button><button id="b30">×30</button>
    <button id="bPause">PAUSE</button><button id="bReset">RESET</button>
  </div>
  <div class="hint">1/2/3 warp · SPACE pause · R reset</div>`;
document.body.appendChild(hud);

const hudStyle = document.createElement('style');
hudStyle.textContent = `
  #hud { position: fixed; top: 14px; left: 14px; z-index: 10;
    font-family: ui-monospace, Menlo, Consolas, monospace;
    color: #e8eef2; background: rgba(9,13,18,0.55); backdrop-filter: blur(6px);
    border: 1px solid rgba(255,255,255,0.14); border-radius: 10px;
    padding: 12px 14px; font-size: 12px; line-height: 1.55; user-select: none; min-width: 210px; }
  #hud .t { font-size: 10px; letter-spacing: 2px; color: #8fd0e8; margin-bottom: 4px; }
  #hud .big { font-size: 21px; font-weight: 700; color: #fff; margin-bottom: 4px; }
  #hud .row { display: flex; justify-content: space-between; gap: 14px; color: #b9c8cf; }
  #hud .row span:last-child { color: #fff; }
  #hud .btns { margin-top: 8px; display: flex; gap: 4px; flex-wrap: wrap; }
  #hud button { background: rgba(255,255,255,0.08); color: #dfe9ee; border: 1px solid rgba(255,255,255,0.18);
    border-radius: 6px; padding: 4px 10px; cursor: pointer; font: inherit; font-size: 11px; }
  #hud button:hover { background: rgba(255,255,255,0.18); }
  #hud button.active { background: #2f6f8f; border-color: #7fd0ff; color: #fff; }
  #hud .hint { margin-top: 8px; font-size: 9px; color: #7d8b94; letter-spacing: 0.5px; }
  .vignette { position: fixed; inset: 0; pointer-events: none; z-index: 5;
    background: radial-gradient(ellipse at center, transparent 52%, rgba(0,0,0,0.38) 100%); }`;
document.head.appendChild(hudStyle);
const vignette = document.createElement('div');
vignette.className = 'vignette';
document.body.appendChild(vignette);

const hTime = document.getElementById('hTime') as HTMLElement;
const hAlt = document.getElementById('hAlt') as HTMLElement;
const hVel = document.getElementById('hVel') as HTMLElement;
const hAcc = document.getElementById('hAcc') as HTMLElement;
const hWarp = document.getElementById('hWarp') as HTMLElement;
const b1 = document.getElementById('b1') as HTMLButtonElement;
const b10 = document.getElementById('b10') as HTMLButtonElement;
const b30 = document.getElementById('b30') as HTMLButtonElement;
const bPause = document.getElementById('bPause') as HTMLButtonElement;
const bReset = document.getElementById('bReset') as HTMLButtonElement;

function setViewerSpeed(v: number) { viewerSpeed = v; }
function refreshPauseLabel() { bPause.textContent = rocketApi.paused ? 'RESUME' : 'PAUSE'; }
function togglePause() { rocketApi.paused = !rocketApi.paused; refreshPauseLabel(); }
function resetFlight() {
  rocketApi.reset();
  clearPuffs();
  contrailGeo.setDrawRange(0, 0);
  camPos.set(46, 6.2, 40);
  camLook.set(0, 23, 0);
  plumeLevel = 0;
  refreshPauseLabel();
}
b1.addEventListener('click', () => setViewerSpeed(1));
b10.addEventListener('click', () => setViewerSpeed(10));
b30.addEventListener('click', () => setViewerSpeed(30));
bPause.addEventListener('click', togglePause);
bReset.addEventListener('click', resetFlight);

window.addEventListener('keydown', (e: KeyboardEvent) => {
  const k = e.key;
  if (k === '1') setViewerSpeed(1);
  else if (k === '2') setViewerSpeed(10);
  else if (k === '3') setViewerSpeed(30);
  else if (k === ' ') { e.preventDefault(); togglePause(); }
  else if (k === 'r' || k === 'R') resetFlight();
});

function fmtTime(t: number): string {
  const tt = Math.floor(t);
  const ss = tt % 60, mm = Math.floor(tt / 60) % 60, hh = Math.floor(tt / 3600);
  const p = (n: number) => String(n).padStart(2, '0');
  return hh > 0 ? `T+${hh}:${p(mm)}:${p(ss)}` : `T+${p(mm)}:${p(ss)}`;
}
function updateHUD(st: { t: number; alt: number; vel: number; acc: number; speed: number }) {
  hTime.textContent = fmtTime(st.t);
  hAlt.textContent = st.alt < 1000 ? `${st.alt.toFixed(0)} m` : `${(st.alt / 1000).toFixed(2)} km`;
  hVel.textContent = `${st.vel.toFixed(0)} m/s`;
  hAcc.textContent = `${st.acc.toFixed(1)} m/s²`;
  hWarp.textContent = `×${st.speed}${rocketApi.paused ? ' · HOLD' : ''}`;
  b1.classList.toggle('active', st.speed === 1);
  b10.classList.toggle('active', st.speed === 10);
  b30.classList.toggle('active', st.speed === 30);
}

// ---------------------------------------------------------------------------
// RUMBLE AUDIO (synthesized, starts on first user gesture)
// ---------------------------------------------------------------------------
let audioCtx: AudioContext | null = null;
let rumbleGain: GainNode | null = null;
let rumbleFilter: BiquadFilterNode | null = null;
function initAudio() {
  if (audioCtx) return;
  try {
    const Ctor: typeof AudioContext = window.AudioContext || (window as any).webkitAudioContext;
    audioCtx = new Ctor();
    audioCtx.resume();
    const len = audioCtx.sampleRate * 2;
    const buf = audioCtx.createBuffer(1, len, audioCtx.sampleRate);
    const d = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < len; i++) {
      const w = Math.random() * 2 - 1;
      last = (last + 0.02 * w) / 1.02;
      d[i] = last * 3.1;
    }
    const src = audioCtx.createBufferSource();
    src.buffer = buf; src.loop = true;
    rumbleFilter = audioCtx.createBiquadFilter();
    rumbleFilter.type = 'lowpass';
    rumbleFilter.frequency.value = 130;
    rumbleGain = audioCtx.createGain();
    rumbleGain.gain.value = 0;
    src.connect(rumbleFilter); rumbleFilter.connect(rumbleGain); rumbleGain.connect(audioCtx.destination);
    src.start();
  } catch { /* audio unavailable */ }
}
window.addEventListener('pointerdown', initAudio);
window.addEventListener('keydown', initAudio);
function updateAudio(alt: number) {
  if (!audioCtx || !rumbleGain || !rumbleFilter) return;
  const on = !rocketApi.paused && sim.t < BURN;
  const near = Math.max(0, 1 - alt / 650);
  const g = on ? 0.06 + 0.5 * near * near : 0;
  rumbleGain.gain.setTargetAtTime(g, audioCtx.currentTime, 0.12);
  rumbleFilter.frequency.setTargetAtTime(90 + 480 * near, audioCtx.currentTime, 0.2);
}

// ---------------------------------------------------------------------------
// RESIZE
// ---------------------------------------------------------------------------
function onResize() {
  const w = window.innerWidth, h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  const pr = renderer.getPixelRatio();
  smokeUniforms.uScale.value = (h * pr) / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov * 0.5)));
}
window.addEventListener('resize', onResize);
onResize();

// ---------------------------------------------------------------------------
// CAMERA + FRAME UPDATE HELPERS
// ---------------------------------------------------------------------------
const camPos = new THREE.Vector3(46, 6.2, 40);
const camLook = new THREE.Vector3(0, 23, 0);
const _dir = new THREE.Vector3();
const _chase = new THREE.Vector3();
const _target = new THREE.Vector3();
const _look = new THREE.Vector3();
let plumeLevel = 0;

const fogGround = new THREE.Color(0xcfd8dc);
const fogSpace = new THREE.Color(0x87a8c8);

function updateContrail() {
  const nPts = trail.length;
  if (nPts < 2) { contrailGeo.setDrawRange(0, 0); return; }
  const n = Math.min(nPts, MAXC);
  const stride = (nPts - 1) / (n - 1);
  const cam = camera.position;
  const pA = new THREE.Vector3(), pB = new THREE.Vector3(), dir = new THREE.Vector3();
  const toCam = new THREE.Vector3(), side = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    const idx = Math.round(i * stride);
    const p = trail[idx];
    const prev = trail[Math.max(0, idx - 1)];
    const next = trail[Math.min(nPts - 1, idx + 1)];
    pA.set(next.x - prev.x, next.y - prev.y, next.z - prev.z);
    dir.copy(pA);
    if (dir.lengthSq() < 1e-8) dir.set(0, 1, 0); else dir.normalize();
    pB.set(p.x, p.y, p.z);
    toCam.copy(cam).sub(pB);
    side.crossVectors(dir, toCam);
    if (side.lengthSq() < 1e-6) side.set(1, 0, 0); else side.normalize();
    const width = (2.0 + 3.0 * (1 - i / (n - 1))) * 0.5;
    side.multiplyScalar(width);
    const o = i * 6;
    contrailPos[o] = p.x - side.x; contrailPos[o + 1] = p.y - side.y; contrailPos[o + 2] = p.z - side.z;
    contrailPos[o + 3] = p.x + side.x; contrailPos[o + 4] = p.y + side.y; contrailPos[o + 5] = p.z + side.z;
    const ou = i * 4;
    contrailUv[ou] = i / (n - 1); contrailUv[ou + 1] = 0;
    contrailUv[ou + 2] = i / (n - 1); contrailUv[ou + 3] = 1;
  }
  (contrailGeo.getAttribute('position') as THREE.BufferAttribute).needsUpdate = true;
  (contrailGeo.getAttribute('uv') as THREE.BufferAttribute).needsUpdate = true;
  contrailGeo.setDrawRange(0, (n - 1) * 6);
}

const clock = new THREE.Clock();
let smokeAcc = 0;
let readyFlag = false;

function animate() {
  const dt = Math.min(clock.getDelta(), 0.05);
  const st = rocketApi.state();
  const speed = st.speed;

  // advance physics
  if (!rocketApi.paused) rocketApi.step(Math.min(dt, 1 / 30) * speed);
  const stNow = rocketApi.state();

  // rocket transform
  rocketGroup.position.set(sim.x, sim.h + PAD_BASE, 0);
  rocketGroup.rotation.z = -sim.pitch;
  _dir.set(Math.sin(sim.pitch), Math.cos(sim.pitch), 0);

  // thrust / flame state
  const burning = sim.t < BURN;
  plumeLevel += ((burning ? 1 : 0) - plumeLevel) * Math.min(1, dt * 2.6);
  const tNow = clock.elapsedTime;
  plumeUniforms.uTime.value = tNow;
  plumeUniforms.uOn.value = plumeLevel;
  const flick = 0.75 + 0.25 * Math.sin(tNow * 39) * (0.5 + 0.5 * Math.sin(tNow * 57 + 1.3)) + (Math.random() - 0.5) * 0.14;
  const altF = Math.min(1, sim.h / 6500);
  const plumeLen = 6.5 + Math.min(16, sim.h / 1150);
  const plumeWidth = 1 + Math.min(2.6, sim.h / 2600);
  plumeOuter.scale.set(plumeWidth, plumeLen * (0.9 + 0.25 * flick), plumeWidth);
  plumeOuter.position.y = -(plumeLen * (0.9 + 0.25 * flick)) / 2;
  plumeInner.scale.set(plumeWidth, plumeLen * 0.8 * (0.9 + 0.2 * flick), plumeWidth);
  plumeInner.position.y = -(plumeLen * 0.8 * (0.9 + 0.2 * flick)) / 2;
  glowMat.opacity = plumeLevel * (0.7 + 0.3 * flick);
  glowDisc.scale.setScalar(0.8 + 0.45 * flick);
  fireLight.intensity = plumeLevel * (1500 + 1100 * Math.max(0, flick)) * Math.max(0.12, 1 - sim.h / 650);
  const machVis = sim.h < 150 && plumeLevel > 0.45;
  machSprites.forEach((s, i) => {
    s.visible = machVis;
    if (machVis) {
      (s.material as THREE.SpriteMaterial).opacity = plumeLevel * (0.55 + 0.4 * Math.sin(tNow * 42 + i * 1.9)) * (1 - sim.h / 150);
      s.position.y = -2.0 - i * 1.7 * plumeWidth;
      s.scale.set(1.15 - i * 0.32, 0.6 - i * 0.15, 1).multiplyScalar(plumeWidth);
    }
  });
  void altF;

  // smoke emission (ground-level billow)
  if (!rocketApi.paused && sim.t < 45) {
    let rate = 0;
    if (sim.t < 5) rate = 320; else if (sim.t < 16) rate = 205; else if (sim.t < 30) rate = 110; else rate = 45;
    rate *= Math.max(0, 1 - sim.h / 1100);
    smokeAcc += rate * dt;
    while (smokeAcc >= 1) { smokeAcc -= 1; spawnPuff(); }
  }
  updateSmoke(dt);
  // plume-level light on the fire also on rocket at altitude — fine as is

  // contrail from trail points
  updateContrail();

  // clouds drift slowly
  for (const c of cloudSprites) {
    c.position.x += 1.4 * dt;
    if (c.position.x > 14000) c.position.x = -4000;
  }

  // altitude-dependent sky / fog / lighting
  const altM = sim.h;
  const spaceMix = THREE.MathUtils.smoothstep(altM, 55000, 108000);
  spaceDomeMat.opacity = spaceMix;
  const starOp = THREE.MathUtils.smoothstep(altM, 62000, 98000);
  (stars1.material as THREE.PointsMaterial).opacity = starOp;
  (stars2.material as THREE.PointsMaterial).opacity = starOp * 0.95;
  if (scene.fog instanceof THREE.Fog) {
    scene.fog.near = THREE.MathUtils.lerp(1500, 130000, spaceMix);
    scene.fog.far = THREE.MathUtils.lerp(42000, 300000, spaceMix);
    scene.fog.color.copy(fogGround).lerp(fogSpace, spaceMix);
  }
  hemi.intensity = THREE.MathUtils.lerp(0.65, 0.16, spaceMix);

  // --- camera ---
  const w = THREE.MathUtils.smoothstep(sim.h, 35, 150); // 0 = pad cam, 1 = chase
  const rp = rocketGroup.position;
  _chase.copy(rp).addScaledVector(_dir, -78);
  _chase.y += 6; _chase.z += 44;
  if (_chase.y < 2.3) _chase.y = 2.3;
  _target.set(46, 6.2, 40).lerp(_chase, w);
  const lambda = 2.1;
  camPos.x = THREE.MathUtils.damp(camPos.x, _target.x, lambda, dt);
  camPos.y = THREE.MathUtils.damp(camPos.y, _target.y, lambda, dt);
  camPos.z = THREE.MathUtils.damp(camPos.z, _target.z, lambda, dt);
  _look.copy(rp).addScaledVector(_dir, THREE.MathUtils.lerp(22, 20, w));
  camLook.x = THREE.MathUtils.damp(camLook.x, _look.x, 3.2, dt);
  camLook.y = THREE.MathUtils.damp(camLook.y, _look.y, 3.2, dt);
  camLook.z = THREE.MathUtils.damp(camLook.z, _look.z, 3.2, dt);
  camera.position.copy(camPos);
  // liftoff rumble shake
  if (!rocketApi.paused && sim.t < 45) {
    const amp = Math.max(0, 1 - sim.h / 320) * 0.45 * (plumeLevel > 0.1 ? 1 : 0);
    if (amp > 0.01) {
      camera.position.x += (Math.random() - 0.5) * amp;
      camera.position.y += (Math.random() - 0.5) * amp;
      camera.position.z += (Math.random() - 0.5) * amp;
    }
  }
  camera.lookAt(camLook);

  // HUD + audio
  updateHUD(stNow);
  updateAudio(sim.h);

  composer.render();
  if (!readyFlag) {
    (window as any).__ready = true;
    readyFlag = true;
  }
}
(window as any).__ready = false;
renderer.setAnimationLoop(animate);
```