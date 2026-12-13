# ERNIE-5.5-Flash-MXFP4-basalt-linux-SCENE

- Date: 2026-12-13 19:10
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset none, temperature 1.0, max_tokens 98304, think default, effort medium)
- Total time: 12.6 min (generation 12.2 min)
- Tokens: 46433 total, 38270 of them thinking
- Speed: 63.7 tok/s decode, first token after 2.5 s on average
- Peak VRAM: 46.2 GB | Peak RAM: 140.7 GB (at start 140.3 GB) | Disk read: 0.0 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 95.7% |
| **Overall** | **95.7%** |
| Only tasks it finished | 95.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 96% | ok | 731.1 | 46433 | 38270 | 63.7 |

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
- FAIL island_lit
- PASS resize
- PASS no_console_errors
