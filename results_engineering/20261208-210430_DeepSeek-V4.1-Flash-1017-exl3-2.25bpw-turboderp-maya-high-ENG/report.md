# DeepSeek-V4.1-Flash-1017-exl3-2.25bpw-turboderp-maya-high-ENG

- Date: 2026-12-08 22:41
- Model: local
- Endpoint: http://localhost:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default, effort high)
- Total time: 96.5 min (generation 95.5 min)
- Tokens: 167167 total, 141308 of them thinking
- Speed: 29.4 tok/s decode, first token after 5.2 s on average
- Peak VRAM: 31.1 GB | Peak RAM: 156.6 GB (at start 151.4 GB) | Disk read: 15.9 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 94.7% |
| **Overall** | **94.7%** |
| Only tasks it finished | 94.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 100% | ok | 2580.3 | 81041 | 68556 | 31.5 |
| e2_rocket_launch | 89% | ok | 3151.7 | 86126 | 72752 | 27.4 |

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
- PASS speed_x1_then_x10
- PASS speed_keys_1_10_30
- FAIL camera_follows_close
- PASS plume_at_liftoff
- FAIL plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
