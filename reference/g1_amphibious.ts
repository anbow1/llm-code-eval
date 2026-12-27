// Reference for g1_amphibious: shows that every check can be passed. Simplified shapes, not a benchmark for looks.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const G = 9.81, RHO = 1000, DT = 1 / 120, VOLUME = 18;
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.style.margin = '0';
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xb9cddb);
scene.fog = new THREE.Fog(0xb9cddb, 60, 260);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.45;
const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 600);
const sun = new THREE.DirectionalLight(0xfff0d8, 3);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 90 });
sun.shadow.bias = -0.0005;
scene.add(sun, sun.target, new THREE.HemisphereLight(0xcfe2ff, 0x5b5a3c, 0.7));

let seed = 7;
const rnd = (): number => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

// ---------------------------------------------------------------- terrain and water
const smooth = (a: number, b: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t);
};
const groundHeight = (x: number, z: number): number =>
  -4 + 6 * smooth(12, 45, Math.abs(x)) + 0.02 * Math.sin(x * 0.31) * Math.sin(z * 0.27);
const WAVES: [number, number, number, number][] = [[0.8, 0.6, 0.035, 9], [-0.5, 0.87, 0.025, 6], [0.2, -0.98, 0.015, 4]];
const waterHeight = (x: number, z: number, t: number): number => {
  let h = 0;
  for (const [dx, dz, a, l] of WAVES) {
    const k = 2 * Math.PI / l; h += a * Math.sin(k * (dx * x + dz * z) - Math.sqrt(G * k) * t);
  }
  return h;
};

// ---------------------------------------------------------------- physics
interface Opts { x?: number; y?: number; z?: number; heading?: number; pitch?: number; roll?: number; mass?: number;
                 waves?: boolean; autopilot?: boolean }
const HL = 6.3, HW = 2.6, HB = 0.37, HH = VOLUME / (HL * HW), COM = 0.95, NX = 12, NZ = 6;
const s = { t: 0, x: 0, y: 0, z: 0, heading: 0, pitch: 0, roll: 0, vx: 0, vy: 0, vz: 0, mass: 13200, sub: 0,
            contact: 0, wheel: 0, wh: 0, wp: 0, wr: 0, throttle: 0, steer: 0, waves: true, auto: true, acc: 0 };
const c3 = new THREE.Vector3(), m4 = new THREE.Matrix4(), e4 = new THREE.Euler(0, 0, 0, 'YZX');
const orient = (): void => { m4.makeRotationFromEuler(e4.set(s.roll, s.heading, s.pitch, 'YZX')); };

