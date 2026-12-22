# Model comparison: quantization, thinking level, quality and speed

Generated from the run folders by the comparison generator (`make_summary` loader). Updated on 22 December with the runs of 12–16 December (DeepSeek-V4.1-Flash 1214, ERNIE in MXFP4 and STQ, DeepSeek EXL3 2.25 and 2.68 bpw), made on RTX 5090 + RTX 4080 under Linux.

## Method

- **Auto %:** mean automatic score of the runs (checks passed).
- **By eye:** mean by-eye rating (scene = overall; engineering = mean of watch and rocket).
- **GPU:** `5090` = RTX 5090 alone, `5090+4080` = both cards in one PC. The same file on other hardware is a separate row, because the speed differs.
- **Tests:** which of the three graphics tasks the runs of a row covered. Rows with fewer tests are not directly comparable: most DeepSeek 1214 runs did only the watch.
- **DeepSeek 1214:** the DeepSeek-V4.1-Flash version of 14 December, kept apart from the earlier ones. `32k limit` = thinking stopped at about 32k tokens. `(fixed by hand)` = one line of the model's code was corrected, so it is not the model's own result.
- **– for tokens, time or speed:** not recorded (runs graded from a file).
- **Tokens/task:** total generated tokens (answer + thinking) divided by the number of tasks.
- **vs low:** tokens/task compared with the `low` row of the same family, quantization and backend.
- **Thinking %:** reasoning tokens over total tokens. **Decode tok/s:** mean of the runs' decode speed.
- **Q (quality):** mean of Auto % and By eye x10 on the graphics tests. **Min/task:** real run minutes per task.
- **Balance (section C):** 2/3 normalised Q + 1/3 normalised speed (1/min per task), over all rows of that section. Rows that covered only the watch are left out. **Pareto:** no other row is both better in Q and faster.
- **Best per test (section D):** runs with auto >= 80 % on that test; per model version (family, quantization, backend) the best by by-eye rating, then auto.

## A. Shared graphics tests (scene + engineering)

