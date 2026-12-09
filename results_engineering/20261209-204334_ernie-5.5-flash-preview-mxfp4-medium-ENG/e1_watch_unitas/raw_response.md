```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const MODULE = 0.1;
const TEETH = {
  barrel: 72,
  center: 80,
  centerPinion: 12,
  third: 75,
  thirdPinion: 10,
  fourth: 80,
  fourthPinion: 10,
  escape: 15,
  escapePinion: 8,
};

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050505);

const camera = new THREE.PerspectiveCamera(
  35,
  window.innerWidth / window.innerHeight,
  0.1,
  200,
);
camera.position.set(0, 25, 23);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  alpha: false,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.setClearColor(0x050505, 1);
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050505';
document.body.appendChild(renderer.domElement);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.065;
controls.minDistance = 12;
controls.maxDistance = 62;
controls.maxPolarAngle = Math.PI * 0.485;
controls.target.set(0, 0, 0);

const pmrem = new THREE.PMREMGenerator(renderer);
const envTexture = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envTexture;

const composer = new EffectComposer(renderer);
composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, {
  focus: 31,
  aperture: 0.00011,
  maxblur: 0.008,
});
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

const keyLight = new THREE.DirectionalLight(0xfff2d8, 3.2);
keyLight.position.set(12, 24, 14);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.camera.near = 0.1;
keyLight.shadow.camera.far = 80;
keyLight.shadow.bias = -0.00035;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xbfd4ff, 1.15);
fillLight.position.set(-16, 12, -10);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xffe2b0, 2.1);
rimLight.position.set(0, 9, -19);
scene.add(rimLight);

const hemi = new THREE.HemisphereLight(0xffffff, 0x111111, 0.32);
scene.add(hemi);

function makeCanvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D canvas unavailable');
  draw(ctx, width, height);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function makeGenevaTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#b9a36a';
    ctx.fillRect(0, 0, w, h);
    ctx.save();
    ctx.translate(w / 2, h / 2);
    ctx.rotate(-Math.PI / 4);
    const stripe = 34;
    for (let x = -w * 1.5; x < w * 1.5; x += stripe) {
      const grad = ctx.createLinearGradient(x, 0, x + stripe, 0);
      grad.addColorStop(0, 'rgba(255,245,210,0.30)');
      grad.addColorStop(0.45, 'rgba(255,255,255,0.08)');
      grad.addColorStop(0.55, 'rgba(70,50,20,0.18)');
      grad.addColorStop(1, 'rgba(255,245,210,0.22)');
      ctx.fillStyle = grad;
      ctx.fillRect(x, -h * 1.5, stripe, h * 3);
    }
    ctx.restore();
    ctx.globalAlpha = 0.10;
    for (let i = 0; i < 1800; i++) {
      const x = Math.random() * w;
      const y = Math.random() * h;
      ctx.fillStyle = i % 2 ? '#fff6d8' : '#4b3415';
      ctx.fillRect(x, y, 1, 1);
    }
    ctx.globalAlpha = 1;
  });
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2.2, 2.2);
  return tex;
}

function makePerlageTexture(): THREE.CanvasTexture {
  const tex = makeCanvasTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#b8a06a';
    ctx.fillRect(0, 0, w, h);
    const step = 42;
    for (let y = -step; y < h + step; y += step) {
      for (let x = -step; x < w + step; x += step) {
        const ox = x + ((Math.floor(y / step) & 1) ? step * 0.5 : 0);
        const grad = ctx.createRadialGradient(
          ox,
          y,
          1,
          ox,
          y,
          step * 0.72,
        );
        grad.addColorStop(0, 'rgba(255,248,220,0.42)');
        grad.addColorStop(0.55, 'rgba(210,190,140,0.22)');
        grad.addColorStop(0.82, 'rgba(70,50,20,0.16)');
        grad.addColorStop(1, 'rgba(255,248,220,0.02)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(ox, y, step * 0.72, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 0.08;
    for (let i = 0; i < 2200; i++) {
      ctx.fillStyle = i % 2 ? '#fff8dc' : '#3e2b10';
      ctx.fillRect(Math.random() * w, Math.random() * h, 1, 1);
    }
    ctx.globalAlpha = 1;
  });
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3.2, 3.2);
  return tex;
}

function makeTextTexture(text: string): THREE.CanvasTexture {
  return makeCanvasTexture(1024, 128, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.font = 'bold 52px Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(28,22,12,0.88)';
    ctx.fillText(text, w / 2, h / 2 + 2);
  });
}

const genevaTexture = makeGenevaTexture();
const perlageTexture = makePerlageTexture();
const textTexture = makeTextTexture('UNITAS 6497 17 JEWELS SWISS MADE');

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xc7a45c,
  metalness: 1,
  roughness: 0.28,
  envMapIntensity: 1.25,
  clearcoat: 0.18,
  clearcoatRoughness: 0.25,
});
const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xd8b35c,
  metalness: 1,
  roughness: 0.2,
  envMapIntensity: 1.5,
  clearcoat: 0.3,
});
const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xb9c0c8,
  metalness: 1,
  roughness: 0.22,
  envMapIntensity: 1.45,
});
const polishedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd7dde4,
  metalness: 1,
  roughness: 0.1,
  envMapIntensity: 1.8,
  clearcoat: 0.5,
  clearcoatRoughness: 0.08,
});
const bluedMat = new THREE.MeshPhysicalMaterial({
  color: 0x17336f,
  metalness: 0.92,
  roughness: 0.18,
  envMapIntensity: 1.5,
  clearcoat: 0.45,
});
const darkMat = new THREE.MeshStandardMaterial({
  color: 0x050505,
  metalness: 0.25,
  roughness: 0.75,
});
const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0x9d1024,
  metalness: 0,
  roughness: 0.07,
  transmission: 0.62,
  thickness: 0.45,
  transparent: true,
  opacity: 0.94,
  clearcoat: 1,
  clearcoatRoughness: 0.04,
  ior: 1.72,
  envMapIntensity: 1.6,
});
const plateSideMat = new THREE.MeshPhysicalMaterial({
  color: 0xb59a5f,
  metalness: 1,
  roughness: 0.3,
  envMapIntensity: 1.15,
});
const plateTopMat = new THREE.MeshPhysicalMaterial({
  color: 0xc8ad70,
  map: perlageTexture,
  metalness: 0.94,
  roughness: 0.34,
  envMapIntensity: 1.2,
});
const plateBottomMat = new THREE.MeshPhysicalMaterial({
  color: 0x6d5a34,
  metalness: 0.9,
  roughness: 0.45,
});
const bridgeTopMat = new THREE.MeshPhysicalMaterial({
  color: 0xc9ae70,
  map: genevaTexture,
  metalness: 1,
  roughness: 0.3,
  envMapIntensity: 1.25,
});
const hairspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x1a3b8f,
  metalness: 0.9,
  roughness: 0.16,
  envMapIntensity: 1.6,
  side: THREE.DoubleSide,
});
const mainspringMat = new THREE.MeshPhysicalMaterial({
  color: 0x24478f,
  metalness: 0.9,
  roughness: 0.2,
  envMapIntensity: 1.5,
  side: THREE.DoubleSide,
});

const parts: THREE.Object3D[] = [];
const objectByName = new Map<string, THREE.Object3D>();
const refs: Record<string, THREE.Object3D> = {};

function register<T extends THREE.Object3D>(obj: T, name: string): T {
  if (!name) throw new Error('Part name must be non-empty');
  if (objectByName.has(name)) throw new Error(`Duplicate part name: ${name}`);
  obj.name = name;
  objectByName.set(name, obj);
  parts.push(obj);
  obj.traverse((child) => {
    const mesh = child as THREE.Mesh;
    if (mesh.isMesh) {
      mesh.castShadow = true;
      mesh.receiveShadow = true;
    }
  });
  return obj;
}

function polar(radius: number, angle: number): { x: number; y: number } {
  return { x: Math.cos(angle) * radius, y: Math.sin(angle) * radius };
}

function createGearGeometry(
  teeth: number,
  pitchRadius: number,
  module: number,
  thickness: number,
  spokes: number,
  centerHole: number,
  escapeStyle = false,
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  const rootRadius = Math.max(0.05, pitchRadius - module * 1.1);
  const outerRadius = pitchRadius + module * 0.9;
  const pitchAngle = (Math.PI * 2) / teeth;
  const toothHalf = pitchAngle * (escapeStyle ? 0.16 : 0.28);
  const rootHalf = pitchAngle * 0.5;

  for (let i = 0; i < teeth; i++) {
    const a = i * pitchAngle;
    const p0 = polar(rootRadius, a - rootHalf);
    const p1 = polar(outerRadius, a - toothHalf);
    const p2 = polar(outerRadius, a + toothHalf);
    const p3 = polar(rootRadius, a + rootHalf);
    if (i === 0) shape.moveTo(p0.x, p0.y);
    shape.lineTo(p1.x, p1.y);
    shape.lineTo(p2.x, p2.y);
    shape.lineTo(p3.x, p3.y);
  }
  shape.closePath();

  if (centerHole > 0.001) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, centerHole, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }

  if (spokes > 0 && pitchRadius > 1.0) {
    const r0 = Math.max(centerHole * 1.65, pitchRadius * 0.25);
    const r1 = rootRadius * 0.78;
    if (r1 > r0 + 0.05) {
      const sector = (Math.PI * 2) / spokes;
      const half = sector * 0.32;
      for (let i = 0; i < spokes; i++) {
        const a0 = i * sector + sector * 0.5 - half;
        const a1 = i * sector + sector * 0.5 + half;
        const hole = new THREE.Path();
        const p0 = polar(r0, a0);
        hole.moveTo(p0.x, p0.y);
        const p1 = polar(r1, a0);
        hole.lineTo(p1.x, p1.y);
        hole.absarc(0, 0, r1, a0, a1, false);
        const p2 = polar(r0, a1);
        hole.lineTo(p2.x, p2.y);
        hole.absarc(0, 0, r0, a1, a0, true);
        hole.closePath();
        shape.holes.push(hole);
      }
    }
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: false,
    curveSegments: 10,
    steps: 1,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  return geo;
}

function createSpiralRibbonGeometry(
  innerRadius: number,
  outerRadius: number,
  turns: number,
  width: number,
  thickness: number,
  segments: number,
): THREE.BufferGeometry {
  const positions: number[] = [];
  const indices: number[] = [];
  for (let i = 0; i <= segments; i++) {
    const t = i / segments;
    const angle = turns * Math.PI * 2 * t;
    const radius = innerRadius + (outerRadius - innerRadius) * t;
    const cx = Math.cos(angle) * radius;
    const cz = Math.sin(angle) * radius;
    const rx = Math.cos(angle);
    const rz = Math.sin(angle);
    const hy = width * 0.5;
    const ht = thickness * 0.5;
    positions.push(
      cx + rx * ht, hy, cz + rz * ht,
      cx - rx * ht, hy, cz - rz * ht,
      cx - rx * ht, -hy, cz - rz * ht,
      cx + rx * ht, -hy, cz + rz * ht,
    );
  }
  for (let i = 0; i < segments; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    indices.push(
      a + 0, b + 0, b + 1, a + 0, b + 1, a + 1,
      a + 1, b + 1, b + 2, a + 1, b + 2, a + 2,
      a + 2, b + 2, b + 3, a + 2, b + 3, a + 3,
      a + 3, b + 3, b + 0, a + 3, b + 0, a + 0,
    );
  }
  const last = segments * 4;
  indices.push(
    0, 1, 2, 0, 2, 3,
    last + 0, last + 2, last + 1, last + 0, last + 3, last + 2,
  );
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function createHandGeometry(
  length: number,
  width: number,
  tail: number,
): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  shape.moveTo(0, -tail);
  shape.lineTo(width * 0.5, 0);
  shape.lineTo(width * 0.34, length * 0.74);
  shape.lineTo(0, length);
  shape.lineTo(-width * 0.34, length * 0.74);
  shape.lineTo(-width * 0.5, 0);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.06,
    bevelEnabled: false,
    curveSegments: 8,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -0.03, 0);
  return geo;
}

function createHandMesh(
  name: string,
  length: number,
  width: number,
  tail: number,
  mat: THREE.Material,
  x: number,
  y: number,
  z: number,
): THREE.Mesh {
  const mesh = new THREE.Mesh(createHandGeometry(length, width, tail), mat);
  mesh.position.set(x, y, z);
  register(mesh, name);
  return mesh;
}

function createRoundedRectShape(
  width: number,
  height: number,
  radius: number,
): THREE.Shape {
  const s = new THREE.Shape();
  const w = width * 0.5;
  const h = height * 0.5;
  const r = Math.min(radius, w, h);
  s.moveTo(-w + r, -h);
  s.lineTo(w - r, -h);
  s.quadraticCurveTo(w, -h, w, -h + r);
  s.lineTo(w, h - r);
  s.quadraticCurveTo(w, h, w - r, h);
  s.lineTo(-w + r, h);
  s.quadraticCurveTo(-w, h, -w, h - r);
  s.lineTo(-w, -h + r);
  s.quadraticCurveTo(-w, -h, -w + r, -h);
  s.closePath();
  return s;
}

function createFlatGeometry(
  shape: THREE.Shape,
  thickness: number,
): THREE.ExtrudeGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSize: 0.035,
    bevelThickness: 0.025,
    bevelSegments: 1,
    curveSegments: 10,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  return geo;
}

function createFlatMesh(
  name: string,
  shape: THREE.Shape,
  thickness: number,
  mat: THREE.Material,
  x: number,
  y: number,
  z: number,
  rotY = 0,
): THREE.Mesh {
  const mesh = new THREE.Mesh(createFlatGeometry(shape, thickness), mat);
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  register(mesh, name);
  return mesh;
}

function createBridgeMesh(
  name: string,
  shape: THREE.Shape,
  thickness: number,
  x: number,
  y: number,
  z: number,
  rotY = 0,
): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelSize: 0.12,
    bevelThickness: 0.075,
    bevelSegments: 2,
    curveSegments: 12,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  const mesh = new THREE.Mesh(geo, [bridgeTopMat, polishedSteelMat]);
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  register(mesh, name);
  return mesh;
}

function addWheel(
  name: string,
  pinionName: string,
  teeth: number,
  pinionTeeth: number,
  radius: number,
  pinionRadius: number,
  x: number,
  z: number,
  wheelY: number,
  pinionY: number,
  thickness: number,
  spokes: number,
  wheelMat: THREE.Material,
  pinionMat: THREE.Material,
  escapeStyle = false,
): { wheel: THREE.Mesh; pinion: THREE.Mesh } {
  const wheelGeo = createGearGeometry(
    teeth,
    radius,
    MODULE,
    thickness,
    spokes,
    Math.min(0.35, radius * 0.16),
    escapeStyle,
  );
  const wheel = new THREE.Mesh(wheelGeo, wheelMat);
  wheel.position.set(x, wheelY, z);
  wheel.userData = { teeth, pinion: pinionTeeth, radius, pinionRadius };
  register(wheel, name);

  const pinionGeo = createGearGeometry(
    pinionTeeth,
    pinionRadius,
    MODULE,
    thickness * 1.65,
    0,
    Math.min(0.08, pinionRadius * 0.22),
    false,
  );
  const pinion = new THREE.Mesh(pinionGeo, pinionMat);
  pinion.position.set(x, pinionY, z);
  pinion.userData = {
    teeth: pinionTeeth,
    pinion: pinionTeeth,
    radius: pinionRadius,
    pinionRadius,
  };
  register(pinion, pinionName);
  return { wheel, pinion };
}

function addJewel(index: number, x: number, y: number, z: number): void {
  const jewel = new THREE.Mesh(
    new THREE.CylinderGeometry(0.16, 0.16, 0.12, 16),
    rubyMat,
  );
  jewel.position.set(x, y, z);
  register(jewel, `jewel_${index}`);

  const chaton = new THREE.Mesh(
    new THREE.TorusGeometry(0.245, 0.055, 8, 20),
    goldMat,
  );
  chaton.rotation.x = Math.PI / 2;
  chaton.position.set(x, y + 0.02, z);
  register(chaton, `chaton_${index}`);
}

function createScrew(
  name: string,
  x: number,
  y: number,
  z: number,
  rotY: number,
): THREE.Group {
  const group = new THREE.Group();
  group.position.set(x, y, z);
  group.rotation.y = rotY;

  const head = new THREE.Mesh(
    new THREE.CylinderGeometry(0.32, 0.32, 0.16, 20),
    bluedMat,
  );
  head.name = `${name}_head`;
  group.add(head);

  const slot = new THREE.Mesh(
    new THREE.BoxGeometry(0.52, 0.035, 0.075),
    darkMat,
  );
  slot.name = `${name}_slot`;
  slot.position.y = 0.09;
  group.add(slot);

  register(group, name);
  return group;
}

const mainPlate = new THREE.Mesh(
  new THREE.CylinderGeometry(17.5, 17.5, 1.2, 128, 1, false),
  [plateSideMat, plateTopMat, plateBottomMat],
);
mainPlate.position.set(0, -1.0, 0);
register(mainPlate, 'main_plate');

const plateRing = new THREE.Mesh(
  new THREE.TorusGeometry(17.18, 0.12, 8, 128),
  goldMat,
);
plateRing.rotation.x = Math.PI / 2;
plateRing.position.set(0, -0.34, 0);
register(plateRing, 'plate_ring');

const barrelGeo = createGearGeometry(
  TEETH.barrel,
  3.6,
  MODULE,
  1.0,
  0,
  2.4,
  false,
);
const barrel = new THREE.Mesh(barrelGeo, brassMat);
barrel.position.set(-4.2, 0.55, 0);
barrel.userData = {
  teeth: TEETH.barrel,
  pinion: 0,
  radius: 3.6,
  pinionRadius: 0,
};
register(barrel, 'mainspring_barrel');
refs.barrel = barrel;

const arbor = new THREE.Mesh(
  new THREE.CylinderGeometry(0.28, 0.28, 1.8, 16),
  steelMat,
);
arbor.position.set(-4.2, 0.55, 0);
register(arbor, 'arbor');

const mainspring = new THREE.Mesh(
  createSpiralRibbonGeometry(0.35, 2.25, 6.5, 0.7, 0.035, 520),
  mainspringMat,
);
mainspring.position.set(-4.2, 0.55, 0);
register(mainspring, 'mainspring');
refs.mainspring = mainspring;

const center = addWheel(
  'center_wheel',
  'center_pinion',
  TEETH.center,
  TEETH.centerPinion,
  4.0,
  0.6,
  0,
  0,
  0.55,
  0.25,
  0.18,
  5,
  steelMat,
  polishedSteelMat,
);
refs.centerWheel = center.wheel;
refs.centerPinion = center.pinion;

const third = addWheel(
  'third_wheel',
  'third_pinion',
  TEETH.third,
  TEETH.thirdPinion,
  3.75,
  0.5,
  4.5,
  0,
  0.55,
  0.25,
  0.18,
  5,
  steelMat,
  polishedSteelMat,
);
refs.thirdWheel = third.wheel;
refs.thirdPinion = third.pinion;

const fourth = addWheel(
  'fourth_wheel',
  'fourth_pinion',
  TEETH.fourth,
  TEETH.fourthPinion,
  4.0,
  0.5,
  7.981,
  2.438,
  0.55,
  0.25,
  0.18,
  5,
  steelMat,
  polishedSteelMat,
);
refs.fourthWheel = fourth.wheel;
refs.fourthPinion = fourth.pinion;

const escape = addWheel(
  'escape_wheel',
  'escape_pinion',
  TEETH.escape,
  TEETH.escapePinion,
  0.75,
  0.4,
  10.181,
  -1.373,
  0.55,
  0.25,
  0.16,
  3,
  steelMat,
  polishedSteelMat,
  true,
);
refs.escapeWheel = escape.wheel;
refs.escapePinion = escape.pinion;

const palletShape = new THREE.Shape();
palletShape.moveTo(-0.18, -1.25);
palletShape.lineTo(0.18, -1.25);
palletShape.lineTo(0.34, 0.18);
palletShape.lineTo(1.18, 0.78);
palletShape.lineTo(0.98, 1.08);
palletShape.lineTo(0.10, 0.58);
palletShape.lineTo(-0.10, 0.58);
palletShape.lineTo(-0.98, 1.08);
palletShape.lineTo(-1.18, 0.78);
palletShape.lineTo(-0.34, 0.18);
palletShape.closePath();
const palletFork = createFlatMesh(
  'pallet_fork',
  palletShape,
  0.16,
  steelMat,
  6.5,
  0.8,
  -5.0,
  -0.4,
);
refs.palletFork = palletFork;

const palletJewel1 = new THREE.Mesh(
  new THREE.BoxGeometry(0.18, 0.12, 0.18),
  rubyMat,
);
palletJewel1.name = 'pallet_jewel_1';
palletJewel1.position.set(0.92, 0.04, -0.72);
palletFork.add(palletJewel1);

const palletJewel2 = new THREE.Mesh(
  new THREE.BoxGeometry(0.18, 0.12, 0.18),
  rubyMat,
);
palletJewel2.name = 'pallet_jewel_2';
palletJewel2.position.set(-0.92, 0.04, -0.72);
palletFork.add(palletJewel2);

const balanceWheel = new THREE.Group();
const balanceRim = new THREE.Mesh(
  new THREE.TorusGeometry(4.6, 0.25, 12, 64),
  steelMat,
);
balanceRim.rotation.x = Math.PI / 2;
balanceRim.name = 'balance_rim';
balanceWheel.add(balanceRim);

for (let i = 0; i < 3; i++) {
  const spoke = new THREE.Mesh(
    new THREE.BoxGeometry(8.8, 0.12, 0.18),
    steelMat,
  );
  spoke.rotation.y = (i * Math.PI) / 3;
  spoke.name = `balance_spoke_${i + 1}`;
  balanceWheel.add(spoke);
}

for (let i = 0; i < 8; i++) {
  const a = (i * Math.PI) / 4;
  const screw = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.12, 0.18, 10),
    bluedMat,
  );
  screw.position.set(Math.cos(a) * 4.6, 0.18, Math.sin(a) * 4.6);
  screw.name = `balance_screw_${i + 1}`;
  balanceWheel.add(screw);
}
balanceWheel.position.set(0, 0.9, -9.5);
register(balanceWheel, 'balance_wheel');
refs.balanceWheel = balanceWheel;

const balanceStaff = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 2.2, 16),
  steelMat,
);
balanceStaff.position.set(0, 0.9, -9.5);
register(balanceStaff, 'balance_staff');

const hairspring = new THREE.Mesh(
  createSpiralRibbonGeometry(0.25, 1.8, 5, 0.12, 0.012, 420),
  hairspringMat,
);
hairspring.position.set(0, 1.45, -9.5);
register(hairspring, 'hairspring');
refs.hairspring = hairspring;

const stud = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 0.12, 0.35, 12),
  goldMat,
);
stud.position.set(1.8, 1.45, -9.5);
register(stud, 'stud');

const cockShape = new THREE.Shape();
cockShape.moveTo(-1.2, 0);
cockShape.lineTo(1.2, 0);
cockShape.lineTo(0.82, 8.7);
cockShape.quadraticCurveTo(0, 9.8, -0.82, 8.7);
cockShape.closePath();
const balanceCock = new THREE.Group();
const cockArm = new THREE.Mesh(
  createFlatGeometry(cockShape, 0.32),
  [bridgeTopMat, polishedSteelMat],
);
cockArm.name = 'balance_cock_arm';
balanceCock.add(cockArm);
const cockBoss = new THREE.Mesh(
  new THREE.CylinderGeometry(1.0, 1.0, 0.4, 32),
  goldMat,
);
cockBoss.position.set(0, 0.06, -9.5);
cockBoss.name = 'balance_cock_boss';
balanceCock.add(cockBoss);
balanceCock.position.set(0, 1.8, 0);
register(balanceCock, 'balance_cock');

const crownGroup = new THREE.Group();
const crownBody = new THREE.Mesh(
  new THREE.CylinderGeometry(1.1, 1.1, 1.4, 32),
  goldMat,
);
crownBody.rotation.z = Math.PI / 2;
crownBody.name = 'crown_body';
crownGroup.add(crownBody);
for (let i = 0; i < 20; i++) {
  const a = (i * Math.PI * 2) / 20;
  const ridge = new THREE.Mesh(
    new THREE.BoxGeometry(1.18, 0.075, 0.12),
    goldMat,
  );
  ridge.position.set(0, Math.cos(a) * 1.14, Math.sin(a) * 1.14);
  ridge.rotation.x = -a;
  ridge.name = `crown_ridge_${i + 1}`;
  crownGroup.add(ridge);
}
crownGroup.position.set(18.5, 0.4, 0);
register(crownGroup, 'crown');

const stem = new THREE.Mesh(
  new THREE.CylinderGeometry(0.16, 0.16, 6.5, 16),
  steelMat,
);
stem.rotation.z = Math.PI / 2;
stem.position.set(15.2, 0.4, 0);
register(stem, 'stem');

const settingShape = new THREE.Shape();
settingShape.moveTo(-0.2, -1.0);
settingShape.lineTo(0.2, -1.0);
settingShape.lineTo(0.55, 0.4);
settingShape.lineTo(0.15, 1.1);
settingShape.lineTo(-0.15, 1.1);
settingShape.lineTo(-0.55, 0.4);
settingShape.closePath();
createFlatMesh(
  'setting_lever',
  settingShape,
  0.16,
  steelMat,
  12.8,
  0.6,
  2.2,
  -0.5,
);

const clickShape = new THREE.Shape();
clickShape.moveTo(-0.2, -0.8);
clickShape.lineTo(0.2, -0.8);
clickShape.lineTo(0.45, 0.5);
clickShape.lineTo(0.12, 0.95);
clickShape.lineTo(-0.12, 0.95);
clickShape.lineTo(-0.45, 0.5);
clickShape.closePath();
createFlatMesh(
  'click',
  clickShape,
  0.16,
  steelMat,
  -2.0,
  1.6,
  1.2,
  0.3,
);

const ratchetWheel = new THREE.Mesh(
  createGearGeometry(40, 2.0, MODULE, 0.18, 5, 0.25, false),
  steelMat,
);
ratchetWheel.position.set(-4.2, 1.55, 0);
register(ratchetWheel, 'ratchet_wheel');
refs.ratchetWheel = ratchetWheel;

const cannonPinion = new THREE.Mesh(
  createGearGeometry(12, 0.45, MODULE, 0.3, 0, 0.08, false),
  polishedSteelMat,
);
cannonPinion.position.set(0, 2.3, 0);
register(cannonPinion, 'cannon_pinion');
refs.cannonPinion = cannonPinion;

const minuteWheel = new THREE.Mesh(
  createGearGeometry(24, 1.2, MODULE, 0.18, 4, 0.2, false),
  steelMat,
);
minuteWheel.position.set(-2.2, 1.9, 2.2);
register(minuteWheel, 'minute_wheel');
refs.minuteWheel = minuteWheel;

const hourWheel = new THREE.Mesh(
  createGearGeometry(48, 2.8, MODULE, 0.18, 0, 1.2, false),
  steelMat,
);
hourWheel.position.set(0, 1.45, 0);
register(hourWheel, 'hour_wheel');
refs.hourWheel = hourWheel;

const jewelPositions = [
  { x: -4.2, y: 1.7, z: 0 },
  { x: 0, y: 1.0, z: 0 },
  { x: 0, y: -0.3, z: 0 },
  { x: 4.5, y: 1.0, z: 0 },
  { x: 4.5, y: -0.3, z: 0 },
  { x: 7.981, y: 1.0, z: 2.438 },
  { x: 7.981, y: -0.3, z: 2.438 },
  { x: 10.181, y: 1.0, z: -1.373 },
  { x: 10.181, y: -0.3, z: -1.373 },
  { x: 6.5, y: 1.0, z: -5.0 },
  { x: 6.5, y: -0.3, z: -5.0 },
  { x: 0, y: 1.7, z: -9.5 },
  { x: 0, y: -0.3, z: -9.5 },
  { x: 0, y: 2.4, z: 0 },
  { x: -2.2, y: 2.1, z: 2.2 },
  { x: 0, y: 1.6, z: 0 },
  { x: -4.2, y: 1.8, z: 0 },
];
for (let i = 0; i < jewelPositions.length; i++) {
  const p = jewelPositions[i];
  addJewel(i + 1, p.x, p.y, p.z);
}

createBridgeMesh(
  'barrel_bridge',
  createRoundedRectShape(8, 4, 1.2),
  0.35,
  -4.2,
  1.0,
  0,
);
createBridgeMesh(
  'train_bridge',
  createRoundedRectShape(10, 7, 1.5),
  0.35,
  7.0,
  1.0,
  0.5,
);

const engravedText = new THREE.Mesh(
  new THREE.PlaneGeometry(8, 1.0),
  new THREE.MeshBasicMaterial({
    map: textTexture,
    transparent: true,
    depthWrite: false,
    opacity: 0.9,
  }),
);
engravedText.rotation.x = -Math.PI / 2;
engravedText.position.set(7.0, 1.19, 0.5);
register(engravedText, 'engraved_text');

const screwPositions = [
  { x: -6.5, y: 1.35, z: -1.5, r: 0.2 },
  { x: -2.5, y: 1.35, z: 1.5, r: 1.1 },
  { x: 3.5, y: 1.35, z: -2.5, r: 0.7 },
  { x: 8.5, y: 1.35, z: 2.5, r: 1.8 },
  { x: 10.5, y: 1.35, z: -3.0, r: 0.4 },
  { x: 0, y: 1.95, z: -9.5, r: 2.2 },
  { x: -12.0, y: 0.1, z: 8.0, r: 0.9 },
  { x: 12.0, y: 0.1, z: 8.0, r: 1.5 },
];
for (let i = 0; i < screwPositions.length; i++) {
  const p = screwPositions[i];
  createScrew(`screw_${i + 1}`, p.x, p.y, p.z, p.r);
}

const minuteHand = createHandMesh(
  'minute_hand',
  6.8,
  0.55,
  0.8,
  bluedMat,
  0,
  2.95,
  0,
);
refs.minuteHand = minuteHand;

const hourHand = createHandMesh(
  'hour_hand',
  4.8,
  0.7,
  0.7,
  bluedMat,
  0,
  2.75,
  0,
);
refs.hourHand = hourHand;

const secondHand = createHandMesh(
  'second_hand',
  3.2,
  0.18,
  0.5,
  bluedMat,
  7.981,
  2.55,
  2.438,
);
refs.secondHand = secondHand;

const centerCap = new THREE.Mesh(
  new THREE.CylinderGeometry(0.35, 0.35, 0.18, 20),
  goldMat,
);
centerCap.position.set(0, 3.05, 0);
register(centerCap, 'center_cap');

const smallSecondsRing = new THREE.Mesh(
  new THREE.TorusGeometry(3.4, 0.05, 8, 64),
  goldMat,
);
smallSecondsRing.rotation.x = Math.PI / 2;
smallSecondsRing.position.set(7.981, 2.25, 2.438);
register(smallSecondsRing, 'small_seconds_ring');

interface ExplodeData {
  obj: THREE.Object3D;
  base: THREE.Vector3;
  dir: THREE.Vector3;
  dist: number;
}

const explodeData: ExplodeData[] = [];
let explodeCurrent = 0;
let explodeTarget = 0;

function hashString(value: string): number {
  let h = 0;
  for (let i = 0; i < value.length; i++) {
    h = (h * 31 + value.charCodeAt(i)) | 0;
  }
  return Math.abs(h);
}

function buildExplodeData(): void {
  for (let i = 0; i < parts.length; i++) {
    const obj = parts[i];
    const base = obj.position.clone();
    const radial = Math.hypot(base.x, base.z);
    let angle: number;
    if (radial > 0.2) {
      angle =
        Math.atan2(base.z, base.x) +
        ((hashString(obj.name) % 100) / 100 - 0.5) * 0.42 +
        (i % 7) * 0.08;
    } else {
      angle = i * 2.399963;
    }
    const dir = new THREE.Vector3(
      Math.cos(angle),
      0.18 + (i % 5) * 0.06,
      Math.sin(angle),
    );
    if (obj.name === 'main_plate') dir.set(0, -1, 0);
    dir.normalize();
    const dist = obj.name === 'main_plate' ? 5 : 7 + (i % 6) * 1.1;
    explodeData.push({ obj, base, dir, dist });
  }
}

function applyExplode(f: number): void {
  for (const data of explodeData) {
    data.obj.position
      .copy(data.base)
      .addScaledVector(data.dir, f * data.dist);
  }
}

buildExplodeData();
applyExplode(0);

let t = 0;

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

function step(dt: number): void {
  t += dt;
}

function state(): WatchState {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escapeAngle = -k * ((Math.PI * 2) / 30);
  const fourthAngle = (2 * Math.PI * tau) / 60;
  const thirdAngle = (-fourthAngle * TEETH.fourthPinion) / TEETH.third;
  const centerAngle = (2 * Math.PI * tau) / 3600;
  const barrelAngle = (-centerAngle * TEETH.centerPinion) / TEETH.barrel;
  const second = fourthAngle;
  const minute = centerAngle;
  const hour = minute / 12;
  return {
    t,
    balance,
    pallet,
    escape: escapeAngle,
    fourth: fourthAngle,
    third: thirdAngle,
    center: centerAngle,
    barrel: barrelAngle,
    second,
    minute,
    hour,
  };
}

function applyState(s: WatchState): void {
  if (refs.barrel) refs.barrel.rotation.y = s.barrel;
  if (refs.centerWheel) refs.centerWheel.rotation.y = s.center;
  if (refs.centerPinion) refs.centerPinion.rotation.y = s.center;
  if (refs.thirdWheel) refs.thirdWheel.rotation.y = s.third;
  if (refs.thirdPinion) refs.thirdPinion.rotation.y = s.third;
  if (refs.fourthWheel) refs.fourthWheel.rotation.y = s.fourth;
  if (refs.fourthPinion) refs.fourthPinion.rotation.y = s.fourth;
  if (refs.escapeWheel) refs.escapeWheel.rotation.y = s.escape;
  if (refs.escapePinion) refs.escapePinion.rotation.y = s.escape;
  if (refs.palletFork) refs.palletFork.rotation.y = s.pallet;
  if (refs.balanceWheel) refs.balanceWheel.rotation.y = s.balance;
  if (refs.hairspring) {
    const breath = s.balance / (1.2 * Math.PI);
    refs.hairspring.scale.set(1 + 0.06 * breath, 1, 1 + 0.06 * breath);
    refs.hairspring.rotation.y = s.balance * 0.12;
  }
  if (refs.mainspring) refs.mainspring.rotation.y = s.barrel * 0.5;
  if (refs.ratchetWheel) refs.ratchetWheel.rotation.y = s.barrel;
  if (refs.cannonPinion) refs.cannonPinion.rotation.y = s.minute;
  if (refs.minuteWheel) {
    refs.minuteWheel.rotation.y = -s.minute * (TEETH.centerPinion / 36);
  }
  if (refs.hourWheel) refs.hourWheel.rotation.y = s.hour;
  if (refs.secondHand) refs.secondHand.rotation.y = s.second;
  if (refs.minuteHand) refs.minuteHand.rotation.y = s.minute;
  if (refs.hourHand) refs.hourHand.rotation.y = s.hour;
}

function reset(): void {
  t = 0;
  applyState(state());
  if (refs.palletFork) refs.palletFork.rotation.y = 0;
}

function explode(f: number): void {
  const v = THREE.MathUtils.clamp(f, 0, 1);
  explodeCurrent = v;
  explodeTarget = v;
  applyExplode(v);
}

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
}

function updateExplode(delta: number): void {
  const diff = explodeTarget - explodeCurrent;
  if (Math.abs(diff) > 0.0001) {
    const dir = Math.sign(diff);
    explodeCurrent += dir * Math.min(Math.abs(diff), delta * 2.2);
    if (Math.abs(explodeTarget - explodeCurrent) < 0.0001) {
      explodeCurrent = explodeTarget;
    }
    applyExplode(explodeCurrent);
  }
}

const labelContainer = document.createElement('div');
labelContainer.style.cssText =
  'position:fixed;inset:0;pointer-events:none;z-index:10;overflow:hidden;';
document.body.appendChild(labelContainer);

interface LabelData {
  el: HTMLDivElement;
  obj: THREE.Object3D;
  offsetY: number;
}

const labelData: LabelData[] = [];
const labelDefs = [
  { name: 'mainspring_barrel', text: 'Mainspring barrel', offsetY: 1.2 },
  { name: 'center_wheel', text: 'Center wheel', offsetY: 0.9 },
  { name: 'third_wheel', text: 'Third wheel', offsetY: 0.9 },
  { name: 'fourth_wheel', text: 'Fourth wheel', offsetY: 0.9 },
  { name: 'escape_wheel', text: 'Escape wheel', offsetY: 0.8 },
  { name: 'pallet_fork', text: 'Pallet fork', offsetY: 0.8 },
  { name: 'balance_wheel', text: 'Balance wheel', offsetY: 1.0 },
  { name: 'hairspring', text: 'Hairspring', offsetY: 0.7 },
  { name: 'balance_cock', text: 'Balance cock', offsetY: 1.0 },
  { name: 'crown', text: 'Crown', offsetY: 1.0 },
  { name: 'ratchet_wheel', text: 'Ratchet wheel', offsetY: 0.8 },
  { name: 'main_plate', text: 'Main plate', offsetY: 0.4 },
  { name: 'train_bridge', text: 'Train bridge', offsetY: 0.9 },
  { name: 'barrel_bridge', text: 'Barrel bridge', offsetY: 0.9 },
];

for (const def of labelDefs) {
  const obj = objectByName.get(def.name);
  if (!obj) continue;
  const el = document.createElement('div');
  el.textContent = def.text;
  el.style.cssText =
    'position:absolute;left:0;top:0;transform:translate(-50%,-50%);' +
    'padding:2px 6px;border-radius:4px;background:rgba(0,0,0,0.42);' +
    'color:#f2e2bd;font:11px/1.2 Arial,sans-serif;white-space:nowrap;' +
    'text-shadow:0 1px 2px #000;letter-spacing:0.02em;';
  labelContainer.appendChild(el);
  labelData.push({ el, obj, offsetY: def.offsetY });
}

const projected = new THREE.Vector3();

function updateLabels(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  for (const item of labelData) {
    item.obj.getWorldPosition(projected);
    projected.y += item.offsetY;
    projected.project(camera);
    if (projected.z > 1 || projected.z < -1) {
      item.el.style.display = 'none';
      continue;
    }
    const x = (projected.x * 0.5 + 0.5) * w;
    const y = (-projected.y * 0.5 + 0.5) * h;
    item.el.style.display = 'block';
    item.el.style.transform = `translate(-50%,-50%) translate(${x}px,${y}px)`;
  }
}

const button = document.createElement('button');
button.textContent = 'Explode / Assemble (E)';
button.style.cssText =
  'position:fixed;right:18px;bottom:18px;z-index:20;' +
  'padding:10px 14px;border:1px solid rgba(230,200,130,0.55);' +
  'border-radius:8px;background:rgba(20,17,12,0.82);color:#f2e2bd;' +
  'font:13px/1 Arial,sans-serif;cursor:pointer;letter-spacing:0.03em;' +
  'box-shadow:0 4px 18px rgba(0,0,0,0.55);';
button.addEventListener('click', () => toggleExplode());
document.body.appendChild(button);

window.addEventListener('keydown', (event) => {
  if ((event.key === 'e' || event.key === 'E') && !event.repeat) {
    toggleExplode();
  }
});

const watch = {
  parts,
  paused: false,
  reset,
  step,
  state,
  explode,
};

(window as any).__watch = watch;

function onResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  composer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', onResize);

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const rawDelta = clock.getDelta();

  if (!watch.paused) {
    step(Math.min(rawDelta, 1 / 30));
  }

  updateExplode(Math.min(rawDelta, 0.1));

  const s = state();
  applyState(s);

  controls.update();
  updateLabels();
  composer.render();

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
}

renderer.setAnimationLoop(animate);
```