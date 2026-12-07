# ernie-5.5-flash-preview-mxfp4-high-ENG

- Date: 2026-12-07 20:19
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort high)
- Total time: 43.2 min (generation 42.8 min)
- Tokens: 105727 total, 93193 of them thinking
- Speed: 39.2 tok/s decode, first token after 5.5 s on average
- Peak VRAM: 31.1 GB | Peak RAM: 166.7 GB (at start 160.7 GB) | Disk read: 0.3 GB
- Tasks: 1/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 1 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 47.7% |
| **Overall** | **47.7%** |
| Only tasks it finished | 95.5% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 95% | ok | 2149.2 | 90832 | 78298 | 42.4 |
| e2_rocket_launch | 0% | no_answer | 418.3 | 14895~ | 14895 | 36.1 |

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
- FAIL parts_40_unique
- PASS jewels_17
- PASS explode_separates
- PASS train_ratios
- PASS gears_mesh
- PASS train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- PASS parts_visible
- PASS resize
- PASS no_console_errors

## e2_rocket_launch — 0%
- FAIL compiles_strict
- FAIL loads
- FAIL renders
- FAIL resize
- FAIL no_console_errors
  - note: model stopped inside its thinking and never wrote an answer
  - note: no code in the answer