function sub(dt: number): void {
  if (s.auto) {
    const deep = s.sub > 6, want = s.x > 57 ? 0 : s.x < -46 || s.x > 44 ? 5 : 2.5;
    const v = s.vx * Math.cos(s.heading) - s.vz * Math.sin(s.heading);
    s.throttle = s.x > 59 ? 0 : deep ? 1 : Math.max(-1, Math.min(1, (want - v) * 0.8));
    s.steer = Math.max(-1, Math.min(1, s.heading * 1.5 - s.z * 0.1));
  }
  orient();
  const m = s.mass, e = m4.elements;
  let fx = 0, fy = -m * G, fz = 0, tp = 0, tr = 0, vol = 0, load = 0, hits = 0;
  const ch = Math.cos(s.heading), sh = Math.sin(s.heading);   // forward (ch, 0, -sh), right (sh, 0, ch)
  const push = (rx: number, rz: number, f: number): void => {
    fy += f; tp += f * (rx * ch - rz * sh); tr -= f * (rx * sh + rz * ch);
  };
  const cell = VOLUME / (NX * NZ), area = cell / HH;
  for (let i = 0; i < NX; i++) for (let j = 0; j < NZ; j++) {
    const lx = ((i + 0.5) / NX - 0.5) * HL, lz = ((j + 0.5) / NZ - 0.5) * HW, ly = HB - COM;
    const rx = e[0] * lx + e[4] * ly + e[8] * lz, ry = e[1] * lx + e[5] * ly + e[9] * lz, rz = e[2] * lx + e[6] * ly + e[10] * lz;
    const wx = s.x + rx, wz = s.z + rz, wl = s.waves ? waterHeight(wx, wz, s.t) : 0;
    const d = Math.min(HH, Math.max(0, wl - (s.y + ry)));
    if (d > 0) {
      vol += d * area;
      const vp = s.vy + s.wp * (rx * ch - rz * sh) - s.wr * (rx * sh + rz * ch);
      push(rx, rz, RHO * G * d * area - 260 * vp * (d / HH));
    }
  }
  for (let i = 0; i < 8; i++) for (const side of [-1.25, 1.25]) {
    const lx = (i / 7 - 0.5) * 4.6, ly = -COM;
    const rx = e[0] * lx + e[4] * ly + e[8] * side, ry = e[1] * lx + e[5] * ly + e[9] * side, rz = e[2] * lx + e[6] * ly + e[10] * side;
    const wx = s.x + rx, wz = s.z + rz, gap = groundHeight(wx, wz) - (s.y + ry);
    if (gap > 0) {
      const gx = (groundHeight(wx + 0.2, wz) - groundHeight(wx - 0.2, wz)) / 0.4;
      const gz = (groundHeight(wx, wz + 0.2) - groundHeight(wx, wz - 0.2)) / 0.4;
      const vp = s.vy + s.wp * (rx * ch - rz * sh) - s.wr * (rx * sh + rz * ch) - gx * s.vx - gz * s.vz;
      const n = Math.max(0, 270000 * gap - 21000 * vp);
      push(rx, rz, n); fx -= n * gx; fz -= n * gz; load += n; hits++;
    }
  }
  const grip = Math.min(1, load / (m * G)), wet = vol / VOLUME;
  let vf = s.vx * ch - s.vz * sh, vs = s.vx * sh + s.vz * ch;
  // tracks: limited by grip and by engine power on land, a weak push in the water
  const landF = s.throttle * Math.min(80000, 220000 / Math.max(1, Math.abs(vf))) * grip;
  const waterF = s.throttle * 9800 * wet * (1 - grip);
  const f = landF + waterF - 21 * vf * Math.abs(vf) - wet * (2450 * vf * Math.abs(vf) + 150 * vf);
  fx += f * ch; fz -= f * sh;
  s.vx += fx / m * dt; s.vz += fz / m * dt; s.vy += fy / (m * (1 + 0.5 * wet)) * dt;
  vf = s.vx * ch - s.vz * sh; vs = s.vx * sh + s.vz * ch;
  const hold = Math.abs(s.throttle) < 0.02 ? 6 : 0.04 * G;   // brakes, or rolling resistance
  const roll = Math.min(Math.abs(vf), hold * grip * dt) * Math.sign(vf);
  const slide = vs * (1 - Math.exp(-(8 * grip + 1.2 * wet) * dt));
  s.vx -= roll * ch + slide * sh; s.vz += roll * sh - slide * ch;
  const ip = m * 3.6 * (1 + 0.5 * wet), ir = m * 0.8 * (1 + 0.5 * wet);
  s.wp += tp / ip * dt; s.wr += tr / ir * dt;
  const k = Math.exp(-0.5 * wet * dt); s.wp *= k; s.wr *= k;
  const drive = Math.min(1, Math.abs(s.throttle) + Math.abs(vf) / 3);
  const wantYaw = -s.steer * drive * (0.7 * grip + 0.25 * wet * (1 - grip));
  s.wh += (wantYaw - s.wh) * (1 - Math.exp(-(4 * grip + 0.8) * dt));
  s.heading += s.wh * dt; s.pitch += s.wp * dt; s.roll += s.wr * dt;
  s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt;
  s.wheel += (grip > 0.05 ? vf : s.throttle * 4) / 0.3 * dt;
  s.sub = vol; s.contact = hits; s.t += dt;
}
const origin = (): THREE.Vector3 => { orient(); return c3.set(0, -COM, 0).applyMatrix4(m4).add(new THREE.Vector3(s.x, s.y, s.z)); };

