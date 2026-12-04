# Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-SCENE

- Date: 2026-11-28 22:28
- Model: local
- Endpoint: http://localhost:8080/v1 (preset qwen-think, temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0, max_tokens 98304, think default, effort xhigh)
- Total time: 60.0 min (generation 60.0 min)
- Tokens: 76924 total, 74263 of them thinking
- Speed: 21.4 tok/s decode, first token after 4.6 s on average
- Peak VRAM: 31.0 GB | Peak RAM: 155.2 GB (at start 152.9 GB) | Disk read: 0.7 GB
- Tasks: 0/1 answered, 0 hit max_tokens, 1 timed out, 0 not run, 1 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 0.0% |
| **Overall** | **0.0%** |
| Only tasks it finished | n/a |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 0% | task_timeout | 3600.3 | 76924~ | 74263 | 21.4 |

## s1_ocean_island — 0%
- FAIL compiles_strict
- FAIL loads
- FAIL no_console_errors
- FAIL renders
- FAIL resize
  - note: stopped after 60 min task timeout
  - note: src/s1_ocean_island.ts(226,1): error TS1435: Unknown keyword or identifier. Did you mean 'var ying'?
  - note: src/s1_ocean_island.ts(226,9): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(228,13): error TS1005: ';' expected.
  - note: src/s1_ocean_island.ts(229,3): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(236,1): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(236,9): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(237,1): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(237,9): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(238,1): error TS1434: Unexpected keyword or identifier.
  - note: src/s1_ocean_island.ts(238,9): error TS1434: Unexpected keyword or identifier.
  - note: esbuild: Build failed with 1 error:
src/s1_ocean_island.ts:226:8: ERROR: Expected ";" but found "vec3"
