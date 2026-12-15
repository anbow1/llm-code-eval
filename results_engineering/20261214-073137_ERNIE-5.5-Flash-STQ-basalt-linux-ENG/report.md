# ERNIE-5.5-Flash-STQ-basalt-linux-ENG

- Date: 2026-12-14 07:44
- Model: ernie-5.5-flash-preview-stq
- Endpoint: http://127.0.0.1:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort medium)
- Total time: 12.7 min (generation 11.1 min)
- Tokens: 61480 total, 39268 of them thinking
- Speed: 103.0 tok/s decode, first token after 3.4 s on average
- Peak VRAM: 46.1 GB | Peak RAM: 86.2 GB (at start 85.0 GB) | Disk read: 0.7 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 77.8% |
| **Overall** | **77.8%** |
| Only tasks it finished | 77.8% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 82% | ok | 98.1 | 11032 | 1 | 116.8 |
| e2_rocket_launch | 74% | ok | 568.2 | 50448 | 39267 | 89.2 |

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
- PASS parts_40_unique
- PASS jewels_17
- FAIL explode_separates
- FAIL train_ratios
- FAIL gears_mesh
- FAIL train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- PASS parts_visible
- PASS resize
- PASS no_console_errors

## e2_rocket_launch — 74%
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
- PASS camera_follows_close
- FAIL plume_at_liftoff
- FAIL plume_hot_core
- FAIL smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
