# Qwen4-35B-A3B-UD-Q6_K_XL-strata-medium-ENG

- Date: 2026-12-04 22:11
- Model: local
- Endpoint: http://localhost:8080/v1 (preset qwen4-think, temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0, max_tokens 196608, think default, effort medium)
- Total time: 7.6 min (generation 6.2 min)
- Tokens: 117366 total, 84771 of them thinking
- Speed: 315.1 tok/s decode, first token after 2.7 s on average
- Peak VRAM: 29.5 GB | Peak RAM: 88.0 GB (at start 85.7 GB) | Disk read: 0.3 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 80.4% |
| **Overall** | **80.4%** |
| Only tasks it finished | 80.4% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 82% | ok | 263.2 | 85434 | 63558 | 327.5 |
| e2_rocket_launch | 79% | ok | 108.5 | 31932 | 21213 | 302.8 |

## e1_watch_unitas — 82%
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
- PASS parts_visible
- PASS resize
- PASS no_console_errors
  - note: src/e1_watch_unitas.ts(1083,30): error TS2345: Argument of type 'number' is not assignable to parameter of type 'boolean'.
  - note: src/e1_watch_unitas.ts(1084,30): error TS2345: Argument of type 'number' is not assignable to parameter of type 'boolean'.
  - note: src/e1_watch_unitas.ts(1085,30): error TS2345: Argument of type 'number' is not assignable to parameter of type 'boolean'.
  - note: src/e1_watch_unitas.ts(1086,30): error TS2345: Argument of type 'number' is not assignable to parameter of type 'boolean'.
  - note: src/e1_watch_unitas.ts(1087,32): error TS2345: Argument of type 'number' is not assignable to parameter of type 'boolean'.
  - note: src/e1_watch_unitas.ts(1088,24): error TS2345: Argument of type 'number' is not assignable to parameter of type 'boolean'.

## e2_rocket_launch — 79%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS rocket_api
- PASS liftoff_thrust_to_weight
- PASS vertical_start
- PASS gravity_turn
- PASS mass_burn_acc_grows
- PASS karman_line_reached
- PASS trail_visible
- FAIL speed_x1_then_x10
- FAIL speed_keys_1_10_30
- FAIL camera_follows_close
- FAIL plume_at_liftoff
- PASS plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
