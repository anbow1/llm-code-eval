# Qwen4-35B-A3B-UD-Q4_K_XL-strata-medium-ENG

- Date: 2026-12-04 22:50
- Model: local
- Endpoint: http://localhost:8080/v1 (preset qwen4-think, temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0, max_tokens 196608, think default, effort medium)
- Total time: 6.0 min (generation 5.2 min)
- Tokens: 102048 total, 70786 of them thinking
- Speed: 334.2 tok/s decode, first token after 2.5 s on average
- Peak VRAM: 29.2 GB | Peak RAM: 79.8 GB (at start 78.8 GB) | Disk read: 0.0 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 85.3% |
| **Overall** | **85.3%** |
| Only tasks it finished | 85.3% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 86% | ok | 153.8 | 49843 | 37488 | 329.9 |
| e2_rocket_launch | 84% | ok | 156.6 | 52205 | 33298 | 338.6 |

## e1_watch_unitas — 86%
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
- FAIL train_ratios
- FAIL gears_mesh
- FAIL train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- PASS parts_visible
- PASS resize
- PASS no_console_errors

## e2_rocket_launch — 84%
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
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
  - note: src/e2_rocket_launch.ts(569,14): error TS2774: This condition will always return true since this function is always defined. Did you mean to call it instead?
  - note: src/e2_rocket_launch.ts(1102,14): error TS2339: Property 'near' does not exist on type 'Fog | FogExp2'.