const vehicle = new THREE.Group();
const wake = new THREE.Group();
const game = {
  paused: false, vehicle, groundHeight,
  reset(o: Opts = {}): void {
    const x = o.x ?? -55, z = o.z ?? 0, g = groundHeight(x, z);
    Object.assign(s, { t: 0, heading: o.heading ?? 0, pitch: o.pitch ?? 0, roll: o.roll ?? 0, vx: 0, vy: 0, vz: 0, wh: 0, wp: 0, wr: 0,
      mass: o.mass ?? 13200, throttle: 0, steer: 0, waves: o.waves ?? true, auto: o.autopilot ?? true, acc: 0, wheel: 0, sub: 0, contact: 0 });
    const y = o.y ?? Math.max(g, -(HB + s.mass / RHO / (HL * HW)));
    orient(); c3.set(0, COM, 0).applyMatrix4(m4); s.x = x + c3.x; s.y = y + c3.y; s.z = z + c3.z;
    place();
  },
  control(c: { throttle?: number; steer?: number }): void { s.throttle = c.throttle ?? 0; s.steer = c.steer ?? 0; },
  step(dt: number): void {
    s.acc += dt;
    while (s.acc > DT - 1e-9) { sub(DT); s.acc -= DT; }
    place();
  },
  state() {
    const p = origin();
    return { t: s.t, x: p.x, y: p.y, z: p.z, heading: s.heading, pitch: s.pitch, roll: s.roll, vx: s.vx, vy: s.vy, vz: s.vz,
      mass: s.mass, submergedVolume: s.sub, afloat: s.contact === 0 && s.sub * RHO > 0.8 * s.mass, wheelAngle: s.wheel };
  },
};

// ---------------------------------------------------------------- vehicle
function noiseTexture(size: number, base: number, spread: number, repeat: number): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d')!;
  g.fillStyle = `rgb(${base},${base},${base})`; g.fillRect(0, 0, size, size);
  for (let i = 0; i < 2600; i++) {
    const v = Math.round(base + (rnd() - 0.5) * spread), r = 1 + rnd() * size / 18;
    g.fillStyle = `rgba(${v},${v},${v},0.16)`; g.beginPath(); g.arc(rnd() * size, rnd() * size, r, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat); return t;
}
const dirt = noiseTexture(512, 205, 150, 0.35);
const paint = new THREE.MeshStandardMaterial({ color: 0x5d6640, roughness: 0.75, metalness: 0.15, map: dirt, bumpMap: dirt, bumpScale: 0.4 });
const steel = new THREE.MeshStandardMaterial({ color: 0x6a655c, roughness: 0.55, metalness: 0.7, map: dirt });
const rubber = new THREE.MeshStandardMaterial({ color: 0x24231f, roughness: 0.95 });
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, name = '', parent: THREE.Object3D = vehicle): THREE.Mesh => {
  const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.name = name; o.castShadow = o.receiveShadow = true; parent.add(o); return o;
};
const prism = (pts: [number, number][], w: number): THREE.BufferGeometry => {
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), { depth: w - 0.06, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2 });
  g.translate(0, 0, -(w - 0.06) / 2); return g;
};
const hull = mesh(prism([[-3.28, 0.62], [-3.05, 0.42], [2.55, 0.42], [3.3, 0.98], [3.32, 1.05], [1.15, 1.42], [-3.2, 1.46]], 2.3), paint, 0, 0, 0, 'hull');
for (const side of [-1, 1]) mesh(prism([[-3.2, 1.0], [2.9, 1.0], [3.05, 1.08], [1.15, 1.4], [-3.2, 1.42]], 0.36), paint, 0, 0, side * 1.27, '', hull);
for (let i = 0; i < 9; i++) mesh(new THREE.BoxGeometry(0.035, 0.03, 1.9), paint, 1.4 + i * 0.2, 1.405 - i * 0.0345, 0).rotation.z = -0.17;
const vane = mesh(new THREE.BoxGeometry(0.75, 0.04, 2.0), paint, 2.75, 1.2, 0, 'trim_vane'); vane.geometry.translate(0.37, 0, 0);
const turret = new THREE.Group(); turret.name = 'turret'; turret.position.set(0.1, 1.45, 0); vehicle.add(turret);
mesh(new THREE.CylinderGeometry(0.55, 0.92, 0.42, 40), paint, 0, 0.21, 0, '', turret);
mesh(new THREE.CylinderGeometry(0.27, 0.29, 0.07, 24), paint, -0.12, 0.45, -0.2, '', turret);
mesh(new THREE.CylinderGeometry(0.075, 0.09, 1.7, 20), steel, 1.45, 0.25, 0, 'gun_barrel', turret).rotation.z = -Math.PI / 2;
for (const z of [-0.55, 0.55]) {
  mesh(new THREE.BoxGeometry(0.16, 1.0 - 0.1, 0.95), paint, -3.24, 0.98, z);
  mesh(new THREE.BoxGeometry(1.1, 0.05, 0.8), paint, -1.7, 1.48, z);
  mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.06, 24), paint, 1.0, 1.45, z * 0.95);
  mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.09, 18), new THREE.MeshPhysicalMaterial({ color: 0xfff6d8, roughness: 0.1, clearcoat: 1 }), 2.72, 1.2, z * 1.9).rotation.z = Math.PI / 2;
}
const wheels: THREE.Group[] = [];
const spin = (x: number, y: number, z: number, r: number, w: number, name: string): void => {
  const g = new THREE.Group(); g.name = name; g.position.set(x, y, z); vehicle.add(g); wheels.push(g); g.userData.r = r;
  mesh(new THREE.CylinderGeometry(r, r, w, 32), rubber, 0, 0, 0, '', g).rotation.x = Math.PI / 2;
  mesh(new THREE.CylinderGeometry(r * 0.78, r * 0.78, w + 0.02, 32), paint, 0, 0, 0, '', g).rotation.x = Math.PI / 2;
  for (let i = 0; i < 6; i++) mesh(new THREE.BoxGeometry(r * 0.6, 0.035, w + 0.05), paint, Math.cos(i * 1.047) * r * 0.42, Math.sin(i * 1.047) * r * 0.42, 0, '', g).rotation.z = i * 1.047;
};
const path = new THREE.CatmullRomCurve3([[-2.4, 0.03], [-1.2, 0.03], [0, 0.03], [1.2, 0.03], [2.1, 0.03], [2.75, 0.42], [2.93, 0.72], [2.65, 0.97],
  [1.2, 0.93], [0, 0.9], [-1.4, 0.93], [-2.7, 0.95], [-2.98, 0.68], [-2.8, 0.36]].map(([x, y]) => new THREE.Vector3(x, y, 0)), true, 'catmullrom', 0.35);
