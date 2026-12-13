# DeepSeek-V4.1-Flash-EXL3-2.68bpw-maya-linux-SCENE

- Date: 2026-12-13 23:31
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 98304, think default, effort high)
- Total time: 19.6 min (generation 19.0 min)
- Tokens: 54438 total, 32810 of them thinking
- Speed: 48.1 tok/s decode, first token after 8.6 s on average
- Peak VRAM: 46.1 GB | Peak RAM: 25.7 GB (at start 17.9 GB) | Disk read: 18.8 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 82.6% |
| **Overall** | **82.6%** |
| Only tasks it finished | 82.6% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 83% | ok | 1139.6 | 54438 | 32810 | 48.1 |

## s1_ocean_island — 83%
- PASS compiles_strict
- FAIL loads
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
- FAIL water_visible
- PASS island_lit
- PASS resize
- FAIL no_console_errors
  - note: __ready never became true
  - note: console.error: THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values. _PlaneGeometry
  - note: pageerror: Cannot read properties of undefined (reading 'value')
  - note: pageerror: Cannot read properties of undefined (reading 'value')
  - note: pageerror: Cannot read properties of undefined (reading 'value')
  - note: pageerror: Cannot read properties of undefined (reading 'value')
