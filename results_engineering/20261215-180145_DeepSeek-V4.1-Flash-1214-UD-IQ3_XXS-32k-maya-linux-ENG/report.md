# DeepSeek-V4.1-Flash-1214-UD-IQ3_XXS-32k-maya-linux-ENG

- Date: 2026-12-15 18:23
- Model: local
- Endpoint: http://localhost:8080/v1 (preset ds4, temperature 1.0, top_p 1.0, max_tokens 196608, think default)
- Total time: 21.7 min (generation 20.9 min)
- Tokens: 51774 total, 32848 of them thinking
- Speed: 41.7 tok/s decode, first token after 11.8 s on average
- Peak VRAM: 46.8 GB | Peak RAM: 146.6 GB (at start 143.5 GB) | Disk read: 88.4 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 95.5% |
| **Overall** | **95.5%** |
| Only tasks it finished | 95.5% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| e1_watch_unitas | 95% | ok | 1254.7 | 51774 | 32848 | 41.7 |

## e1_watch_unitas — 95%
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
- PASS train_ratios
- PASS gears_mesh
- PASS train_kinematics
- PASS pallet_sync
- PASS escape_only_on_beat
- PASS parts_visible
- PASS resize
- PASS no_console_errors
  - note: src/e1_watch_unitas.ts(1833,3): error TS7053: Element implicitly has an 'any' type because expression of type '"aspect"' can't be used to index type '{}'.
  - note: src/e1_watch_unitas.ts(1869,7): error TS7053: Element implicitly has an 'any' type because expression of type '"focus"' can't be used to index type '{}'.
  - note: src/e1_watch_unitas.ts(1870,5): error TS7053: Element implicitly has an 'any' type because expression of type '"focus"' can't be used to index type '{}'.
