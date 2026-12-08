```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x05070d);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.domElement.style.display = 'block';
document.body.style.margin = '0';
document.body.style.overflow = 'hidden';
document.body.appendChild(renderer.domElement);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  200
);

const cameraDirection = new THREE.Vector3(0.55, 0.7, 0.8).normalize();

function updateCamera(): void {
  const radius = 12;
  const halfTan = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
  const fitHeightDistance = radius / halfTan;
  const fitWidthDistance = radius / (halfTan * camera.aspect);
  const distance = Math.max(fitHeightDistance, fitWidthDistance) * 1.12;

  camera.position.copy(cameraDirection).multiplyScalar(distance);
  camera.lookAt(0, 0, 0);
}

updateCamera();

const sun = new THREE.Mesh(
  new THREE.SphereGeometry(1.6, 48, 32),
  new THREE.MeshBasicMaterial({ color: 0xffcc33 })
);
scene.add(sun);

const sunLight = new THREE.PointLight(0xffe0a0, 1400, 0, 2);
sunLight.position.set(0, 0, 0);
scene.add(sunLight);

scene.add(new THREE.AmbientLight(0x8899bb, 0.18));

const orbitMaterial = new THREE.LineBasicMaterial({
  color: 0x334455,
  transparent: true,
  opacity: 0.35
});

for (const radius of [4, 7, 10]) {
  const points: THREE.Vector3[] = [];
  const segments = 128;

  for (let i = 0; i <= segments; i++) {
    const angle = (i / segments) * Math.PI * 2;
    points.push(new THREE.Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius));
  }

  const orbit = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(points),
    orbitMaterial
  );
  scene.add(orbit);
}

interface Planet {
  mesh: THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>;
  orbitRadius: number;
  angle: number;
  angularSpeed: number;
  spinSpeed: number;
}

function createPlanet(
  radius: number,
  color: number,
  orbitRadius: number,
  angle: number,
  angularSpeed: number,
  spinSpeed: number
): Planet {
  const mesh = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 32, 24),
    new THREE.MeshStandardMaterial({
      color,
      roughness: 0.75,
      metalness: 0.05
    })
  );

  mesh.position.set(
    Math.cos(angle) * orbitRadius,
    0,
    Math.sin(angle) * orbitRadius
  );

  scene.add(mesh);

  return {
    mesh,
    orbitRadius,
    angle,
    angularSpeed,
    spinSpeed
  };
}

const planets: Planet[] = [
  createPlanet(0.35, 0xd96b4a, 4, 0.2, 0.55, 0.8),
  createPlanet(0.55, 0x4a8fd9, 7, 2.1, 0.32, -0.6),
  createPlanet(0.75, 0xd9b44a, 10, 4.0, 0.18, 0.45)
];

const moon = new THREE.Mesh(
  new THREE.SphereGeometry(0.18, 24, 16),
  new THREE.MeshStandardMaterial({
    color: 0xd8d8d8,
    roughness: 0.9,
    metalness: 0.0
  })
);

moon.position.set(1.15, 0.25, 0);
planets[1].mesh.add(moon);

let moonAngle = 0;
let lastTime: number | null = null;
let hasRendered = false;

renderer.setAnimationLoop((time: number) => {
  if (lastTime === null) {
    lastTime = time;
  }

  const delta = Math.min((time - lastTime) / 1000, 0.05);
  lastTime = time;

  for (const planet of planets) {
    planet.angle += planet.angularSpeed * delta;
    planet.mesh.position.set(
      Math.cos(planet.angle) * planet.orbitRadius,
      0,
      Math.sin(planet.angle) * planet.orbitRadius
    );
    planet.mesh.rotation.y += planet.spinSpeed * delta;
  }

  moonAngle += 1.6 * delta;
  moon.position.set(
    Math.cos(moonAngle) * 1.15,
    0.25,
    Math.sin(moonAngle) * 1.15
  );

  renderer.render(scene, camera);

  if (!hasRendered) {
    hasRendered = true;
    (window as any).__ready = true;
  }
});

function onResize(): void {
  renderer.setSize(window.innerWidth, window.innerHeight);
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  updateCamera();
}

window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```