const LEN = path.getLength(), LINKS = 84, tracks: THREE.InstancedMesh[] = [];
for (const [side, z] of [['L', -1.32], ['R', 1.32]] as [string, number][]) {
  for (let i = 0; i < 6; i++) spin(1.95 - i * 0.82, 0.36, z, 0.3, 0.2, `wheel_${side}${i + 1}`);
  spin(2.66, 0.7, z, 0.24, 0.2, `sprocket_${side}`); spin(-2.7, 0.66, z, 0.24, 0.2, `idler_${side}`);
  for (const x of [1.5, 0, -1.5]) spin(x, 0.8, z, 0.1, 0.2, `roller_${side}${x}`);
  const t = new THREE.InstancedMesh(new THREE.BoxGeometry(LEN / LINKS * 0.86, 0.05, 0.29), steel, LINKS);
  t.name = `track_${side}`; t.position.z = z; t.castShadow = t.receiveShadow = true; t.frustumCulled = false; vehicle.add(t); tracks.push(t);
}
vehicle.rotation.order = 'YZX'; scene.add(vehicle);

// ---------------------------------------------------------------- world
const ground = new THREE.PlaneGeometry(400, 400, 260, 130); ground.rotateX(-Math.PI / 2);
const gp = ground.attributes.position, col = new Float32Array(gp.count * 3), cc = new THREE.Color();
for (let i = 0; i < gp.count; i++) {
  const x = gp.getX(i), z = gp.getZ(i), y = groundHeight(x, z); gp.setY(i, y);
  const mud = 1 - smooth(0.2, 1.3, y + Math.sin(z * 0.4) * 0.25);
  cc.setHex(0x66743a).lerp(new THREE.Color(0x5a4a35), Math.max(mud, Math.abs(z) < 2.6 ? 0.65 : 0)).multiplyScalar(0.85 + rnd() * 0.25);
  cc.toArray(col, i * 3);
}
ground.setAttribute('color', new THREE.BufferAttribute(col, 3)); ground.computeVertexNormals();
const gtex = noiseTexture(512, 215, 150, 60);
const gm = new THREE.Mesh(ground, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, map: gtex, bumpMap: gtex, bumpScale: 2 }));
gm.receiveShadow = true; scene.add(gm);
const waterGeo = new THREE.PlaneGeometry(74, 400, 90, 200); waterGeo.rotateX(-Math.PI / 2);
const wcol = new Float32Array(waterGeo.attributes.position.count * 4);
for (let i = 0; i < waterGeo.attributes.position.count; i++) {
  const d = Math.max(0, -groundHeight(waterGeo.attributes.position.getX(i), waterGeo.attributes.position.getZ(i)));
  new THREE.Color(0x8a8b63).lerp(new THREE.Color(0x1d4046), Math.min(1, d / 2.2)).toArray(wcol, i * 4); wcol[i * 4 + 3] = Math.min(0.93, 0.2 + d * 0.6);
}
waterGeo.setAttribute('color', new THREE.BufferAttribute(wcol, 4));
const ripples = noiseTexture(512, 128, 255, 1); ripples.repeat.set(10, 54);
const water = new THREE.Mesh(waterGeo, new THREE.MeshPhysicalMaterial({ vertexColors: true, transparent: true, roughness: 0.12, bumpMap: ripples, bumpScale: 1.6, envMapIntensity: 1.6 }));
water.receiveShadow = true; scene.add(water);
const blade = new THREE.ConeGeometry(0.035, 1, 4); blade.translate(0, 0.5, 0);
const scatter = (n: number, g: THREE.BufferGeometry, color: number, where: () => [number, number, number]): void => {
  const im = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color, roughness: 1 }), n), o = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    const [x, z, k] = where(); o.position.set(x, groundHeight(x, z) - 0.05, z); o.rotation.set((rnd() - 0.5) * 0.4, rnd() * 6, (rnd() - 0.5) * 0.4); o.scale.setScalar(k);
    o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, cc.setScalar(0.6 + rnd() * 0.7));
  }
  im.castShadow = true; scene.add(im);
};
const side = (): number => (rnd() < 0.5 ? -1 : 1), off = (r: number): number => side() * (3.5 + rnd() * r);
scatter(9000, blade, 0x71803c, () => [side() * (38 + rnd() * 40), off(45), 0.15 + rnd() * 0.35]);
scatter(1600, blade, 0x8c8a4e, () => [side() * (31 + rnd() * 4), off(60), 1 + rnd() * 1.1]);
const crown = new THREE.IcosahedronGeometry(1, 2), cp = crown.attributes.position;
for (let i = 0; i < cp.count; i++) { const k = 0.8 + 0.3 * Math.sin(cp.getX(i) * 7) * Math.cos(cp.getY(i) * 6 + cp.getZ(i) * 5); cp.setXYZ(i, cp.getX(i) * k, cp.getY(i) * k * 1.25 + 1, cp.getZ(i) * k); }
crown.computeVertexNormals();
scatter(420, crown, 0x44552a, () => [side() * (75 + rnd() * 90), (rnd() - 0.5) * 360, 2.5 + rnd() * 4]);
scatter(90, crown, 0x55642f, () => [side() * (42 + rnd() * 25), side() * (9 + rnd() * 60), 0.5 + rnd() * 0.8]);

