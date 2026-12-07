```ts
import * as THREE from 'three';

const BOX_MIN = -5;
const BOX_MAX = 5;
const BALL_RADIUS = 0.4;
const BALL_COUNT = 20;

interface Ball {
  x: number;
  y: number;
  z: number;
  vx: number;
  vy: number;
  vz: number;
  r: number;
  m: number;
}

interface Simulation {
  balls: Ball[];
  step: (dt: number) => void;
  paused: boolean;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x070b14);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  1000
);
const cameraDirection = new THREE.Vector3(1, 0.8, 1.2).normalize();

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.domElement.style.display = "block";
document.body.appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0xffffff, 0.65));

const directionalLight = new THREE.DirectionalLight(0xffffff, 1.4);
directionalLight.position.set(8, 12, 10);
scene.add(directionalLight);

const boxGeometry = new THREE.BoxGeometry(10, 10, 10);
const boxEdges = new THREE.LineSegments(
  new THREE.EdgesGeometry(boxGeometry),
  new THREE.LineBasicMaterial({ color: 0x7fb2ff })
);
scene.add(boxEdges);

const balls: Ball[] = [];

const cells: Array<{ x: number; y: number; z: number }> = [];
const cellCount = 3;
const minCenter = BOX_MIN + BALL_RADIUS;
const maxCenter = BOX_MAX - BALL_RADIUS;
const span = maxCenter - minCenter;
const cellSize = span / cellCount;

for (let ix = 0; ix < cellCount; ix++) {
  for (let iy = 0; iy < cellCount; iy++) {
    for (let iz = 0; iz < cellCount; iz++) {
      cells.push({
        x: minCenter + cellSize * (ix + 0.5),
        y: minCenter + cellSize * (iy + 0.5),
        z: minCenter + cellSize * (iz + 0.5),
      });
    }
  }
}

for (let i = cells.length - 1; i > 0; i--) {
  const j = Math.floor(Math.random() * (i + 1));
  const tmp = cells[i]!;
  cells[i] = cells[j]!;
  cells[j] = tmp;
}

for (let i = 0; i < BALL_COUNT; i++) {
  const cell = cells[i]!;
  const jitter = 0.22;

  const x = Math.max(
    minCenter,
    Math.min(maxCenter, cell.x + (Math.random() * 2 - 1) * jitter)
  );
  const y = Math.max(
    minCenter,
    Math.min(maxCenter, cell.y + (Math.random() * 2 - 1) * jitter)
  );
  const z = Math.max(
    minCenter,
    Math.min(maxCenter, cell.z + (Math.random() * 2 - 1) * jitter)
  );

  const u = Math.random() * 2 - 1;
  const theta = Math.random() * Math.PI * 2;
  const radial = Math.sqrt(Math.max(0, 1 - u * u));
  const speed = 2 + Math.random() * 2;

  const mass = i === 0 ? 1 : i === 1 ? 3 : 1 + Math.floor(Math.random() * 3);

  balls.push({
    x,
    y,
    z,
    vx: radial * Math.cos(theta) * speed,
    vy: radial * Math.sin(theta) * speed,
    vz: u * speed,
    r: BALL_RADIUS,
    m: mass,
  });
}

const meshes: THREE.Mesh[] = [];

for (const ball of balls) {
  const color =
    ball.m === 1 ? 0xff6b6b : ball.m === 2 ? 0x6bffb0 : 0x6b9bff;

  const geometry = new THREE.SphereGeometry(BALL_RADIUS, 24, 16);
  const material = new THREE.MeshStandardMaterial({
    color,
    roughness: 0.35,
    metalness: 0.08,
  });

  const mesh = new THREE.Mesh(geometry, material);
  mesh.position.set(ball.x, ball.y, ball.z);
  scene.add(mesh);
  meshes.push(mesh);
}

function clampWalls(): void {
  const min = BOX_MIN + BALL_RADIUS;
  const max = BOX_MAX - BALL_RADIUS;

  for (const ball of balls) {
    if (ball.x < min) {
      ball.x = min;
      if (ball.vx < 0) ball.vx = -ball.vx;
    } else if (ball.x > max) {
      ball.x = max;
      if (ball.vx > 0) ball.vx = -ball.vx;
    }

    if (ball.y < min) {
      ball.y = min;
      if (ball.vy < 0) ball.vy = -ball.vy;
    } else if (ball.y > max) {
      ball.y = max;
      if (ball.vy > 0) ball.vy = -ball.vy;
    }

    if (ball.z < min) {
      ball.z = min;
      if (ball.vz < 0) ball.vz = -ball.vz;
    } else if (ball.z > max) {
      ball.z = max;
      if (ball.vz > 0) ball.vz = -ball.vz;
    }
  }
}

function substep(h: number): void {
  for (const ball of balls) {
    ball.x += ball.vx * h;
    ball.y += ball.vy * h;
    ball.z += ball.vz * h;
  }

  clampWalls();

  for (let iteration = 0; iteration < 32; iteration++) {
    let overlapCount = 0;

    for (let i = 0; i < balls.length; i++) {
      const a = balls[i]!;

      for (let j = i + 1; j < balls.length; j++) {
        const b = balls[j]!;

        const dx = b.x - a.x;
        const dy = b.y - a.y;
        const dz = b.z - a.z;
        const minDistance = a.r + b.r;
        const distanceSquared = dx * dx + dy * dy + dz * dz;

        if (distanceSquared >= minDistance * minDistance) continue;

        overlapCount++;

        const distance = Math.sqrt(distanceSquared);
        let nx = 1;
        let ny = 0;
        let nz = 0;

        if (distance > 1e-9) {
          nx = dx / distance;
          ny = dy / distance;
          nz = dz / distance;
        }

        const overlap = minDistance - distance;
        const invA = 1 / a.m;
        const invB = 1 / b.m;
        const invSum = invA + invB;
        const correction = overlap / invSum;

        a.x -= nx * correction * invA;
        a.y -= ny * correction * invA;
        a.z -= nz * correction * invA;

        b.x += nx * correction * invB;
        b.y += ny * correction * invB;
        b.z += nz * correction * invB;

        const relativeX = b.vx - a.vx;
        const relativeY = b.vy - a.vy;
        const relativeZ = b.vz - a.vz;
        const normalVelocity =
          relativeX * nx + relativeY * ny + relativeZ * nz;

        if (normalVelocity < 0) {
          const impulse = (-2 * normalVelocity) / invSum;

          a.vx -= impulse * invA * nx;
          a.vy -= impulse * invA * ny;
          a.vz -= impulse * invA * nz;

          b.vx += impulse * invB * nx;
          b.vy += impulse * invB * ny;
          b.vz += impulse * invB * nz;
        }
      }
    }

    clampWalls();

    if (overlapCount === 0) break;
  }

  clampWalls();
}

function step(dt: number): void {
  if (!Number.isFinite(dt) || dt <= 0) return;

  const maxSubstep = 1 / 240;
  const steps = Math.max(1, Math.ceil(dt / maxSubstep));
  const h = dt / steps;

  for (let i = 0; i < steps; i++) {
    substep(h);
  }
}

const sim: Simulation = {
  balls,
  step,
  paused: false,
};

function syncMeshes(): void {
  for (let i = 0; i < balls.length; i++) {
    const ball = balls[i]!;
    const mesh = meshes[i]!;
    mesh.position.set(ball.x, ball.y, ball.z);
  }
}

function updateCamera(): void {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;

  const verticalFov = THREE.MathUtils.degToRad(camera.fov);
  const horizontalFov =
    2 * Math.atan(Math.tan(verticalFov / 2) * aspect);
  const minHalfFov = Math.min(verticalFov, horizontalFov) / 2;
  const boundingRadius = Math.sqrt(3) * 5 + 0.8;
  const distance = boundingRadius / Math.sin(minHalfFov);

  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0, 0, 0);
  camera.updateProjectionMatrix();
}

function onResize(): void {
  renderer.setSize(window.innerWidth, window.innerHeight);
  updateCamera();
}

window.addEventListener("resize", onResize);
updateCamera();

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__sim = sim;
(window as any).__ready = false;

let lastTime: number | null = null;
let ready = false;

renderer.setAnimationLoop((time: number) => {
  const dt =
    lastTime === null
      ? 0
      : Math.min((time - lastTime) / 1000, 1 / 30);

  lastTime = time;

  if (!sim.paused) {
    step(dt);
  }

  syncMeshes();
  renderer.render(scene, camera);

  if (!ready) {
    (window as any).__ready = true;
    ready = true;
  }
});
```