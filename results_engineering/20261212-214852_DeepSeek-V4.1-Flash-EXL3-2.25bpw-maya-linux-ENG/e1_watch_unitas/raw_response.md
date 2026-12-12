```ts
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';

(() => {
  const MODULE = 0.1;

  type WheelData = {
    teeth: number;
    pinion: number;
    radius: number;
    pinionRadius: number;
  };

  type WatchState = {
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
  };

  type WatchAPI = {
    parts: THREE.Object3D[];
    paused: boolean;
    reset: () => void;
    step: (dt: number) => void;
    state: () => WatchState;
    explode: (f: number) => void;
  };

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x07090c);
  scene.environmentIntensity = 1.2;

  const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.05, 500);
  camera.position.set(14, 22, 24);

  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: false,
    powerPreference: 'high-performance'
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.18;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.domElement.style.display = 'block';
  document.body.style.margin = '0';
  document.body.style.overflow = 'hidden';
  document.body.style.background = '#07090c';
  document.body.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.6, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.minDistance = 6;
  controls.maxDistance = 70;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.update();

  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const roomEnvironment = new RoomEnvironment();
  const envTexture = pmrem.fromScene(roomEnvironment, 0.03).texture;
  scene.environment = envTexture;
  roomEnvironment.dispose();
  pmrem.dispose();

  const composer = new EffectComposer(renderer);
  const renderPass = new RenderPass(scene, camera);
  composer.addPass(renderPass);

  const bokehPass = new BokehPass(scene, camera, {
    focus: 28,
    aperture: 0.00025,
    maxblur: 0.006
  });
  composer.addPass(bokehPass);

  const keyLight = new THREE.DirectionalLight(0xfff4e6, 4.1);
  keyLight.position.set(18, 32, 16);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(2048, 2048);
  keyLight.shadow.camera.left = -28;
  keyLight.shadow.camera.right = 28;
  keyLight.shadow.camera.top = 28;
  keyLight.shadow.camera.bottom = -28;
  keyLight.shadow.camera.near = 2;
  keyLight.shadow.camera.far = 90;
  keyLight.shadow.bias = -0.00015;
  keyLight.shadow.radius = 4;
  keyLight.shadow.camera.updateProjectionMatrix();
  scene.add(keyLight);

  const fillLight = new THREE.DirectionalLight(0x95b7ff, 1.7);
  fillLight.position.set(-24, 18, -12);
  scene.add(fillLight);

  const rimLight = new THREE.DirectionalLight(0xd6e9ff, 2.4);
  rimLight.position.set(-8, 12, 28);
  scene.add(rimLight);

  const hemi = new THREE.HemisphereLight(0xaabbdd, 0x18191c, 0.55);
  scene.add(hemi);

  const canvasTexture = (draw: (ctx: CanvasRenderingContext2D, w: number, h: number) => void, repeatX: number, repeatY: number): THREE.CanvasTexture => {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 512;
    const ctx = c.getContext('2d');
    if (!ctx) throw new Error('Could not create canvas context');
    draw(ctx, c.width, c.height);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeatX, repeatY);
    tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    return tex;
  };

  const genevaTexture = canvasTexture((ctx, w, h) => {
    ctx.fillStyle = '#b9bec6';
    ctx.fillRect(0, 0, w, h);

    const stripeWidth = 28;
    for (let i = -h; i < w + h; i += stripeWidth * 2) {
      ctx.save();
      ctx.translate(i, 0);
      ctx.rotate(-0.55);
      ctx.fillStyle = '#d6dae0';
      ctx.fillRect(0, -h, stripeWidth, h * 3);
      ctx.fillStyle = '#8a9099';
      ctx.fillRect(stripeWidth, -h, stripeWidth * 0.42, h * 3);
      ctx.restore();
    }

    for (let i = 0; i < 9000; i++) {
      const x = Math.random() * w;
      const y = Math.random() * h;
      const a = Math.random() * 0.08;
      ctx.fillStyle = `rgba(255,255,255,${a})`;
      ctx.fillRect(x, y, 1.2, 1.2);
    }
  }, 0.16, 0.16);

  const perlageTexture = canvasTexture((ctx, w, h) => {
    ctx.fillStyle = '#c9a85f';
    ctx.fillRect(0, 0, w, h);

    const cell = 22;
    for (let y = -cell; y < h + cell; y += cell) {
      for (let x = -cell; x < w + cell; x += cell) {
        const ox = x + ((Math.floor(y / cell) % 2) * cell * 0.5);
        const cx = ox;
        const cy = y;
        const r = cell * 0.44;

        const grd = ctx.createRadialGradient(cx - r * 0.2, cy - r * 0.2, r * 0.1, cx, cy, r);
        grd.addColorStop(0, 'rgba(255,240,190,0.28)');
        grd.addColorStop(0.65, 'rgba(180,140,55,0.12)');
        grd.addColorStop(1, 'rgba(80,55,18,0.25)');
        ctx.fillStyle = grd;
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = 'rgba(255,230,170,0.18)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(cx, cy, r * 0.78, Math.PI * 1.05, Math.PI * 1.9);
        ctx.stroke();

        ctx.strokeStyle = 'rgba(70,45,10,0.2)';
        ctx.beginPath();
        ctx.arc(cx, cy, r * 0.5, 0, Math.PI * 0.9);
        ctx.stroke();
      }
    }

    for (let i = 0; i < 6000; i++) {
      ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.035})`;
      ctx.fillRect(Math.random() * w, Math.random() * h, 1, 1);
    }
  }, 0.075, 0.075);

  const engravingTexture = canvasTexture((ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '600 34px Georgia, "Times New Roman", serif';
    ctx.fillStyle = 'rgba(25,24,20,0.85)';
    ctx.fillText('UNITAS 6497', w * 0.5, h * 0.42);
    ctx.font = '600 25px Georgia, "Times New Roman", serif';
    ctx.fillText('17 JEWELS  SWISS MADE', w * 0.5, h * 0.58);
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = 'rgba(255,248,220,0.18)';
    ctx.lineWidth = 1.2;
    ctx.strokeText('UNITAS 6497', w * 0.5, h * 0.42);
    ctx.strokeText('17 JEWELS  SWISS MADE', w * 0.5, h * 0.58);
  }, 1, 1);
  engravingTexture.wrapS = THREE.ClampToEdgeWrapping;
  engravingTexture.wrapT = THREE.ClampToEdgeWrapping;
  engravingTexture.repeat.set(1, 1);

  const steelMat = new THREE.MeshPhysicalMaterial({
    color: 0xcbd0d8,
    metalness: 1,
    roughness: 0.18,
    clearcoat: 0.25,
    clearcoatRoughness: 0.18,
    envMapIntensity: 1.35
  });

  const polishedSteelMat = new THREE.MeshPhysicalMaterial({
    color: 0xdfe4ea,
    metalness: 1,
    roughness: 0.09,
    clearcoat: 0.4,
    clearcoatRoughness: 0.1,
    envMapIntensity: 1.6
  });

  const brassMat = new THREE.MeshPhysicalMaterial({
    color: 0xc49a43,
    metalness: 1,
    roughness: 0.28,
    envMapIntensity: 1.2
  });

  const plateMat = new THREE.MeshPhysicalMaterial({
    color: 0xd0aa5a,
    map: perlageTexture,
    metalness: 1,
    roughness: 0.32,
    envMapIntensity: 1.25
  });

  const bridgeMat = new THREE.MeshPhysicalMaterial({
    color: 0xe1e4ea,
    map: genevaTexture,
    metalness: 1,
    roughness: 0.22,
    clearcoat: 0.35,
    clearcoatRoughness: 0.15,
    envMapIntensity: 1.45
  });

  const bluedMat = new THREE.MeshPhysicalMaterial({
    color: 0x152c63,
    metalness: 0.95,
    roughness: 0.2,
    clearcoat: 0.55,
    clearcoatRoughness: 0.12,
    envMapIntensity: 1.4
  });

  const darkBluedMat = new THREE.MeshPhysicalMaterial({
    color: 0x071225,
    metalness: 0.9,
    roughness: 0.3,
    envMapIntensity: 0.9
  });

  const rubyMat = new THREE.MeshPhysicalMaterial({
    color: 0xd41c3f,
    metalness: 0.0,
    roughness: 0.08,
    transmission: 0.62,
    thickness: 0.22,
    ior: 1.76,
    clearcoat: 1,
    clearcoatRoughness: 0.04,
    envMapIntensity: 1.1
  });

  const goldChatonMat = new THREE.MeshPhysicalMaterial({
    color: 0xe0b348,
    metalness: 1,
    roughness: 0.22,
    envMapIntensity: 1.35
  });

  const engravingMat = new THREE.MeshPhysicalMaterial({
    map: engravingTexture,
    transparent: true,
    metalness: 0.65,
    roughness: 0.35,
    envMapIntensity: 1.0,
    depthWrite: false
  });

  const parts: THREE.Object3D[] = [];
  const partIndex = new Map<THREE.Object3D, number>();
  const assembledPositions: THREE.Vector3[] = [];
  const explodeDirections: THREE.Vector3[] = [];
  const explodeDistances: number[] = [];

  const addPart = <T extends THREE.Object3D>(obj: T, name: string): T => {
    obj.name = name;
    scene.add(obj);
    parts.push(obj);
    return obj;
  };

  const finalizePartTransforms = (): void => {
    parts.forEach((p, i) => {
      p.castShadow = true;
      p.receiveShadow = true;
      assembledPositions.push(p.position.clone());
      partIndex.set(p, i);

      const center = new THREE.Vector3(0, 1.35, 0);
      const dir = p.position.clone().sub(center);
      if (dir.length() < 0.25) {
        const ang = i * 2.399963229728653;
        dir.set(Math.cos(ang), 0.9, Math.sin(ang));
      } else {
        dir.normalize();
        dir.y += 0.55;
        if (dir.lengthSq() < 0.0001) dir.set(0, 1, 0);
        dir.normalize();
      }
      explodeDirections.push(dir);
      explodeDistances.push(15 + (i % 8) * 2.4);
    });
  };

  const shapeFromXZ = (points: Array<[number, number]>): THREE.Shape => {
    const s = new THREE.Shape();
    const first = points[0];
    s.moveTo(first[0], -first[1]);
    for (let i = 1; i < points.length; i++) {
      const p = points[i];
      s.lineTo(p[0], -p[1]);
    }
    s.closePath();
    return s;
  };

  const circleShape = (radius: number, segments = 64): THREE.Shape => {
    const s = new THREE.Shape();
    s.absarc(0, 0, radius, 0, Math.PI * 2, false);
    return s;
  };

  const capsuleShape = (a: [number, number], b: [number, number], radius: number): THREE.Shape => {
    const ax = a[0];
    const az = a[1];
    const bx = b[0];
    const bz = b[1];
    const dx = bx - ax;
    const dz = bz - az;
    const len = Math.hypot(dx, dz);
    if (len < 1e-5) {
      return circleShape(radius, 24);
    }
    const ux = dx / len;
    const uz = dz / len;
    const nx = -uz;
    const nz = ux;
    const phi = Math.atan2(uz, ux);

    const pts: Array<[number, number]> = [];
    pts.push([ax + nx * radius, az + nz * radius]);
    pts.push([bx + nx * radius, bz + nz * radius]);

    const segs = 18;
    for (let k = 1; k <= segs; k++) {
      const th = phi + Math.PI * 0.5 - (Math.PI * k) / segs;
      pts.push([bx + Math.cos(th) * radius, bz + Math.sin(th) * radius]);
    }

    pts.push([ax - nx * radius, az - nz * radius]);

    for (let k = 1; k <= segs; k++) {
      const th = phi - Math.PI * 0.5 + (Math.PI * k) / segs;
      pts.push([ax + Math.cos(th) * radius, az + Math.sin(th) * radius]);
    }

    return shapeFromXZ(pts);
  };

  const makeGearShape = (
    teeth: number,
    pitchRadius: number,
    spokes: number | null
  ): THREE.Shape => {
    const toothModule = pitchRadius * 2 / teeth;
    const tip = pitchRadius + toothModule * 1.0;
    const root = pitchRadius - toothModule * 1.0;
    const pitchAngle = (Math.PI * 2) / teeth;
    const s = new THREE.Shape();

    let first = true;
    for (let i = 0; i < teeth; i++) {
      const a0 = i * pitchAngle;
      const a1 = a0 + pitchAngle * 0.25;
      const a2 = a0 + pitchAngle * 0.55;
      const a3 = a0 + pitchAngle * 0.80;

      const toothPoints: Array<[number, number]> = [
        [root * Math.cos(a0), root * Math.sin(a0)],
        [tip * Math.cos(a1), tip * Math.sin(a1)],
        [tip * Math.cos(a2), tip * Math.sin(a2)],
        [root * Math.cos(a3), root * Math.sin(a3)]
      ];

      for (const p of toothPoints) {
        if (first) {
          s.moveTo(p[0], p[1]);
          first = false;
        } else {
          s.lineTo(p[0], p[1]);
        }
      }
    }
    s.closePath();

    if (spokes !== null && spokes > 0) {
      const hubRadius = Math.max(0.18, pitchRadius * 0.25);
      const rimInner = Math.max(hubRadius + 0.12, pitchRadius * 0.72);
      const sector = (Math.PI * 2) / spokes;
      const holeStartFrac = 0.18;
      const holeEndFrac = 0.82;

      for (let i = 0; i < spokes; i++) {
        const startA = i * sector + sector * holeStartFrac;
        const endA = i * sector + sector * holeEndFrac;
        const hole = new THREE.Path();
        const segments = 12;

        hole.moveTo(rimInner * Math.cos(startA), rimInner * Math.sin(startA));
        for (let k = 1; k <= segments; k++) {
          const a = startA + (endA - startA) * (k / segments);
          hole.lineTo(rimInner * Math.cos(a), rimInner * Math.sin(a));
        }
        hole.lineTo(hubRadius * Math.cos(endA), hubRadius * Math.sin(endA));
        for (let k = segments - 1; k >= 0; k--) {
          const a = startA + (endA - startA) * (k / segments);
          hole.lineTo(hubRadius * Math.cos(a), hubRadius * Math.sin(a));
        }
        hole.closePath();
        s.holes.push(hole);
      }
    }

    return s;
  };

  const makeSpokedDiscShape = (
    radius: number,
    spokes: number,
    rimInnerFrac = 0.72,
    hubFrac = 0.25
  ): THREE.Shape => {
    const s = circleShape(radius, 64);
    const hubRadius = Math.max(0.18, radius * hubFrac);
    const rimInner = Math.max(hubRadius + 0.12, radius * rimInnerFrac);
    const sector = (Math.PI * 2) / spokes;

    for (let i = 0; i < spokes; i++) {
      const startA = i * sector + sector * 0.18;
      const endA = i * sector + sector * 0.82;
      const hole = new THREE.Path();
      const segments = 12;

      hole.moveTo(rimInner * Math.cos(startA), rimInner * Math.sin(startA));
      for (let k = 1; k <= segments; k++) {
        const a = startA + (endA - startA) * (k / segments);
        hole.lineTo(rimInner * Math.cos(a), rimInner * Math.sin(a));
      }
      hole.lineTo(hubRadius * Math.cos(endA), hubRadius * Math.sin(endA));
      for (let k = segments - 1; k >= 0; k--) {
        const a = startA + (endA - startA) * (k / segments);
        hole.lineTo(hubRadius * Math.cos(a), hubRadius * Math.sin(a));
      }
      hole.closePath();
      s.holes.push(hole);
    }

    return s;
  };

  const extrudedMesh = (
    shape: THREE.Shape,
    depth: number,
    material: THREE.Material,
    bevel = true
  ): THREE.Mesh => {
    const geo = new THREE.ExtrudeGeometry(shape, {
      depth,
      bevelEnabled: bevel,
      bevelThickness: depth * 0.12,
      bevelSize: Math.min(0.09, depth * 0.22),
      bevelSegments: 2,
      curveSegments: 24,
      steps: 1
    });
    geo.rotateX(-Math.PI / 2);
    geo.computeVertexNormals();
    return new THREE.Mesh(geo, material);
  };

  const cylinderMesh = (
    radius: number,
    height: number,
    material: THREE.Material,
    radialSegments = 32
  ): THREE.Mesh => {
    const geo = new THREE.CylinderGeometry(radius, radius, height, radialSegments, 1, false);
    return new THREE.Mesh(geo, material);
  };

  const torusMesh = (
    radius: number,
    tube: number,
    material: THREE.Material
  ): THREE.Mesh => {
    const geo = new THREE.TorusGeometry(radius, tube, 16, 48);
    geo.rotateX(-Math.PI / 2);
    return new THREE.Mesh(geo, material);
  };

  const addSpiral = (
    radiusStart: number,
    radiusEnd: number,
    turns: number,
    width: number,
    material: THREE.Material
  ): THREE.Mesh => {
    const total = turns * Math.PI * 2;
    const samples = 220;
    const outer: Array<[number, number]> = [];
    const inner: Array<[number, number]> = [];

    for (let i = 0; i <= samples; i++) {
      const a = (i / samples) * total;
      const r = radiusStart + (radiusEnd - radiusStart) * (i / samples);
      outer.push([r * Math.cos(a), r * Math.sin(a)]);
      inner.push([(r - width) * Math.cos(a), (r - width) * Math.sin(a)]);
    }

    const pts: Array<[number, number]> = [...outer, ...inner.slice().reverse()];
    const shape = shapeFromXZ(pts);
    return extrudedMesh(shape, 0.045, material, false);
  };

  const makeHandShape = (length: number, width: number): THREE.Shape => {
    const s = new THREE.Shape();
    s.moveTo(-width * 0.45, 0);
    s.lineTo(-width * 0.25, length * 0.12);
    s.lineTo(-width * 0.18, length * 0.78);
    s.lineTo(-width * 0.55, length * 0.92);
    s.lineTo(0, length);
    s.lineTo(width * 0.55, length * 0.92);
    s.lineTo(width * 0.18, length * 0.78);
    s.lineTo(width * 0.25, length * 0.12);
    s.lineTo(width * 0.45, 0);
    s.closePath();
    return s;
  };

  const makeForkShape = (): THREE.Shape => {
    return shapeFromXZ([
      [-0.22, -0.72],
      [0.22, -0.72],
      [0.32, -0.38],
      [0.62, -0.20],
      [0.72, -0.02],
      [0.48, 0.10],
      [0.26, 0.05],
      [0.18, 0.36],
      [0.05, 0.56],
      [-0.05, 0.56],
      [-0.18, 0.36],
      [-0.26, 0.05],
      [-0.48, 0.10],
      [-0.72, -0.02],
      [-0.62, -0.20],
      [-0.32, -0.38]
    ]);
  };

  // Major positions in mm.  x-z plane.
  const centerPos = new THREE.Vector2(0, 0);
  const barrelPos = new THREE.Vector2(-3.637, 2.1);
  const thirdPos = new THREE.Vector2(3.897, -2.25);
  const fourthPos = new THREE.Vector2(6.022, 1.431);
  const escapePos = new THREE.Vector2(2.652, 4.259);
  const balancePos = new THREE.Vector2(7.0, 5.5);

  const barrelRadius = MODULE * 72 / 2;
  const centerRadius = MODULE * 80 / 2;
  const thirdRadius = MODULE * 75 / 2;
  const fourthRadius = MODULE * 80 / 2;
  const escapeRadius = MODULE * 15 / 2;

  const barrelData: WheelData = {
    teeth: 72,
    pinion: 0,
    radius: barrelRadius,
    pinionRadius: 0
  };
  const centerData: WheelData = {
    teeth: 80,
    pinion: 12,
    radius: centerRadius,
    pinionRadius: MODULE * 12 / 2
  };
  const thirdData: WheelData = {
    teeth: 75,
    pinion: 10,
    radius: thirdRadius,
    pinionRadius: MODULE * 10 / 2
  };
  const fourthData: WheelData = {
    teeth: 80,
    pinion: 10,
    radius: fourthRadius,
    pinionRadius: MODULE * 10 / 2
  };
  const escapeData: WheelData = {
    teeth: 15,
    pinion: 8,
    radius: escapeRadius,
    pinionRadius: MODULE * 8 / 2
  };

  // Main plate.
  const plateShape = circleShape(18, 96);
  const plateGeo = new THREE.ExtrudeGeometry(plateShape, {
    depth: 1.1,
    bevelEnabled: true,
    bevelThickness: 0.08,
    bevelSize: 0.18,
    bevelSegments: 2,
    curveSegments: 96,
    steps: 1
  });
  plateGeo.rotateX(-Math.PI / 2);
  plateGeo.computeVertexNormals();
  const mainPlate = new THREE.Mesh(plateGeo, plateMat);
  mainPlate.position.set(0, -1.1, 0);
  addPart(mainPlate, 'main_plate');

  // Bridges: skeletonized narrow bars, so the wheel train remains visible.
  const trainBridge1 = extrudedMesh(capsuleShape([0, 0], [3.897, -2.25], 0.75), 0.28, bridgeMat);
  trainBridge1.position.set(0, 2.86, 0);
  addPart(trainBridge1, 'train_bridge_1');

  const trainBridge2 = extrudedMesh(capsuleShape([3.897, -2.25], [6.022, 1.431], 0.75), 0.28, bridgeMat);
  trainBridge2.position.set(0, 2.86, 0);
  addPart(trainBridge2, 'train_bridge_2');

  const trainBridge3 = extrudedMesh(capsuleShape([6.022, 1.431], [2.652, 4.259], 0.72), 0.28, bridgeMat);
  trainBridge3.position.set(0, 2.86, 0);
  addPart(trainBridge3, 'train_bridge_3');

  const barrelBridge = extrudedMesh(capsuleShape([-5.4, 2.9], [-1.8, 1.45], 0.9), 0.28, bridgeMat);
  barrelBridge.position.set(0, 2.95, 0);
  addPart(barrelBridge, 'barrel_bridge');

  const balanceCock = extrudedMesh(capsuleShape([1.8, 2.2], [7.0, 5.5], 1.0), 0.32, bridgeMat);
  balanceCock.position.set(0, 3.36, 0);
  addPart(balanceCock, 'balance_cock');

  const palletBridge = extrudedMesh(capsuleShape([3.6, 3.6], [4.8, 5.0], 0.62), 0.24, bridgeMat);
  palletBridge.position.set(0, 2.95, 0);
  addPart(palletBridge, 'pallet_bridge');

  // Engraving on the train bridge.
  const engravingGeo = new THREE.PlaneGeometry(7.2, 1.65);
  engravingGeo.rotateX(-Math.PI / 2);
  const trainBridgeEngraving = new THREE.Mesh(engravingGeo, engravingMat);
  trainBridgeEngraving.position.set(2.9, 3.15, 0.1);
  trainBridgeEngraving.castShadow = false;
  addPart(trainBridgeEngraving, 'train_bridge_engraving');

  // Barrel and mainspring.
  const barrelShape = makeGearShape(72, barrelRadius, null);
  const barrelHole = new THREE.Path();
  barrelHole.absarc(0, 0, 2.45, 0, Math.PI * 2, true);
  barrelShape.holes.push(barrelHole);
  const mainspringBarrel = extrudedMesh(barrelShape, 1.0, brassMat);
  mainspringBarrel.position.set(barrelPos.x, 0.18, barrelPos.y);
  mainspringBarrel.userData = barrelData;
  addPart(mainspringBarrel, 'mainspring_barrel');

  const mainspring = addSpiral(0.75, 2.36, 4.2, 0.42, bluedMat);
  mainspring.position.set(barrelPos.x, 0.38, barrelPos.y);
  addPart(mainspring, 'mainspring');

  const arbor = cylinderMesh(0.16, 2.25, polishedSteelMat, 24);
  arbor.position.set(barrelPos.x, 0.35, barrelPos.y);
  addPart(arbor, 'arbor');

  // Going train wheels and their pinions.
  const centerWheel = extrudedMesh(makeGearShape(80, centerRadius, 5), 0.26, polishedSteelMat);
  centerWheel.position.set(centerPos.x, 1.18, centerPos.y);
  centerWheel.userData = centerData;
  addPart(centerWheel, 'center_wheel');

  const centerPinion = extrudedMesh(makeGearShape(12, centerData.pinionRadius, null), 0.36, polishedSteelMat, false);
  centerPinion.position.set(centerPos.x, 0.52, centerPos.y);
  centerPinion.userData = centerData;
  addPart(centerPinion, 'center_pinion');

  const thirdWheel = extrudedMesh(makeGearShape(75, thirdRadius, 5), 0.26, polishedSteelMat);
  thirdWheel.position.set(thirdPos.x, 1.63, thirdPos.y);
  thirdWheel.userData = thirdData;
  addPart(thirdWheel, 'third_wheel');

  const thirdPinion = extrudedMesh(makeGearShape(10, thirdData.pinionRadius, null), 0.36, polishedSteelMat, false);
  thirdPinion.position.set(thirdPos.x, 1.18, thirdPos.y);
  thirdPinion.userData = thirdData;
  addPart(thirdPinion, 'third_pinion');

  const fourthWheel = extrudedMesh(makeGearShape(80, fourthRadius, 5), 0.26, polishedSteelMat);
  fourthWheel.position.set(fourthPos.x, 1.95, fourthPos.y);
  fourthWheel.userData = fourthData;
  addPart(fourthWheel, 'fourth_wheel');

  const fourthPinion = extrudedMesh(makeGearShape(10, fourthData.pinionRadius, null), 0.36, polishedSteelMat, false);
  fourthPinion.position.set(fourthPos.x, 1.63, fourthPos.y);
  fourthPinion.userData = fourthData;
  addPart(fourthPinion, 'fourth_pinion');

  const escapeWheel = extrudedMesh(makeGearShape(15, escapeRadius, 4), 0.24, polishedSteelMat);
  escapeWheel.position.set(escapePos.x, 2.28, escapePos.y);
  escapeWheel.userData = escapeData;
  addPart(escapeWheel, 'escape_wheel');

  const escapePinion = extrudedMesh(makeGearShape(8, escapeData.pinionRadius, null), 0.34, polishedSteelMat, false);
  escapePinion.position.set(escapePos.x, 1.95, escapePos.y);
  escapePinion.userData = escapeData;
  addPart(escapePinion, 'escape_pinion');

  // Escapement.
  const palletPivotX = escapePos.x + 1.85;
  const palletPivotZ = escapePos.y + 1.25;

  const palletFork = extrudedMesh(makeForkShape(), 0.22, polishedSteelMat);
  palletFork.position.set(palletPivotX, 2.52, palletPivotZ);
  addPart(palletFork, 'pallet_fork');

  const palletStone1 = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.14, 0.24), rubyMat);
  palletStone1.position.set(palletPivotX - 0.62, 2.62, palletPivotZ - 0.14);
  palletStone1.rotation.y = 0.25;
  addPart(palletStone1, 'pallet_stone_1');

  const palletStone2 = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.14, 0.24), rubyMat);
  palletStone2.position.set(palletPivotX - 0.62, 2.62, palletPivotZ + 0.14);
  palletStone2.rotation.y = -0.25;
  addPart(palletStone2, 'pallet_stone_2');

  const balanceWheel = extrudedMesh(makeSpokedDiscShape(4.45, 3, 0.78, 0.22), 0.36, polishedSteelMat);
  balanceWheel.position.set(balancePos.x, 3.05, balancePos.y);
  addPart(balanceWheel, 'balance_wheel');

  // Balance rim screws, as children so they rotate with the balance.
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.35;
    const screw = cylinderMesh(0.12, 0.1, bluedMat, 16);
    screw.name = `balance_rim_screw_${i + 1}`;
    screw.position.set(Math.cos(a) * 3.95, 0.23, Math.sin(a) * 3.95);
    screw.castShadow = true;
    screw.receiveShadow = true;
    balanceWheel.add(screw);
  }

  const hairspring = addSpiral(0.55, 2.72, 5.15, 0.035, bluedMat);
  hairspring.position.set(balancePos.x, 2.78, balancePos.y);
  addPart(hairspring, 'hairspring');

  const stud = cylinderMesh(0.12, 0.28, polishedSteelMat, 20);
  const studAngle = 0.25;
  stud.position.set(
    balancePos.x + Math.cos(studAngle) * 2.78,
    2.82,
    balancePos.y + Math.sin(studAngle) * 2.78
  );
  addPart(stud, 'stud');

  // Winding mechanism.
  const ratchetWheel = extrudedMesh(makeGearShape(30, 1.5, null), 0.3, bluedMat);
  ratchetWheel.position.set(barrelPos.x, 2.55, barrelPos.y);
  addPart(ratchetWheel, 'ratchet_wheel');

  const click = extrudedMesh(
    shapeFromXZ([
      [-0.22, -0.55],
      [0.22, -0.55],
      [0.35, -0.12],
      [0.24, 0.42],
      [0.08, 0.55],
      [-0.08, 0.55],
      [-0.24, 0.42],
      [-0.35, -0.12]
    ]),
    0.16,
    polishedSteelMat
  );
  click.position.set(barrelPos.x + 1.75, 2.55, barrelPos.y + 1.45);
  addPart(click, 'click');

  const stem = cylinderMesh(0.18, 4.8, polishedSteelMat, 24);
  stem.rotation.z = Math.PI / 2;
  stem.position.set(16.5, 1.05, 0);
  addPart(stem, 'stem');

  const crown = cylinderMesh(1.35, 1.05, steelMat, 48);
  crown.rotation.z = Math.PI / 2;
  crown.position.set(19.1, 1.05, 0);
  addPart(crown, 'crown');

  const crownRidge = torusMesh(1.36, 0.055, polishedSteelMat);
  crownRidge.rotation.z = Math.PI / 2;
  crownRidge.position.set(19.1, 1.05, 0);
  addPart(crownRidge, 'crown_ridge');

  const settingLever = extrudedMesh(
    shapeFromXZ([
      [-1.2, -0.32],
      [1.2, -0.32],
      [1.45, -0.08],
      [1.4, 0.18],
      [0.5, 0.3],
      [-0.2, 0.62],
      [-0.65, 0.55],
      [-1.1, 0.22]
    ]),
    0.16,
    polishedSteelMat
  );
  settingLever.position.set(15.3, 1.28, 0.25);
  settingLever.rotation.y = 0.25;
  addPart(settingLever, 'setting_lever');

  // Motion works: cannon pinion -> minute wheel -> hour wheel.
  const cannonPinion = extrudedMesh(makeGearShape(10, MODULE * 10 / 2, null), 0.34, polishedSteelMat, false);
  cannonPinion.position.set(centerPos.x, 3.78, centerPos.y);
  addPart(cannonPinion, 'cannon_pinion');

  const minuteWheelPos = new THREE.Vector2(centerPos.x + 2.0, centerPos.y);
  const minuteWheel = extrudedMesh(makeGearShape(30, MODULE * 30 / 2, 4), 0.24, polishedSteelMat);
  minuteWheel.position.set(minuteWheelPos.x, 3.78, minuteWheelPos.y);
  addPart(minuteWheel, 'minute_wheel');

  const minuteWheelPinion = extrudedMesh(makeGearShape(10, MODULE * 10 / 2, null), 0.32, polishedSteelMat, false);
  minuteWheelPinion.position.set(minuteWheelPos.x, 3.92, minuteWheelPos.y);
  addPart(minuteWheelPinion, 'minute_wheel_pinion');

  const hourWheelPos = new THREE.Vector2(minuteWheelPos.x - 1.25, minuteWheelPos.y + 2.165);
  const hourWheel = extrudedMesh(makeGearShape(40, MODULE * 40 / 2, 4), 0.24, polishedSteelMat);
  hourWheel.position.set(hourWheelPos.x, 3.92, hourWheelPos.y);
  addPart(hourWheel, 'hour_wheel');

  // Hands.
  const minuteHand = extrudedMesh(makeHandShape(8.2, 0.55), 0.12, bluedMat);
  minuteHand.position.set(centerPos.x, 4.38, centerPos.y);
  addPart(minuteHand, 'minute_hand');

  const hourHand = extrudedMesh(makeHandShape(5.8, 0.8), 0.14, bluedMat);
  hourHand.position.set(centerPos.x, 4.52, centerPos.y);
  addPart(hourHand, 'hour_hand');

  const secondHand = extrudedMesh(makeHandShape(7.0, 0.22), 0.08, bluedMat);
  secondHand.position.set(fourthPos.x, 4.38, fourthPos.y);
  addPart(secondHand, 'second_hand');

  // Jewels and chatons.
  type JewelPlacement = { x: number; z: number; y: number };
  const jewelPlacements: JewelPlacement[] = [
    { x: barrelPos.x, z: barrelPos.y, y: 0.06 },          // 1
    { x: centerPos.x, z: centerPos.y, y: 0.06 },          // 2
    { x: thirdPos.x, z: thirdPos.y, y: 0.06 },            // 3
    { x: fourthPos.x, z: fourthPos.y, y: 0.06 },          // 4
    { x: escapePos.x, z: escapePos.y, y: 0.06 },          // 5
    { x: palletPivotX, z: palletPivotZ, y: 0.06 },        // 6
    { x: balancePos.x, z: balancePos.y, y: 0.06 },        // 7
    { x: balancePos.x, z: balancePos.y, y: 3.38 },        // 8
    { x: centerPos.x, z: centerPos.y, y: 3.68 },          // 9
    { x: minuteWheelPos.x, z: minuteWheelPos.y, y: 3.68 },// 10
    { x: hourWheelPos.x, z: hourWheelPos.y, y: 3.68 },    // 11
    { x: barrelPos.x, z: barrelPos.y, y: 2.9 },           // 12
    { x: centerPos.x, z: centerPos.y, y: 2.9 },           // 13
    { x: thirdPos.x, z: thirdPos.y, y: 2.9 },             // 14
    { x: fourthPos.x, z: fourthPos.y, y: 2.9 },           // 15
    { x: escapePos.x, z: escapePos.y, y: 2.9 },           // 16
    { x: palletPivotX, z: palletPivotZ, y: 2.9 }          // 17
  ];

  jewelPlacements.forEach((p, i) => {
    const chaton = torusMesh(0.27, 0.06, goldChatonMat);
    chaton.position.set(p.x, p.y - 0.015, p.z);
    addPart(chaton, `chaton_${i + 1}`);

    const jewel = torusMesh(0.145, 0.045, rubyMat);
    jewel.position.set(p.x, p.y + 0.025, p.z);
    addPart(jewel, `jewel_${i + 1}`);
  });

  // Screws with slots.
  const screwPositions: Array<[number, number]> = [
    [0.1, -0.35],
    [3.2, -1.4],
    [5.4, 1.2],
    [-3.0, 2.7],
    [1.4, 4.4],
    [7.6, 4.9]
  ];

  screwPositions.forEach(([sx, sz], i) => {
    const screw = cylinderMesh(0.42, 0.16, bluedMat, 24);
    screw.position.set(sx, 3.22, sz);
    addPart(screw, `screw_${i + 1}`);

    const slot = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.035, 0.055), darkBluedMat);
    slot.name = `screw_${i + 1}_slot`;
    slot.position.set(sx, 3.31, sz);
    slot.rotation.y = (i * 0.73) % Math.PI;
    slot.castShadow = true;
    slot.receiveShadow = true;
    screw.add(slot);
  });

  finalizePartTransforms();

  const watch: WatchAPI = {
    parts,
    paused: false,
    reset: () => {
      simTime = 0;
      applyStateToMeshes();
    },
    step: (dt: number) => {
      simTime += dt;
    },
    state: () => computeState(),
    explode: (f: number) => {
      const clamped = Math.max(0, Math.min(1, f));
      explosionCurrent = clamped;
      explosionTarget = clamped;
      applyExplosion(clamped);
    }
  };

  let simTime = 0;
  let explosionCurrent = 0;
  let explosionTarget = 0;

  const computeState = (): WatchState => {
    const t = simTime;
    const k = Math.floor(5 * t);
    const tau = k / 5;

    const centerPinionLeaves = (centerWheel.userData as WheelData).pinion;
    const centerTeeth = (centerWheel.userData as WheelData).teeth;
    const thirdTeeth = (thirdWheel.userData as WheelData).teeth;
    const fourthPinionLeaves = (fourthWheel.userData as WheelData).pinion;
    const barrelTeeth = (mainspringBarrel.userData as WheelData).teeth;

    const balance = 1.2 * Math.PI * Math.sin(2 * Math.PI * 2.5 * t);
    const pallet = 0.2 * (k % 2 === 0 ? 1 : -1);
    const escape = -k * (2 * Math.PI / 30);
    const fourth = 2 * Math.PI * tau / 60;
    const third = -fourth * fourthPinionLeaves / thirdTeeth;
    const center = 2 * Math.PI * tau / 3600;
    const barrel = -center * centerPinionLeaves / barrelTeeth;
    const second = fourth;
    const minute = center;
    const hour = minute / 12;

    // Keep ratios referenced by the wheel data in sync without changing the exact formulas.
    void centerTeeth;

    return {
      t,
      balance,
      pallet,
      escape,
      fourth,
      third,
      center,
      barrel,
      second,
      minute,
      hour
    };
  };

  const applyStateToMeshes = (): void => {
    const s = computeState();

    mainspringBarrel.rotation.y = s.barrel;
    centerWheel.rotation.y = s.center;
    centerPinion.rotation.y = s.center;
    thirdWheel.rotation.y = s.third;
    thirdPinion.rotation.y = s.third;
    fourthWheel.rotation.y = s.fourth;
    fourthPinion.rotation.y = s.fourth;
    escapeWheel.rotation.y = s.escape;
    escapePinion.rotation.y = s.escape;
    palletFork.rotation.y = s.pallet;
    balanceWheel.rotation.y = s.balance;
    mainspring.rotation.y = s.barrel;
    hairspring.rotation.y = s.balance * 0.22;

    const breath = 1 + 0.035 * (s.balance / (1.2 * Math.PI));
    hairspring.scale.set(breath, 1, breath);

    cannonPinion.rotation.y = s.minute;
    minuteWheel.rotation.y = -s.minute * 3.0;
    minuteWheelPinion.rotation.y = -s.minute * 3.0;
    hourWheel.rotation.y = s.hour;

    minuteHand.rotation.y = s.minute;
    hourHand.rotation.y = s.hour;
    secondHand.rotation.y = s.second;

    // The click is stationary while running, holding the ratchet wheel.
  };

  const applyExplosion = (f: number): void => {
    parts.forEach((p, i) => {
      const base = assembledPositions[i];
      const dir = explodeDirections[i];
      const dist = explodeDistances[i];
      p.position.copy(base).addScaledVector(dir, dist * f);
    });
  };

  const updateExplosionAnimation = (delta: number): void => {
    if (Math.abs(explosionCurrent - explosionTarget) < 0.0001) {
      explosionCurrent = explosionTarget;
      return;
    }
    const direction = Math.sign(explosionTarget - explosionCurrent);
    const speed = 1.35;
    const change = direction * Math.min(Math.abs(explosionTarget - explosionCurrent), speed * delta);
    explosionCurrent += change;
    if (Math.abs(explosionTarget - explosionCurrent) < 0.0005) explosionCurrent = explosionTarget;
    applyExplosion(explosionCurrent);
  };

  const toggleExplode = (): void => {
    explosionTarget = explosionTarget > 0.5 ? 0 : 1;
    button.textContent = explosionTarget > 0.5 ? 'Assemble (E)' : 'Explode (E)';
  };

  // Overlay UI.
  const button = document.createElement('button');
  button.textContent = 'Explode (E)';
  button.style.position = 'fixed';
  button.style.left = '18px';
  button.style.top = '18px';
  button.style.zIndex = '20';
  button.style.padding = '9px 14px';
  button.style.borderRadius = '8px';
  button.style.border = '1px solid rgba(255,255,255,0.25)';
  button.style.background = 'rgba(18,22,28,0.8)';
  button.style.color = '#e8f0ff';
  button.style.font = '600 13px system-ui, sans-serif';
  button.style.cursor = 'pointer';
  button.style.backdropFilter = 'blur(6px)';
  button.addEventListener('click', toggleExplode);
  document.body.appendChild(button);

  window.addEventListener('keydown', (ev: KeyboardEvent) => {
    if (ev.key.toLowerCase() === 'e') {
      toggleExplode();
    }
  });

  const labelDefs: Array<{ part: THREE.Object3D; text: string }> = [
    { part: mainspringBarrel, text: 'mainspring barrel 72t' },
    { part: centerWheel, text: 'center wheel 80t / pinion 12' },
    { part: thirdWheel, text: 'third wheel 75t / pinion 10' },
    { part: fourthWheel, text: 'fourth wheel 80t / pinion 10' },
    { part: escapeWheel, text: 'escape wheel 15t / pinion 8' },
    { part: palletFork, text: 'pallet fork (beat flip)' },
    { part: balanceWheel, text: 'balance 2.5 Hz / 216°' },
    { part: hairspring, text: 'hairspring breathes' },
    { part: cannonPinion, text: 'motion works 12:1' },
    { part: crown, text: 'crown / stem' }
  ];

  const labels: Array<{ el: HTMLDivElement; part: THREE.Object3D; text: string }> = [];
  const labelContainer = document.createElement('div');
  labelContainer.style.position = 'fixed';
  labelContainer.style.inset = '0';
  labelContainer.style.pointerEvents = 'none';
  labelContainer.style.zIndex = '10';
  document.body.appendChild(labelContainer);

  for (const def of labelDefs) {
    const el = document.createElement('div');
    el.textContent = def.text;
    el.style.position = 'absolute';
    el.style.transform = 'translate(-50%, -50%)';
    el.style.font = '500 11px system-ui, sans-serif';
    el.style.color = '#dfe8ff';
    el.style.background = 'rgba(8,12,18,0.72)';
    el.style.border = '1px solid rgba(160,190,255,0.24)';
    el.style.borderRadius = '5px';
    el.style.padding = '3px 6px';
    el.style.whiteSpace = 'nowrap';
    el.style.backdropFilter = 'blur(3px)';
    labelContainer.appendChild(el);
    labels.push({ el, part: def.part, text: def.text });
  }

  const updateLabels = (): void => {
    const v = new THREE.Vector3();
    const w = window.innerWidth;
    const h = window.innerHeight;

    labels.forEach(({ el, part }) => {
      part.getWorldPosition(v);
      v.project(camera);
      if (v.z < -1 || v.z > 1) {
        el.style.display = 'none';
        return;
      }
      const x = (v.x * 0.5 + 0.5) * w;
      const y = (-v.y * 0.5 + 0.5) * h;
      el.style.display = 'block';
      el.style.left = `${x}px`;
      el.style.top = `${y}px`;
    });
  };

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
    composer.setSize(window.innerWidth, window.innerHeight);
    bokehPass.uniforms['focus'].value = Math.max(8, camera.position.distanceTo(controls.target) * 0.85);
  });

  bokehPass.uniforms['focus'].value = Math.max(8, camera.position.distanceTo(controls.target) * 0.85);

  let lastTime = performance.now();
  let firstFrame = true;

  renderer.setAnimationLoop((timeMs: number) => {
    const now = typeof timeMs === 'number' ? timeMs : performance.now();
    const delta = Math.max(0, Math.min((now - lastTime) / 1000, 0.1));
    lastTime = now;

    if (!watch.paused) {
      watch.step(Math.min(delta, 1 / 30));
    }

    updateExplosionAnimation(delta);
    applyStateToMeshes();
    controls.update();

    bokehPass.uniforms['focus'].value = Math.max(8, camera.position.distanceTo(controls.target) * 0.85);

    updateLabels();
    composer.render();

    if (firstFrame) {
      firstFrame = false;
      (window as any).__ready = true;
    }
  });

  (window as any).__scene = scene;
  (window as any).__camera = camera;
  (window as any).__renderer = renderer;
  (window as any).__watch = watch;

  applyStateToMeshes();
  applyExplosion(0);
})();
```