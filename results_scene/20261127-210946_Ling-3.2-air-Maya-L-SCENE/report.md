# Ling-3.2-air-Maya-L-SCENE

- Date: 2026-11-27 21:16
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 98304, think default)
- Total time: 7.0 min (generation 7.0 min)
- Tokens: 44434 total, 33441 of them thinking
- Speed: 106.9 tok/s decode, first token after 2.5 s on average
- Peak VRAM: 31.1 GB | Peak RAM: 78.0 GB (at start 72.0 GB) | Disk read: 0.1 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 0.0% |
| **Overall** | **0.0%** |
| Only tasks it finished | 0.0% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 0% | ok | 418.4 | 44434 | 33441 | 106.9 |

## s1_ocean_island — 0%
- FAIL compiles_strict
- FAIL loads
- FAIL no_console_errors
- FAIL renders
- FAIL resize
  - note: src/s1_ocean_island.ts(168,5): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(168,20): error TS1005: ',' expected.
  - note: src/s1_ocean_island.ts(168,24): error TS1005: ',' expected.
  - note: src/s1_ocean_island.ts(168,29): error TS1005: ',' expected.
  - note: src/s1_ocean_island.ts(168,31): error TS1128: Declaration or statement expected.
  - note: src/s1_ocean_island.ts(168,33): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(168,45): error TS1128: Declaration or statement expected.
  - note: src/s1_ocean_island.ts(169,5): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(169,16): error TS1005: ';' expected.
  - note: src/s1_ocean_island.ts(170,5): error TS1434: Unexpected keyword or identifier.
  - note: esbuild: Build failed with 1 error:
src/s1_ocean_island.ts:168:9: ERROR: Expected ";" but found "D"
