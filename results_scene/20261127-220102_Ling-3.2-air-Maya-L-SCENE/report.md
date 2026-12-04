# Ling-3.2-air-Maya-L-SCENE

- Date: 2026-11-27 22:08
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 98304, think default)
- Total time: 7.2 min (generation 6.8 min)
- Tokens: 43117 total, 33332 of them thinking
- Speed: 106.5 tok/s decode, first token after 2.5 s on average
- Peak VRAM: 31.2 GB | Peak RAM: 77.4 GB (at start 76.9 GB) | Disk read: 0.0 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 1 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 95.7% |
| **Overall** | **95.7%** |
| Only tasks it finished | 95.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 96% | ok | 407.2 | 43117 | 33332 | 106.5 |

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
  - note: generation got stuck repeating the same text (loop)
