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
camera.position.set(7.5, 6.5, 9);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

const geometry = new THREE.PlaneGeometry(10, 10, 128, 128);
geometry.rotateX(-Math.PI / 2);

const uniforms = {
  uTime: { value: 0 }
};

const vertexShader = `
  uniform float uTime;
  varying float vHeight;

  void main() {
    vec3 p = position;

    float waveA = sin(p.x * 1.8 + uTime * 1.2) * 0.18;
    float waveB = sin(p.z * 2.3 - uTime * 0.9) * 0.14;
    float waveC = sin((p.x + p.z) * 3.1 + uTime * 1.7) * 0.08;
    float height = waveA + waveB + waveC;

    p.y += height;
    vHeight = height;

    gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
  }
`;

const fragmentShader = `
  varying float vHeight;

  void main() {
    vec3 deepBlue = vec3(0.005, 0.035, 0.22);
    vec3 midBlue = vec3(0.02, 0.28, 0.72);
    vec3 foamWhite = vec3(1.0, 1.0, 1.0);

    float lowerMix = smoothstep(-0.32, 0.02, vHeight);
    vec3 color = mix(deepBlue, midBlue, lowerMix);

    float foamMix = smoothstep(0.16, 0.34, vHeight);
    color = mix(color, foamWhite, foamMix);

    gl_FragColor = vec4(color, 1.0);
  }
`;

const material = new THREE.ShaderMaterial({
  uniforms,
  vertexShader,
  fragmentShader,
  side: THREE.DoubleSide
});

const plane = new THREE.Mesh(geometry, material);
scene.add(plane);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

let firstFrame = true;

renderer.setAnimationLoop((time: number) => {
  uniforms.uTime.value = time * 0.001;

  renderer.render(scene, camera);

  if (firstFrame) {
    firstFrame = false;
    (window as any).__ready = true;
  }
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```