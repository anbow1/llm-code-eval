# ernie-5.5-flash-preview-mxfp4-medium-ENG

- Date: 2026-12-09 21:33
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort medium)
- Total time: 50.0 min (generation 49.4 min)
- Tokens: 122409 total, 96662 of them thinking
- Speed: 41.5 tok/s decode, first token after 5.1 s on average
- Peak VRAM: 30.2 GB | Peak RAM: 163.6 GB (at start 162.6 GB) | Disk read: 1.0 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 92.5% |
| **Overall** | **92.5%** |
| Only tasks it finished | 92.5% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 95% | ok | 1478.2 | 58129 | 45708 | 39.5 |
| e2_rocket_launch | 89% | ok | 1482.8 | 64280 | 50954 | 43.5 |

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
- FAIL parts_visible
- PASS resize
- PASS no_console_errors

## e2_rocket_launch — 89%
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
- PASS plume_at_liftoff
- PASS plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
