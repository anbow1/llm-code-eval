```ts
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

type TrailPoint = { x: number; y: number; z: number };

type RocketState = {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
};

type RocketSim = {
  t: number;
  alt: number;
  x: number;
  vx: number;
  vy: number;
  acc: number;
  pitch: number;
  paused: boolean;
  trail: TrailPoint[];
  trailAges: number[];
  speedChoice: number | null;
  reset(): void;
  step(dt: number): void;
  state(): RocketState;
};

const G0 = 9.81;
const EARTH_RADIUS = 6_371_000;
const LIFTOFF_MASS = 550_000;
const DRY_MASS = 220_000;
const BURN_TIME = 200;
const BASE_THRUST = 1.3 * LIFTOFF_MASS * G0;
const SUBSTEP = 0.02;

function massAt(t: number): number {
  if (t < BURN_TIME) {
    return LIFTOFF_MASS - (LIFTOFF_MASS - DRY_MASS) * (t / BURN_TIME);
  }
  return DRY_MASS;
}

function thrustAt(t: number, mass: number): number {
  if (t >= BURN_TIME) return 0;
  return Math.min(BASE_THRUST, 3 * mass * G0);
}

function gravityAt(alt: number): number {
  const r = EARTH_RADIUS / (EARTH_RADIUS + Math.max(0, alt));
  return G0 * r * r;
}

function pitchAt(t: number): number {
  if (t <= 10) return 0;
  if (t <= 150) {
    const u = (t - 10) / 140;
    const s = u * u * (3 - 2 * u);
    return 0.5 * s;
  }
  const u = Math.min((t - 150) / 250, 1);
  const s = u * u * (3 - 2 * u);
  return 0.5 + 0.25 * s;
}

function playbackSpeed(sim: RocketSim): number {
  if (sim.speedChoice !== null) return sim.speedChoice;
  return sim.t < 10 ? 1 : 10;
}

const rocketSim: RocketSim = {
  t: 0,
  alt: 0,
  x: 0,
  vx: 0,
  vy: 0,
  acc: 0,
  pitch: 0,
  paused: false,
  trail: [] as TrailPoint[],
  trailAges: [] as number[],
  speedChoice: null,

  reset(): void {
    this.t = 0;
    this.alt = 0;
    this.x = 0;
    this.vx = 0;
    this.vy = 0;
    this.pitch = 0;
    this.speedChoice = null;
    this.trail.length = 0;
    this.trailAges.length = 0;

    const m = massAt(0);
    const thrust = thrustAt(0, m);
    const g = gravityAt(0);
    this.acc = thrust / m - g;
    this.paused = false;

    resetVisualState();
  },

  step(dt: number): void {
    const total = Math.max(0, dt);
    let remaining = total;

    while (remaining > 1e-9) {
      const sub = Math.min(remaining, SUBSTEP);
      const tMid = this.t + sub * 0.5;
      const p = pitchAt(tMid);
      const m = massAt(tMid);
      const thrust = thrustAt(tMid, m);
      const g = gravityAt(this.alt);

      const ay = (thrust / m) * Math.cos(p) - g;
      const ax = (thrust / m) * Math.sin(p);

      this.vx += ax * sub;
      this.vy += ay * sub;
      this.x += this.vx * sub;
      this.alt += this.vy * sub;

      if (this.alt < 0) {
        this.alt = 0;
        if (this.vy < 0) this.vy = 0;
      }

      this.t += sub;
      this.pitch = p;
      this.acc = ay;
      remaining -= sub;
    }

    this.trail.push({ x: this.x, y: this.alt, z: 0 });
    this.trailAges.push(this.t);
  },

  state(): RocketState {
    return {
      t: this.t,
      alt: this.alt,
      vel: this.vy,
      acc: this.acc,
      pitch: this.pitch,
      speed: playbackSpeed(this),
    };
  },
};

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

const camera = new THREE.PerspectiveCamera(
  55,
  window.innerWidth / window.innerHeight,
  0.5,
  20_000_000
);
camera.position.set(-45, 4, -60);
camera.lookAt(0, 35, 0);

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));

const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  1.15,
  0.55,
  0.78
);
composer.addPass(bloomPass);
composer.addPass(new OutputPass());

const softTexture = makeSoftTexture();
const concreteTexture = makeConcreteTexture();
const groundTexture = makeGroundTexture();
const bodyTexture = makeRocketBodyTexture();

const sunDirection = new THREE.Vector3(300, 500, 150).normalize();

// -----------------------------------------------------------------------------
// Lighting
// -----------------------------------------------------------------------------

const hemi = new THREE.HemisphereLight(0xbcd9ff, 0x44603a, 0.8);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff1dc, 4.0);
sun.position.set(300, 500, 150);
sun.target.position.set(0, 0, 0);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -140;
sun.shadow.camera.right = 140;
sun.shadow.camera.top = 140;
sun.shadow.camera.bottom = -140;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 1500;
sun.shadow.bias = -0.0005;
scene.add(sun);
scene.add(sun.target);

const flameLight = new THREE.PointLight(0xffaa44, 0, 400, 2);
flameLight.position.set(0, 2, 0);
scene.add(flameLight);

// -----------------------------------------------------------------------------
// Sky and stars
// -----------------------------------------------------------------------------

const skyGeometry = new THREE.SphereGeometry(5_000_000, 64, 32);

const skyMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uSunDirection: { value: sunDirection },
    uAltitude: { value: 0 },
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDirection;
    uniform float uAltitude;
    varying vec3 vDir;

    void main() {
      float high = smoothstep(0.0, 100000.0, uAltitude);

      float horizon = pow(1.0 - max(vDir.y, 0.0), 3.2);
      vec3 groundZenith = vec3(0.10, 0.27, 0.58);
      vec3 groundHorizon = vec3(0.68, 0.77, 0.85);
      vec3 space = vec3(0.000, 0.001, 0.004);

      vec3 col = mix(groundZenith, groundHorizon, horizon);
      col = mix(col, space, high);

      vec3 sunDir = normalize(uSunDirection);
      float sunDot = max(dot(normalize(vDir), sunDir), 0.0);

      float halo = pow(sunDot, 8.0) * 0.18 + pow(sunDot, 160.0) * 0.55;
      float disk = smoothstep(0.9994, 0.9999, sunDot);

      vec3 sunColor = vec3(1.0, 0.86, 0.62);
      col += sunColor * (halo + disk * 2.2) * (1.0 - high * 0.55);

      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
  side: THREE.BackSide,
  depthWrite: false,
});

const skyMesh = new THREE.Mesh(skyGeometry, skyMaterial);
skyMesh.renderOrder = -1000;
skyMesh.frustumCulled = false;
scene.add(skyMesh);

const starGeometry = new THREE.BufferGeometry();
const starCount = 2600;
const starPositions = new Float32Array(starCount * 3);
const starColors = new Float32Array(starCount * 3);
const starRadius = 4_000_000;

for (let i = 0; i < starCount; i++) {
  const u = Math.random();
  const v = Math.random();
  const theta = 2 * Math.PI * u;
  const phi = Math.acos(2 * v - 1);
  const r = starRadius;

  starPositions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
  starPositions[i * 3 + 1] = r * Math.cos(phi);
  starPositions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);

  const tint = Math.random();
  const b = 0.7 + Math.random() * 0.6;
  if (tint < 0.2) {
    starColors[i * 3] = b * 1.0;
    starColors[i * 3 + 1] = b * 0.82;
    starColors[i * 3 + 2] = b * 0.62;
  } else if (tint < 0.45) {
    starColors[i * 3] = b * 0.72;
    starColors[i * 3 + 1] = b * 0.84;
    starColors[i * 3 + 2] = b * 1.0;
  } else {
    starColors[i * 3] = b;
    starColors[i * 3 + 1] = b;
    starColors[i * 3 + 2] = b;
  }
}

starGeometry.setAttribute(
  'position',
  new THREE.BufferAttribute(starPositions, 3)
);
starGeometry.setAttribute('color', new THREE.BufferAttribute(starColors, 3));

const starMaterial = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 1.35,
  sizeAttenuation: false,
  vertexColors: true,
  transparent: true,
  opacity: 0,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  fog: false,
});

const stars = new THREE.Points(starGeometry, starMaterial);
stars.renderOrder = -999;
stars.frustumCulled = false;
scene.add(stars);

// -----------------------------------------------------------------------------
// Ground, coast, ocean, roads, buildings
// -----------------------------------------------------------------------------

const groundMaterial = new THREE.MeshStandardMaterial({
  map: groundTexture,
  color: 0x87976a,
  roughness: 0.95,
  metalness: 0.0,
});

const land = new THREE.Mesh(
  new THREE.PlaneGeometry(60_000, 40_000),
  groundMaterial
);
land.rotation.x = -Math.PI / 2;
land.position.set(0, -0.6, -15_000);
land.receiveShadow = true;
scene.add(land);

const beach = new THREE.Mesh(
  new THREE.PlaneGeometry(200_000, 80),
  new THREE.MeshStandardMaterial({
    color: 0xd7c79f,
    roughness: 0.9,
  })
);
beach.rotation.x = -Math.PI / 2;
beach.position.set(0, -0.54, 4_950);
scene.add(beach);

const oceanMaterial = new THREE.MeshStandardMaterial({
  color: 0x194d68,
  roughness: 0.22,
  metalness: 0.18,
});
const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(240_000, 240_000),
  oceanMaterial
);
ocean.rotation.x = -Math.PI / 2;
ocean.position.set(0, -0.8, 125_000);
scene.add(ocean);

const roadMaterial = new THREE.MeshStandardMaterial({
  color: 0x3b3d3f,
  roughness: 0.9,
});
const roadStripesMaterial = new THREE.MeshStandardMaterial({
  color: 0xb9b7a6,
  roughness: 0.8,
});

function addRoad(
  width: number,
  length: number,
  x: number,
  z: number,
  rot: number
): void {
  const road = new THREE.Mesh(
    new THREE.PlaneGeometry(length, width),
    roadMaterial
  );
  road.rotation.x = -Math.PI / 2;
  road.rotation.z = rot;
  road.position.set(x, -0.57, z);
  scene.add(road);
}

addRoad(28, 7_000, -90, -3_000, 0);
addRoad(24, 6_000, 0, -1_000, Math.PI / 2);

for (let i = 0; i < 18; i++) {
  const w = 6 + Math.random() * 18;
  const d = 8 + Math.random() * 24;
  const h = 3 + Math.random() * 10;
  const bx = (Math.random() - 0.5) * 1_600;
  const bz = -150 - Math.random() * 2_500;

  if (Math.hypot(bx, bz) < 90) continue;

  const building = new THREE.Mesh(
    new THREE.BoxGeometry(w, h, d),
    new THREE.MeshStandardMaterial({
      color: new THREE.Color().setHSL(
        0.10 + Math.random() * 0.04,
        0.05 + Math.random() * 0.08,
        0.55 + Math.random() * 0.25
      ),
      roughness: 0.8,
      metalness: 0.05,
    })
  );
  building.position.set(bx, -0.6 + h / 2, bz);
  building.castShadow = true;
  building.receiveShadow = true;
  scene.add(building);
}

// Low scrub vegetation.
const bushCount = 900;
const bushGeometry = new THREE.DodecahedronGeometry(2.3, 0);
const bushMaterial = new THREE.MeshStandardMaterial({
  color: 0x49613a,
  roughness: 1.0,
  metalness: 0.0,
});
const bushes = new THREE.InstancedMesh(bushGeometry, bushMaterial, bushCount);

const dummy = new THREE.Object3D();
let placed = 0;
while (placed < bushCount) {
  const x = (Math.random() - 0.5) * 7_500;
  const z = -6_000 + Math.random() * 5_000;
  if (Math.hypot(x, z) < 90) continue;
  const s = 0.45 + Math.random() * 1.8;
  dummy.position.set(x, -0.6 + s * 1.1, z);
  dummy.scale.set(s, s * 0.6 + 0.2, s);
  dummy.rotation.set(0, Math.random() * Math.PI, 0);
  dummy.updateMatrix();
  bushes.setMatrixAt(placed, dummy.matrix);
  placed++;
}
bushes.instanceMatrix.needsUpdate = true;
scene.add(bushes);

// -----------------------------------------------------------------------------
// Pad, flame trench, launch tower, lightning masts
// -----------------------------------------------------------------------------

const padMaterial = new THREE.MeshStandardMaterial({
  map: concreteTexture,
  color: 0xb8b5ad,
  roughness: 0.92,
  metalness: 0.0,
});

const pad = new THREE.Mesh(
  new THREE.BoxGeometry(70, 2, 70),
  padMaterial
);
pad.position.set(0, -1, 0);
pad.receiveShadow = true;
pad.castShadow = true;
scene.add(pad);

const trenchMaterial = new THREE.MeshStandardMaterial({
  color: 0x151515,
  roughness: 0.85,
  metalness: 0.1,
});

for (const side of [-1, 1]) {
  const trench = new THREE.Mesh(
    new THREE.PlaneGeometry(8, 52),
    trenchMaterial
  );
  trench.rotation.x = -Math.PI / 2;
  trench.position.set(side * 12, 0.035, 0);
  trench.receiveShadow = true;
  scene.add(trench);
}

const metalMaterial = new THREE.MeshStandardMaterial({
  color: 0x76797a,
  roughness: 0.55,
  metalness: 0.75,
});

const darkMetalMaterial = new THREE.MeshStandardMaterial({
  color: 0x303336,
  roughness: 0.5,
  metalness: 0.85,
});

function addBeam(
  parent: THREE.Object3D,
  a: THREE.Vector3,
  b: THREE.Vector3,
  thickness: number,
  material: THREE.Material
): void {
  const direction = new THREE.Vector3().subVectors(b, a);
  const length = direction.length();
  if (length < 0.001) return;

  const geometry = new THREE.BoxGeometry(thickness, length, thickness);
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    direction.normalize()
  );
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}

function createTower(): THREE.Group {
  const group = new THREE.Group();
  group.position.set(-17, 0, 0);

  const half = 5.5;
  const height = 82;
  const levels = 10;
  const thickness = 0.45;

  const corners = [
    new THREE.Vector3(-half, 0, -half),
    new THREE.Vector3(half, 0, -half),
    new THREE.Vector3(half, 0, half),
    new THREE.Vector3(-half, 0, half),
  ];

  for (const c of corners) {
    addBeam(
      group,
      c,
      new THREE.Vector3(c.x, height, c.z),
      thickness,
      metalMaterial
    );
  }

  for (let l = 1; l <= levels; l++) {
    const y = (height * l) / levels;
    const prevY = (height * (l - 1)) / levels;

    addBeam(
      group,
      new THREE.Vector3(-half, y, -half),
      new THREE.Vector3(half, y, -half),
      thickness * 0.7,
      metalMaterial
    );
    addBeam(
      group,
      new THREE.Vector3(half, y, half),
      new THREE.Vector3(-half, y, half),
      thickness * 0.7,
      metalMaterial
    );
    addBeam(
      group,
      new THREE.Vector3(-half, y, -half),
      new THREE.Vector3(-half, y, half),
      thickness * 0.7,
      metalMaterial
    );
    addBeam(
      group,
      new THREE.Vector3(half, y, -half),
      new THREE.Vector3(half, y, half),
      thickness * 0.7,
      metalMaterial
    );

    if (l > 1) {
      addBeam(
        group,
        new THREE.Vector3(-half, prevY, -half),
        new THREE.Vector3(half, y, -half),
        thickness * 0.55,
        metalMaterial
      );
      addBeam(
        group,
        new THREE.Vector3(half, prevY, half),
        new THREE.Vector3(-half, y, half),
        thickness * 0.55,
        metalMaterial
      );
      addBeam(
        group,
        new THREE.Vector3(-half, prevY, half),
        new THREE.Vector3(-half, y, -half),
        thickness * 0.55,
        metalMaterial
      );
    }
  }

  // Umbilical arms reaching toward the rocket.
  for (const y of [26, 43, 58]) {
    addBeam(
      group,
      new THREE.Vector3(half, y, 0),
      new THREE.Vector3(half + 12, y, 0),
      0.75,
      darkMetalMaterial
    );
    addBeam(
      group,
      new THREE.Vector3(half + 12, y, 0),
      new THREE.Vector3(half + 12, y - 2.5, 0),
      0.35,
      metalMaterial
    );
  }

  return group;
}

scene.add(createTower());

function createLightningMast(x: number, z: number): THREE.Group {
  const group = new THREE.Group();
  group.position.set(x, -0.6, z);

  const half = 2.0;
  const height = 100;
  const levels = 7;
  const thickness = 0.28;

  const corners = [
    new THREE.Vector3(-half, 0, -half),
    new THREE.Vector3(half, 0, -half),
    new THREE.Vector3(half, 0, half),
    new THREE.Vector3(-half, 0, half),
  ];

  for (const c of corners) {
    addBeam(
      group,
      c,
      new THREE.Vector3(c.x, height, c.z),
      thickness,
      metalMaterial
    );
  }

  for (let l = 1; l <= levels; l++) {
    const y = (height * l) / levels;
    const prevY = (height * (l - 1)) / levels;

    addBeam(
      group,
      new THREE.Vector3(-half, y, -half),
      new THREE.Vector3(half, y, -half),
      thickness * 0.6,
      metalMaterial
    );
    addBeam(
      group,
      new THREE.Vector3(half, y, half),
      new THREE.Vector3(-half, y, half),
      thickness * 0.6,
      metalMaterial
    );
    addBeam(
      group,
      new THREE.Vector3(-half, prevY, -half),
      new THREE.Vector3(half, y, half),
      thickness * 0.5,
      metalMaterial
    );
  }

  const rod = new THREE.Mesh(
    new THREE.CylinderGeometry(0.1, 0.35, 18, 8),
    metalMaterial
  );
  rod.position.set(0, height + 9, 0);
  rod.castShadow = true;
  group.add(rod);

  return group;
}

for (const sx of [-1, 1]) {
  for (const sz of [-1, 1]) {
    scene.add(createLightningMast(sx * 53, sz * 53));
  }
}

// -----------------------------------------------------------------------------
// Rocket
// -----------------------------------------------------------------------------

const rocketGroup = new THREE.Group();
scene.add(rocketGroup);

const whiteBodyMaterial = new THREE.MeshStandardMaterial({
  map: bodyTexture,
  color: 0xf7f7f3,
  roughness: 0.38,
  metalness: 0.05,
});

const whitePlainMaterial = new THREE.MeshStandardMaterial({
  color: 0xf3f3ef,
  roughness: 0.36,
  metalness: 0.03,
});

const darkBandMaterial = new THREE.MeshStandardMaterial({
  color: 0x232529,
  roughness: 0.5,
  metalness: 0.35,
});

const engineMaterial = new THREE.MeshStandardMaterial({
  color: 0x5d5d5a,
  roughness: 0.48,
  metalness: 0.55,
});

const nozzleMaterial = new THREE.MeshStandardMaterial({
  color: 0x17191c,
  roughness: 0.35,
  metalness: 0.9,
  side: THREE.DoubleSide,
});

function addRocketMesh(
  geometry: THREE.BufferGeometry,
  material: THREE.Material,
  y: number
): THREE.Mesh {
  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.y = y;
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  rocketGroup.add(mesh);
  return mesh;
}

// Engine section: y 2 to 7
addRocketMesh(
  new THREE.CylinderGeometry(1.9, 1.9, 5, 32, 1, true),
  engineMaterial,
  4.5
);

// First stage: y 7 to 47
addRocketMesh(
  new THREE.CylinderGeometry(1.85, 1.85, 40, 40, 1, true),
  whiteBodyMaterial,
  27
);

// Dark interstage: y 47 to 52
addRocketMesh(
  new THREE.CylinderGeometry(1.86, 1.86, 5, 32, 1, true),
  darkBandMaterial,
  49.5
);

// Upper stage: y 52 to 64
addRocketMesh(
  new THREE.CylinderGeometry(1.85, 1.85, 12, 32, 1, true),
  whitePlainMaterial,
  58
);

// Ogive nose fairing: y 64 to 70
const noseProfile: THREE.Vector2[] = [];
for (let i = 0; i <= 24; i++) {
  const u = i / 24;
  const y = u * 6;
  const r = 1.85 * Math.pow(1 - u, 0.72);
  noseProfile.push(new THREE.Vector2(Math.max(0.04, r), y));
}
const noseGeometry = new THREE.LatheGeometry(noseProfile, 40);
addRocketMesh(noseGeometry, whitePlainMaterial, 64);

// Engine nozzles: 1 center + 8 around.
const nozzleGeometry = new THREE.CylinderGeometry(
  0.23,
  0.46,
  2.0,
  18,
  1,
  true
);

const centerNozzle = new THREE.Mesh(nozzleGeometry, nozzleMaterial);
centerNozzle.position.y = 1.0;
centerNozzle.castShadow = true;
rocketGroup.add(centerNozzle);

for (let i = 0; i < 8; i++) {
  const angle = (i / 8) * Math.PI * 2;
  const nozzle = new THREE.Mesh(nozzleGeometry, nozzleMaterial);
  nozzle.position.set(
    Math.cos(angle) * 1.15,
    1.0,
    Math.sin(angle) * 1.15
  );
  nozzle.castShadow = true;
  rocketGroup.add(nozzle);
}

// A thin dark band near the base.
addRocketMesh(
  new THREE.CylinderGeometry(1.88, 1.88, 1.2, 32, 1, true),
  darkBandMaterial,
  8.0
);

rocketGroup.position.set(0, 0, 0);

// -----------------------------------------------------------------------------
// Trail / contrail
// -----------------------------------------------------------------------------

const MAX_TRAIL_POINTS = 30_000;
const trailPositions = new Float32Array(MAX_TRAIL_POINTS * 3);
const trailGeometry = new THREE.BufferGeometry();
const trailPositionAttribute = new THREE.BufferAttribute(trailPositions, 3);
trailPositionAttribute.setUsage(THREE.DynamicDrawUsage);
trailGeometry.setAttribute('position', trailPositionAttribute);
trailGeometry.setDrawRange(0, 0);

const trailLine = new THREE.Line(
  trailGeometry,
  new THREE.LineBasicMaterial({
    color: 0xdde7ff,
    transparent: true,
    opacity: 0.38,
    depthWrite: false,
  })
);
trailLine.frustumCulled = false;
scene.add(trailLine);

const trailPuffs = new THREE.Points(
  trailGeometry,
  new THREE.PointsMaterial({
    color: 0xffffff,
    size: 11,
    map: softTexture,
    transparent: true,
    opacity: 0.16,
    depthWrite: false,
    sizeAttenuation: true,
    alphaTest: 0.01,
  })
);
trailPuffs.frustumCulled = false;
scene.add(trailPuffs);

// -----------------------------------------------------------------------------
// Smoke particles
// -----------------------------------------------------------------------------

type SmokeParticle = {
  x: number;
  y: number;
  z: number;
  vx: number;
  vy: number;
  vz: number;
  age: number;
  life: number;
  startSize: number;
  size: number;
  alpha: number;
};

const SMOKE_CAPACITY = 800;
let smokeParticles: SmokeParticle[] = [];
let smokeSpawnAccumulator = 0;
let initialSmokeSpawned = false;

const smokePositions = new Float32Array(SMOKE_CAPACITY * 3);
const smokeSizes = new Float32Array(SMOKE_CAPACITY);
const smokeAlphas = new Float32Array(SMOKE_CAPACITY);

const smokeGeometry = new THREE.BufferGeometry();
const smokePositionAttribute = new THREE.BufferAttribute(smokePositions, 3);
const smokeSizeAttribute = new THREE.BufferAttribute(smokeSizes, 1);
const smokeAlphaAttribute = new THREE.BufferAttribute(smokeAlphas, 1);
smokePositionAttribute.setUsage(THREE.DynamicDrawUsage);
smokeSizeAttribute.setUsage(THREE.DynamicDrawUsage);
smokeAlphaAttribute.setUsage(THREE.DynamicDrawUsage);

smokeGeometry.setAttribute('position', smokePositionAttribute);
smokeGeometry.setAttribute('aSize', smokeSizeAttribute);
smokeGeometry.setAttribute('aAlpha', smokeAlphaAttribute);
smokeGeometry.setDrawRange(0, 0);

function makeParticleMaterial(
  uniformColor: THREE.Color,
  additive: boolean
): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: {
      uPixelScale: { value: 1 },
      uColor: { value: uniformColor },
    },
    vertexShader: `
      attribute float aSize;
      attribute float aAlpha;
      varying float vAlpha;
      uniform float uPixelScale;

      void main() {
        vAlpha = aAlpha;
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = clamp(
          aSize * uPixelScale / max(1.0, -mvPosition.z),
          1.0,
          1024.0
        );
        gl_Position = projectionMatrix * mvPosition;
      }
    `,
    fragmentShader: `
      uniform vec3 uColor;
      varying float vAlpha;

      void main() {
        float d = length(gl_PointCoord - vec2(0.5));
        float a = (1.0 - smoothstep(0.0, 0.5, d)) * vAlpha;
        if (a < 0.01) discard;
        gl_FragColor = vec4(uColor, a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
    transparent: true,
    depthWrite: false,
    blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
  });
}