wake.name = 'wake'; scene.add(wake);
const foamTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  for (let i = 0; i < 500; i++) { const a = rnd() * 7, r = Math.sqrt(rnd()) * 50; g.fillStyle = `rgba(255,255,255,${0.35 * (1 - r / 60)})`; g.beginPath(); g.arc(64 + Math.cos(a) * r, 64 + Math.sin(a) * r, 2 + rnd() * 7, 0, 7); g.fill(); }
  return new THREE.CanvasTexture(c);
})();
const puffs: THREE.Mesh[] = [];
for (let i = 0; i < 46; i++) {
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ map: foamTex, transparent: true, depthWrite: false, roughness: 0.9 }));
  p.rotation.x = -Math.PI / 2; wake.add(p); puffs.push(p);
}

const o3 = new THREE.Object3D();
function place(): void {
  vehicle.position.copy(origin()); vehicle.rotation.set(s.roll, s.heading, s.pitch, 'YZX');
  for (const w of wheels) w.rotation.z = -s.wheel * 0.3 / (w.userData.r as number);
  vane.rotation.z = -0.17 + 0.95 * smooth(1, 6, s.sub);
  for (const t of tracks) {
    for (let i = 0; i < LINKS; i++) {
      const u = (((i / LINKS - s.wheel * 0.3 / LEN) % 1) + 1) % 1, p = path.getPointAt(u), d = path.getTangentAt(u);
      o3.position.copy(p); o3.rotation.z = Math.atan2(d.y, d.x); o3.updateMatrix(); t.setMatrixAt(i, o3.matrix);
    }
    t.instanceMatrix.needsUpdate = true;
  }
  const v = Math.hypot(s.vx, s.vz); wake.visible = s.sub > 5 && v > 0.3;
  if (wake.visible) puffs.forEach((p, i) => {
    const bow = i < 12, k = bow ? i / 12 : (i - 12) / 34, lat = i % 2 ? 1 : -1;
    const fwd = bow ? 3.1 - k * 6 : -3.4 - k * 9, out = lat * (bow ? 0.6 + k * 1.6 : 0.5 + k * 1.7 + Math.sin(i * 9) * 0.3);
    p.position.set(s.x + Math.cos(s.heading) * fwd + Math.sin(s.heading) * out, 0.07 + i * 0.0007, s.z - Math.sin(s.heading) * fwd + Math.cos(s.heading) * out);
    p.scale.setScalar(bow ? 1.1 : 1.3 + k * 2.2); (p.material as THREE.MeshStandardMaterial).opacity = Math.min(1, v / 1.6) * (bow ? 0.75 : 0.8 * (1 - k)); p.rotation.z = i * 2.4 + s.t * 0.3;
  });
}

