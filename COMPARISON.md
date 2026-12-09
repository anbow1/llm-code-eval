# Model comparison: code quality on the shared graphics tests

Generated from the run folders (`make_summary.py` data). Re-create the averages with the same loader; the tables are not hand-edited.

## Method

- **Shared tests:** the scene task (s1_ocean_island) and the engineering tasks (e1_watch_unitas, e2_rocket_launch). These are the only suites that every compared family has run (Inkling and Qwen4 have no base or hard runs).
- **Auto score:** the mean of each run's automatic score (checks passed, in %), averaged over the family's runs.
- **By eye:** the mean of the by-eye ratings (1-10) of the same runs; scene = overall, engineering = mean of watch and rocket.
- **Tokens per task:** total generated tokens (answer + thinking) divided by the number of tasks, averaged over runs. This includes runs of every effort level, so it depends on the effort mix.
- **Thinking %:** reasoning tokens divided by total tokens.
- **Decode tok/s:** the mean of each run's average decode speed. Backends differ (Maya, llama.cpp, Strata), so speeds are not strictly comparable across families.
- Families average all their quantizations and effort levels, so a family with many runs (DeepSeek: 40) is compared with a mix. The best-run table below shows the top configuration of each family.

## Shared graphics tests (scene + engineering)

| Family | Runs | Auto score % | By eye (1-10) | Tokens per task | Thinking % | Decode tok/s | Effort levels | Quantizations |
|---|---|---|---|---|---|---|---|---|
| DeepSeek | 40 | 91.1 | 5.7 (n=40) | 68,751 | 77.8 | 25.5 | high, low, max | EXL3 2.25 bpw, EXL3 2.68 bpw, EXL3 2.9 bpw, GSQ-RCO Coder IQ2_XXS, GSQ-RCO IQ2_XS, GSQ-RCO IQ2_XXS, Maya-S, Maya-XS, UD-IQ3_XXS, UD-Q2_K_XL |
| GLM | 4 | 65.1 | 4.4 (n=4) | 45,775 | 71.7 | 20.1 | high, high, 180 min | EXL3 4.10 bpw, GSQ-RCO 3.5-bit |
| ERNIE | 3 | 81.1 | 4.5 (n=3) | 55,230 | 84.4 | 36.5 | high, medium | MXFP4 |
| Qwen4 | 8 | 90.2 | 5.7 (n=8) | 79,841 | 81.5 | 319.1 | medium, xhigh | UD-Q4_K_XL |
| Inkling | 6 | 66.2 | 4.0 (n=6) | 84,856 | 75.6 | 166.7 | default (high), high | IQ2_XXS-mix, Maya-L, SQ-20 |

## Best run per family (shared graphics tests)

Highest auto score, ties broken by the by-eye score.

| Family | Run | Quantization | Effort | Auto score % | By eye | Tokens per task | Thinking % | Decode tok/s |
|---|---|---|---|---|---|---|---|---|
| DeepSeek | `20261026-125949_DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-strata-SCENE` | GSQ-RCO IQ2_XS | high | 100.0 | 7.5 | 39,511 | 83.0 | 27.8 |
| GLM | `20261026-143418_GLM-5.3-Flash-exl3-4.10bpw-maya-SCENE` | EXL3 4.10 bpw | high, 180 min | 95.7 | 6.0 | 40,720 | 80.5 | 16.9 |
| ERNIE | `20261207-183722_ernie-5.5-flash-preview-mxfp4-medium-ENG` | MXFP4 | medium | 100.0 | 7.2 | 65,204 | 81.3 | 39.2 |
| Qwen4 | `20261204-222823_Qwen4-35B-A3B-UD-Q4_K_XL-strata-xhigh-SCENE` | UD-Q4_K_XL | xhigh | 100.0 | 7.5 | 67,099 | 86.2 | 326.2 |
| Inkling | `20261127-224713_Inkling-2-mini-Maya-L-SCENE` | Maya-L | default (high) | 100.0 | 7.0 | 62,992 | 81.1 | 243.5 |

## Base suite (10 tasks: 4 python, 6 three.js) where available

| Family | Runs | Auto score % | Tokens per task | Thinking % | Decode tok/s | Note |
|---|---|---|---|---|---|---|
| DeepSeek | 1 | 100.0 | 5,039 | 81.4 | 10.9 |  |
| GLM | 21 | 90.4 | 2,184 | 67.3 | 16.9 |  |
| ERNIE | 3 | 90.7 | 3,390 | 81.2 | 41.6 | low (2 runs) and medium; the high run was interrupted and has no summary |
| Qwen4 | 0 | – | – | – | – | no base-suite runs |
| Inkling | 0 | – | – | – | – | no base-suite runs |

## Notes

- **Qwen4 decode speed** (on Strata) is far higher than the other families. The Strata configuration you shared uses speculative decoding (`--spec 2`, MTP), so this is at least partly a serving difference, not a property of the model alone.
- **Inkling** runs use Maya-L and Strata (SQ-20) backends; its decode speed is the mean over both.
- **DeepSeek** includes the EXL3 2.25 bpw runs added on 8 December; their by-eye ratings are in `ratings_engineering.json` and `ratings_scene.json`.
- Small samples: most families have 2-8 runs on these tests, and each test has 1-2 tasks, so differences of a few points are not significant.
