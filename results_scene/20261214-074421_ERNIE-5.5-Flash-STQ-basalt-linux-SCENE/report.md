# ERNIE-5.5-Flash-STQ-basalt-linux-SCENE

- Date: 2026-12-14 07:51
- Model: ernie-5.5-flash-preview-stq
- Endpoint: http://127.0.0.1:8080/v1 (preset none, temperature 1.0, max_tokens 98304, think default, effort medium)
- Total time: 7.4 min (generation 7.0 min)
- Tokens: 38445 total, 32323 of them thinking
- Speed: 92.7 tok/s decode, first token after 2.8 s on average
- Peak VRAM: 45.7 GB | Peak RAM: 86.0 GB (at start 85.5 GB) | Disk read: 0.1 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 100.0% |
| **Overall** | **100.0%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 100% | ok | 417.3 | 38445 | 32323 | 92.7 |

## s1_ocean_island — 100%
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
- PASS no_console_errors
