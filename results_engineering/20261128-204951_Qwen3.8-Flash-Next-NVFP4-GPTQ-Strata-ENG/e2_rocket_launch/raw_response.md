```ts
import * as THREE from 'three';
// @ts-ignore
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
// @ts-ignore
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
// @ts-ignore
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
// @ts-ignore
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

interface RocketState {
  t: number;
  alt: number;
  vel: number;
  acc: number;
  pitch: number;
  speed: number;
}

interface TrailPoint {
  x: number;
  y: number;
  z: number;
}

interface RocketAPI {
  reset(): void;
  step(dt: number): void;
  state(): RocketState;
  trail: TrailPoint[];
  paused: boolean;
}

const UP = new THREE.Vector3(0, 1, 0);
const G0 = 9.81;
const EARTH_R = 6371000;
const M0 = 550000;
const MD = 220000;
const ROCKET_HEIGHT = 70;
const ROCKET_RADIUS = 1.85;
const HALF_ROCKET = ROCKET_HEIGHT / 2;

function smoothstep(a: number, b: number, x: number): number {
  if (b <= a) return x < a ? 0 : 1;
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}

function createCanvas(w: number, h: number): { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D } {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Could not get 2D context.');
  return { canvas, ctx };
}

function canvasTexture(
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void
): THREE.CanvasTexture {
  const { canvas, ctx } = createCanvas(w, h);
  draw(ctx, w, h);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}

function drawFlag(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number): void {
  ctx.save();
  ctx.fillStyle = '#b32236';
  ctx.fillRect(x, y, w, h);

  const stripes = 13;
  const stripeH = h / stripes;
  for (let i = 0; i < stripes; i++) {
    if (i % 2 === 0) {
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(x, y + i * stripeH, w, stripeH + 1);
    }
  }

  const cantonW = w * 0.42;
  const cantonH = h * 0.54;
  ctx.fillStyle = '#243b6b';
  ctx.fillRect(x, y, cantonW, cantonH);

  ctx.fillStyle = '#ffffff';
  for (let r = 0; r < 5; r++) {
    for (let c = 0; c < 6; c++) {
      const sx = x + 8 + c * (cantonW / 6.2);
      const sy = y + 8 + r * (cantonH / 5.3);
      ctx.beginPath();
      ctx.arc(sx, sy, Math.max(1.5, w / 160), 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();
}

function drawScaledCenteredText(
  ctx: CanvasRenderingContext2D,
  text: string,
  cx: number,
  cy: number,
  basePx: number,
  maxWidth: number
): void {
  ctx.save();
  ctx.font = `900 ${basePx}px sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const m = ctx.measureText(text).width;
  const scale = m > maxWidth ? maxWidth / m : 1;
  ctx.translate(cx, cy);
  ctx.scale(scale, scale);
  ctx.fillText(text, 0, 0);
  ctx.restore();
}

const concreteTex = canvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#9a9a96';
  ctx.fillRect(0, 0, w, h);

  const img = ctx.getImageData(0, 0, w, h);
  const d = img.data;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      let v = 145 + (Math.random() * 45 - 22);
      if ((x % 64) < 2 || (y % 64) < 2) v -= 32;
      if (Math.random() < 0.0008) v -= 45;
      d[i] = v;
      d[i + 1] = v + 2;
      d[i + 2] = v - 2;
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);

  ctx.strokeStyle = 'rgba(40,40,40,0.18)';
  ctx.lineWidth = 2;
  for (let x = 0; x <= w; x += 128) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let y = 0; y <= h; y += 128) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }
});

const vegetationTex = canvasTexture(1024, 1024, (ctx, w, h) => {
  ctx.fillStyle = '#365526';
  ctx.fillRect(0, 0, w, h);

  const img = ctx.getImageData(0, 0, w, h);
  const d = img.data;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      const n = Math.random();
      let r = 54 + n * 46;
      let g = 78 + n * 54;
      let b = 31 + n * 24;

      if (Math.random() < 0.12) {
        r = 104 + Math.random() * 42;
        g = 96 + Math.random() * 42;
        b = 62 + Math.random() * 28;
      }

      if (Math.random() < 0.0035) {
        r *= 0.45;
        g *= 0.42;
        b *= 0.38;
      }

      d[i] = Math.max(0, Math.min(255, r));
      d[i + 1] = Math.max(0, Math.min(255, g));
      d[i + 2] = Math.max(0, Math.min(255, b));
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
});

const roadTex = canvasTexture(512, 512, (ctx, w, h) => {
  ctx.fillStyle = '#272727';
  ctx.fillRect(0, 0, w, h);
  const img = ctx.getImageData(0, 0, w, h);
  const d = img.data;
  for (let i = 0; i < w * h; i++) {
    const v = 34 + Math.random() * 28;
    const idx = i * 4;
    d[idx] = v;
    d[idx + 1] = v;
    d[idx + 2] = v + 2;
    d[idx + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
});

const rocketTexture = canvasTexture(4096, 1024, (ctx, w, h) => {
  ctx.fillStyle = '#f8f8f8';
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(0,0,0,0.07)';
  ctx.lineWidth = 3;
  for (let x = 0; x < w; x += 256) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, h);
    ctx.stroke();
  }
  for (let y = 0; y < h; y += 341) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }

  ctx.fillStyle = '#0a0a0a';
  drawFlag(ctx, 420, 420, 450, 250);
  drawFlag(ctx, 3250, 420, 450, 250);

  drawScaledCenteredText(ctx, 'FALCON 9', 2048, 360, 260, 1150);
  drawScaledCenteredText(ctx, 'SPACEX', 2048, 650, 170, 1050);
  drawScaledCenteredText(ctx, 'FALCON 9', 1024, 760, 110, 880);
  drawScaledCenteredText(ctx, 'FALCON 9', 3072, 760, 110, 880);
});

