# 1214-Maya-XS-32k-regrade-ENG

- Date: 2026-12-15 19:43
- Model: local
- External answers: graded from results_engineering/20261215-122337_DeepSeek-V4.1-Flash-1214-Maya-XS-maya-linux-ENG/e1_watch_unitas/main.ts (made outside this harness; time and tokens as given in the optional <task_id>.json)
- Endpoint: http://localhost:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default)
- Total time: 0.2 min (generation 0.0 min)
- Tokens: 0 total, 0 of them thinking
- Speed: n/a decode, first token after n/a on average
- Peak VRAM: 1.7 GB | Peak RAM: 10.8 GB (at start 10.2 GB) | Disk read: 0.1 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 77.3% |
| **Overall** | **77.3%** |
| Only tasks it finished | 77.3% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 77% | ok | 0.0 | n/a | n/a | n/a |

## e1_watch_unitas — 77%
- FAIL compiles_strict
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
- FAIL train_ratios
- FAIL gears_mesh
- FAIL train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- FAIL parts_visible
- PASS resize
- PASS no_console_errors
  - note: src/e1_watch_unitas.ts(1845,3): error TS2300: Duplicate identifier 'paused'.
  - note: src/e1_watch_unitas.ts(1848,7): error TS1119: An object literal cannot have property and accessor with the same name.
  - note: src/e1_watch_unitas.ts(1848,7): error TS2300: Duplicate identifier 'paused'.
