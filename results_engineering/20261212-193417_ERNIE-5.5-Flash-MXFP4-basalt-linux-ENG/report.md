# ERNIE-5.5-Flash-MXFP4-basalt-linux-ENG

- Date: 2026-12-12 20:14
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort medium)
- Total time: 40.1 min (generation 39.5 min)
- Tokens: 109386 total, 86438 of them thinking
- Speed: 46.4 tok/s decode, first token after 4.5 s on average
- Peak VRAM: 29.5 GB | Peak RAM: 141.6 GB (at start 141.1 GB) | Disk read: 0.4 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 92.1% |
| **Overall** | **92.1%** |
| Only tasks it finished | 92.1% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 100% | ok | 1228.0 | 56445 | 44916 | 46.1 |
| e2_rocket_launch | 84% | ok | 1140.0 | 52941 | 41522 | 46.6 |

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

## e2_rocket_launch — 84%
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
- PASS speed_x1_then_x10
- PASS speed_keys_1_10_30
- FAIL camera_follows_close
- FAIL plume_at_liftoff
- FAIL plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
