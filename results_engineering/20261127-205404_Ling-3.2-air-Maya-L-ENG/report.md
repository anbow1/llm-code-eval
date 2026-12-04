# Ling-3.2-air-Maya-L-ENG

- Date: 2026-11-27 21:09
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default)
- Total time: 15.7 min (generation 15.0 min)
- Tokens: 97634 total, 67050 of them thinking
- Speed: 109.1 tok/s decode, first token after 3.1 s on average
- Peak VRAM: 31.1 GB | Peak RAM: 72.6 GB (at start 66.8 GB) | Disk read: 1.1 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 34.2% |
| **Overall** | **34.2%** |
| Only tasks it finished | 34.2% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 0% | ok | 434.2 | 47261 | 33467 | 109.7 |
| e2_rocket_launch | 68% | ok | 467.1 | 50373 | 33583 | 108.5 |

## e1_watch_unitas — 0%
- FAIL compiles_strict
- FAIL loads
- FAIL renders
- FAIL resize
- FAIL no_console_errors
  - note: src/e1_watch_unitas.ts(280,3): error TS2741: Property 'isGroup' is missing in type 'Object3D<Object3DEventMap>' but required in type 'Group<Object3DEventMap>'.
  - note: src/e1_watch_unitas.ts(290,3): error TS2741: Property 'isGroup' is missing in type 'Object3D<Object3DEventMap>' but required in type 'Group<Object3DEventMap>'.
  - note: src/e1_watch_unitas.ts(336,9): error TS7022: 'ratchetShape' implicitly has type 'any' because it does not have a type annotation and is referenced directly or indirectly in its own initializer.
  - note: src/e1_watch_unitas.ts(336,24): error TS2448: Block-scoped variable 'ratchetShape' used before its declaration.
  - note: src/e1_watch_unitas.ts(783,3): error TS7053: Element implicitly has an 'any' type because expression of type '"focus"' can't be used to index type '{}'.
  - note: __ready never became true
  - note: pageerror: Cannot access 'ratchetShape' before initialization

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
- FAIL speed_x1_then_x10
- FAIL speed_keys_1_10_30
- FAIL camera_follows_close
- FAIL plume_at_liftoff
- FAIL plume_hot_core
- PASS smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
  - note: src/e2_rocket_launch.ts(977,11): error TS2552: Cannot find name 'HTMLBarElement'. Did you mean 'HTMLBRElement'?
  - note: src/e2_rocket_launch.ts(1005,36): error TS2339: Property 'x' does not exist on type '{ t: number; alt: number; vel: number; acc: number; pitch: number; speed: number; }'.