| Family | Quantization | Backend | GPU | Thinking | Runs | Tests | Auto % | By eye | Tokens/task | vs low | Thinking % | Decode tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek | EXL3 2.25 bpw | Maya | 5090 | low | 2 | scene, watch, rocket | 98.7 | 5.6 | 57,818 | (base) | 82.1 | 27.4 |
| DeepSeek | EXL3 2.25 bpw | Maya | 5090 | high | 2 | scene, watch, rocket | 95.2 | 5.5 | 78,149 | +35 % | 86.1 | 31.3 |
| DeepSeek | EXL3 2.25 bpw | Maya | 5090+4080 | high | 4 | scene, watch, rocket | 83.8 | 4.8 | 46,954 | – | 69.9 | 52.1 |
| DeepSeek | EXL3 2.68 bpw | Maya | 5090 | low | 2 | scene, watch, rocket | 92.6 | 4.8 | 54,446 | (base) | 78.3 | 24.0 |
| DeepSeek | EXL3 2.68 bpw | Maya | 5090 | high | 6 | scene, watch, rocket | 88.8 | 6.9 | 72,648 | +33 % | 83.5 | 23.7 |
| DeepSeek | EXL3 2.68 bpw | Maya | 5090+4080 | high | 2 | scene, watch, rocket | 81.5 | 1.4 | 51,843 | – | 63.3 | 48.9 |
| DeepSeek | EXL3 2.9 bpw | Maya | 5090 | low | 1 | scene | 100.0 | 6.5 | 40,088 | (base) | 81.8 | 24.6 |
| DeepSeek | EXL3 2.9 bpw | Maya | 5090 | high | 5 | scene, watch, rocket | 91.5 | 5.8 | 69,264 | +73 % | 82.1 | 21.7 |
| DeepSeek | EXL3 2.9 bpw | Maya | 5090 | max | 2 | scene, watch, rocket | 97.5 | 6.5 | 76,017 | +90 % | 79.9 | 22.6 |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Maya | 5090 | high | 1 | watch, rocket | 84.2 | 2.5 | 76,162 | – | 86.1 | 39.2 |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Strata | 5090 | high | 1 | scene | 95.7 | 7.5 | 74,070 | – | 88.5 | 37.3 |
| DeepSeek | GSQ-RCO IQ2_XS | Strata | 5090 | high | 2 | scene, watch, rocket | 92.1 | 5.5 | 52,951 | – | 62.0 | 27.7 |
| DeepSeek | GSQ-RCO IQ2_XXS | Strata | 5090 | high | 1 | watch, rocket | 10.0 | 0.5 | 27,471 | – | 73.1 | 28.1 |
| DeepSeek | Maya-S | Maya | 5090 | high | 5 | scene, watch, rocket | 95.5 | 5.8 | 67,823 | – | 80.9 | 24.0 |
| DeepSeek | Maya-S | Maya | 5090 | max | 2 | scene, watch, rocket | 96.3 | 6.2 | 75,007 | – | 80.9 | 22.6 |
| DeepSeek | Maya-XS | Maya | 5090 | high | 2 | scene, watch, rocket | 94.8 | 5.2 | 90,195 | – | 36.4 | 44.8 |
| DeepSeek | UD-IQ3_XXS | Maya | 5090 | high | 4 | scene, watch, rocket | 90.0 | 5.5 | 73,089 | – | 77.1 | 18.1 |
| DeepSeek | UD-Q2_K_XL | Maya | 5090 | high | 2 | scene, watch, rocket | 95.4 | 5.6 | 76,393 | – | 81.0 | 24.1 |
| DeepSeek 1214 | EXL3 2.9 bpw | Maya | 5090+4080 | 32k limit | 2 | watch | 97.8 | 5.0 | 53,060 | – | 62.0 | 44.2 |
| DeepSeek 1214 | Maya-XS | Maya | 5090+4080 | 32k limit | 1 | watch | 77.3 | 2.0 | – | – | – | – |
| DeepSeek 1214 | UD-IQ3_XXS | Maya | 5090+4080 | 32k limit | 2 | watch | 91.0 | 6.0 | 51,268 | – | 64.0 | 40.9 |
| DeepSeek 1214 | UD-Q2_K_XL | Claude Code harness | 5090+4080 | 32k limit | 1 | watch | 100.0 | 8.0 | – | – | – | – |
| DeepSeek 1214 | UD-Q2_K_XL | Maya | 5090+4080 | 32k limit | 1 | watch | 100.0 | 5.0 | 55,661 | – | 59.0 | 51.1 |
| DeepSeek 1214 | UD-Q2_K_XL | Maya | 5090+4080 | high | 1 | watch, rocket | 50.0 | 3.8 | 76,030 | – | 86.6 | 38.0 |
| DeepSeek 1214 | UD-Q2_K_XL Q6 ngram | Maya | 5090+4080 | 32k limit | 1 | watch | 0.0 | 1.0 | 52,461 | – | 62.6 | 54.7 |
| DeepSeek 1214 | UD-Q2_K_XL Q6 ngram (fixed by hand) | Maya | 5090+4080 | 32k limit | 1 | watch | 100.0 | 6.0 | – | – | – | – |
| GLM | EXL3 4.10 bpw | Maya | 5090 | high | 2 | scene, watch, rocket | 72.3 | 5.2 | 50,535 | – | 64.9 | 17.2 |
| GLM | GSQ-RCO 3.5-bit | Maya | 5090 | high | 2 | scene, watch, rocket | 57.9 | 3.5 | 41,016 | – | 79.9 | 22.9 |
| ERNIE | MXFP4 | basalt | 5090 | medium | 4 | scene, watch, rocket | 97.0 | 5.3 | 56,386 | – | 81.5 | 38.7 |
| ERNIE | MXFP4 | basalt | 5090 | high | 3 | scene, watch, rocket | 82.6 | 5.7 | 71,674 | – | 87.4 | 41.3 |
| ERNIE | MXFP4 | basalt | 5090+4080 | medium | 8 | scene, watch, rocket | 98.2 | 6.2 | 54,698 | – | 80.3 | 54.3 |
| ERNIE | STQ | basalt | 5090+4080 | medium | 2 | scene, watch, rocket | 88.9 | 4.6 | 33,308 | – | 71.6 | 97.8 |
| Qwen4 | UD-Q4_K_XL | Strata | 5090 | medium | 4 | scene, watch, rocket | 89.2 | 5.4 | 58,742 | – | 75.9 | 318.2 |
| Qwen4 | UD-Q4_K_XL | Strata | 5090 | xhigh | 4 | scene, watch, rocket | 91.2 | 5.9 | 100,940 | – | 84.8 | 319.9 |
| Inkling | IQ2_XXS-mix | Maya | 5090 | high | 2 | scene, watch, rocket | 46.0 | 2.8 | 60,374 | – | 75.6 | 16.4 |
| Inkling | Maya-L | Maya | 5090 | high | 2 | scene, watch, rocket | 97.3 | 5.4 | 75,096 | – | 78.2 | 241.5 |
| Inkling | SQ-20 | Strata | 5090 | high | 2 | scene, watch, rocket | 55.3 | 3.8 | 119,099 | – | 73.9 | 242.3 |
| Ling | Maya-L | Maya | 5090 | high | 6 | scene, watch, rocket | 64.3 | 3.0 | 55,446 | – | 60.5 | 97.2 |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | low | 1 | watch, rocket | 61.9 | 2.8 | 19,106 | (base) | 36.0 | 148.2 |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | medium | 2 | scene, watch, rocket | 90.3 | 2.9 | 12,833 | -33 % | 21.9 | 153.5 |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | xhigh | 3 | scene, watch, rocket | 47.4 | 2.5 | 85,619 | +348 % | 83.9 | 77.0 |

