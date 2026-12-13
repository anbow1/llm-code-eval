# DeepSeek-V4.1-Flash-EXL3-2.68bpw-maya-linux-ENG

- Date: 2026-12-13 23:11
- Model: local
- Endpoint: http://127.0.0.1:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default, effort high)
- Total time: 35.1 min (generation 34.3 min)
- Tokens: 101090 total, 65643 of them thinking
- Speed: 49.6 tok/s decode, first token after 10.6 s on average
- Peak VRAM: 46.2 GB | Peak RAM: 19.6 GB (at start 16.8 GB) | Disk read: 51.9 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 80.4% |
| **Overall** | **80.4%** |
| Only tasks it finished | 80.4% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 82% | ok | 1066.6 | 52161 | 32866 | 49.4 |
| e2_rocket_launch | 79% | ok | 993.4 | 48929 | 32777 | 49.8 |

## e1_watch_unitas — 82%
- FAIL compiles_strict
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
  - note: src/e1_watch_unitas.ts(655,3): error TS2448: Block-scoped variable 'barrelDrum' used before its declaration.
  - note: src/e1_watch_unitas.ts(668,3): error TS2448: Block-scoped variable 'mainspringMesh' used before its declaration.
  - note: src/e1_watch_unitas.ts(681,3): error TS2448: Block-scoped variable 'barrelArbor' used before its declaration.
  - note: src/e1_watch_unitas.ts(693,3): error TS2448: Block-scoped variable 'ratchetWheel' used before its declaration.
  - note: src/e1_watch_unitas.ts(737,3): error TS2448: Block-scoped variable 'crownWheel' used before its declaration.

## e2_rocket_launch — 79%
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
- FAIL plume_hot_core
- FAIL smoke_clouds_at_pad
- FAIL karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