const softTex = (() => {
  const { canvas, ctx } = createCanvas(128, 128);
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(255,255,255,1.0)');
  g.addColorStop(0.28, 'rgba(255,255,255,0.72)');
  g.addColorStop(0.58, 'rgba(255,255,255,0.28)');
  g.addColorStop(1, 'rgba(255,255,255,0.0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
})();

const renderer = new THREE.WebGLRenderer({
  antialias: true,
  logarithmicDepthBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.78;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const fog = new THREE.FogExp2(0xd8e6f0, 0.000032);
scene.fog = fog;

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 30000000);
camera.position.set(-85, 14, -125);

const composerRT = new THREE.WebGLRenderTarget(window.innerWidth, window.innerHeight, {
  type: THREE.HalfFloatType,
});
const composer: any = new (EffectComposer as any)(renderer, composerRT);
const renderPass: any = new (RenderPass as any)(scene, camera);
composer.addPass(renderPass);

const bloomPass: any = new (UnrealBloomPass as any)(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.95,
  0.58,
  0.78
);
composer.addPass(bloomPass);

const outputPass: any = new (OutputPass as any)();
composer.addPass(outputPass);

const sunDir = new THREE.Vector3(0.58, 0.42, 0.22).normalize();

const hemi = new THREE.HemisphereLight(0x9ac6ff, 0x3a4530, 0.72);
scene.add(hemi);

const sunLight = new THREE.DirectionalLight(0xfff2dc, 4.0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -380;
sunLight.shadow.camera.right = 380;
sunLight.shadow.camera.top = 380;
sunLight.shadow.camera.bottom = -150;
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 5000;
sunLight.shadow.bias = -0.00045;
sunLight.shadow.normalBias = 1.2;
scene.add(sunLight);
scene.add(sunLight.target);

const focusTarget = new THREE.Vector3(0, 30, 0);
const sunLightTargetObj = sunLight.target;

const localGroup = new THREE.Group();
scene.add(localGroup);

const groundGroup = new THREE.Group();
scene.add(groundGroup);

const landTex = vegetationTex.clone();
landTex.needsUpdate = true;
landTex.repeat.set(120, 120);
const landMat = new THREE.MeshStandardMaterial({
  map: landTex,
  color: 0xffffff,
  roughness: 1.0,
  metalness: 0.0,
});
landMat.transparent = false;
landMat.depthWrite = true;
const landMesh = new THREE.Mesh(new THREE.CircleGeometry(105000, 96), landMat);
landMesh.rotation.x = -Math.PI / 2;
landMesh.position.set(-100000, 0.0, 0);
landMesh.receiveShadow = true;
groundGroup.add(landMesh);

const oceanMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: true,
  uniforms: {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uOpacity: { value: 1 },
    uHorizon: { value: new THREE.Color(0.82, 0.88, 0.95) },
  },
  vertexShader: `
    varying vec3 vWorldPos;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform vec3 uSunDir;
    uniform float uOpacity;
    uniform vec3 uHorizon;
    varying vec3 vWorldPos;

    void main() {
      if (uOpacity < 0.01) discard;

      vec3 viewDir = normalize(cameraPosition - vWorldPos);
      float dist = distance(cameraPosition, vWorldPos);

      float wave = sin(vWorldPos.x * 0.00018 + uTime * 0.12) * 0.5
                 + sin(vWorldPos.z * 0.00024 + uTime * 0.08) * 0.5
                 + sin((vWorldPos.x + vWorldPos.z) * 0.00009 + uTime * 0.05) * 0.5;
      wave = wave / 1.5 * 0.5 + 0.5;

      vec3 base = mix(vec3(0.035, 0.12, 0.28), vec3(0.10, 0.30, 0.42), wave);
      float fres = pow(1.0 - max(dot(viewDir, vec3(0.0, 1.0, 0.0)), 0.0), 3.0);
      float haze = clamp(dist / 120000.0 + fres * 0.35, 0.0, 1.0);
      base = mix(base, uHorizon, haze * 0.78);

      vec3 refl = reflect(-viewDir, vec3(0.0, 1.0, 0.0));
      float sun = pow(max(dot(normalize(refl), normalize(uSunDir)), 0.0), 90.0) * 0.7;
      base += vec3(1.0, 0.88, 0.68) * sun;

      gl_FragColor = vec4(base, uOpacity);
    }
  `,
});
const oceanMesh = new THREE.Mesh(new THREE.PlaneGeometry(700000, 700000), oceanMat);
oceanMesh.rotation.x = -Math.PI / 2;
oceanMesh.position.set(120000, -0.25, 0);
groundGroup.add(oceanMesh);

const earthMat = new THREE.ShaderMaterial({
  side: THREE.FrontSide,
  uniforms: {
    uTime: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uAlt: { value: 0 },
  },
  vertexShader: `
    varying vec3 vWorldPos;
    varying vec3 vNormal;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      vNormal = normalize(mat3(modelMatrix) * normal);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: `
    uniform vec3 uSunDir;
    uniform float uTime;
    uniform float uAlt;
    varying vec3 vWorldPos;
    varying vec3 vNormal;

    float hash(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }

    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      float a = hash(i);
      float b = hash(i + vec2(1.0, 0.0));
      float c = hash(i + vec2(0.0, 1.0));
      float d = hash(i + vec2(1.0, 1.0));
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
    }

    float fbm(vec2 p) {
      float v = 0.0;
      float a = 0.5;
      for (int i = 0; i < 5; i++) {
        v += a * noise(p);
        p *= 2.03;
        a *= 0.5;
      }
      return v;
    }

    void main() {
      vec3 n = normalize(vNormal);
      vec3 p = vWorldPos;

      vec2 pp = p.xz * 0.000035;
      float coast = p.x - (5000.0 + 2800.0 * sin(p.z * 0.000013) + 900.0 * noise(vec2(p.z * 0.000025, 1.0)));
      float landMask = smoothstep(-180.0, 900.0, -coast);

      vec3 land = mix(
        vec3(0.16, 0.29, 0.13),
        vec3(0.55, 0.49, 0.32),
        fbm(pp * 3.0)
      );
      land = mix(land, vec3(0.32, 0.38, 0.20), fbm(pp * 12.0) * 0.35);

      vec3 ocean = mix(
        vec3(0.025, 0.085, 0.19),
        vec3(0.06, 0.21, 0.36),
        noise(pp * 80.0)
      );

      vec3 col = mix(ocean, land, landMask);

      float cloud = smoothstep(0.58, 0.82, fbm(p.xz * 0.00007 + uTime * 0.000004));
      col = mix(col, vec3(0.94, 0.95, 0.97), cloud * 0.48);

      float sunTerm = max(dot(n, normalize(uSunDir)), 0.0);
      vec3 outColor = col * (sunTerm * 1.45 + 0.10);

      vec3 viewDir = normalize(vWorldPos - cameraPosition);
      float rim = pow(1.0 - max(dot(n, viewDir), 0.0), 4.0);
      outColor = mix(outColor, vec3(0.24, 0.46, 0.78), rim * 0.55);

      float dist = distance(vWorldPos, cameraPosition);
      float aerial = clamp(1.0 - exp(-dist / 350000.0), 0.0, 1.0);
      outColor = mix(outColor, vec3(0.42, 0.60, 0.82), aerial * 0.22);

      gl_FragColor = vec4(max(outColor, vec3(0.0)), 1.0);
    }
  `,
});
const earthMesh = new THREE.Mesh(new THREE.SphereGeometry(EARTH_R, 128, 64), earthMat);
earthMesh.position.set(0, -(EARTH_R + 0.25), 0);
earthMesh.visible = true;
scene.add(earthMesh);

const padGroup = new THREE.Group();
localGroup.add(padGroup);

const padTex = concreteTex.clone();
padTex.needsUpdate = true;
padTex.repeat.set(10, 10);
const padMat = new THREE.MeshStandardMaterial({
  map: padTex,
  color: 0xd9d9d5,
  roughness: 0.92,
  metalness: 0.04,
});
padMat.receiveShadow = true;

function addPadBox(x: number, z: number, w: number, d: number, h = 2, y = -1): void {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), padMat);
  m.position.set(x, y, z);
  m.receiveShadow = true;
  padGroup.add(m);
}

addPadBox(-47.5, 0, 65, 160);
addPadBox(47.5, 0, 65, 160);
addPadBox(0, -47.5, 30, 65);
addPadBox(0, 47.5, 30, 65);

const trenchMat = new THREE.MeshStandardMaterial({
  color: 0x1d1c1c,
  roughness: 1.0,
  metalness: 0.15,
});

function addTrenchWall(x: number, y: number, z: number, w: number, h: number, d: number): void {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), trenchMat);
  m.position.set(x, y, z);
  m.receiveShadow = true;
  m.castShadow = true;
  padGroup.add(m);
}

addTrenchWall(-15, -4, 0, 0.6, 8, 30);
addTrenchWall(15, -4, 0, 0.6, 8, 30);
addTrenchWall(0, -4, -15, 30, 8, 0.6);
addTrenchWall(0, -4, 15, 30, 8, 0.6);

const trenchFloor = new THREE.Mesh(new THREE.BoxGeometry(30, 1, 30), trenchMat);
trenchFloor.position.set(0, -8, 0);
trenchFloor.receiveShadow = true;
padGroup.add(trenchFloor);

const towerMat = new THREE.MeshStandardMaterial({
  color: 0x8e9194,
  roughness: 0.55,
  metalness: 0.68,
});
const beamGeo = new THREE.BoxGeometry(1, 1, 1);

function addBeam(parent: THREE.Group, p1: THREE.Vector3, p2: THREE.Vector3, thickness: number): void {
  const dir = new THREE.Vector3().subVectors(p2, p1);
  const len = dir.length();
  if (len < 0.01) return;
  const dirN = dir.clone().normalize();
  const mesh = new THREE.Mesh(beamGeo, towerMat);
  mesh.scale.set(thickness, len, thickness);
  mesh.position.copy(p1).addScaledVector(dir, 0.5);
  const q = new THREE.Quaternion();
  q.setFromUnitVectors(UP, dirN);
  mesh.quaternion.copy(q);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
}

function buildLatticeTower(height: number, half: number): THREE.Group {
  const g = new THREE.Group();
  const segs = Math.max(5, Math.round(height / 8));
  const segH = height / segs;

  const corners = [
    new THREE.Vector3(-half, 0, -half),
    new THREE.Vector3(half, 0, -half),
    new THREE.Vector3(half, 0, half),
    new THREE.Vector3(-half, 0, half),
  ];

  for (const c of corners) {
    addBeam(g, c.clone(), new THREE.Vector3(c.x, height, c.z), 0.45);
  }

  for (let i = 0; i <= segs; i++) {
    const y = i * segH;
    for (let j = 0; j < 4; j++) {
      const a = corners[j].clone();
      const b = corners[(j + 1) % 4].clone();
      a.y = y;
      b.y = y;
      addBeam(g, a, b, 0.26);
    }
  }

  for (let i = 0; i < segs; i++) {
    const y0 = i * segH;
    const y1 = (i + 1) * segH;
    for (let j = 0; j < 4; j++) {
      const a = corners[j].clone();
      const b = corners[(j + 1) % 4].clone();
      a.y = y0;
      b.y = y1;
      if ((i + j) % 2 === 0) addBeam(g, a, b, 0.2);
      else addBeam(g, b, a, 0.2);
    }
  }

  const beacon = new THREE.Mesh(
    new THREE.SphereGeometry(0.45, 12, 8),
    new THREE.MeshBasicMaterial({ color: 0xff3020, toneMapped: false })
  );
  beacon.position.y = height + 1.2;
  g.add(beacon);

  return g;
}

const launchTower = buildLatticeTower(95, 4.5);
launchTower.position.set(-12, 0, 0);
localGroup.add(launchTower);

for (let i = 0; i < 3; i++) {
  const arm = new THREE.Mesh(new THREE.BoxGeometry(9, 0.7, 1.1), towerMat);
  arm.position.set(-7.5, 30 + i * 25, 0);
  arm.castShadow = true;
  arm.receiveShadow = true;
  localGroup.add(arm);
}

function buildMast(height: number): THREE.Group {
  const g = new THREE.Group();
  const mast = new THREE.Mesh(
    new THREE.CylinderGeometry(0.22, 0.55, height, 6),
    new THREE.MeshStandardMaterial({ color: 0x9aa0a5, roughness: 0.45, metalness: 0.8 })
  );
  mast.position.y = height / 2;
  mast.castShadow = true;
  g.add(mast);

  for (let i = 1; i < 4; i++) {
    const y = height * (i / 4);
    const w = 3.2 - i * 0.45;
    const c = new THREE.Mesh(new THREE.BoxGeometry(w, 0.14, 0.14), towerMat);
    c.position.set(0, y, 0);
    c.castShadow = true;
    g.add(c);
  }

  return g;
}

const mastPositions: Array<[number, number]> = [
  [68, 68],
  [-68, 68],
  [68, -68],
  [-68, -68],
];
for (const [mx, mz] of mastPositions) {
  const m = buildMast(72);
  m.position.set(mx, 0, mz);
  localGroup.add(m);
}

function addRoad(width: number, length: number, x: number, z: number, rotY = 0): void {
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.96 });
  const tex = roadTex.clone();
  tex.needsUpdate = true;
  tex.repeat.set(Math.max(1, length / 24), Math.max(1, width / 24));
  mat.map = tex;

  const m = new THREE.Mesh(new THREE.PlaneGeometry(length, width), mat);
  m.rotation.set(-Math.PI / 2, 0, rotY);
  m.position.set(x, 0.025, z);
  m.receiveShadow = true;
  localGroup.add(m);
}

addRoad(10, 650, 0, -250, Math.PI / 2);
addRoad(10, 700, -260, 0, 0);
addRoad(12, 300, -180, -180, Math.PI / 4);

function addBuilding(x: number, z: number, w: number, h: number, d: number): void {
  const mat = new THREE.MeshStandardMaterial({
    color: 0xc0c0bb,
    roughness: 0.88,
    metalness: 0.08,
  });
  const tex = concreteTex.clone();
  tex.needsUpdate = true;
  tex.repeat.set(Math.max(1, Math.round(w / 12)), Math.max(1, Math.round(d / 12)));
  mat.map = tex;

  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, h / 2, z);
  m.castShadow = true;
  m.receiveShadow = true;
  localGroup.add(m);
}

addBuilding(-220, 130, 45, 12, 25);
addBuilding(-220, -110, 50, 9, 28);
addBuilding(-150, -260, 70, 7, 22);
addBuilding(-280, 20, 30, 18, 30);
addBuilding(-95, -165, 18, 5, 14);

const rocket = new THREE.Group();
scene.add(rocket);

const bodyMat = new THREE.MeshStandardMaterial({
  map: rocketTexture,
  color: 0xffffff,
  roughness: 0.36,
  metalness: 0.05,
});
const plainWhiteMat = new THREE.MeshStandardMaterial({
  color: 0xf7f7f7,
  roughness: 0.32,
  metalness: 0.03,
});
const interstageMat = new THREE.MeshStandardMaterial({
  color: 0x151517,
  roughness: 0.72,
  metalness: 0.28,
});
const engineSectionMat = new THREE.MeshStandardMaterial({
  color: 0x2a2b2d,
  roughness: 0.65,
  metalness: 0.5,
});
const nozzleMat = new THREE.MeshStandardMaterial({
  color: 0x7b7f84,
  roughness: 0.32,
  metalness: 0.88,
});

const body = new THREE.Mesh(new THREE.CylinderGeometry(ROCKET_RADIUS, ROCKET_RADIUS, 48, 48), bodyMat);
body.position.set(0, -1, 0);
body.castShadow = true;
body.receiveShadow = true;
rocket.add(body);

const engineSkirt = new THREE.Mesh(new THREE.CylinderGeometry(1.95, 1.95, 10, 40), engineSectionMat);
engineSkirt.position.set(0, -30, 0);
engineSkirt.castShadow = true;
engineSkirt.receiveShadow = true;
rocket.add(engineSkirt);

const interstage = new THREE.Mesh(new THREE.CylinderGeometry(1.87, 1.87, 3, 40), interstageMat);
interstage.position.set(0, 5, 0);
interstage.castShadow = true;
rocket.add(interstage);

const lowerBand = new THREE.Mesh(new THREE.CylinderGeometry(1.86, 1.86, 2.0, 40), interstageMat);
lowerBand.position.set(0, -16, 0);
rocket.add(lowerBand);

const fairingCyl = new THREE.Mesh(new THREE.CylinderGeometry(1.85, 1.85, 10, 40), plainWhiteMat);
fairingCyl.position.set(0, 28, 0);
fairingCyl.castShadow = true;
rocket.add(fairingCyl);

const fairingTip = new THREE.Mesh(
  new THREE.CylinderGeometry(0.12, 1.85, 2, 32),
  plainWhiteMat
);
fairingTip.position.set(0, 34, 0);
fairingTip.castShadow = true;
rocket.add(fairingTip);

function addNozzle(x: number, z: number): void {
  const n = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.48, 1.4, 14), nozzleMat);
  n.rotation.x = Math.PI;
  n.position.set(x, -34.8, z);
  n.castShadow = true;
  rocket.add(n);
}

addNozzle(0, 0);
for (let i = 0; i < 8; i++) {
  const a = (i / 8) * Math.PI * 2;
  addNozzle(Math.cos(a) * 1.15, Math.sin(a) * 1.15);
}

for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + Math.PI / 4;
  const fin = new THREE.Mesh(
    new THREE.BoxGeometry(0.07, 1.3, 1.0),
    new THREE.MeshStandardMaterial({ color: 0x202020, roughness: 0.6, metalness: 0.4 })
  );
  fin.position.set(Math.cos(a) * 2.05, -23, Math.sin(a) * 2.05);
  fin.lookAt(fin.position.x * 2, -23, fin.position.z * 2);
  fin.castShadow = true;
  rocket.add(fin);
}

const plume = new THREE.Group();
plume.position.set(0, -35, 0);
rocket.add(plume);

const corePlumeMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(3.0, 2.35, 1.05),
  blending: THREE.AdditiveBlending,
  transparent: true,
  opacity: 0.96,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const midPlumeMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(1.55, 0.62, 0.16),
  blending: THREE.AdditiveBlending,
  transparent: true,
  opacity: 0.70,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});
const outerPlumeMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(0.55, 0.16, 0.035),
  blending: THREE.AdditiveBlending,
  transparent: true,
  opacity: 0.33,
  depthWrite: false,
  side: THREE.DoubleSide,
  toneMapped: false,
});

const corePlume = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 1.05, 15, 24, 1, true), corePlumeMat);
corePlume.position.set(0, -7.5, 0);
plume.add(corePlume);

const midPlume = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 2.45, 30, 28, 1, true), midPlumeMat);
midPlume.position.set(0, -15, 0);
plume.add(midPlume);

const outerPlume = new THREE.Mesh(new THREE.CylinderGeometry(2.45, 5.4, 55, 32, 1, true), outerPlumeMat);
outerPlume.position.set(0, -27.5, 0);
plume.add(outerPlume);

const diamondMat = new THREE.MeshBasicMaterial({
  color: new THREE.Color(4.0, 3.0, 1.6),
  blending: THREE.AdditiveBlending,
  transparent: true,
  opacity: 0.55,
  depthWrite: false,
  toneMapped: false,
});
const diamonds = new THREE.Group();
for (let i = 0; i < 5; i++) {
  const d = new THREE.Mesh(new THREE.SphereGeometry(0.28 + i * 0.08, 10, 8), diamondMat);
  d.position.y = -2.2 - i * 2.4;
  d.scale.y = 0.55;
  diamonds.add(d);
}
plume.add(diamonds);

const engineGlow = new THREE.Mesh(
  new THREE.SphereGeometry(1.05, 18, 12),
  new THREE.MeshBasicMaterial({
    color: new THREE.Color(4.5, 3.2, 1.4),
    blending: THREE.AdditiveBlending,
    transparent: true,
    opacity: 0.95,
    depthWrite: false,
    toneMapped: false,
  })
);
engineGlow.position.set(0, -34.8, 0);
rocket.add(engineGlow);

const engineLight = new THREE.PointLight(0xffbb70, 0, 2200, 1.9);
engineLight.position.set(0, -33.5, 0);
rocket.add(engineLight);

const smokeCount = 3200;
const smokePositions = new Float32Array(smokeCount * 3);
const smokeSizes = new Float32Array(smokeCount);
const smokeAlphas = new Float32Array(smokeCount);
const smokeVx = new Float32Array(smokeCount);
const smokeVy = new Float32Array(smokeCount);
const smokeVz = new Float32Array(smokeCount);
const smokeLife = new Float32Array(smokeCount);
const smokeMaxLife = new Float32Array(smokeCount);
const smokeBaseSize = new Float32Array(smokeCount);

const smokeGeo = new THREE.BufferGeometry();
smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePositions, 3).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aSize', new THREE.BufferAttribute(smokeSizes, 1).setUsage(THREE.DynamicDrawUsage));
smokeGeo.setAttribute('aAlpha', new THREE.BufferAttribute(smokeAlphas, 1).setUsage(THREE.DynamicDrawUsage));

const smokeMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  depthTest: true,
  blending: THREE.NormalBlending,
  uniforms: {
    uMap: { value: softTex },
    uColor: { value: new THREE.Color(1.0, 0.985, 0.96) },
    uHeight: { value: renderer.domElement.height },
  },
  vertexShader: `
    attribute float aSize;
    attribute float aAlpha;
    varying float vAlpha;
    uniform float uHeight;

    void main() {
      vAlpha = aAlpha;
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mv;
      float dist = max(1.0, -mv.z);
      gl_PointSize = min(aSize * (uHeight / dist), 950.0);
    }
  `,
  fragmentShader: `
    uniform sampler2D uMap;
    uniform vec3 uColor;
    varying float vAlpha;

    void main() {
      vec4 tex = texture2D(uMap, gl_PointCoord);
      float a = tex.a * vAlpha;
      if (a < 0.004) discard;
      gl_FragColor = vec4(uColor, a);
    }
  `,
});
const smokePoints = new THREE.Points(smokeGeo, smokeMat);
smokePoints.frustumCulled = false;
scene.add(smokePoints);

let smokeScan = 0;
let smokeSpawnAcc = 0;

function smokeReset(): void {
  for (let i = 0; i < smokeCount; i++) {
    smokeLife[i] = 0;
    smokeMaxLife[i] = 0;
    smokeSizes[i] = 0;
    smokeAlphas[i] = 0;
    smokeVx[i] = 0;
    smokeVy[i] = 0;
    smokeVz[i] = 0;
    smokeBaseSize[i] = 0;
    smokePositions[i * 3 + 1] = -50;
  }
  smokeSpawnAcc = 0;
  smokeGeo.attributes.position.needsUpdate = true;
  smokeGeo.attributes.aSize.needsUpdate = true;
  smokeGeo.attributes.aAlpha.needsUpdate = true;
}

function spawnSmokeOne(simT: number): void {
  let chosen = -1;
  for (let k = 0; k < smokeCount; k++) {
    const i = (smokeScan + k) % smokeCount;
    if (smokeLife[i] <= 0) {
      chosen = i;
      smokeScan = (i + 1) % smokeCount;
      break;
    }
  }
  if (chosen < 0) return;

  const i = chosen;
  const side = Math.random() < 0.5 ? 1 : -1;
  const idx = i * 3;

  smokePositions[idx] = side * (15 + Math.random() * 16);
  smokePositions[idx + 1] = 0.6 + Math.random() * 1.6;
  smokePositions[idx + 2] = (Math.random() - 0.5) * 26;

  smokeVx[i] = side * (11 + Math.random() * 19);
  smokeVy[i] = 0.8 + Math.random() * 1.4;
  smokeVz[i] = (Math.random() - 0.5) * 8;

  smokeMaxLife[i] = 16 + Math.random() * 20;
  smokeLife[i] = smokeMaxLife[i];
  smokeBaseSize[i] = 18 + Math.random() * 68;
  smokeSizes[i] = smokeBaseSize[i];
  smokeAlphas[i] = 0;
}

function updateSmoke(dt: number, simT: number, alt: number, thrustOn: boolean): void {
  if (dt <= 0) return;

  let rate = 0;
  if (thrustOn) {
    rate =
      4200 * Math.max(0, 1 - alt / 360) +
      900 * Math.max(0, 1 - alt / 5200) +
      130 * Math.max(0, 1 - alt / 32000);
  }

  smokeSpawnAcc += rate * dt;
  while (smokeSpawnAcc >= 1) {
    spawnSmokeOne(simT);
    smokeSpawnAcc -= 1;
  }

  const drag = Math.exp(-0.42 * dt);
  for (let i = 0; i < smokeCount; i++) {
    if (smokeLife[i] <= 0) {
      smokeSizes[i] = 0;
      smokeAlphas[i] = 0;
      continue;
    }

    smokeLife[i] -= dt;
    if (smokeLife[i] <= 0) {
      smokeSizes[i] = 0;
      smokeAlphas[i] = 0;
      continue;
    }

    const age = smokeMaxLife[i] - smokeLife[i];
    const age01 = age / Math.max(0.001, smokeMaxLife[i]);
    const idx = i * 3;

    smokeVx[i] *= drag;
    smokeVz[i] *= drag;

    const buoy = age01 > 0.28 ? 3.9 : 0.65;
    smokeVy[i] += buoy * dt;
    smokeVy[i] += Math.sin(simT * 1.7 + i * 0.31) * 0.22 * dt;
    smokeVx[i] += Math.sin(simT * 0.71 + i * 0.17) * 0.12 * dt;
    smokeVz[i] += Math.cos(simT * 0.63 + i * 0.23) * 0.14 * dt;

    smokePositions[idx] += smokeVx[i] * dt;
    smokePositions[idx + 1] += smokeVy[i] * dt;
    smokePositions[idx + 2] += smokeVz[i] * dt;

    if (smokePositions[idx + 1] < 0.65 && age01 < 0.42) {
      smokePositions[idx + 1] = 0.65;
      smokeVy[i] = Math.max(0, Math.min(smokeVy[i], 0.95));
    }

    const fadeIn = Math.min(1, age / 0.75);
    const fadeOut = Math.min(1, smokeLife[i] / 3.4);
    smokeAlphas[i] = fadeIn * fadeOut * 0.68;

    smokeSizes[i] = smokeBaseSize[i] * (0.58 + age01 * 1.55);
  }

  smokeGeo.attributes.position.needsUpdate = true;
  smokeGeo.attributes.aSize.needsUpdate = true;
  smokeGeo.attributes.aAlpha.needsUpdate = true;
}

const trail: TrailPoint[] = [];

const trailLine = new THREE.Line(
  new THREE.BufferGeometry(),
  new THREE.LineBasicMaterial({
    color: 0xffffff,
    transparent: true,
    opacity: 0.36,
    depthWrite: false,
    toneMapped: false,
  })
);
trailLine.renderOrder = 12;
scene.add(trailLine);

const trailDots = new THREE.Points(
  new THREE.BufferGeometry(),
  new THREE.PointsMaterial({
    map: softTex,
    color: 0xffffff,
    size: 14,
    sizeAttenuation: true,
    transparent: true,
    opacity: 0.45,
    depthWrite: false,
    toneMapped: false,
  })
);
trailDots.renderOrder = 13;
trailDots.frustumCulled = false;
scene.add(trailDots);

function updateTrailRender(): void {
  if (trail.length < 2) {
    trailLine.visible = false;
    trailDots.visible = false;
    const empty = new THREE.BufferGeometry();
    trailLine.geometry.dispose();
    trailLine.geometry = empty;

    const emptyDots = new THREE.BufferGeometry();
    trailDots.geometry.dispose();
    trailDots.geometry = emptyDots;
    return;
  }

  const pts: THREE.Vector3[] = [];
  for (let i = 0; i < trail.length; i++) {
    const p = trail[i];
    pts.push(new THREE.Vector3(p.x, p.y, p.z));
    if (i > 0) {
      const q = trail[i - 1];
      pts.push(new THREE.Vector3((p.x + q.x) * 0.5, (p.y + q.y) * 0.5, (p.z + q.z) * 0.5));
    }
  }

  const lineGeo = new THREE.BufferGeometry();
  lineGeo.setFromPoints(pts);
  trailLine.geometry.dispose();
  trailLine.geometry = lineGeo;
  trailLine.visible = true;

  const dotGeo = new THREE.BufferGeometry();
  dotGeo.setFromPoints(pts);
  trailDots.geometry.dispose();
  trailDots.geometry = dotGeo;
  trailDots.visible = true;
}

let simTime = 0;
let baseAlt = 0;
let xPos = 0;
let vx = 0;
let vy = 0;
let pitchRad = 0;
let lastAccY = 0;
let speedFixed: number | null = null;
let updateButtonsFn: (() => void) | null = null;
const resetHandlers: Array<() => void> = [];

function currentPlaybackSpeed(): number {
  if (speedFixed !== null) return speedFixed;
  return simTime < 10 ? 1 : 10;
}

function currentMass(t: number): number {
  if (t <= 0) return M0;
  if (t >= 200) return MD;
  return M0 - (M0 - MD) * (t / 200);
}

function pitchTargetAt(t: number): number {
  if (t <= 10) return 0;
  return 0.5 * Math.min(1, (t - 10) / 140);
}

function rocketTotalSpeed(): number {
  return Math.hypot(vx, vy);
}

function rocketCenter(out: THREE.Vector3): THREE.Vector3 {
  const s = Math.sin(pitchRad);
  const c = Math.cos(pitchRad);
  return out.set(xPos + s * HALF_ROCKET, baseAlt + c * HALF_ROCKET, 0);
}

function step(dt: number): void {
  if (rocketAPI.paused) return;
  const d = Math.max(0, dt);

  let remaining = d;
  while (remaining > 1e-7) {
    const h = Math.min(0.02, remaining);
    const m = currentMass(simTime);

    const thrust = simTime < 200 ? Math.min(1.3 * M0 * G0, 3 * m * G0) : 0;
    const targetPitch = pitchTargetAt(simTime);
    if (targetPitch > pitchRad) pitchRad = targetPitch;

    const g = G0 * Math.pow(EARTH_R / (EARTH_R + baseAlt), 2);

    const ax = (thrust * Math.sin(pitchRad)) / m;
    const ay = (thrust * Math.cos(pitchRad)) / m - g;

    vx += ax * h;
    vy += ay * h;

    xPos += vx * h;
    baseAlt += vy * h;

    if (baseAlt < 0) {
      baseAlt = 0;
      if (vy < 0) vy = 0;
      vx *= 0.75;
    }

    lastAccY = ay;
    simTime += h;
    remaining -= h;
  }

  if (d > 0) {
    const windX = Math.sin(simTime * 0.05) * 0.55;
    const windZ = Math.cos(simTime * 0.034) * 0.42;
    const factor = 0.18 + Math.min(2.2, baseAlt / 10000);
    for (const p of trail) {
      p.x += windX * d * factor;
      p.z += windZ * d * factor;
    }
  }

  const center = rocketCenter(new THREE.Vector3());
  trail.push({ x: center.x, y: center.y, z: center.z });
}

function state(): RocketState {
  return {
    t: simTime,
    alt: baseAlt,
    vel: rocketTotalSpeed(),
    acc: lastAccY,
    pitch: pitchRad,
    speed: currentPlaybackSpeed(),
  };
}

function resetRocket(): void {
  simTime = 0;
  baseAlt = 0;
  xPos = 0;
  vx = 0;
  vy = 0;
  pitchRad = 0;
  lastAccY = 0;
  speedFixed = null;
  trail.length = 0;
  rocketAPI.paused = false;

  if (updateButtonsFn) updateButtonsFn();
  for (const fn of resetHandlers) fn();
}

const rocketAPI: RocketAPI = {
  reset: resetRocket,
  step,
  state,
  trail,
  paused: false,
};

(window as any).__rocket = rocketAPI;

const hud = document.createElement('div');
hud.style.cssText =
  'position:fixed;left:12px;bottom:12px;color:#f2f6ff;background:rgba(4,8,14,0.38);' +
  'padding:10px 12px;border-radius:8px;font:12px/1.35 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;' +
  'box-shadow:0 10px 30px rgba(0,0,0,0.25);z-index:10;max-width:92vw;';
document.body.appendChild(hud);

const mission = document.createElement('div');
mission.style.marginBottom = '7px';
mission.textContent = 'T+0.0s  ALT 0.0 km  V 0 m/s';
hud.appendChild(mission);

const speedLine = document.createElement('div');
speedLine.textContent = 'SPEED x1';
hud.appendChild(speedLine);

const buttonRow = document.createElement('div');
buttonRow.style.marginTop = '8px';
buttonRow.style.display = 'flex';
buttonRow.style.gap = '6px';
buttonRow.style.flexWrap = 'wrap';
hud.appendChild(buttonRow);

const speedBtns: Array<{ value: number; el: HTMLButtonElement }> = [];
[1, 10, 30].forEach((value) => {
  const btn = document.createElement('button');
  btn.textContent = `${value}x`;
  btn.style.cssText =
    'border:0;border-radius:5px;padding:5px 8px;font:600 11px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;' +
    'cursor:pointer;color:#fff;background:rgba(255,255,255,0.12);';
  btn.addEventListener('click', () => {
    speedFixed = value;
    updateButtons();
  });
  speedBtns.push({ value, el: btn });
  buttonRow.appendChild(btn);
});

const pauseBtn = document.createElement('button');
pauseBtn.textContent = 'PAUSE';
pauseBtn.style.cssText =
  'border:0;border-radius:5px;padding:5px 8px;font:600 11px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;' +
  'cursor:pointer;color:#fff;background:rgba(255,255,255,0.12);';
pauseBtn.addEventListener('click', () => {
  rocketAPI.paused = !rocketAPI.paused;
  pauseBtn.textContent = rocketAPI.paused ? 'RESUME' : 'PAUSE';
});
buttonRow.appendChild(pauseBtn);

function updateButtons(): void {
  for (const b of speedBtns) {
    const active = speedFixed === b.value;
    b.el.style.background = active ? '#69d6ff' : 'rgba(255,255,255,0.12)';
    b.el.style.color = active ? '#041018' : '#fff';
  }
}
updateButtonsFn = updateButtons;

window.addEventListener('keydown', (e: KeyboardEvent) => {
  if (e.repeat) return;
  if (e.key === '1') {
    speedFixed = 1;
    updateButtons();
  } else if (e.key === '2') {
    speedFixed = 10;
    updateButtons();
  } else if (e.key === '3') {
    speedFixed = 30;
    updateButtons();
  } else if (e.key === 'p' || e.key === 'P') {
    rocketAPI.paused = !rocketAPI.paused;
    pauseBtn.textContent = rocketAPI.paused ? 'RESUME' : 'PAUSE';
  }
});

const skyRoot = new THREE.Group();
scene.add(skyRoot);

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthTest: false,
  depthWrite: false,
  transparent: false,
  uniforms: {
    uAlt: { value: 0 },
    uSunDir: { value: sunDir.clone() },
    uTime: { value: 0 },
  },
  vertexShader: `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    varying vec3 vDir;
    uniform float uAlt;
    uniform vec3 uSunDir;
    uniform float uTime;

    void main() {
      vec3 dir = normalize(vDir);
      float alt = uAlt;
      float y = dir.y;

      vec3 horizonLow = vec3(0.72, 0.82, 0.92);
      vec3 zenithLow = vec3(0.18, 0.43, 0.78);
      vec3 low = mix(horizonLow, zenithLow, smoothstep(-0.12, 0.55, y));

      vec3 horizonHigh = vec3(0.16, 0.38, 0.72);
      vec3 zenithHigh = vec3(0.0015, 0.004, 0.014);
      vec3 high = mix(horizonHigh, zenithHigh, smoothstep(0.035, 0.4, y));

      vec3 sky = mix(low, high, smoothstep(34000.0, 86000.0, alt));

      vec3 sd = normalize(uSunDir);
      float sun = max(dot(dir, sd), 0.0);
      float horizon = exp(-abs(y) * 6.0);
      float glow = pow(sun, 9.0) * 0.42 + pow(sun, 95.0) * 1.45;
      glow *= (0.55 + 0.85 * horizon) * mix(1.0, 0.32, smoothstep(64000.0, 100000.0, alt));
      sky += vec3(1.0, 0.84, 0.58) * glow;

      sky *= mix(1.0, 0.68, smoothstep(0.0, -0.3, y));

      float spaceBlack = smoothstep(71000.0, 101000.0, alt) * smoothstep(0.22, 0.86, y);
      sky *= 1.0 - spaceBlack;

      float horizonLine = exp(-abs(y) * 19.0) * smoothstep(79000.0, 102000.0, alt) * 0.22;
      sky += vec3(0.17, 0.41, 0.78) * horizonLine;

      gl_FragColor = vec4(max(sky, vec3(0.0)), 1.0);
    }
  `,
});
const skyMesh = new THREE.Mesh(new THREE.SphereGeometry(100000, 32, 20), skyMat);
skyMesh.renderOrder = -1000;
skyRoot.add(skyMesh);

const starCount = 2600;
const starPositions = new Float32Array(starCount * 3);
for (let i = 0; i < starCount; i++) {
  const u = Math.random();
  const v = Math.random();
  const theta = 2 * Math.PI * u;
  const phi = Math.acos(2 * v - 1);
  const r = 95000;
  starPositions[i * 3] = r * Math.sin(phi) * Math.cos(theta);
  starPositions[i * 3 + 1] = r * Math.cos(phi);
  starPositions[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
}
const starGeo = new THREE.BufferGeometry();
starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
const starMat = new THREE.PointsMaterial({
  color: 0xffffff,
  size: 2.1,
  sizeAttenuation: false,
  transparent: true,
  opacity: 0,
  depthTest: false,
  depthWrite: false,
  toneMapped: false,
});
const stars = new THREE.Points(starGeo, starMat);
stars.renderOrder = -900;
stars.frustumCulled = false;
skyRoot.add(stars);

scene.traverse((obj: THREE.Object3D) => {
  const anyObj = obj as any;
  const mat = anyObj.material;
  if (!mat) return;
  if (Array.isArray(mat)) {
    for (const m of mat) {
      if (m && 'toneMapped' in m) m.toneMapped = false;
    }
  } else if ('toneMapped' in mat) {
    mat.toneMapped = false;
  }
});

const initialCamPos = new THREE.Vector3(-85, 14, -125);
const initialCamTarget = new THREE.Vector3(0, 42, 0);
const camTarget = new THREE.Vector3(0, 42, 0);

const desiredPos = new THREE.Vector3();
const desiredTarget = new THREE.Vector3();
const centerVec = new THREE.Vector3();
const tmpVec = new THREE.Vector3();
const tmpVec2 = new THREE.Vector3();
const padFocus = new THREE.Vector3(0, 30, 0);
const localOffset = new THREE.Vector3(48, -5, 62);

const lowFogColor = new THREE.Color(0xd8e6f0);
const black = new THREE.Color(0x000000);

resetHandlers.push(() => {
  smokeReset();
  updateTrailRender();
  camera.position.copy(initialCamPos);
  camTarget.copy(initialCamTarget);
  focusTarget.copy(padFocus);
  rocket.position.set(0, HALF_ROCKET, 0);
  rocket.quaternion.setFromUnitVectors(UP, UP);
  plume.visible = true;
  plume.scale.set(1, 1, 1);
  engineGlow.visible = true;
  engineGlow.scale.set(1, 1, 1);
  engineLight.intensity = 0;
});

function updateRocketVisuals(): void {
  rocketCenter(centerVec);
  rocket.position.copy(centerVec);

  const s = Math.sin(pitchRad);
  const c = Math.cos(pitchRad);
  tmpVec.set(s, c, 0).normalize();
  rocket.quaternion.setFromUnitVectors(UP, tmpVec);
}

function updatePlume(dt: number, alt: number, thrustOn: boolean): void {
  if (!thrustOn) {
    plume.visible = false;
    engineGlow.visible = false;
    engineLight.intensity = 0;
    return;
  }

  plume.visible = true;
  engineGlow.visible = true;

  const tAlt = Math.min(1, Math.max(0, alt / 100000));
  const len = Math.min(820, 14 + 520 * Math.pow(tAlt, 1.32));
  const width = 1 + 24 * Math.pow(tAlt, 1.08);

  const flick =
    0.92 +
    0.055 * Math.sin(simTime * 47.0) +
    0.035 * Math.sin(simTime * 91.0) +
    0.02 * Math.sin(simTime * 173.0);

  const lenScale = len / 15;
  plume.scale.set(width * flick, lenScale * flick, width * flick);

  diamonds.visible = alt < 14000;

  engineGlow.scale.set(width * flick, flick * 0.85, width * flick);
  engineLight.intensity = 23000 * flick;
  engineLight.distance = Math.max(1400, 1200 + alt * 0.02);
}

function updateTrailEffects(dt: number): void {
  void dt;
  updateTrailRender();
}

function updateAtmosphere(realDt: number, alt: number): void {
  skyRoot.position.copy(camera.position);
  skyMat.uniforms.uAlt.value = alt;
  skyMat.uniforms.uSunDir.value.copy(sunDir);
  skyMat.uniforms.uTime.value = simTime;

  starMat.opacity = smoothstep(70000, 100000, alt);
  starMat.visible = alt > 67000;

  const fogDark = smoothstep(33000, 86000, alt);
  fog.color.copy(lowFogColor).lerp(black, fogDark);
  fog.density = 0.000034 * (1 - smoothstep(900, 18000, alt)) + 0.000004;

  oceanMat.uniforms.uHorizon.value.copy(fog.color);
  oceanMat.uniforms.uTime.value = simTime;
  earthMat.uniforms.uTime.value = simTime;
  earthMat.uniforms.uAlt.value = alt;
  earthMat.uniforms.uSunDir.value.copy(sunDir);

  const followMix = smoothstep(80, 130, centerVec.y);
  tmpVec.copy(padFocus).lerp(centerVec, followMix);
  focusTarget.lerp(tmpVec, 1 - Math.exp(-2.6 * realDt));

  sunLightTargetObj.position.copy(focusTarget);
  sunLight.position.copy(sunDir).multiplyScalar(4200).add(focusTarget);
  sunLightTargetObj.updateMatrixWorld();
}

function updateGroundFade(alt: number): void {
  const groundFade = 1 - smoothstep(1100, 12000, alt);

  landMat.opacity = groundFade;
  landMat.transparent = groundFade < 0.999;
  landMat.depthWrite = groundFade > 0.45;
  landMesh.visible = groundFade > 0.01;

  oceanMat.uniforms.uOpacity.value = groundFade;
  oceanMat.transparent = groundFade < 0.999;
  oceanMat.depthWrite = groundFade > 0.45;
  oceanMesh.visible = groundFade > 0.01;

  localGroup.visible = groundFade > 0.01;
  earthMesh.visible = alt > 550;
}

function updateCamera(realDt: number, rocketSpeed: number): void {
  const followMix = smoothstep(80, 130, centerVec.y);

  tmpVec.copy(localOffset).applyQuaternion(rocket.quaternion);
  const chasePos = tmpVec.add(centerVec);

  tmpVec2.set(vx, vy, 0);
  if (tmpVec2.lengthSq() > 1e-6) tmpVec2.normalize();
  const lead = Math.min(42, rocketSpeed * 0.016);

  const chaseTarget = new THREE.Vector3().copy(centerVec).addScaledVector(tmpVec2, lead);

  desiredPos.copy(initialCamPos).lerp(chasePos, followMix);
  desiredTarget.copy(initialCamTarget).lerp(chaseTarget, followMix);

  const posAlpha = 1 - Math.exp(-2.45 * realDt);
  camera.position.lerp(desiredPos, posAlpha);
  camTarget.lerp(desiredTarget, 1 - Math.exp(-2.95 * realDt));

  if (baseAlt < 120 && camera.position.y < 1.1) {
    camera.position.y = 1.1;
  }

  camera.lookAt(camTarget);
}

function updateHUD(st: RocketState, rocketSpeed: number): void {
  mission.textContent =
    `T+${st.t.toFixed(1)}s   ALT ${(st.alt / 1000).toFixed(1)} km   ` +
    `V ${rocketSpeed.toFixed(0)} m/s   ACC ${st.acc.toFixed(2)} m/s²   ` +
    `PITCH ${((st.pitch * 180) / Math.PI).toFixed(1)}°`;

  const auto = speedFixed === null;
  speedLine.textContent = `SPEED x${st.speed.toFixed(0)}${auto ? '  (auto)' : ''}  ${rocketAPI.paused ? '  [PAUSED]' : ''}`;
}

const clock = new THREE.Clock();
let firstFrame = true;

function animate(): void {
  const realDelta = Math.min(clock.getDelta(), 0.1);

  const playbackSpeed = currentPlaybackSpeed();
  let simDelta = 0;
  if (!rocketAPI.paused) {
    simDelta = Math.min(realDelta, 1 / 30) * playbackSpeed;
    rocketAPI.step(simDelta);
  }

  const st = rocketAPI.state();
  const totalSpeed = rocketTotalSpeed();

  updateRocketVisuals();
  updatePlume(simDelta, baseAlt, st.t < 200);
  updateSmoke(simDelta, simTime, baseAlt, st.t < 200);
  updateTrailEffects(simDelta);
  updateCamera(realDelta, totalSpeed);
  updateAtmosphere(realDelta, baseAlt);
  updateGroundFade(baseAlt);
  updateHUD(st, totalSpeed);

  composer.render();

  if (firstFrame) {
    (window as any).__ready = true;
    firstFrame = false;
  }
}

function onResize(): void {
  const w = window.innerWidth;
  const h = window.innerHeight;

  camera.aspect = w / h;
  camera.updateProjectionMatrix();

  renderer.setSize(w, h);
  composer.setSize(w, h);
  if (typeof bloomPass.setSize === 'function') {
    bloomPass.setSize(w, h);
  }
  smokeMat.uniforms.uHeight.value = renderer.domElement.height;
}

window.addEventListener('resize', onResize);

(window as any).__scene = scene;
(window as any).__camera = camera;
(window as any).__renderer = renderer;

onResize();
renderer.setAnimationLoop(animate);
```