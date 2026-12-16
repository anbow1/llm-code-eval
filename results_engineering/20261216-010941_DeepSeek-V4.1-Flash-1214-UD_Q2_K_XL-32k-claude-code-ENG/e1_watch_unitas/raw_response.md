```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

/* ------------------------------------------------------------------ */
/*  Basic setup                                                        */
/* ------------------------------------------------------------------ */

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.style.background = '#050608';
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x040507);
scene.fog = new THREE.Fog(0x040507, 130, 300);

const camera = new THREE.PerspectiveCamera(30, window.innerWidth / window.innerHeight, 0.5, 600);
const TARGET = new THREE.Vector3(1.4, 1.2, 0.8);
const BASE_CAM_OFFSET = new THREE.Vector3(5.0, 48.0, 54.0);
camera.position.copy(TARGET).add(BASE_CAM_OFFSET);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(TARGET);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.minDistance = 10;
controls.maxDistance = 260;
controls.maxPolarAngle = Math.PI * 0.49;
controls.zoomSpeed = 0.9;
controls.update();

/* ------------------------------------------------------------------ */
/*  Environment, lights, backdrop                                      */
/* ------------------------------------------------------------------ */

const pmrem = new THREE.PMREMGenerator(renderer);
const envRT = pmrem.fromScene(new RoomEnvironment(), 0.035);
scene.environment = envRT.texture;
pmrem.dispose();

const table = new THREE.Mesh(
  new THREE.CircleGeometry(190, 96),
  physical({ color: 0x05060a, roughness: 0.92, metalness: 0.0, specularIntensity: 0.08, envMapIntensity: 0.04 })
);
table.rotation.x = -Math.PI / 2;
table.position.y = -1.14;
table.receiveShadow = true;
scene.add(table);

const keyLight = new THREE.DirectionalLight(0xfff0d8, 2.05);
keyLight.position.set(-32, 32, 24);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.left = -32;
keyLight.shadow.camera.right = 32;
keyLight.shadow.camera.top = 32;
keyLight.shadow.camera.bottom = -32;
keyLight.shadow.camera.near = 2;
keyLight.shadow.camera.far = 110;
keyLight.shadow.bias = -0.0006;
keyLight.shadow.normalBias = 0.03;
keyLight.shadow.radius = 4;
scene.add(keyLight);
scene.add(keyLight.target);
keyLight.target.position.set(1, 1, 0);

const fillLight = new THREE.DirectionalLight(0xa8c4ff, 0.3);
fillLight.position.set(30, 20, 10);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xdfe9ff, 1.75);
rimLight.position.set(12, 16, -38);
scene.add(rimLight);

const lowWarm = new THREE.PointLight(0xffa850, 14, 60, 1.8);
lowWarm.position.set(-12, 8, 24);
scene.add(lowWarm);

const hemi = new THREE.HemisphereLight(0xdfe8ff, 0x1a1408, 0.12);
scene.add(hemi);

/* ------------------------------------------------------------------ */
/*  Materials and procedural finishes                                  */
/* ------------------------------------------------------------------ */

type PatternKind = 'geneva' | 'perlage' | 'circular' | 'none';

const PATTERN_GLSL = `
  float pHash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
  }
  vec2 pRot(vec2 v, float a) {
    float c = cos(a), s = sin(a);
    return vec2(c * v.x - s * v.y, s * v.x + c * v.y);
  }
  vec2 planPattern(vec2 p) {
    KIND_BODY
  }
