# ernie-5.5-flash-preview-mxfp4-medium-SCENE

- Date: 2026-12-07 20:42
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 98304, think default, effort medium)
- Total time: 23.5 min (generation 23.1 min)
- Tokens: 40015 total, 33751 of them thinking
- Speed: 31.0 tok/s decode, first token after 94.1 s on average
- Peak VRAM: 31.2 GB | Peak RAM: 146.6 GB (at start 121.7 GB) | Disk read: 584.9 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 95.7% |
| **Overall** | **95.7%** |
| Only tasks it finished | 95.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 96% | ok | 1384.4 | 40015 | 33751 | 31.0 |

## s1_ocean_island — 96%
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
- PASS sky_gradient
- PASS water_animates
- PASS picture_rich
- PASS water_visible
- PASS island_lit
- PASS resize
- FAIL no_console_errors
  - note: console.error: THREE.WebGLProgram: Shader Error 0 - VALIDATE_STATUS false

Material Name: 
Material Type: ShaderMaterial

Program Info Log: Vertex shader is not compiled.
VERTEX

ERROR: 0:78: '{' : syntax error

  73:     varying vec3 vWorldPos;
  74:     varying vec3 vNormalW;
  75:     varying float vHeight;
  76: 
  77:     
> 78:   {
  79:     float ph0 = 0.241661 * dot(vec2(0.943858, 0.330350), pos.xz)
  80:       - 0.434990 * uTime + 0.000000;
  81:     h += 0.480000 * sin(ph0);
  82:     grad += 0.480000 * 0.241661 * cos(ph0)
  83:       * vec2(0.943858, 0.330350);
  84:   }