## B. Base suite (10 tasks), where available

Base has no by-eye ratings.

| Family | Quantization | Backend | GPU | Thinking | Runs | Auto % | Tokens/task | vs low | Thinking % | Decode tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek | Maya-S | Maya | 5090 | high | 1 | 100.0 | 5,039 | – | 81.4 | 10.9 |
| GLM | EXL3 3.05 bpw | ExLlamaV3 | 5090 | low | 2 | 83.5 | 867 | (base) | 11.6 | 14.2 |
| GLM | EXL3 3.05 bpw | ExLlamaV3 | 5090 | high | 2 | 99.3 | 1,878 | +117 % | 62.3 | 13.8 |
| GLM | EXL3 3.05 bpw | ExLlamaV3 | 5090 | max | 1 | 87.5 | 15,913 | +1735 % | 93.9 | 13.6 |
| GLM | EXL3 3.05 bpw | Maya | 5090 | high | 1 | 100.0 | 1,401 | – | 46.7 | 19.2 |
| GLM | EXL3 3.05 bpw no MTP | ExLlamaV3 | 5090 | low | 2 | 85.6 | 605 | (base) | 5.6 | 13.8 |
| GLM | EXL3 3.05 bpw no MTP | ExLlamaV3 | 5090 | high | 2 | 90.3 | 1,842 | +204 % | 57.6 | 14.2 |
| GLM | EXL3 3.10 bpw | ExLlamaV3 | 5090 | high | 1 | 95.5 | 1,291 | – | 48.1 | 14.6 |
| GLM | GSQ-RCO 3.5-bit | Maya | 5090 | low | 2 | 86.3 | 662 | (base) | 9.8 | 16.1 |
| GLM | GSQ-RCO 3.5-bit | Maya | 5090 | high | 5 | 92.2 | 1,919 | +190 % | 62.3 | 20.1 |
| GLM | GSQ-RCO 3.5-bit | llama.cpp | 5090 | high | 1 | 93.9 | 1,354 | – | 47.1 | 14.4 |
| GLM | Maya-M | Maya | 5090 | high | 2 | 85.1 | 2,301 | – | 69.4 | 24.2 |
| ERNIE | MXFP4 | basalt | 5090 | low | 2 | 86.1 | 2,850 | (base) | 79.2 | 43.5 |
| ERNIE | MXFP4 | basalt | 5090 | medium | 1 | 100.0 | 4,468 | +57 % | 83.9 | 37.7 |
| Qwen3.8-Flash-Next | EXL3 5.05 bpw | ExLlamaV3 | 5090 | medium | 1 | 90.6 | 2,504 | – | 71.8 | 36.2 |
| Qwen3.8-Flash-Next | EXL3 5.05 bpw | ExLlamaV3 | 5090 | xhigh | 1 | 79.2 | 17,598 | – | 97.1 | 34.5 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ1_M | Strata | 5090 | medium | 1 | 45.1 | 2,992 | – | 75.9 | 174.3 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | Strata | 5090 | low | 2 | 95.5 | 3,624 | (base) | 80.7 | 142.2 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | Strata | 5090 | medium | 2 | 93.8 | 7,621 | +110 % | 89.8 | 147.9 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | llama.cpp | 5090 | low | 1 | 100.0 | 6,559 | (base) | 89.7 | 37.8 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | llama.cpp | 5090 | medium | 1 | 100.0 | 7,330 | +12 % | 89.8 | 38.0 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_XXS | llama.cpp | 5090 | low | 1 | 87.5 | 8,765 | (base) | 91.6 | 22.9 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_XXS | llama.cpp | 5090 | medium | 1 | 100.0 | 7,215 | -18 % | 89.3 | 23.2 |
| Qwen3.8-Flash-Next | UD-Q4_K_XL | Strata | 5090 | low | 1 | 94.6 | 2,992 | (base) | 75.1 | 87.0 |
| Qwen3.8-Flash-Next | UD-Q4_K_XL | Strata | 5090 | medium | 3 | 97.3 | 3,763 | +26 % | 79.8 | 86.5 |
| Qwen3.8-Flash-Next | UD-Q4_K_XL | llama.cpp | 5090 | medium | 1 | 99.2 | 5,545 | – | 86.0 | 38.8 |

