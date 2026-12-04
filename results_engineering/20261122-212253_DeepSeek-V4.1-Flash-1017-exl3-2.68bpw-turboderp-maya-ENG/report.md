# DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-ENG

- Date: 2026-11-22 23:03
- Model: local
- Endpoint: http://localhost:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default, effort high)
- Total time: 100.2 min (generation 99.5 min)
- Tokens: 141171 total, 115132 of them thinking
- Speed: 23.7 tok/s decode, first token after 13.0 s on average
- Peak VRAM: 31.3 GB | Peak RAM: 184.0 GB (at start 177.0 GB) | Disk read: 25.5 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 56.1% |
| **Overall** | **56.1%** |
| Only tasks it finished | 56.1% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 23% | ok | 3036.1 | 73858 | 60891 | 24.4 |
| e2_rocket_launch | 89% | ok | 2935.3 | 67313 | 54241 | 23.0 |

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
- PASS camera_follows_close
- FAIL plume_at_liftoff
- PASS plume_hot_core
- PASS smoke_clouds_at_pad
- FAIL karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