// ---------------------------------------------------------------- page
const hud = document.createElement('div');
hud.style.cssText = 'position:fixed;left:16px;bottom:14px;font:13px monospace;color:#fff;background:#0007;padding:6px 10px;border-radius:4px';
document.body.appendChild(hud);
const keys = new Set<string>();
addEventListener('keydown', e => { keys.add(e.key.toLowerCase()); if (e.key.toLowerCase() === 'r') game.reset(); if ('wasd'.includes(e.key.toLowerCase())) s.auto = false; });
addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
addEventListener('resize', () => { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); });
const cam = new THREE.Vector3(1e9, 0, 0), goal = new THREE.Vector3(); let last = 0, idle = 0;
renderer.setAnimationLoop(ms => {
  const dt = Math.min(0.1, (ms - last) / 1000); last = ms;
  if (!s.auto && !game.paused) game.control({ throttle: +keys.has('w') - +keys.has('s'), steer: +keys.has('d') - +keys.has('a') });
  if (!game.paused) { game.step(dt); idle = s.auto && s.x > 57 ? idle + dt : 0; if (idle > 6) { idle = 0; game.reset(); } }
  goal.set(s.x + 5.5, 0, s.z + 11.5); goal.y = Math.max(groundHeight(goal.x, goal.z) + 1.4, 1.2, s.y + 1.9);
  if (cam.distanceTo(goal) > 6) cam.copy(goal); else cam.lerp(goal, 1 - Math.exp(-3 * dt));
  camera.position.copy(cam); camera.lookAt(s.x, s.y + 0.1, s.z);
  sun.position.set(s.x + 18, s.y + 30, s.z + 22); sun.target.position.set(s.x, s.y, s.z);
  const wp = waterGeo.attributes.position;
  for (let i = 0; i < wp.count; i++) wp.setY(i, s.waves ? waterHeight(wp.getX(i), wp.getZ(i), s.t) : 0);
  wp.needsUpdate = true; waterGeo.computeVertexNormals(); ripples.offset.set(s.t * 0.02, s.t * 0.05);
  const st = game.state();
  hud.textContent = `${(Math.hypot(s.vx, s.vz) * 3.6).toFixed(1)} km/h   draught ${Math.max(0, -st.y).toFixed(2)} m   ${st.afloat ? 'afloat' : 'on tracks'}`;
  renderer.render(scene, camera); w.__ready = true;
});
const w = window as any;
w.__scene = scene; w.__camera = camera; w.__renderer = renderer; w.__game = game;
game.reset();
