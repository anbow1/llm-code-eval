# Ling-3.2-air-Maya-L-ENG

- Date: 2026-11-27 22:01
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 196608, think default)
- Total time: 18.9 min (generation 17.1 min)
- Tokens: 105475 total, 67193 of them thinking
- Speed: 103.7 tok/s decode, first token after 2.6 s on average
- Peak VRAM: 31.2 GB | Peak RAM: 77.6 GB (at start 74.2 GB) | Disk read: 0.1 GB
- Tasks: 2/2 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 84.9% |
| **Overall** | **84.9%** |
| Only tasks it finished | 84.9% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 91% | ok | 478.0 | 50774 | 33535 | 106.8 |
| e2_rocket_launch | 79% | ok | 546.5 | 54701 | 33658 | 100.6 |

## e1_watch_unitas — 91%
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
- FAIL parts_40_unique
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
  - note: src/e1_watch_unitas.ts(26,14): error TS2339: Property 'pinion' does not exist on type '{ name: string; x: number; z: number; teeth: number; }'.
  - note: src/e1_watch_unitas.ts(42,8): error TS2339: Property 'minuteArborAngle' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(43,8): error TS2339: Property 'minuteArborDist' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(454,30): error TS2339: Property 'minuteArborAngle' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(454,57): error TS2339: Property 'minuteArborDist' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(455,31): error TS2339: Property 'minuteArborAngle' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(455,58): error TS2339: Property 'minuteArborDist' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(461,30): error TS2339: Property 'minuteArborAngle' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(461,57): error TS2339: Property 'minuteArborDist' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.
  - note: src/e1_watch_unitas.ts(462,31): error TS2339: Property 'minuteArborAngle' does not exist on type '{ cannon: { teeth: number; }; minute: { teeth: number; }; minutePinion: { teeth: number; }; hour: { teeth: number; }; }'.

## e2_rocket_launch — 79%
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
- PASS plume_at_liftoff
- FAIL plume_hot_core
- FAIL smoke_clouds_at_pad
- PASS karman_dark_sky_with_stars
- PASS resize
- PASS no_console_errors
  - note: src/e2_rocket_launch.ts(481,17): error TS2339: Property 'map' does not exist on type 'Material<MaterialEventMap>'.
  - note: src/e2_rocket_launch.ts(796,3): error TS2740: Type 'Record<string, Material<MaterialEventMap>>' is missing the following properties from type 'Material<MaterialEventMap>': isMaterial, uuid, type, version, and 58 more.
  - note: src/e2_rocket_launch.ts(1046,5): error TS2741: Property 'count' is missing in type '{ points: Points<BufferGeometry<NormalBufferAttributes, BufferGeometryEventMap>, Material<MaterialEventMap> | Material<...>[], Object3DEventMap>; ... 8 more ...; mat: ShaderMaterial; }' but required in type '{ points: Points<BufferGeometry<NormalBufferAttributes, BufferGeometryEventMap>, Material<MaterialEventMap> | Material<...>[], Object3DEventMap>; cursor: number; count: number; }'.
  - note: src/e2_rocket_launch.ts(1047,5): error TS2741: Property 'count' is missing in type '{ points: Points<BufferGeometry<NormalBufferAttributes, BufferGeometryEventMap>, Material<MaterialEventMap> | Material<...>[], Object3DEventMap>; ... 8 more ...; mat: ShaderMaterial; }' but required in type '{ points: Points<BufferGeometry<NormalBufferAttributes, BufferGeometryEventMap>, Material<MaterialEventMap> | Material<...>[], Object3DEventMap>; cursor: number; count: number; }'.
  - note: src/e2_rocket_launch.ts(1292,3): error TS2740: Type 'HTMLButtonElement[]' is missing the following properties from type 'HTMLElement': accessKey, accessKeyLabel, autocapitalize, autocorrect, and 315 more.
  - note: src/e2_rocket_launch.ts(1312,4): error TS2352: Conversion of type 'HTMLElement' to type 'HTMLButtonElement[]' may be a mistake because neither type sufficiently overlaps with the other. If this was intentional, convert the expression to 'unknown' first.
  - note: src/e2_rocket_launch.ts(1334,10): error TS2339: Property 'birth' does not exist on type '{ points: Points<BufferGeometry<NormalBufferAttributes, BufferGeometryEventMap>, Material<MaterialEventMap> | Material<...>[], Object3DEventMap>; cursor: number; count: number; }'.
  - note: src/e2_rocket_launch.ts(1335,9): error TS2339: Property 'birth' does not exist on type '{ points: Points<BufferGeometry<NormalBufferAttributes, BufferGeometryEventMap>, Material<MaterialEventMap> | Material<...>[], Object3DEventMap>; cursor: number; count: number; }'.