const smokeMaterial = makeParticleMaterial(
  new THREE.Color(0.85, 0.87, 0.90),
  false
);

const smokePoints = new THREE.Points(smokeGeometry, smokeMaterial);
smokePoints.frustumCulled = false;
smokePoints.renderOrder = 5;
scene.add(smokePoints);

// -----------------------------------------------------------------------------
// Exhaust plume
// -----------------------------------------------------------------------------

const PLUME_CAPACITY = 260;
const plumePositions = new Float32Array(PLUME_CAPACITY * 3);
const plumeSizes = new Float32Array(PLUME_CAPACITY);
const plumeAlphas = new Float32Array(PLUME_CAPACITY);
const plumeColors = new Float32Array(PLUME_CAPACITY * 3);

const plumeGeometry = new THREE.BufferGeometry();
const plumePositionAttribute = new THREE.BufferAttribute(plumePositions, 3);
const plumeSizeAttribute = new THREE.BufferAttribute(plumeSizes, 1);
const plumeAlphaAttribute = new THREE.BufferAttribute(plumeAlphas, 1);
const plumeColorAttribute = new THREE.BufferAttribute(plumeColors, 3);

plumePositionAttribute.setUsage(THREE.DynamicDrawUsage);
plumeSizeAttribute.setUsage(THREE.DynamicDrawUsage);
plumeAlphaAttribute.setUsage(THREE.DynamicDrawUsage);
plumeColorAttribute.setUsage(THREE.DynamicDrawUsage);

