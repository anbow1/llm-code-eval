```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

/* ------------------------------------------------------------------ */
/* Types                                                               */
/* ------------------------------------------------------------------ */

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

interface PartRecord {
  mesh: THREE.Object3D;
  basePos: THREE.Vector3;
  explodeDir: THREE.Vector3;
  explodeDist: number;
  update?: (st: WatchState) => void;
}

interface WatchApi {
  parts: THREE.Object3D[];
  paused: boolean;
  reset: () => void;
  step: (dt: number) => void;
  state: () => WatchState;
  explode: (f: number) => void;
}

/* ------------------------------------------------------------------ */
/* Renderer / Scene / Camera                                           */
/* ------------------------------------------------------------------ */

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  alpha: false,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#06070a';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x06070a);

const camera = new THREE.PerspectiveCamera(
  32,
  window.innerWidth / window.innerHeight,
  0.1,
  300
);
const baseCamPos = new THREE.Vector3(0, 40, 34);
const baseCamTarget = new THREE.Vector3(0, 0, -2);
camera.position.copy(baseCamPos);
camera.lookAt(baseCamTarget);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(baseCamTarget);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 12;
controls.maxDistance = 150;
controls.maxPolarAngle = Math.PI * 0.48;
controls.update();

/* ------------------------------------------------------------------ */
/* Environment + lighting                                               */
/* ------------------------------------------------------------------ */

const pmrem = new THREE.PMREMGenerator(renderer);
pmrem.compileEquirectangularShader();
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
scene.environment = envRT.texture;

const hemi = new THREE.HemisphereLight(0xbfc9d7, 0x1b1b1b, 0.42);
scene.add(hemi);

const keyLight = new THREE.DirectionalLight(0xfff4e6, 3.1);
keyLight.position.set(-18, 36, 24);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 120;
keyLight.shadow.camera.left = -26;
keyLight.shadow.camera.right = 26;
keyLight.shadow.camera.top = 26;
keyLight.shadow.camera.bottom = -26;
keyLight.shadow.bias = -0.00035;
keyLight.shadow.normalBias = 0.03;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x9fb7ff, 0.85);
fillLight.position.set(20, 18, 8);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xfff6ee, 1.7);
rimLight.position.set(8, 14, -30);
scene.add(rimLight);

const bounce = new THREE.PointLight(0xffe4c4, 18, 60, 2);
bounce.position.set(0, 10, 12);
scene.add(bounce);

/* ------------------------------------------------------------------ */
/* Procedural textures                                                 */
/* ------------------------------------------------------------------ */

function makeCanvasTexture(
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D, width: number, height: number) => void,
  repeatX = 1,
  repeatY = 1
): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.anisotropy = Math.min(16, renderer.capabilities.getMaxAnisotropy());
  return tex;
}

const genevaTexture = makeCanvasTexture(
  512,
  512,
  (ctx, w, h) => {
    ctx.fillStyle = '#b8b8b8';
    ctx.fillRect(0, 0, w, h);

    const bands = 8;
    const bandW = w / bands;
    for (let i = 0; i < bands; i++) {
      const x0 = i * bandW;
      const g = ctx.createLinearGradient(x0, 0, x0 + bandW, 0);
      g.addColorStop(0.0, '#6e6e6e');
      g.addColorStop(0.18, '#dcdcdc');
      g.addColorStop(0.5, '#8c8c8c');
      g.addColorStop(0.82, '#f2f2f2');
      g.addColorStop(1.0, '#5e5e5e');
      ctx.fillStyle = g;
      ctx.fillRect(x0, 0, bandW, h);

      ctx.save();
      ctx.beginPath();
      ctx.rect(x0, 0, bandW, h);
      ctx.clip();
      for (let k = 0; k < 170; k++) {
        const x = x0 + Math.random() * bandW;
        const alpha = 0.03 + Math.random() * 0.075;
        ctx.strokeStyle = Math.random() > 0.5
          ? `rgba(255,255,255,${alpha})`
          : `rgba(0,0,0,${alpha})`;
        ctx.lineWidth = 0.6 + Math.random() * 1.1;
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.bezierCurveTo(
          x + (Math.random() - 0.5) * 10,
          h * 0.33,
          x + (Math.random() - 0.5) * 10,
          h * 0.66,
          x + (Math.random() - 0.5) * 4,
          h
        );
        ctx.stroke();
      }
      ctx.restore();
    }

    const vg = ctx.createLinearGradient(0, 0, 0, h);
    vg.addColorStop(0, 'rgba(255,255,255,0.12)');
    vg.addColorStop(0.5, 'rgba(0,0,0,0.08)');
    vg.addColorStop(1, 'rgba(255,255,255,0.08)');
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, w, h);
  },
  0.12,
  0.12
);

const perlageTexture = makeCanvasTexture(
  512,
  512,
  (ctx, w, h) => {
    ctx.fillStyle = '#6a5b35';
    ctx.fillRect(0, 0, w, h);

    const step = 24;
    for (let y = -step; y < h + step; y += step) {
      for (let x = -step; x < w + step; x += step) {
        const ox = ((Math.floor(y / step) & 1) ? step * 0.5 : 0);
        const cx = x + ox;
        const cy = y;
        const r = 17;
        const g = ctx.createRadialGradient(cx - 3, cy - 3, 1, cx, cy, r);
        g.addColorStop(0.0, 'rgba(255,245,205,0.96)');
        g.addColorStop(0.28, 'rgba(214,186,120,0.88)');
        g.addColorStop(0.7, 'rgba(128,102,54,0.72)');
        g.addColorStop(1.0, 'rgba(55,42,21,0.60)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = 'rgba(255,246,210,0.13)';
        ctx.lineWidth = 1;
        for (let a = 0; a < 10; a++) {
          const ang = a * 0.42;
          ctx.beginPath();
          ctx.arc(cx, cy, r * (0.25 + a * 0.075), ang, ang + 0.55);
          ctx.stroke();
        }
      }
    }
  },
  0.065,
  0.065
);

const screwTopTexture = makeCanvasTexture(
  256,
  256,
  (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    const g = ctx.createRadialGradient(w * 0.42, h * 0.42, 4, w / 2, h / 2, w * 0.5);
    g.addColorStop(0, '#d5e4ff');
    g.addColorStop(0.35, '#405a9d');
    g.addColorStop(0.75, '#152a66');
    g.addColorStop(1, '#08143c');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(w / 2, h / 2, w * 0.48, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = 'rgba(2,6,18,0.95)';
    ctx.fillRect(w * 0.16, h * 0.445, w * 0.68, h * 0.11);
    ctx.fillStyle = 'rgba(190,215,255,0.28)';
    ctx.fillRect(w * 0.18, h * 0.435, w * 0.64, h * 0.035);
  },
  1,
  1
);

/* Materials --------------------------------------------------------- */

const steelMat = new THREE.MeshPhysicalMaterial({
  color: 0xd3d7dc,
  metalness: 1.0,
  roughness: 0.19,
  clearcoat: 0.35,
  clearcoatRoughness: 0.12,
  envMapIntensity: 1.55,
});

const steelBrushedMat = new THREE.MeshPhysicalMaterial({
  color: 0xbfc6cd,
  metalness: 1.0,
  roughness: 0.32,
  envMapIntensity: 1.35,
});

const brassMat = new THREE.MeshPhysicalMaterial({
  color: 0xd7ad62,
  metalness: 1.0,
  roughness: 0.24,
  clearcoat: 0.25,
  clearcoatRoughness: 0.15,
  envMapIntensity: 1.45,
});

const plateMat = new THREE.MeshPhysicalMaterial({
  color: 0xcaa15a,
  map: perlageTexture,
  metalness: 1.0,
  roughness: 0.28,
  clearcoat: 0.2,
  clearcoatRoughness: 0.25,
  envMapIntensity: 1.25,
});

const bridgeCapMat = new THREE.MeshPhysicalMaterial({
  color: 0xd7dce2,
  map: genevaTexture,
  metalness: 1.0,
  roughness: 0.25,
  clearcoat: 0.3,
  clearcoatRoughness: 0.18,
  envMapIntensity: 1.45,
});

const bridgeSideMat = new THREE.MeshPhysicalMaterial({
  color: 0xe2e6eb,
  metalness: 1.0,
  roughness: 0.08,
  envMapIntensity: 1.75,
});

const bluedSteelMat = new THREE.MeshPhysicalMaterial({
  color: 0x1a3d86,
  metalness: 0.95,
  roughness: 0.22,
  clearcoat: 0.55,
  clearcoatRoughness: 0.1,
  envMapIntensity: 1.7,
});

const screwSideMat = new THREE.MeshPhysicalMaterial({
  color: 0x183b82,
  metalness: 1.0,
  roughness: 0.2,
  clearcoat: 0.45,
  envMapIntensity: 1.7,
});

const screwTopMat = new THREE.MeshPhysicalMaterial({
  color: 0x264f9f,
  map: screwTopTexture,
  metalness: 1.0,
  roughness: 0.18,
  clearcoat: 0.5,
  envMapIntensity: 1.7,
});

const rubyMat = new THREE.MeshPhysicalMaterial({
  color: 0xc20d26,
  metalness: 0.0,
  roughness: 0.05,
  transmission: 0.65,
  thickness: 0.5,
  ior: 1.76,
  clearcoat: 1.0,
  clearcoatRoughness: 0.02,
  emissive: 0x270008,
  emissiveIntensity: 0.65,
  envMapIntensity: 1.7,
  transparent: false,
});

const goldMat = new THREE.MeshPhysicalMaterial({
  color: 0xe0b45a,
  metalness: 1.0,
  roughness: 0.16,
  clearcoat: 0.3,
  envMapIntensity: 1.7,
});

const darkMat = new THREE.MeshStandardMaterial({
  color: 0x08090c,
  metalness: 0.0,
  roughness: 0.75,
});

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */

const parts: THREE.Object3D[] = [];
const partRecords: PartRecord[] = [];
const usedNames = new Set<string>();
const movementCenter = new THREE.Vector3(0, 2.2, -2.0);

function uniqueName(base: string): string {
  if (!usedNames.has(base)) {
    usedNames.add(base);
    return base;
  }
  let i = 2;
  while (usedNames.has(`${base}_${i}`)) i++;
  const n = `${base}_${i}`;
  usedNames.add(n);
  return n;
}

function registerPart(
  obj: THREE.Object3D,
  requestedName: string,
  update?: (st: WatchState) => void
): THREE.Object3D {
  obj.name = uniqueName(requestedName);
  scene.add(obj);
  parts.push(obj);

  const world = new THREE.Vector3();
  if (obj instanceof THREE.Mesh) {
    world.copy(obj.position);
  } else {
    obj.getWorldPosition(world);
  }

  const dir = new THREE.Vector3(
    world.x - movementCenter.x,
    (world.y - movementCenter.y) * 1.35,
    world.z - movementCenter.z
  );
  const seed = usedNames.size * 1.731;
  const jitter = new THREE.Vector3(
    Math.sin(seed * 1.17) * 1.4,
    Math.cos(seed * 0.73) * 1.05 + 0.4,
    Math.cos(seed * 1.31) * 1.4
  );
  dir.add(jitter);
  if (dir.lengthSq() < 0.05) {
    dir.set(0, 1, 0);
  }
  dir.normalize();

  const distFromCenter = world.distanceTo(movementCenter);
  const explodeDist = 4.8 + Math.min(13.5, distFromCenter * 0.52) + (world.y > 0 ? world.y * 0.55 : 0);

  partRecords.push({
    mesh: obj,
    basePos: world.clone(),
    explodeDir: dir,
    explodeDist,
    update,
  });
  return obj;
}

function disposeGeo(geo: THREE.BufferGeometry): void {
  geo.dispose();
}

/* ------------------------------------------------------------------ */
/* Geometry builders                                                   */
/* ------------------------------------------------------------------ */

function rotatePointXZ(x: number, z: number, an: number): [number, number] {
  const c = Math.cos(an);
  const s = Math.sin(an);
  return [x * c + z * s, -x * s + z * c];
}

function makeGearGeometry(
  teeth: number,
  pitchRadius: number,
  thickness: number,
  opts: {
    addendum?: number;
    dedendum?: number;
    spokeCount?: number;
    hubRadius?: number;
    holeRadius?: number;
    sawtooth?: boolean;
    centerHole?: number;
  } = {}
): THREE.ExtrudeGeometry {
  const add = opts.addendum ?? 0.10;
  const ded = opts.dedendum ?? 0.10;
  const rootR = Math.max(0.08, pitchRadius - ded);
  const tipR = pitchRadius + add;
  const step = (Math.PI * 2) / teeth;

  const shape = new THREE.Shape();

  for (let i = 0; i < teeth; i++) {
    const a = i * step;
    const h = step * 0.5;

    let p1: [number, number];
    let p2: [number, number];
    let p3: [number, number];
    let p4: [number, number];

    if (opts.sawtooth) {
      p1 = [Math.cos(a - h * 0.72) * rootR, Math.sin(a - h * 0.72) * rootR];
      p2 = [Math.cos(a - h * 0.08) * tipR, Math.sin(a - h * 0.08) * tipR];
      p3 = [Math.cos(a + h * 0.14) * tipR, Math.sin(a + h * 0.14) * tipR];
      p4 = [Math.cos(a + h * 0.64) * rootR, Math.sin(a + h * 0.64) * rootR];
    } else {
      const rootHalf = h * 0.58;
      const tipHalf = h * 0.26;
      p1 = [Math.cos(a - rootHalf) * rootR, Math.sin(a - rootHalf) * rootR];
      p2 = [Math.cos(a - tipHalf) * tipR, Math.sin(a - tipHalf) * tipR];
      p3 = [Math.cos(a + tipHalf) * tipR, Math.sin(a + tipHalf) * tipR];
      p4 = [Math.cos(a + rootHalf) * rootR, Math.sin(a + rootHalf) * rootR];
    }

    if (i === 0) {
      shape.moveTo(p1[0], p1[1]);
    } else {
      shape.lineTo(p1[0], p1[1]);
    }
    shape.lineTo(p2[0], p2[1]);
    shape.lineTo(p3[0], p3[1]);
    shape.lineTo(p4[0], p4[1]);
  }
  shape.closePath();

  if (opts.holeRadius) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, opts.holeRadius, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  } else {
    const spokes = opts.spokeCount ?? 0;
    const hubR = opts.hubRadius ?? Math.max(0.42, pitchRadius * 0.18);
    if (spokes > 0) {
      const innerRimR = Math.max(hubR + 0.28, rootR * 0.78);
      const gap = (Math.PI * 2) / spokes;
      const holeHalf = gap * 0.34;
      const rimInner = rootR * 0.80;

      for (let s = 0; s < spokes; s++) {
        const mid = (s + 0.5) * gap;
        const a0 = mid - holeHalf;
        const a1 = mid + holeHalf;
        const path = new THREE.Path();

        path.moveTo(Math.cos(a0) * (hubR + 0.16), Math.sin(a0) * (hubR + 0.16));
        path.lineTo(Math.cos(a0) * innerRimR, Math.sin(a0) * innerRimR);
        path.absarc(0, 0, innerRimR, a0, a1, false);
        path.lineTo(Math.cos(a1) * (hubR + 0.16), Math.sin(a1) * (hubR + 0.16));
        path.absarc(0, 0, hubR + 0.16, a1, a0, true);
        path.closePath();
        shape.holes.push(path);
      }
      void rimInner;
    }

    const ch = opts.centerHole ?? Math.min(0.26, hubR * 0.6);
    if (ch > 0.04) {
      const hole = new THREE.Path();
      hole.absarc(0, 0, ch, 0, Math.PI * 2, true);
      shape.holes.push(hole);
    }
  }

  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: Math.min(0.035, thickness * 0.16),
    bevelSize: Math.min(0.032, pitchRadius * 0.025 + 0.012),
    bevelSegments: 1,
    curveSegments: 20,
    steps: 1,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function shapeFromXZ(points: [number, number][]): THREE.Shape {
  const s = new THREE.Shape();
  points.forEach((p, i) => {
    const x = p[0];
    const y = -p[1];
    if (i === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  });
  s.closePath();
  return s;
}

function extrudeShapeXZ(
  shape: THREE.Shape,
  thickness: number,
  bevel = 0.04
): THREE.ExtrudeGeometry {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 2,
    curveSegments: 24,
    steps: 1,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -thickness / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

function roundedRectShape(width: number, height: number, radius: number): THREE.Shape {
  const s = new THREE.Shape();
  const x = -width / 2;
  const y = -height / 2;
  const w = width;
  const h = height;
  const r = Math.min(radius, width / 2, height / 2);

  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x + w, y + h - r);
  s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x + r, y + h);
  s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x, y + r);
  s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}

function capsuleShape(length: number, width: number): THREE.Shape {
  const r = width / 2;
  const s = new THREE.Shape();
  s.absarc(-length / 2 + r, 0, r, Math.PI / 2, Math.PI * 1.5, false);
  s.lineTo(length / 2 - r, -r);
  s.absarc(length / 2 - r, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(-length / 2 + r, r);
  s.closePath();
  return s;
}

function makeRibbonSpiral(
  innerR: number,
  outerR: number,
  turns: number,
  widthY: number,
  thickness: number,
  samplesPerTurn = 48
): THREE.BufferGeometry {
  const total = Math.max(32, Math.floor(turns * samplesPerTurn));
  const verts: number[] = [];
  const indices: number[] = [];

  for (let i = 0; i <= total; i++) {
    const f = i / total;
    const a = f * turns * Math.PI * 2;
    const r = innerR + (outerR - innerR) * f;
    const c = Math.cos(a);
    const s = Math.sin(a);
    const radialT = thickness * 0.5;
    const yT = widthY * 0.5;

    // 4 corners of a thin rectangular strip cross-section
    const x0 = c * (r - radialT);
    const z0 = s * (r - radialT);
    const x1 = c * (r + radialT);
    const z1 = s * (r + radialT);

    verts.push(x0, -yT, z0);
    verts.push(x0, yT, z0);
    verts.push(x1, yT, z1);
    verts.push(x1, -yT, z1);
  }

  for (let i = 0; i < total; i++) {
    const a = i * 4;
    const b = (i + 1) * 4;
    // sides
    indices.push(a + 0, a + 1, b + 1, a + 0, b + 1, b + 0);
    indices.push(a + 1, a + 2, b + 2, a + 1, b + 2, b + 1);
    indices.push(a + 2, a + 3, b + 3, a + 2, b + 3, b + 2);
    indices.push(a + 3, a + 0, b + 0, a + 3, b + 0, b + 3);
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

/* ------------------------------------------------------------------ */
/* Common part factories                                               */
/* ------------------------------------------------------------------ */

function makeScrew(name: string, x: number, y: number, z: number, scale = 1, rotY = 0): THREE.Mesh {
  const head = new THREE.CylinderGeometry(0.46 * scale, 0.44 * scale, 0.20 * scale, 24, 1, false);
  const mesh = new THREE.Mesh(head, [screwSideMat, screwTopMat, screwSideMat]);
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  registerPart(mesh, name);
  return mesh;
}

function makeJewel(name: string, x: number, y: number, z: number, scale = 1, withChaton = true): THREE.Mesh {
  const geo = new THREE.CylinderGeometry(0.23 * scale, 0.27 * scale, 0.16 * scale, 28);
  const mesh = new THREE.Mesh(geo, rubyMat);
  mesh.position.set(x, y, z);
  mesh.castShadow = false;
  mesh.receiveShadow = false;
  registerPart(mesh, name);

  if (withChaton) {
    const chatonGeo = new THREE.TorusGeometry(0.36 * scale, 0.10 * scale, 10, 32);
    chatonGeo.rotateX(Math.PI / 2);
    const chaton = new THREE.Mesh(chatonGeo, goldMat);
    chaton.position.set(x, y + 0.015, z);
    chaton.castShadow = true;
    registerPart(chaton, `chaton_${name.replace('jewel_', '')}`);
  }
  return mesh;
}

/* ------------------------------------------------------------------ */
/* Main plate                                                          */
/* ------------------------------------------------------------------ */

const plateRadius = 14.6;
const plateShape = new THREE.Shape();
plateShape.absarc(0, 0, plateRadius, 0, Math.PI * 2, false);

// small scallop at crown side so the stem enters naturally
const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
  depth: 1.2,
  bevelEnabled: true,
  bevelThickness: 0.10,
  bevelSize: 0.10,
  bevelSegments: 2,
  curveSegments: 64,
  steps: 1,
});
plateGeo.rotateX(-Math.PI / 2);
plateGeo.translate(0, -0.6, 0);

const mainPlate = new THREE.Mesh(plateGeo, [plateMat, brassMat]);
mainPlate.position.set(0, 0, 0);
mainPlate.receiveShadow = true;
mainPlate.castShadow = true;
registerPart(mainPlate, 'main_plate');

// dark table / backdrop shadow catcher
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(90, 90),
  new THREE.MeshStandardMaterial({
    color: 0x090a0d,
    roughness: 0.62,
    metalness: 0.08,
    envMapIntensity: 0.25,
  })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.55;
ground.receiveShadow = true;
scene.add(ground);

/* ------------------------------------------------------------------ */
/* Wheels and pinions                                                  */
/* ------------------------------------------------------------------ */

const MODULE = 0.1;

const centerPos = new THREE.Vector3(0, 0, 0);
const barrelPos = new THREE.Vector3(-4.2, 0, 0);
const thirdPos = new THREE.Vector3(0, 0, -4.5);
const fourthPos = new THREE.Vector3(-4.25, 0, -4.5);
const escapePos = new THREE.Vector3(-8.65, 0, -4.5);

const wheelData: Record<string, { teeth: number; pinion: number; radius: number; pinionRadius: number }> = {
  barrel: { teeth: 72, pinion: 0, radius: MODULE * 72 / 2, pinionRadius: 0 },
  center: { teeth: 80, pinion: 12, radius: MODULE * 80 / 2, pinionRadius: MODULE * 12 / 2 },
  third: { teeth: 75, pinion: 10, radius: MODULE * 75 / 2, pinionRadius: MODULE * 10 / 2 },
  fourth: { teeth: 80, pinion: 10, radius: MODULE * 80 / 2, pinionRadius: MODULE * 10 / 2 },
  escape: { teeth: 15, pinion: 8, radius: MODULE * 15 / 2, pinionRadius: MODULE * 8 / 2 },
};

function addTrainWheel(
  name: string,
  pos: THREE.Vector3,
  y: number,
  data: { teeth: number; pinion: number; radius: number; pinionRadius: number },
  opts: {
    spokes?: number;
    sawtooth?: boolean;
    holeRadius?: number;
    thickness?: number;
    material?: THREE.Material;
    pinionY?: number;
    pinionName?: string;
    angleKey: keyof WatchState;
  }
): { wheel: THREE.Mesh; pinion: THREE.Mesh | null } {
  const thickness = opts.thickness ?? 0.44;
  const geo = makeGearGeometry(data.teeth, data.radius, thickness, {
    spokeCount: opts.spokes ?? 0,
    sawtooth: opts.sawtooth ?? false,
    holeRadius: opts.holeRadius,
    centerHole: opts.holeRadius ? undefined : Math.min(0.26, data.radius * 0.18),
    hubRadius: Math.max(0.48, data.radius * 0.2),
  });

  const wheel = new THREE.Mesh(geo, opts.material ?? steelMat);
  wheel.position.set(pos.x, y, pos.z);
  wheel.castShadow = true;
  wheel.receiveShadow = true;
  wheel.userData = { ...data };
  registerPart(wheel, name, (st) => {
    wheel.rotation.y = st[opts.angleKey];
  });

  let pinion: THREE.Mesh | null = null;
  if (data.pinion > 0 && opts.pinionY !== undefined) {
    const pGeo = makeGearGeometry(data.pinion, data.pinionRadius, 0.62, {
      addendum: 0.085,
      dedendum: 0.085,
      spokeCount: 0,
      centerHole: Math.min(0.15, data.pinionRadius * 0.35),
    });
    pinion = new THREE.Mesh(pGeo, steelMat);
    pinion.position.set(pos.x, opts.pinionY, pos.z);
    pinion.castShadow = true;
    pinion.receiveShadow = true;
    pinion.userData = { leaves: data.pinion, radius: data.pinionRadius };
    registerPart(pinion, opts.pinionName ?? `${name}_pinion`, (st) => {
      pinion!.rotation.y = st[opts.angleKey];
    });
  }

  return { wheel, pinion };
}

// Barrel (annular toothed drum)
const barrelThickness = 0.72;
const barrelGeo = makeGearGeometry(72, wheelData.barrel.radius, barrelThickness, {
  addendum: 0.10,
  dedendum: 0.10,
  holeRadius: wheelData.barrel.radius - 0.46,
  centerHole: undefined,
});

const barrelWheel = new THREE.Mesh(barrelGeo, brassMat);
barrelWheel.position.set(barrelPos.x, 3.2, barrelPos.z);
barrelWheel.castShadow = true;
barrelWheel.receiveShadow = true;
barrelWheel.userData = { ...wheelData.barrel };
registerPart(barrelWheel, 'mainspring_barrel', (st) => {
  barrelWheel.rotation.y = st.barrel;
});

// barrel floor
const barrelFloorGeo = new THREE.CylinderGeometry(
  wheelData.barrel.radius - 0.36,
  wheelData.barrel.radius - 0.36,
  0.16,
  64
);
const barrelFloor = new THREE.Mesh(barrelFloorGeo, brassMat);
barrelFloor.position.set(barrelPos.x, 2.82, barrelPos.z);
barrelFloor.receiveShadow = true;
barrelFloor.castShadow = true;
registerPart(barrelFloor, 'mainspring_barrel_floor', (st) => {
  barrelFloor.rotation.y = st.barrel;
});

// barrel arbor
const arborGeo = new THREE.CylinderGeometry(0.34, 0.34, 3.9, 24);
const arbor = new THREE.Mesh(arborGeo, steelMat);
arbor.position.set(barrelPos.x, 2.75, barrelPos.z);
arbor.castShadow = true;
registerPart(arbor, 'arbor');

// mainspring ribbon inside the barrel
const mainspringGeo = makeRibbonSpiral(
  0.92,
  wheelData.barrel.radius - 0.52,
  5.2,
  0.52,
  0.055,
  56
);
const mainspring = new THREE.Mesh(mainspringGeo, bluedSteelMat);
mainspring.position.set(barrelPos.x, 3.34, barrelPos.z);
mainspring.castShadow = true;
mainspring.receiveShadow = true;
registerPart(mainspring, 'mainspring', (st) => {
  mainspring.rotation.y = st.barrel;
});

// training wheels
const centerTrain = addTrainWheel(
  'center_wheel',
  centerPos,
  2.2,
  wheelData.center,
  {
    spokes: 5,
    pinionY: 3.2,
    pinionName: 'center_pinion',
    angleKey: 'center',
  }
);

const thirdTrain = addTrainWheel(
  'third_wheel',
  thirdPos,
  1.2,
  wheelData.third,
  {
    spokes: 5,
    pinionY: 2.2,
    pinionName: 'third_pinion',
    angleKey: 'third',
  }
);

const fourthTrain = addTrainWheel(
  'fourth_wheel',
  fourthPos,
  4.2,
  wheelData.fourth,
  {
    spokes: 5,
    pinionY: 1.2,
    pinionName: 'fourth_pinion',
    angleKey: 'fourth',
  }
);

const escapeTrain = addTrainWheel(
  'escape_wheel',
  escapePos,
  2.0,
  wheelData.escape,
  {
    spokes: 0,
    sawtooth: true,
    thickness: 0.34,
    pinionY: 4.2,
    pinionName: 'escape_pinion',
    angleKey: 'escape',
  }
);
void centerTrain;
void thirdTrain;
void fourthTrain;
void escapeTrain;

// arbor staffs for train wheels
function addStaff(name: string, x: number, z: number, y0: number, y1: number, radius: number): THREE.Mesh {
  const g = new THREE.CylinderGeometry(radius, radius, y1 - y0, 18);
  const m = new THREE.Mesh(g, steelMat);
  m.position.set(x, (y0 + y1) / 2, z);
  m.castShadow = true;
  registerPart(m, name);
  return m;
}

addStaff('center_arbor', centerPos.x, centerPos.z, 0.35, 5.45, 0.22);
addStaff('third_arbor', thirdPos.x, thirdPos.z, 0.35, 4.65, 0.18);
addStaff('fourth_arbor', fourthPos.x, fourthPos.z, 0.35, 5.9, 0.18);
addStaff('escape_arbor', escapePos.x, escapePos.z, 0.35, 4.9, 0.17);

/* ------------------------------------------------------------------ */
/* Escapement                                                          */
/* ------------------------------------------------------------------ */

const balanceCenter = new THREE.Vector3(-6.0, 0, -8.0);
const palletPivot = new THREE.Vector3(-7.59, 2.0, -5.9);
const palletDir = new THREE.Vector3(
  escapePos.x - palletPivot.x,
  0,
  escapePos.z - palletPivot.z
).normalize();
const palletBaseAngle = Math.atan2(-palletDir.z, palletDir.x);

// pallet fork shape (local +x points toward the escape wheel)
const forkPts: [number, number][] = [
  [-2.22, 0.50],
  [-1.92, 0.66],
  [-0.62, 0.42],
  [0.48, 0.42],
  [0.94, 0.72],
  [1.26, 0.72],
  [1.26, 0.34],
  [0.86, 0.24],
  [0.86, -0.24],
  [1.26, -0.34],
  [1.26, -0.72],
  [0.94, -0.72],
  [0.48, -0.42],
  [-0.62, -0.42],
  [-1.92, -0.66],
  [-2.22, -0.50],
  [-1.94, -0.23],
  [-1.73, 0.0],
  [-1.94, 0.23],
];
const forkShape = shapeFromXZ(forkPts);
const forkGeo = extrudeShapeXZ(forkShape, 0.26, 0.035);
const palletFork = new THREE.Mesh(forkGeo, steelMat);
palletFork.position.copy(palletPivot);
palletFork.castShadow = true;
palletFork.receiveShadow = true;
registerPart(palletFork, 'pallet_fork', (st) => {
  palletFork.rotation.y = palletBaseAngle + st.pallet;
});

// pallet jewels ride on the fork
function addPalletJewel(name: string, localX: number, localZ: number): THREE.Mesh {
  const g = new THREE.BoxGeometry(0.26, 0.24, 0.22);
  const m = new THREE.Mesh(g, rubyMat);
  m.castShadow = true;
  registerPart(m, name, (st) => {
    const ang = palletBaseAngle + st.pallet;
    const [rx, rz] = rotatePointXZ(localX, localZ, ang);
    m.position.set(palletPivot.x + rx, palletPivot.y + 0.16, palletPivot.z + rz);
    m.rotation.y = ang;
  });
  return m;
}
addPalletJewel('jewel_14', 1.08, 0.52);
addPalletJewel('jewel_15', 1.08, -0.52);

// balance staff
const balanceStaffGeo = new THREE.CylinderGeometry(0.26, 0.26, 4.65, 20);
const balanceStaff = new THREE.Mesh(balanceStaffGeo, steelMat);
balanceStaff.position.set(balanceCenter.x, 3.8, balanceCenter.z);
balanceStaff.castShadow = true;
registerPart(balanceStaff, 'balance_staff', (st) => {
  balanceStaff.rotation.y = st.balance * 0.04;
});

// balance wheel rim (torus lying in XZ plane)
const balanceR = 3.35;
const rimGeo = new THREE.TorusGeometry(balanceR, 0.23, 14, 72);
rimGeo.rotateX(Math.PI / 2);
const balanceWheel = new THREE.Mesh(rimGeo, steelMat);
balanceWheel.position.set(balanceCenter.x, 4.35, balanceCenter.z);
balanceWheel.castShadow = true;
balanceWheel.receiveShadow = true;
registerPart(balanceWheel, 'balance_wheel', (st) => {
  balanceWheel.rotation.y = st.balance;
});

const balanceHub = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.46, 28), steelMat);
balanceHub.position.set(balanceCenter.x, 4.35, balanceCenter.z);
balanceHub.castShadow = true;
registerPart(balanceHub, 'balance_hub', (st) => {
  balanceHub.rotation.y = st.balance;
});

for (let i = 0; i < 4; i++) {
  const spokeGeo = new THREE.BoxGeometry(3.05, 0.22, 0.28);
  spokeGeo.translate(1.62, 0, 0);
  const spoke = new THREE.Mesh(spokeGeo, steelMat);
  const ang = (i * Math.PI) / 2;
  spoke.position.set(balanceCenter.x, 4.35, balanceCenter.z);
  spoke.castShadow = true;
  spoke.receiveShadow = true;
  registerPart(spoke, `balance_spoke_${i + 1}`, (st) => {
    spoke.position.set(balanceCenter.x, 4.35, balanceCenter.z);
    spoke.rotation.y = st.balance + ang;
  });
}

for (let i = 0; i < 12; i++) {
  const a = (i / 12) * Math.PI * 2;
  const lx = Math.cos(a) * (balanceR + 0.18);
  const lz = Math.sin(a) * (balanceR + 0.18);
  const g = new THREE.CylinderGeometry(0.16, 0.18, 0.42, 16);
  g.rotateZ(Math.PI / 2);
  const screw = new THREE.Mesh(g, goldMat);
  screw.castShadow = true;
  registerPart(screw, `balance_screw_${i + 1}`, (st) => {
    const [rx, rz] = rotatePointXZ(lx, lz, st.balance);
    screw.position.set(balanceCenter.x + rx, 4.35, balanceCenter.z + rz);
    screw.rotation.y = st.balance + (-a);
  });
}

// impulse jewel on the balance staff
const impulseGeo = new THREE.CylinderGeometry(0.14, 0.14, 0.34, 16);
const impulseJewel = new THREE.Mesh(impulseGeo, rubyMat);
registerPart(impulseJewel, 'impulse_jewel', (st) => {
  const [rx, rz] = rotatePointXZ(1.10, 0, st.balance);
  impulseJewel.position.set(balanceCenter.x + rx, 2.0, balanceCenter.z + rz);
});

// hairspring: breathing spiral, inner end follows the balance, outer end near stud
const hairspringGeo = makeRibbonSpiral(0.34, 1.86, 7.2, 0.14, 0.022, 46);
const hairspring = new THREE.Mesh(hairspringGeo, bluedSteelMat);
hairspring.position.set(balanceCenter.x, 5.12, balanceCenter.z);
hairspring.castShadow = true;
hairspring.receiveShadow = true;
registerPart(hairspring, 'hairspring', (st) => {
  const amp = 1.2 * Math.PI;
  const breath = 1 + 0.035 * Math.sin((st.balance / amp) * Math.PI * 0.5);
  hairspring.scale.set(breath, 1, breath);
  hairspring.rotation.y = st.balance * 0.075;
  hairspring.position.set(balanceCenter.x, 5.12, balanceCenter.z);
});

// hairspring stud
const studGeo = new THREE.CylinderGeometry(0.18, 0.18, 0.78, 16);
const stud = new THREE.Mesh(studGeo, steelMat);
stud.position.set(balanceCenter.x + 1.92, 5.18, balanceCenter.z);
stud.castShadow = true;
registerPart(stud, 'stud');

/* ------------------------------------------------------------------ */
/* Motion works                                                        */
/* ------------------------------------------------------------------ */

const cannonPos = new THREE.Vector3(centerPos.x, 3.56, centerPos.z);
const minuteWheelPos = new THREE.Vector3(1.8, 0, 0);
const hourWheelY = 4.12;
const minuteWheelY = 3.56;

const cannonTeeth = 10;
const minuteWheelTeeth = 30;
const minutePinionLeaves = 10;
const hourWheelTeeth = 40;
const cannonRadius = 0.45;
const minuteWheelRadius = 1.35;
const minutePinionRadius = 0.35;
const hourWheelRadius = 1.45;

const cannonGeo = makeGearGeometry(cannonTeeth, cannonRadius, 0.46, {
  addendum: 0.07,
  dedendum: 0.07,
  centerHole: 0.12,
});
const cannonPinion = new THREE.Mesh(cannonGeo, steelMat);
cannonPinion.position.copy(cannonPos);
cannonPinion.castShadow = true;
registerPart(cannonPinion, 'cannon_pinion', (st) => {
  cannonPinion.rotation.y = st.center;
});

const minuteWheelGeo = makeGearGeometry(minuteWheelTeeth, minuteWheelRadius, 0.36, {
  spokeCount: 5,
  centerHole: 0.16,
  hubRadius: 0.44,
});
const minuteWheel = new THREE.Mesh(minuteWheelGeo, steelMat);
minuteWheel.position.set(minuteWheelPos.x, minuteWheelY, minuteWheelPos.z);
minuteWheel.castShadow = true;
minuteWheel.receiveShadow = true;
registerPart(minuteWheel, 'minute_wheel', (st) => {
  minuteWheel.rotation.y = -st.center * (cannonTeeth / minuteWheelTeeth);
});

const minutePinionGeo = makeGearGeometry(minutePinionLeaves, minutePinionRadius, 0.42, {
  addendum: 0.065,
  dedendum: 0.065,
  centerHole: 0.10,
});
const minutePinion = new THREE.Mesh(minutePinionGeo, steelMat);
minutePinion.position.set(minuteWheelPos.x, hourWheelY, minuteWheelPos.z);
minutePinion.castShadow = true;
registerPart(minutePinion, 'minute_pinion', (st) => {
  minutePinion.rotation.y = -st.center * (cannonTeeth / minuteWheelTeeth);
});

const hourWheelGeo = makeGearGeometry(hourWheelTeeth, hourWheelRadius, 0.36, {
  spokeCount: 6,
  centerHole: 0.18,
  hubRadius: 0.52,
});
const hourWheel = new THREE.Mesh(hourWheelGeo, steelMat);
hourWheel.position.set(0, hourWheelY, 0);
hourWheel.castShadow = true;
hourWheel.receiveShadow = true;
registerPart(hourWheel, 'hour_wheel', (st) => {
  hourWheel.rotation.y = st.hour;
});

/* ------------------------------------------------------------------ */
/* Bridges and cocks                                                   */
/* ------------------------------------------------------------------ */

function makeBridge(
  name: string,
  shape: THREE.Shape,
  x: number,
  y: number,
  z: number,
  thickness: number,
  rotY = 0
): THREE.Mesh {
  const geo = extrudeShapeXZ(shape, thickness, 0.08);
  const mesh = new THREE.Mesh(geo, [bridgeCapMat, bridgeSideMat]);
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  registerPart(mesh, name);
  return mesh;
}

const bridgeY = 4.98;
const bridgeThick = 0.54;

// train bridge: center to third pivot
const bTrainLen = 4.5;
const bTrainShape = capsuleShape(bTrainLen + 1.1, 1.28);
makeBridge('bridge_train', bTrainShape, 0, bridgeY, -2.25, bridgeThick, 0);

// fourth wheel bridge
const fourthBridgeLen = 4.0;
makeBridge(
  'bridge_fourth',
  capsuleShape(fourthBridgeLen, 1.25),
  -2.125,
  bridgeY,
  -4.5,
  bridgeThick,
  0
);

// barrel bridge
makeBridge(
  'bridge_barrel',
  capsuleShape(6.3, 1.35),
  -2.35,
  bridgeY,
  0,
  bridgeThick,
  0
);

// escape / pallet bridge
const escMid = new THREE.Vector3(
  (escapePos.x + palletPivot.x) / 2,
  0,
  (escapePos.z + palletPivot.z) / 2
);
const escVec = new THREE.Vector3(
  palletPivot.x - escapePos.x,
  0,
  palletPivot.z - escapePos.z
);
const escLen = escVec.length();
const escShape = capsuleShape(escLen + 0.9, 1.0);
const escAngle = Math.atan2(-escVec.z, escVec.x);
makeBridge('bridge_escape', escShape, escMid.x, bridgeY, escMid.z, bridgeThick, escAngle);

// balance cock
const cockShape = new THREE.Shape();
cockShape.moveTo(-2.0, -0.65);
cockShape.lineTo(2.9, -0.55);
cockShape.absarc(2.9, 0, 0.55, -Math.PI / 2, Math.PI / 2, false);
cockShape.lineTo(-2.0, 0.65);
cockShape.absarc(-2.0, 0, 0.65, Math.PI / 2, Math.PI * 1.5, false);
cockShape.closePath();

const balanceCock = makeBridge(
  'balance_cock',
  cockShape,
  balanceCenter.x + 1.7,
  6.15,
  balanceCenter.z + 0.2,
  0.56,
  -0.35
);

// small pillar for the balance cock at its outer end
const cockPillar = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.5, 5.7, 24), steelBrushedMat);
cockPillar.position.set(balanceCenter.x + 4.45, 3.0, balanceCenter.z - 0.9);
cockPillar.castShadow = true;
cockPillar.receiveShadow = true;
registerPart(cockPillar, 'balance_cock_pillar');

// decorative engravings on bridge_train (canvas texture applied to a thin plaque mesh)
const engravingTex = makeCanvasTexture(
  1024,
  256,
  (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.font = 'bold 54px Georgia, serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(62,70,80,0.92)';
    ctx.shadowColor = 'rgba(255,255,255,0.28)';
    ctx.shadowBlur = 1;
    ctx.shadowOffsetY = 1;
    ctx.fillText('UNITAS 6497   17 JEWELS   SWISS MADE', w / 2, h / 2);
  },
  1,
  1
);
engravingTex.wrapS = THREE.ClampToEdgeWrapping;
engravingTex.wrapT = THREE.ClampToEdgeWrapping;

const plaque = new THREE.Mesh(
  new THREE.PlaneGeometry(5.2, 1.25),
  new THREE.MeshPhysicalMaterial({
    map: engravingTex,
    transparent: true,
    metalness: 0.6,
    roughness: 0.3,
    depthWrite: false,
    envMapIntensity: 1.2,
  })
);
plaque.rotation.x = -Math.PI / 2;
plaque.position.set(0.15, bridgeY + bridgeThick / 2 + 0.085, -2.15);
scene.add(plaque);

/* ------------------------------------------------------------------ */
/* Winding: crown, stem, setting lever, ratchet wheel, click           */
/* ------------------------------------------------------------------ */

const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 4.4, 24), steelMat);
stem.rotation.z = Math.PI / 2;
stem.position.set(14.7, 1.95, 0);
stem.castShadow = true;
registerPart(stem, 'stem');

// winding pinion on the stem
const windingPinionGeo = makeGearGeometry(12, 0.62, 0.7, {
  addendum: 0.08,
  dedendum: 0.08,
  centerHole: 0.14,
});
const windingPinion = new THREE.Mesh(windingPinionGeo, steelMat);
windingPinion.rotation.z = Math.PI / 2;
windingPinion.position.set(12.55, 1.95, 0);
windingPinion.castShadow = true;
registerPart(windingPinion, 'winding_pinion');

// crown
const crownGeo = new THREE.CylinderGeometry(2.25, 2.25, 1.9, 40);
const crown = new THREE.Mesh(crownGeo, steelMat);
crown.rotation.z = Math.PI / 2;
crown.position.set(17.9, 1.95, 0);
crown.castShadow = true;
crown.receiveShadow = true;
registerPart(crown, 'crown');

// crown knurling ridges (kept as part of the crown assembly, but separately named)
for (let i = 0; i < 28; i++) {
  const a = (i / 28) * Math.PI * 2;
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(1.65, 0.15, 0.28), steelMat);
  ridge.position.set(
    17.9,
    1.95 + Math.sin(a) * 2.24,
    Math.cos(a) * 2.24
  );
  ridge.rotation.x = a;
  ridge.castShadow = true;
  registerPart(ridge, `crown_ridge_${i + 1}`);
}

// ratchet wheel above barrel bridge
const ratchetGeo = makeGearGeometry(34, 1.75, 0.40, {
  addendum: 0.13,
  dedendum: 0.12,
  spokeCount: 0,
  centerHole: 0.26,
  sawtooth: true,
});
const ratchetWheel = new THREE.Mesh(ratchetGeo, steelMat);
ratchetWheel.position.set(barrelPos.x, 5.72, barrelPos.z);
ratchetWheel.castShadow = true;
ratchetWheel.receiveShadow = true;
registerPart(ratchetWheel, 'ratchet_wheel');

// click
const clickPts: [number, number][] = [
  [-1.05, -0.25],
  [-0.65, -0.42],
  [0.55, -0.26],
  [1.55, 0.08],
  [1.68, 0.30],
  [1.32, 0.42],
  [0.35, 0.22],
  [-0.66, 0.33],
  [-1.05, 0.25],
];
const clickGeo = extrudeShapeXZ(shapeFromXZ(clickPts), 0.28, 0.03);
const click = new THREE.Mesh(clickGeo, steelMat);
click.position.set(barrelPos.x - 1.55, 5.72, barrelPos.z + 1.45);
click.rotation.y = 0.28;
click.castShadow = true;
registerPart(click, 'click');

// click spring
const clickSpring = new THREE.Mesh(
  new THREE.TorusGeometry(0.62, 0.07, 8, 28, Math.PI * 1.25),
  bluedSteelMat
);
clickSpring.rotation.x = Math.PI / 2;
clickSpring.rotation.z = 0.2;
clickSpring.position.set(barrelPos.x - 1.65, 5.56, barrelPos.z + 1.1);
clickSpring.castShadow = true;
registerPart(clickSpring, 'click_spring');

// setting lever
const settingLeverPts: [number, number][] = [
  [-1.6, -0.28],
  [0.45, -0.36],
  [1.75, -0.16],
  [2.0, 0.04],
  [1.55, 0.23],
  [0.1, 0.28],
  [-1.55, 0.29],
  [-1.85, 0.03],
];
const settingLeverGeo = extrudeShapeXZ(shapeFromXZ(settingLeverPts), 0.25, 0.03);
const settingLever = new THREE.Mesh(settingLeverGeo, steelMat);
settingLever.position.set(10.8, 2.0, 1.55);
settingLever.rotation.y = -0.38;
settingLever.castShadow = true;
registerPart(settingLever, 'setting_lever');

/* ------------------------------------------------------------------ */
/* Hands                                                               */
/* ------------------------------------------------------------------ */

function makeHandGeometry(length: number, baseWidth: number, thickness: number): THREE.ExtrudeGeometry {
  const pts: [number, number][] = [
    [-1.0, -baseWidth / 2],
    [length - 1.0, -baseWidth * 0.22],
    [length, 0],
    [length - 1.0, baseWidth * 0.22],
    [-1.0, baseWidth / 2],
    [-1.25, baseWidth * 0.28],
    [-1.35, 0],
    [-1.25, -baseWidth * 0.28],
  ];
  return extrudeShapeXZ(shapeFromXZ(pts), thickness, 0.018);
}

const minuteHandGeo = makeHandGeometry(6.8, 0.62, 0.14);
const minuteHand = new THREE.Mesh(minuteHandGeo, steelMat);
minuteHand.position.set(0, 5.62, 0);
minuteHand.castShadow = true;
registerPart(minuteHand, 'minute_hand', (st) => {
  minuteHand.rotation.y = st.minute;
});

const hourHandGeo = makeHandGeometry(4.55, 0.82, 0.14);
const hourHand = new THREE.Mesh(hourHandGeo, steelMat);
hourHand.position.set(0, 5.86, 0);
hourHand.castShadow = true;
registerPart(hourHand, 'hour_hand', (st) => {
  hourHand.rotation.y = st.hour;
});

const secondsHandGeo = makeHandGeometry(3.35, 0.34, 0.11);
const secondsHand = new THREE.Mesh(secondsHandGeo, bluedSteelMat);
secondsHand.position.set(fourthPos.x, 5.96, fourthPos.z);
secondsHand.castShadow = true;
registerPart(secondsHand, 'second_hand', (st) => {
  secondsHand.rotation.y = st.second;
});

// hand hubs
const minuteHub = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.24, 32), steelMat);
minuteHub.position.set(0, 5.62, 0);
minuteHub.castShadow = true;
registerPart(minuteHub, 'minute_hand_hub', (st) => {
  minuteHub.rotation.y = st.minute;
});

const hourHub = new THREE.Mesh(new THREE.CylinderGeometry(0.84, 0.84, 0.22, 32), steelMat);
hourHub.position.set(0, 5.86, 0);
hourHub.castShadow = true;
registerPart(hourHub, 'hour_hand_hub', (st) => {
  hourHub.rotation.y = st.hour;
});

const secondsHub = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.22, 28), bluedSteelMat);
secondsHub.position.set(fourthPos.x, 5.96, fourthPos.z);
secondsHub.castShadow = true;
registerPart(secondsHub, 'second_hand_hub', (st) => {
  secondsHub.rotation.y = st.second;
});

/* ------------------------------------------------------------------ */
/* Jewels: jewel_1 ... jewel_17                                        */
/* ------------------------------------------------------------------ */

const jewelY = bridgeY + bridgeThick / 2 + 0.11;
const jewelPositions: [number, number][] = [
  [barrelPos.x, barrelPos.z],         // 1 barrel
  [centerPos.x, centerPos.z],         // 2 center
  [thirdPos.x, thirdPos.z],           // 3 third
  [fourthPos.x, fourthPos.z],         // 4 fourth
  [escapePos.x, escapePos.z],         // 5 escape
  [palletPivot.x, palletPivot.z],     // 6 pallet pivot
  [balanceCenter.x, balanceCenter.z], // 7 balance cock
  [minuteWheelPos.x, minuteWheelPos.z], // 8 minute wheel
  [0, 0],                             // 9 hour wheel / cannon
  [10.7, 1.55],                       // 10 setting lever pivot
  [barrelPos.x - 1.55, barrelPos.z + 1.45], // 11 click pivot
  [0, 0],                             // 12 cap on center
  [thirdPos.x, thirdPos.z],           // 13 cap on third
  [0, 0],                             // 14 filled below (pallet jewel handled separately)
  [0, 0],                             // 15 filled below
  [minuteWheelPos.x, minuteWheelPos.z], // 16 minute pinion jewel
  [12.55, 0],                         // 17 winding pinion pivot
];

// Jewel 1-13, 16, 17
for (let i = 1; i <= 17; i++) {
  if (i === 14 || i === 15) continue;
  const p = jewelPositions[i - 1];
  let x = p[0];
  let z = p[1];
  let y = jewelY;
  let scale = 1.0;

  if (i === 7) {
    y = 6.15 + 0.56 / 2 + 0.11;
    scale = 1.12;
  } else if (i === 8 || i === 16) {
    y = 5.95;
    scale = 0.82;
  } else if (i === 9 || i === 12) {
    y = 5.95;
    scale = 0.86;
  } else if (i === 10 || i === 11) {
    y = 5.95;
    scale = 0.82;
  } else if (i === 13) {
    y = bridgeY + bridgeThick / 2 + 0.11;
    scale = 0.9;
  } else if (i === 17) {
    y = 2.95;
    scale = 0.8;
  } else if (i === 1) {
    y = 5.72 + 0.36;
    scale = 1.05;
  }

  makeJewel(`jewel_${i}`, x, y, z, scale, true);
}

// make sure jewel_14 / jewel_15 exist with those exact names
// (the pallet jewels above were registered as jewel_14 and jewel_15 already)

// extra cap jewels / decoration around the center stack
const cap1 = makeJewel('jewel_extra_center', 0, 6.02, 0, 0.62, true);
cap1.visible = true;
void cap1;

/* ------------------------------------------------------------------ */
/* Bridge screws                                                       */
/* ------------------------------------------------------------------ */

const screwPositions: [number, number, number, number][] = [
  // x, y, z, scale
  [-1.65, bridgeY + bridgeThick / 2 + 0.11, 0.0, 0.95],
  [0.0, bridgeY + bridgeThick / 2 + 0.11, -4.5, 0.95],
  [-4.25, bridgeY + bridgeThick / 2 + 0.11, -4.5, 0.95],
  [-4.25, bridgeY + bridgeThick / 2 + 0.11, -6.2, 0.82],
  [-4.2, bridgeY + bridgeThick / 2 + 0.11, -2.2, 0.86],
  [-8.65, bridgeY + bridgeThick / 2 + 0.11, -4.5, 0.9],
  [-7.6, bridgeY + bridgeThick / 2 + 0.11, -6.9, 0.82],
  [-6.65, 6.15 + 0.56 / 2 + 0.11, -6.0, 0.86],
  [-4.2, 5.96, 1.35, 0.9],
  [2.15, 5.35, 0.55, 0.78],
  [-10.2, 5.35, -1.25, 0.8],
  [2.75, 5.35, -5.55, 0.8],
];
screwPositions.forEach((p, idx) => {
  const g = new THREE.CylinderGeometry(0.46 * p[3], 0.44 * p[3], 0.20, 24);
  const mesh = new THREE.Mesh(g, [screwSideMat, screwTopMat, screwSideMat]);
  mesh.position.set(p[0], p[1], p[2]);
  mesh.rotation.y = idx * 0.73;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  registerPart(mesh, `screw_${idx + 1}`);
});

// barrel bridge screw / ratchet screw
makeScrew('screw_13', barrelPos.x, 5.96, barrelPos.z, 0.82, 0.2);

/* ------------------------------------------------------------------ */
/* Balance cock jewel (jewel_7) is already placed above                */
/* ------------------------------------------------------------------ */

/* ------------------------------------------------------------------ */
/* Simulation clock                                                    */
/* ------------------------------------------------------------------ */

const watch: WatchApi = {
  parts,
  paused: false,
  reset(): void {
    t = 0;
    updateScene();
  },
  step(dt: number): void {
    if (!Number.isFinite(dt)) return;
    t += dt;
  },
  state(): WatchState {
    return computeState(t);
  },
  explode(f: number): void {
    explodeF = THREE.MathUtils.clamp(f, 0, 1);
    const k = 1 + explodeF * 0.42;
    camera.position.copy(baseCamPos).multiplyScalar(k);
    controls.target.copy(baseCamTarget);
    controls.update();
    updateScene();
  },
};

let t = 0;
let explodeF = 0;

function computeState(time: number): WatchState {
  const k = Math.floor(5 * time);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * time);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = -k * (2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = -fourth * (wheelData.fourth.pinion / wheelData.third.teeth);
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = -center * (wheelData.center.pinion / wheelData.barrel.teeth);
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t: time, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

function updateScene(): void {
  const st = computeState(t);

  for (const rec of partRecords) {
    if (rec.update) {
      rec.update(st);
    } else {
      rec.mesh.position.copy(rec.basePos);
    }
    if (explodeF > 0) {
      rec.mesh.position.addScaledVector(rec.explodeDir, rec.explodeDist * explodeF);
    }
  }
}

/* ------------------------------------------------------------------ */
/* Labels (DOM overlay)                                                */
/* ------------------------------------------------------------------ */

const labelLayer = document.createElement('div');
labelLayer.style.position = 'fixed';
labelLayer.style.inset = '0';
labelLayer.style.pointerEvents = 'none';
labelLayer.style.zIndex = '10';
labelLayer.style.fontFamily = 'Helvetica, Arial, sans-serif';
document.body.appendChild(labelLayer);

interface LabelItem {
  el: HTMLDivElement;
  target: THREE.Object3D;
  offset: THREE.Vector3;
}

const labelItems: LabelItem[] = [];

function addLabel(target: THREE.Object3D, text: string, ox = 0, oy = 0, oz = 0): void {
  const el = document.createElement('div');
  el.textContent = text;
  el.style.position = 'absolute';
  el.style.transform = 'translate(-50%, -50%)';
  el.style.padding = '2px 6px';
  el.style.borderRadius = '3px';
  el.style.background = 'rgba(5,8,12,0.62)';
  el.style.border = '1px solid rgba(180,200,225,0.22)';
  el.style.color = 'rgba(225,235,250,0.88)';
  el.style.fontSize = '10px';
  el.style.letterSpacing = '0.04em';
  el.style.whiteSpace = 'nowrap';
  el.style.textShadow = '0 1px 2px #000';
  el.style.backdropFilter = 'blur(2px)';
  labelLayer.appendChild(el);
  labelItems.push({ el, target, offset: new THREE.Vector3(ox, oy, oz) });
}

addLabel(barrelWheel, 'mainspring barrel', 0, 1.2, 0);
addLabel(centerTrain.wheel, 'center wheel 80t (1 rev / h)', 0, 1.0, 0);
addLabel(thirdTrain.wheel, 'third wheel 75t', 0, 1.0, 0);
addLabel(fourthTrain.wheel, 'fourth wheel 80t (1 rev / min)', 0, 1.0, 0);
addLabel(escapeTrain.wheel, 'escape wheel 15t', 0, 1.0, 0);
addLabel(palletFork, 'pallet fork', 0, 1.0, 0);
addLabel(balanceWheel, 'balance wheel', 0, 0.9, 0);
addLabel(hairspring, 'hairspring', 0, 0.9, 0);
addLabel(ratchetWheel, 'ratchet wheel', 0, 1.0, 0);
addLabel(click, 'click', 0, 0.8, 0);
addLabel(stem, 'stem', 0, 0.8, 0);
addLabel(crown, 'crown', 0, 0.8, 0);
addLabel(mainPlate, 'main plate (perlage)', 0, 0.6, 0);
addLabel(balanceCock, 'balance cock', 0, 0.8, 0);
addLabel(minuteHand, 'minute hand', 0, 0.8, 0);
addLabel(hourHand, 'hour hand', 0, 0.8, 0);
addLabel(secondsHand, 'seconds hand', 0, 0.8, 0);
addLabel(hourWheel, 'motion works 12:1', 0, 0.8, 0);

const tmpProject = new THREE.Vector3();

function updateLabels(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  for (const item of labelItems) {
    tmpProject.copy(item.target.position).add(item.offset);
    tmpProject.project(camera);
    if (tmpProject.z < -1 || tmpProject.z > 1) {
      item.el.style.display = 'none';
      continue;
    }
    const x = (tmpProject.x * 0.5 + 0.5) * w;
    const y = (-tmpProject.y * 0.5 + 0.5) * h;
    if (x < -60 || x > w + 60 || y < -40 || y > h + 40) {
      item.el.style.display = 'none';
    } else {
      item.el.style.display = 'block';
      item.el.style.left = `${x}px`;
      item.el.style.top = `${y}px`;
    }
  }
}

/* ------------------------------------------------------------------ */
/* Post-processing: shallow depth of field                             */
/* ------------------------------------------------------------------ */

const composer = new EffectComposer(renderer);
composer.setSize(window.innerWidth, window.innerHeight);
composer.setPixelRatio(renderer.getPixelRatio());

const renderPass = new RenderPass(scene, camera);
composer.addPass(renderPass);

const bokehPass = new BokehPass(scene, camera, {
  focus: 48.0,
  aperture: 0.00018,
  maxblur: 0.012,
});
composer.addPass(bokehPass);

/* ------------------------------------------------------------------ */
/* UI controls (button + key E)                                        */
/* ------------------------------------------------------------------ */

let explodeTarget = 0;
let explodeAnimating = false;
let explodeAnimFrom = 0;
let explodeAnimStart = 0;

function setExplodeImmediate(f: number): void {
  explodeTarget = f;
  explodeAnimating = false;
  watch.explode(f);
}

function animateExplodeTo(f: number): void {
  explodeAnimFrom = explodeF;
  explodeTarget = f;
  explodeAnimStart = performance.now();
  explodeAnimating = true;
}

const ui = document.createElement('div');
ui.style.position = 'fixed';
ui.style.left = '14px';
ui.style.bottom = '14px';
ui.style.zIndex = '20';
ui.style.display = 'flex';
ui.style.gap = '8px';
document.body.appendChild(ui);

const styleButton = (b: HTMLButtonElement, text: string): void => {
  b.textContent = text;
  b.style.background = 'rgba(12,16,22,0.78)';
  b.style.color = '#dfe8f4';
  b.style.border = '1px solid rgba(170,195,225,0.35)';
  b.style.borderRadius = '4px';
  b.style.padding = '7px 11px';
  b.style.font = '11px Helvetica, Arial, sans-serif';
  b.style.letterSpacing = '0.06em';
  b.style.cursor = 'pointer';
  b.style.backdropFilter = 'blur(3px)';
};

const explodeBtn = document.createElement('button');
styleButton(explodeBtn, 'EXPLODE [E]');
explodeBtn.addEventListener('click', () => {
  animateExplodeTo(explodeTarget > 0.5 ? 0 : 1);
});
ui.appendChild(explodeBtn);

const pauseBtn = document.createElement('button');
styleButton(pauseBtn, 'PAUSE [P]');
pauseBtn.addEventListener('click', () => {
  watch.paused = !watch.paused;
  pauseBtn.textContent = watch.paused ? 'RUN [P]' : 'PAUSE [P]';
});
ui.appendChild(pauseBtn);

window.addEventListener('keydown', (ev: KeyboardEvent) => {
  if (ev.key === 'e' || ev.key === 'E') {
    animateExplodeTo(explodeTarget > 0.5 ? 0 : 1);
  } else if (ev.key === 'p' || ev.key === 'P') {
    watch.paused = !watch.paused;
    pauseBtn.textContent = watch.paused ? 'RUN [P]' : 'PAUSE [P]';
  } else if (ev.key === 'r' || ev.key === 'R') {
    watch.reset();
    setExplodeImmediate(0);
  }
});

/* ------------------------------------------------------------------ */
/* Resize                                                              */
/* ------------------------------------------------------------------ */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(w, h);
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.setSize(w, h);
  bokehPass.uniforms['aspect']?.value !== undefined; // keep TS aware of uniforms
}
window.addEventListener('resize', onResize);

/* ------------------------------------------------------------------ */
/* Initial state / animation loop                                      */
/* ------------------------------------------------------------------ */

setExplodeImmediate(0);
watch.reset();

let firstFrameRendered = false;
let lastNow = performance.now();

renderer.setAnimationLoop(() => {
  const now = performance.now();
  const delta = Math.min((now - lastNow) / 1000, 1 / 30);
  lastNow = now;

  if (explodeAnimating) {
    const dur = 650;
    const u = THREE.MathUtils.clamp((now - explodeAnimStart) / dur, 0, 1);
    const ease = u * u * (3 - 2 * u);
    const f = explodeAnimFrom + (explodeTarget - explodeAnimFrom) * ease;
    watch.explode(f);
    if (u >= 1) explodeAnimating = false;
  }

  if (!watch.paused) {
    watch.step(delta);
  }

  updateScene();

  // keep DOF focused on the movement; slight breathing in focus during exploded view
  const focusDist = camera.position.distanceTo(controls.target);
  if (bokehPass.uniforms['focus']) {
    bokehPass.uniforms['focus'].value = focusDist;
  }

  controls.update();
  updateLabels();
  composer.render();

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
  }
});

/* ------------------------------------------------------------------ */
/* Expose globals for testing                                          */
/* ------------------------------------------------------------------ */

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__watch = watch;
```