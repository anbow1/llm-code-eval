# DeepSeek-V4.1-Flash-EXL3-2.25bpw-maya-linux-ENG

- Date: 2026-12-12 21:18
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default, effort high)
- Total time: 40.5 min (generation 39.9 min)
- Tokens: 96448 total, 65631 of them thinking
- Speed: 40.6 tok/s decode, first token after 7.7 s on average
- Peak VRAM: 46.1 GB | Peak RAM: 22.0 GB (at start 20.0 GB) | Disk read: 41.8 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 58.7% |
| **Overall** | **58.7%** |
| Only tasks it finished | 58.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 23% | ok | 1192.0 | 47816 | 32804 | 40.4 |
| e2_rocket_launch | 95% | ok | 1199.4 | 48632 | 32827 | 40.8 |

## e1_watch_unitas — 23%
- PASS compiles_strict
- PASS loads
- PASS renders
- FAIL watch_api
- FAIL balance_2_5_hz
- FAIL balance_amplitude
- FAIL balance_steady
- FAIL escape_ticks
- FAIL seconds_hand
- FAIL minute_hand
- FAIL hour_ratio
- FAIL train_ratios
- FAIL gears_mesh
- FAIL train_kinematics
- FAIL pallet_sync
- FAIL escape_only_on_beat
- FAIL parts_40_unique
- FAIL jewels_17
- FAIL explode_separates
- FAIL parts_visible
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
- PASS plume_hot_core
- FAIL smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
