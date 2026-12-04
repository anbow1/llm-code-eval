# Qwen4-35B-A3B-UD-Q6_K_XL-strata-xhigh-SCENE

- Date: 2026-12-04 22:32
- Model: local
- Endpoint: http://localhost:8080/v1 (preset qwen4-think, temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0, max_tokens 98304, think default, effort xhigh)
- Total time: 4.1 min (generation 3.5 min)
- Tokens: 67099 total, 57854 of them thinking
- Speed: 326.2 tok/s decode, first token after 2.7 s on average
- Peak VRAM: 29.4 GB | Peak RAM: 85.7 GB (at start 84.3 GB) | Disk read: 0.0 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 100.0% |
| **Overall** | **100.0%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 100% | ok | 208.3 | 67099 | 57854 | 326.2 |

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