## C. Balance of quality and speed (all models with graphics tests)

| # | Family | Quantization | Backend | GPU | Thinking | Runs | Auto % | By eye | Q | Min/task | Balance | Pareto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | medium | 2 | 90.3 | 2.9 | 59.5 | 1.8 | 0.78 | yes |
| 2 | Qwen4 | UD-Q4_K_XL | Strata | 5090 | medium | 4 | 89.2 | 5.4 | 71.8 | 3.6 | 0.71 | yes |
| 3 | Inkling | Maya-L | Maya | 5090 | high | 2 | 97.3 | 5.4 | 75.5 | 5.7 | 0.68 | yes |
| 4 | Qwen4 | UD-Q4_K_XL | Strata | 5090 | xhigh | 4 | 91.2 | 5.9 | 75.3 | 5.8 | 0.68 |  |
| 5 | DeepSeek | GSQ-RCO Coder IQ2_XXS | Strata | 5090 | high | 1 | 95.7 | 7.5 | 85.3 | 33.8 | 0.68 | yes |
| 6 | DeepSeek | EXL3 2.9 bpw | Maya | 5090 | low | 1 | 100.0 | 6.5 | 82.5 | 28.0 | 0.66 | yes |
| 7 | ERNIE | MXFP4 | basalt | 5090+4080 | medium | 8 | 98.2 | 6.2 | 80.0 | 17.8 | 0.65 | yes |
| 8 | DeepSeek | EXL3 2.9 bpw | Maya | 5090 | max | 2 | 97.5 | 6.5 | 81.3 | 58.1 | 0.63 |  |
| 9 | DeepSeek | Maya-S | Maya | 5090 | max | 2 | 96.3 | 6.2 | 79.4 | 55.6 | 0.62 |  |
| 10 | DeepSeek | EXL3 2.68 bpw | Maya | 5090 | high | 6 | 88.8 | 6.9 | 78.8 | 51.7 | 0.61 |  |
| 11 | DeepSeek | EXL3 2.25 bpw | Maya | 5090 | low | 2 | 98.7 | 5.6 | 77.5 | 38.6 | 0.61 |  |
| 12 | ERNIE | STQ | basalt | 5090+4080 | medium | 2 | 88.9 | 4.6 | 67.6 | 6.7 | 0.60 |  |
| 13 | DeepSeek | Maya-S | Maya | 5090 | high | 5 | 95.5 | 5.8 | 76.7 | 49.0 | 0.60 |  |
| 14 | ERNIE | MXFP4 | basalt | 5090 | medium | 4 | 97.0 | 5.3 | 75.1 | 25.1 | 0.59 |  |
| 15 | DeepSeek | UD-Q2_K_XL | Maya | 5090 | high | 2 | 95.4 | 5.6 | 75.8 | 53.6 | 0.59 |  |
| 16 | DeepSeek | EXL3 2.25 bpw | Maya | 5090 | high | 2 | 95.2 | 5.5 | 75.1 | 43.5 | 0.58 |  |
| 17 | DeepSeek | EXL3 2.9 bpw | Maya | 5090 | high | 5 | 91.5 | 5.8 | 74.7 | 55.8 | 0.58 |  |
| 18 | DeepSeek | GSQ-RCO IQ2_XS | Strata | 5090 | high | 2 | 92.1 | 5.5 | 73.5 | 32.6 | 0.58 |  |
| 19 | DeepSeek | Maya-XS | Maya | 5090 | high | 2 | 94.8 | 5.2 | 73.6 | 33.8 | 0.58 |  |
| 20 | DeepSeek | UD-IQ3_XXS | Maya | 5090 | high | 4 | 90.0 | 5.5 | 72.5 | 68.6 | 0.56 |  |
| 21 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | low | 1 | 61.9 | 2.8 | 44.7 | 2.5 | 0.56 |  |
| 22 | ERNIE | MXFP4 | basalt | 5090 | high | 3 | 82.6 | 5.7 | 69.6 | 29.3 | 0.54 |  |
| 23 | DeepSeek | EXL3 2.68 bpw | Maya | 5090 | low | 2 | 92.6 | 4.8 | 70.0 | 38.8 | 0.54 |  |
| 24 | DeepSeek | EXL3 2.25 bpw | Maya | 5090+4080 | high | 4 | 83.8 | 4.8 | 66.0 | 16.2 | 0.53 |  |
| 25 | GLM | EXL3 4.10 bpw | Maya | 5090 | high | 2 | 72.3 | 5.2 | 62.4 | 48.7 | 0.47 |  |
| 26 | DeepSeek | GSQ-RCO Coder IQ2_XXS | Maya | 5090 | high | 1 | 84.2 | 2.5 | 54.6 | 32.9 | 0.41 |  |
| 27 | Inkling | SQ-20 | Strata | 5090 | high | 2 | 55.3 | 3.8 | 46.4 | 8.6 | 0.40 |  |
| 28 | Ling | Maya-L | Maya | 5090 | high | 6 | 64.3 | 3.0 | 47.1 | 10.9 | 0.39 |  |
| 29 | DeepSeek | EXL3 2.68 bpw | Maya | 5090+4080 | high | 2 | 81.5 | 1.4 | 47.6 | 18.2 | 0.37 |  |
| 30 | GLM | GSQ-RCO 3.5-bit | Maya | 5090 | high | 2 | 57.9 | 3.5 | 46.4 | 30.8 | 0.34 |  |
| 31 | DeepSeek 1214 | UD-Q2_K_XL | Maya | 5090+4080 | high | 1 | 50.0 | 3.8 | 43.8 | 29.9 | 0.32 |  |
| 32 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | xhigh | 3 | 47.4 | 2.5 | 36.2 | 24.5 | 0.26 |  |
| 33 | Inkling | IQ2_XXS-mix | Maya | 5090 | high | 2 | 46.0 | 2.8 | 36.8 | 61.8 | 0.25 |  |
| 34 | DeepSeek | GSQ-RCO IQ2_XXS | Strata | 5090 | high | 1 | 10.0 | 0.5 | 7.5 | 16.4 | 0.03 |  |

