# ERNIE-5.5-Flash-MXFP4-basalt-low

- Date: 2026-12-07 22:18
- Model: ernie-5.5-flash-preview-mxfp4
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 65536, think default, effort low)
- Total time: 13.1 min (generation 12.9 min)
- Tokens: 27572 total, 22522 of them thinking
- Speed: 44.6 tok/s decode, first token after 14.4 s on average
- Peak VRAM: 31.1 GB | Peak RAM: 159.3 GB (at start 158.0 GB) | Disk read: 167.2 GB
- Tasks: 8/10 answered, 0 hit max_tokens, 0 timed out, 0 not run, 2 broken generations

| Part | Score |
|---|---|
| Python | 75.0% |
| TypeScript + Three.js | 83.3% |
| **Overall** | **79.2%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| t1_cube | 100% | ok | 28.0 | 1047 | 586 | 45.2 |
| p1_parse_duration | 100% | ok | 102.0 | 4159 | 3959 | 42.3 |
| t2_solar | 100% | ok | 75.0 | 3224 | 2045 | 45.4 |
| p2_sliding_median | 0% | no_answer | 88.0 | 3861~ | 3861 | 46.0 |
| t3_instanced_wave | 0% | no_answer | 17.0 | 0~ | 0 | n/a |
| p3_topo_order | 100% | ok | 110.8 | 735 | 551 | 45.7 |
| t4_shader_water | 100% | ok | 47.1 | 2000 | 1291 | 47.1 |
| p4_gather_limited | 100% | ok | 90.7 | 3777 | 3492 | 43.6 |
| t5_raycast_click | 100% | ok | 104.0 | 4133 | 3367 | 41.6 |
| t6_terrain | 100% | ok | 109.5 | 4636 | 3370 | 44.3 |

## t1_cube — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS box_geometry
- PASS standard_material
- PASS ambient_light
- PASS directional_light
- PASS cube_rotates
- PASS picture_animates
- PASS resize
- PASS no_console_errors

## p1_parse_duration — 100%
- PASS valid '1h30m'
- PASS valid '2d'
- PASS valid '45s'
- PASS valid '1d 2h 3m 4s'
- PASS valid '0s'
- PASS valid '90m'
- PASS valid '  1h  '
- PASS valid '1d4s'
- PASS valid '1h   30m'
- PASS valid '10d23h59m59s'
- PASS invalid ''
- PASS invalid '   '
- PASS invalid '1x'
- PASS invalid '30m1h'
- PASS invalid '1h1h'
- PASS invalid 'h'
- PASS invalid '1.5h'
- PASS invalid '-1h'
- PASS invalid '+1h'
- PASS invalid '1H'
- PASS invalid '1h30'
- PASS invalid '1 h'
- PASS invalid '1h,30m'
- PASS invalid 'abc'
- PASS invalid '1d2d'
- PASS invalid '5'
- PASS invalid '1s2m'

## t2_solar — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS at_least_5_meshes
- PASS sun_basic_or_emissive
- PASS point_light
- PASS 4_bodies_move
- PASS moon_child_of_planet
- PASS 3_different_speeds
- PASS resize
- PASS no_console_errors

## p2_sliding_median — 0%
- FAIL example odd k
- FAIL even k
- FAIL k=1 and k=n
- FAIL duplicates
- FAIL random vs brute force
- FAIL invalid k
- FAIL performance 200k/1000
  - note: model stopped inside its thinking and never wrote an answer
  - note: example odd k: AttributeError: module 'solution' has no attribute 'sliding_median'
  - note: even k: AttributeError: module 'solution' has no attribute 'sliding_median'
  - note: k=1 and k=n: AttributeError: module 'solution' has no attribute 'sliding_median'
  - note: duplicates: AttributeError: module 'solution' has no attribute 'sliding_median'
  - note: random vs brute force: AttributeError: module 'solution' has no attribute 'sliding_median'
  - note: invalid k: AttributeError: module 'solution' has no attribute 'sliding_median'
  - note: performance 200k/1000: AttributeError: module 'solution' has no attribute 'sliding_median'

## t3_instanced_wave — 0%
- FAIL compiles_strict
- FAIL loads
- FAIL renders
- FAIL resize
- FAIL no_console_errors
  - note: model stopped inside its thinking and never wrote an answer
  - note: no code in the answer

## p3_topo_order — 100%
- PASS empty / no edges
- PASS lexicographic
- PASS duplicate edges
- PASS cycles
- PASS random vs brute force
- PASS performance 200k/400k

## t4_shader_water — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS shader_material
- PASS uTime_uniform
- PASS uTime_advances
- PASS plane_128_segments
- PASS picture_animates
- PASS resize
- PASS no_console_errors

## p4_gather_limited — 100%
- PASS results in order
- PASS respects limit
- PASS sliding window, not batches
- PASS error: cancel + stop
- PASS edge cases

## t5_raycast_click — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS 25_cubes
- PASS own_materials
- PASS start_color_4488ff
- PASS click_selects
- PASS single_selection
- PASS background_clears
- PASS resize
- PASS no_console_errors

## t6_terrain — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS custom_buffer_geometry
- PASS indexed
- PASS normals_point_up
- PASS vertex_colors
- PASS has_height
- PASS orbit_controls
- PASS lights
- PASS resize
- PASS no_console_errors
