# DeepSeek-V4.1-Flash-1214-STQ-2.25bpw-24k-basalt-claude-code-GAME

- Date: 2026-12-28 07:59
- Model: local
- External answers: graded from /home/ab/llm-code-eval/answers_game/DeepSeek-V4.1-Flash-1214-STQ-2.25bpw-24k-basalt-claude-code (made outside this harness; time and tokens as given in the optional <task_id>.json)
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 131072, think default)
- Total time: 0.5 min (generation 27.7 min)
- Tokens: 0 total, 0 of them thinking
- Speed: n/a decode, first token after n/a on average
- Peak VRAM: 45.4 GB | Peak RAM: 143.1 GB (at start 142.7 GB) | Disk read: 0.0 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 100.0% |
| **Overall** | **100.0%** |
| Only tasks it finished | 100.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| g1_amphibious | 100% | ok | 1662.0 | n/a | n/a | n/a |

## g1_amphibious — 100%
- PASS compiles_strict
- PASS loads
- PASS renders
- PASS game_api
- PASS stands_on_ground
- PASS size_bwp1
- PASS parts_named
- PASS drawn_where_simulated
- PASS land_speed
- PASS wheels_roll
- PASS land_turns
- PASS floats_at_rest
- PASS volume_equals_mass
- PASS deeper_when_loaded
- PASS deck_above_water
- PASS sinks_when_too_heavy
- PASS heave_damped
- PASS roll_and_pitch_return
- PASS water_speed_7kmh
- PASS coasts_to_stop
- PASS water_turns_both_ways
- PASS wake_only_when_swimming
- PASS crosses_the_river
- PASS bank_changes_pitch
- PASS no_jumps
- PASS same_for_any_step
- PASS moves_with_waves
- PASS vehicle_in_frame
- PASS resize
- PASS no_console_errors