## D. Best runs per test (auto score at least 80 %)

A run counts only if its automatic score on that test is at least 80 %. Per test, the best run of each model version is kept (by-eye rating, then auto). Min = minutes for that task; Tokens = that task's total tokens.

### Scene (s1_ocean_island)

17 model versions kept.

| Model | Quantization | Backend | GPU | Thinking | Auto % | By eye | Min | Tokens | Thinking % | Decode tok/s | Run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen4 | UD-Q4_K_XL | Strata | 5090 | xhigh | 100.0 | 7.5 | 3.5 | 67,099 | 86.2 | 326.2 | `20261204-222823_Qwen4-35B-A3B-UD-Q4_K_XL-strata-xhigh-SCENE` |
| ERNIE | MXFP4 | basalt | 5090+4080 | medium | 100.0 | 7.5 | 9.1 | 34,188 | 78.7 | 63.0 | `20261213-162619_ERNIE-5.5-Flash-MXFP4-basalt-linux-SCENE` |
| DeepSeek | GSQ-RCO IQ2_XS | Strata | 5090 | high | 100.0 | 7.5 | 24.0 | 39,511 | 83.0 | 27.8 | `20261026-125949_DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-strata-SCENE` |
| DeepSeek | EXL3 2.9 bpw | Maya | 5090 | high | 100.0 | 7.5 | 29.8 | 41,568 | 78.9 | 23.9 | `20261026-192905_DeepSeek-V4.1-Flash-1017-exl3-2.9bpw-LibertAIDAI-maya-SCENE` |
| DeepSeek | EXL3 2.68 bpw | Maya | 5090 | high | 100.0 | 7.5 | 48.4 | 63,756 | 85.9 | 22.1 | `20261104-203509_DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-SCENE` |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Strata | 5090 | high | 95.7 | 7.5 | 33.4 | 74,070 | 88.5 | 37.3 | `20261103-110731_DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-IQ2_XXS-strata-SCENE` |
| Inkling | Maya-L | Maya | 5090 | high | 100.0 | 7.0 | 4.4 | 62,992 | 81.1 | 243.5 | `20261127-224713_Inkling-2-mini-Maya-L-SCENE` |
| DeepSeek | Maya-S | Maya | 5090 | high | 100.0 | 7.0 | 29.1 | 41,848 | 78.4 | 24.0 | `20261026-120846_DeepSeek-V4.1-Flash-1017-Maya-S-SCENE` |
| Ling | Maya-L | Maya | 5090 | high | 95.7 | 7.0 | 9.0 | 44,186 | 75.7 | 83.2 | `20261127-203730_Ling-3.2-air-Maya-L-SCENE` |
| ERNIE | STQ | basalt | 5090+4080 | medium | 100.0 | 6.5 | 7.0 | 38,445 | 84.1 | 92.7 | `20261214-074421_ERNIE-5.5-Flash-STQ-basalt-linux-SCENE` |
| DeepSeek | EXL3 2.25 bpw | Maya | 5090 | low | 100.0 | 6.5 | 26.7 | 50,072 | 86.9 | 31.4 | `20261208-224100_DeepSeek-V4.1-Flash-1017-exl3-2.25bpw-turboderp-maya-low-SCENE` |
| DeepSeek | Maya-XS | Maya | 5090 | high | 100.0 | 6.5 | 27.4 | 72,608 | 45.2 | 44.3 | `20261102-044746_DeepSeek-V4.1-Flash-1017-Maya-XS-SCENE` |
| DeepSeek | UD-IQ3_XXS | Maya | 5090 | high | 95.7 | 6.5 | 45.7 | 50,666 | 81.3 | 18.5 | `20261029-231050_DeepSeek-V4.1-Flash-1017-UD-IQ3_XXS-maya-SCENE` |
| GLM | EXL3 4.10 bpw | Maya | 5090 | high | 95.7 | 6.0 | 40.1 | 40,720 | 80.5 | 16.9 | `20261026-143418_GLM-5.3-Flash-exl3-4.10bpw-maya-SCENE` |
| GLM | GSQ-RCO 3.5-bit | Maya | 5090 | high | 95.7 | 5.0 | 27.5 | 39,985 | 82.0 | 24.3 | `20261026-135859_GLM-5.3-Flash-GSQ-RCO-3.5bit-maya-SCENE` |
| DeepSeek | UD-Q2_K_XL | Maya | 5090 | high | 95.7 | 5.0 | 52.3 | 75,089 | 87.3 | 24.0 | `20261103-012159_DeepSeek-V4.1-Flash-1017-UD-Q2_K_XL-maya-SCENE` |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | medium | 100.0 | 4.0 | 0.9 | 8,411 | 18.6 | 162.6 | `20261026-125542_Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-SCENE` |

