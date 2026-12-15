# DeepSeek-V4.1-Flash-1214-EXL3-2.9bpw-32k-maya-linux-ENG

- Date: 2026-12-15 16:16
- Model: local
- Endpoint: http://localhost:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default)
- Total time: 22.3 min (generation 21.7 min)
- Tokens: 54985 total, 32912 of them thinking
- Speed: 43.0 tok/s decode, first token after 24.1 s on average
- Peak VRAM: 46.2 GB | Peak RAM: 34.9 GB (at start 29.6 GB) | Disk read: 251.5 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 95.5% |
| **Overall** | **95.5%** |
| Only tasks it finished | 95.5% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 95% | ok | 1302.0 | 54985 | 32912 | 43.0 |

## e1_watch_unitas — 95%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS watch_api
- PASS balance_2_5_hz
- PASS balance_amplitude
- PASS balance_steady
- PASS escape_ticks
- PASS seconds_hand
- PASS minute_hand
- PASS hour_ratio
- PASS parts_40_unique
- PASS jewels_17
- PASS explode_separates
- PASS train_ratios
- PASS gears_mesh
- PASS train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- PASS parts_visible
- PASS resize
- FAIL no_console_errors
  - note: console.error: THREE.BufferGeometryUtils: .mergeGeometries() failed with geometry at index 1. All geometries must have compatible attributes; make sure index attribute exists among all geometries, or in none of them.
