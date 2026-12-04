# Qwen4-35B-A3B-UD-Q6_K_XL-strata-xhigh-ENG

- Date: 2026-12-04 22:23
- Model: local
- Endpoint: http://localhost:8080/v1 (preset qwen4-think, temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0, max_tokens 196608, think default, effort xhigh)
- Total time: 12.3 min (generation 11.2 min)
- Tokens: 209483 total, 171065 of them thinking
- Speed: 315.6 tok/s decode, first token after 3.0 s on average
- Peak VRAM: 29.6 GB | Peak RAM: 88.2 GB (at start 87.4 GB) | Disk read: 0.3 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 77.8% |
| **Overall** | **77.8%** |
| Only tasks it finished | 77.8% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 82% | ok | 352.1 | 111368 | 94942 | 318.6 |
| e2_rocket_launch | 74% | ok | 317.3 | 98115 | 76123 | 312.7 |

## e1_watch_unitas — 82%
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
- FAIL train_ratios
- FAIL gears_mesh
- FAIL train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- PASS parts_visible
- PASS resize
- PASS no_console_errors

## e2_rocket_launch — 74%
- FAIL compiles_strict
- PASS loads
- PASS renders
- PASS rocket_api
- PASS liftoff_thrust_to_weight
- PASS vertical_start
- PASS gravity_turn
- PASS mass_burn_acc_grows
- PASS karman_line_reached
- PASS trail_visible
- PASS speed_x1_then_x10
- PASS speed_keys_1_10_30
- PASS camera_follows_close
- FAIL plume_at_liftoff
- FAIL plume_hot_core
- FAIL smoke_clouds_at_pad
- FAIL karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
  - note: src/e2_rocket_launch.ts(1283,3): error TS2304: Cannot find name 'contrailReset'.