### Watch (e1_watch_unitas)

22 model versions kept.

| Model | Quantization | Backend | GPU | Thinking | Auto % | By eye | Min | Tokens | Thinking % | Decode tok/s | Run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek 1214 | UD-Q2_K_XL | Claude Code harness | 5090+4080 | 32k limit | 100.0 | 8.0 | 112.7 | – | – | – | `20261216-010941_DeepSeek-V4.1-Flash-1214-UD_Q2_K_XL-32k-claude-code-ENG` |
| DeepSeek 1214 | UD-Q2_K_XL | Maya | 5090+4080 | high | 100.0 | 7.5 | 54.4 | 143,358 | 85.7 | 44.1 | `20261215-101418_DeepSeek-V4.1-Flash-1214-UD_Q2_K_XL-maya-linux-ENG` |
| Qwen4 | UD-Q4_K_XL | Strata | 5090 | medium | 81.8 | 7.5 | 4.4 | 85,434 | 74.4 | 327.5 | `20261204-220351_Qwen4-35B-A3B-UD-Q4_K_XL-strata-medium-ENG` |
| DeepSeek | EXL3 2.25 bpw | Maya | 5090 | high | 100.0 | 7.0 | 43.0 | 81,041 | 84.6 | 31.5 | `20261208-210430_DeepSeek-V4.1-Flash-1017-exl3-2.25bpw-turboderp-maya-high-ENG` |
| DeepSeek | UD-IQ3_XXS | Maya | 5090 | high | 100.0 | 7.0 | 74.7 | 79,311 | 82.4 | 17.7 | `20261103-152413_DeepSeek-V4.1-Flash-1017-UD-IQ3_XXS-maya-ENG` |
| Inkling | IQ2_XXS-mix | Maya | 5090 | high | 100.0 | 7.0 | 75.8 | 74,408 | 79.2 | 16.4 | `20261130-082411_Inkling-2-small-IQ2_XXS-mix-Maya-ENG` |
| DeepSeek | EXL3 2.68 bpw | Maya | 5090 | high | 86.4 | 7.0 | 58.6 | 76,495 | 80.7 | 21.9 | `20261104-183158_DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-ENG` |
| ERNIE | MXFP4 | basalt | 5090 | medium | 100.0 | 6.5 | 35.7 | 67,611 | 79.5 | 31.7 | `20261207-183722_ernie-5.5-flash-preview-mxfp4-medium-ENG` |
| DeepSeek 1214 | UD-IQ3_XXS | Maya | 5090+4080 | 32k limit | 95.5 | 6.5 | 20.9 | 51,774 | 63.4 | 41.7 | `20261215-180145_DeepSeek-V4.1-Flash-1214-UD-IQ3_XXS-32k-maya-linux-ENG` |
| DeepSeek | Maya-S | Maya | 5090 | high | 100.0 | 6.0 | 61.7 | 82,317 | 79.6 | 22.3 | `20261028-195531_DeepSeek-V4.1-Flash-1017-Maya-S-high-ENG` |
| DeepSeek 1214 | UD-Q2_K_XL Q6 ngram (fixed by hand) | Maya | 5090+4080 | 32k limit | 100.0 | 6.0 | – | – | – | – | `20261215-172614_DeepSeek-V4.1-Flash-1214-UD_Q2_K_XL-Q6ngram-32k-PALfix-maya-linux-ENG` |
| DeepSeek | UD-Q2_K_XL | Maya | 5090 | high | 95.5 | 6.0 | 55.9 | 81,448 | 80.5 | 24.4 | `20261102-233413_DeepSeek-V4.1-Flash-1017-UD-Q2_K_XL-maya-ENG` |
| Inkling | SQ-20 | Strata | 5090 | high | 86.4 | 6.0 | 11.7 | 167,798 | 71.4 | 239.7 | `20261128-165126_Inkling-2-mini-SQ-20-Strata-ENG` |
| Inkling | Maya-L | Maya | 5090 | high | 100.0 | 5.5 | 6.7 | 99,457 | 81.1 | 247.4 | `20261127-223508_Inkling-2-mini-Maya-L-ENG` |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | xhigh | 100.0 | 5.5 | 15.0 | 97,383 | 84.2 | 108.7 | `20261128-204951_Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-ENG` |
| DeepSeek 1214 | EXL3 2.9 bpw | Maya | 5090+4080 | 32k limit | 95.5 | 5.5 | 21.7 | 54,985 | 59.9 | 43.0 | `20261215-155350_DeepSeek-V4.1-Flash-1214-EXL3-2.9bpw-32k-maya-linux-ENG` |
| DeepSeek | EXL3 2.9 bpw | Maya | 5090 | high | 100.0 | 5.0 | 76.5 | 90,522 | 84.0 | 19.8 | `20261105-072151_DeepSeek-V4.1-Flash-1017-exl3-2.9bpw-LibertAIDAI-maya-ENG` |
| DeepSeek | Maya-XS | Maya | 5090 | high | 100.0 | 5.0 | 42.0 | 112,936 | 29.2 | 44.9 | `20261102-000413_DeepSeek-V4.1-Flash-1017-Maya-XS-ENG` |
| DeepSeek | GSQ-RCO IQ2_XS | Strata | 5090 | high | 100.0 | 5.0 | 45.0 | 74,182 | 44.3 | 27.6 | `20261028-183221_DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-strata-high-ENG` |
| Ling | Maya-L | Maya | 5090 | high | 81.8 | 5.0 | 27.6 | 114,450 | 29.7 | 69.8 | `20261127-195801_Ling-3.2-air-Maya-L-ENG` |
| ERNIE | STQ | basalt | 5090+4080 | medium | 81.8 | 4.0 | 1.6 | 11,032 | 0.0 | 116.8 | `20261214-073137_ERNIE-5.5-Flash-STQ-basalt-linux-ENG` |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Maya | 5090 | high | 100.0 | 3.0 | 31.9 | 76,189 | 86.1 | 40.0 | `20261103-100101_DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-IQ2_XXS-maya-ENG` |

