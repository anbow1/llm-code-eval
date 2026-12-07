# ernie-5.5-flash-preview-mxfp4-medium-ENG

- Date: 2026-12-07 19:36
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort medium)
- Total time: 58.8 min (generation 58.1 min)
- Tokens: 130409 total, 106065 of them thinking
- Speed: 39.2 tok/s decode, first token after 6.4 s on average
- Peak VRAM: 30.9 GB | Peak RAM: 173.7 GB (at start 159.8 GB) | Disk read: 3.4 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 100.0% |
| **Overall** | **100.0%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 100% | ok | 2139.2 | 67611 | 53726 | 31.7 |
| e2_rocket_launch | 100% | ok | 1347.8 | 62798 | 52339 | 46.8 |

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
