```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

document.body.style.margin = '0';
document.body.style.overflow = 'hidden';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050608);
scene.fog = new THREE.FogExp2(0x050608, 0.0045);

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 220);
camera.position.set(20, 38, 28);
camera.lookAt(0, 0.5, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.position = 'fixed';
renderer.domElement.style.top = '0';
renderer.domElement.style.left = '0';
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.minDistance = 10;
controls.maxDistance = 95;
controls.maxPolarAngle = Math.PI * 0.485;
controls.target.set(0, 0.4, 0);
controls.update();

const pmrem = new THREE.PMREMGenerator(renderer);
const envMap = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envMap;
pmrem.dispose();

function makeCanvasTexture(width: number, height: number, draw: (ctx: CanvasRenderingContext2D) => void): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d')!;
  draw(ctx);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  return texture;
}

function createGenevaTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture(512, 512, (ctx) => {
    ctx.fillStyle = '#b9bcc4';
    ctx.fillRect(0, 0, 512, 512);
    for (let i = -512; i < 1024; i += 42) {
      const grad = ctx.createLinearGradient(i, 0, i + 42, 512);
      grad.addColorStop(0, 'rgba(255,255,255,0.16)');
      grad.addColorStop(0.45, 'rgba(95,100,110,0.18)');
      grad.addColorStop(0.7, 'rgba(255,255,255,0.10)');
      grad.addColorStop(1, 'rgba(70,75,85,0.18)');
      ctx.strokeStyle = grad;
      ctx.lineWidth = 18;
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i + 512, 512);
      ctx.stroke();
    }
    for (let i = -512; i < 1024; i += 42) {
      ctx.strokeStyle = 'rgba(255,255,255,0.12)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(i + 10, 0);
      ctx.lineTo(i + 522, 512);
      ctx.stroke();
    }
  });
  tex.repeat.set(0.11, 0.11);
  return tex;
}

function createPerlageTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture(1024, 1024, (ctx) => {
    ctx.fillStyle = '#8f7b51';
    ctx.fillRect(0, 0, 1024, 1024);
    const step = 58;
    let row = 0;
    for (let y = -step; y < 1024 + step; y += step) {
      const offset = (row % 2) * step * 0.5;
      for (let x = -step; x < 1024 + step; x += step) {
        const cx = x + offset;
        const grad = ctx.createRadialGradient(cx - 8, y - 8, 2, cx, y, 34);
        grad.addColorStop(0, '#e0d2a2');
        grad.addColorStop(0.45, '#b6a271');
        grad.addColorStop(0.78, '#8b784f');
        grad.addColorStop(1, 'rgba(80,66,40,0.18)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(cx, y, 31, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.07)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(cx - 3, y - 3, 25, 0.2, Math.PI * 1.65);
        ctx.stroke();
      }
      row++;
    }
  });
  tex.repeat.set(0.095, 0.095);
  return tex;
}

function createEngravingTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture(1024, 256, (ctx) => {
    ctx.clearRect(0, 0, 1024, 256);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(20,20,20,0.92)';
    ctx.font = '600 42px Georgia, serif';
    ctx.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 512, 128);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.font = '600 42px Georgia, serif';
    ctx.fillText('UNITAS 6497 17 JEWELS SWISS MADE', 512, 126);
  });
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
}

const genevaTexture = createGenevaTexture();
const perlageTexture = createPerlageTexture();
const engravingTexture = createEngravingTexture();

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xd3a54d,
  metalness: 0.9,
  roughness: 0.25,
  clearcoat: 0.15,
  clearcoatRoughness: 0.22,
  envMapIntensity: 1.25
});

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xc7ccd4,
  metalness: 0.96,
  roughness: 0.18,
  clearcoat: 0.22,
  clearcoatRoughness: 0.14,
  envMapIntensity: 1.35
});

const blueSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x263b72,
  metalness: 0.88,
  roughness: 0.2,
  clearcoat: 0.32,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.25
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xb4122d,
  metalness: 0.0,
  roughness: 0.08,
  transmission: 0.62,
  thickness: 0.75,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.05,
  transparent: true,
  opacity: 0.96,
  envMapIntensity: 1.6
});

const mainPlateMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  map: perlageTexture,
  metalness: 0.9,
  roughness: 0.32,
  clearcoat: 0.1,
  clearcoatRoughness: 0.4,
  envMapIntensity: 1.1
});

const bridgeMat = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  map: genevaTexture,
  metalness: 0.95,
  roughness: 0.22,
  clearcoat: 0.2,
  clearcoatRoughness: 0.16,
  envMapIntensity: 1.25
});

const spiralMat = blueSteelMat.clone();
spiralMat.side = THREE.DoubleSide;

const blackMat = new THREE.MeshStandardMaterial({
  color: 0x07080a,
  metalness: 0.2,
  roughness: 0.45
});

const jewelGeo = new THREE.SphereGeometry(0.16, 12, 8);
const chatonGeo = new THREE.TorusGeometry(0.28, 0.07, 8, 20);
chatonGeo.rotateX(Math.PI / 2);

const parts: THREE.Object3D[] = [];

function hashString(s: string): number {
  let h = 0;
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
  return Math.abs(h);
}

function addPart(mesh: THREE.Mesh): THREE.Mesh {
  scene.add(mesh);
  parts.push(mesh);
  return mesh;
}

interface GearOptions {
  crossingCount?: number;
  centerHole?: number;
  module?: number;
  bevel?: number;
}

function createGearGeometry(teeth: number, radius: number, thickness: number, options: GearOptions = {}): THREE.ExtrudeGeometry {
  const module = options.module ?? 0.1;
  const addendum = module * 0.6;
  const rootR = Math.max(0.05, radius - addendum);
  const tipR = radius + addendum;
  const step = (Math.PI * 2) / teeth;
  const shape = new THREE.Shape();

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const pts = [
      { a: a - step * 0.5, r: rootR },
      { a: a - step * 0.27, r: tipR },
      { a: a + step * 0.27, r: tipR },
      { a: a + step * 0.5, r: rootR }
    ];
    for (let j = 0; j < pts.length; j++) {
      const p = pts[j];
      const x = Math.cos(p.a) * p.r;
      const y = Math.sin(p.a) * p.r;
      if (i === 0 && j === 0) shape.moveTo(x, y);
      else shape.lineTo(x, y);
    }
  }
  shape.closePath();

  if (options.centerHole && options.centerHole > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, options.centerHole, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }

  const crossings = options.crossingCount ?? 0;
  if (crossings > 0 && radius > 0.5) {
    const innerBase = Math.max(radius * 0.28, (options.centerHole ?? 0) + 0.06);
    const outer = radius * 0.76;
    const half = (Math.PI / crossings) * 0.62;
    for (let i = 0; i < crossings; i++) {
      const a = (i * Math.PI * 2) / crossings + 0.2;
      const path = new THREE.Path();
      const seg = 8;
      for (let j = 0; j <= seg; j++) {
        const ang = a - half + (2 * half * j) / seg;
        const x = Math.cos(ang) * outer;
        const y = Math.sin(ang) * outer;
        if (j === 0) path.moveTo(x, y);
        else path.lineTo(x, y);
      }
      for (let j = seg; j >= 0; j--) {
        const ang = a - half + (2 * half * j) / seg;
        const x = Math.cos(ang) * innerBase;
        const y = Math.sin(ang) * innerBase;
        path.lineTo(x, y);
      }
      path.closePath();
      shape.holes.push(path);
    }
  }

  const bevel = options.bevel ?? 0.012;
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: bevel,
    bevelThickness: bevel,
    curveSegments: 8
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function addGear(
  name: string,
  teeth: number,
  radius: number,
  thickness: number,
  material: THREE.Material,
  x: number,
  y: number,
  z: number,
  options: GearOptions = {}
): THREE.Mesh {
  const mesh: THREE.Mesh = new THREE.Mesh(createGearGeometry(teeth, radius, thickness, options), material);
  mesh.name = name;
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return addPart(mesh);
}

function createBeamGeometry(length: number, width: number, thickness: number, bevel = 0.02): THREE.ExtrudeGeometry {
  const half = width / 2;
  const shape = new THREE.Shape();
  shape.moveTo(0, -half);
  shape.lineTo(length, -half);
  shape.lineTo(length, half);
  shape.lineTo(0, half);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: bevel,
    bevelThickness: bevel,
    curveSegments: 8
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function addBeam(
  name: string,
  startX: number,
  startZ: number,
  endX: number,
  endZ: number,
  width: number,
  thickness: number,
  y: number,
  material: THREE.Material
): THREE.Mesh {
  const dx = endX - startX;
  const dz = endZ - startZ;
  const len = Math.hypot(dx, dz);
  const mesh: THREE.Mesh = new THREE.Mesh(createBeamGeometry(len, width, thickness), material);
  mesh.name = name;
  mesh.position.set(startX, y, startZ);
  mesh.rotation.y = Math.atan2(-dz, dx);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return addPart(mesh);
}

function addTorus(
  name: string,
  radius: number,
  tube: number,
  x: number,
  y: number,
  z: number,
  material: THREE.Material
): THREE.Mesh {
  const geo = new THREE.TorusGeometry(radius, tube, 10, 32);
  geo.rotateX(Math.PI / 2);
  const mesh: THREE.Mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return addPart(mesh);
}

function addCylinder(
  name: string,
  radius: number,
  height: number,
  material: THREE.Material,
  x: number,
  y: number,
  z: number,
  segments = 24,
  axis: 'x' | 'y' | 'z' = 'y'
): THREE.Mesh {
  const geo = new THREE.CylinderGeometry(radius, radius, height, segments);
  if (axis === 'x') geo.rotateZ(Math.PI / 2);
  if (axis === 'z') geo.rotateX(Math.PI / 2);
  const mesh: THREE.Mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return addPart(mesh);
}

function addBox(
  name: string,
  width: number,
  height: number,
  depth: number,
  material: THREE.Material,
  x: number,
  y: number,
  z: number,
  rotY = 0
): THREE.Mesh {
  const mesh: THREE.Mesh = new THREE.Mesh(new THREE.BoxGeometry(width, height, depth), material);
  mesh.name = name;
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return addPart(mesh);
}

function addScrew(name: string, x: number, y: number, z: number, radius = 0.45): void {
  const head: THREE.Mesh = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, 0.22, 24), blueSteelMat);
  head.name = name;
  head.position.set(x, y, z);
  head.castShadow = true;
  head.receiveShadow = true;

  const slot = new THREE.Mesh(new THREE.BoxGeometry(radius * 1.45, 0.03, radius * 0.18), blackMat);
  slot.name = `${name}_slot`;
  slot.position.y = 0.12;
  head.add(slot);

  addPart(head);
}

function addJewel(index: number, x: number, y: number, z: number): void {
  const gem = new THREE.Mesh(jewelGeo, rubyMat);
  gem.name = `jewel_${index}`;
  gem.position.set(x, y, z);
  gem.scale.set(1, 0.55, 1);
  gem.castShadow = true;
  addPart(gem);

  const chaton = new THREE.Mesh(chatonGeo, goldMat);
  chaton.name = `chaton_${index}`;
  chaton.position.set(x, y - 0.04, z);
  chaton.castShadow = true;
  chaton.receiveShadow = true;
  addPart(chaton);
}

function createHandGeometry(length: number, width: number, tail: number, thickness: number): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(-tail, -width / 2);
  shape.lineTo(length * 0.82, -width * 0.35);
  shape.lineTo(length, 0);
  shape.lineTo(length * 0.82, width * 0.35);
  shape.lineTo(-tail, width / 2);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSegments: 1,
    steps: 1,
    bevelSize: 0.01,
    bevelThickness: 0.01,
    curveSegments: 6
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

interface SpiralData {
  startR: number;
  endR: number;
  turns: number;
  width: number;
  thickness: number;
}

function createSpiralRibbon(
  name: string,
  startR: number,
  endR: number,
  turns: number,
  width: number,
  thickness: number,
  material: THREE.Material,
  segments = 220
): THREE.Mesh {
  const geo = new THREE.BufferGeometry();
  const positions = new Float32Array((segments + 1) * 4 * 3);
  const indices: number[] = [];
  for (let i = 0; i < segments; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    indices.push(a, b, b + 2, a, b + 2, a + 2);
    indices.push(a + 1, a + 3, b + 3, a + 1, b + 3, b + 1);
    indices.push(a, a + 1, b + 1, a, b + 1, b);
    indices.push(a + 2, b + 2, b + 3, a + 2, b + 3, a + 3);
  }
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setIndex(indices);

  const mesh = new THREE.Mesh(geo, material);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  mesh.frustumCulled = false;
  mesh.userData.spiral = { startR, endR, turns, width, thickness } as SpiralData;
  return mesh;
}

function updateSpiralRibbon(mesh: THREE.Mesh, balance: number): void {
  const data = mesh.userData.spiral as SpiralData;
  const geo = mesh.geometry as THREE.BufferGeometry;
  const pos = geo.getAttribute('position') as THREE.BufferAttribute;
  const segments = Math.floor(pos.count / 4) - 1;
  const total = data.turns * Math.PI * 2;
  const span = Math.max(1e-6, data.endR - data.startR);

  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const r = data.startR + (data.endR - data.startR) * u;
    const baseAngle = total * u;
    const angle = baseAngle - total + balance * ((data.endR - r) / span);
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    const ro = r + data.width * 0.5;
    const ri = r - data.width * 0.5;
    const yo = data.thickness * 0.5;
    const yb = -data.thickness * 0.5;
    const idx = i * 4;

    pos.setXYZ(idx + 0, ro * c, yo, ro * s);
    pos.setXYZ(idx + 1, ro * c, yb, ro * s);
    pos.setXYZ(idx + 2, ri * c, yo, ri * s);
    pos.setXYZ(idx + 3, ri * c, yb, ri * s);
  }

  pos.needsUpdate = true;
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
}

const ground = new THREE.Mesh(
  new THREE.CircleGeometry(42, 64),
  new THREE.MeshStandardMaterial({ color: 0x050608, metalness: 0.08, roughness: 0.92 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -18;
ground.receiveShadow = true;
scene.add(ground);

const keyLight = new THREE.DirectionalLight(0xfff1dd, 4.5);
keyLight.position.set(20, 35, 18);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -30;
keyLight.shadow.camera.right = 30;
keyLight.shadow.camera.top = 30;
keyLight.shadow.camera.bottom = -30;
keyLight.shadow.camera.near = 0.5;
keyLight.shadow.camera.far = 90;
keyLight.shadow.bias = -0.00025;
keyLight.shadow.normalBias = 0.02;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xb8d0ff, 1.8);
fillLight.position.set(-22, 18, -16);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffd3a0, 3.0);
rimLight.position.set(-5, 16, -30);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0x344455, 0x090705, 0.38);
scene.add(hemi);

const centerRadius = 4.0;
const centerPinion = 12;
const centerPinionRadius = 0.6;
const thirdTeeth = 75;
const thirdRadius = 3.75;
const thirdPinion = 10;
const thirdPinionRadius = 0.5;
const fourthTeeth = 80;
const fourthRadius = 4.0;
const fourthPinion = 10;
const fourthPinionRadius = 0.5;
const escapeTeeth = 15;
const escapeRadius = 0.75;
const escapePinion = 8;
const escapePinionRadius = 0.4;
const barrelTeeth = 72;
const barrelRadius = 3.6;

const centerPos = new THREE.Vector3(0, 0, 0);
const barrelAngle = THREE.MathUtils.degToRad(160);
const barrelPos = new THREE.Vector3(
  Math.cos(barrelAngle) * (barrelRadius + centerPinionRadius),
  0,
  Math.sin(barrelAngle) * (barrelRadius + centerPinionRadius)
);
const thirdAngle = THREE.MathUtils.degToRad(20);
const thirdPos = new THREE.Vector3(
  Math.cos(thirdAngle) * (centerRadius + thirdPinionRadius),
  0,
  Math.sin(thirdAngle) * (centerRadius + thirdPinionRadius)
);
const fourthAngle = THREE.MathUtils.degToRad(70);
const fourthPos = new THREE.Vector3(
  thirdPos.x + Math.cos(fourthAngle) * (thirdRadius + fourthPinionRadius),
  0,
  thirdPos.z + Math.sin(fourthAngle) * (thirdRadius + fourthPinionRadius)
);
const escapeAngle = THREE.MathUtils.degToRad(-80);
const escapePos = new THREE.Vector3(
  fourthPos.x + Math.cos(escapeAngle) * (fourthRadius + escapePinionRadius),
  0,
  fourthPos.z + Math.sin(escapeAngle) * (fourthRadius + escapePinionRadius)
);
const balancePos = new THREE.Vector3(-7.8, 0, -6.5);
const forkPos = new THREE.Vector3(3.5, 0, -2.5);
const forkAngle = Math.atan2(-(escapePos.z - forkPos.z), escapePos.x - forkPos.x);
const motionAngle = THREE.MathUtils.degToRad(-40);
const minutePos = new THREE.Vector3(Math.cos(motionAngle) * 3.0, 0, Math.sin(motionAngle) * 3.0);

const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, 17.5, 0, Math.PI * 2, false);
const plateHoles = [
  { x: 0, z: 0, r: 0.9 },
  { x: barrelPos.x, z: barrelPos.z, r: 1.15 },
  { x: thirdPos.x, z: thirdPos.z, r: 1.15 },
  { x: fourthPos.x, z: fourthPos.z, r: 1.15 },
  { x: escapePos.x, z: escapePos.z, r: 0.8 },
  { x: balancePos.x, z: balancePos.z, r: 1.0 },
  { x: minutePos.x, z: minutePos.z, r: 0.9 }
];
for (const h of plateHoles) {
  const path = new THREE.Path();
  path.absarc(h.x, -h.z, h.r, 0, Math.PI * 2, true);
  plateShape.holes.push(path);
}
const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
  depth: 0.8,
  bevelEnabled: true,
  bevelSegments: 2,
  steps: 1,
  bevelSize: 0.06,
  bevelThickness: 0.06,
  curveSegments: 16
});
plateGeo.rotateX(-Math.PI / 2);
plateGeo.translate(0, -0.4, 0);
const mainPlate: THREE.Mesh = new THREE.Mesh(plateGeo, mainPlateMat);
mainPlate.name = 'main_plate';
mainPlate.position.set(0, -1.0, 0);
mainPlate.castShadow = true;
mainPlate.receiveShadow = true;
addPart(mainPlate);

addBeam('barrel_bridge', -15.5, 2.4, barrelPos.x, barrelPos.z, 2.0, 0.35, 2.9, bridgeMat);
addBeam('train_bridge', 14.0, 6.8, -0.5, 6.8, 1.7, 0.35, 2.9, bridgeMat);
addBeam('balance_cock', -15.0, -7.0, balancePos.x, balancePos.z, 2.1, 0.38, 2.55, bridgeMat);
addTorus('barrel_bridge_boss', 0.95, 0.22, barrelPos.x, 2.9, barrelPos.z, bridgeMat);
addTorus('balance_cock_boss', 1.0, 0.22, balancePos.x, 2.55, balancePos.z, bridgeMat);

const engravingMat = new THREE.MeshBasicMaterial({
  map: engravingTexture,
  transparent: true,
  opacity: 0.9,
  depthWrite: false,
  side: THREE.DoubleSide
});
const engravingGeo = new THREE.PlaneGeometry(7.2, 1.05);
engravingGeo.rotateX(-Math.PI / 2);
const bridgeEngraving = new THREE.Mesh(engravingGeo, engravingMat);
bridgeEngraving.name = 'bridge_engraving';
bridgeEngraving.position.set(6.2, 3.08, 6.8);
bridgeEngraving.renderOrder = 2;
addPart(bridgeEngraving);

const mainspringBarrel = addGear(
  'mainspring_barrel',
  barrelTeeth,
  barrelRadius,
  1.0,
  goldMat,
  barrelPos.x,
  2.2,
  barrelPos.z,
  { crossingCount: 0, centerHole: 2.85, module: 0.1, bevel: 0.02 }
);
mainspringBarrel.userData = { teeth: barrelTeeth, pinion: 0, radius: barrelRadius, pinionRadius: 0 };

const lidGeo = new THREE.RingGeometry(2.8, 3.55, 64);
lidGeo.rotateX(-Math.PI / 2);
const barrelLid = new THREE.Mesh(lidGeo, steelMat);
barrelLid.name = 'barrel_lid';
barrelLid.position.set(barrelPos.x, 2.72, barrelPos.z);
barrelLid.castShadow = true;
barrelLid.receiveShadow = true;
addPart(barrelLid);

const mainspring = createSpiralRibbon('mainspring', 0.45, 2.7, 5.5, 0.12, 0.06, spiralMat, 220);
mainspring.position.set(barrelPos.x, 1.8, barrelPos.z);
addPart(mainspring);
updateSpiralRibbon(mainspring, 0);

addCylinder('arbor', 0.22, 4.4, steelMat, barrelPos.x, 2.0, barrelPos.z, 16);

addGear('ratchet_wheel', 30, 2.3, 0.3, steelMat, barrelPos.x, 3.35, barrelPos.z, {
  crossingCount: 0,
  module: 0.13,
  bevel: 0.015
});

addBox('click', 1.8, 0.2, 0.55, steelMat, barrelPos.x + 2.2, 3.5, barrelPos.z + 0.2, 0.3);
addBox('click_spring', 2.1, 0.08, 0.5, blueSteelMat, barrelPos.x + 2.5, 3.42, barrelPos.z - 0.3, -0.1);

const centerWheel = addGear('center_wheel', 80, centerRadius, 0.35, steelMat, 0, 1.6, 0, {
  crossingCount: 5,
  module: 0.1,
  bevel: 0.012
});
centerWheel.userData = { teeth: 80, pinion: centerPinion, radius: centerRadius, pinionRadius: centerPinionRadius };

const centerPinionMesh = addGear('center_pinion', centerPinion, centerPinionRadius, 0.5, steelMat, 0, 2.2, 0, {
  crossingCount: 0,
  module: 0.1,
  bevel: 0.01
});

const thirdWheel = addGear('third_wheel', thirdTeeth, thirdRadius, 0.35, steelMat, thirdPos.x, 1.0, thirdPos.z, {
  crossingCount: 5,
  module: 0.1,
  bevel: 0.012
});
thirdWheel.userData = { teeth: thirdTeeth, pinion: thirdPinion, radius: thirdRadius, pinionRadius: thirdPinionRadius };

const thirdPinionMesh = addGear('third_pinion', thirdPinion, thirdPinionRadius, 0.5, steelMat, thirdPos.x, 1.6, thirdPos.z, {
  crossingCount: 0,
  module: 0.1,
  bevel: 0.01
});

const fourthWheel = addGear('fourth_wheel', fourthTeeth, fourthRadius, 0.35, steelMat, fourthPos.x, 0.4, fourthPos.z, {
  crossingCount: 5,
  module: 0.1,
  bevel: 0.012
});
fourthWheel.userData = { teeth: fourthTeeth, pinion: fourthPinion, radius: fourthRadius, pinionRadius: fourthPinionRadius };

const fourthPinionMesh = addGear('fourth_pinion', fourthPinion, fourthPinionRadius, 0.5, steelMat, fourthPos.x, 1.0, fourthPos.z, {
  crossingCount: 0,
  module: 0.1,
  bevel: 0.01
});

const escapeWheel = addGear('escape_wheel', escapeTeeth, escapeRadius, 0.18, steelMat, escapePos.x, -0.2, escapePos.z, {
  crossingCount: 5,
  module: 0.1,
  bevel: 0.008
});
escapeWheel.userData = { teeth: escapeTeeth, pinion: escapePinion, radius: escapeRadius, pinionRadius: escapePinionRadius };

const escapePinionMesh = addGear('escape_pinion', escapePinion, escapePinionRadius, 0.4, steelMat, escapePos.x, 0.4, escapePos.z, {
  crossingCount: 0,
  module: 0.1,
  bevel: 0.008
});

const palletShape = new THREE.Shape();
palletShape.moveTo(-2.35, -0.12);
palletShape.lineTo(-1.9, -0.12);
palletShape.lineTo(-1.9, 0.12);
palletShape.lineTo(-0.45, 0.18);
palletShape.lineTo(0.35, 0.62);
palletShape.lineTo(1.05, 0.62);
palletShape.lineTo(1.05, 0.34);
palletShape.lineTo(0.55, 0.22);
palletShape.lineTo(0.55, -0.22);
palletShape.lineTo(1.05, -0.34);
palletShape.lineTo(1.05, -0.62);
palletShape.lineTo(0.35, -0.62);
palletShape.lineTo(-0.45, -0.18);
palletShape.closePath();
const palletGeo = new THREE.ExtrudeGeometry(palletShape, {
  depth: 0.16,
  bevelEnabled: true,
  bevelSegments: 2,
  steps: 1,
  bevelSize: 0.015,
  bevelThickness: 0.015,
  curveSegments: 8
});
palletGeo.rotateX(-Math.PI / 2);
palletGeo.translate(0, -0.08, 0);
const palletFork = new THREE.Mesh(palletGeo, steelMat);
palletFork.name = 'pallet_fork';
palletFork.position.set(forkPos.x, 0.1, forkPos.z);
palletFork.rotation.y = forkAngle;
palletFork.castShadow = true;
palletFork.receiveShadow = true;

const stoneGeo = new THREE.BoxGeometry(0.24, 0.12, 0.18);
const palletStoneEntry = new THREE.Mesh(stoneGeo, rubyMat);
palletStoneEntry.name = 'pallet_stone_entry';
palletStoneEntry.position.set(1.0, 0.08, 0.52);
palletFork.add(palletStoneEntry);
const palletStoneExit = new THREE.Mesh(stoneGeo, rubyMat);
palletStoneExit.name = 'pallet_stone_exit';
palletStoneExit.position.set(1.0, 0.08, -0.52);
palletFork.add(palletStoneExit);
addPart(palletFork);

const balanceGeo = new THREE.TorusGeometry(5.2, 0.35, 12, 96);
balanceGeo.rotateX(Math.PI / 2);
const balanceWheel = new THREE.Mesh(balanceGeo, steelMat);
balanceWheel.name = 'balance_wheel';
balanceWheel.position.set(balancePos.x, 1.1, balancePos.z);
balanceWheel.castShadow = true;
balanceWheel.receiveShadow = true;

for (let i = 0; i < 3; i++) {
  const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.18, 4.4), steelMat);
  spoke.name = `balance_spoke_${i + 1}`;
  spoke.rotation.y = (i * Math.PI) / 3;
  balanceWheel.add(spoke);
}
for (let i = 0; i < 4; i++) {
  const a = (i * Math.PI) / 2;
  const screw = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.18, 10), blueSteelMat);
  screw.name = `balance_screw_${i + 1}`;
  screw.position.set(Math.cos(a) * 5.2, 0.2, Math.sin(a) * 5.2);
  balanceWheel.add(screw);
}
addPart(balanceWheel);

addCylinder('balance_staff', 0.18, 3.2, steelMat, balancePos.x, 0.7, balancePos.z, 16);

const hairspring = createSpiralRibbon('hairspring', 0.35, 2.0, 7, 0.06, 0.035, spiralMat, 220);
hairspring.position.set(balancePos.x, 1.75, balancePos.z);
addPart(hairspring);
updateSpiralRibbon(hairspring, 0);

addCylinder('stud', 0.16, 1.3, steelMat, balancePos.x + 2.0, 2.15, balancePos.z, 14);

const cannonPinion = addGear('cannon_pinion', 12, 0.6, 0.5, steelMat, 0, 3.1, 0, {
  crossingCount: 0,
  module: 0.1,
  bevel: 0.01
});
cannonPinion.userData = { teeth: 12, pinion: 0, radius: 0.6, pinionRadius: 0 };

const minuteWheel = addGear('minute_wheel', 48, 2.4, 0.3, steelMat, minutePos.x, 3.1, minutePos.z, {
  crossingCount: 5,
  module: 0.1,
  bevel: 0.01
});
minuteWheel.userData = { teeth: 48, pinion: 15, radius: 2.4, pinionRadius: 0.75 };

const minutePinion = addGear('minute_pinion', 15, 0.75, 0.35, steelMat, minutePos.x, 2.6, minutePos.z, {
  crossingCount: 0,
  module: 0.1,
  bevel: 0.01
});

const hourWheel = addGear('hour_wheel', 45, 2.25, 0.3, steelMat, 0, 2.6, 0, {
  crossingCount: 5,
  centerHole: 0.7,
  module: 0.1,
  bevel: 0.01
});
hourWheel.userData = { teeth: 45, pinion: 0, radius: 2.25, pinionRadius: 0 };

const hourHand = new THREE.Mesh(createHandGeometry(4.8, 0.55, 1.1, 0.08), steelMat);
hourHand.name = 'hour_hand';
hourHand.position.set(0, 3.55, 0);
hourHand.castShadow = true;
addPart(hourHand);

const minuteHand = new THREE.Mesh(createHandGeometry(7.0, 0.42, 1.3, 0.08), steelMat);
minuteHand.name = 'minute_hand';
minuteHand.position.set(0, 3.75, 0);
minuteHand.castShadow = true;
addPart(minuteHand);

const smallSecondsHand = new THREE.Mesh(createHandGeometry(4.2, 0.22, 1.0, 0.06), steelMat);
smallSecondsHand.name = 'small_seconds_hand';
smallSecondsHand.position.set(fourthPos.x, 3.15, fourthPos.z);
smallSecondsHand.castShadow = true;
addPart(smallSecondsHand);

const crown = addCylinder('crown', 1.15, 1.2, goldMat, 20.5, 1.2, 0, 24, 'x');
const stem = addCylinder('stem', 0.25, 4.0, steelMat, 18.0, 1.2, 0, 16, 'x');
const settingLever = addBox('setting_lever', 3.0, 0.2, 0.8, steelMat, 15.5, 2.0, 0, 0.2);
const click = addBox('click', 1.8, 0.2, 0.55, steelMat, barrelPos.x + 2.2, 3.5, barrelPos.z + 0.2, 0.3);
const clickSpring = addBox('click_spring', 2.1, 0.08, 0.5, blueSteelMat, barrelPos.x + 2.5, 3.42, barrelPos.z - 0.3, -0.1);

const jewelPositions = [
  new THREE.Vector3(barrelPos.x, 3.65, barrelPos.z),
  new THREE.Vector3(0, 3.55, 0),
  new THREE.Vector3(thirdPos.x, 3.45, thirdPos.z),
  new THREE.Vector3(fourthPos.x, 3.25, fourthPos.z),
  new THREE.Vector3(escapePos.x, 2.8, escapePos.z),
  new THREE.Vector3(forkPos.x, 1.4, forkPos.z),
  new THREE.Vector3(balancePos.x, 3.1, balancePos.z),
  new THREE.Vector3(balancePos.x, -1.5, balancePos.z),
  new THREE.Vector3(barrelPos.x, 4.2, barrelPos.z),
  new THREE.Vector3(minutePos.x, 3.65, minutePos.z),
  new THREE.Vector3(0, 3.2, 0),
  new THREE.Vector3(15.5, 2.5, 0),
  new THREE.Vector3(barrelPos.x + 2.3, 3.8, barrelPos.z + 0.2),
  new THREE.Vector3(17.5, 2.2, 0),
  new THREE.Vector3(0, 0.8, 0),
  new THREE.Vector3(thirdPos.x, 0.2, thirdPos.z),
  new THREE.Vector3(fourthPos.x, -0.1, fourthPos.z)
];
for (let i = 0; i < jewelPositions.length; i++) {
  addJewel(i + 1, jewelPositions[i].x, jewelPositions[i].y, jewelPositions[i].z);
}

addScrew('screw_1', -13.5, 3.15, 2.4, 0.45);
addScrew('screw_2', 13.0, 3.1, 6.8, 0.45);
addScrew('screw_3', -14.0, 2.85, -7.0, 0.45);
addScrew('screw_4', -8.0, -0.15, -12.0, 0.42);
addScrew('screw_5', 11.0, -0.15, 11.0, 0.42);
addScrew('screw_6', barrelPos.x, 3.6, barrelPos.z, 0.42);

function prepareExplode(): void {
  for (const obj of parts) {
    const p = obj.position.clone();
    const radial = new THREE.Vector3(p.x, 0, p.z);
    if (radial.lengthSq() < 1e-6) radial.set(0, 0, 1);
    radial.normalize();
    const h = hashString(obj.name);
    const jitter = new THREE.Vector3(
      Math.sin(h * 0.37),
      Math.cos(h * 0.71) * 0.6,
      Math.sin(h * 1.13)
    );
    const up = p.y >= 0 ? 1 : -1;
    const dir = radial
      .clone()
      .multiplyScalar(1.0)
      .add(new THREE.Vector3(0, up * 0.85, 0))
      .add(jitter.multiplyScalar(0.35))
      .normalize();
    const dist = 5.5 + Math.min(10, p.length() * 0.35) + (h % 5) * 0.7;
    obj.userData.explodeBase = p;
    obj.userData.explodeDirection = dir;
    obj.userData.explodeDistance = dist;
  }
}

function applyExplode(f: number): void {
  const k = THREE.MathUtils.clamp(f, 0, 1);
  for (const obj of parts) {
    const base = obj.userData.explodeBase as THREE.Vector3 | undefined;
    const dir = obj.userData.explodeDirection as THREE.Vector3 | undefined;
    const dist = obj.userData.explodeDistance as number | undefined;
    if (base && dir && dist !== undefined) {
      obj.position.copy(base).addScaledVector(dir, k * dist);
    }
  }
}

let simTime = 0;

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

function getState(): WatchState {
  const k = Math.floor(5 * simTime);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * simTime);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI / 30);
  const fourth = (2 * Math.PI * tau) / 60;
  const third = -fourth * (fourthPinion / thirdTeeth);
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = -center * (centerPinion / barrelTeeth);
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t: simTime, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function updateMotion(): void {
  const s = getState();

  if (mainspringBarrel) mainspringBarrel.rotation.y = s.barrel;
  if (barrelLid) barrelLid.rotation.y = s.barrel;
  if (centerWheel) centerWheel.rotation.y = s.center;
  if (centerPinionMesh) centerPinionMesh.rotation.y = s.center;
  if (thirdWheel) thirdWheel.rotation.y = s.third;
  if (thirdPinionMesh) thirdPinionMesh.rotation.y = s.third;
  if (fourthWheel) fourthWheel.rotation.y = s.fourth;
  if (fourthPinionMesh) fourthPinionMesh.rotation.y = s.fourth;
  if (escapeWheel) escapeWheel.rotation.y = s.escape;
  if (escapePinionMesh) escapePinionMesh.rotation.y = s.escape;
  if (palletFork) palletFork.rotation.y = forkAngle + s.pallet;
  if (balanceWheel) balanceWheel.rotation.y = s.balance;
  if (hairspring) updateSpiralRibbon(hairspring, s.balance);

  if (cannonPinion) cannonPinion.rotation.y = s.center;
  const minuteAngle = -(s.center * 12) / 48;
  if (minuteWheel) minuteWheel.rotation.y = minuteAngle;
  if (minutePinion) minutePinion.rotation.y = minuteAngle;
  if (hourWheel) hourWheel.rotation.y = s.hour;
  if (minuteHand) minuteHand.rotation.y = s.minute;
  if (hourHand) hourHand.rotation.y = s.hour;
  if (smallSecondsHand) smallSecondsHand.rotation.y = s.second;
}

let explodeCurrent = 0;
let explodeTarget = 0;
let explodeAnimating = false;

function setExplode(f: number): void {
  const c = THREE.MathUtils.clamp(f, 0, 1);
  explodeCurrent = c;
  explodeTarget = c;
  explodeAnimating = false;
  applyExplode(c);
}

function toggleExplode(): void {
  explodeTarget = explodeCurrent > 0.5 ? 0 : 1;
  explodeAnimating = true;
}

function step(dt: number): void {
  simTime += dt;
  updateMotion();
}

function reset(): void {
  simTime = 0;
  updateMotion();
}

const watch = {
  paused: false,
  parts,
  reset,
  step,
  state: getState,
  explode: setExplode
};

prepareExplode();
applyExplode(0);
updateMotion();

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
(window as any).__ready = false;

const labelDefs: { name: string; text: string }[] = [
  { name: 'mainspring_barrel', text: 'Barrel / mainspring' },
  { name: 'center_wheel', text: 'Center wheel (1 h)' },
  { name: 'third_wheel', text: 'Third wheel' },
  { name: 'fourth_wheel', text: 'Fourth wheel (small seconds)' },
  { name: 'escape_wheel', text: 'Escape wheel (15 teeth)' },
  { name: 'pallet_fork', text: 'Pallet fork' },
  { name: 'balance_wheel', text: 'Balance (2.5 Hz)' },
  { name: 'hairspring', text: 'Hairspring' },
  { name: 'crown', text: 'Crown' },
  { name: 'main_plate', text: 'Main plate' },
  { name: 'train_bridge', text: 'Train bridge' },
  { name: 'balance_cock', text: 'Balance cock' }
];

const labelLayer = document.createElement('div');
labelLayer.style.cssText = 'position:fixed; inset:0; pointer-events:none; overflow:hidden; z-index:1;';
document.body.appendChild(labelLayer);

interface LabelItem {
  el: HTMLDivElement;
  target: THREE.Object3D;
  offset: THREE.Vector3;
}

const labelData: LabelItem[] = [];

for (const def of labelDefs) {
  const target = parts.find((p) => p.name === def.name);
  if (!target) continue;
  const el = document.createElement('div');
  el.textContent = def.text;
  el.style.cssText =
    'position:absolute; left:0; top:0; padding:2px 6px; border-radius:4px; ' +
    'background:rgba(0,0,0,0.46); color:#f2e9d6; font:11px/1.15 Arial, sans-serif; ' +
    'letter-spacing:0.2px; white-space:nowrap; text-shadow:0 1px 2px #000; pointer-events:none;';
  labelLayer.appendChild(el);
  labelData.push({ el, target, offset: new THREE.Vector3(0, 0.9, 0) });
}

const button = document.createElement('button');
button.textContent = 'EXPLODE / ASSEMBLE (E)';
button.style.cssText =
  'position:fixed; right:14px; top:14px; z-index:2; padding:8px 12px; border:1px solid rgba(230,210,170,0.4); ' +
  'border-radius:6px; background:rgba(18,18,20,0.82); color:#e8d8b7; font:12px/1 Arial, sans-serif; ' +
  'letter-spacing:0.5px; cursor:pointer; backdrop-filter:blur(4px);';
button.addEventListener('click', toggleExplode);
document.body.appendChild(button);

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === 'e' || event.key === 'E') {
    event.preventDefault();
    toggleExplode();
  }
});

function updateLabels(): void {
  const v = new THREE.Vector3();
  for (const item of labelData) {
    item.target.getWorldPosition(v);
    v.add(item.offset);
    v.project(camera);
    if (v.z > 1 || v.z < -1) {
      item.el.style.display = 'none';
      continue;
    }
    item.el.style.display = 'block';
    const x = (v.x * 0.5 + 0.5) * window.innerWidth;
    const y = (-v.y * 0.5 + 0.5) * window.innerHeight;
    item.el.style.transform = `translate(-50%, -50%) translate(${x}px, ${y}px)`;
  }
}

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
}

window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let firstFrame = true;

renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 1 / 30);

  if (!watch.paused) step(dt);

  if (explodeAnimating) {
    const speed = 1.8;
    if (explodeCurrent < explodeTarget) {
      explodeCurrent = Math.min(explodeTarget, explodeCurrent + dt * speed);
    } else {
      explodeCurrent = Math.max(explodeTarget, explodeCurrent - dt * speed);
    }
    applyExplode(explodeCurrent);
    if (Math.abs(explodeCurrent - explodeTarget) < 1e-4) explodeAnimating = false;
  }

  updateMotion();
  controls.update();
  updateLabels();
  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});
```