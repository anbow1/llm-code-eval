# Qwen4-35B-A3B-UD-Q4_K_XL-strata-medium-SCENE

- Date: 2026-12-04 22:28
- Model: local
- Endpoint: http://localhost:8080/v1 (preset qwen4-think, temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0, max_tokens 98304, think default, effort medium)
- Total time: 4.6 min (generation 4.2 min)
- Tokens: 74391 total, 63990 of them thinking
- Speed: 298.5 tok/s decode, first token after 2.8 s on average
- Peak VRAM: 29.4 GB | Peak RAM: 84.5 GB (at start 83.1 GB) | Disk read: 0.0 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 91.3% |
| **Overall** | **91.3%** |
| Only tasks it finished | 91.3% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 91% | ok | 252.0 | 74391 | 63990 | 298.5 |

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
- PASS sky_gradient
- FAIL water_animates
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

ERROR: 0:91: 'z' : vector field selection out of range
ERROR: 0:96: 'z' : vector field selection out of range
ERROR: 0:97: 'z' : vector field selection out of range
ERROR: 0:98: 'z' : vector field selection out of range
ERROR: 0:99: 'z' : vector field selection out of range
ERROR: 0:99: 'z' : vector field selection out of range
ERROR: 0:111: 'z' : vector field selection out of range
ERROR: 0:116: 'z' : vector field selection out of range
ERROR: 0:117: 'z' : vector field selection out of range
ERROR: 0:118: 'z' : vector field selection out of range
ERROR: 0:119: 'z' : vector field selection out of range
ERROR: 0:119: 'z' : vector field selection out of range
ERROR: 0:131: 'z' : vector field selection out of range
ERROR: 0:136: 'z' : vector field selection out of range
ERROR: 0:137: 'z' : vector field selection out of range
ERROR: 0:138: 'z' : vector field selection out of range
ERROR: 0:139: 'z' : vector field selection out of range
ERROR: 0:139: 'z' : vector field selection out of range
ERROR: 0:151: 'z' : vector field selection out of range
ERROR: 0:156: 'z' : vector field selection out of range
ERROR: 0:157: 'z' : vector field selection out of range
ERROR: 0:158: 'z' : vector field selection out of range
ERROR: 0:159: 'z' : vector field selection out of range
ERROR: 0:159: 'z' : vector field selection out of range

  86:     float om = 1.211434;
  87:     float QA = 1.871662;
  88:     float th = k * dot(D, p) - om * uTime;
  89:     float cs = cos(th), sn = sin(th);
  90:     disp.x += QA * D.x * cs;
> 91:     disp.z += QA * D.z * cs;
  92:     disp.y += A * sn;
  93:     float qAk = QA * k;
  94:     T.x -= qAk * D.x * D.x * sn;
  95:     T.y += A * k * D.x * cs;
  96:     T.z -= qAk * D.x * D.z * sn;
  97:     B.x -= qAk * D.x * D.z * sn;