plumeGeometry.setAttribute('position', plumePositionAttribute);
plumeGeometry.setAttribute('aSize', plumeSizeAttribute);
plumeGeometry.setAttribute('aAlpha', plumeAlphaAttribute);
plumeGeometry.setAttribute('aColor', plumeColorAttribute);
plumeGeometry.setDrawRange(0, 0);

const plumeMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uPixelScale: { value: 1 },
  },
  vertexShader: `
    attribute float aSize;
    attribute float aAlpha;
    attribute vec3 aColor;
    uniform float uPixelScale;

    varying float vAlpha;
    varying vec3 vColor;

    void main() {
      vAlpha = aAlpha;
      vColor = aColor;
      vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
      gl_PointSize = clamp(
        aSize * uPixelScale / max(1.0, -mvPosition.z),
        1.0,
        1024.0
      );
      gl_Position = projectionMatrix * mvPosition;
    }
  `,
  fragmentShader: `
    varying float vAlpha;
    varying vec3 vColor;

    void main() {
      float d = length(gl_PointCoord - vec2(0.5));
      float a = (1.0 - smoothstep(0.0, 0.5, d)) * vAlpha;
      if (a < 0.01) discard;
      gl_FragColor = vec4(vColor * a, a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
});

const plume = new THREE.Points(plumeGeometry, plumeMaterial);
plume.frustumCulled = false;
plume.renderOrder = 6;
scene.add(plume);

// -----------------------------------------------------------------------------
// Overlay
// -----------------------------------------------------------------------------

const overlay = document.createElement('div');
overlay.style.cssText = `
  position: fixed;
  left: 12px;
  top: 12px;
  z-index: 10;
  color: #e9eef5;
  background: rgba(5, 8, 12, 0.58);
  border: 1px solid rgba(150, 180, 210, 0.28);
  border-radius: 8px;
  padding: 9px 12px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 12px;
  line-height: 1.45;
  text-shadow: 0 1px 2px rgba(0,0,0,0.8);
  pointer-events: auto;
