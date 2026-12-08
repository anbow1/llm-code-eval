We need answer single ts code block nothing else. Need write complete TypeScript file strict compile. Need follow all. Need import * as THREE from 'three'; no addons needed. Create renderer append body. size, resize. setAnimationLoop. expose scene camera renderer. __ready after first frame. ShaderMaterial custom GLSL vertex fragment. PlaneGeometry 10 10 128 128 rotated flat XZ. Vertex displace based position and uTime. Fragment height varying color deep blue to white foam. Update uTime elapsed. Camera angled. No external assets.

Need ensure tsc strict zero errors. Potential issues with shader strings, uniforms typing. Use THREE.ShaderMaterial. PlaneGeometry rotateX(-Math.PI/2) or mesh.rotation.x. Requirement plane rotated to lie flat XZ. Could geometry.rotateX(-Math.PI/2), then vertex shader position xz. But displacement in vertex shader along y. If geometry rotated, position y ~0, x,z plane. Good. Alternatively mesh rotation and shader displace z then rotate; but varying height. Simpler geometry.rotateX(-Math.PI/2). Vertex shader:
uniform float uTime;
varying float vHeight;
void main() {
 vec3 p = position;
 float wave = sin(p.x * 1.8 + uTime * 1.2) * 0.18
            + sin(p.z * 2.3 - uTime * 0.9) * 0.14
            + sin((p.x + p.z) * 3.1 + uTime * 1.7) * 0.08;
 p.y += wave;
 vHeight = wave;
 gl_Position = projectionMatrix * modelViewMatrix * vec4(p,1.0);
}
Need normals? unlit no.

Fragment:
varying float vHeight;
void main() {
 float h = clamp(vHeight * 2.0 + 0.5, 0.0,1.0); // range maybe -0.4..0.4. Better normalize with smoothstep.
 vec3 deep = vec3(0.01,0.08,0.35);
 vec3 shallow = vec3(0.05,0.45,0.85);
 vec3 foam = vec3(1.0);
 float t = smoothstep(-0.25,0.25,vHeight);
 vec3 color = mix(deep, shallow, smoothstep(-0.3,0.05,vHeight));
 color = mix(color, foam, smoothstep(0.18,0.32,vHeight));
 gl_FragColor = vec4(color,1.0);
}
Need WebGL2? ShaderMaterial GLSL1 default gl_FragColor okay. Three r? latest maybe WebGL2 but shader compatibility. Fine.

Set scene background maybe dark. Camera at (7,6,9) lookAt(0,0,0). FOV 50. Plane 10. Camera angle. Need waves visible. Geometry 128 segments. Material side DoubleSide? Plane rotated, camera above, front side? PlaneGeometry normal +z, rotateX(-90) normal +y? RotateX -90 maps z to y? Rotation x -90: y' = y cos - z sin = z? Wait cos0, sin -1: y' = y*0 - z*(-1)=z, z'= y*(-1)+z*0=-y. Normal (0,0,1)->(0,1,0). yes up. Camera above sees front. side FrontSide fine. Could DoubleSide.

Need animate with elapsed time. renderer.setAnimationLoop((time) => { const elapsed = time / 1000; material.uniforms.uTime.value = elapsed; renderer.render(scene,camera); if first frame... }); time param DOMHighResTimeStamp number. First frame ready after render. Use let firstFrame = true. Set __ready true after first render. Need expose before loop. Types: (window as any). Fine.

Need append canvas. document.body.appendChild(renderer.domElement). CSS? no other HTML. Could set body margin? Not necessary but canvas display block maybe. No external. We can set renderer.setPixelRatio(Math.min(window.devicePixelRatio,2)). Size. Resize handler.

Potential strict issue: uniform type. const uniforms = { uTime: { value: 0 } }; material = new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader }); Type inference value number. Fine.

No unused? tsc no noUnused? strict doesn't include noUnused. Fine.

Need one complete TS file. Single code block. No explanation.

Let's craft robust.

Could use clock? Requirement elapsed time. setAnimationLoop time. Use time * 0.001. Good.

Need color by height low deep blue high white foam. varying height. Good.

Need maybe use derivatives? no.

Need camera aspect on resize. renderer.setSize. camera.aspect. updateProjectionMatrix.

Need renderer outputColorSpace? default. Shader colors maybe linear? ShaderMaterial no tone mapping? gl_FragColor direct. Fine.

Potential issue "After first frame is rendered, set __ready true." We set after renderer.render first callback. Good.

Need window.__scene etc. Use (window as any).__scene = scene; etc.

Need no addons. Good.

Let's final code only.