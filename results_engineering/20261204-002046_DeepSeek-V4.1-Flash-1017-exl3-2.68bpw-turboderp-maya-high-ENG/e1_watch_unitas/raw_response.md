```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

interface WatchState {
  t: number;
  balance: number;
  pallet: number;
  escape: number;
  fourth: number;
  third: number;
  center: number;
  barrel: number;
  second: number;
  minute: number;
  hour: number;
}

interface WatchApi {
  paused: boolean;
  parts: THREE.Object3D[];
  reset: () => void;
  step: (dt: number) => void;
  state: () => WatchState;
  explode: (f: number) => void;
}

interface ExplodeRecord {
  object: THREE.Object3D;
  base: THREE.Vector3;
  offset: THREE.Vector3;
}

interface BridgeSegment {
  a: THREE.Vector2;
  b: THREE.Vector2;
  width: number;
}

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance'
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.outputColorSpace = THREE.SRGBColorSpace;

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#05060a';

renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070b);
scene.fog = new THREE.Fog(0x05070b, 42, 90);

const camera = new THREE.PerspectiveCamera(
  40,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(0, 21, 25);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.2, 1.8);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 5;
controls.maxDistance = 75;
controls.maxPolarAngle = Math.PI * 0.94;
controls.update();

const labelRenderer = new CSS2DRenderer();
labelRenderer.setSize(window.innerWidth, window.innerHeight);
labelRenderer.domElement.style.position = 'absolute';
labelRenderer.domElement.style.top = '0px';
labelRenderer.domElement.style.left = '0px';
labelRenderer.domElement.style.pointerEvents = 'none';
document.body.appendChild(labelRenderer.domElement);

const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envScene = new RoomEnvironment();
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;
pmrem.dispose();

const hemi = new THREE.HemisphereLight(0xe6f0ff, 0x1b1208, 0.45);
scene.add(hemi);

const keyLight = new THREE.DirectionalLight(0xfff1d7, 3.6);
keyLight.position.set(9, 17, 13);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 70;
keyLight.shadow.camera.left = -22;
keyLight.shadow.camera.right = 22;
keyLight.shadow.camera.top = 22;
keyLight.shadow.camera.bottom = -22;
keyLight.shadow.bias = -0.0004;
keyLight.target.position.set(0, 1.2, 1.8);
scene.add(keyLight);
scene.add(keyLight.target);

const fillLight = new THREE.DirectionalLight(0x9fc6ff, 1.2);
fillLight.position.set(-13, 9, 10);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xb7d8ff, 2.1);
rimLight.position.set(-1, 7, -15);
scene.add(rimLight);

const composer = new EffectComposer(renderer);
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, {
  focus: 29.0,
  aperture: 0.000022,
  maxblur: 0.006
});
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

function makeGenevaTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');

  ctx.fillStyle = '#aeb7be';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 18; i++) {
    const x = i * 29;
    const g = ctx.createLinearGradient(x, 0, x + 29, 0);
    g.addColorStop(0.0, 'rgba(255,255,255,0.03)');
    g.addColorStop(0.28, 'rgba(255,255,255,0.40)');
    g.addColorStop(0.52, 'rgba(255,255,255,0.10)');
    g.addColorStop(1.0, 'rgba(0,0,0,0.12)');
    ctx.fillStyle = g;
    ctx.fillRect(x, 0, 29, 512);
  }

  for (let i = 0; i < 220; i++) {
    ctx.fillStyle = `rgba(255,255,255,${0.01 + Math.random() * 0.025})`;
    ctx.fillRect(Math.random() * 512, Math.random() * 512, 1, 18);
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.55, 0.55);
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');

  const base = ctx.createLinearGradient(0, 0, 512, 512);
  base.addColorStop(0, '#9a773a');
  base.addColorStop(0.55, '#b08a45');
  base.addColorStop(1, '#84652d');
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, 512, 512);

  for (let y = 0; y < 512; y += 24) {
    const rowShift = ((y / 24) % 2) * 12;
    for (let x = 0; x < 512; x += 24) {
      const cx = x + 12 + rowShift;
      const cy = y + 12;
      const r = 9 + Math.random() * 7;
      const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
      g.addColorStop(0.0, 'rgba(255,244,214,0.26)');
      g.addColorStop(0.55, 'rgba(215,178,104,0.08)');
      g.addColorStop(0.86, 'rgba(92,68,30,0.10)');
      g.addColorStop(1.0, 'rgba(35,25,12,0.22)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.33, 0.33);
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeEngravingTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 128;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D context unavailable');

  ctx.clearRect(0, 0, 1024, 128);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'bold 43px Arial, sans-serif';

  ctx.fillStyle = 'rgba(235,245,255,0.26)';
  ctx.fillText(text, 512, 66);
  ctx.fillStyle = 'rgba(15,19,22,0.86)';
  ctx.fillText(text, 512, 63);

  const tex = new THREE.CanvasTexture(canvas);
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const perlageTexture = makePerlageTexture();
const genevaTexture = makeGenevaTexture();

const plateMaterial = new THREE.MeshPhysicalMaterial({
  map: perlageTexture,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.34,
  clearcoat: 0.18,
  clearcoatRoughness: 0.3,
  envMapIntensity: 1.15
});

const bridgeMaterial = new THREE.MeshPhysicalMaterial({
  map: genevaTexture,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.3,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.35
});

const steelMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xc7d0d6,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.18,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.35
});

const brassMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xd4ad63,
  metalness: 1.0,
  roughness: 0.28,
  clearcoat: 0.16,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.28
});

const goldMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xf0c56c,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.25,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.45
});

const bluedSteelMaterial = new THREE.MeshPhysicalMaterial({
  color: 0x294d9b,
  metalness: 1.0,
  roughness: 0.19,
  clearcoat: 0.45,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.5
});

const screwMaterial = new THREE.MeshPhysicalMaterial({
  color: 0x1c3f86,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.5,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.5
});

const darkMaterial = new THREE.MeshStandardMaterial({
  color: 0x090b0d,
  metalness: 0.35,
  roughness: 0.5
});

const rubyMaterial = new THREE.MeshPhysicalMaterial({
  color: 0xe0173f,
  metalness: 0.0,
  roughness: 0.075,
  transmission: 0.38,
  thickness: 0.35,
  ior: 1.72,
  clearcoat: 1.0,
  clearcoatRoughness: 0.05,
  transparent: true,
  opacity: 0.92,
  envMapIntensity: 1.5
});

function makeRoundedRectShape(width: number, height: number, radius: number): THREE.Shape {
  const w = width / 2;
  const h = height / 2;
  const r = Math.min(radius, w, h);
  const shape = new THREE.Shape();
  shape.moveTo(-w + r, -h);
  shape.lineTo(w - r, -h);
  shape.quadraticCurveTo(w, -h, w, -h + r);
  shape.lineTo(w, h - r);
  shape.quadraticCurveTo(w, h, w - r, h);
  shape.lineTo(-w + r, h);
  shape.quadraticCurveTo(-w, h, -w, h - r);
  shape.lineTo(-w, -h + r);
  shape.quadraticCurveTo(-w, -h, -w + r, -h);
  return shape;
}

function makeGearGeometry(
  teeth: number,
  radius: number,
  moduleSize: number,
  thickness: number,
  boreRadius: number
): THREE.ExtrudeGeometry {
  const root = Math.max(radius - moduleSize * 0.45, radius * 0.55);
  const tip = radius + moduleSize * 0.45;
  const step = (Math.PI * 2) / teeth;
  const pts: THREE.Vector2[] = [];

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    pts.push(new THREE.Vector2(Math.cos(a) * root, Math.sin(a) * root));
    pts.push(
      new THREE.Vector2(
        Math.cos(a + 0.18 * step) * root,
        Math.sin(a + 0.18 * step) * root
      )
    );
    pts.push(
      new THREE.Vector2(
        Math.cos(a + 0.30 * step) * tip,
        Math.sin(a + 0.30 * step) * tip
      )
    );
    pts.push(
      new THREE.Vector2(
        Math.cos(a + 0.52 * step) * tip,
        Math.sin(a + 0.52 * step) * tip
      )
    );
    pts.push(
      new THREE.Vector2(
        Math.cos(a + 0.68 * step) * root,
        Math.sin(a + 0.68 * step) * root
      )
    );
  }

  const shape = new THREE.Shape();
  shape.moveTo(pts[0].x, pts[0].y);
  for (let i = 1; i < pts.length; i++) {
    shape.lineTo(pts[i].x, pts[i].y);
  }
  shape.lineTo(pts[0].x, pts[0].y);

  if (boreRadius > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, boreRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: Math.min(0.018, thickness * 0.12),
    bevelSize: Math.min(moduleSize * 0.1, 0.02),
    bevelSegments: 2,
    curveSegments: 16
  });
  geo.rotateX(-Math.PI / 2);
  return geo;
}

function buildWheelMesh(
  name: string,
  teeth: number,
  radius: number,
  moduleSize: number,
  thickness: number,
  material: THREE.Material,
  boreRadius: number,
  spokeCount: number
): THREE.Mesh {
  const geo = makeGearGeometry(teeth, radius, moduleSize, thickness, boreRadius);
  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;

  const inner = boreRadius + 0.05;
  const outer = radius - moduleSize * 0.55;
  const spokeLen = Math.max(outer - inner, 0.02);

  for (let i = 0; i < spokeCount; i++) {
    const a = (i * Math.PI * 2) / spokeCount;
    const spoke = new THREE.Mesh(
      new THREE.BoxGeometry(
        spokeLen,
        thickness * 0.75,
        Math.max(0.04, moduleSize * 0.55)
      ),
      material
    );
    spoke.name = `${name}_spoke_${i + 1}`;
    spoke.position.set(
      Math.cos(a) * (inner + spokeLen / 2),
      thickness * 0.5,
      Math.sin(a) * (inner + spokeLen / 2)
    );
    spoke.rotation.y = -a;
    mesh.add(spoke);
  }

  const hub = new THREE.Mesh(
    new THREE.TorusGeometry(
      Math.max(boreRadius + 0.04, 0.04),
      Math.max(0.025, moduleSize * 0.18),
      8,
      32
    ),
    material
  );
  hub.name = `${name}_hub`;
  hub.rotation.x = Math.PI / 2;
  hub.position.y = thickness * 0.5;
  mesh.add(hub);

  return mesh;
}

function buildPinionMesh(
  name: string,
  leaves: number,
  radius: number,
  moduleSize: number,
  thickness: number,
  material: THREE.Material
): THREE.Mesh {
  const geo = makeGearGeometry(
    leaves,
    radius,
    moduleSize,
    thickness,
    radius * 0.16
  );
  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  return mesh;
}

function makeHandMesh(
  name: string,
  length: number,
  width: number,
  thickness: number,
  material: THREE.Material
): THREE.Mesh {
  const w = width / 2;
  const shape = new THREE.Shape();
  shape.moveTo(0, -w);
  shape.lineTo(length * 0.82, -w * 0.55);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.82, w * 0.55);
  shape.lineTo(0, w);
  shape.lineTo(0, -w);

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.006,
    bevelSize: 0.006,
    bevelSegments: 2,
    curveSegments: 8
  });
  geo.rotateX(-Math.PI / 2);

  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;

  const hub = new THREE.Mesh(
    new THREE.CylinderGeometry(width * 0.8, width * 0.8, thickness * 1.9, 24),
    material
  );
  hub.name = `${name}_hub`;
  hub.position.y = thickness * 0.95;
  mesh.add(hub);

  return mesh;
}

function makeBridgeGroup(
  name: string,
  anchor: THREE.Vector3,
  segments: BridgeSegment[],
  material: THREE.Material
): THREE.Group {
  const group = new THREE.Group();
  group.name = name;
  group.position.copy(anchor);

  for (let i = 0; i < segments.length; i++) {
    const seg = segments[i];
    const ax = seg.a.x - anchor.x;
    const az = seg.a.y - anchor.z;
    const bx = seg.b.x - anchor.x;
    const bz = seg.b.y - anchor.z;
    const dx = bx - ax;
    const dz = bz - az;
    const len = Math.max(Math.hypot(dx, dz), 0.1);
    const midX = (ax + bx) / 2;
    const midZ = (az + bz) / 2;
    const shape = makeRoundedRectShape(
      len,
      seg.width,
      Math.min(seg.width, len) * 0.35
    );
    const geo = new THREE.ExtrudeGeometry(shape, {
      depth: 0.12,
      bevelEnabled: true,
      bevelThickness: 0.03,
      bevelSize: 0.03,
      bevelSegments: 3,
      curveSegments: 12
    });
    geo.rotateX(-Math.PI / 2);

    const mesh = new THREE.Mesh(geo, material);
    mesh.name = `${name}_arm_${i + 1}`;
    mesh.position.set(midX, 0, midZ);
    mesh.rotation.y = -Math.atan2(dz, dx);
    group.add(mesh);
  }

  return group;
}

function makeSpiralCurve(
  startR: number,
  endR: number,
  turns: number
): THREE.CatmullRomCurve3 {
  const pts: THREE.Vector3[] = [];
  const n = Math.max(160, Math.floor(turns * 80));
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    const a = u * turns * Math.PI * 2;
    const r = startR + (endR - startR) * u;
    pts.push(new THREE.Vector3(Math.cos(a) * r, 0, Math.sin(a) * r));
  }
  return new THREE.CatmullRomCurve3(pts);
}

const barrelPos = new THREE.Vector2(
  Math.cos(THREE.MathUtils.degToRad(218)) * 4.2,
  Math.sin(THREE.MathUtils.degToRad(218)) * 4.2
);
const centerPos = new THREE.Vector2(0, 0);
const thirdPos = new THREE.Vector2(4.5, 0);
const fourthPos = new THREE.Vector2(
  thirdPos.x + 4.25 * Math.cos(Math.PI / 3),
  thirdPos.y + 4.25 * Math.sin(Math.PI / 3)
);
const escapePos = new THREE.Vector2(
  fourthPos.x + 4.4 * Math.cos((Math.PI * 2) / 3),
  fourthPos.y + 4.4 * Math.sin((Math.PI * 2) / 3)
);
const minuteWheelPos = new THREE.Vector2(
  2.5 * Math.cos(THREE.MathUtils.degToRad(300)),
  2.5 * Math.sin(THREE.MathUtils.degToRad(300))
);
const palletPos = new THREE.Vector2(2.8, 6.2);
const balancePos = new THREE.Vector2(0.8, 7.8);
const clickPos = new THREE.Vector2(barrelPos.x + 1.8, barrelPos.y + 1.0);
const settingPos = new THREE.Vector2(-6.2, -1.8);
const crownPos = new THREE.Vector3(-10.2, 1.6, barrelPos.y);

const movementCenter = new THREE.Vector3(0, 1.0, 1.2);
const parts: THREE.Object3D[] = [];
const explodeRecords: ExplodeRecord[] = [];
let explodeIndex = 0;
let explodeValue = 0;
let explodeTarget = 0;
let explodeAnimating = false;

function addExplodeRecord(object: THREE.Object3D): void {
  const base = object.position.clone();
  const relX = base.x - movementCenter.x;
  const relZ = base.z - movementCenter.z;
  let dirX = 1;
  let dirZ = 0;
  const relLenSq = relX * relX + relZ * relZ;

  if (relLenSq < 0.04) {
    const a = explodeIndex * 2.399963229728653;
    dirX = Math.cos(a);
    dirZ = Math.sin(a);
  } else {
    const inv = 1 / Math.sqrt(relLenSq);
    dirX = relX * inv;
    dirZ = relZ * inv;
  }

  const yComponent = 0.32 + (explodeIndex % 5) * 0.12;
  const dir = new THREE.Vector3(dirX, yComponent, dirZ).normalize();
  const distance = 7 + (explodeIndex % 6) * 1.35;
  const offset = dir.multiplyScalar(distance);

  explodeRecords.push({ object, base, offset });
  explodeIndex++;
}

function addLabel(
  parent: THREE.Object3D,
  text: string,
  y: number,
  x: number = 0,
  z: number = 0
): void {
  const div = document.createElement('div');
  div.textContent = text;
  div.style.color = '#dfe8ff';
  div.style.font = '11px Arial, sans-serif';
  div.style.background = 'rgba(3,6,12,0.58)';
  div.style.border = '1px solid rgba(160,190,255,0.35)';
  div.style.borderRadius = '3px';
  div.style.padding = '1px 4px';
  div.style.whiteSpace = 'nowrap';
  div.style.textShadow = '0 1px 2px #000';

  const label = new CSS2DObject(div);
  label.name = `label_${parent.name}`;
  label.position.set(x, y, z);
  parent.add(label);
}

function registerPart(
  object: THREE.Object3D,
  labelText?: string,
  labelY: number = 0.7,
  labelX: number = 0,
  labelZ: number = 0
): void {
  scene.add(object);
  parts.push(object);
  addExplodeRecord(object);
  if (labelText) {
    addLabel(object, labelText, labelY, labelX, labelZ);
  }
}

function applyExplode(f: number): void {
  for (const record of explodeRecords) {
    record.object.position.copy(record.base).addScaledVector(record.offset, f);
  }
}

function animateExplode(to: number): void {
  explodeTarget = THREE.MathUtils.clamp(to, 0, 1);
  explodeAnimating = true;
}

const studioFloor = new THREE.Mesh(
  new THREE.CircleGeometry(32, 64),
  new THREE.MeshStandardMaterial({
    color: 0x07080c,
    roughness: 0.62,
    metalness: 0.18
  })
);
studioFloor.name = 'studio_floor';
studioFloor.rotation.x = -Math.PI / 2;
studioFloor.position.y = -1.25;
studioFloor.receiveShadow = true;
scene.add(studioFloor);

const plateShape = makeRoundedRectShape(23, 21, 1.25);
const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
  depth: 0.7,
  bevelEnabled: true,
  bevelThickness: 0.08,
  bevelSize: 0.08,
  bevelSegments: 3,
  curveSegments: 16
});
plateGeo.rotateX(-Math.PI / 2);

const mainPlate = new THREE.Mesh(plateGeo, plateMaterial);
mainPlate.name = 'main_plate';
mainPlate.position.set(0, -0.3, 1.2);
registerPart(mainPlate, 'Main plate', 0.75, 7, 3.5);

const bridgeTrain = makeBridgeGroup(
  'bridge_train',
  new THREE.Vector3(2.8, 1.9, -1.0),
  [
    {
      a: new THREE.Vector2(-1.5, -1.8),
      b: new THREE.Vector2(8.8, -1.8),
      width: 1.3
    },
    {
      a: new THREE.Vector2(0, 0),
      b: new THREE.Vector2(4.5, 0),
      width: 0.8
    },
    {
      a: thirdPos.clone(),
      b: fourthPos.clone(),
      width: 0.75
    },
    {
      a: fourthPos.clone(),
      b: escapePos.clone(),
      width: 0.55
    }
  ],
  bridgeMaterial
);

const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(7.4, 0.75),
  new THREE.MeshBasicMaterial({
    map: makeEngravingTexture('UNITAS 6497   17 JEWELS   SWISS MADE'),
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide
  })
);
engraving.name = 'bridge_engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(0.9, 0.15, -0.8);
engraving.renderOrder = 3;
bridgeTrain.add(engraving);

registerPart(bridgeTrain, 'Train bridge', 0.7);

const bridgeBarrel = makeBridgeGroup(
  'bridge_barrel',
  new THREE.Vector3(barrelPos.x, 1.9, barrelPos.y),
  [
    {
      a: barrelPos.clone(),
      b: new THREE.Vector2(barrelPos.x - 2.6, barrelPos.y + 1.8),
      width: 0.9
    },
    {
      a: barrelPos.clone(),
      b: new THREE.Vector2(barrelPos.x + 2.2, barrelPos.y - 1.4),
      width: 0.75
    }
  ],
  bridgeMaterial
);
registerPart(bridgeBarrel, 'Barrel bridge', 0.7);

const palletBridge = makeBridgeGroup(
  'pallet_bridge',
  new THREE.Vector3(palletPos.x, 1.7, palletPos.y),
  [
    {
      a: palletPos.clone(),
      b: escapePos.clone(),
      width: 0.45
    },
    {
      a: palletPos.clone(),
      b: new THREE.Vector2(palletPos.x - 1.2, palletPos.y + 1.2),
      width: 0.5
    }
  ],
  bridgeMaterial
);
registerPart(palletBridge, 'Pallet bridge', 0.55);

const mainspringBarrel = buildWheelMesh(
  'mainspring_barrel',
  72,
  3.6,
  0.1,
  0.16,
  steelMaterial,
  1.15,
  6
);
mainspringBarrel.position.set(barrelPos.x, 0.8, barrelPos.y);
mainspringBarrel.userData = {
  teeth: 72,
  pinion: 0,
  radius: 3.6,
  pinionRadius: 0
};

const drumWall = new THREE.Mesh(
  new THREE.CylinderGeometry(2.15, 2.15, 0.7, 64, 1, true),
  brassMaterial
);
drumWall.name = 'barrel_drum_wall';
drumWall.position.y = -0.18;
mainspringBarrel.add(drumWall);

const drumFloor = new THREE.Mesh(
  new THREE.CylinderGeometry(2.15, 2.15, 0.08, 64),
  brassMaterial
);
drumFloor.name = 'barrel_drum_floor';
drumFloor.position.y = -0.52;
mainspringBarrel.add(drumFloor);

registerPart(mainspringBarrel, 'Barrel', 1.2);

const springCurve = makeSpiralCurve(0.55, 1.75, 5);
const springGeo = new THREE.TubeGeometry(springCurve, 320, 0.025, 6, false);
const mainspring = new THREE.Mesh(springGeo, bluedSteelMaterial);
mainspring.name = 'mainspring';
mainspring.position.set(barrelPos.x, 1.05, barrelPos.y);
registerPart(mainspring, 'Mainspring', 0.6);

const arbor = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 0.28, 2.2, 20),
  steelMaterial
);
arbor.name = 'arbor';
arbor.position.set(barrelPos.x, 1.1, barrelPos.y);
registerPart(arbor, 'Arbor', 0.75);

const ratchetWheel = buildWheelMesh(
  'ratchet_wheel',
  24,
  1.2,
  0.1,
  0.14,
  steelMaterial,
  0.35,
  4
);
ratchetWheel.position.set(barrelPos.x, 1.75, barrelPos.y);
registerPart(ratchetWheel, 'Ratchet wheel', 0.55);

const click = new THREE.Group();
click.name = 'click';
click.position.set(clickPos.x, 1.75, clickPos.y);
const clickBody = new THREE.Mesh(
  new THREE.BoxGeometry(1.2, 0.08, 0.12),
  steelMaterial
);
clickBody.name = 'click_body';
clickBody.position.set(0.6, 0, 0);
click.add(clickBody);
const clickTip = new THREE.Mesh(
  new THREE.BoxGeometry(0.25, 0.16, 0.22),
  steelMaterial
);
clickTip.name = 'click_tip';
clickTip.position.set(1.25, 0.04, 0);
click.add(clickTip);
registerPart(click, 'Click', 0.5);

const settingLever = new THREE.Group();
settingLever.name = 'setting_lever';
settingLever.position.set(settingPos.x, 1.25, settingPos.y);
const leverBody = new THREE.Mesh(
  new THREE.BoxGeometry(1.4, 0.08, 0.14),
  steelMaterial
);
leverBody.name = 'setting_lever_body';
leverBody.position.set(0.7, 0, 0);
settingLever.add(leverBody);
const leverTip = new THREE.Mesh(
  new THREE.BoxGeometry(0.18, 0.2, 0.18),
  steelMaterial
);
leverTip.name = 'setting_lever_tip';
leverTip.position.set(1.45, 0.05, 0.12);
settingLever.add(leverTip);
registerPart(settingLever, 'Setting lever', 0.5);

const crownGeo = new THREE.CylinderGeometry(1.0, 1.0, 1.6, 32, 1, false);
crownGeo.rotateZ(Math.PI / 2);
const crown = new THREE.Mesh(crownGeo, brassMaterial);
crown.name = 'crown';
crown.position.copy(crownPos);
registerPart(crown, 'Crown', 0.9);

const stemStartX = crownPos.x + 0.8;
const stemEndX = barrelPos.x;
const stemLen = stemEndX - stemStartX;
const stemGeo = new THREE.CylinderGeometry(0.22, 0.22, stemLen, 16);
stemGeo.rotateZ(Math.PI / 2);
const stem = new THREE.Mesh(stemGeo, steelMaterial);
stem.name = 'stem';
stem.position.set((stemStartX + stemEndX) / 2, 1.6, barrelPos.y);
registerPart(stem, 'Stem', 0.5);

const centerWheel = buildWheelMesh(
  'center_wheel',
  80,
  4.0,
  0.1,
  0.16,
  steelMaterial,
  0.75,
  5
);
centerWheel.position.set(centerPos.x, 1.45, centerPos.y);
centerWheel.userData = {
  teeth: 80,
  pinion: 12,
  radius: 4.0,
  pinionRadius: 0.6
};
registerPart(centerWheel, 'Center wheel', 0.8);

const centerPinion = buildPinionMesh(
  'center_pinion',
  12,
  0.6,
  0.1,
  0.7,
  steelMaterial
);
centerPinion.position.set(centerPos.x, 0.8, centerPos.y);
registerPart(centerPinion);

const thirdWheel = buildWheelMesh(
  'third_wheel',
  75,
  3.75,
  0.1,
  0.16,
  steelMaterial,
  0.65,
  5
);
thirdWheel.position.set(thirdPos.x, 0.8, thirdPos.y);
thirdWheel.userData = {
  teeth: 75,
  pinion: 10,
  radius: 3.75,
  pinionRadius: 0.5
};
registerPart(thirdWheel, 'Third wheel', 0.8);

const thirdPinion = buildPinionMesh(
  'third_pinion',
  10,
  0.5,
  0.1,
  0.9,
  steelMaterial
);
thirdPinion.position.set(thirdPos.x, 0.8, thirdPos.y);
registerPart(thirdPinion);

const fourthWheel = buildWheelMesh(
  'fourth_wheel',
  80,
  4.0,
  0.1,
  0.16,
  steelMaterial,
  0.65,
  5
);
fourthWheel.position.set(fourthPos.x, 1.1, fourthPos.y);
fourthWheel.userData = {
  teeth: 80,
  pinion: 10,
  radius: 4.0,
  pinionRadius: 0.5
};
registerPart(fourthWheel, 'Fourth wheel', 0.85);

const fourthPinion = buildPinionMesh(
  'fourth_pinion',
  10,
  0.5,
  0.1,
  0.7,
  steelMaterial
);
fourthPinion.position.set(fourthPos.x, 0.8, fourthPos.y);
registerPart(fourthPinion);

const escapeWheel = buildWheelMesh(
  'escape_wheel',
  15,
  0.75,
  0.1,
  0.16,
  steelMaterial,
  0.55,
  4
);
escapeWheel.position.set(escapePos.x, 0.8, escapePos.y);
escapeWheel.userData = {
  teeth: 15,
  pinion: 8,
  radius: 0.75,
  pinionRadius: 0.4
};
registerPart(escapeWheel, 'Escape wheel', 0.62);

const escapePinion = buildPinionMesh(
  'escape_pinion',
  8,
  0.4,
  0.1,
  0.8,
  steelMaterial
);
escapePinion.position.set(escapePos.x, 0.8, escapePos.y);
registerPart(escapePinion);

const palletBaseAngle = -Math.atan2(
  escapePos.y - palletPos.y,
  escapePos.x - palletPos.x
);

const palletFork = new THREE.Group();
palletFork.name = 'pallet_fork';
palletFork.position.set(palletPos.x, 0.95, palletPos.y);

const forkLen =
  Math.hypot(escapePos.x - palletPos.x, escapePos.y - palletPos.y) * 0.92;

const forkBody = new THREE.Mesh(
  new THREE.BoxGeometry(forkLen, 0.1, 0.16),
  steelMaterial
);
forkBody.name = 'pallet_fork_body';
forkBody.position.set(forkLen / 2, 0, 0);
palletFork.add(forkBody);

const forkTail = new THREE.Mesh(
  new THREE.BoxGeometry(1.1, 0.08, 0.12),
  steelMaterial
);
forkTail.name = 'pallet_fork_tail';
forkTail.position.set(-0.55, 0, 0);
palletFork.add(forkTail);

const stoneGeo = new THREE.BoxGeometry(0.18, 0.12, 0.1);
const palletStone1 = new THREE.Mesh(stoneGeo, rubyMaterial);
palletStone1.name = 'pallet_stone_1';
palletStone1.position.set(forkLen + 0.02, 0.02, -0.11);
palletFork.add(palletStone1);

const palletStone2 = new THREE.Mesh(stoneGeo, rubyMaterial);
palletStone2.name = 'pallet_stone_2';
palletStone2.position.set(forkLen + 0.02, 0.02, 0.11);
palletFork.add(palletStone2);

registerPart(palletFork, 'Pallet fork', 0.55);

const balanceGeo = new THREE.TorusGeometry(3.0, 0.22, 12, 96);
balanceGeo.rotateX(Math.PI / 2);

const balanceWheel = new THREE.Mesh(balanceGeo, goldMaterial);
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(balancePos.x, 2.45, balancePos.y);

for (let i = 0; i < 4; i++) {
  const a = (i * Math.PI) / 2 + Math.PI / 4;
  const spoke = new THREE.Mesh(
    new THREE.BoxGeometry(2.7, 0.12, 0.18),
    goldMaterial
  );
  spoke.name = `balance_wheel_spoke_${i + 1}`;
  spoke.position.set(Math.cos(a) * 1.5, 0, Math.sin(a) * 1.5);
  spoke.rotation.y = -a;
  balanceWheel.add(spoke);
}

const balanceHub = new THREE.Mesh(
  new THREE.CylinderGeometry(0.45, 0.45, 0.25, 24),
  goldMaterial
);
balanceHub.name = 'balance_wheel_hub';
balanceHub.position.y = 0.02;
balanceWheel.add(balanceHub);

for (let i = 0; i < 4; i++) {
  const a = (i * Math.PI) / 2;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.12, 0.14, 12),
    bluedSteelMaterial
  );
  screw.name = `balance_wheel_screw_${i + 1}`;
  screw.position.set(Math.cos(a) * 2.8, 0, Math.sin(a) * 2.8);
  balanceWheel.add(screw);
}

registerPart(balanceWheel, 'Balance wheel', 0.85);

const hairCurve = makeSpiralCurve(0.28, 2.45, 7);
const hairGeo = new THREE.TubeGeometry(hairCurve, 620, 0.018, 5, false);
const hairspring = new THREE.Mesh(hairGeo, bluedSteelMaterial);
hairspring.name = 'hairspring';
hairspring.position.set(balancePos.x, 2.62, balancePos.y);
registerPart(hairspring, 'Hairspring', 0.45);

const stud = new THREE.Mesh(
  new THREE.CylinderGeometry(0.08, 0.08, 0.28, 12),
  steelMaterial
);
stud.name = 'stud';
stud.position.set(balancePos.x + 2.45, 2.76, balancePos.y);
registerPart(stud, 'Stud', 0.35);

const balanceCock = makeBridgeGroup(
  'balance_cock',
  new THREE.Vector3(balancePos.x, 3.0, balancePos.y),
  [
    {
      a: balancePos.clone(),
      b: new THREE.Vector2(balancePos.x - 3.2, balancePos.y + 2.0),
      width: 1.0
    },
    {
      a: balancePos.clone(),
      b: new THREE.Vector2(balancePos.x + 2.8, balancePos.y),
      width: 0.8
    }
  ],
  bridgeMaterial
);
registerPart(balanceCock, 'Balance cock', 0.7);

const cannonPinion = buildPinionMesh(
  'cannon_pinion',
  12,
  0.625,
  2 * 2.5 / (12 + 36),
  0.4,
  steelMaterial
);
cannonPinion.position.set(0, 2.2, 0);
registerPart(cannonPinion, 'Cannon pinion', 0.55);

const minuteWheel = buildWheelMesh(
  'minute_wheel',
  36,
  1.875,
  2 * 2.5 / (12 + 36),
  0.14,
  brassMaterial,
  0.65,
  5
);
minuteWheel.position.set(minuteWheelPos.x, 2.2, minuteWheelPos.y);
minuteWheel.userData = {
  teeth: 36,
  pinion: 10,
  radius: 1.875,
  pinionRadius: 0.5
};
registerPart(minuteWheel, 'Minute wheel', 0.72);

const minutePinion = buildPinionMesh(
  'minute_pinion',
  10,
  0.5,
  0.1,
  0.35,
  steelMaterial
);
minutePinion.position.set(minuteWheelPos.x, 2.0, minuteWheelPos.y);
registerPart(minutePinion);

const hourWheel = buildWheelMesh(
  'hour_wheel',
  40,
  2.0,
  0.1,
  0.14,
  brassMaterial,
  0.55,
  5
);
hourWheel.position.set(0, 2.0, 0);
hourWheel.userData = {
  teeth: 40,
  pinion: 0,
  radius: 2.0,
  pinionRadius: 0
};
registerPart(hourWheel, 'Hour wheel', 0.72);

const hourHand = makeHandMesh(
  'hour_hand',
  4.8,
  0.45,
  0.07,
  bluedSteelMaterial
);
hourHand.position.set(0, 3.0, 0);
registerPart(hourHand, 'Hour hand', 0.45);

const minuteHand = makeHandMesh(
  'minute_hand',
  7.0,
  0.35,
  0.06,
  steelMaterial
);
minuteHand.position.set(0, 3.15, 0);
registerPart(minuteHand, 'Minute hand', 0.45);

const secondHand = makeHandMesh(
  'second_hand',
  3.8,
  0.18,
  0.05,
  bluedSteelMaterial
);
secondHand.position.set(fourthPos.x, 3.0, fourthPos.y);
registerPart(secondHand, 'Seconds hand', 0.4);

const jewelPivots: Array<[number, number, number]> = [
  [barrelPos.x, 2.0, barrelPos.y],
  [0, 2.15, 0],
  [thirdPos.x, 2.15, thirdPos.y],
  [fourthPos.x, 2.15, fourthPos.y],
  [escapePos.x, 1.8, escapePos.y],
  [palletPos.x, 1.15, palletPos.y],
  [balancePos.x, 3.08, balancePos.y],
  [minuteWheelPos.x, 2.35, minuteWheelPos.y],
  [0, 2.2, 0],
  [0, 1.6, 0],
  [fourthPos.x, 0.55, fourthPos.y],
  [thirdPos.x, 0.55, thirdPos.y],
  [0, 0.55, 0],
  [escapePos.x, 0.55, escapePos.y],
  [barrelPos.x, 0.55, barrelPos.y],
  [clickPos.x, 1.95, clickPos.y],
  [settingPos.x, 1.45, settingPos.y]
];

for (let i = 0; i < jewelPivots.length; i++) {
  const p = jewelPivots[i];
  const jewel = new THREE.Group();
  jewel.name = `jewel_${i + 1}`;
  jewel.position.set(p[0], p[1], p[2]);

  const chaton = new THREE.Mesh(
    new THREE.TorusGeometry(0.16, 0.035, 8, 24),
    goldMaterial
  );
  chaton.name = `jewel_${i + 1}_chaton`;
  chaton.rotation.x = Math.PI / 2;
  jewel.add(chaton);

  const ruby = new THREE.Mesh(
    new THREE.CylinderGeometry(0.11, 0.11, 0.06, 20),
    rubyMaterial
  );
  ruby.name = `jewel_${i + 1}_ruby`;
  ruby.position.y = 0.045;
  jewel.add(ruby);

  registerPart(jewel);
}

const screwPositions: THREE.Vector3[] = [
  new THREE.Vector3(-1.5, 2.08, -1.0),
  new THREE.Vector3(3.5, 2.08, -1.0),
  new THREE.Vector3(7.4, 2.08, -1.0),
  new THREE.Vector3(-4.5, 2.08, -1.5),
  new THREE.Vector3(1.8, 2.08, 1.1),
  new THREE.Vector3(2.8, 2.08, 6.0),
  new THREE.Vector3(0.8, 3.12, 7.8),
  new THREE.Vector3(-2.0, 3.12, 9.0),
  new THREE.Vector3(-7.0, 1.85, -2.4),
  new THREE.Vector3(5.2, 2.08, 5.2)
];

for (let i = 0; i < screwPositions.length; i++) {
  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(0.18, 0.18, 0.08, 20),
    screwMaterial
  );
  head.name = `screw_${i + 1}`;
  head.position.copy(screwPositions[i]);

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(0.28, 0.03, 0.035),
    darkMaterial
  );
  slot.name = `screw_${i + 1}_slot`;
  slot.position.y = 0.05;
  slot.rotation.y = (i % 4) * (Math.PI / 4);
  head.add(slot);

  registerPart(head);
}

scene.traverse((obj) => {
  const mesh = obj as THREE.Mesh;
  if (!mesh.isMesh) return;

  if (mesh.name === 'studio_floor') {
    mesh.castShadow = false;
    mesh.receiveShadow = true;
  } else if (mesh.name === 'bridge_engraving') {
    mesh.castShadow = false;
    mesh.receiveShadow = false;
  } else {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  }
});

let simTime = 0;

function computeState(): WatchState {
  const t = simTime;
  const k = Math.floor(5 * t);
  const tau = k / 5;

  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * 10) / 75;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * 12) / 72;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;

  return {
    t,
    balance,
    pallet,
    escape,
    fourth,
    third,
    center,
    barrel,
    second,
    minute,
    hour
  };
}

const handBase = Math.PI / 2;

function updateVisuals(): void {
  const s = computeState();

  mainspringBarrel.rotation.y = s.barrel;

  centerWheel.rotation.y = s.center;
  centerPinion.rotation.y = s.center;

  thirdWheel.rotation.y = s.third;
  thirdPinion.rotation.y = s.third;

  fourthWheel.rotation.y = s.fourth;
  fourthPinion.rotation.y = s.fourth;

  escapeWheel.rotation.y = s.escape;
  escapePinion.rotation.y = s.escape;

  palletFork.rotation.y = palletBaseAngle + s.pallet;
  balanceWheel.rotation.y = s.balance;

  const breathe = 1 + 0.08 * Math.sin(5 * Math.PI * s.t);
  hairspring.scale.set(breathe, 1, breathe);

  cannonPinion.rotation.y = s.minute;
  minuteWheel.rotation.y = -s.minute / 3;
  minutePinion.rotation.y = -s.minute / 3;
  hourWheel.rotation.y = s.hour;

  hourHand.rotation.y = handBase - s.hour;
  minuteHand.rotation.y = handBase - s.minute;
  secondHand.rotation.y = handBase - s.second;
}

const watch: WatchApi = {
  paused: false,
  parts,
  reset: (): void => {
    simTime = 0;
    updateVisuals();
  },
  step: (dt: number): void => {
    simTime += dt;
  },
  state: (): WatchState => computeState(),
  explode: (f: number): void => {
    const value = THREE.MathUtils.clamp(f, 0, 1);
    explodeValue = value;
    explodeTarget = value;
    explodeAnimating = false;
    applyExplode(value);
  }
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;
(window as any).__watch = watch;

const explodeButton = document.createElement('button');
explodeButton.textContent = 'E  explode / assemble';
explodeButton.style.position = 'fixed';
explodeButton.style.left = '18px';
explodeButton.style.bottom = '18px';
explodeButton.style.zIndex = '10';
explodeButton.style.padding = '8px 12px';
explodeButton.style.borderRadius = '6px';
explodeButton.style.border = '1px solid rgba(170,200,255,0.48)';
explodeButton.style.background = 'rgba(8,12,20,0.78)';
explodeButton.style.color = '#dce8ff';
explodeButton.style.font = '13px Arial, sans-serif';
explodeButton.style.cursor = 'pointer';
explodeButton.addEventListener('click', () => {
  animateExplode(explodeTarget > 0.5 ? 0 : 1);
});
document.body.appendChild(explodeButton);

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key.toLowerCase() === 'e') {
    animateExplode(explodeTarget > 0.5 ? 0 : 1);
  }
});

applyExplode(0);
updateVisuals();

const clock = new THREE.Clock();
let hasRendered = false;

function onWindowResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  labelRenderer.setSize(w, h);
}

window.addEventListener('resize', onWindowResize);

function animate(): void {
  const rawDelta = clock.getDelta();
  const simDelta = Math.min(rawDelta, 1 / 30);

  if (!watch.paused) {
    watch.step(simDelta);
  }

  if (explodeAnimating) {
    const animDelta = Math.min(rawDelta, 0.1);
    const diff = explodeTarget - explodeValue;
    const stepAmount = Math.min(Math.abs(diff), animDelta * 1.7);

    if (stepAmount > 0) {
      explodeValue += Math.sign(diff) * stepAmount;
      applyExplode(explodeValue);
    }

    if (Math.abs(explodeTarget - explodeValue) < 0.0001) {
      explodeValue = explodeTarget;
      applyExplode(explodeValue);
      explodeAnimating = false;
    }
  }

  updateVisuals();
  controls.update();

  composer.render();
  labelRenderer.render(scene, camera);

  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(animate);
```