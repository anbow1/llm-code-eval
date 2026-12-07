# ERNIE-5.5-Flash-MXFP4-basalt-low-HARD

- Date: 2026-12-07 18:27
- Model: ernie-5.5-flash-preview-mxfp4
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 65536, think default, effort low)
- Total time: 13.5 min (generation 13.3 min)
- Tokens: 35217 total, 27205 of them thinking
- Speed: 46.0 tok/s decode, first token after 4.0 s on average
- Peak VRAM: 30.8 GB | Peak RAM: 160.5 GB (at start 159.9 GB) | Disk read: 0.3 GB
- Tasks: 6/6 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| Python | 71.4% |
| TypeScript + Three.js | 100.0% |
| **Overall** | **85.7%** |
| Only tasks it finished | 85.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| h_t1_physics | 100% | ok | 276.2 | 11618 | 9224 | 42.7 |
| h_p1_interval_set | 14% | ok | 190.3 | 8736 | 6859 | 46.9 |
| h_t2_instanced_pick | 100% | ok | 65.2 | 2628 | 1728 | 43.0 |
| h_p2_expr_eval | 100% | ok | 76.0 | 3638 | 2414 | 50.5 |
| h_t3_postfx_invert | 100% | ok | 52.2 | 2192 | 1344 | 45.6 |
| h_p3_line_diff | 100% | ok | 139.2 | 6405 | 5636 | 47.3 |

## h_t1_physics — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS 20_sphere_meshes
- PASS picture_animates
- PASS sim_api
- PASS stay_in_box
- PASS no_overlap
- PASS energy_conserved
- PASS balls_move
- PASS masses_differ
- PASS resize
- PASS no_console_errors

## h_p1_interval_set — 14%
- FAIL merge touching
- FAIL split + half-open
- PASS empty ranges ignored
- FAIL floats
- FAIL swallow many
- FAIL random vs brute force
- FAIL performance 60k/200k
  - note: merge touching: IndexError: list index out of range
  - note: split + half-open: IndexError: list index out of range
  - note: floats: IndexError: list index out of range
  - note: swallow many: IndexError: list index out of range
  - note: random vs brute force: IndexError: list index out of range
  - note: performance 60k/200k: IndexError: list index out of range

## h_t2_instanced_pick — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS instanced_900
- PASS starts_gray
- PASS click_turns_red
- PASS red_visible_on_screen
- PASS second_click_independent
- PASS click_again_toggles_back
- PASS background_does_nothing
- PASS single_mesh
- PASS resize
- PASS no_console_errors

## h_p2_expr_eval — 100%
- PASS value '1+2*3'
- PASS value '(1+2)*3'
- PASS value '2^3^2'
- PASS value '-2^2'
- PASS value '(-2)^2'
- PASS value '2^-1'
- PASS value '10/4'
- PASS value '7 - 2 - 1'
- PASS value '64/4/2'
- PASS value '--3'
- PASS value '-+-3'
- PASS value '.5+7.'
- PASS value '3.25*4'
- PASS value 'max(1, 5, 3) - min(4, 2)'
- PASS value 'abs(-7/2)'
- PASS value '2*x^2 + y'
- PASS value '  ( ( 1 ) ) '
- PASS value '0.1+0.2'
- PASS value '2^0'
- PASS value '(1/3)^-2'
- PASS value '-x'
- PASS value 'max(-1)'
- PASS value '1-2^2^0'
- PASS value '-(2+3)*2'
- PASS value '2^(1+1)^2'
- PASS error ''
- PASS error '1 +'
- PASS error '* 2'
- PASS error '(1'
- PASS error '1)'
- PASS error '2 3'
- PASS error '1..2'
- PASS error 'abs 3'
- PASS error '3 $ 4'
- PASS error 'abs(1, 2)'
- PASS error 'min()'
- PASS error 'foo(1)'
- PASS error '2^(1/2)'
- PASS error '1/0'
- PASS error '0^-1'
- PASS error 'q + 1'
- PASS error 'max(1,)'
- PASS 400 random expressions

## h_t3_postfx_invert — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS composer_exposed
- PASS background_inverted_srgb
- PASS sphere_inverted_to_black
- PASS composer_resizes
- PASS resize
- PASS no_console_errors

## h_p3_line_diff — 100%
- PASS empty
- PASS classic example
- PASS random small, repeated lines
- PASS random medium vs LCS
- PASS performance 20k lines, 50 changes
- PASS performance 1000 vs 1000 all different
