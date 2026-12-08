```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x02030a);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.domElement.style.display = 'block';

const body = document.body;
if (body) {
  body.style.margin = '0';
  body.style.overflow = 'hidden';
  body.appendChild(renderer.domElement);
} else {
  document.documentElement.appendChild(renderer.domElement);
}

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
const cameraDirection = new THREE.Vector3(16, 13, 20).normalize();
const fitRadius = 12.5;

function fitCameraToSystem(): void {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;
  camera.updateProjectionMatrix();

  const verticalFov = THREE.MathUtils.degToRad(camera.fov);
  const horizontalFov = 2 * Math.atan(Math.tan(verticalFov / 2) * aspect);
  const limitingFov = Math.min(verticalFov, horizontalFov);
  const distance = fitRadius / Math.sin(limitingFov / 2);

  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0, 0, 0);
}

fitCameraToSystem();

const ambientLight = new THREE.AmbientLight(0x2a3550, 0.15);
scene.add(ambientLight);

const sunLight = new THREE.PointLight(0xffd7a0, 450, 0, 2);
sunLight.position.set(0, 0, 0);
scene.add(sunLight);

const sun = new THREE.Mesh(
  new THREE.SphereGeometry(1.5, 32, 24),
  new THREE.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false })
);
sun.name = 'Sun';
scene.add(sun);

interface PlanetState {
  mesh: THREE.Mesh;
  orbitRadius: number;
  angularSpeed: number;
  spinSpeed: number;
  angle: number;
}

function createPlanet(
  radius: number,
  color: number,
  orbitRadius: number,
  angularSpeed: number,
  spinSpeed: number,
  phase: number
): PlanetState {
  const mesh = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 32, 24),
    new THREE.MeshStandardMaterial({
      color,
      roughness: 0.85,
      metalness: 0.02,
    })
  );

  scene.add(mesh);

  return {
    mesh,
    orbitRadius,
    angularSpeed,
    spinSpeed,
    angle: phase,
  };
}

const planet1 = createPlanet(0.38, 0x4aa3ff, 4, 0.62, 0.95, 0.2);
const planet2 = createPlanet(0.55, 0xff9a4a, 7, 0.42, 0.65, 2.1);
const planet3 = createPlanet(0.68, 0x8ad36b, 10, 0.27, 0.42, 4.0);
const planets: PlanetState[] = [planet1, planet2, planet3];

const moon = new THREE.Mesh(
  new THREE.SphereGeometry(0.16, 24, 16),
  new THREE.MeshStandardMaterial({
    color: 0xd8d8d8,
    roughness: 0.9,
    metalness: 0.0,
  })
);
moon.name = 'Moon';
planet2.mesh.add(moon);

let moonAngle = 1.0;
const moonOrbitRadius = 1.15;
const moonAngularSpeed = 1.5;
const moonSpinSpeed = 1.2;

function createOrbitRing(radius: number): THREE.LineLoop {
  const segments = 160;
  const points: THREE.Vector3[] = [];

  for (let i = 0; i < segments; i += 1) {
    const angle = (i / segments) * Math.PI * 2;
    points.push(new THREE.Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius));
  }

  const geometry = new THREE.BufferGeometry().setFromPoints(points);
  const material = new THREE.LineBasicMaterial({
    color: 0x3a4a66,
    transparent: true,
    opacity: 0.25,
  });

  return new THREE.LineLoop(geometry, material);
}

for (const planet of planets) {
  scene.add(createOrbitRing(planet.orbitRadius));
}

function updateSystem(delta: number): void {
  for (const planet of planets) {
    planet.angle += planet.angularSpeed * delta;
    planet.mesh.position.set(
      Math.cos(planet.angle) * planet.orbitRadius,
      0,
      Math.sin(planet.angle) * planet.orbitRadius
    );
    planet.mesh.rotation.y += planet.spinSpeed * delta;
  }

  moonAngle += moonAngularSpeed * delta;
  const localMoonAngle = moonAngle - planet2.mesh.rotation.y;
  moon.position.set(
    Math.cos(localMoonAngle) * moonOrbitRadius,
    0,
    Math.sin(localMoonAngle) * moonOrbitRadius
  );
  moon.rotation.y += moonSpinSpeed * delta;
}

const clock = new THREE.Clock();
let hasRenderedFirstFrame = false;

const testWindow = window as any;
testWindow.__scene = scene;
testWindow.__camera = camera;
testWindow.__renderer = renderer;
testWindow.__ready = false;

function animate(): void {
  const delta = Math.min(clock.getDelta(), 0.1);
  updateSystem(delta);
  renderer.render(scene, camera);

  if (!hasRenderedFirstFrame) {
    testWindow.__ready = true;
    hasRenderedFirstFrame = true;
  }
}

function handleResize(): void {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  fitCameraToSystem();
}

window.addEventListener('resize', handleResize);
renderer.setAnimationLoop(animate);
```