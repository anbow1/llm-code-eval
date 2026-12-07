We need answer single ts code block. Need build correct. Need think deeply color pipeline.

We need satisfy exact inverse on screen. Three current versions. Need custom shader inversion. EffectComposer render targets likely HalfFloat linear. RenderPass renders scene into linear target? Renderer outputColorSpace SRGB, but render target texture colorSpace? EffectComposer creates WebGLRenderTarget with type HalfFloatType, colorSpace? In recent three, RenderPass renders to readBuffer; renderer outputColorSpace conversion only when rendering to screen? Actually WebGLRenderer output color space conversion occurs in shader based on render target texture colorSpace? Need know. EffectComposer with OutputPass handles tone mapping and color space conversion. Standard pipeline: RenderPass -> effects in linear -> OutputPass converts linear to sRGB. To get exact inverse of no-effect screen, need invert in sRGB space, not linear, because no effect screen colors are sRGB encoded values. If invert linear then OutputPass encode, result not exact inverse generally. Need custom shader that converts linear to sRGB, invert, then maybe output linear? But OutputPass will encode again. Better custom shader takes linear input, converts to sRGB, inverts, then converts back to linear, then OutputPass encodes to sRGB. Or custom shader output already sRGB and set? OutputPass always applies. Could custom shader do linearToSRGB, invert, sRGBToLinear, then OutputPass. Need account OutputPass tone mapping? No toneMapping default NoToneMapping. OutputPass shader includes tone mapping and colorspace. Renderer toneMapping default NoToneMapping. So exact.

Alternative custom shader receives already sRGB? Render target maybe SRGB? But EffectComposer target colorSpace? Let's inspect. Need code compile strict. Imports:
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } ...
import { ShaderPass } ...
import { OutputPass } ...
Types available? three package includes addons types? With moduleResolution maybe. We just provide code.

Need renderer set outputColorSpace = THREE.SRGBColorSpace (default). toneMapping NoToneMapping. scene background color 0x336699. Note THREE.Color(0x336699) in current three with ColorManagement enabled converts hex sRGB to linear internally. Background rendered linear. White sphere MeshBasicMaterial white linear 1. Output no effect sRGB background #336699, sphere white. Inversion target #cc9966, black.

Custom shader:
uniforms tDiffuse, maybe no.
vertex standard.
fragment:
uniform sampler2D tDiffuse;
varying vec2 vUv;
vec3 linearToSRGB(vec3 c) { ... }
vec3 sRGBToLinear(vec3 c)...
void main() {
 vec4 tex = texture2D(tDiffuse, vUv);
 vec3 srgb = linearToSRGB(tex.rgb);
 vec3 inv = vec3(1.0) - srgb;
 gl_FragColor = vec4(sRGBToLinear(inv), tex.a);
}
Then OutputPass converts to sRGB. For background linear value corresponding #336699. linearToSRGB recovers #336699 normalized, invert #cc9966 normalized, sRGBToLinear, OutputPass encode returns #cc9966. White -> srgb 1 invert 0 -> linear 0 output black. Good.

Need consider alpha? background alpha 1. Fine.

But OutputPass also toneMapping. NoToneMapping. Need set renderer.toneMapping = THREE.NoToneMapping. outputColorSpace default SRGB but set.

EffectComposer size. renderer.setPixelRatio? Requirement size window inner. We can set pixel ratio min(devicePixelRatio,2). composer.setPixelRatio? EffectComposer has setPixelRatio. On resize renderer.setSize, composer.setSize. If pixel ratio set, composer.setPixelRatio. Need camera aspect.

Animation loop with composer.render(delta?) composer.render(deltaTime) accepted. Use clock. First frame ready after render. setAnimationLoop. Need set __ready after first frame. Use boolean.

Potential issue custom ShaderPass's material output color space? ShaderPass renders to screen? Actually composer last pass OutputPass renderToScreen. ShaderPass intermediate. ShaderMaterial doesn't apply output color conversion automatically? ShaderMaterial fragment no colorspace_fragment unless included. We manually. Good.

Need ensure OutputPass sees linear. Our shader outputs linear. Good.

Could simplify custom shader with functions. Need GLSL1 syntax. Use texture2D. ShaderPass default.

Need maybe renderer.autoClear? composer handles.

Need no external assets.

Need expose __composer.

Need code only. But must be complete TS strict. Potential TS issues with window any okay. `const clock = new THREE.Clock();` etc.

Need import addons path compile. Fine.

Let's craft.

Potential exactness: THREE.ColorManagement conversion. `new THREE.Color(0x336699)` converts to linear working. MeshBasicMaterial color white. Background rendered with renderer output? RenderPass to render target. In three r152+, WebGLRenderer outputColorSpace only applied when rendering to screen? Let's verify: WebGLPrograms getParameters outputColorSpace = currentRenderTarget === null ? renderer.outputColorSpace : (currentRenderTarget.isXRRenderTarget ? currentRenderTarget.texture.colorSpace : LinearSRGBColorSpace). I recall for render target, outputColorSpace = LinearSRGBColorSpace unless target texture colorSpace? In recent. EffectComposer render target texture colorSpace default NoColorSpace? So RenderPass writes linear. OutputPass encodes. Good.

But custom shader input linear. yes.

Need maybe OutputPass applies sRGB transfer with `sRGBTransferOETF` and tone mapping. Exact.

Let's consider if OutputPass includes `colorspace_fragment` and tone mapping. It uses `toneMapping` define based renderer. NoToneMapping no. Good.

Need use `renderer.setAnimationLoop` and delta. `const delta = clock.getDelta();` first maybe 0. composer.render(delta). Set ready after first. Good.

Resize composer.setSize(width,height). If composer pixel ratio set? `composer.setPixelRatio(renderer.getPixelRatio())` in resize maybe. Constructor uses renderer size and pixel ratio? EffectComposer constructor sets pixel ratio renderer.getPixelRatio. On resize if pixel ratio changes? We can set. But requirement update composer size. Do both.

Potential strict issue `window as any` okay. `document.body.appendChild(renderer.domElement);`.

Need no HTML. CSS? not needed. Canvas display block maybe via style. Fine.

Let's answer code block only.