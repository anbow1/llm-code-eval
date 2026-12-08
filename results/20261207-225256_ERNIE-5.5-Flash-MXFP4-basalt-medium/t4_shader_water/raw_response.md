```ts
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x02040a);

const camera = new THREE.PerspectiveCamera(
  50,
  window.innerWidth / window.innerHeight,
  0.1,
  100
);
camera.position.set(7, 6, 8);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.domElement.style.display = 'block';
document.body.appendChild(renderer.domElement);

const geometry = new THREE.PlaneGeometry(10, 10, 128, 128);

const material = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 }
  },
  vertexShader: `
    uniform float uTime;
    varying float vHeight;

    void main() {
      vec3 displaced = position;

      float waveA = sin(position.x * 1.6 + uTime * 1.3) * 0.22;
      float waveB = sin(position.y * 2.1 - uTime * 1.0) * 0.14;
      float waveC = sin((position.x + position.y) * 2.8 + uTime * 1.8) * 0.06;

      float height = waveA + waveB + waveC;
      displaced.z += height;

      vHeight = height;

      gl_Position = projectionMatrix * modelViewMatrix * vec4(displaced, 1.0);
    }
  `,
  fragmentShader: `
    varying float vHeight;

    void main() {
      float heightMix = clamp((vHeight + 0.42) / 0.84, 0.0, 1.0);

      vec3 deepBlue = vec3(0.005, 0.035, 0.20);
      vec3 midBlue = vec3(0.02, 0.38, 0.72);
      vec3 whiteFoam = vec3(0.96, 0.99, 1.0);

      vec3 color = mix(deepBlue, midBlue, smoothstep(0.0, 0.55, heightMix));
      color = mix(color, whiteFoam, smoothstep(0.62, 1.0, heightMix));

      gl_FragColor = vec4(color, 1.0);
    }
  `
});

const plane = new THREE.Mesh(geometry, material);
plane.rotation.x = -Math.PI / 2;
scene.add(plane);

const clock = new THREE.Clock();
let firstFrameRendered = false;

function handleResize(): void {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

window.addEventListener('resize', handleResize);

renderer.setAnimationLoop(() => {
  const elapsed = clock.getElapsedTime();
  material.uniforms.uTime.value = elapsed;

  renderer.render(scene, camera);

  if (!firstFrameRendered) {
    firstFrameRendered = true;
    (window as any).__ready = true;
  }
});

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;
```