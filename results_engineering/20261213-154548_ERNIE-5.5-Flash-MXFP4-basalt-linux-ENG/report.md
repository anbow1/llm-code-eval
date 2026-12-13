# ERNIE-5.5-Flash-MXFP4-basalt-linux-ENG

- Date: 2026-12-13 16:26
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default, effort medium)
- Total time: 40.5 min (generation 39.8 min)
- Tokens: 122111 total, 97137 of them thinking
- Speed: 51.4 tok/s decode, first token after 3.1 s on average
- Peak VRAM: 45.8 GB | Peak RAM: 138.5 GB (at start 137.3 GB) | Disk read: 0.7 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 97.4% |
| **Overall** | **97.4%** |
| Only tasks it finished | 97.4% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 100% | ok | 1148.0 | 62642 | 49252 | 54.7 |
| e2_rocket_launch | 95% | ok | 1238.2 | 59469 | 47885 | 48.1 |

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

## e2_rocket_launch — 95%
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
- FAIL plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
