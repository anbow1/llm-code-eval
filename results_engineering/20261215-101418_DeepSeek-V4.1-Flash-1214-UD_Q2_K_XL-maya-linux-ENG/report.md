# DeepSeek-V4.1-Flash-1214-UD_Q2_K_XL-maya-linux-ENG

- Date: 2026-12-15 11:14
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default, effort high)
- Total time: 59.8 min (generation 59.4 min)
- Tokens: 152059 total, 131608 of them thinking
- Speed: 38.0 tok/s decode, first token after 20.4 s on average
- Peak VRAM: 46.8 GB | Peak RAM: 159.9 GB (at start 145.0 GB) | Disk read: 79.9 GB
- Tasks: 1/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 1 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 50.0% |
| **Overall** | **50.0%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 100% | ok | 3262.7 | 143358 | 122907 | 44.1 |
| e2_rocket_launch | 0% | no_answer | 303.4 | 8701~ | 8701 | 31.8 |

## e1_watch_unitas — 100%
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
- PASS no_console_errors

## e2_rocket_launch — 0%
- FAIL compiles_strict
- FAIL loads
- FAIL renders
- FAIL resize
- FAIL no_console_errors
  - note: model stopped inside its thinking and never wrote an answer
  - note: no code in the answer