### Rocket (e2_rocket_launch)

13 model versions kept.

| Model | Quantization | Backend | GPU | Thinking | Auto % | By eye | Min | Tokens | Thinking % | Decode tok/s | Run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ERNIE | MXFP4 | basalt | 5090+4080 | medium | 100.0 | 8.0 | 14.3 | 53,848 | 78.9 | 63.1 | `20261213-182412_ERNIE-5.5-Flash-MXFP4-basalt-linux-ENG` |
| DeepSeek | EXL3 2.68 bpw | Maya | 5090 | high | 89.5 | 7.5 | 42.4 | 62,669 | 80.2 | 24.7 | `20261204-002046_DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-high-ENG` |
| Inkling | SQ-20 | Strata | 5090 | high | 94.7 | 7.0 | 8.4 | 125,692 | 71.0 | 250.2 | `20261128-165126_Inkling-2-mini-SQ-20-Strata-ENG` |
| DeepSeek | Maya-S | Maya | 5090 | high | 100.0 | 6.5 | 61.5 | 82,430 | 79.5 | 22.6 | `20261028-195531_DeepSeek-V4.1-Flash-1017-Maya-S-high-ENG` |
| DeepSeek | EXL3 2.25 bpw | Maya | 5090+4080 | high | 94.7 | 6.5 | 20.0 | 48,632 | 67.5 | 40.8 | `20261212-203821_DeepSeek-V4.1-Flash-EXL3-2.25bpw-maya-linux-ENG` |
| DeepSeek | UD-IQ3_XXS | Maya | 5090 | high | 94.7 | 6.5 | 71.6 | 80,775 | 81.2 | 19.0 | `20261103-152413_DeepSeek-V4.1-Flash-1017-UD-IQ3_XXS-maya-ENG` |
| DeepSeek | UD-Q2_K_XL | Maya | 5090 | high | 94.7 | 6.5 | 51.2 | 72,641 | 75.1 | 23.9 | `20261102-233413_DeepSeek-V4.1-Flash-1017-UD-Q2_K_XL-maya-ENG` |
| DeepSeek | EXL3 2.9 bpw | Maya | 5090 | max | 94.7 | 6.5 | 64.9 | 84,670 | 77.4 | 22.1 | `20261029-011403_DeepSeek-V4.1-Flash-1017-exl3-2.9bpw-LibertAIDAI-maya-max-ENG` |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | 5090 | xhigh | 84.2 | 5.5 | 22.2 | 75,086 | 76.5 | 56.7 | `20261128-204951_Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-ENG` |
| GLM | EXL3 4.10 bpw | Maya | 5090 | high | 84.2 | 4.5 | 60.7 | 63,491 | 51.7 | 17.4 | `20261030-231922_GLM-5.3-Flash-exl3-4.10bpw-maya-ENG` |
| Qwen4 | UD-Q4_K_XL | Strata | 5090 | medium | 84.2 | 3.0 | 2.6 | 52,205 | 63.8 | 338.6 | `20261204-224457_Qwen4-35B-A3B-UD-Q4_K_XL-strata-medium-ENG` |
| Inkling | Maya-L | Maya | 5090 | high | 89.5 | 2.0 | 4.6 | 62,838 | 70.4 | 231.6 | `20261127-223508_Inkling-2-mini-Maya-L-ENG` |
| Inkling | IQ2_XXS-mix | Maya | 5090 | high | 84.2 | 2.0 | 65.9 | 65,289 | 69.4 | 16.5 | `20261130-082411_Inkling-2-small-IQ2_XXS-mix-Maya-ENG` |

