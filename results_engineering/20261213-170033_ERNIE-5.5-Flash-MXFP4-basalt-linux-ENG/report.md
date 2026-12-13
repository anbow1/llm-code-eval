# ERNIE-5.5-Flash-MXFP4-basalt-linux-ENG

- Date: 2026-12-13 17:42
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort medium)
- Total time: 42.3 min (generation 41.5 min)
- Tokens: 118023 total, 92824 of them thinking
- Speed: 47.7 tok/s decode, first token after 3.0 s on average
- Peak VRAM: 46.4 GB | Peak RAM: 140.4 GB (at start 139.0 GB) | Disk read: 0.2 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 100.0% |
| **Overall** | **100.0%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 100% | ok | 1162.3 | 59048 | 47497 | 50.9 |
| e2_rocket_launch | 100% | ok | 1329.5 | 58975 | 45327 | 44.5 |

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

## e2_rocket_launch — 100%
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
- PASS camera_follows_close
- PASS plume_at_liftoff
- PASS plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