`;
document.body.appendChild(overlay);

const telemetryEl = document.createElement('div');
telemetryEl.style.cssText = 'white-space: nowrap; margin-bottom: 7px;';
overlay.appendChild(telemetryEl);

const speedEl = document.createElement('div');
speedEl.style.cssText = 'white-space: nowrap; margin-bottom: 7px;';
overlay.appendChild(speedEl);

const buttonsEl = document.createElement('div');
buttonsEl.style.cssText = 'display: flex; gap: 5px;';
overlay.appendChild(buttonsEl);

function createSpeedButton(label: string, value: number): HTMLButtonElement {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = label;
  button.style.cssText = `
    color: #e9eef5;
    background: rgba(85, 110, 135, 0.45);
    border: 1px solid rgba(170, 195, 220, 0.35);
    border-radius: 4px;
    padding: 2px 7px;
    font-family: inherit;
    font-size: 11px;
    cursor: pointer;
  `;
  button.addEventListener('click', () => {
    rocketSim.speedChoice = value;
    button.blur();
  });
  buttonsEl.appendChild(button);
  return button;
}

createSpeedButton('x1', 1);
createSpeedButton('x10', 10);
createSpeedButton('x30', 30);

// -----------------------------------------------------------------------------
// Procedural textures
// -----------------------------------------------------------------------------

function makeSoftTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 64;
  canvas.height = 64;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');

  const gradient = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  gradient.addColorStop(0.0, 'rgba(255,255,255,1)');
  gradient.addColorStop(0.35, 'rgba(255,255,255,0.65)');
  gradient.addColorStop(0.7, 'rgba(255,255,255,0.22)');
  gradient.addColorStop(1.0, 'rgba(255,255,255,0)');

  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 64, 64);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}

function makeConcreteTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 512;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');

  ctx.fillStyle = '#a6a49d';
  ctx.fillRect(0, 0, 512, 512);

  for (let i = 0; i < 2600; i++) {
    const g = 120 + Math.floor(Math.random() * 70);
    const a = 0.04 + Math.random() * 0.16;
    ctx.fillStyle = `rgba(${g},${g},${g},${a})`;
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    const s = 1 + Math.random() * 5;
    ctx.fillRect(x, y, s, s);
  }

  ctx.strokeStyle = 'rgba(45,45,45,0.26)';
  ctx.lineWidth = 1;
  for (let i = 0; i < 28; i++) {
    ctx.beginPath();
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    ctx.moveTo(x, y);
    ctx.lineTo(
      x + (Math.random() - 0.5) * 140,
      y + (Math.random() - 0.5) * 140
    );
    ctx.stroke();
  }

  ctx.strokeStyle = 'rgba(210,210,205,0.12)';
  for (let i = 0; i < 18; i++) {
    const x = Math.random() * 512;
    const y = Math.random() * 512;
    ctx.strokeRect(x, y, 20 + Math.random() * 80, 20 + Math.random() * 80);
  }

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(5, 5);
  texture.needsUpdate = true;
  return texture;
}

function makeGroundTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');

  ctx.fillStyle = '#76855a';
  ctx.fillRect(0, 0, 1024, 1024);

  for (let i = 0; i < 9000; i++) {
    const hue = 70 + Math.random() * 45;
    const sat = 15 + Math.random() * 35;
    const light = 20 + Math.random() * 28;
    ctx.fillStyle = `hsla(${hue},${sat}%,${light}%,${0.08 + Math.random() * 0.28})`;
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    const r = 2 + Math.random() * 20;
    ctx.beginPath();
    ctx.ellipse(x, y, r, r * (0.4 + Math.random()), Math.random(), 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = 0; i < 500; i++) {
    ctx.fillStyle = `rgba(120,105,70,${0.04 + Math.random() * 0.14})`;
    const x = Math.random() * 1024;
    const y = Math.random() * 1024;
    ctx.fillRect(x, y, 1 + Math.random() * 8, 1 + Math.random() * 8);
  }

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(50, 35);
  texture.needsUpdate = true;
  return texture;
}

function makeRocketBodyTexture(): THREE.CanvasTexture {
  const canvas = document.createElement('canvas');
  canvas.width = 2048;
  canvas.height = 1024;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('2D context unavailable');

  ctx.fillStyle = '#f8f8f4';
  ctx.fillRect(0, 0, 2048, 1024);

  // Slight panel seams and weathering.
  ctx.strokeStyle = 'rgba(180,180,176,0.28)';
  ctx.lineWidth = 2;
  for (let i = 0; i < 12; i++) {
    const y = Math.random() * 1024;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(2048, y);
    ctx.stroke();
  }

  // US flag.
  const fx = 780;
  const fy = 250;
  const fw = 230;
  const fh = 130;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(fx, fy, fw, fh);

  ctx.save();
  ctx.beginPath();
  ctx.rect(fx, fy, fw, fh);
  ctx.clip();

  for (let i = 0; i < 13; i++) {
    ctx.fillStyle = i % 2 === 0 ? '#a82430' : '#f8f8f4';
    ctx.fillRect(fx, fy + (fh * i) / 13, fw, fh / 13 + 1);
  }

  ctx.fillStyle = '#263b73';
  ctx.fillRect(fx, fy, fw * 0.42, fh * 0.54);

  ctx.fillStyle = '#f8f8f4';
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 6; c++) {
      const sx = fx + 10 + c * 15;
      const sy = fy + 8 + r * 13;
      ctx.beginPath();
      ctx.arc(sx, sy, 2.1, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();

  // Vertical lettering along the body.
  ctx.save();
  ctx.translate(350, 820);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = '#181a1c';
  ctx.font = 'bold 92px sans-serif';
  ctx.fillText('SPACEX', 0, 0);
  ctx.font = 'bold 42px sans-serif';
  ctx.fillStyle = '#3a3c3e';
  ctx.fillText('FALCON 9', 0, 54);
  ctx.restore();

  // Dark access panels / markings.
  ctx.fillStyle = '#2b2d30';
  ctx.fillRect(1200, 500, 170, 24);
  ctx.fillRect(1200, 540, 110, 12);

  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.ClampToEdgeWrapping;
  texture.repeat.set(1, 1);
  texture.needsUpdate = true;
  return texture;
}

// -----------------------------------------------------------------------------
// Visual state helpers
// -----------------------------------------------------------------------------

let smokeInitialized = false;

function resetVisualState(): void {
  smokeParticles.length = 0;
  smokeSpawnAccumulator = 0;
  initialSmokeSpawned = false;
  smokeInitialized = false;

  smokeGeometry.setDrawRange(0, 0);
  plumeGeometry.setDrawRange(0, 0);

  rocketGroup.position.set(0, 0, 0);
  rocketGroup.rotation.set(0, 0, 0);
  flameLight.intensity = 0;
  flameLight.position.set(0, 2, 0);

  trailGeometry.setDrawRange(0, 0);
}

function setPointScaleUniforms(): void {
  const drawingHeight = renderer.domElement.height;
  const fovRadians = THREE.MathUtils.degToRad(camera.fov);
  const scale = drawingHeight / (2 * Math.tan(fovRadians * 0.5));
  smokeMaterial.uniforms.uPixelScale.value = scale;
  plumeMaterial.uniforms.uPixelScale.value = scale;
}

setPointScaleUniforms();

// -----------------------------------------------------------------------------
// Smoke simulation
// -----------------------------------------------------------------------------

function spawnSmokeParticle(): void {
  if (smokeParticles.length >= SMOKE_CAPACITY) return;

  const side = Math.random() < 0.5 ? -1 : 1;
  const startSize = 3.5 + Math.random() * 5.5;
  const life = 7.5 + Math.random() * 8.0;

  smokeParticles.push({
    x: side * (15 + Math.random() * 13),
    y: 1.0 + Math.random() * 2.2,
    z: (Math.random() - 0.5) * 38,
    vx: side * (7 + Math.random() * 15),
    vy: 0.5 + Math.random() * 2.0,
    vz: (Math.random() - 0.5) * 5,
    age: 0,
    life,
    startSize,
    size: startSize,
    alpha: 0,
  });
}

function spawnSmoke(count: number): void {
  for (let i = 0; i < count; i++) spawnSmokeParticle();
}

function updateSmoke(dt: number, simT: number): void {
  const realDt = Math.min(dt, 0.05);

  if (!initialSmokeSpawned && simT > 0.0) {
    spawnSmoke(48);
    initialSmokeSpawned = true;
  }

  if (simT < 65 && simT < 205 && rocketSim.alt < 900) {
    const rate = simT < 7 ? 230 : simT < 18 ? 120 : 55;
    smokeSpawnAccumulator += rate * realDt;

    while (smokeSpawnAccumulator >= 1 && smokeParticles.length < SMOKE_CAPACITY) {
      spawnSmokeParticle();
      smokeSpawnAccumulator -= 1;
    }

    if (smokeParticles.length >= SMOKE_CAPACITY) {
      smokeSpawnAccumulator = Math.min(smokeSpawnAccumulator, 0.0);
    }
  }

  for (let i = smokeParticles.length - 1; i >= 0; i--) {
    const p = smokeParticles[i];
    p.age += realDt;

    if (p.age >= p.life) {
      smokeParticles.splice(i, 1);
      continue;
    }

    p.vy += (0.8 + Math.min(p.age, 4) * 1.1) * realDt;
    p.vx *= Math.exp(-0.55 * realDt);
    p.vz *= Math.exp(-0.55 * realDt);
    p.vy *= Math.exp(-0.08 * realDt);

    p.x += p.vx * realDt;
    p.y += p.vy * realDt;
    p.z += p.vz * realDt;

    if (p.y < 0.65) {
      p.y = 0.65;
      p.vy = Math.max(p.vy, 0.45);
    }

    p.size = p.startSize + p.age * 5.2 + Math.sqrt(p.age) * 2.8;

    const lifeFade = Math.max(0, 1 - p.age / p.life);
    const fadeIn = Math.min(1, p.age * 3.0);
    p.alpha = lifeFade * fadeIn * 0.42;
  }

  const count = Math.min(smokeParticles.length, SMOKE_CAPACITY);

  for (let i = 0; i < count; i++) {
    const p = smokeParticles[i];
    smokePositions[i * 3] = p.x;
    smokePositions[i * 3 + 1] = p.y;
    smokePositions[i * 3 + 2] = p.z;
    smokeSizes[i] = p.size;
    smokeAlphas[i] = p.alpha;
  }

  smokeGeometry.setDrawRange(0, count);
  smokePositionAttribute.needsUpdate = true;
  smokeSizeAttribute.needsUpdate = true;
  smokeAlphaAttribute.needsUpdate = true;
}

// -----------------------------------------------------------------------------
// Plume simulation
// -----------------------------------------------------------------------------

function updatePlume(elapsed: number): void {
  const thrustActive = rocketSim.t < BURN_TIME && rocketSim.t >= 0;
  if (!thrustActive) {
    plumeGeometry.setDrawRange(0, 0);
    flameLight.intensity = 0;
    return;
  }

  const p = rocketSim.pitch;
  const sinP = Math.sin(p);
  const cosP = Math.cos(p);

  const base = new THREE.Vector3(rocketSim.x, rocketSim.alt, 0.0);

  const plumeDir = new THREE.Vector3(-sinP, -cosP, 0);
  const side1 = new THREE.Vector3(cosP, -sinP, 0);
  const side2 = new THREE.Vector3(0, 0, 1);

  const alt = rocketSim.alt;
  const length =
    26 +
    Math.min(alt / 8_000, 1) * 150 +
    Math.min(Math.max(alt - 30_000, 0) / 100_000, 1) * 220;
  const width = 4.0 + Math.min(alt / 5_000, 1) * 17.0;

  const flicker =
    0.78 +
    0.16 * Math.sin(elapsed * 31.7) +
    0.08 * Math.sin(elapsed * 73.1 + 1.7);

  const flamePos = base.clone().addScaledVector(new THREE.Vector3(sinP, cosP, 0), 1.2);
  flameLight.position.copy(flamePos);
  flameLight.intensity = 6_000 + flicker * 6_000;

  for (let i = 0; i < PLUME_CAPACITY; i++) {
    const core = i < 38;
    const u = core
      ? Math.random() * 0.12
      : Math.pow(Math.random(), 0.72);

    const distance = u * length;
    const radial = width * (0.12 + 0.88 * u) * Math.sqrt(Math.random());
    const angle = Math.random() * Math.PI * 2;

    const jitter = 0.6 + Math.random() * 1.7;

    plumePositions[i * 3] =
      base.x +
      plumeDir.x * distance +
      side1.x * Math.cos(angle) * radial +
      side2.x * Math.sin(angle) * radial +
      (Math.random() - 0.5) * jitter;

    plumePositions[i * 3 + 1] =
      base.y +
      plumeDir.y * distance +
      side1.y * Math.cos(angle) * radial +
      side2.y * Math.sin(angle) * radial +
      (Math.random() - 0.5) * jitter;

    plumePositions[i * 3 + 2] =
      base.z +
      plumeDir.z * distance +
      side1.z * Math.cos(angle) * radial +
      side2.z * Math.sin(angle) * radial +
      (Math.random() - 0.5) * jitter;

    const diamond =
      0.70 +
      0.55 *
        Math.pow(
          0.5 + 0.5 * Math.cos((distance / 5.5) * Math.PI * 2),
          4.0
        );

    const near = Math.max(0, 1 - u);
    const brightness = (0.65 + 0.35 * near) * diamond * flicker;

    if (core) {
      plumeColors[i * 3] = 3.6 * brightness;
      plumeColors[i * 3 + 1] = 2.8 * brightness;
      plumeColors[i * 3 + 2] = 1.5 * brightness;
    } else {
      plumeColors[i * 3] = (3.1 * near + 1.9 * u) * brightness;
      plumeColors[i * 3 + 1] = (2.5 * near + 0.55 * u) * brightness;
      plumeColors[i * 3 + 2] = (1.45 * near + 0.08 * u) * brightness;
    }

    plumeSizes[i] =
      (core ? 2.2 + Math.random() * 4.2 : 1.8 + u * 8.0 + Math.random() * 2.8);

    plumeAlphas[i] =
      (core ? 0.90 : 0.82 - 0.34 * u) *
      (0.72 + 0.28 * brightness) *
      flicker;
  }

  plumeGeometry.setDrawRange(0, PLUME_CAPACITY);
  plumePositionAttribute.needsUpdate = true;
  plumeSizeAttribute.needsUpdate = true;
  plumeAlphaAttribute.needsUpdate = true;
  plumeColorAttribute.needsUpdate = true;
}

// -----------------------------------------------------------------------------
// Trail update
// -----------------------------------------------------------------------------

function updateTrail(): void {
  const total = rocketSim.trail.length;
  const count = Math.min(total, MAX_TRAIL_POINTS);
  const offset = Math.max(0, total - MAX_TRAIL_POINTS);

  for (let i = 0; i < count; i++) {
    const p = rocketSim.trail[offset + i];
    const age = rocketSim.t - rocketSim.trailAges[offset + i];

    const drift = Math.max(0, age);
    trailPositions[i * 3] = p.x + Math.sin(drift * 0.035 + i) * drift * 0.08;
    trailPositions[i * 3 + 1] = p.y;
    trailPositions[i * 3 + 2] =
      p.z + drift * 0.10 + Math.sin(drift * 0.08 + p.x) * drift * 0.03;
  }

  trailGeometry.setDrawRange(0, count);
  trailPositionAttribute.needsUpdate = true;
}

// -----------------------------------------------------------------------------
// Camera and scene update
// -----------------------------------------------------------------------------

const groundCameraPosition = new THREE.Vector3(-45, 4, -60);
const chaseOffset = new THREE.Vector3(50, 65, -50);
const desiredCameraPosition = new THREE.Vector3();
const desiredCameraTarget = new THREE.Vector3();
const cameraTarget = new THREE.Vector3(0, 35, 0);

const towerHeight = 82;

function updateCamera(dt: number): void {
  const alt = rocketSim.alt;
  const rocketCenter = new THREE.Vector3(
    rocketSim.x,
    rocketSim.alt + 35,
    0
  );

  if (alt < towerHeight) {
    desiredCameraPosition.copy(groundCameraPosition);
  } else {
    desiredCameraPosition.set(
      rocketSim.x + chaseOffset.x,
      rocketSim.alt + chaseOffset.y,
      chaseOffset.z
    );
  }

  desiredCameraTarget.copy(rocketCenter);

  const posDamping = 1 - Math.exp(-(alt < towerHeight ? 4.5 : 12.0) * dt);
  const targetDamping = 1 - Math.exp(-8.0 * dt);

  camera.position.lerp(desiredCameraPosition, posDamping);
  cameraTarget.lerp(desiredCameraTarget, targetDamping);
  camera.lookAt(cameraTarget);

  skyMesh.position.copy(camera.position);
  stars.position.copy(camera.position);
}

function updateSkyAndStars(): void {
  const alt = rocketSim.alt;

  skyMaterial.uniforms.uAltitude.value = alt;

  const starVisibility = THREE.MathUtils.clamp(
    (alt - 70_000) / 30_000,
    0,
    1
  );

  starMaterial.opacity = starVisibility * 0.95;
  stars.visible = starVisibility > 0.015;
}

// -----------------------------------------------------------------------------
// Overlay update
// -----------------------------------------------------------------------------

function updateOverlay(): void {
  const s = rocketSim.state();
  const speed = s.speed;

  const totalVelocity = Math.hypot(rocketSim.vx, rocketSim.vy);

  const minutes = Math.floor(s.t / 60);
  const seconds = s.t - minutes * 60;
  const secStr = seconds.toFixed(1).padStart(4, '0');

  telemetryEl.textContent =
    `T+ ${minutes.toString().padStart(2, '0')}:${secStr}  |  ` +
    `ALT ${(s.alt / 1000).toFixed(2)} km  |  ` +
    `VEL ${totalVelocity.toFixed(0)} m/s`;

  speedEl.textContent =
    `SPEED x${speed}${rocketSim.paused ? '  |  PAUSED' : ''}`;
}

// -----------------------------------------------------------------------------
// Input
// -----------------------------------------------------------------------------

window.addEventListener('keydown', (event: KeyboardEvent) => {
  if (event.key === '1') {
    rocketSim.speedChoice = 1;
  } else if (event.key === '2') {
    rocketSim.speedChoice = 10;
  } else if (event.key === '3') {
    rocketSim.speedChoice = 30;
  } else if (event.key.toLowerCase() === 'p') {
    rocketSim.paused = !rocketSim.paused;
  } else if (event.key.toLowerCase() === 'r') {
    rocketSim.reset();
  }
});

// -----------------------------------------------------------------------------
// Resize
// -----------------------------------------------------------------------------

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();

  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);

  setPointScaleUniforms();
});

// -----------------------------------------------------------------------------
// Animation loop
// -----------------------------------------------------------------------------

const clock = new THREE.Clock();
let readySet = false;

function animate(): void {
  const rawDelta = clock.getDelta();
  const delta = Math.min(rawDelta, 1 / 30);
  const elapsed = clock.elapsedTime;

  if (!rocketSim.paused) {
    const speed = rocketSim.state().speed;
    rocketSim.step(delta * speed);
  }

  const s = rocketSim.state();

  rocketGroup.position.set(rocketSim.x, rocketSim.alt, 0);
  rocketGroup.rotation.z = -rocketSim.pitch;

  updateCamera(Math.min(delta, 1 / 30));
  updateSkyAndStars();
  updateTrail();
  updatePlume(elapsed);
  updateSmoke(delta, s.t);
  updateOverlay();

  composer.render();

  if (!readySet) {
    readySet = true;
    (window as any).__ready = true;
  }
}

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__rocket = rocketSim;

renderer.setAnimationLoop(animate);
```