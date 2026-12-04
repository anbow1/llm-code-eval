# Ling-3.2-air-Maya-L-ENG

- Date: 2026-11-27 20:37
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default)
- Total time: 39.5 min (generation 38.4 min)
- Tokens: 164164 total, 67418 of them thinking
- Speed: 74.0 tok/s decode, first token after 13.7 s on average
- Peak VRAM: 31.0 GB | Peak RAM: 77.2 GB (at start 75.6 GB) | Disk read: 1.5 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 75.1% |
| **Overall** | **75.1%** |
| Only tasks it finished | 75.1% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 82% | ok | 1657.3 | 114450 | 33967 | 69.8 |
| e2_rocket_launch | 68% | ok | 645.5 | 49714 | 33451 | 78.2 |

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

## e2_rocket_launch — 68%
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
- FAIL camera_follows_close
- FAIL plume_at_liftoff
- FAIL plume_hot_core
- FAIL smoke_clouds_at_pad
- FAIL karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
  - note: src/e2_rocket_launch.ts(77,10): error TS2339: Property 'logarithmicDepthBuffer' does not exist on type 'WebGLRenderer'.
  - note: src/e2_rocket_launch.ts(801,8): error TS2339: Property '__rocket' does not exist on type 'Window & typeof globalThis'.
  - note: src/e2_rocket_launch.ts(905,19): error TS2352: Conversion of type 'HTMLCollection' to type 'IterableIterator<HTMLButtonElement>' may be a mistake because neither type sufficiently overlaps with the other. If this was intentional, convert the expression to 'unknown' first.
  - note: src/e2_rocket_launch.ts(991,14): error TS2339: Property 'density' does not exist on type 'Fog | FogExp2'.
