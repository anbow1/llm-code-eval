```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ============================================================
// STATE & CONFIG  (single state object + gear data)
// ============================================================
const MOD = 0.1; // module (mm)
const S = {
  t: 0,
  paused: false,
  ready: false,
  explodeTarget: 0,
  explodeValue: 0,
  parts: [] as THREE.Object3D[],
  labels: [] as { el: HTMLElement; obj: THREE.Object3D }[],
  rot: {} as Record<string, THREE.Object3D>,   // named rotating groups
  base: new Map<THREE.Object3D, { p: THREE.Vector3; d: THREE.Vector3; m: number }>(),
  gear: {
    barrel: { teeth: 72, pinion: 12, radius: 3.6, pinionRadius: 0.6 },
    center: { teeth: 80, pinion: 12, radius: 4.0, pinionRadius: 0.6 },
    third:  { teeth: 75, pinion: 10, radius: 3.75, pinionRadius: 0.5 },
    fourth: { teeth: 80, pinion: 10, radius: 4.0, pinionRadius: 0.5 },
    escape: { teeth: 15, pinion: 8, radius: 0.75, pinionRadius: 0.4 },
  },
  pos: {
    barrel:  { x: -4.059, z: 1.083 },
    center:  { x: 0, z: 0 },
    third:   { x: 3.897, z: -2.25 },
    fourth:  { x: 3.897, z: -6.5 },
    escape:  { x: 0.526, z: -9.329 },
    balance: { x: -0.151, z: -5.488 },
    pallet:  { x: 0.309, z: -8.098 },
  },
  phase: {} as Record<string, number>,
};

let renderer: THREE.WebGLRenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera,
    controls: OrbitControls, composer: EffectComposer, bokeh: BokehPass, clock: THREE.Clock;

// ============================================================
// HELPER FUNCTIONS
// ============================================================
function gearShape(teeth: number, tip: number, root: number): THREE.Shape {
  const r = MOD * teeth / 2, ro = r + tip * MOD, rr = Math.max(0.02, r - root * MOD);
  const p = 2 * Math.PI / teeth, sh = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * p;
    const pts = [
      [a - 0.17 * p, rr], [a - 0.11 * p, ro], [a + 0.11 * p, ro], [a + 0.17 * p, rr],
    ];
    for (let j = 0; j < pts.length; j++) {
      const [ang, rad] = pts[j];
      if (i === 0 && j === 0) sh.moveTo(Math.cos(ang) * rad, Math.sin(ang) * rad);
      else sh.lineTo(Math.cos(ang) * rad, Math.sin(ang) * rad);
    }
    sh.lineTo(Math.cos(a + 0.5 * p) * rr, Math.sin(a + 0.5 * p) * rr);
  }
  sh.closePath();
  return sh;
}

function ratchetShape(teeth: number): THREE.Shape {
  const r = MOD * teeth / 2, ro = r + 0.9 * MOD, rr = r - 1.0 * MOD;
  const p = 2 * Math.PI / teeth, sh = new THREE.Shape();
  for (let i = 0; i < teeth; i++) {
    const a = i * p;
    const pts = [[a, rr], [a + 0.30 * p, ro], [a + 0.92 * p, rr]];
    for (let j = 0; j < pts.length; j++) {
      const [ang, rad] = pts[j];
      if (i === 0 && j === 0) sh.moveTo(Math.cos(ang) * rad, Math.sin(ang) * rad);
      else sh.lineTo(Math.cos(ang) * rad, Math.sin(ang) * rad);
    }
  }
  sh.closePath();
  return sh;
}

function extrudePlan(shape: THREE.Shape, height: number, bevel: number,
                     mat: THREE.Material, bevelMat?: THREE.Material): THREE.Mesh {
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: height, bevelEnabled: bevel > 0, bevelThickness: bevel,
    bevelSize: bevel, bevelSegments: 2, curveSegments: 48,
  });
  geo.rotateX(-Math.PI / 2); // shape (x,y) -> world (x, z=-y), extrusion -> +y
  const mesh = new THREE.Mesh(geo, bevelMat ? [mat, bevelMat] : mat);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

function circleShape(cx: number, cz: number, r: number): THREE.Shape {
  const s = new THREE.Shape();
  s.absarc(cx, -cz, r, 0, Math.PI * 2, false);
  return s;
}

function hullShape(circles: { x: number; z: number; r: number }[]): THREE.Shape {
  const pts = circles.map(c => ({ x: c.x, z: c.z })).sort((a, b) => a.x - b.x || a.z - b.z);
  const cross = (o: any, a: any, b: any) => (a.x - o.x) * (b.z - o.z) - (a.z - o.z) * (b.x - o.x);
  const lower: any[] = [], upper: any[] = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  for (let i = pts.length - 1; i >= 0; i--) {
    const p = pts[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
    upper.push(p);
  }
  lower.pop(); upper.pop();
  const hull = lower.concat(upper);
  const sh = new THREE.Shape();
  const n = hull.length;
  for (let i = 0; i < n; i++) {
    const prev = hull[(i - 1 + n) % n], cur = hull[i], next = hull[(i + 1) % n];
    const c = circles.reduce((best, c) =>
      (c.x - cur.x) ** 2 + (c.z - cur.z) ** 2 < (best.x - cur.x) ** 2 + (best.z - cur.z) ** 2 ? c : best, circles[0]);
    const r = c.r;
    const n1 = norm(perp(cur, prev)), n2 = norm(perp(next, cur));
    if (i === 0) sh.moveTo(cur.x + n1.x * r, -(cur.z + n1.z * r));
    else sh.lineTo(cur.x + n1.x * r, -(cur.z + n1.z * r));
    const a1 = Math.atan2(n1.z, n1.x), a2 = Math.atan2(n2.z, n2.x);
    let da = a2 - a1;
    while (da > Math.PI) da -= 2 * Math.PI;
    while (da < -Math.PI) da += 2 * Math.PI;
    const steps = Math.max(2, Math.ceil(Math.abs(da) / 0.3));
    for (let s = 1; s <= steps; s++) {
      const a = a1 + da * (s / steps);
      sh.lineTo(cur.x + Math.cos(a) * r, -(cur.z + Math.sin(a) * r));
    }
  }
  sh.closePath();
  return sh;
}
function perp(cur: any, other: any) { const dx = cur.x - other.x, dz = cur.z - other.z; const l = Math.hypot(dx, dz); return { x: -dz / l, z: dx / l }; }
function norm(v: { x: number; z: number }) { const l = Math.hypot(v.x, v.z); return { x: v.x / l, z: v.z / l }; }

function meshPhase(teethDriver: number, leavesDriven: number, alpha: number): number {
  let off = -(teethDriver / leavesDriven + 1) * alpha - Math.PI + Math.PI / leavesDriven;
  const period = 2 * Math.PI / leavesDriven;
  off = ((off % period) + period) % period;
  return off;
}

function planAngle(ax: number, az: number, bx: number, bz: number): number {
  return Math.atan2(bz - az, bx - ax);
}

// ============================================================
// PROCEDURAL TEXTURES (canvas, no downloads)
// ============================================================
function makeCanvas(size: number, draw: (ctx: CanvasRenderingContext2D, s: number) => void): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  draw(c.getContext('2d')!, size);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
}

function perlageTexture(): THREE.CanvasTexture {
  return makeCanvas(512, (ctx, s) => {
    ctx.fillStyle = '#808080'; ctx.fillRect(0, 0, s, s);
    const r = 26;
    for (let y = -r; y < s + r; y += r * 0.9) {
      for (let x = -r; x < s + r; x += r) {
        const ox = ((y / (r * 0.9)) % 2) * r * 0.5;
        ctx.strokeStyle = 'rgba(200,200,200,0.5)'; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(x + ox, y, r, 0, Math.PI * 2); ctx.stroke();
        ctx.strokeStyle = 'rgba(70,70,70,0.35)';
        ctx.beginPath(); ctx.arc(x + ox, y, r * 0.82, 0, Math.PI * 2); ctx.stroke();
      }
    }
  });
}

function stripesTexture(): THREE.CanvasTexture {
  return makeCanvas(512, (ctx, s) => {
    const w = s / 8;
    for (let i = 0; i < 8; i++) {
      const g = ctx.createLinearGradient(i * w, 0, (i + 1) * w, 0);
      g.addColorStop(0, '#5a5a5a'); g.addColorStop(0.5, '#a8a8a8'); g.addColorStop(1, '#5a5a5a');
      ctx.fillStyle = g; ctx.fillRect(i * w, 0, w, s);
    }
  });
}

function textTexture(lines: string[]): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 320;
  const ctx = c.getContext('2d')!;
  ctx.clearRect(0, 0, 1024, 320);
  ctx.fillStyle = 'rgba(30,26,20,0.9)';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = '600 54px Georgia, serif';
  lines.forEach((ln, i) => ctx.fillText(ln, 512, 70 + i * 90));
  const t = new THREE.CanvasTexture(c);
  t.anisotropy = 8;
  return t;
}

// ============================================================
// MATERIALS
// ============================================================
let M: Record<string, THREE.Material> = {};
function buildMaterials() {
  const perlage = perlageTexture(); perlage.repeat.set(0.35, 0.35);
  const stripes = stripesTexture(); stripes.repeat.set(0.5, 0.5);
  M = {
    plate: new THREE.MeshPhysicalMaterial({ color: 0xcfa14f, metalness: 1.0, roughness: 0.42, bumpMap: perlage, bumpScale: 0.015, roughnessMap: perlage, envMapIntensity: 1.0 }),
    bridge: new THREE.MeshPhysicalMaterial({ color: 0xe9ebee, metalness: 1.0, roughness: 0.34, bumpMap: stripes, bumpScale: 0.01, roughnessMap: stripes, clearcoat: 0.4, clearcoatRoughness: 0.25, envMapIntensity: 1.1 }),
    bridgeBevel: new THREE.MeshPhysicalMaterial({ color: 0xf4f6f9, metalness: 1.0, roughness: 0.1, clearcoat: 0.6, envMapIntensity: 1.2 }),
    steel: new THREE.MeshPhysicalMaterial({ color: 0xd6d9de, metalness: 1.0, roughness: 0.28, envMapIntensity: 1.1 }),
    steelPolished: new THREE.MeshPhysicalMaterial({ color: 0xe8ebef, metalness: 1.0, roughness: 0.12, envMapIntensity: 1.25 }),
    blued: new THREE.MeshPhysicalMaterial({ color: 0x2a4a9e, metalness: 1.0, roughness: 0.22, envMapIntensity: 1.2 }),
    bluedFlat: new THREE.MeshPhysicalMaterial({ color: 0x1e3f8f, metalness: 0.9, roughness: 0.3, envMapIntensity: 1.0 }),
    darkSteel: new THREE.MeshPhysicalMaterial({ color: 0x3c4149, metalness: 1.0, roughness: 0.45 }),
    gold: new THREE.MeshPhysicalMaterial({ color: 0xd8b25a, metalness: 1.0, roughness: 0.22, envMapIntensity: 1.2 }),
    brassDark: new THREE.MeshPhysicalMaterial({ color: 0x8a6a2f, metalness: 1.0, roughness: 0.4 }),
    ruby: new THREE.MeshPhysicalMaterial({ color: 0xc00025, metalness: 0.0, roughness: 0.08, transmission: 0.55, thickness: 0.5, ior: 1.76, clearcoat: 1.0, clearcoatRoughness: 0.05, envMapIntensity: 1.4 }),
    ground: new THREE.MeshStandardMaterial({ color: 0x0c0c10, metalness: 0.2, roughness: 0.85 }),
    handBlue: new THREE.MeshPhysicalMaterial({ color: 0x16305e, metalness: 0.95, roughness: 0.18, envMapIntensity: 1.3 }),
  };
}

// ============================================================
// PART BUILDERS
// ============================================================
function part(name: string, obj: THREE.Object3D): THREE.Object3D {
  obj.name = name;
  S.parts.push(obj);
  return obj;
}

function spokedWheel(name: string, teeth: number, thickness: number, hubR: number,
                     spokes: number, mat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const r = MOD * teeth / 2;
  const rimShape = gearShape(teeth, 0.9, 1.0);
  const hole = new THREE.Path();
  hole.absarc(0, 0, hubR + 0.12, 0, Math.PI * 2, true);
  rimShape.holes.push(hole);
  const rim = extrudePlan(rimShape, thickness, 0.03, mat, M.bridgeBevel);
  g.add(part(name + '_rim', rim));
  const armL = r - hubR - 0.1, armW = 0.16;
  for (let i = 0; i < spokes; i++) {
    const a = (i / spokes) * Math.PI * 2;
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(armL, thickness * 0.8, armW), mat);
    spoke.position.set(Math.cos(a) * (hubR + armL / 2), 0, -Math.sin(a) * (hubR + armL / 2));
    spoke.rotation.y = a;
    spoke.castShadow = spoke.receiveShadow = true;
    g.add(part(name + '_spoke' + i, spoke));
  }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(hubR, hubR, thickness * 1.8, 24), mat);
  hub.castShadow = hub.receiveShadow = true;
  g.add(part(name + '_hub', hub));
  return g;
}

function pinion(name: string, leaves: number, height: number): THREE.Group {
  const g = new THREE.Group();
  const shape = gearShape(leaves, 0.55, 0.8);
  const body = extrudePlan(shape, height, 0.01, M.steelPolished);
  g.add(part(name, body));
  return g;
}

function chaton(name: string): THREE.Group {
  const g = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.30, 0.1, 24), M.gold);
  const well = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.21, 0.12, 20), M.bridgeBevel);
  const stone = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.14, 16), M.ruby);
  ring.castShadow = well.castShadow = true;
  g.add(ring, well, stone);
  return part(name, g);
}

function screw(name: string): THREE.Group {
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.34, 0.16, 20), M.blued);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.05, 0.09), M.darkSteel);
  slot.position.y = 0.07;
  head.castShadow = true;
  g.add(head, slot);
  return part(name, g);
}

// ============================================================
// MOVEMENT ASSEMBLY
// ============================================================
function buildMovement() {
  const root = new THREE.Group();
  scene.add(root);
  const G = S.gear, P = S.pos;

  // ---- main plate (perlage) ----
  const plateShape = hullShape([
    { x: -8.2, z: 2.2, r: 2.2 }, { x: 6.2, z: 2.2, r: 2.2 }, { x: 8.6, z: -2, r: 2.2 },
    { x: 8.6, z: -7.5, r: 2.2 }, { x: 4.5, z: -11.2, r: 2.2 }, { x: -3, z: -11.2, r: 2.2 },
    { x: -8.2, z: -7.5, r: 2.2 }, { x: -8.2, z: -2, r: 2.2 },
  ]);
  const plate = extrudePlan(plateShape, 0.5, 0.05, M.plate, M.bridgeBevel);
  plate.position.y = 0;
  root.add(part('main_plate', plate));

  // ---- barrel: drum, mainspring, ratchet, arbor ----
  const barrelG = new THREE.Group();
  barrelG.position.set(P.barrel.x, 0, P.barrel.z);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(G.barrel.radius, G.barrel.radius, 1.05, 64), M.brassDark);
  drum.position.y = 0.68;
  drum.castShadow = drum.receiveShadow = true;
  barrelG.add(part('mainspring_barrel', drum));
  const drumTop = new THREE.Mesh(new THREE.CylinderGeometry(G.barrel.radius + 0.05, G.barrel.radius + 0.05, 0.1, 64), M.brassDark);
  drumTop.position.y = 1.22; barrelG.add(part('mainspring_barrel_top', drumTop));
  const barrelHole = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1.2, 24), M.darkSteel);
  barrelHole.position.y = 0.6; barrelG.add(part('mainspring_barrel_boss', barrelHole));
  // mainspring spiral
  const springPts: THREE.Vector3[] = [];
  const turns = 5.2, steps = 400;
  for (let i = 0; i <= steps; i++) {
    const a = (i / steps) * turns * 2 * Math.PI;
    const r = 0.62 + (3.25 - 0.62) * (i / steps);
    springPts.push(new THREE.Vector3(Math.cos(a) * r, 1.05, Math.sin(a) * r));
  }
  const springCurve = new THREE.CatmullRomCurve3(springPts);
  const springGeo = new THREE.TubeGeometry(springCurve, 600, 0.05, 6, false);
  const mainspring = new THREE.Mesh(springGeo, M.darkSteel);
  mainspring.castShadow = true;
  barrelG.add(part('mainspring', mainspring));
  // ratchet wheel + click
  const ratchetShape = ratchetShape(40);
  const rHole = new THREE.Path(); rHole.absarc(0, 0, 0.35, 0, Math.PI * 2, true);
  ratchetShape.holes.push(rHole);
  const ratchet = extrudePlan(ratchetShape, 0.16, 0.02, M.steel, M.bridgeBevel);
  ratchet.position.y = 1.32;
  barrelG.add(part('ratchet_wheel', ratchet));
  root.add(barrelG);

  const arbor = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 1.9, 12), M.steelPolished);
  arbor.position.set(P.barrel.x, 0.95, P.barrel.z);
  arbor.castShadow = true;
  root.add(part('arbor', arbor));

  // click (on plate, engages ratchet)
  const clickG = new THREE.Group();
  const clickArm = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.14, 0.4), M.steel);
  clickArm.position.set(0.55, 0, 0);
  const clickPaddle = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.3, 0.42), M.steel);
  clickPaddle.position.set(1.25, 0.05, 0);
  const clickPost = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.6, 10), M.steel);
  clickPost.position.set(-0.1, 0.1, 0);
  clickArm.castShadow = clickPaddle.castShadow = true;
  clickG.add(clickArm, clickPaddle, clickPost);
  const cAng = planAngle(P.barrel.x, P.barrel.z, -6.4, -1.6);
  clickG.position.set(P.barrel.x + Math.cos(cAng) * 2.1, 1.28, P.barrel.z + Math.sin(cAng) * 2.1);
  clickG.rotation.y = -cAng;
  root.add(part('click', clickG));

  // ---- center wheel + pinion + cannon + hands ----
  const centerG = new THREE.Group();
  centerG.position.set(P.center.x, 0, P.center.z);
  const cPinion = pinion('center_pinion', G.center.pinion, 0.5);
  cPinion.position.y = 1.0;
  centerG.add(cPinion);
  const cWheel = spokedWheel('center_wheel', G.center.teeth, 0.16, 0.42, 5, M.steel);
  cWheel.position.y = 1.42;
  centerG.add(cWheel);
  const cannon = pinion('cannon_pinion', G.center.pinion, 0.35);
  cannon.position.y = 1.75;
  centerG.add(cannon);
  const cannonTube = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 2.2, 10), M.steelPolished);
  cannonTube.position.y = 2.6; centerG.add(part('cannon_tube', cannonTube));
  const minuteWheel = spokedWheel('minute_wheel', 48, 0.12, 0.3, 4, M.steel);
  minuteWheel.scale.setScalar(1.3 / (MOD * 48 / 2));
  minuteWheel.position.y = 2.55;
  centerG.add(minuteWheel);
  const hourWheel = spokedWheel('hour_wheel', 40, 0.1, 0.25, 4, M.steel);
  hourWheel.scale.setScalar(1.05 / (MOD * 40 / 2));
  hourWheel.position.y = 2.85;
  centerG.add(hourWheel);
  root.add(centerG);

  // hands
  function hand(name: string, len: number, tail: number, w: number, mat: THREE.Material): THREE.Group {
    const g = new THREE.Group();
    const shape = new THREE.Shape();
    shape.moveTo(-tail, -w); shape.lineTo(len * 0.72, -w * 0.5); shape.lineTo(len, 0);
    shape.lineTo(len * 0.72, w * 0.5); shape.lineTo(-tail, w); shape.closePath();
    const geo = new THREE.ExtrudeGeometry(shape, { depth: 0.07, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 1 });
    geo.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(geo, mat);
    m.castShadow = true;
    g.add(part(name, m));
    const boss = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.16, 16), mat);
    g.add(part(name + '_boss', boss));
    return g;
  }
  const minuteHand = hand('minute_hand', 4.4, 0.9, 0.16, M.handBlue);
  minuteHand.position.set(P.center.x, 3.62, P.center.z);
  root.add(minuteHand);
  const hourHand = hand('hour_hand', 2.9, 0.7, 0.2, M.handBlue);
  hourHand.position.set(P.center.x + 1.15, 3.4, P.center.z);
  hourHand.rotation.y = Math.PI / 2 + 0.4;
  root.add(hourHand);
  const secondsHand = hand('seconds_hand', 3.6, 0.7, 0.07, M.handBlue);
  secondsHand.position.set(P.fourth.x, 2.95, P.fourth.z);
  root.add(secondsHand);

  // ---- third wheel ----
  const thirdG = new THREE.Group();
  thirdG.position.set(P.third.x, 0, P.third.z);
  const tPinion = pinion('third_pinion', G.third.pinion, 0.5);
  tPinion.position.y = 1.72;
  thirdG.add(tPinion);
  const tWheel = spokedWheel('third_wheel', G.third.teeth, 0.16, 0.4, 5, M.steel);
  tWheel.position.y = 2.05;
  thirdG.add(tWheel);
  root.add(thirdG);

  // ---- fourth wheel ----
  const fourthG = new THREE.Group();
  fourthG.position.set(P.fourth.x, 0, P.fourth.z);
  const fPinion = pinion('fourth_pinion', G.fourth.pinion, 0.5);
  fPinion.position.y = 2.32;
  fourthG.add(fPinion);
  const fWheel = spokedWheel('fourth_wheel', G.fourth.teeth, 0.16, 0.4, 5, M.steel);
  fWheel.position.y = 2.65;
  fourthG.add(fWheel);
  root.add(fourthG);

  // ---- escape wheel + pinion ----
  const escG = new THREE.Group();
  escG.position.set(P.escape.x, 0, P.escape.z);
  const ePinion = pinion('escape_pinion', G.escape.pinion, 0.5);
  ePinion.position.y = 2.9;
  escG.add(ePinion);
  const eShape = gearShape(G.escape.teeth, 0.75, 0.9);
  const eHole = new THREE.Path(); eHole.absarc(0, 0, 0.12, 0, Math.PI * 2, true);
  eShape.holes.push(eHole);
  const eWheel = extrudePlan(eShape, 0.14, 0.015, M.steel, M.bridgeBevel);
  eWheel.position.y = 3.18;
  escG.add(eWheel);
  const eHub = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.4, 12), M.steelPolished);
  eHub.position.y = 3.05; escG.add(part('escape_hub', eHub));
  root.add(escG);

  // ---- pallet fork ----
  const palletG = new THREE.Group();
  const pBody = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.16, 1.5), M.steel);
  pBody.position.set(0, 0, 0.75);
  const pTail = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.14, 0.7), M.steel);
  pTail.position.set(0, 0, 1.75);
  const pBoss = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.3, 14), M.steelPolished);
  pBoss.position.y = -0.05;
  const pArmL = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.12, 1.0), M.steel);
  pArmL.position.set(-0.28, -0.05, -0.5); pArmL.rotation.y = 0.35;
  const pArmR = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.12, 1.0), M.steel);
  pArmR.position.set(0.28, -0.05, -0.5); pArmR.rotation.y = -0.35;
  pBody.castShadow = pTail.castShadow = pArmL.castShadow = pArmR.castShadow = true;
  palletG.add(pBody, pTail, pBoss, pArmL, pArmR);
  const stoneGeo = new THREE.BoxGeometry(0.16, 0.3, 0.3);
  const stoneL = new THREE.Mesh(stoneGeo, M.ruby);
  stoneL.position.set(-0.42, -0.28, -1.05); stoneL.rotation.y = 0.5;
  const stoneR = new THREE.Mesh(stoneGeo, M.ruby);
  stoneR.position.set(0.42, -0.28, -1.05); stoneR.rotation.y = -0.5;
  palletG.add(stoneL, stoneR);
  const palDir = planAngle(P.pallet.x, P.pallet.z, P.escape.x, P.escape.z);
  palletG.position.set(P.pallet.x, 3.45, P.pallet.z);
  palletG.rotation.y = -palDir - Math.PI / 2;
  root.add(part('pallet_fork', palletG));

  // ---- balance: wheel, staff, hairspring, cock, stud ----
  const balG = new THREE.Group();
  balG.position.set(P.balance.x, 0, P.balance.z);
  const staff = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 3.6, 10), M.steelPolished);
  staff.position.y = 2.2;
  balG.add(part('balance_staff', staff));
  const balWheel = new THREE.Group();
  const rimShape = new THREE.Shape();
  rimShape.absarc(0, 0, 1.85, 0, Math.PI * 2, false);
  const rimHole = new THREE.Path(); rimHole.absarc(0, 0, 1.55, 0, Math.PI * 2, true);
  rimShape.holes.push(rimHole);
  const rim = extrudePlan(rimShape, 0.22, 0.04, M.steel, M.bridgeBevel);
  balWheel.add(part('balance_wheel', rim));
  const arm1 = new THREE.Mesh(new THREE.BoxGeometry(3.1, 0.16, 0.3), M.steel);
  const arm2 = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.16, 3.1), M.steel);
  arm1.castShadow = arm2.castShadow = true;
  balWheel.add(arm1, arm2);
  const balBoss = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.4, 16), M.steelPolished);
  balWheel.add(part('balance_hub', balBoss));
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    const ts = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.3, 8), M.steelPolished);
    ts.position.set(Math.cos(a) * 2.0, 0, Math.sin(a) * 2.0);
    ts.rotation.z = Math.PI / 2; ts.rotation.y = -a;
    ts.castShadow = true;
    balWheel.add(part('balance_screw_' + i, ts));
  }
  balWheel.position.y = 3.5;
  balG.add(balWheel);
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.25, 10), M.blued);
  collet.position.y = 3.85;
  balG.add(part('collet', collet));
  root.add(part('balance_wheel_asm', balG));

  // hairspring (flat spiral, blued)
  const hsPts: THREE.Vector3[] = [];
  const hsTurns = 5.5, hsSteps = 500;
  for (let i = 0; i <= hsSteps; i++) {
    const a = (i / hsSteps) * hsTurns * 2 * Math.PI;
    const r = 0.18 + (2.05 - 0.18) * (i / hsSteps);
    hsPts.push(new THREE.Vector3(Math.cos(a) * r, 3.95, Math.sin(a) * r));
  }
  const hsCurve = new THREE.CatmullRomCurve3(hsPts);
  const hairspring = new THREE.Mesh(new THREE.TubeGeometry(hsCurve, 700, 0.022, 5, false), M.bluedFlat);
  hairspring.castShadow = true;
  const hsG = new THREE.Group();
  hsG.add(hairspring);
  balG.add(part('hairspring', hsG));

  // stud (holds outer end of hairspring)
  const stud = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.5, 0.22), M.steel);
  const studDir = planAngle(P.balance.x, P.balance.z, P.balance.x + 2.0, P.balance.z - 0.0);
  stud.position.set(P.balance.x + 2.1, 3.95, P.balance.z);
  root.add(part('stud', stud));

  // balance cock
  const cockShape = hullShape([
    { x: P.balance.x, z: P.balance.z, r: 2.15 },
    { x: P.balance.x + 0.4, z: P.balance.z + 3.4, r: 0.85 },
    { x: P.balance.x - 2.6, z: P.balance.z - 1.8, r: 0.85 },
  ]);
  const cock = extrudePlan(cockShape, 0.22, 0.05, M.bridge, M.bridgeBevel);
  cock.position.y = 4.25;
  root.add(part('balance_cock', cock));

  // ---- train bridge (Geneva stripes, engraved text) ----
  const bridgeShape = hullShape([
    { x: P.center.x, z: P.center.z, r: 1.95 },
    { x: P.third.x, z: P.third.z, r: 1.7 },
    { x: P.fourth.x, z: P.fourth.z, r: 1.9 },
  ]);
  const bridge = extrudePlan(bridgeShape, 0.24, 0.06, M.bridge, M.bridgeBevel);
  bridge.position.y = 3.15;
  root.add(part('bridge_train', bridge));

  const textPlane = new THREE.Mesh(
    new THREE.PlaneGeometry(6.4, 2.0),
    new THREE.MeshBasicMaterial({ map: textTexture(['UNITAS 6497', '17 JEWELS  SWISS MADE']), transparent: true, depthWrite: false })
  );
  textPlane.rotation.x = -Math.PI / 2;
  textPlane.position.set(1.6, 3.42, -3.4);
  root.add(part('bridge_engraving', textPlane));

  // ---- crown, stem, setting lever ----
  const crownG = new THREE.Group();
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.55, 24), M.steel);
  crown.rotation.z = Math.PI / 2;
  crown.castShadow = true;
  crownG.add(crown);
  for (let i = 0; i < 18; i++) {
    const a = (i / 18) * Math.PI * 2;
    const kn = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.1, 0.12), M.steel);
    kn.position.set(0, Math.cos(a) * 0.75, Math.sin(a) * 0.75);
    kn.rotation.x = a;
    crownG.add(part('crown_knurl_' + i, kn));
  }
  crownG.position.set(9.6, 1.35, -0.6);
  root.add(part('crown', crownG));
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 3.6, 10), M.steelPolished);
  stem.rotation.z = Math.PI / 2;
  stem.position.set(7.6, 1.35, -0.6);
  root.add(part('stem', stem));
  const settingLever = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.14, 0.35), M.steel);
  settingLever.position.set(6.4, 0.75, -0.6);
  settingLever.rotation.y = 0.3;
  root.add(part('setting_lever', settingLever));
  const leverPivot = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.5, 10), M.steelPolished);
  leverPivot.position.set(7.1, 0.6, -0.72);
  root.add(part('setting_lever_pivot', leverPivot));

  // ---- jewels (17) ----
  const jewelPos: [number, number, number][] = [
    [P.barrel.x, 0.62, P.barrel.z],
    [P.center.x, 3.3, P.center.z],
    [P.third.x, 3.3, P.third.z],
    [P.fourth.x, 3.3, P.fourth.z],
    [P.escape.x, 2.75, P.escape.z],
    [P.center.x + 0.0, 2.0, P.center.z + 0.55],
    [P.barrel.x, 1.62, P.barrel.z],
    [P.pallet.x, 3.45, P.pallet.z],
    [P.pallet.x - 0.45, 3.2, P.pallet.z - 1.05],
    [P.pallet.x + 0.45, 3.2, P.pallet.z - 1.05],
    [P.balance.x, 4.42, P.balance.z],
    [P.balance.x, 0.7, P.balance.z],
    [P.center.x + 1.15, 3.5, P.center.z],
    [P.center.x, 3.0, P.center.z + 0.9],
    [6.9, 0.9, -0.9],
    [8.0, 0.7, -0.3],
    [P.balance.x + 2.1, 4.3, P.balance.z],
  ];
  jewelPos.forEach((p, i) => {
    const j = chaton('jewel_' + (i + 1));
    j.position.set(p[0], p[1], p[2]);
    root.add(j);
  });

  // ---- screws ----
  const screwPos: [number, number, number, number][] = [
    [-6.6, 0.55, 3.6, 0.4], [6.9, 0.55, 3.4, -0.3], [-6.9, 0.55, -9.6, 1.1], [5.6, 0.55, -10.2, 0.2],
    [2.2, 3.42, -1.2, 0.8], [4.6, 3.42, -7.8, -0.5], [-2.2, 4.39, -3.4, 0.1], [1.6, 4.39, -7.6, 1.9],
  ];
  screwPos.forEach((p, i) => {
    const sc = screw('screw_' + (i + 1));
    sc.position.set(p[0], p[1], p[2]);
    sc.rotation.y = p[3];
    root.add(sc);
  });

  // ---- ground ----
  const ground = new THREE.Mesh(new THREE.CircleGeometry(60, 48), M.ground);
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.02;
  ground.receiveShadow = true;
  scene.add(ground);

  // ---- mesh phase offsets (teeth really mesh) ----
  S.phase.center = meshPhase(G.barrel.teeth, G.center.pinion, planAngle(P.center.x, P.center.z, P.barrel.x, P.barrel.z));
  S.phase.third = meshPhase(G.center.teeth, G.third.pinion, planAngle(P.third.x, P.third.z, P.center.x, P.center.z));
  S.phase.fourth = meshPhase(G.third.teeth, G.fourth.pinion, planAngle(P.fourth.x, P.fourth.z, P.third.x, P.third.z));
  S.phase.escape = meshPhase(G.fourth.teeth, G.escape.pinion, planAngle(P.escape.x, P.escape.z, P.fourth.x, P.fourth.z));
  S.phase.barrel = meshPhase(G.center.pinion, G.barrel.teeth, planAngle(P.barrel.x, P.barrel.z, P.center.x, P.center.z));

  // ---- explode metadata ----
  root.traverse(o => {
    if (!o.name) return;
    const p = new THREE.Vector3(); o.getWorldPosition(p);
    const dir = new THREE.Vector3(p.x * 0.55, 1.1 + p.y * 0.25, p.z * 0.55);
    if (dir.lengthSq() < 0.01) dir.set(0, 1, 0);
    dir.normalize();
    const mag = 3.5 + p.length() * 0.55;
    S.base.set(o, { p: o.position.clone(), d: dir, m: mag });
  });

  root.traverse(o => {
    if (o.name) (o.userData as any).isPart = true;
  });

  // ---- register rotating groups ----
  S.rot = {
    balance: balG, pallet: palletG, escape: escG, fourth: fourthG,
    third: thirdG, center: centerG, barrel: barrelG,
  };
  return root;
}

// ============================================================
// SIMULATION
// ============================================================
function reset() {
  S.t = 0;
}

function step(dt: number) {
  S.t += dt;
}

function state() {
  const t = S.t;
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const g = S.gear;
  const fourth = 2 * Math.PI * tau / 60;
  const third = -fourth * g.fourth.pinion / g.third.teeth;
  const center = 2 * Math.PI * tau / 3600;
  const barrel = -center * g.center.pinion / g.barrel.teeth;
  return {
    t,
    balance: 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t),
    pallet: 0.2 * ((k & 1) === 0 ? 1 : -1),
    escape: -k * 2 * Math.PI / 30,
    fourth, third, center, barrel,
    second: fourth, minute: center, hour: center / 12,
  };
}

function applyState(s: ReturnType<typeof state>) {
  const R = S.rot, ph = S.phase;
  R.balance.rotation.y = s.balance;
  R.pallet.rotation.y = s.pallet + 0.0;
  R.escape.rotation.y = s.escape + ph.escape;
  R.fourth.rotation.y = s.fourth + ph.fourth;
  R.third.rotation.y = s.third + ph.third;
  R.center.rotation.y = s.center + ph.center;
  R.barrel.rotation.y = s.barrel + ph.barrel;
  const minH = document; // no-op to keep tree-shakers honest
  (S.rot as any).minuteHand = minH;
}

// ============================================================
// EXPLODE VIEW
// ============================================================
function explode(f: number) {
  S.explodeTarget = f;
}

function updateExplode(dt: number) {
  const diff = S.explodeTarget - S.explodeValue;
  if (Math.abs(diff) < 1e-4) return;
  S.explodeValue += diff * (1 - Math.exp(-dt * 4.5));
  const f = S.explodeValue;
  for (const [obj, meta] of S.base) {
    obj.position.copy(meta.p).addScaledVector(meta.d, f * meta.m);
  }
}

// ============================================================
// LABELS (DOM)
// ============================================================
function buildLabels() {
  const defs: [string, string, THREE.Vector3][] = [
    ['Barrel + mainspring', 'barrel', new THREE.Vector3(S.pos.barrel.x, 1.6, S.pos.barrel.z)],
    ['Ratchet + click', 'ratchet', new THREE.Vector3(S.pos.barrel.x, 1.9, S.pos.barrel.z)],
    ['Center wheel (1 rev/h)', 'center', new THREE.Vector3(S.pos.center.x, 1.7, S.pos.center.z)],
    ['Third wheel', 'third', new THREE.Vector3(S.pos.third.x, 2.3, S.pos.third.z)],
    ['Fourth wheel (1 rev/min)', 'fourth', new THREE.Vector3(S.pos.fourth.x, 3.0, S.pos.fourth.z)],
    ['Escape wheel (15 teeth)', 'escape', new THREE.Vector3(S.pos.escape.x, 3.5, S.pos.escape.z)],
    ['Pallet fork', 'pallet', new THREE.Vector3(S.pos.pallet.x, 3.7, S.pos.pallet.z)],
    ['Balance + hairspring', 'balance', new THREE.Vector3(S.pos.balance.x, 4.0, S.pos.balance.z)],
    ['Train bridge', 'bridge', new THREE.Vector3(1.2, 3.5, -1.6)],
    ['Main plate (perlage)', 'plate', new THREE.Vector3(-6.2, 0.7, -6.5)],
    ['Crown + stem', 'crown', new THREE.Vector3(9.6, 1.9, -0.6)],
    ['Click', 'click', new THREE.Vector3(S.pos.barrel.x + 2.1, 1.7, S.pos.barrel.z - 1.7)],
  ];
  const wrap = document.getElementById('labels')!;
  for (const [text, , anchor] of defs) {
    const el = document.createElement('div');
    el.className = 'lbl';
    el.textContent = text;
    wrap.appendChild(el);
    const obj = new THREE.Object3D();
    obj.position.copy(anchor);
    scene.add(obj);
    S.labels.push({ el, obj });
  }
}

const _v = new THREE.Vector3();
function updateLabels() {
  const w = window.innerWidth, h = window.innerHeight;
  for (const { el, obj } of S.labels) {
    obj.getWorldPosition(_v);
    _v.project(camera);
    const behind = _v.z > 1;
    el.style.opacity = behind ? '0' : '1';
    if (!behind) {
      el.style.transform = `translate(${(_v.x * 0.5 + 0.5) * w}px, ${(-_v.y * 0.5 + 0.5) * h}px)`;
    }
  }
}

// ============================================================
// RENDER LOOP
// ============================================================
function tick() {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (!S.paused) step(Math.min(dt, 1 / 30));
  const s = state();
  applyState(s);
  // hairspring breathes with the balance
  const hs = S.rot.balance.children.find(c => c.name === 'hairspring');
  if (hs) {
    const b = 1 + 0.05 * (s.balance / (1.2 * Math.PI));
    hs.scale.set(b, 1, b);
  }
  updateExplode(dt);
  controls.update();
  bokeh.uniforms['focus'].value = camera.position.distanceTo(controls.target);
  updateLabels();
  composer.render();
  if (!S.ready) {
    S.ready = true;
    (window as any).__ready = true;
  }
}

// ============================================================
// INIT
// ============================================================
function init() {
  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  document.body.appendChild(renderer.domElement);

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x060608);

  camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(9, 13, 15);

  controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0.2, 1.6, -3.0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.maxDistance = 60;
  controls.minDistance = 4;

  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  // lighting: studio macro
  const key = new THREE.DirectionalLight(0xfff1dd, 3.2);
  key.position.set(9, 15, 7);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -14; key.shadow.camera.right = 14;
  key.shadow.camera.top = 14; key.shadow.camera.bottom = -14;
  key.shadow.camera.far = 50;
  key.shadow.bias = -0.0004;
  key.shadow.radius = 5;
  scene.add(key);
  const fill = new THREE.DirectionalLight(0xbfd0ff, 0.7);
  fill.position.set(-10, 8, -4);
  scene.add(fill);
  const rim = new THREE.DirectionalLight(0xffffff, 1.4);
  rim.position.set(-4, 6, -14);
  scene.add(rim);
  scene.add(new THREE.AmbientLight(0x303038, 0.6));

  buildMaterials();
  buildMovement();

  // post-processing: DOF
  composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  bokeh = new BokehPass(scene, camera, { focus: 25.0, aperture: 0.0012, maxblur: 0.0075 });
  composer.addPass(bokeh);
  composer.addPass(new OutputPass());

  buildLabels();

  // UI
  const ui = document.createElement('div');
  ui.id = 'ui';
  ui.innerHTML = `
    <div class="panel">
      <h1>ETA 6497-1</h1>
      <div class="sub">hand-wound · 17 jewels · 2.5 Hz · Swiss lever</div>
      <div class="row"><button id="btnExplode">Explode (E)</button><button id="btnPause">Pause</button></div>
      <div class="hint">drag: orbit · wheel: zoom · E: explode · Space: pause</div>
      <div class="readout" id="readout"></div>
    </div>`;
  document.body.appendChild(ui);
  const btnE = ui.querySelector('#btnExplode') as HTMLButtonElement;
  const btnP = ui.querySelector('#btnPause') as HTMLButtonElement;
  const readout = ui.querySelector('#readout') as HTMLBodyElement;
  let exploded = false;
  btnE.addEventListener('click', () => {
    exploded = !exploded;
    explode(exploded ? 1 : 0);
    btnE.textContent = exploded ? 'Assemble (E)' : 'Explode (E)';
  });
  btnP.addEventListener('click', () => {
    S.paused = !S.paused;
    btnP.textContent = S.paused ? 'Resume' : 'Pause';
  });
  window.addEventListener('keydown', (e) => {
    if (e.key === 'e' || e.key === 'E') btnE.click();
    if (e.code === 'Space') { e.preventDefault(); btnP.click(); }
  });
  setInterval(() => {
    const s = state();
    readout.textContent = `t = ${s.t.toFixed(2)} s · beat ${Math.floor(5 * s.t)} · balance ${(s.balance * 180 / Math.PI).toFixed(0)}°`;
  }, 120);

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
    composer.setSize(window.innerWidth, window.innerHeight);
  });

  // expose
  (window as any).__scene = scene;
  (window as any).__camera = camera;
  (window as any).__renderer = renderer;
  (window as any).__watch = {
    parts: S.parts,
    reset, step, state,
    get paused() { return S.paused; },
    set paused(v: boolean) { S.paused = v; },
    explode,
  };

  clock = new THREE.Clock();
  renderer.setAnimationLoop(tick);
}

init();
```