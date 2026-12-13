```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const body = document.body;
body.style.margin = '0';
body.style.overflow = 'hidden';
body.style.background = '#050505';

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
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);

const camera = new THREE.PerspectiveCamera(
  38,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);
camera.position.set(0, 36, 30);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 0, 2);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 14;
controls.maxDistance = 95;
controls.minPolarAngle = 0.05;
controls.maxPolarAngle = Math.PI * 0.49;
controls.screenSpacePanning = false;

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new RoomEnvironment();
const envRT = pmrem.fromScene(envScene, 0.04);
scene.environment = envRT.texture;

const hemi = new THREE.HemisphereLight(0xffffff, 0x111111, 0.28);
scene.add(hemi);

const key = new THREE.DirectionalLight(0xfff1dc, 3.8);
key.position.set(14, 30, 18);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -26;
key.shadow.camera.right = 26;
key.shadow.camera.top = 26;
key.shadow.camera.bottom = -26;
key.shadow.camera.near = 1;
key.shadow.camera.far = 85;
key.shadow.bias = -0.00035;
key.shadow.normalBias = 0.025;
key.shadow.radius = 4;
scene.add(key);
scene.add(key.target);

const fill = new THREE.DirectionalLight(0xbcd4ff, 1.7);
fill.position.set(-18, 14, 10);
scene.add(fill);

const rim = new THREE.DirectionalLight(0xffffff, 4.2);
rim.position.set(0, 10, -26);
scene.add(rim);

const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(140, 140),
  new THREE.MeshStandardMaterial({
    color: 0x050505,
    roughness: 0.92,
    metalness: 0.08
  })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.45;
ground.receiveShadow = true;
scene.add(ground);

function makeGenevaTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d')!;

  ctx.fillStyle = '#b58a3c';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let i = -1024; i < 2048; i += 72) {
    const g = ctx.createLinearGradient(i, 0, i + 72, 1024);
    g.addColorStop(0, 'rgba(255,232,174,0.22)');
    g.addColorStop(0.42, 'rgba(118,78,18,0.13)');
    g.addColorStop(0.72, 'rgba(255,244,204,0.18)');
    g.addColorStop(1, 'rgba(92,58,12,0.12)');
    ctx.strokeStyle = g;
    ctx.lineWidth = 38;
    ctx.beginPath();
    ctx.moveTo(i, -100);
    ctx.lineTo(i + 1124, 1124);
    ctx.stroke();
  }

  ctx.globalAlpha = 0.16;
  ctx.strokeStyle = '#fff2c2';
  ctx.lineWidth = 1;
  for (let i = -1024; i < 2048; i += 18) {
    ctx.beginPath();
    ctx.moveTo(i, -100);
    ctx.lineTo(i + 1124, 1124);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(0.18, 0.18);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d')!;

  ctx.fillStyle = '#b9bcc0';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let y = -48; y < 1072; y += 48) {
    const offset = (Math.round(y / 48) % 2) * 24;
    for (let x = -48; x < 1072; x += 48) {
      const cx = x + offset;
      const cy = y;
      const g = ctx.createRadialGradient(cx - 8, cy - 8, 2, cx, cy, 30);
      g.addColorStop(0, 'rgba(255,255,255,0.34)');
      g.addColorStop(0.52, 'rgba(152,157,162,0.16)');
      g.addColorStop(0.82, 'rgba(66,71,76,0.22)');
      g.addColorStop(1, 'rgba(214,219,224,0.05)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, 30, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = 'rgba(82,87,92,0.17)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.arc(cx, cy, 25, 0, Math.PI * 2);
      ctx.stroke();
    }
  }

  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2.2, 2.2);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeTextTexture(text: string): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 256;
  const ctx = canvas.getContext('2d')!;
  ctx.clearRect(0, 0, 1024, 256);
  ctx.font = '700 62px Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(38,24,8,0.9)';
  ctx.fillText(text, 512, 128);

  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

const genevaTex = makeGenevaTexture();
const perlageTex = makePerlageTexture();
const engravingTex = makeTextTexture('UNITAS 6497 17 JEWELS SWISS MADE');

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xbfc4c9,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.25,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.25
});

const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd7dade,
  metalness: 1.0,
  roughness: 0.12,
  clearcoat: 0.35,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.45
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9a24a,
  metalness: 1.0,
  roughness: 0.3,
  clearcoat: 0.2,
  clearcoatRoughness: 0.25,
  envMapIntensity: 1.2
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xd4af37,
  metalness: 1.0,
  roughness: 0.22,
  clearcoat: 0.3,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.35
});

const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x17356f,
  metalness: 0.95,
  roughness: 0.22,
  clearcoat: 0.35,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.3
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9e1028,
  metalness: 0.0,
  roughness: 0.08,
  transmission: 0.72,
  thickness: 0.5,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.04,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.6
});

const darkMat = new THREE.MeshStandardMaterial({
  color: 0x080808,
  metalness: 0.4,
  roughness: 0.55
});

const plateTopMat = new THREE.MeshPhysicalMaterial({
  map: perlageTex,
  color: 0xffffff,
  metalness: 0.92,
  roughness: 0.34,
  clearcoat: 0.18,
  clearcoatRoughness: 0.3,
  envMapIntensity: 1.15
});

const plateSideMat = new THREE.MeshPhysicalMaterial({
  color: 0x9aa0a6,
  metalness: 1.0,
  roughness: 0.3,
  envMapIntensity: 1.1
});

const bridgeTopMat = new THREE.MeshPhysicalMaterial({
  map: genevaTex,
  color: 0xffffff,
  metalness: 1.0,
  roughness: 0.25,
  clearcoat: 0.4,
  clearcoatRoughness: 0.2,
  envMapIntensity: 1.35
});

const bridgeSideMat = new THREE.MeshPhysicalMaterial({
  color: 0xd4af37,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.45,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.45
});

const springSteelMat = steelMat.clone();
springSteelMat.side = THREE.DoubleSide;
springSteelMat.roughness = 0.18;

const hairspringMat = bluedMat.clone();
hairspringMat.side = THREE.DoubleSide;
hairspringMat.roughness = 0.16;

const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTex,
  transparent: true,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -1
});

const parts: THREE.Object3D[] = [];

const labelLayer = document.createElement('div');
labelLayer.style.cssText =
  'position:fixed;inset:0;pointer-events:none;z-index:10;overflow:hidden;';
document.body.appendChild(labelLayer);

interface LabelEntry {
  el: HTMLDivElement;
  object: THREE.Object3D;
  offsetY: number;
}

const labels: LabelEntry[] = [];

function addLabel(text: string, object: THREE.Object3D, offsetY = 1.0): void {
  const el = document.createElement('div');
  el.textContent = text;
  el.style.cssText =
    'position:absolute;left:0;top:0;transform:translate(-50%,-50%);' +
    'padding:2px 6px;border-radius:6px;background:rgba(8,8,8,0.58);' +
    'color:#f5e6c8;font:11px/1.2 Arial,sans-serif;white-space:nowrap;' +
    'border:1px solid rgba(212,175,55,0.38);text-shadow:0 1px 2px #000;';
  labelLayer.appendChild(el);
  labels.push({ el, object, offsetY });
}

const button = document.createElement('button');
button.textContent = 'Explode (E)';
button.style.cssText =
  'position:fixed;right:18px;bottom:18px;z-index:20;cursor:pointer;' +
  'padding:9px 14px;border-radius:10px;border:1px solid rgba(212,175,55,0.55);' +
  'background:rgba(18,16,12,0.82);color:#f2dfb2;font:600 13px Arial,sans-serif;' +
  'box-shadow:0 6px 24px rgba(0,0,0,0.45);';
document.body.appendChild(button);

function registerPart(
  obj: THREE.Object3D,
  name: string,
  explodeDir?: THREE.Vector3,
  distance = 7
): void {
  obj.name = name;
  const base = obj.position.clone();
  obj.userData.basePosition = base;

  let dir = explodeDir
    ? explodeDir.clone()
    : new THREE.Vector3(base.x, 0.15, base.z);

  if (dir.lengthSq() < 1e-8) {
    dir.set(0, 1, 0);
  } else {
    dir.normalize();
  }

  obj.userData.explodeDir = dir;
  obj.userData.explodeDistance = distance;
  parts.push(obj);
}

function createGearGeometry(
  teeth: number,
  module: number,
  thickness: number,
  spokes = 0
): THREE.ExtrudeGeometry {
  const pitchR = (module * teeth) / 2;
  const addendum = module * 0.9;
  const dedendum = module * 1.15;
  const rTip = pitchR + addendum;
  const rRoot = Math.max(module * 0.6, pitchR - dedendum);
  const step = (Math.PI * 2) / teeth;

  const shape = new THREE.Shape();

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const a0 = a - step * 0.3;
    const a1 = a - step * 0.15;
    const a2 = a + step * 0.15;
    const a3 = a + step * 0.3;

    const p0x = Math.cos(a0) * rRoot;
    const p0y = Math.sin(a0) * rRoot;
    const p1x = Math.cos(a1) * rTip;
    const p1y = Math.sin(a1) * rTip;
    const p2x = Math.cos(a2) * rTip;
    const p2y = Math.sin(a2) * rTip;
    const p3x = Math.cos(a3) * rRoot;
    const p3y = Math.sin(a3) * rRoot;

    if (i === 0) {
      shape.moveTo(p0x, p0y);
    } else {
      shape.lineTo(p0x, p0y);
    }
    shape.lineTo(p1x, p1y);
    shape.lineTo(p2x, p2y);
    shape.lineTo(p3x, p3y);
  }

  shape.closePath();

  const holeR = Math.max(module * 0.8, pitchR * 0.1);
  const centralHole = new THREE.Path();
  centralHole.absarc(0, 0, holeR, 0, Math.PI * 2, true);
  shape.holes.push(centralHole);

  if (spokes > 0 && pitchR > 1.0) {
    const hubR = Math.max(holeR + module * 2.0, pitchR * 0.24);
    const rimInner = Math.max(
      hubR + module * 1.5,
      rRoot - Math.max(module * 2.0, pitchR * 0.1)
    );
    const sector = (Math.PI * 2) / spokes;
    const half = sector * 0.32;

    for (let s = 0; s < spokes; s++) {
      const center = s * sector + sector * 0.5;
      const a0 = center - half;
      const a1 = center + half;

      const path = new THREE.Path();
      path.moveTo(Math.cos(a0) * hubR, Math.sin(a0) * hubR);
      path.lineTo(Math.cos(a0) * rimInner, Math.sin(a0) * rimInner);
      path.absarc(0, 0, rimInner, a0, a1, false);
      path.lineTo(Math.cos(a1) * hubR, Math.sin(a1) * hubR);
      path.absarc(0, 0, hubR, a1, a0, true);
      shape.holes.push(path);
    }
  }

  const bevel = Math.min(module * 0.12, 0.025);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: bevel,
    bevelThickness: bevel,
    curveSegments: 24
  });

  geo.rotateX(Math.PI / 2);
  geo.translate(0, thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function makeWheelMesh(
  name: string,
  teeth: number,
  module: number,
  thickness: number,
  spokes: number,
  material: THREE.Material
): THREE.Mesh {
  const mesh = new THREE.Mesh(
    createGearGeometry(teeth, module, thickness, spokes),
    material
  );
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makePinionMesh(
  name: string,
  leaves: number,
  module: number,
  thickness: number,
  material: THREE.Material
): THREE.Mesh {
  const mesh = new THREE.Mesh(
    createGearGeometry(leaves, module, thickness, 0),
    material
  );
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function makeSpiralGeometry(
  innerR: number,
  outerR: number,
  turns: number,
  width: number,
  thickness: number,
  segments: number
): THREE.BufferGeometry {
  const positions = new Float32Array((segments + 1) * 4 * 3);
  const indices: number[] = [];

  for (let i = 0; i < segments; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;

    indices.push(a + 0, a + 1, b + 1, a + 0, b + 1, b + 0);
    indices.push(a + 2, b + 2, b + 3, a + 2, b + 3, a + 3);
    indices.push(a + 0, b + 0, b + 2, a + 0, b + 2, a + 2);
    indices.push(a + 1, a + 3, b + 3, a + 1, b + 3, b + 1);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  geo.boundingSphere = new THREE.Sphere(
    new THREE.Vector3(0, 0, 0),
    outerR + width
  );

  updateSpiralGeometry(
    geo,
    innerR,
    outerR,
    turns,
    width,
    thickness,
    segments,
    0,
    0
  );

  return geo;
}

function updateSpiralGeometry(
  geo: THREE.BufferGeometry,
  innerR: number,
  outerR: number,
  turns: number,
  width: number,
  thickness: number,
  segments: number,
  angleOffset: number,
  breathe: number
): void {
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  const halfW = width * 0.5;
  const halfT = thickness * 0.5;

  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const baseAngle = turns * Math.PI * 2 * t;
    const angle = baseAngle + angleOffset * (1 - t);
    const radialBreathe =
      breathe * Math.sin(Math.PI * t) * Math.sin(angleOffset * 2.0);
    const r = innerR + (outerR - innerR) * t + radialBreathe;

    const inner = r - halfW;
    const outer = r + halfW;

    const ix = Math.cos(angle) * inner;
    const iz = Math.sin(angle) * inner;
    const ox = Math.cos(angle) * outer;
    const oz = Math.sin(angle) * outer;

    const base = i * 4;
    pos.setXYZ(base + 0, ix, halfT, iz);
    pos.setXYZ(base + 1, ox, halfT, oz);
    pos.setXYZ(base + 2, ix, -halfT, iz);
    pos.setXYZ(base + 3, ox, -halfT, oz);
  }

  pos.needsUpdate = true;
  geo.computeVertexNormals();
}

function capsuleShape(
  x1: number,
  z1: number,
  x2: number,
  z2: number,
  r: number
): THREE.Shape {
  const dx = x2 - x1;
  const dz = z2 - z1;
  const a = Math.atan2(dz, dx);
  const n = 18;
  const pts: THREE.Vector2[] = [];

  for (let i = 0; i <= n; i++) {
    const ang = a + Math.PI / 2 + (i / n) * Math.PI;
    pts.push(
      new THREE.Vector2(x2 + Math.cos(ang) * r, z2 + Math.sin(ang) * r)
    );
  }

  for (let i = 0; i <= n; i++) {
    const ang = a - Math.PI / 2 + (i / n) * Math.PI;
    pts.push(
      new THREE.Vector2(x1 + Math.cos(ang) * r, z1 + Math.sin(ang) * r)
    );
  }

  return new THREE.Shape(pts);
}

function createBridgeMesh(
  name: string,
  shape: THREE.Shape,
  y: number,
  topMat: THREE.Material,
  sideMat: THREE.Material
): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.35,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: 0.12,
    bevelThickness: 0.08,
    curveSegments: 24
  });

  geo.rotateX(Math.PI / 2);
  geo.translate(0, 0.175, 0);
  geo.computeBoundingBox();

  const center = new THREE.Vector3();
  if (geo.boundingBox) {
    geo.boundingBox.getCenter(center);
  }

  const mesh = new THREE.Mesh(geo, [topMat, sideMat]);
  mesh.name = name;
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);

  registerPart(
    mesh,
    name,
    new THREE.Vector3(center.x, 0.25, center.z),
    7
  );

  return mesh;
}

function createScrew(
  name: string,
  x: number,
  y: number,
  z: number,
  scale = 1
): THREE.Group {
  const group = new THREE.Group();
  group.name = name;
  group.position.set(x, y, z);

  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(0.42 * scale, 0.42 * scale, 0.16 * scale, 20),
    bluedMat
  );
  head.castShadow = true;
  head.receiveShadow = true;

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(0.62 * scale, 0.03 * scale, 0.08 * scale),
    darkMat
  );
  slot.position.y = 0.09 * scale;

  group.add(head, slot);
  scene.add(group);
  registerPart(
    group,
    name,
    new THREE.Vector3(x, 0.25, z),
    8
  );
  return group;
}

function addJewel(name: string, x: number, y: number, z: number): void {
  const ruby = new THREE.Mesh(
    new THREE.CylinderGeometry(0.3, 0.3, 0.12, 20),
    rubyMat
  );
  ruby.name = name;
  ruby.position.set(x, y, z);
  ruby.castShadow = true;
  ruby.receiveShadow = true;
  scene.add(ruby);
  registerPart(ruby, name, new THREE.Vector3(x, 0.2, z), 5);

  const chaton = new THREE.Mesh(
    new THREE.CylinderGeometry(0.55, 0.55, 0.08, 24),
    goldMat
  );
  chaton.name = name.replace('jewel_', 'chaton_');
  chaton.position.set(x, y - 0.08, z);
  chaton.castShadow = true;
  chaton.receiveShadow = true;
  scene.add(chaton);
  registerPart(chaton, chaton.name, new THREE.Vector3(x, 0.2, z), 5);
}

function createHandGeometry(
  length: number,
  width: number,
  tail: number
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width * 0.5);
  shape.lineTo(length * 0.72, -width * 0.5);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.72, width * 0.5);
  shape.lineTo(-tail, width * 0.5);
  shape.closePath();

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.08,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: 0.015,
    bevelThickness: 0.012,
    curveSegments: 12
  });

  geo.rotateX(Math.PI / 2);
  geo.translate(0, 0.04, 0);
  geo.computeVertexNormals();
  return geo;
}

const MODULE = 0.1;

const TRAIN = {
  barrel: { teeth: 72, pinion: 0, radius: 3.6, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 },
  third: { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
  fourth: { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 },
  escape: { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 }
};

const P = {
  barrel: new THREE.Vector2(-4.2, 0),
  center: new THREE.Vector2(0, 0),
  third: new THREE.Vector2(2.6223, 3.657),
  fourth: new THREE.Vector2(0, 7),
  escape: new THREE.Vector2(4.4, 7),
  pallet: new THREE.Vector2(7.2, 5),
  balance: new THREE.Vector2(10, 3)
};

function angleBetween(a: THREE.Vector2, b: THREE.Vector2): number {
  return Math.atan2(b.y - a.y, b.x - a.x);
}

const PHASE = {
  barrelWheel: 0,
  centerPinion:
    -(angleBetween(P.barrel, P.center) + Math.PI) + Math.PI / 12,
  centerWheel: -angleBetween(P.center, P.third),
  thirdPinion:
    -(angleBetween(P.center, P.third) + Math.PI) + Math.PI / 10,
  thirdWheel: -angleBetween(P.third, P.fourth),
  fourthPinion:
    -(angleBetween(P.third, P.fourth) + Math.PI) + Math.PI / 10,
  fourthWheel: -angleBetween(P.fourth, P.escape),
  escapePinion:
    -(angleBetween(P.fourth, P.escape) + Math.PI) + Math.PI / 8,
  escapeWheel: 0
};

const PALLET_BASE = -angleBetween(P.pallet, P.escape);

const MOTION_PHASE = {
  cannon: 0,
  minuteWheel: -Math.PI + Math.PI / 45,
  minutePinion: -Math.PI,
  hourWheel: -Math.PI * 2 + Math.PI / 48
};

const mainPlate = new THREE.Mesh(
  new THREE.CylinderGeometry(18.3, 18.3, 1.2, 128, 1, false),
  [plateSideMat, plateTopMat, plateSideMat]
);
mainPlate.name = 'main_plate';
mainPlate.position.y = -0.6;
mainPlate.castShadow = true;
mainPlate.receiveShadow = true;
scene.add(mainPlate);
registerPart(mainPlate, 'main_plate', new THREE.Vector3(0, -1, 0), 4);

const movementRing = new THREE.Mesh(
  new THREE.TorusGeometry(18.0, 0.16, 8, 128),
  polishedSteelMat
);
movementRing.name = 'movement_ring';
movementRing.rotation.x = Math.PI / 2;
movementRing.position.y = 0.06;
movementRing.castShadow = true;
movementRing.receiveShadow = true;
scene.add(movementRing);
registerPart(movementRing, 'movement_ring', new THREE.Vector3(0, 1, 0), 5);

const barrelWheel = makeWheelMesh(
  'mainspring_barrel',
  TRAIN.barrel.teeth,
  MODULE,
  0.45,
  6,
  steelMat
);
barrelWheel.position.set(P.barrel.x, 0.8, P.barrel.y);
barrelWheel.userData = { ...TRAIN.barrel };
scene.add(barrelWheel);
registerPart(
  barrelWheel,
  'mainspring_barrel',
  new THREE.Vector3(P.barrel.x, 0.2, P.barrel.y),
  8
);

const mainspringGeo = makeSpiralGeometry(0.7, 3.2, 5, 0.16, 0.05, 300);
const mainspring = new THREE.Mesh(mainspringGeo, springSteelMat);
mainspring.name = 'mainspring';
mainspring.position.set(P.barrel.x, 0.86, P.barrel.y);
mainspring.castShadow = true;
mainspring.receiveShadow = true;
scene.add(mainspring);
registerPart(
  mainspring,
  'mainspring',
  new THREE.Vector3(P.barrel.x, 0.2, P.barrel.y),
  8
);

const arbor = new THREE.Mesh(
  new THREE.CylinderGeometry(0.34, 0.34, 2.4, 20),
  polishedSteelMat
);
arbor.name = 'arbor';
arbor.position.set(P.barrel.x, 1.2, P.barrel.y);
arbor.castShadow = true;
arbor.receiveShadow = true;
scene.add(arbor);
registerPart(
  arbor,
  'arbor',
  new THREE.Vector3(P.barrel.x, 0.2, P.barrel.y),
  8
);

const centerWheel = makeWheelMesh(
  'center_wheel',
  TRAIN.center.teeth,
  MODULE,
  0.35,
  5,
  steelMat
);
centerWheel.position.set(P.center.x, 1.2, P.center.y);
centerWheel.userData = { ...TRAIN.center };
scene.add(centerWheel);
registerPart(centerWheel, 'center_wheel', undefined, 7);

const centerPinion = makePinionMesh(
  'center_pinion',
  TRAIN.center.pinion,
  MODULE,
  0.35,
  polishedSteelMat
);
centerPinion.position.set(P.center.x, 0.8, P.center.y);
scene.add(centerPinion);
registerPart(centerPinion, 'center_pinion', undefined, 7);

const thirdWheel = makeWheelMesh(
  'third_wheel',
  TRAIN.third.teeth,
  MODULE,
  0.35,
  5,
  steelMat
);
thirdWheel.position.set(P.third.x, 1.6, P.third.y);
thirdWheel.userData = { ...TRAIN.third };
scene.add(thirdWheel);
registerPart(
  thirdWheel,
  'third_wheel',
  new THREE.Vector3(P.third.x, 0.2, P.third.y),
  7
);

const thirdPinion = makePinionMesh(
  'third_pinion',
  TRAIN.third.pinion,
  MODULE,
  0.35,
  polishedSteelMat
);
thirdPinion.position.set(P.third.x, 1.2, P.third.y);
scene.add(thirdPinion);
registerPart(
  thirdPinion,
  'third_pinion',
  new THREE.Vector3(P.third.x, 0.2, P.third.y),
  7
);

const fourthWheel = makeWheelMesh(
  'fourth_wheel',
  TRAIN.fourth.teeth,
  MODULE,
  0.35,
  5,
  steelMat
);
fourthWheel.position.set(P.fourth.x, 2.0, P.fourth.y);
fourthWheel.userData = { ...TRAIN.fourth };
scene.add(fourthWheel);
registerPart(
  fourthWheel,
  'fourth_wheel',
  new THREE.Vector3(P.fourth.x, 0.2, P.fourth.y),
  7
);

const fourthPinion = makePinionMesh(
  'fourth_pinion',
  TRAIN.fourth.pinion,
  MODULE,
  0.35,
  polishedSteelMat
);
fourthPinion.position.set(P.fourth.x, 1.6, P.fourth.y);
scene.add(fourthPinion);
registerPart(
  fourthPinion,
  'fourth_pinion',
  new THREE.Vector3(P.fourth.x, 0.2, P.fourth.y),
  7
);

const escapeWheel = makeWheelMesh(
  'escape_wheel',
  TRAIN.escape.teeth,
  MODULE,
  0.28,
  0,
  polishedSteelMat
);
escapeWheel.position.set(P.escape.x, 2.4, P.escape.y);
escapeWheel.userData = { ...TRAIN.escape };
scene.add(escapeWheel);
registerPart(
  escapeWheel,
  'escape_wheel',
  new THREE.Vector3(P.escape.x, 0.2, P.escape.y),
  7
);

const escapePinion = makePinionMesh(
  'escape_pinion',
  TRAIN.escape.pinion,
  MODULE,
  0.28,
  polishedSteelMat
);
escapePinion.position.set(P.escape.x, 2.0, P.escape.y);
scene.add(escapePinion);
registerPart(
  escapePinion,
  'escape_pinion',
  new THREE.Vector3(P.escape.x, 0.2, P.escape.y),
  7
);

const barrelBridge = createBridgeMesh(
  'barrel_bridge',
  capsuleShape(-12, -4, -4.2, 0, 1.8),
  2.9,
  bridgeTopMat,
  bridgeSideMat
);

const trainBridge = createBridgeMesh(
  'train_bridge',
  capsuleShape(-0.5, -0.5, 4.4, 7, 0.9),
  2.7,
  bridgeTopMat,
  bridgeSideMat
);

const balanceCock = createBridgeMesh(
  'balance_cock',
  capsuleShape(6.5, 1.0, 10, 3.0, 1.3),
  3.7,
  bridgeTopMat,
  bridgeSideMat
);

const balanceCockBoss = new THREE.Mesh(
  new THREE.CylinderGeometry(1.0, 1.0, 0.3, 32),
  bridgeSideMat
);
balanceCockBoss.name = 'balance_cock_boss';
balanceCockBoss.position.set(P.balance.x, 3.85, P.balance.y);
balanceCockBoss.castShadow = true;
balanceCockBoss.receiveShadow = true;
scene.add(balanceCockBoss);
registerPart(
  balanceCockBoss,
  'balance_cock_boss',
  new THREE.Vector3(P.balance.x, 0.2, P.balance.y),
  7
);

const stud = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 0.5, 16),
  bluedMat
);
stud.name = 'stud';
stud.position.set(P.balance.x - 3.2, 3.25, P.balance.y);
stud.castShadow = true;
stud.receiveShadow = true;
scene.add(stud);
registerPart(
  stud,
  'stud',
  new THREE.Vector3(P.balance.x - 3.2, 0.2, P.balance.y),
  7
);

const balanceWheel = new THREE.Group();
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(P.balance.x, 2.8, P.balance.y);

const balanceRim = new THREE.Mesh(
  new THREE.TorusGeometry(5.0, 0.32, 16, 80),
  polishedSteelMat
);
balanceRim.rotation.x = Math.PI / 2;
balanceRim.castShadow = true;
balanceRim.receiveShadow = true;
balanceWheel.add(balanceRim);

for (let i = 0; i < 3; i++) {
  const arm = new THREE.Mesh(
    new THREE.BoxGeometry(4.8, 0.12, 0.22),
    steelMat
  );
  arm.rotation.y = (i * Math.PI * 2) / 3;
  arm.castShadow = true;
  arm.receiveShadow = true;
  balanceWheel.add(arm);
}

for (let i = 0; i < 8; i++) {
  const a = (i * Math.PI * 2) / 8;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.16, 0.5, 12),
    bluedMat
  );
  screw.name = `balance_screw_${i + 1}`;
  screw.position.set(Math.cos(a) * 5.0, 0, Math.sin(a) * 5.0);
  screw.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    new THREE.Vector3(Math.cos(a), 0, Math.sin(a))
  );
  screw.castShadow = true;
  screw.receiveShadow = true;
  balanceWheel.add(screw);
}

scene.add(balanceWheel);
registerPart(
  balanceWheel,
  'balance_wheel',
  new THREE.Vector3(P.balance.x, 0.2, P.balance.y),
  8
);

const balanceStaff = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 1.4, 16),
  polishedSteelMat
);
balanceStaff.name = 'balance_staff';
balanceStaff.position.set(P.balance.x, 2.8, P.balance.y);
balanceStaff.castShadow = true;
balanceStaff.receiveShadow = true;
scene.add(balanceStaff);
registerPart(
  balanceStaff,
  'balance_staff',
  new THREE.Vector3(P.balance.x, 0.2, P.balance.y),
  8
);

const hairspringGeo = makeSpiralGeometry(0.55, 3.2, 3.5, 0.035, 0.018, 260);
const hairspring = new THREE.Mesh(hairspringGeo, hairspringMat);
hairspring.name = 'hairspring';
hairspring.position.set(P.balance.x, 3.05, P.balance.y);
hairspring.castShadow = true;
hairspring.receiveShadow = true;
scene.add(hairspring);
registerPart(
  hairspring,
  'hairspring',
  new THREE.Vector3(P.balance.x, 0.2, P.balance.y),
  8
);

const palletFork = new THREE.Group();
palletFork.name = 'pallet_fork';
palletFork.position.set(P.pallet.x, 2.4, P.pallet.y);

const palletBody = new THREE.Mesh(
  new THREE.BoxGeometry(2.2, 0.16, 0.32),
  steelMat
);
palletBody.position.set(0.9, 0, 0);
palletBody.castShadow = true;
palletBody.receiveShadow = true;
palletFork.add(palletBody);

for (let i = 0; i < 2; i++) {
  const sign = i === 0 ? -1 : 1;
  const arm = new THREE.Mesh(
    new THREE.BoxGeometry(1.05, 0.14, 0.18),
    steelMat
  );
  arm.position.set(1.8, 0, sign * 0.34);
  arm.rotation.y = sign * 0.42;
  arm.castShadow = true;
  arm.receiveShadow = true;
  palletFork.add(arm);

  const stone = new THREE.Mesh(
    new THREE.BoxGeometry(0.22, 0.12, 0.3),
    rubyMat
  );
  stone.name = `pallet_jewel_${i + 1}`;
  stone.position.set(2.22, 0.02, sign * 0.52);
  stone.castShadow = true;
  stone.receiveShadow = true;
  palletFork.add(stone);

  const horn = new THREE.Mesh(
    new THREE.BoxGeometry(0.55, 0.12, 0.12),
    steelMat
  );
  horn.position.set(2.45, 0, sign * 0.14);
  horn.castShadow = true;
  horn.receiveShadow = true;
  palletFork.add(horn);
}

scene.add(palletFork);
registerPart(
  palletFork,
  'pallet_fork',
  new THREE.Vector3(P.pallet.x, 0.2, P.pallet.y),
  7
);

const secondsTrack = new THREE.Group();
secondsTrack.name = 'seconds_track';
secondsTrack.position.set(P.fourth.x, 2.9, P.fourth.y);

const secondsRing = new THREE.Mesh(
  new THREE.TorusGeometry(3.0, 0.055, 8, 64),
  polishedSteelMat
);
secondsRing.rotation.x = Math.PI / 2;
secondsTrack.add(secondsRing);

for (let i = 0; i < 12; i++) {
  const a = (i * Math.PI * 2) / 12;
  const marker = new THREE.Mesh(
    new THREE.BoxGeometry(0.07, 0.025, 0.32),
    bluedMat
  );
  marker.position.set(Math.cos(a) * 2.82, 0.02, Math.sin(a) * 2.82);
  marker.rotation.y = -a;
  secondsTrack.add(marker);
}

scene.add(secondsTrack);
registerPart(
  secondsTrack,
  'seconds_track',
  new THREE.Vector3(P.fourth.x, 0.2, P.fourth.y),
  7
);

const cannonPinion = makePinionMesh(
  'cannon_pinion',
  15,
  0.05,
  0.25,
  polishedSteelMat
);
cannonPinion.position.set(P.center.x, 2.4, P.center.y);
scene.add(cannonPinion);
registerPart(cannonPinion, 'cannon_pinion', undefined, 6);

const minuteWheel = makeWheelMesh(
  'minute_wheel',
  45,
  0.05,
  0.22,
  3,
  steelMat
);
minuteWheel.position.set(1.5, 2.4, 0);
scene.add(minuteWheel);
registerPart(
  minuteWheel,
  'minute_wheel',
  new THREE.Vector3(1.5, 0.2, 0),
  6
);

const minutePinion = makePinionMesh(
  'minute_pinion',
  12,
  0.05,
  0.22,
  polishedSteelMat
);
minutePinion.position.set(1.5, 2.2, 0);
scene.add(minutePinion);
registerPart(
  minutePinion,
  'minute_pinion',
  new THREE.Vector3(1.5, 0.2, 0),
  6
);

const hourWheel = makeWheelMesh(
  'hour_wheel',
  48,
  0.05,
  0.22,
  3,
  steelMat
);
hourWheel.position.set(P.center.x, 2.2, P.center.y);
scene.add(hourWheel);
registerPart(hourWheel, 'hour_wheel', undefined, 6);

const minuteHand = new THREE.Mesh(
  createHandGeometry(8.5, 0.42, 1.2),
  bluedMat
);
minuteHand.name = 'minute_hand';
minuteHand.position.set(P.center.x, 3.25, P.center.y);
minuteHand.castShadow = true;
minuteHand.receiveShadow = true;
scene.add(minuteHand);
registerPart(minuteHand, 'minute_hand', undefined, 8);

const hourHand = new THREE.Mesh(
  createHandGeometry(5.8, 0.62, 1.0),
  bluedMat
);
hourHand.name = 'hour_hand';
hourHand.position.set(P.center.x, 3.05, P.center.y);
hourHand.castShadow = true;
hourHand.receiveShadow = true;
scene.add(hourHand);
registerPart(hourHand, 'hour_hand', undefined, 8);

const secondHand = new THREE.Mesh(
  createHandGeometry(3.4, 0.18, 0.8),
  bluedMat
);
secondHand.name = 'second_hand';
secondHand.position.set(P.fourth.x, 3.05, P.fourth.y);
secondHand.castShadow = true;
secondHand.receiveShadow = true;
scene.add(secondHand);
registerPart(secondHand, 'second_hand', undefined, 8);

const centerCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.42, 0.42, 0.22, 24),
  polishedSteelMat
);
centerCap.name = 'center_cap';
centerCap.position.set(P.center.x, 3.38, P.center.y);
centerCap.castShadow = true;
centerCap.receiveShadow = true;
scene.add(centerCap);
registerPart(centerCap, 'center_cap', undefined, 8);

const ratchetWheel = makeWheelMesh(
  'ratchet_wheel',
  60,
  MODULE,
  0.25,
  5,
  steelMat
);
ratchetWheel.position.set(P.barrel.x, 2.3, P.barrel.y);
scene.add(ratchetWheel);
registerPart(
  ratchetWheel,
  'ratchet_wheel',
  new THREE.Vector3(P.barrel.x, 0.2, P.barrel.y),
  8
);

const click = new THREE.Group();
click.name = 'click';
click.position.set(-1.2, 2.5, 2.8);

const clickBody = new THREE.Mesh(
  new THREE.BoxGeometry(1.8, 0.2, 0.5),
  steelMat
);
clickBody.castShadow = true;
clickBody.receiveShadow = true;
click.add(clickBody);

const clickPivot = new THREE.Mesh(
  new THREE.CylinderGeometry(0.24, 0.24, 0.32, 16),
  polishedSteelMat
);
clickPivot.position.set(-0.8, 0, 0);
clickPivot.castShadow = true;
clickPivot.receiveShadow = true;
click.add(clickPivot);

const clickSpring = new THREE.Mesh(
  new THREE.BoxGeometry(1.2, 0.06, 0.12),
  bluedMat
);
clickSpring.position.set(0.4, 0.12, 0.22);
clickSpring.rotation.y = 0.25;
click.add(clickSpring);

scene.add(click);
registerPart(
  click,
  'click',
  new THREE.Vector3(-1.2, 0.2, 2.8),
  7
);

const stem = new THREE.Mesh(
  new THREE.CylinderGeometry(0.32, 0.32, 6.5, 16),
  polishedSteelMat
);
stem.name = 'stem';
stem.rotation.z = Math.PI / 2;
stem.position.set(15.0, 1.0, 0);
stem.castShadow = true;
stem.receiveShadow = true;
scene.add(stem);
registerPart(stem, 'stem', new THREE.Vector3(1, 0.2, 0), 9);

const crownGroup = new THREE.Group();
crownGroup.name = 'crown';
crownGroup.position.set(20.0, 1.0, 0);

const crownBody = new THREE.Mesh(
  new THREE.CylinderGeometry(1.5, 1.5, 2.2, 32),
  polishedSteelMat
);
crownBody.rotation.z = Math.PI / 2;
crownBody.castShadow = true;
crownBody.receiveShadow = true;
crownGroup.add(crownBody);

for (let i = 0; i < 2; i++) {
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(1.5, 0.1, 8, 32),
    steelMat
  );
  ring.rotation.y = Math.PI / 2;
  ring.position.x = i === 0 ? -0.8 : 0.8;
  crownGroup.add(ring);
}

scene.add(crownGroup);
registerPart(
  crownGroup,
  'crown',
  new THREE.Vector3(1, 0.2, 0),
  10
);

const settingLever = new THREE.Group();
settingLever.name = 'setting_lever';
settingLever.position.set(14.5, 1.2, -2.5);

const settingBody = new THREE.Mesh(
  new THREE.BoxGeometry(2.5, 0.22, 0.8),
  steelMat
);
settingBody.castShadow = true;
settingBody.receiveShadow = true;
settingLever.add(settingBody);

const settingPivot = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 0.28, 0.35, 16),
  polishedSteelMat
);
settingPivot.position.set(-1.0, 0, 0);
settingPivot.castShadow = true;
settingPivot.receiveShadow = true;
settingLever.add(settingPivot);

scene.add(settingLever);
registerPart(
  settingLever,
  'setting_lever',
  new THREE.Vector3(14.5, 0.2, -2.5),
  8
);

const engraving = new THREE.Mesh(
  new THREE.PlaneGeometry(9, 2.2),
  engravingMat
);
engraving.name = 'engraving';
engraving.rotation.x = -Math.PI / 2;
engraving.position.set(-8.5, 3.08, -2.0);
scene.add(engraving);
registerPart(
  engraving,
  'engraving',
  new THREE.Vector3(-8.5, 0.2, -2.0),
  7
);

createScrew('screw_1', -10.0, 3.12, -3.0, 1.0);
createScrew('screw_2', -5.0, 3.12, 0.5, 1.0);
createScrew('screw_3', 0.5, 2.92, 0.5, 0.9);
createScrew('screw_4', 3.8, 2.92, 6.5, 0.9);
createScrew('screw_5', 7.0, 3.92, 1.5, 0.9);
createScrew('screw_6', 9.8, 3.92, 3.2, 0.9);
createScrew('screw_7', -1.2, 2.72, 2.8, 0.8);
createScrew('screw_8', 14.5, 1.42, -2.5, 0.8);

addJewel('jewel_1', P.barrel.x, 2.55, P.barrel.y);
addJewel('jewel_2', 0, 2.75, 0);
addJewel('jewel_3', 0, 0.12, 0);
addJewel('jewel_4', P.third.x, 2.75, P.third.y);
addJewel('jewel_5', P.third.x, 0.12, P.third.y);
addJewel('jewel_6', 0, 2.95, 7);
addJewel('jewel_7', 0, 0.12, 7);
addJewel('jewel_8', P.escape.x, 2.95, P.escape.y);
addJewel('jewel_9', P.escape.x, 0.12, P.escape.y);
addJewel('jewel_10', P.pallet.x, 2.95, P.pallet.y);
addJewel('jewel_11', P.pallet.x, 0.12, P.pallet.y);
addJewel('jewel_12', P.balance.x, 4.15, P.balance.y);
addJewel('jewel_13', P.balance.x, 0.12, P.balance.y);
addJewel('jewel_14', 1.5, 2.75, 0);
addJewel('jewel_15', 0, 2.55, 0);
addJewel('jewel_16', P.barrel.x, 2.65, P.barrel.y);
addJewel('jewel_17', -1.2, 2.65, 2.8);

addLabel('mainspring barrel', barrelWheel, 1.2);
addLabel('center wheel', centerWheel, 1.2);
addLabel('third wheel', thirdWheel, 1.0);
addLabel('fourth / seconds', fourthWheel, 1.0);
addLabel('escape wheel', escapeWheel, 0.9);
addLabel('pallet fork', palletFork, 0.9);
addLabel('balance', balanceWheel, 1.6);
addLabel('crown', crownGroup, 1.2);
addLabel('ratchet wheel', ratchetWheel, 1.0);
addLabel('main plate', mainPlate, 1.0);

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

let t = 0;
let explodeCurrent = 0;
let explodeTarget = 0;

function getState(): WatchState {
  const k = Math.floor(5 * t);
  const tau = k / 5;

  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const even = ((k % 2) + 2) % 2 === 0;
  const pallet = 0.2 * (even ? 1 : -1);
  const escape = -k * ((Math.PI * 2) / 30);
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * TRAIN.fourth.pinion) / TRAIN.third.teeth;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * TRAIN.center.pinion) / TRAIN.barrel.teeth;

  return {
    t,
    balance,
    pallet,
    escape,
    fourth,
    third,
    center,
    barrel,
    second: fourth,
    minute: center,
    hour: center / 12
  };
}

function advance(dt: number): void {
  t += dt;
}

function updateHairspring(angle: number): void {
  updateSpiralGeometry(
    hairspringGeo,
    0.55,
    3.2,
    3.5,
    0.035,
    0.018,
    260,
    angle,
    0.08
  );
}

function applyState(s: WatchState): void {
  barrelWheel.rotation.y = s.barrel + PHASE.barrelWheel;
  mainspring.rotation.y = s.barrel;

  centerWheel.rotation.y = s.center + PHASE.centerWheel;
  centerPinion.rotation.y = s.center + PHASE.centerPinion;

  thirdWheel.rotation.y = s.third + PHASE.thirdWheel;
  thirdPinion.rotation.y = s.third + PHASE.thirdPinion;

  fourthWheel.rotation.y = s.fourth + PHASE.fourthWheel;
  fourthPinion.rotation.y = s.fourth + PHASE.fourthPinion;

  escapeWheel.rotation.y = s.escape + PHASE.escapeWheel;
  escapePinion.rotation.y = s.escape + PHASE.escapePinion;

  palletFork.rotation.y = PALLET_BASE + s.pallet;
  balanceWheel.rotation.y = s.balance;

  cannonPinion.rotation.y = s.minute + MOTION_PHASE.cannon;
  minuteWheel.rotation.y = -s.minute / 3 + MOTION_PHASE.minuteWheel;
  minutePinion.rotation.y = -s.minute / 3 + MOTION_PHASE.minutePinion;
  hourWheel.rotation.y = s.hour + MOTION_PHASE.hourWheel;

  minuteHand.rotation.y = -s.minute;
  hourHand.rotation.y = -s.hour;
  secondHand.rotation.y = -s.second;

  updateHairspring(s.balance);
}

function applyExplode(f: number): void {
  const clamped = Math.min(1, Math.max(0, f));

  for (const part of parts) {
    const base = part.userData.basePosition as THREE.Vector3 | undefined;
    const dir = part.userData.explodeDir as THREE.Vector3 | undefined;
    const distance = part.userData.explodeDistance as number | undefined;

    if (base && dir && distance !== undefined) {
      part.position.copy(base).addScaledVector(dir, clamped * distance);
    }
  }
}

function explode(f: number): void {
  const clamped = Math.min(1, Math.max(0, f));
  explodeCurrent = clamped;
  explodeTarget = clamped;
  applyExplode(clamped);
}

function reset(): void {
  t = 0;
  applyState(getState());
}

const watch = {
  reset,
  step: advance,
  state: getState,
  paused: false,
  explode,
  parts
};

(window as any).__watch = watch;

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
}

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === 'e' || event.key === 'E') {
    toggleExplode();
  }
});

button.addEventListener('click', toggleExplode);

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const clock = new THREE.Clock();
const projected = new THREE.Vector3();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const rawDelta = clock.getDelta();

  if (!watch.paused) {
    advance(Math.min(rawDelta, 1 / 30));
  }

  if (Math.abs(explodeTarget - explodeCurrent) > 0.0005) {
    const direction = Math.sign(explodeTarget - explodeCurrent);
    const amount = Math.min(
      Math.abs(explodeTarget - explodeCurrent),
      Math.min(rawDelta, 0.1) * 2.8
    );
    explodeCurrent += direction * amount;
    applyExplode(explodeCurrent);
  }

  const s = getState();
  applyState(s);

  for (const label of labels) {
    label.object.getWorldPosition(projected);
    projected.y += label.offsetY;
    projected.project(camera);

    const visible = projected.z > -1 && projected.z < 1;
    label.el.style.display = visible ? 'block' : 'none';

    if (visible) {
      const x = (projected.x * 0.5 + 0.5) * window.innerWidth;
      const y = (-projected.y * 0.5 + 0.5) * window.innerHeight;
      label.el.style.left = `${x}px`;
      label.el.style.top = `${y}px`;
    }
  }

  controls.update();
  renderer.render(scene, camera);

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
});
```