`;

function applyPlanPattern(mat: THREE.MeshPhysicalMaterial, kind: PatternKind, angle = 0.5): void {
  let body = '';
  if (kind === 'geneva') {
    body = `
      vec2 dir = vec2(${Math.cos(angle).toFixed(5)}, ${Math.sin(angle).toFixed(5)});
      vec2 perp = vec2(-dir.y, dir.x);
      float u = dot(p, dir);
      float v = dot(p, perp);
      float W = 1.55;
      float s = v / W + 0.5;
      float band = floor(s);
      float t = fract(s);
      float arc = sin(3.14159265 * t);
      float edge = smoothstep(0.0, 0.045, t) * smoothstep(0.0, 0.045, 1.0 - t);
      float phase = pHash(vec2(band, 3.7));
      float sweep = 0.5 + 0.5 * sin(u * 0.55 + phase * 6.2831 + t * 1.5);
      float hi = pow(arc, 1.15) * (0.44 + 0.56 * sweep);
      hi = clamp(hi, 0.0, 1.0);
      float shade = mix(0.40, 1.22, hi);
      shade *= mix(0.34, 1.0, edge);
      float grain = 0.5 + 0.5 * sin(u * 280.0 + v * 44.0 + sin(v * 2.1) * 1.7);
      shade *= 0.97 + 0.03 * grain;
      float rough = mix(1.8, 0.42, hi) * mix(2.4, 1.0, edge);
      return vec2(shade, rough);
    `;
  } else if (kind === 'perlage') {
    body = `
      vec2 q = p / 1.12;
      q.x += 0.5 * mod(floor(q.y), 2.0);
      vec2 id = floor(q);
      vec2 f = fract(q) - 0.5;
      float h = pHash(id);
      f = pRot(f, (h - 0.5) * 1.1);
      float d = length(f);
      float inside = smoothstep(0.545, 0.49, d);
      float ang = atan(f.y, f.x);
      float rings = 0.5 + 0.5 * sin(d * 128.0 + 0.55 * sin(ang * 2.0 + h * 6.2831));
      float sheen = 0.5 + 0.5 * sin(ang + h * 6.2831 + d * 6.5);
      float hi = inside * (0.64 * rings + 0.36 * sheen);
      float rim = smoothstep(0.43, 0.545, d) * inside;
      float shade = mix(0.56, 1.05, hi) * (1.0 - 0.44 * rim);
      float rough = mix(1.55, 0.6, hi) * (1.0 + 0.8 * rim);
      return vec2(shade, rough);
    `;
  } else if (kind === 'circular') {
    body = `
      float r = length(p);
      float a = atan(p.y, p.x);
      float swirl = 0.5 + 0.5 * sin(r * 78.0 + 0.7 * sin(a * 3.0) + 0.3 * sin(r * 7.0));
      float shade = 0.83 + 0.22 * swirl;
      float rough = 0.72 + 0.7 * swirl;
      return vec2(shade, rough);
    `;
  } else {
    body = 'return vec2(1.0, 1.0);';
  }
  const fn = PATTERN_GLSL.replace('KIND_BODY', body);
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPlanPos;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlanPos = position;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPlanPos;\n' + fn)
      .replace('#include <color_fragment>', '#include <color_fragment>\n\tdiffuseColor.rgb *= planPattern(vPlanPos.xz).x;')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n\troughnessFactor = clamp(roughnessFactor * planPattern(vPlanPos.xz).y, 0.02, 1.0);');
  };
  mat.customProgramCacheKey = () => `plan-pattern-${kind}-${angle.toFixed(3)}`;
}

function physical(params: THREE.MeshPhysicalMaterialParameters): THREE.MeshPhysicalMaterial {
  return new THREE.MeshPhysicalMaterial(params);
}
function standard(params: THREE.MeshStandardMaterialParameters): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial(params);
}

const goldPolished = physical({ color: 0xdcab50, metalness: 1, roughness: 0.09, envMapIntensity: 1.05, clearcoat: 0.2, clearcoatRoughness: 0.1 });
const goldSatin = physical({ color: 0xa8813a, metalness: 1, roughness: 0.32, envMapIntensity: 0.95 });
const goldBright = physical({ color: 0xe8b654, metalness: 1, roughness: 0.07, envMapIntensity: 1.18 });
const goldBalance = physical({ color: 0xd09b40, metalness: 1, roughness: 0.13, envMapIntensity: 1.1, clearcoat: 0.35, clearcoatRoughness: 0.08 });

const steelPolished = physical({ color: 0xc6ccd3, metalness: 1, roughness: 0.1, envMapIntensity: 1.05, clearcoat: 0.15, clearcoatRoughness: 0.1 });
const steelSatin = physical({ color: 0x9aa1aa, metalness: 1, roughness: 0.4, envMapIntensity: 1.0 });
const bluedSteel = physical({ color: 0x16358f, metalness: 1, roughness: 0.14, envMapIntensity: 1.35, clearcoat: 0.55, clearcoatRoughness: 0.07, emissive: 0x040a22, emissiveIntensity: 0.3 });
const bluedDark = physical({ color: 0x0f2a78, metalness: 1, roughness: 0.16, envMapIntensity: 1.3, clearcoat: 0.45, clearcoatRoughness: 0.08, emissive: 0x030714, emissiveIntensity: 0.24 });
const bluedDouble = bluedDark.clone();
bluedDouble.side = THREE.DoubleSide;

const rubyMat = physical({
  color: 0xb21024, metalness: 0.0, roughness: 0.035, transmission: 0.66, thickness: 0.9, ior: 1.77,
  attenuationColor: new THREE.Color(0x6a000c), attenuationDistance: 0.32, clearcoat: 1.0, clearcoatRoughness: 0.03,
  specularIntensity: 1.0, envMapIntensity: 1.1, transparent: true, emissive: 0x4a0007, emissiveIntensity: 0.92
});
const slotDark = standard({ color: 0x04060c, roughness: 0.55, metalness: 0.4 });

function goldGeneva(angle: number, tint = 0xc49743, rough = 0.21): THREE.MeshPhysicalMaterial {
  const m = physical({ color: tint, metalness: 1, roughness: rough, envMapIntensity: 0.9, clearcoat: 0.22, clearcoatRoughness: 0.14 });
  applyPlanPattern(m, 'geneva', angle);
  return m;
}
function goldPerlage(): THREE.MeshPhysicalMaterial {
  const m = physical({ color: 0xad8539, metalness: 1, roughness: 0.31, envMapIntensity: 0.86, clearcoat: 0.12, clearcoatRoughness: 0.2 });
  applyPlanPattern(m, 'perlage');
  return m;
}
function steelCircular(): THREE.MeshPhysicalMaterial {
  const m = physical({ color: 0x99a2ac, metalness: 1, roughness: 0.17, envMapIntensity: 0.95, clearcoat: 0.3, clearcoatRoughness: 0.12 });
  applyPlanPattern(m, 'circular');
  return m;
}

/* ------------------------------------------------------------------ */
/*  Geometry helpers                                                   */
/* ------------------------------------------------------------------ */

const UP = new THREE.Vector3(0, 1, 0);
const V2 = (x: number, z: number): THREE.Vector2 => new THREE.Vector2(x, z);

function extrudePlan(shape: THREE.Shape, depth: number, bevel: number, curveSegments = 24): THREE.BufferGeometry {
  const b = Math.max(bevel, 0.0001);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: b,
    bevelSize: b,
    bevelSegments: bevel > 0.045 ? 3 : 2,
    curveSegments,
    steps: 1,
  });
  geo.rotateX(-Math.PI / 2);
  geo.translate(0, -depth / 2, 0);
  geo.computeVertexNormals();
  return geo;
}

/** Extrude a shape so that it occupies world heights [bottom, top] (bevel included). */
function extrudeBetween(shape: THREE.Shape, bottom: number, top: number, bevel: number, curveSegments = 24): THREE.BufferGeometry {
  const depth = Math.max(0.01, (top - bottom) - 2 * bevel);
  const geo = extrudePlan(shape, depth, bevel, curveSegments);
  geo.translate(0, (top + bottom) / 2, 0);
  return geo;
}

function polyShape(points: Array<[number, number]>): THREE.Shape {
  const s = new THREE.Shape();
  points.forEach((p, i) => {
    if (i === 0) s.moveTo(p[0], -p[1]);
    else s.lineTo(p[0], -p[1]);
  });
  s.closePath();
  return s;
}

function chaikin(points: Array<[number, number]>, iterations: number): Array<[number, number]> {
  let pts = points.map((p) => [p[0], p[1]] as [number, number]);
  for (let it = 0; it < iterations; it++) {
    const out: Array<[number, number]> = [];
    const n = pts.length;
    for (let i = 0; i < n; i++) {
      const a = pts[i];
      const b = pts[(i + 1) % n];
      out.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25]);
      out.push([a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);
    }
    pts = out;
  }
  return pts;
}

function blobShape(points: Array<[number, number]>, iterations = 2): THREE.Shape {
  return polyShape(chaikin(points, iterations));
}

/** Sample a circle as a hole/path polygon. */
function circlePoints(cx: number, cy: number, r: number, n: number, cw = false): THREE.Vector2[] {
  const out: THREE.Vector2[] = [];
  for (let i = 0; i < n; i++) {
    const a = (cw ? -1 : 1) * (i / n) * Math.PI * 2;
    out.push(new THREE.Vector2(cx + Math.cos(a) * r, cy + Math.sin(a) * r));
  }
  return out;
}

function circleShape(r: number, n = 96): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(r, 0);
  for (let i = 1; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    s.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  s.closePath();
  return s;
}

/* ---------------------------- gears ------------------------------- */

interface GearOpts {
  teeth: number;
  module: number;
  phase?: number;
  addendum?: number; // in modules
  dedendum?: number; // in modules
  rootHalf?: number; // fractions of one tooth pitch
  pitchHalf?: number;
  tipHalf?: number;
  spokes?: number;
  spokeOffset?: number;
  spokeWidthHub?: number;
  spokeWidthRim?: number;
  hubRadius?: number;
  rimThickness?: number;
  hole?: number; // central circular hole
  centerHole?: number; // hole inside the hub (for coaxial parts)
}

function gearShape(o: GearOpts): THREE.Shape {
  const N = o.teeth;
  const m = o.module;
  const phase = o.phase ?? 0;
  const rp = (m * N) / 2;
  const ro = rp + (o.addendum ?? 0.9) * m;
  const rr = Math.max(rp * 0.22, rp - (o.dedendum ?? 1.15) * m);
  const step = (Math.PI * 2) / N;
  const hwRoot = step * (o.rootHalf ?? 0.31);
  const hwPitch = step * (o.pitchHalf ?? 0.235);
  const hwTip = step * (o.tipHalf ?? 0.13);
  const P = (r: number, a: number) => new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));

  const shape = new THREE.Shape();
  let started = false;
  for (let i = 0; i < N; i++) {
    const c = phase + i * step;
    const pts: THREE.Vector2[] = [
      P(rr, c - step * 0.5),
      P(rr, c - hwRoot),
      P(rp, c - hwPitch),
      P(ro, c - hwTip),
      P(ro, c),
      P(ro, c + hwTip),
      P(rp, c + hwPitch),
      P(rr, c + hwRoot),
    ];
    for (const q of pts) {
      if (!started) {
        shape.moveTo(q.x, q.y);
        started = true;
      } else shape.lineTo(q.x, q.y);
    }
  }
  shape.closePath();

  if (o.hole !== undefined && o.hole > 0.05) {
    shape.holes.push(new THREE.Path(circlePoints(0, 0, o.hole, 72, true)));
  }

  const spokes = o.spokes ?? 0;
  if (spokes > 0) {
    const rimT = o.rimThickness ?? Math.max(0.42, rp * 0.085);
    const rIn = rr - rimT;
    const rHub = o.hubRadius ?? Math.max(0.42, rp * 0.21);
    if (rIn > rHub + 0.22) {
      const angStep = (Math.PI * 2) / spokes;
      const off = o.spokeOffset ?? 0.32;
      const wHub = o.spokeWidthHub ?? Math.max(0.34, rp * 0.085);
      const wRim = o.spokeWidthRim ?? Math.max(0.28, rp * 0.065);
      const hubHalf = Math.min(Math.atan2(wHub * 0.5, Math.max(rHub, 0.2)), angStep * 0.3);
      const rimHalf = Math.min(Math.atan2(wRim * 0.5, Math.max(rIn, 0.2)), angStep * 0.3);
      for (let k = 0; k < spokes; k++) {
        const s0 = off + k * angStep;
        const s1 = s0 + angStep;
        const NA = 12;
        const holePts: THREE.Vector2[] = [];
        for (let j = 0; j <= NA; j++) {
          const a = s0 + hubHalf + (s1 - s0 - 2 * hubHalf) * (j / NA);
          holePts.push(P(rHub, a));
        }
        for (let j = 0; j <= NA; j++) {
          const a = s1 - rimHalf + (s0 - s1 + 2 * rimHalf) * (j / NA);
          holePts.push(P(rIn, a));
        }
        shape.holes.push(new THREE.Path(holePts));
      }
    }
  }

  if (o.centerHole !== undefined && o.centerHole > 0.05) {
    shape.holes.push(new THREE.Path(circlePoints(0, 0, o.centerHole, 48, true)));
  }
  return shape;
}

/** Shape direction (angle in shape space) from plan point A to plan point B. */
function shapeAngle(ax: number, az: number, bx: number, bz: number): number {
  return Math.atan2(-(bz - az), bx - ax);
}

/* ------------------------------------------------------------------ */
/*  Registry of parts, explode data, labels                            */
/* ------------------------------------------------------------------ */

const root = new THREE.Group();
root.name = 'unitas_6497';
scene.add(root);

const parts: THREE.Mesh[] = [];
const usedNames = new Set<string>();
const recs: Array<{ obj: THREE.Object3D; base: THREE.Vector3; exp: THREE.Vector3 }> = [];

const MC = new THREE.Vector3(0.9, 1.7, 0.5);

function defaultExplode(cx: number, visualY: number, cz: number, fallback: number, sizeXZ: number): THREE.Vector3 {
  const rx = cx - MC.x;
  const rz = cz - MC.z;
  const rl = Math.hypot(rx, rz);
  let dx: number;
  let dz: number;
  if (rl > 0.35) {
    dx = rx / rl;
    dz = rz / rl;
  } else {
    dx = Math.cos(fallback);
    dz = Math.sin(fallback);
  }
  // larger parts travel further so the exploded layers never pile up on each other
  const radial = 3.0 + Math.min(rl, 18) * 0.55 + Math.min(sizeXZ, 9) * 1.1;
  const up = (visualY - MC.y) * 5.2 + 2.3;
  return new THREE.Vector3(dx * radial, up, dz * radial);
}

let nameCounter = 0;
function uniqueName(base: string): string {
  let n = base;
  if (usedNames.has(n)) {
    nameCounter++;
    n = `${base}_${nameCounter}`;
  }
  usedNames.add(n);
  return n;
}

let partSerial = 0;
function register<T extends THREE.Mesh>(mesh: T, extraExplode?: THREE.Vector3, fallbackAngle?: number, visualY?: number): T {
  mesh.name = uniqueName(mesh.name || 'part');
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  root.add(mesh);
  parts.push(mesh);
  const base = mesh.position.clone();
  const geo = mesh.geometry as THREE.BufferGeometry;
  if (!geo.boundingBox) geo.computeBoundingBox();
  // visual centre of the part in assembled world space (geometry may be baked in world coordinates)
  let vx = base.x;
  let vy = base.y;
  let vz = base.z;
  let sizeXZ = 0.5;
  if (geo.boundingBox && Number.isFinite(geo.boundingBox.min.x)) {
    const c = geo.boundingBox.getCenter(new THREE.Vector3());
    const sz = geo.boundingBox.getSize(new THREE.Vector3());
    c.applyQuaternion(mesh.quaternion);
    vx = base.x + c.x;
    vy = base.y + c.y;
    vz = base.z + c.z;
    sizeXZ = Math.max(sz.x, sz.z) * 0.5;
  }
  const visY = visualY ?? vy;
  const exp = defaultExplode(vx, visY, vz, fallbackAngle ?? (partSerial * 2.399963) % (Math.PI * 2), sizeXZ);
  partSerial++;
  // small deterministic tangential offset so parts sharing an axis never stack in the exploded view
  const rl = Math.hypot(vx - MC.x, vz - MC.z);
  if (rl > 0.3) {
    const tx = -(vz - MC.z) / rl;
    const tz = (vx - MC.x) / rl;
    const j = ((partSerial % 7) - 3) * 0.28;
    exp.x += tx * j;
    exp.z += tz * j;
  }
  if (extraExplode) exp.add(extraExplode);
  recs.push({ obj: mesh, base, exp });
  return mesh;
}

function addChild(parent: THREE.Mesh, child: THREE.Mesh, name: string): THREE.Mesh {
  child.name = uniqueName(name);
  child.castShadow = true;
  child.receiveShadow = true;
  parent.add(child);
  return child;
}

/* ------------------------------------------------------------------ */
/*  Key dimensions                                                     */
/* ------------------------------------------------------------------ */

const MOD = 0.15;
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
const RAD = {
  barrel: (MOD * TEETH.barrel) / 2,
  center: (MOD * TEETH.center) / 2,
  centerPinion: (MOD * TEETH.centerPinion) / 2,
  third: (MOD * TEETH.third) / 2,
  thirdPinion: (MOD * TEETH.thirdPinion) / 2,
  fourth: (MOD * TEETH.fourth) / 2,
  fourthPinion: (MOD * TEETH.fourthPinion) / 2,
  escape: (MOD * TEETH.escape) / 2,
  escapePinion: (MOD * TEETH.escapePinion) / 2,
};

function stepTo(c: [number, number], dx: number, dz: number, d: number): [number, number] {
  const l = Math.hypot(dx, dz);
  return [c[0] + (dx / l) * d, c[1] + (dz / l) * d];
}

const C_AX: [number, number] = [0, 0];
const BARREL = stepTo(C_AX, -0.945, -0.327, RAD.barrel + RAD.centerPinion); // 6.30
const THIRD = stepTo(C_AX, -0.382, 0.924, RAD.center + RAD.thirdPinion); // 6.75
const FOURTH = stepTo(THIRD, 0.981, -0.194, RAD.third + RAD.fourthPinion); // 6.375
const ESCAPE = stepTo(FOURTH, 0.52, -0.854, RAD.fourth + RAD.escapePinion); // 6.60
const BALANCE = stepTo(ESCAPE, 0.7, -0.714, 6.7);
const FORK = stepTo(ESCAPE, 0.7, -0.714, 2.25);

// Motion works (module 0.10, 12:1)
const MW_GEAR = { cannon: 10, minuteWheel: 30, minutePinion: 8, hourWheel: 32 };
const MW_MOD = 0.1;
const MOTION = stepTo(C_AX, 1.31, 1.51, 2.0); // minute wheel axis, 2.0 mm from centre

// Winding train (module 0.12)
const RATCHET_R = 2.88;
const CROWN_POS: [number, number] = (() => {
  const wz = -1.66;
  const dz = wz - BARREL[1];
  const dx = Math.sqrt((RATCHET_R + 1.44) ** 2 - dz * dz);
  return [BARREL[0] + dx, wz];
})();
const WINDING_PINION_POS: [number, number] = [CROWN_POS[0], 0.5];
const STEM_Y = 3.24;
const STEM_Z = 0.5;

// heights
const Y = {
  plateTop: 0.0,
  plateBottom: -1.04,
  centerWheel: 0.4,
  thirdWheel: 0.82,
  escapeWheel: 0.82,
  fourthWheel: 1.48,
  barrelFloor: 1.07,
  barrelBottom: 1.1,
  barrelTop: 2.2,
  bridgeBottom: 2.38,
  bridgeTop: 2.98,
  cockBottom: 2.45,
  cockTop: 2.95,
  hairspring: 2.2,
  ratchet: 3.12,
  crownWheel: 3.11,
  motionBridgeBottom: 3.6,
  motionBridgeTop: 3.72,
  motionLow: 3.86,
  motionHigh: 4.06,
  handHour: 4.34,
  handMinute: 4.6,
  handSecond: 4.4,
};

/* ------------------------------------------------------------------ */
/*  Main plate                                                         */
/* ------------------------------------------------------------------ */

const PLATE_C: [number, number] = [0.9, 0.4];
const PLATE_R = 18.6;

{
  const shape = circleShape(PLATE_R, 128);
  const geo = extrudeBetween(shape, Y.plateBottom, Y.plateTop, 0.075, 96);
  const matTop = goldPerlage();
  const plate = new THREE.Mesh(geo, [matTop, goldPolished]);
  plate.name = 'main_plate';
  // extrudeBetween already baked absolute y, so offset only in x/z
  plate.position.set(PLATE_C[0], 0, PLATE_C[1]);
  register(plate, new THREE.Vector3(-10.5, -3.0, 0));
}

/* ------------------------------------------------------------------ */
/*  Bridges                                                            */
/* ------------------------------------------------------------------ */

const BRIDGE_GENEVA_ANGLE = 0.62;

function makeBridge(
  name: string,
  points: Array<[number, number]>,
  bottom: number,
  top: number,
  opts: { bevel?: number; iterations?: number; angle?: number } = {}
): THREE.Mesh {
  const shape = blobShape(points, opts.iterations ?? 2);
  const geo = extrudeBetween(shape, bottom, top, opts.bevel ?? 0.06, 12);
  const matTop = goldGeneva(opts.angle ?? BRIDGE_GENEVA_ANGLE);
  const mesh = new THREE.Mesh(geo, [matTop, goldPolished]);
  mesh.name = name;
  register(mesh);
  return mesh;
}

// Barrel bridge (left side)
const barrelBridge = makeBridge(
  'barrel_bridge',
  [
    [-11.0, -6.4],
    [-13.9, -3.0],
    [-14.2, 1.2],
    [-12.2, 4.8],
    [-8.6, 6.2],
    [-5.2, 5.2],
    [-3.3, 3.2],
    [-2.75, 0.4],
    [-2.95, -3.0],
    [-5.2, -5.8],
    [-8.4, -6.9],
  ],
  Y.bridgeBottom,
  Y.bridgeTop
);

// Train bridge (centre, third, fourth)
const trainBridge = makeBridge(
  'train_bridge',
  [
    [-2.45, -1.15],
    [-0.9, -2.35],
    [0.9, -2.45],
    [2.45, -1.4],
    [3.5, 0.6],
    [5.6, 2.1],
    [6.5, 4.3],
    [8.6, 6.3],
    [8.1, 9.2],
    [6.0, 7.9],
    [3.7, 8.9],
    [1.1, 8.4],
    [-1.2, 9.6],
    [-4.4, 9.5],
    [-5.7, 7.0],
    [-4.9, 4.3],
    [-2.2, 3.05],
    [-2.45, 0.7],
  ],
  Y.bridgeBottom,
  Y.bridgeTop
);

// Pallet bridge: compact boss over the escape pivot, fork pivot boss and screw foot
makeBridge(
  'pallet_bridge',
  [
    [5.8, -0.64],
    [6.25, -1.75],
    [7.4, -2.3],
    [8.0, -3.25],
    [8.68, -3.38],
    [9.45, -2.9],
    [9.95, -2.1],
    [10.3, -1.4],
    [11.3, -0.2],
    [12.46, 1.04],
    [13.3, 1.55],
    [13.1, 2.5],
    [11.85, 3.05],
    [10.8, 2.65],
    [10.4, 1.7],
    [9.5, 0.0],
    [8.7, -1.1],
    [8.1, 0.15],
    [7.1, 0.66],
    [6.2, 0.25],
  ],
  Y.bridgeBottom,
  Y.bridgeTop,
  { angle: 0.42 }
);

// Balance cock: a slim three-lobed arm (jewel boss, foot screw, hairspring stud)
makeBridge(
  'balance_cock',
  [
    [13.65, -8.09],
    [14.1, -9.3],
    [15.2, -9.7],
    [16.35, -9.2],
    [16.78, -8.1],
    [16.3, -6.95],
    [15.2, -6.55],
    [14.83, -6.6],
    [13.06, -5.21],
    [12.55, -4.38],
    [11.8, -4.14],
    [11.0, -4.48],
    [10.55, -5.42],
    [10.72, -6.1],
    [10.12, -7.46],
    [9.9, -7.78],
    [10.2, -8.4],
    [10.78, -8.64],
    [11.36, -8.4],
    [11.66, -7.75],
    [11.52, -7.25],
    [12.04, -6.69],
    [12.2, -6.85],
  ],
  Y.cockBottom,
  Y.cockTop,
  { angle: 0.95, bevel: 0.055, iterations: 2 }
);

/* Engraved signature on the barrel bridge (procedural canvas decal) */
{
  const cv = document.createElement('canvas');
  cv.width = 1024;
  cv.height = 320;
  const g = cv.getContext('2d');
  if (g) {
    g.clearRect(0, 0, cv.width, cv.height);
    g.textBaseline = 'middle';
    const line = (text: string, y: number, font: string, spacing: number, alpha: number) => {
      g.font = font;
      const chars = [...text];
      const widths = chars.map((c) => g.measureText(c).width);
      const total = widths.reduce((a, b) => a + b, 0) + spacing * (chars.length - 1);
      let x = cv.width / 2 - total / 2;
      g.textAlign = 'left';
      for (let i = 0; i < chars.length; i++) {
        g.fillStyle = `rgba(255,232,190,${alpha * 0.30})`;
        g.fillText(chars[i], x + 1.2, y + 1.8);
        g.fillStyle = `rgba(28,17,4,${alpha})`;
        g.fillText(chars[i], x, y);
        x += widths[i] + spacing;
      }
    };
    line('UNITAS 6497', 92, '700 100px "Helvetica Neue", Helvetica, Arial, sans-serif', 6, 0.95);
    line('17 JEWELS', 178, '600 60px "Helvetica Neue", Helvetica, Arial, sans-serif', 8, 0.9);
    line('SWISS MADE', 254, '600 42px "Helvetica Neue", Helvetica, Arial, sans-serif', 10, 0.86);
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const mat = physical({
    map: tex, transparent: true, depthWrite: false, metalness: 0.0, roughness: 0.65,
    clearcoat: 0.0, envMapIntensity: 0.35, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  });
  const decal = new THREE.Mesh(new THREE.PlaneGeometry(5.8, 1.8125), mat);
  decal.name = 'bridge_engraving';
  decal.rotation.x = -Math.PI / 2;
  decal.position.set(-9.8, Y.bridgeTop + 0.006, 2.9);
  decal.renderOrder = 2;
  barrelBridge.add(decal);
}

/* ------------------------------------------------------------------ */
/*  Motion-works bridge and posts                                      */
/* ------------------------------------------------------------------ */

{
  const shape = blobShape(
    [
      [-0.85, 0.1],
      [-0.65, -0.8],
      [0.3, -0.9],
      [1.1, -0.2],
      [1.5, 0.6],
      [2.0, 1.2],
      [2.85, 1.85],
      [3.55, 2.15],
      [3.75, 2.8],
      [3.0, 3.25],
      [2.2, 2.9],
      [1.7, 2.7],
      [0.9, 2.1],
      [0.35, 1.0],
      [-0.3, 0.8],
    ],
    2
  );
  const geo = extrudeBetween(shape, Y.motionBridgeBottom, Y.motionBridgeTop, 0.035, 10);
  const mesh = new THREE.Mesh(geo, [goldGeneva(0.6), goldPolished]);
  mesh.name = 'motion_bridge';
  register(mesh, new THREE.Vector3(0, 2.0, 0));

  // slim post at the centre, hidden inside the cannon pipe
  const postGeo = new THREE.CylinderGeometry(0.2, 0.2, Y.motionBridgeBottom - Y.bridgeTop, 20);
  const post = new THREE.Mesh(postGeo, goldSatin);
  post.name = 'motion_bridge_post';
  post.position.set(0, (Y.motionBridgeBottom + Y.bridgeTop) / 2, 0);
  register(post, new THREE.Vector3(0, 2.0, 0));

  // foot post for the motion bridge screw (clear of the winding stem)
  const post2Geo = new THREE.CylinderGeometry(0.28, 0.32, Y.motionBridgeBottom - Y.bridgeTop, 20);
  const post2 = new THREE.Mesh(post2Geo, goldSatin);
  post2.name = 'motion_bridge_post_2';
  post2.position.set(3.1, (Y.motionBridgeBottom + Y.bridgeTop) / 2, 2.5);
  register(post2, new THREE.Vector3(0, 2.0, 0));
}

/* ------------------------------------------------------------------ */
/*  Going train: wheels, pinions, arbors, barrel, mainspring           */
/* ------------------------------------------------------------------ */

interface Spin {
  obj: THREE.Object3D;
  key: 'barrel' | 'center' | 'third' | 'fourth' | 'escape' | 'balance';
  mult?: number;
}
const spins: Spin[] = [];

function makeWheelMesh(
  name: string,
  shape: THREE.Shape,
  centerHeight: number,
  thickness: number,
  mats: THREE.Material | THREE.Material[],
  x: number,
  z: number,
  bevel: number,
  extraExplode?: THREE.Vector3
): THREE.Mesh {
  const geo = extrudeBetween(shape, centerHeight - thickness / 2, centerHeight + thickness / 2, bevel, 20);
  const mesh = new THREE.Mesh(geo, mats);
  mesh.name = name;
  mesh.position.set(x, 0, z);
  register(mesh, extraExplode);
  return mesh;
}

function addSpinner(mesh: THREE.Object3D, key: Spin['key'], mult = 1): void {
  spins.push({ obj: mesh, key, mult });
}

const wheelSteelTop = steelCircular();
const wheelMaterials = [wheelSteelTop, steelPolished];
const pinionMaterials = [steelPolished, steelPolished];

/* ---- barrel ---- */
const barrelPhase = shapeAngle(BARREL[0], BARREL[1], C_AX[0], C_AX[1]);
const barrelShape = gearShape({
  teeth: TEETH.barrel,
  module: MOD,
  phase: barrelPhase,
  addendum: 0.9,
  dedendum: 1.15,
  hole: RAD.barrel - 0.68,
});
const mainspringBarrel = makeWheelMesh(
  'mainspring_barrel',
  barrelShape,
  (Y.barrelBottom + Y.barrelTop) / 2,
  Y.barrelTop - Y.barrelBottom,
  wheelMaterials,
  BARREL[0],
  BARREL[1],
  0.03
);
mainspringBarrel.userData = {
  teeth: TEETH.barrel,
  pinion: 12,
  radius: RAD.barrel,
  pinionRadius: (MOD * 12) / 2,
};
addSpinner(mainspringBarrel, 'barrel');

/* ---- barrel floor ---- */
{
  const geo = new THREE.CylinderGeometry(RAD.barrel - 0.6, RAD.barrel - 0.6, 0.07, 72);
  const floor = new THREE.Mesh(geo, goldSatin);
  floor.name = 'barrel_floor';
  floor.position.set(BARREL[0], Y.barrelFloor, BARREL[1]);
  register(floor);
  addSpinner(floor, 'barrel');
}

/* ---- mainspring (flat spiral ribbon standing on edge) ---- */
function buildRibbonGeometry(
  segs: number,
  turns: number,
  rIn: number,
  rOut: number,
  yBottom: number,
  yTop: number,
  thick: number
): THREE.BufferGeometry {
  const positions = new Float32Array((segs + 1) * 4 * 3);
  const indices: number[] = [];
  for (let i = 0; i < segs; i++) {
    const a0 = 4 * i;
    const b0 = 4 * (i + 1);
    for (let s = 0; s < 4; s++) {
      const a = a0 + s;
      const b = a0 + ((s + 1) % 4);
      const c = b0 + ((s + 1) % 4);
      const d = b0 + s;
      indices.push(a, b, c, a, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setIndex(indices);
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const a = turns * Math.PI * 2 * u;
    const r = rIn + (rOut - rIn) * u;
    const ca = Math.cos(a);
    const sa = -Math.sin(a);
    const o = i * 12;
    const ri = r - thick / 2;
    const ro = r + thick / 2;
    // inner top, outer top, outer bottom, inner bottom
    positions[o + 0] = ca * ri; positions[o + 1] = yTop; positions[o + 2] = sa * ri;
    positions[o + 3] = ca * ro; positions[o + 4] = yTop; positions[o + 5] = sa * ro;
    positions[o + 6] = ca * ro; positions[o + 7] = yBottom; positions[o + 8] = sa * ro;
    positions[o + 9] = ca * ri; positions[o + 10] = yBottom; positions[o + 11] = sa * ri;
  }
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
  return geo;
}

const mainspring = new THREE.Mesh(
  buildRibbonGeometry(520, 7.4, 0.98, 4.58, 1.12, 1.94, 0.075),
  bluedDouble
);
mainspring.name = 'mainspring';
mainspring.position.set(BARREL[0], 0, BARREL[1]);
mainspring.frustumCulled = false;
register(mainspring, new THREE.Vector3(0, 1.5, 0));
addSpinner(mainspring, 'barrel');

/* ---- barrel arbor ---- */
{
  const geo = new THREE.CylinderGeometry(0.26, 0.26, 3.3, 24);
  const arbor = new THREE.Mesh(geo, steelPolished);
  arbor.name = 'arbor';
  arbor.position.set(BARREL[0], 1.69, BARREL[1]);
  register(arbor);
  addSpinner(arbor, 'barrel');
  // winding square on top
  const sq = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.42, 0.42), steelSatin);
  addChild(arbor, sq, 'arbor_winding_square');
  sq.position.set(0, 1.75, 0);
}

/* ---- center wheel ---- */
const centerPhase = shapeAngle(C_AX[0], C_AX[1], THIRD[0], THIRD[1]);
const centerWheelShape = gearShape({
  teeth: TEETH.center,
  module: MOD,
  phase: centerPhase,
  spokes: 5,
  spokeOffset: 0.35,
});
const centerWheel = makeWheelMesh(
  'center_wheel',
  centerWheelShape,
  Y.centerWheel,
  0.28,
  wheelMaterials,
  C_AX[0],
  C_AX[1],
  0.024
);
centerWheel.userData = {
  teeth: TEETH.center,
  pinion: TEETH.centerPinion,
  radius: RAD.center,
  pinionRadius: RAD.centerPinion,
};
addSpinner(centerWheel, 'center');

/* ---- center pinion ---- */
const centerPinionShape = gearShape({
  teeth: TEETH.centerPinion,
  module: MOD,
  phase: barrelPhase + Math.PI + Math.PI / TEETH.centerPinion,
  addendum: 0.88,
  dedendum: 1.12,
  rootHalf: 0.37,
  pitchHalf: 0.27,
  tipHalf: 0.16,
});
const centerPinion = makeWheelMesh(
  'center_pinion',
  centerPinionShape,
  1.17,
  1.97,
  pinionMaterials,
  C_AX[0],
  C_AX[1],
  0.02,
  new THREE.Vector3(0, 0, 0)
);
addSpinner(centerPinion, 'center');

/* ---- third wheel ---- */
const thirdPhase = shapeAngle(THIRD[0], THIRD[1], FOURTH[0], FOURTH[1]);
const thirdWheelShape = gearShape({
  teeth: TEETH.third,
  module: MOD,
  phase: thirdPhase,
  spokes: 5,
  spokeOffset: 0.2,
});
const thirdWheel = makeWheelMesh(
  'third_wheel',
  thirdWheelShape,
  Y.thirdWheel,
  0.26,
  wheelMaterials,
  THIRD[0],
  THIRD[1],
  0.024
);
thirdWheel.userData = {
  teeth: TEETH.third,
  pinion: TEETH.thirdPinion,
  radius: RAD.third,
  pinionRadius: RAD.thirdPinion,
};
addSpinner(thirdWheel, 'third');

/* ---- third pinion ---- */
const thirdPinionShape = gearShape({
  teeth: TEETH.thirdPinion,
  module: MOD,
  phase: centerPhase + Math.PI + Math.PI / TEETH.thirdPinion,
  addendum: 0.88,
  dedendum: 1.12,
  rootHalf: 0.37,
  pitchHalf: 0.27,
  tipHalf: 0.16,
});
const thirdPinion = makeWheelMesh(
  'third_pinion',
  thirdPinionShape,
  0.6,
  0.84,
  pinionMaterials,
  THIRD[0],
  THIRD[1],
  0.02
);
addSpinner(thirdPinion, 'third');

/* ---- fourth wheel ---- */
const fourthPhase = shapeAngle(FOURTH[0], FOURTH[1], ESCAPE[0], ESCAPE[1]);
const fourthWheelShape = gearShape({
  teeth: TEETH.fourth,
  module: MOD,
  phase: fourthPhase,
  spokes: 5,
  spokeOffset: 0.62,
});
const fourthWheel = makeWheelMesh(
  'fourth_wheel',
  fourthWheelShape,
  Y.fourthWheel,
  0.26,
  wheelMaterials,
  FOURTH[0],
  FOURTH[1],
  0.024
);
fourthWheel.userData = {
  teeth: TEETH.fourth,
  pinion: TEETH.fourthPinion,
  radius: RAD.fourth,
  pinionRadius: RAD.fourthPinion,
};
addSpinner(fourthWheel, 'fourth');

/* ---- fourth pinion ---- */
const fourthPinionShape = gearShape({
  teeth: TEETH.fourthPinion,
  module: MOD,
  phase: thirdPhase + Math.PI + Math.PI / TEETH.fourthPinion,
  addendum: 0.88,
  dedendum: 1.12,
  rootHalf: 0.37,
  pitchHalf: 0.27,
  tipHalf: 0.16,
});
const fourthPinion = makeWheelMesh(
  'fourth_pinion',
  fourthPinionShape,
  1.16,
  1.12,
  pinionMaterials,
  FOURTH[0],
  FOURTH[1],
  0.02
);
addSpinner(fourthPinion, 'fourth');

/* ---- escape wheel ---- */
const escapePhase = shapeAngle(ESCAPE[0], ESCAPE[1], FOURTH[0], FOURTH[1]);
const escapeWheelShape = gearShape({
  teeth: TEETH.escape,
  module: MOD,
  phase: escapePhase,
  addendum: 1.55,
  dedendum: 1.0,
  rootHalf: 0.33,
  pitchHalf: 0.26,
  tipHalf: 0.075,
  spokes: 3,
  spokeOffset: 0.25,
  rimThickness: 0.19,
  hubRadius: 0.33,
  spokeWidthHub: 0.3,
  spokeWidthRim: 0.22,
});
const escapeWheel = makeWheelMesh(
  'escape_wheel',
  escapeWheelShape,
  Y.escapeWheel,
  0.18,
  wheelMaterials,
  ESCAPE[0],
  ESCAPE[1],
  0.02
);
escapeWheel.userData = {
  teeth: TEETH.escape,
  pinion: TEETH.escapePinion,
  radius: RAD.escape,
  pinionRadius: RAD.escapePinion,
};
addSpinner(escapeWheel, 'escape');

/* ---- escape pinion ---- */
const escapePinionShape = gearShape({
  teeth: TEETH.escapePinion,
  module: MOD,
  phase: fourthPhase + Math.PI + Math.PI / TEETH.escapePinion,
  addendum: 0.8,
  dedendum: 1.0,
  rootHalf: 0.38,
  pitchHalf: 0.28,
  tipHalf: 0.17,
});
const escapePinion = makeWheelMesh(
  'escape_pinion',
  escapePinionShape,
  1.17,
  1.1,
  pinionMaterials,
  ESCAPE[0],
  ESCAPE[1],
  0.02
);
addSpinner(escapePinion, 'escape');

/* ---- arbors (pivots) ---- */
function addArbor(name: string, x: number, z: number, yBottom: number, yTop: number, r = 0.19): THREE.Mesh {
  const geo = new THREE.CylinderGeometry(r, r, yTop - yBottom, 20);
  const m = new THREE.Mesh(geo, steelPolished);
  m.name = name;
  m.position.set(x, (yBottom + yTop) / 2, z);
  register(m);
  return m;
}
{
  const a = addArbor('center_arbor', C_AX[0], C_AX[1], 0.02, 4.46, 0.2);
  addSpinner(a, 'center');
  const b = addArbor('third_arbor', THIRD[0], THIRD[1], 0.02, Y.bridgeTop + 0.05, 0.17);
  addSpinner(b, 'third');
  const c = addArbor('fourth_arbor', FOURTH[0], FOURTH[1], 0.02, 4.46, 0.17);
  addSpinner(c, 'fourth');
  const d = addArbor('escape_arbor', ESCAPE[0], ESCAPE[1], 0.02, Y.bridgeTop + 0.05, 0.15);
  addSpinner(d, 'escape');
}

/* ------------------------------------------------------------------ */
/*  Winding works: ratchet, crown wheel, click, click spring, stem     */
/* ------------------------------------------------------------------ */

const WR_MOD = 0.12;
{
  // Ratchet wheel on the barrel arbor
  const ratchetPhase = shapeAngle(BARREL[0], BARREL[1], CROWN_POS[0], CROWN_POS[1]);
  const shape = gearShape({
    teeth: 48,
    module: WR_MOD,
    phase: ratchetPhase,
    addendum: 0.9,
    dedendum: 1.15,
    rootHalf: 0.35,
    pitchHalf: 0.24,
    tipHalf: 0.09,
  });
  const geo = extrudeBetween(shape, Y.ratchet - 0.12, Y.ratchet + 0.12, 0.025, 20);
  const ratchet = new THREE.Mesh(geo, [steelCircular(), steelPolished]);
  ratchet.name = 'ratchet_wheel';
  ratchet.position.set(BARREL[0], 0, BARREL[1]);
  register(ratchet, new THREE.Vector3(0, 2.6, 0));
  addSpinner(ratchet, 'barrel');
}

{
  // Crown wheel (transmission wheel) meshing with the ratchet
  const toRatchet = shapeAngle(CROWN_POS[0], CROWN_POS[1], BARREL[0], BARREL[1]);
  const shape = gearShape({
    teeth: 24,
    module: WR_MOD,
    phase: toRatchet + Math.PI / 24,
    spokes: 5,
    spokeOffset: 0.1,
    rimThickness: 0.26,
    hubRadius: 0.46,
    spokeWidthHub: 0.36,
    spokeWidthRim: 0.28,
  });
  const geo = extrudeBetween(shape, Y.crownWheel - 0.11, Y.crownWheel + 0.11, 0.02, 20);
  const cw = new THREE.Mesh(geo, [steelCircular(), steelPolished]);
  cw.name = 'crown_wheel';
  cw.position.set(CROWN_POS[0], 0, CROWN_POS[1]);
  register(cw, new THREE.Vector3(0.8, 2.6, 0));
  spins.push({ obj: cw, key: 'barrel', mult: -2 });
  addArbor('crown_wheel_arbor', CROWN_POS[0], CROWN_POS[1], Y.bridgeTop - 0.05, Y.crownWheel + 0.12, 0.2);
}

{
  // Winding pinion on the stem line (meshes with the crown wheel)
  const toCrown = shapeAngle(WINDING_PINION_POS[0], WINDING_PINION_POS[1], CROWN_POS[0], CROWN_POS[1]);
  const shape = gearShape({
    teeth: 12,
    module: WR_MOD,
    phase: toCrown + Math.PI + Math.PI / 12,
    addendum: 0.88,
    dedendum: 1.12,
    rootHalf: 0.36,
    pitchHalf: 0.27,
    tipHalf: 0.16,
  });
  const geo = extrudeBetween(shape, Y.crownWheel - 0.12, Y.crownWheel + 0.12, 0.018, 18);
  const wp = new THREE.Mesh(geo, [steelPolished, steelPolished]);
  wp.name = 'winding_pinion';
  wp.position.set(WINDING_PINION_POS[0], 0, WINDING_PINION_POS[1]);
  register(wp, new THREE.Vector3(0, 2.2, 0));
}

/* ---- click ---- */
const CLICK_PIVOT: [number, number] = [-3.62, 1.15];
{
  const pts: Array<[number, number]> = [
    [-0.44, 0.0],
    [-0.34, -0.38],
    [0.05, -0.42],
    [0.72, -0.3],
    [1.05, -0.14],
    [1.12, 0.02],
    [0.95, 0.19],
    [0.2, 0.38],
    [-0.34, 0.38],
  ];
  // smooth only slightly so the engaging tip stays crisp
  const shape = polyShape(chaikin(pts, 1));
  const geo = extrudeBetween(shape, Y.ratchet - 0.11, Y.ratchet + 0.09, 0.025, 12);
  geo.rotateY(shapeAngle(CLICK_PIVOT[0], CLICK_PIVOT[1], BARREL[0], BARREL[1]));
  const click = new THREE.Mesh(geo, [steelPolished, steelPolished]);
  click.name = 'click';
  click.position.set(CLICK_PIVOT[0], 0, CLICK_PIVOT[1]);
  register(click, new THREE.Vector3(0, 2.2, 0));
}

/* ---- click spring ---- */
{
  const a = new THREE.Vector3(-5.15, Y.bridgeTop + 0.24, 2.35);
  const b = new THREE.Vector3(-4.05, Y.bridgeTop + 0.22, 1.45);
  const curve = new THREE.QuadraticBezierCurve3(a, new THREE.Vector3(-3.55, Y.bridgeTop + 0.2, 2.55), b);
  const geo = new THREE.TubeGeometry(curve, 36, 0.065, 8, false);
  const spring = new THREE.Mesh(geo, bluedSteel);
  spring.name = 'click_spring';
  register(spring, new THREE.Vector3(0, 2.2, 0));
  const postGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.34, 16);
  const post = new THREE.Mesh(postGeo, steelPolished);
  post.name = 'click_spring_post';
  post.position.set(a.x, Y.bridgeTop + 0.17, a.z);
  register(post, new THREE.Vector3(0, 2.2, 0));
}

/* ---- crown, stem, setting lever ---- */
{
  const stemLen = 23.6;
  const geo = new THREE.CylinderGeometry(0.27, 0.27, stemLen, 24);
  geo.rotateZ(Math.PI / 2);
  const stem = new THREE.Mesh(geo, steelPolished);
  stem.name = 'stem';
  stem.position.set(-3.4 + stemLen / 2, STEM_Y, STEM_Z);
  register(stem, new THREE.Vector3(0, 0, 0));

  // crown (knurled knob) built as an extruded toothed wheel then laid on the x axis
  const crownShape = gearShape({
    teeth: 24,
    module: 0.14,
    addendum: 0.5,
    dedendum: 0.7,
    rootHalf: 0.3,
    pitchHalf: 0.26,
    tipHalf: 0.2,
  });
  const cg = extrudeBetween(crownShape, -0.78, 0.78, 0.16, 14);
  cg.rotateZ(Math.PI / 2);
  const crown = new THREE.Mesh(cg, [steelPolished, steelPolished]);
  crown.name = 'crown';
  crown.position.set(20.95, STEM_Y, STEM_Z);
  register(crown, new THREE.Vector3(4.0, 2.2, 0));

  // crown collar at the plate edge
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.5, 24).rotateZ(Math.PI / 2), goldSatin);
  collar.name = 'crown_collar';
  collar.position.set(19.7, STEM_Y, STEM_Z);
  register(collar, new THREE.Vector3(4.0, 2.2, 0));

  // setting lever: pivot off the stem, nose touching the stem
  const PIV: [number, number] = [4.05, 1.42];
  const pts: Array<[number, number]> = [
    [-0.4, 0.0],
    [-0.3, -0.36],
    [0.05, -0.34],
    [1.2, -0.17],
    [1.46, 0.04],
    [1.3, 0.26],
    [0.2, 0.36],
    [-0.26, 0.36],
  ];
  const ls = polyShape(chaikin(pts, 1));
  const lg = extrudeBetween(ls, STEM_Y - 0.09, STEM_Y + 0.09, 0.025, 12);
  lg.rotateY(shapeAngle(PIV[0], PIV[1], 3.0, STEM_Z));
  const lever = new THREE.Mesh(lg, [steelPolished, steelPolished]);
  lever.name = 'setting_lever';
  lever.position.set(PIV[0], 0, PIV[1]);
  register(lever, new THREE.Vector3(0, 2.2, 0));

  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, STEM_Y - 0.09 - Y.bridgeTop, 16), goldSatin);
  post.name = 'setting_lever_post';
  post.position.set(PIV[0], (STEM_Y - 0.09 + Y.bridgeTop) / 2, PIV[1]);
  register(post, new THREE.Vector3(0, 2.2, 0));
}

/* ------------------------------------------------------------------ */
/*  Escapement: pallet fork, stones, balance, hairspring, stud         */
/* ------------------------------------------------------------------ */

const FORK_Y = 1.06;
const forkBaseAngle = shapeAngle(FORK[0], FORK[1], BALANCE[0], BALANCE[1]);
let palletFork!: THREE.Mesh;
{
  const pts: Array<[number, number]> = [
    [3.74, 0.19],
    [3.02, 0.19],
    [3.02, -0.19],
    [3.74, -0.19],
    [3.74, -0.43],
    [2.86, -0.53],
    [0.5, -0.27],
    [0.3, -0.42],
    [0.0, -0.48],
    [-0.3, -0.42],
    [-0.5, -0.27],
    [-0.72, -0.62],
    [-1.12, -0.8],
    [-1.44, -0.8],
    [-1.56, -0.52],
    [-1.56, 0.52],
    [-1.44, 0.8],
    [-1.12, 0.8],
    [-0.72, 0.62],
    [-0.5, 0.27],
    [-0.3, 0.42],
    [0.0, 0.48],
    [0.3, 0.42],
    [0.5, 0.27],
    [2.86, 0.53],
    [3.74, 0.43],
  ];
  const shape = polyShape(pts);
  const geo = extrudeBetween(shape, FORK_Y - 0.1, FORK_Y + 0.1, 0.025, 12);
  geo.rotateY(forkBaseAngle);
  palletFork = new THREE.Mesh(geo, [steelPolished, steelPolished]);
  palletFork.name = 'pallet_fork';
  palletFork.position.set(FORK[0], 0, FORK[1]);
  register(palletFork, new THREE.Vector3(0, 0, 0));

  // ruby pallet stones dip down from the raised fork body to the escape wheel
  for (const side of [-1, 1]) {
    const lp = new THREE.Vector3(-1.34, 0, -side * 0.6).applyAxisAngle(UP, forkBaseAngle);
    const stone = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.46, 0.34), rubyMat);
    stone.name = side < 0 ? 'pallet_stone_entry' : 'pallet_stone_exit';
    addChild(palletFork, stone, stone.name);
    stone.position.set(lp.x, 0.8, lp.z);
    stone.rotation.y = forkBaseAngle + side * 0.28;
    stone.castShadow = false;
  }

  // pivot arbor
  addArbor('pallet_arbor', FORK[0], FORK[1], 0.02, Y.bridgeTop + 0.02, 0.15);
}

/* ---- balance wheel ---- */
function discWheelShape(
  rOut: number,
  spokes: number,
  rimThickness: number,
  hubRadius: number,
  spokeWidthHub: number,
  spokeWidthRim: number,
  spokeOffset = 0.3,
  centerHole = 0
): THREE.Shape {
  const N = 128;
  const shape = new THREE.Shape();
  shape.moveTo(rOut, 0);
  for (let i = 1; i < N; i++) {
    const a = (i / N) * Math.PI * 2;
    shape.lineTo(Math.cos(a) * rOut, Math.sin(a) * rOut);
  }
  shape.closePath();
  const rIn = rOut - rimThickness;
  const angStep = (Math.PI * 2) / spokes;
  const hubHalf = Math.min(Math.atan2(spokeWidthHub * 0.5, hubRadius), angStep * 0.3);
  const rimHalf = Math.min(Math.atan2(spokeWidthRim * 0.5, rIn), angStep * 0.3);
  const P = (r: number, a: number) => new THREE.Vector2(r * Math.cos(a), r * Math.sin(a));
  for (let k = 0; k < spokes; k++) {
    const s0 = spokeOffset + k * angStep;
    const s1 = s0 + angStep;
    const pts: THREE.Vector2[] = [];
    const NA = 14;
    for (let j = 0; j <= NA; j++) {
      pts.push(P(hubRadius, s0 + hubHalf + (s1 - s0 - 2 * hubHalf) * (j / NA)));
    }
    for (let j = 0; j <= NA; j++) {
      pts.push(P(rIn, s1 - rimHalf + (s0 - s1 + 2 * rimHalf) * (j / NA)));
    }
    shape.holes.push(new THREE.Path(pts));
  }
  if (centerHole > 0.05) shape.holes.push(new THREE.Path(circlePoints(0, 0, centerHole, 40, true)));
  return shape;
}

const BAL_R = 4.3;
const balShape = discWheelShape(BAL_R, 4, 0.56, 0.82, 0.62, 0.46, 0.35, 0.34);
let balanceWheel!: THREE.Mesh;
{
  const geo = extrudeBetween(balShape, 1.64, 2.09, 0.045, 20);
  balanceWheel = new THREE.Mesh(geo, [goldBalance, goldPolished]);
  balanceWheel.name = 'balance_wheel';
  balanceWheel.position.set(BALANCE[0], 0, BALANCE[1]);
  register(balanceWheel, new THREE.Vector3(0, 0, 0));

  // timing screws around the rim (children, rotate with the balance)
  const screwGeo = new THREE.CylinderGeometry(0.15, 0.15, 0.42, 14);
  screwGeo.rotateZ(Math.PI / 2);
  const headGeo = new THREE.SphereGeometry(0.19, 14, 10);
  headGeo.scale(0.7, 1.0, 1.0);
  const nScrews = 12;
  for (let i = 0; i < nScrews; i++) {
    const a = 0.22 + (i / nScrews) * Math.PI * 2;
    const s = new THREE.Mesh(screwGeo, goldPolished);
    addChild(balanceWheel, s, `balance_screw_${i + 1}`);
    s.position.set(Math.cos(a) * (BAL_R - 0.02), 1.865, -Math.sin(a) * (BAL_R - 0.02));
    s.rotation.y = a;
    const h = new THREE.Mesh(headGeo, goldPolished);
    addChild(s, h, `balance_screw_head_${i + 1}`);
    h.position.set(0.23, 0, 0);
  }

  // impulse roller and impulse pin (below the balance rim, at fork height)
  const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 0.14, 32), steelPolished);
  addChild(balanceWheel, roller, 'impulse_roller');
  roller.position.set(0, 1.02, 0);
  const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.155, 0.38, 18), rubyMat);
  addChild(balanceWheel, pin, 'impulse_pin');
  pin.castShadow = false;
  // pin points toward the fork when balance angle is zero
  const towardFork: [number, number] = [FORK[0] - BALANCE[0], FORK[1] - BALANCE[1]];
  const tl = Math.hypot(towardFork[0], towardFork[1]);
  pin.position.set((towardFork[0] / tl) * 0.72, 1.06, (towardFork[1] / tl) * 0.72);

  // hairspring collet
  const collet = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.24, 24), goldPolished);
  addChild(balanceWheel, collet, 'hairspring_collet');
  collet.position.set(0, Y.hairspring, 0);
}

// balance staff
{
  const staff = addArbor('balance_staff', BALANCE[0], BALANCE[1], 0.1, 3.0, 0.19);
  addSpinner(staff, 'balance');
}

/* ---- hairspring (flat blued spiral, breathing with the balance) ---- */
const HS = {
  segs: 520,
  turns: 8.5,
  rIn: 0.34,
  rOut: 2.55,
  y: Y.hairspring,
  halfH: 0.05,
  halfW: 0.036,
  aOut: 0, // filled below
  aInRest: 0,
  maxAngle: 1.2 * Math.PI,
};
const STUD_DIR: [number, number] = [-0.4, -0.9165];
{
  const l = Math.hypot(STUD_DIR[0], STUD_DIR[1]);
  STUD_DIR[0] /= l;
  STUD_DIR[1] /= l;
}
HS.aOut = Math.atan2(-STUD_DIR[1], STUD_DIR[0]);
HS.aInRest = HS.aOut - Math.PI * 2 * HS.turns;

const hairGeo = new THREE.BufferGeometry();
{
  const pos = new Float32Array((HS.segs + 1) * 4 * 3);
  const idx: number[] = [];
  for (let i = 0; i < HS.segs; i++) {
    const a0 = 4 * i;
    const b0 = 4 * (i + 1);
    for (let s = 0; s < 4; s++) {
      const a = a0 + s;
      const b = a0 + ((s + 1) % 4);
      const c = b0 + ((s + 1) % 4);
      const d = b0 + s;
      idx.push(a, b, c, a, c, d);
    }
  }
  hairGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  hairGeo.setIndex(idx);
  hairGeo.setAttribute('normal', new THREE.BufferAttribute(new Float32Array((HS.segs + 1) * 4 * 3), 3));
}
const hairspring = new THREE.Mesh(hairGeo, bluedDouble);
hairspring.name = 'hairspring';
hairspring.position.set(BALANCE[0], 0, BALANCE[1]);
hairspring.frustumCulled = false;
hairspring.castShadow = false;
register(hairspring, new THREE.Vector3(0, 0, 0), undefined, Y.hairspring);

let hairLastBeta = 1e9;
function updateHairspring(beta: number): void {
  if (Math.abs(beta - hairLastBeta) < 1e-6) return;
  hairLastBeta = beta;
  const attr = hairGeo.getAttribute('position') as THREE.BufferAttribute;
  const arr = attr.array as Float32Array;
  const aIn = HS.aInRest + beta;
  const span = HS.aOut - aIn;
  const bulge = -0.08 * (beta / HS.maxAngle);
  for (let i = 0; i <= HS.segs; i++) {
    const u = i / HS.segs;
    const a = aIn + span * u;
    const r = HS.rIn + (HS.rOut - HS.rIn) * u + bulge * Math.sin(Math.PI * u);
    const ca = Math.cos(a);
    const sa = -Math.sin(a);
    const o = i * 12;
    const ri = r - HS.halfW;
    const ro = r + HS.halfW;
    const yt = HS.y + HS.halfH;
    const yb = HS.y - HS.halfH;
    arr[o + 0] = ca * ri; arr[o + 1] = yt; arr[o + 2] = sa * ri;
    arr[o + 3] = ca * ro; arr[o + 4] = yt; arr[o + 5] = sa * ro;
    arr[o + 6] = ca * ro; arr[o + 7] = yb; arr[o + 8] = sa * ro;
    arr[o + 9] = ca * ri; arr[o + 10] = yb; arr[o + 11] = sa * ri;
  }
  attr.needsUpdate = true;
  hairGeo.computeVertexNormals();
  hairGeo.computeBoundingSphere();
}

/* ---- stud ---- */
{
  const sx = BALANCE[0] + STUD_DIR[0] * (HS.rOut + 0.02);
  const sz = BALANCE[1] + STUD_DIR[1] * (HS.rOut + 0.02);
  const stud = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.26, 0.52, 20), goldPolished);
  stud.name = 'stud';
  stud.position.set(sx, 2.5, sz);
  register(stud, new THREE.Vector3(0, 0, 0));
  addChild(stud, new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.24, 0.3), bluedSteel), 'stud_block');
  const blk = stud.children[0] as THREE.Mesh;
  blk.position.set(0, -0.28, 0);
}

/* ------------------------------------------------------------------ */
/*  Motion works: cannon pinion, minute wheel, minute pinion, hour     */
/* ------------------------------------------------------------------ */

const cannonPhase = shapeAngle(C_AX[0], C_AX[1], MOTION[0], MOTION[1]);
const minutePinionPhase = cannonPhase + Math.PI;
let cannonPinion!: THREE.Mesh;
let minuteWheel!: THREE.Mesh;
let minutePinion!: THREE.Mesh;
let hourWheel!: THREE.Mesh;
{
  // cannon pinion
  const cShape = gearShape({
    teeth: MW_GEAR.cannon,
    module: MW_MOD,
    phase: cannonPhase,
    addendum: 0.9,
    dedendum: 1.15,
    rootHalf: 0.37,
    pitchHalf: 0.27,
    tipHalf: 0.16,
  });
  const cg = extrudeBetween(cShape, Y.motionLow - 0.085, Y.motionLow + 0.085, 0.018, 18);
  cannonPinion = new THREE.Mesh(cg, [bluedSteel, steelPolished]);
  cannonPinion.name = 'cannon_pinion';
  cannonPinion.position.set(C_AX[0], 0, C_AX[1]);
  register(cannonPinion, new THREE.Vector3(0, 2.4, 0));
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.72, 24), steelPolished);
  addChild(cannonPinion, pipe, 'cannon_pipe');
  pipe.position.set(0, 0.25, 0);
  addChild(cannonPinion, new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.07, 24), goldPolished), 'cannon_collar');
  const col = cannonPinion.children[1] as THREE.Mesh;
  col.position.set(0, 0.42, 0);

  // minute wheel
  const mwShape = gearShape({
    teeth: MW_GEAR.minuteWheel,
    module: MW_MOD,
    phase: cannonPhase + Math.PI + Math.PI / MW_GEAR.minuteWheel,
    spokes: 5,
    spokeOffset: 0.15,
    rimThickness: 0.26,
    hubRadius: 0.46,
    spokeWidthHub: 0.38,
    spokeWidthRim: 0.3,
  });
  const mg = extrudeBetween(mwShape, Y.motionLow - 0.085, Y.motionLow + 0.085, 0.018, 20);
  minuteWheel = new THREE.Mesh(mg, [steelCircular(), steelPolished]);
  minuteWheel.name = 'minute_wheel';
  minuteWheel.position.set(MOTION[0], 0, MOTION[1]);
  register(minuteWheel, new THREE.Vector3(0, 2.8, 0));

  // minute wheel pinion (coaxial, above the minute wheel, drives the hour wheel)
  const mpShape = gearShape({
    teeth: MW_GEAR.minutePinion,
    module: MW_MOD,
    phase: minutePinionPhase,
    addendum: 0.88,
    dedendum: 1.12,
    rootHalf: 0.37,
    pitchHalf: 0.27,
    tipHalf: 0.16,
  });
  const pg = extrudeBetween(mpShape, Y.motionHigh - 0.085, Y.motionHigh + 0.085, 0.016, 18);
  minutePinion = new THREE.Mesh(pg, [steelPolished, steelPolished]);
  minutePinion.name = 'minute_pinion';
  minutePinion.position.set(MOTION[0], 0, MOTION[1]);
  register(minutePinion, new THREE.Vector3(0, 3.3, 0));

  // hour wheel (coaxial with the centre, hole for the cannon pipe)
  const hwShape = gearShape({
    teeth: MW_GEAR.hourWheel,
    module: MW_MOD,
    phase: minutePinionPhase + Math.PI + Math.PI / MW_GEAR.hourWheel,
    spokes: 6,
    spokeOffset: 0.5,
    rimThickness: 0.28,
    hubRadius: 0.62,
    spokeWidthHub: 0.44,
    spokeWidthRim: 0.34,
    centerHole: 0.34,
  });
  const hg = extrudeBetween(hwShape, Y.motionHigh - 0.085, Y.motionHigh + 0.085, 0.018, 20);
  hourWheel = new THREE.Mesh(hg, [goldBalance, goldPolished]);
  hourWheel.name = 'hour_wheel';
  hourWheel.position.set(C_AX[0], 0, C_AX[1]);
  register(hourWheel, new THREE.Vector3(0, 3.4, 0));

  addArbor('minute_wheel_arbor', MOTION[0], MOTION[1], Y.motionBridgeTop - 0.02, Y.motionHigh + 0.24, 0.17);
}

/* ------------------------------------------------------------------ */
/*  Hands                                                              */
/* ------------------------------------------------------------------ */

function handShape(length: number, width: number, hub: number, tail: number, counter = false): THREE.Shape {
  const w = width;
  const pts: Array<[number, number]> = counter
    ? [
        [0, length],
        [w * 0.42, length * 0.55],
        [w * 0.55, 1.0],
        [hub, 0.42],
        [hub, -0.35],
        [w * 0.5, -0.55],
        [w * 0.42, -tail],
        [0, -tail * 1.05],
        [-w * 0.42, -tail],
        [-w * 0.5, -0.55],
        [-hub, -0.35],
        [-hub, 0.42],
        [-w * 0.55, 1.0],
        [-w * 0.42, length * 0.55],
      ]
    : [
        [0, length],
        [w * 0.42, length * 0.62],
        [w * 0.62, 2.0],
        [hub, 1.25],
        [hub, 0.5],
        [hub * 0.72, -0.65],
        [0.0, -hub * 0.95],
        [-hub * 0.72, -0.65],
        [-hub, 0.5],
        [-hub, 1.25],
        [-w * 0.62, 2.0],
        [-w * 0.42, length * 0.62],
      ];
  return polyShape(pts);
}

let minuteHand!: THREE.Mesh;
let hourHand!: THREE.Mesh;
let secondsHand!: THREE.Mesh;
{
  const hourSh = handShape(8.2, 0.72, 0.66, 0.8, false);
  const hourGeo = extrudeBetween(hourSh, Y.handHour - 0.075, Y.handHour + 0.075, 0.035, 12);
  hourHand = new THREE.Mesh(hourGeo, [bluedSteel, bluedSteel]);
  hourHand.name = 'hour_hand';
  hourHand.position.set(C_AX[0], 0, C_AX[1]);
  register(hourHand, new THREE.Vector3(0, 3.0, 0));

  const minSh = handShape(11.8, 0.62, 0.62, 0.95, false);
  const minGeo = extrudeBetween(minSh, Y.handMinute - 0.075, Y.handMinute + 0.075, 0.035, 12);
  minuteHand = new THREE.Mesh(minGeo, [bluedSteel, bluedSteel]);
  minuteHand.name = 'minute_hand';
  minuteHand.position.set(C_AX[0], 0, C_AX[1]);
  register(minuteHand, new THREE.Vector3(0, 3.4, 0));

  const secSh = handShape(8.0, 0.34, 0.3, 1.15, true);
  const secGeo = extrudeBetween(secSh, Y.handSecond - 0.055, Y.handSecond + 0.055, 0.025, 10);
  secondsHand = new THREE.Mesh(secGeo, [bluedSteel, bluedSteel]);
  secondsHand.name = 'seconds_hand';
  secondsHand.position.set(FOURTH[0], 0, FOURTH[1]);
  register(secondsHand, new THREE.Vector3(0, 3.0, 0));

  // hub caps
  const capGeo = new THREE.CylinderGeometry(0.18, 0.22, 0.08, 20);
  const capM = new THREE.Mesh(capGeo, goldPolished);
  addChild(minuteHand, capM, 'minute_hand_cap');
  capM.position.set(0, 0.11, 0);
  const capH = new THREE.Mesh(capGeo, goldPolished);
  addChild(hourHand, capH, 'hour_hand_cap');
  capH.position.set(0, 0.11, 0);
}

/* ------------------------------------------------------------------ */
/*  Jewels and chatons (17 jewels)                                     */
/* ------------------------------------------------------------------ */

const jewelRingGeo = (() => {
  const profile: THREE.Vector2[] = [
    new THREE.Vector2(0.13, -0.07),
    new THREE.Vector2(0.4, -0.07),
    new THREE.Vector2(0.435, -0.01),
    new THREE.Vector2(0.42, 0.055),
    new THREE.Vector2(0.32, 0.085),
    new THREE.Vector2(0.16, 0.07),
    new THREE.Vector2(0.13, 0.02),
    new THREE.Vector2(0.13, -0.07),
  ];
  return new THREE.LatheGeometry(profile, 36);
})();
const jewelCapGeo = (() => {
  const profile: THREE.Vector2[] = [
    new THREE.Vector2(0.0, 0.09),
    new THREE.Vector2(0.1, 0.085),
    new THREE.Vector2(0.22, 0.06),
    new THREE.Vector2(0.32, 0.02),
    new THREE.Vector2(0.37, -0.035),
    new THREE.Vector2(0.37, -0.06),
    new THREE.Vector2(0.0, -0.06),
  ];
  return new THREE.LatheGeometry(profile, 36);
})();
const chatonGeo = (() => {
  const profile: THREE.Vector2[] = [
    new THREE.Vector2(0.42, -0.08),
    new THREE.Vector2(0.64, -0.08),
    new THREE.Vector2(0.67, 0.0),
    new THREE.Vector2(0.63, 0.07),
    new THREE.Vector2(0.5, 0.095),
    new THREE.Vector2(0.44, 0.05),
    new THREE.Vector2(0.42, -0.08),
  ];
  return new THREE.LatheGeometry(profile, 40);
})();
const chatonCapGeo = (() => {
  const profile: THREE.Vector2[] = [
    new THREE.Vector2(0.37, -0.065),
    new THREE.Vector2(0.53, -0.065),
    new THREE.Vector2(0.555, 0.0),
    new THREE.Vector2(0.51, 0.06),
    new THREE.Vector2(0.42, 0.075),
    new THREE.Vector2(0.38, 0.04),
    new THREE.Vector2(0.37, -0.065),
  ];
  return new THREE.LatheGeometry(profile, 36);
})();

interface JewelSpec {
  x: number;
  z: number;
  surface: number;
  cap?: boolean;
  label?: string;
}
const jewelSpecs: JewelSpec[] = [
  // barrel arbor: lower + upper
  { x: BARREL[0], z: BARREL[1], surface: Y.plateTop },
  { x: BARREL[0], z: BARREL[1], surface: Y.bridgeTop, label: 'Barrel bridge jewel' },
  // centre: lower, upper, cap
  { x: C_AX[0], z: C_AX[1], surface: Y.plateTop },
  { x: C_AX[0], z: C_AX[1], surface: Y.bridgeTop, label: 'Centre jewel' },
  { x: C_AX[0], z: C_AX[1], surface: Y.bridgeTop, cap: true },
  // third: lower, upper
  { x: THIRD[0], z: THIRD[1], surface: Y.plateTop },
  { x: THIRD[0], z: THIRD[1], surface: Y.bridgeTop, label: 'Third wheel jewel' },
  // fourth: lower, upper
  { x: FOURTH[0], z: FOURTH[1], surface: Y.plateTop },
  { x: FOURTH[0], z: FOURTH[1], surface: Y.bridgeTop, label: 'Fourth wheel jewel' },
  // escape: lower, upper, cap
  { x: ESCAPE[0], z: ESCAPE[1], surface: Y.plateTop },
  { x: ESCAPE[0], z: ESCAPE[1], surface: Y.bridgeTop, label: 'Escape wheel jewel' },
  { x: ESCAPE[0], z: ESCAPE[1], surface: Y.bridgeTop, cap: true },
  // pallet fork: lower, upper
  { x: FORK[0], z: FORK[1], surface: Y.plateTop },
  { x: FORK[0], z: FORK[1], surface: Y.bridgeTop, label: 'Pallet jewel' },
  // balance: lower, lower cap, upper (cock)
  { x: BALANCE[0], z: BALANCE[1], surface: Y.plateTop, label: 'Balance jewels' },
  { x: BALANCE[0], z: BALANCE[1], surface: Y.plateTop, cap: true },
  { x: BALANCE[0], z: BALANCE[1], surface: Y.cockTop },
];

jewelSpecs.forEach((sp, i) => {
  const idx = i + 1;
  const isCap = !!sp.cap;
  const jewel = new THREE.Mesh(isCap ? jewelCapGeo : jewelRingGeo, rubyMat);
  jewel.name = `jewel_${idx}`;
  const jy = sp.surface + (isCap ? 0.2 : 0.06);
  jewel.position.set(sp.x, jy, sp.z);
  jewel.castShadow = false;
  register(jewel, new THREE.Vector3(0, 4.2, 0));
  jewel.rotation.y = (i * 0.37) % 1.0;

  const chaton = new THREE.Mesh(isCap ? chatonCapGeo : chatonGeo, goldBright);
  chaton.name = `chaton_${idx}`;
  chaton.position.set(sp.x, sp.surface + (isCap ? 0.215 : 0.075), sp.z);
  register(chaton, new THREE.Vector3(0, 7.4, 0));
  chaton.rotation.y = (i * 0.61) % 1.0;

  // three tiny chaton screws on the larger chatons
  if (!isCap) {
    for (let k = 0; k < 3; k++) {
      const a = k * (Math.PI * 2) / 3 + i * 0.4;
      const tiny = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.06, 10), bluedSteel);
      addChild(chaton, tiny, `chaton_${idx}_screw_${k + 1}`);
      tiny.position.set(Math.cos(a) * 0.55, 0.125, Math.sin(a) * 0.55);
      tiny.castShadow = false;
    }
  }
});

/* ------------------------------------------------------------------ */
/*  Screws (slotted, heat-blued)                                       */
/* ------------------------------------------------------------------ */

const screwHeadGeoCache = new Map<number, THREE.BufferGeometry>();
function screwHeadGeo(r: number): THREE.BufferGeometry {
  const key = Math.round(r * 1000);
  let g = screwHeadGeoCache.get(key);
  if (!g) {
    g = extrudeBetween(circleShape(r, 40), 0, 0.24, 0.05, 16);
    screwHeadGeoCache.set(key, g);
  }
  return g;
}

function addScrew(
  name: string,
  x: number,
  z: number,
  surface: number,
  r = 0.62,
  angle = 0.7,
  mat: THREE.Material = bluedSteel
): THREE.Mesh {
  const head = new THREE.Mesh(screwHeadGeo(r), [mat, mat]);
  head.name = name;
  head.position.set(x, surface, z);
  head.rotation.y = angle;
  register(head, new THREE.Vector3(0, 3.2, 0));
  const slot = new THREE.Mesh(new THREE.BoxGeometry(r * 1.72, 0.04, r * 0.26), slotDark);
  addChild(head, slot, `${name}_slot`);
  slot.position.set(0, 0.246, 0);
  slot.castShadow = false;
  return head;
}

// Barrel bridge screws
addScrew('screw_barrel_bridge_1', -11.7, 1.1, Y.bridgeTop, 0.66, 0.4);
addScrew('screw_barrel_bridge_2', -6.3, 4.0, Y.bridgeTop, 0.66, 1.3);
// Train bridge screws
addScrew('screw_train_bridge_1', 7.1, 7.8, Y.bridgeTop, 0.64, 0.2);
addScrew('screw_train_bridge_2', -3.4, 8.1, Y.bridgeTop, 0.64, 1.0);
addScrew('screw_train_bridge_3', 1.45, -1.35, Y.bridgeTop, 0.6, 0.55);
// Pallet bridge screw
addScrew('screw_pallet_bridge', 11.85, 1.55, Y.bridgeTop, 0.56, 0.9);
// Balance cock screw
addScrew('screw_balance_cock', 15.2, -8.15, Y.cockTop, 0.7, 0.15);
// Motion works
addScrew('screw_motion_bridge', 3.1, 2.5, Y.motionBridgeTop, 0.36, 0.6);
// Winding works
addScrew('screw_ratchet', BARREL[0], BARREL[1], Y.ratchet + 0.12, 0.78, 0.5);
addScrew('screw_crown_wheel', CROWN_POS[0], CROWN_POS[1], Y.crownWheel + 0.11, 0.5, 1.1);
addScrew('screw_click', CLICK_PIVOT[0], CLICK_PIVOT[1], Y.ratchet + 0.1, 0.4, 0.3);
addScrew('screw_click_spring_post', -5.15, 2.35, Y.bridgeTop + 0.34, 0.34, 0.8);
addScrew('screw_setting_lever', 4.05, 1.42, STEM_Y + 0.09, 0.36, 0.45);
// Movement / plate screws (polished steel, near the rim)
addScrew('screw_plate_1', -9.6, -12.6, Y.plateTop, 0.62, 0.6, steelPolished);
addScrew('screw_plate_2', 6.6, 15.2, Y.plateTop, 0.62, 1.2, steelPolished);
addScrew('screw_plate_3', 15.0, 3.6, Y.plateTop, 0.62, 0.1, steelPolished);

/* ------------------------------------------------------------------ */
/*  Simulation state                                                   */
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

function computeState(t: number): WatchState {
  const k = Math.floor(5 * t);
  const tau = k / 5;
  const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
  const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
  const escape = (-k * 2 * Math.PI) / 30;
  const fourth = (2 * Math.PI * tau) / 60;
  const third = (-fourth * TEETH.fourthPinion) / TEETH.third;
  const center = (2 * Math.PI * tau) / 3600;
  const barrel = (-center * TEETH.centerPinion) / TEETH.barrel;
  const second = fourth;
  const minute = center;
  const hour = minute / 12;
  return { t, balance, pallet, escape, fourth, third, center, barrel, second, minute, hour };
}

let simT = 0;

function applyState(): void {
  const s = computeState(simT);
  for (const sp of spins) {
    const v = s[sp.key];
    sp.obj.rotation.y = v * (sp.mult ?? 1);
  }
  palletFork.rotation.y = s.pallet;
  balanceWheel.rotation.y = s.balance;
  minuteHand.rotation.y = s.minute;
  hourHand.rotation.y = s.hour;
  secondsHand.rotation.y = s.second;
  cannonPinion.rotation.y = s.minute;
  minuteWheel.rotation.y = (-s.minute * MW_GEAR.cannon) / MW_GEAR.minuteWheel;
  minutePinion.rotation.y = minuteWheel.rotation.y;
  hourWheel.rotation.y = s.hour;
  updateHairspring(s.balance);
}

/* ------------------------------------------------------------------ */
/*  Labels (DOM overlay, projected every frame)                        */
/* ------------------------------------------------------------------ */

interface LabelDef {
  text: string;
  part: string;
  x: number;
  y: number;
  z: number;
  angle?: number; // fallback screen direction in degrees for labels anchored near the centre
}

const labelDefs: LabelDef[] = [
  { text: 'Mainspring barrel', part: 'mainspring_barrel', x: BARREL[0] - 2.0, y: 1.9, z: BARREL[1] - 1.0 },
  { text: 'Mainspring', part: 'mainspring', x: BARREL[0] + 1.0, y: 1.5, z: BARREL[1] + 1.8, angle: 168 },
  { text: 'Barrel bridge', part: 'barrel_bridge', x: -11.0, y: 2.98, z: 2.6 },
  { text: 'Ratchet wheel', part: 'ratchet_wheel', x: BARREL[0] - 1.2, y: 3.24, z: BARREL[1] - 1.6 },
  { text: 'Click + click spring', part: 'click', x: -4.3, y: 3.1, z: 1.9, angle: 232 },
  { text: 'Crown wheel', part: 'crown_wheel', x: CROWN_POS[0], y: 3.25, z: CROWN_POS[1], angle: 285 },
  { text: 'Crown', part: 'crown', x: 20.95, y: STEM_Y + 1.5, z: STEM_Z },
  { text: 'Stem', part: 'stem', x: 11.5, y: STEM_Y, z: STEM_Z },
  { text: 'Setting lever', part: 'setting_lever', x: 4.05, y: 3.25, z: 1.42 },
  { text: 'Centre wheel', part: 'center_wheel', x: C_AX[0] + 3.8, y: 0.6, z: C_AX[1] + 1.2, angle: 40 },
  { text: 'Third wheel', part: 'third_wheel', x: THIRD[0] - 3.6, y: 0.95, z: THIRD[1] },
  { text: 'Fourth wheel', part: 'fourth_wheel', x: FOURTH[0] + 3.0, y: 1.62, z: FOURTH[1] + 0.6 },
  { text: 'Escape wheel', part: 'escape_wheel', x: ESCAPE[0] + 0.6, y: 0.95, z: ESCAPE[1] + 0.4, angle: 4 },
  { text: 'Pallet fork', part: 'pallet_fork', x: FORK[0] - 0.4, y: 0.96, z: FORK[1] + 0.5, angle: 22 },
  { text: 'Train bridge', part: 'train_bridge', x: 1.6, y: 2.98, z: 8.0 },
  { text: 'Balance cock', part: 'balance_cock', x: 15.2, y: 2.95, z: -8.1 },
  { text: 'Hairspring + stud', part: 'hairspring', x: BALANCE[0] - 1.9, y: 2.26, z: BALANCE[1] - 1.2, angle: 62 },
  { text: 'Balance wheel', part: 'balance_wheel', x: BALANCE[0] - 3.6, y: 1.9, z: BALANCE[1] + 1.4 },
  { text: 'Cannon pinion', part: 'cannon_pinion', x: C_AX[0] + 0.6, y: 3.95, z: C_AX[1] + 0.6, angle: 58 },
  { text: 'Minute wheel', part: 'minute_wheel', x: MOTION[0] + 0.9, y: 3.95, z: MOTION[1] + 0.6, angle: 82 },
  { text: 'Hour wheel', part: 'hour_wheel', x: C_AX[0] - 1.3, y: 4.1, z: C_AX[1] + 0.8, angle: 132 },
  { text: 'Hour hand', part: 'hour_hand', x: C_AX[0], y: Y.handHour, z: C_AX[1] - 6.0, angle: 250 },
  { text: 'Minute hand', part: 'minute_hand', x: C_AX[0], y: Y.handMinute, z: C_AX[1] - 9.4, angle: 275 },
  { text: 'Small seconds', part: 'seconds_hand', x: FOURTH[0], y: Y.handSecond, z: FOURTH[1] - 5.5 },
  { text: 'Main plate (perlage)', part: 'main_plate', x: -11.0, y: 0.0, z: 11.4 },
];

const SVG_NS = 'http://www.w3.org/2000/svg';
const labelLayer = document.createElement('div');
labelLayer.style.position = 'fixed';
labelLayer.style.left = '0';
labelLayer.style.top = '0';
labelLayer.style.width = '100%';
labelLayer.style.height = '100%';
labelLayer.style.pointerEvents = 'none';
labelLayer.style.overflow = 'hidden';
labelLayer.style.zIndex = '5';
document.body.appendChild(labelLayer);

const labelSvg = document.createElementNS(SVG_NS, 'svg');
labelSvg.style.position = 'absolute';
labelSvg.style.left = '0';
labelSvg.style.top = '0';
labelSvg.style.width = '100%';
labelSvg.style.height = '100%';
labelSvg.style.overflow = 'visible';
labelLayer.appendChild(labelSvg);

interface LabelRT {
  def: LabelDef;
  el: HTMLDivElement;
  dot: HTMLDivElement;
  line: SVGLineElement;
  angle: number;
}
const labelRTs: LabelRT[] = [];
for (const def of labelDefs) {
  const line = document.createElementNS(SVG_NS, 'line');
  line.setAttribute('stroke', 'rgba(240, 206, 142, 0.38)');
  line.setAttribute('stroke-width', '0.8');
  labelSvg.appendChild(line);

  const dot = document.createElement('div');
  dot.style.position = 'absolute';
  dot.style.left = '0';
  dot.style.top = '0';
  dot.style.width = '5px';
  dot.style.height = '5px';
  dot.style.marginLeft = '-2.5px';
  dot.style.marginTop = '-2.5px';
  dot.style.borderRadius = '50%';
  dot.style.background = 'rgba(255, 200, 116, 0.9)';
  dot.style.boxShadow = '0 0 6px rgba(255, 170, 80, 0.8)';
  dot.style.willChange = 'transform';
  labelLayer.appendChild(dot);

  const el = document.createElement('div');
  el.textContent = def.text;
  el.style.position = 'absolute';
  el.style.left = '0';
  el.style.top = '0';
  el.style.font = '600 10px/1.2 "Helvetica Neue", Helvetica, Arial, sans-serif';
  el.style.letterSpacing = '0.07em';
  el.style.textTransform = 'uppercase';
  el.style.color = 'rgba(242, 231, 208, 0.92)';
  el.style.textShadow = '0 1px 3px rgba(0,0,0,0.95), 0 0 8px rgba(0,0,0,0.75)';
  el.style.whiteSpace = 'nowrap';
  el.style.willChange = 'left, top';
  labelLayer.appendChild(el);

  labelRTs.push({ def, el, dot, line, angle: ((def.angle ?? 0) * Math.PI) / 180 });
}

const recByName = new Map<string, { obj: THREE.Object3D; base: THREE.Vector3; exp: THREE.Vector3 }>();
for (const r of recs) recByName.set(r.obj.name, r);

const projV = new THREE.Vector3();
const projC = new THREE.Vector3();
const anchorW = new THREE.Vector3();
interface LabelItem {
  rt: LabelRT;
  sx: number;
  sy: number;
  x: number;
  y: number;
  w: number;
  h: number;
  visible: boolean;
}
const labelItems: LabelItem[] = labelRTs.map((rt) => ({ rt, sx: 0, sy: 0, x: 0, y: 0, w: 0, h: 0, visible: false }));

function updateLabels(): void {
  const W = window.innerWidth;
  const H = window.innerHeight;
  projC.set(MC.x, 1.0, MC.z).project(camera);
  const cx = (projC.x * 0.5 + 0.5) * W;
  const cy = (-projC.y * 0.5 + 0.5) * H;
  const ef = explodeFactor;

  for (const it of labelItems) {
    const rt = it.rt;
    const d = rt.def;
    anchorW.set(d.x, d.y, d.z);
    if (ef > 0.0001) {
      const rec = recByName.get(d.part);
      if (rec) anchorW.addScaledVector(rec.exp, ef);
    }
    projV.copy(anchorW).project(camera);
    if (projV.z > 1) {
      it.visible = false;
      rt.el.style.display = 'none';
      rt.dot.style.display = 'none';
      rt.line.style.display = 'none';
      continue;
    }
    const sx = (projV.x * 0.5 + 0.5) * W;
    const sy = (-projV.y * 0.5 + 0.5) * H;
    let vx = sx - cx;
    let vy = sy - cy;
    let rad = Math.hypot(vx, vy);
    if (rad < 26) {
      vx = Math.cos(rt.angle);
      vy = Math.sin(rt.angle);
      rad = 0;
    } else {
      vx /= rad;
      vy /= rad;
    }
    const outDist = Math.min(430, Math.max(rad + 95, 265));
    let lx = cx + vx * outDist;
    let ly = cy + vy * outDist;
    lx = Math.min(W - 90, Math.max(90, lx));
    ly = Math.min(H - 46, Math.max(52, ly));

    rt.el.style.display = 'block';
    const ew = rt.el.offsetWidth;
    const eh = rt.el.offsetHeight;
    it.sx = sx;
    it.sy = sy;
    it.w = ew;
    it.h = eh;
    it.visible = true;
    // place the label box just outside the leader end, on the side facing away from the anchor
    it.x = lx;
    it.y = ly;
  }

  // Collision relaxation: push overlapping label boxes apart, then clamp to the viewport.
  for (let iter = 0; iter < 110; iter++) {
    let moved = false;
    for (let i = 0; i < labelItems.length; i++) {
      const a = labelItems[i];
      if (!a.visible) continue;
      for (let j = i + 1; j < labelItems.length; j++) {
        const b = labelItems[j];
        if (!b.visible) continue;
        const dx = b.x - a.x;
        const dy = b.y - a.y;
        const ox = (a.w + b.w) * 0.5 + 20 - Math.abs(dx);
        const oy = (a.h + b.h) * 0.5 + 9 - Math.abs(dy);
        if (ox > 0 && oy > 0) {
          if (oy <= ox) {
            const dir = dy >= 0 ? 1 : -1;
            const sh = oy * 0.5 + 0.05;
            a.y -= dir * sh;
            b.y += dir * sh;
          } else {
            const dir = dx >= 0 ? 1 : -1;
            const sh = ox * 0.5 + 0.05;
            a.x -= dir * sh;
            b.x += dir * sh;
          }
          moved = true;
        }
      }
    }
    // keep every box inside the viewport (clear of the title strip at top)
    for (const it of labelItems) {
      if (!it.visible) continue;
      it.x = Math.min(W - it.w * 0.5 - 8, Math.max(it.w * 0.5 + 8, it.x));
      it.y = Math.min(H - it.h * 0.5 - 28, Math.max(it.h * 0.5 + 42, it.y));
    }
    if (!moved) break;
  }

  for (const it of labelItems) {
    const rt = it.rt;
    if (!it.visible) continue;
    rt.el.style.textAlign = 'center';
    rt.el.style.transform = 'translate(-50%, -50%)';
    rt.el.style.left = `${it.x.toFixed(1)}px`;
    rt.el.style.top = `${it.y.toFixed(1)}px`;
    rt.dot.style.display = 'block';
    rt.line.style.display = 'block';
    rt.dot.style.transform = `translate(${it.sx.toFixed(1)}px, ${it.sy.toFixed(1)}px)`;
    // leader ends on the nearest edge of the label box
    const ex = Math.min(it.x + it.w * 0.5 + 3, Math.max(it.x - it.w * 0.5 - 3, it.sx));
    const ey = Math.min(it.y + it.h * 0.5 + 3, Math.max(it.y - it.h * 0.5 - 3, it.sy));
    rt.line.setAttribute('x1', it.sx.toFixed(1));
    rt.line.setAttribute('y1', it.sy.toFixed(1));
    rt.line.setAttribute('x2', ex.toFixed(1));
    rt.line.setAttribute('y2', ey.toFixed(1));
  }
}

/* ------------------------------------------------------------------ */
/*  UI: explode button and pause button                                */
/* ------------------------------------------------------------------ */

const ui = document.createElement('div');
ui.style.position = 'fixed';
ui.style.left = '18px';
ui.style.bottom = '18px';
ui.style.display = 'flex';
ui.style.gap = '10px';
ui.style.zIndex = '10';
ui.style.font = '600 12px/1 "Helvetica Neue", Helvetica, Arial, sans-serif';
document.body.appendChild(ui);

function makeButton(label: string): HTMLButtonElement {
  const b = document.createElement('button');
  b.textContent = label;
  b.style.padding = '10px 16px';
  b.style.borderRadius = '8px';
  b.style.border = '1px solid rgba(232, 196, 120, 0.45)';
  b.style.background = 'linear-gradient(180deg, rgba(38,34,28,0.92), rgba(18,16,14,0.92))';
  b.style.color = '#f0dfb8';
  b.style.cursor = 'pointer';
  b.style.letterSpacing = '0.06em';
  b.style.font = 'inherit';
  b.style.boxShadow = '0 4px 16px rgba(0,0,0,0.55)';
  return b;
}

const explodeBtn = makeButton('Exploded view  (E)');
const pauseBtn = makeButton('Pause  (Space)');
ui.appendChild(explodeBtn);
ui.appendChild(pauseBtn);

const title = document.createElement('div');
title.textContent = 'UNITAS 6497-1  ·  17 jewels  ·  18 000 A/h';
title.style.position = 'fixed';
title.style.top = '16px';
title.style.left = '20px';
title.style.font = '600 12px/1.4 "Helvetica Neue", Helvetica, Arial, sans-serif';
title.style.letterSpacing = '0.18em';
title.style.color = 'rgba(236, 214, 165, 0.78)';
title.style.textShadow = '0 1px 3px rgba(0,0,0,0.9)';
title.style.zIndex = '10';
title.style.pointerEvents = 'none';
document.body.appendChild(title);

/* ------------------------------------------------------------------ */
/*  Explode / assemble view                                            */
/* ------------------------------------------------------------------ */

let explodeFactor = 0;
let explodeTarget = 0;
let camExplodeApplied = 0;

function clamp01(v: number): number {
  return Math.min(1, Math.max(0, v));
}

const EXPLODE_CAM_LIFT = 6.5;
const EXPLODE_DOLLY = 1.05;
function easeCameraExplode(prev: number, next: number): void {
  if (Math.abs(next - prev) < 1e-7) return;
  const dy = EXPLODE_CAM_LIFT * (next - prev);
  controls.target.y += dy;
  camera.position.y += dy;
  const ratio = (1 + EXPLODE_DOLLY * next) / (1 + EXPLODE_DOLLY * prev);
  const off = camera.position.clone().sub(controls.target).multiplyScalar(ratio);
  camera.position.copy(controls.target).add(off);
  controls.update();
  // drop the table so exploded parts never sink below it
  table.position.y = -1.14 - 32 * next;
  camExplodeApplied = next;
}

function applyExplode(f: number): void {
  const ff = clamp01(f);
  explodeFactor = ff;
  for (const r of recs) {
    r.obj.position.copy(r.base).addScaledVector(r.exp, ff);
  }
  // lift the view and dolly the camera so the exploded movement stays in frame
  easeCameraExplode(camExplodeApplied, ff);
  explodeBtn.textContent = explodeTarget > 0.5 ? 'Assembled view  (E)' : 'Exploded view  (E)';
}

function updateExplodeAnimation(dt: number): void {
  if (Math.abs(explodeFactor - explodeTarget) > 1e-5) {
    const speed = 0.95;
    const stepSize = speed * dt;
    if (explodeFactor < explodeTarget) explodeFactor = Math.min(explodeTarget, explodeFactor + stepSize);
    else explodeFactor = Math.max(explodeTarget, explodeFactor - stepSize);
    // ease near the ends
    if (Math.abs(explodeFactor - explodeTarget) < 0.02) explodeFactor = explodeTarget;
    const ff = explodeFactor;
    for (const r of recs) {
      r.obj.position.copy(r.base).addScaledVector(r.exp, ff);
    }
    easeCameraExplode(camExplodeApplied, ff);
  }
}

function toggleExplode(): void {
  explodeTarget = explodeTarget > 0.5 ? 0 : 1;
  explodeBtn.textContent = explodeTarget > 0.5 ? 'Assembled view  (E)' : 'Exploded view  (E)';
}

explodeBtn.addEventListener('click', () => toggleExplode());
pauseBtn.addEventListener('click', () => {
  watch.paused = !watch.paused;
  pauseBtn.textContent = watch.paused ? 'Resume  (Space)' : 'Pause  (Space)';
});

window.addEventListener('keydown', (ev) => {
  if (ev.repeat) return;
  if (ev.code === 'KeyE') {
    toggleExplode();
  } else if (ev.code === 'Space') {
    ev.preventDefault();
    watch.paused = !watch.paused;
    pauseBtn.textContent = watch.paused ? 'Resume  (Space)' : 'Pause  (Space)';
  }
});

/* ------------------------------------------------------------------ */
/*  Post-processing                                                    */
/* ------------------------------------------------------------------ */

const composer = new EffectComposer(renderer);
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(window.innerWidth, window.innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bokehPass = new BokehPass(scene, camera, { focus: 72, aperture: 0.00046, maxblur: 0.0062 });
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

function updateBokeh(): void {
  const mat = (bokehPass as unknown as { bokehMaterial?: { uniforms: Record<string, { value: number }> } }).bokehMaterial;
  if (!mat) return;
  const dist = camera.position.distanceTo(controls.target);
  const crisp = 1 / (1 + 1.4 * explodeFactor);
  if (mat.uniforms.focus) mat.uniforms.focus.value = dist;
  if (mat.uniforms.aperture) mat.uniforms.aperture.value = 0.00046 * (72 / Math.max(24, dist)) * crisp;
  if (mat.uniforms.maxblur) mat.uniforms.maxblur.value = 0.0062 * crisp;
}

/* ------------------------------------------------------------------ */
/*  Public API                                                         */
/* ------------------------------------------------------------------ */

const watch = {
  parts: parts as THREE.Object3D[],
  paused: false,
  reset(): void {
    simT = 0;
    applyState();
  },
  step(dt: number): void {
    if (typeof dt === 'number' && Number.isFinite(dt) && dt > 0) {
      simT += dt;
      applyState();
    }
  },
  state(): WatchState {
    return computeState(simT);
  },
  explode(f: number): void {
    const ff = clamp01(Number.isFinite(f) ? f : 0);
    explodeTarget = ff;
    explodeFactor = ff;
    for (const rec of recs) {
      rec.obj.position.copy(rec.base).addScaledVector(rec.exp, ff);
    }
    easeCameraExplode(camExplodeApplied, ff);
    explodeBtn.textContent = explodeTarget > 0.5 ? 'Assembled view  (E)' : 'Exploded view  (E)';
  },
  toggleExplode,
  get exploded(): number {
    return explodeFactor;
  },
};

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__controls = controls;
(window as any).__watch = watch;

/* ------------------------------------------------------------------ */
/*  Resize and render loop                                             */
/* ------------------------------------------------------------------ */

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
}
window.addEventListener('resize', onResize);

applyState();
applyExplode(0);
camExplodeApplied = 0;

let lastTime = performance.now();
let framesRendered = 0;

renderer.setAnimationLoop((now: number) => {
  const rawDt = Math.min(Math.max((now - lastTime) / 1000, 0), 0.1);
  lastTime = now;

  if (!watch.paused) {
    watch.step(Math.min(rawDt, 1 / 30));
  }
  updateExplodeAnimation(rawDt);
  applyState();
  updateLabels();
  controls.update();
  updateBokeh();

  composer.render();

  if (framesRendered === 0) {
    (window as any).__ready = true;
  }
  framesRendered++;
});

```