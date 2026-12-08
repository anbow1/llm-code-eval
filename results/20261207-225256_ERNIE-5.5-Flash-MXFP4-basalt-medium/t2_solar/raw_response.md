```ts
import * as THREE from 'three';

interface PlanetData {
  mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>;
  orbitRadius: number;
  angularSpeed: number;
  spinSpeed: number;
  angle: number;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x03040a);

const camera = new THREE.PerspectiveCamera(
  45,
  window.innerWidth / window.innerHeight,
  0.1,
  1000
);

const cameraDirection = new THREE.Vector3(0.55, 0.48, 0.68).normalize();

function updateCamera(): void {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;

  const verticalFov = THREE.MathUtils.degToRad(camera.fov);
  const horizontalFov = 2 * Math.atan(Math.tan(verticalFov / 2) * aspect);
  const limitingFov = Math.min(verticalFov, horizontalFov);
  const boundingRadius = 12;
  const distance = boundingRadius / Math.sin(limitingFov / 2);

  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0, 0, 0);
  camera.updateProjectionMatrix();
}

updateCamera();

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.domElement.style.display = "block";
document.body.style.margin = "0";
document.body.style.overflow = "hidden";
document.body.appendChild(renderer.domElement);

const ambientLight = new THREE.AmbientLight(0x8899bb, 0.35);
scene.add(ambientLight);

const sun = new THREE.Mesh(
  new THREE.SphereGeometry(1.15, 48, 32),
  new THREE.MeshBasicMaterial({ color: 0xffcc44 })
);
scene.add(sun);

const sunLight = new THREE.PointLight(0xfff2cc, 650, 0, 2);
sunLight.position.set(0, 0, 0);
scene.add(sunLight);

function addOrbit(radius: number, color: number, opacity: number): void {
  const segments = 160;
  const positions = new Float32Array(segments * 3);

  for (let i = 0; i < segments; i++) {
    const angle = (i / segments) * Math.PI * 2;
    positions[i * 3] = Math.cos(angle) * radius;
    positions[i * 3 + 1] = 0;
    positions[i * 3 + 2] = Math.sin(angle) * radius;
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));

  const material = new THREE.LineBasicMaterial({
    color,
    transparent: true,
    opacity
  });

  const orbit = new THREE.LineLoop(geometry, material);
  scene.add(orbit);
}

addOrbit(4, 0x2a3b55, 0.45);
addOrbit(7, 0x2a3b55, 0.45);
addOrbit(10, 0x2a3b55, 0.45);

const planet1 = new THREE.Mesh(
  new THREE.SphereGeometry(0.32, 32, 24),
  new THREE.MeshStandardMaterial({
    color: 0x9b6bff,
    roughness: 0.8,
    metalness: 0.05
  })
);

const planet2 = new THREE.Mesh(
  new THREE.SphereGeometry(0.5, 32, 24),
  new THREE.MeshStandardMaterial({
    color: 0x4fa3ff,
    roughness: 0.8,
    metalness: 0.05
  })
);

const planet3 = new THREE.Mesh(
  new THREE.SphereGeometry(0.68, 32, 24),
  new THREE.MeshStandardMaterial({
    color: 0xff8a5b,
    roughness: 0.8,
    metalness: 0.05
  })
);

scene.add(planet1, planet2, planet3);

const planets: PlanetData[] = [
  {
    mesh: planet1,
    orbitRadius: 4,
    angularSpeed: 0.9,
    spinSpeed: 1.1,
    angle: 0.3
  },
  {
    mesh: planet2,
    orbitRadius: 7,
    angularSpeed: 0.55,
    spinSpeed: 0.7,
    angle: 2.1
  },
  {
    mesh: planet3,
    orbitRadius: 10,
    angularSpeed: 0.32,
    spinSpeed: 0.45,
    angle: 4.0
  }
];

const moon = new THREE.Mesh(
  new THREE.SphereGeometry(0.16, 24, 16),
  new THREE.MeshStandardMaterial({
    color: 0xdddddd,
    roughness: 0.9,
    metalness: 0
  })
);

planet2.add(moon);

const moonOrbitRadius = 1.15;
const moonAngularSpeed = 1.5;
let moonAngle = 0;

const clock = new THREE.Clock();
let hasRendered = false;

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
(window as any).__ready = false;

function animate(): void {
  const delta = Math.min(clock.getDelta(), 0.1);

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
  const moonLocalAngle = moonAngle - planet2.rotation.y;
  moon.position.set(
    Math.cos(moonLocalAngle) * moonOrbitRadius,
    0,
    Math.sin(moonLocalAngle) * moonOrbitRadius
  );

  renderer.render(scene, camera);

  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
}

window.addEventListener("resize", () => {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  updateCamera();
});

renderer.setAnimationLoop(animate);
```