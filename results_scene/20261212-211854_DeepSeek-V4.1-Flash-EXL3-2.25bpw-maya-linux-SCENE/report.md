# DeepSeek-V4.1-Flash-EXL3-2.25bpw-maya-linux-SCENE

- Date: 2026-12-12 21:35
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 98304, think default, effort high)
- Total time: 16.7 min (generation 16.4 min)
- Tokens: 39853 total, 32805 of them thinking
- Speed: 40.8 tok/s decode, first token after 6.4 s on average
- Peak VRAM: 46.0 GB | Peak RAM: 21.7 GB (at start 21.6 GB) | Disk read: 4.1 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 91.3% |
| **Overall** | **91.3%** |
| Only tasks it finished | 91.3% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 91% | ok | 982.6 | 39853 | 32805 | 40.8 |

## s1_ocean_island — 91%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS ocean_api
- PASS waves_move
- PASS waves_visible
- PASS boat_floats
- PASS boat_tilts
- PASS boat_built
- PASS boat_casts_shadow
- PASS palm_leaves
- PASS leaves_sway
- PASS island
- PASS shadows
- PASS fog_and_tone_mapping
- PASS camera_view
- FAIL sky_gradient
- PASS water_animates
- PASS picture_rich
- PASS water_visible
- PASS island_lit
- PASS resize
- FAIL no_console_errors
  - note: console.error: THREE.WebGLProgram: Shader Error 0 - VALIDATE_STATUS false

Material Name: 
Material Type: ShaderMaterial

Program Info Log: Fragment shader is not compiled.

FRAGMENT

ERROR: 0:236: 'toneMappingExposure' : redefinition
ERROR: 0:237: 'LinearToneMapping' : function already has a body
ERROR: 0:240: 'ReinhardToneMapping' : function already has a body
ERROR: 0:244: 'CineonToneMapping' : function already has a body
ERROR: 0:249: 'RRTAndODTFit' : function already has a body
ERROR: 0:254: 'ACESFilmicToneMapping' : function already has a body
ERROR: 0:269: 'LINEAR_REC2020_TO_LINEAR_SRGB' : redefinition
ERROR: 0:274: 'LINEAR_SRGB_TO_LINEAR_REC2020' : redefinition
ERROR: 0:279: 'agxDefaultContrastApprox' : function already has a body
ERROR: 0:290: 'AgXToneMapping' : function already has a body
ERROR: 0:315: 'NeutralToneMapping' : function already has a body
ERROR: 0:330: 'CustomToneMapping' : function already has a body
ERROR: 0:331: 'LinearTransferOETF' : function already has a body
ERROR: 0:334: 'sRGBTransferEOTF' : function already has a body
ERROR: 0:337: 'sRGBTransferOETF' : function already has a body

  231: 	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
  232: } // validated
  233: #ifndef saturate
  234: #define saturate( a ) clamp( a, 0.0, 1.0 )
  235: #endif
> 236: uniform float toneMappingExposure;
  237: vec3 LinearToneMapping( vec3 color ) {
  238: 	return saturate( toneMappingExposure * color );
  239: }
  240: vec3 ReinhardToneMapping( vec3 color ) {
  241: 	color *= toneMappingExposure;
  242: 	return saturate( color / ( vec3( 1.0 ) + color ) );
  - note: console.error: THREE.WebGLProgram: Shader Error 1282 - VALIDATE_STATUS false

Material Name: 
Material Type: ShaderMaterial

Program Info Log: Fragment shader is not compiled.

FRAGMENT

ERROR: 0:235: 'toneMappingExposure' : redefinition
ERROR: 0:236: 'LinearToneMapping' : function already has a body
ERROR: 0:239: 'ReinhardToneMapping' : function already has a body
ERROR: 0:243: 'CineonToneMapping' : function already has a body
ERROR: 0:248: 'RRTAndODTFit' : function already has a body
ERROR: 0:253: 'ACESFilmicToneMapping' : function already has a body
ERROR: 0:268: 'LINEAR_REC2020_TO_LINEAR_SRGB' : redefinition
ERROR: 0:273: 'LINEAR_SRGB_TO_LINEAR_REC2020' : redefinition
ERROR: 0:278: 'agxDefaultContrastApprox' : function already has a body
ERROR: 0:289: 'AgXToneMapping' : function already has a body
ERROR: 0:314: 'NeutralToneMapping' : function already has a body
ERROR: 0:329: 'CustomToneMapping' : function already has a body
ERROR: 0:330: 'LinearTransferOETF' : function already has a body
ERROR: 0:333: 'sRGBTransferEOTF' : function already has a body
ERROR: 0:336: 'sRGBTransferOETF' : function already has a body

  230: 	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
  231: } // validated
  232: #ifndef saturate
  233: #define saturate( a ) clamp( a, 0.0, 1.0 )
  234: #endif
> 235: uniform float toneMappingExposure;
  236: vec3 LinearToneMapping( vec3 color ) {
  237: 	return saturate( toneMappingExposure * color );
  238: }
  239: vec3 ReinhardToneMapping( vec3 color ) {
  240: 	color *= toneMappingExposure;
  241: 	return saturate( color / ( vec3( 1.0 ) + color ) );
