# Model comparison: quantization, thinking level, quality and speed

Generated from the run folders by the comparison generator (`make_summary` loader). Updated on 10 December with four new ERNIE runs (engineering and scene, medium and high).

## Method

- **Auto %:** mean automatic score of the runs (checks passed).
- **By eye:** mean by-eye rating (scene = overall; engineering = mean of watch and rocket).
- **Tokens/task:** total generated tokens (answer + thinking) divided by the number of tasks.
- **vs low:** tokens/task compared with the `low` row of the same family, quantization and backend.
- **Thinking %:** reasoning tokens over total tokens. **Decode tok/s:** mean of the runs' decode speed.
- **Q (quality):** mean of Auto % and By eye x10 on the graphics tests. **Min/task:** real run minutes per task.
- **Balance (section C):** 2/3 normalised Q + 1/3 normalised speed (1/min per task), over all rows. **Pareto:** no other row is both better in Q and faster.
- **Best per test (section D):** runs with auto >= 80 % on that test; per model version (family, quantization, backend) the best by by-eye rating, then auto.

## A. Shared graphics tests (scene + engineering)

| Family | Quantization | Backend | Thinking | Runs | Auto % | By eye | Tokens/task | vs low | Thinking % | Decode tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek | EXL3 2.25 bpw | Maya | low | 2 | 98.7 | 5.6 | 57,818 | (base) | 82.1 | 27.4 |
| DeepSeek | EXL3 2.25 bpw | Maya | high | 2 | 95.2 | 5.5 | 78,149 | +35 % | 86.1 | 31.3 |
| DeepSeek | EXL3 2.68 bpw | Maya | low | 2 | 92.6 | 4.8 | 54,446 | (base) | 78.3 | 24.0 |
| DeepSeek | EXL3 2.68 bpw | Maya | high | 6 | 88.8 | 6.9 | 72,648 | +33 % | 83.5 | 23.7 |
| DeepSeek | EXL3 2.9 bpw | Maya | low | 1 | 100.0 | 6.5 | 40,088 | (base) | 81.8 | 24.6 |
| DeepSeek | EXL3 2.9 bpw | Maya | high | 5 | 91.5 | 5.8 | 69,264 | +73 % | 82.1 | 21.7 |
| DeepSeek | EXL3 2.9 bpw | Maya | max | 2 | 97.5 | 6.5 | 76,017 | +90 % | 79.9 | 22.6 |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Maya | high | 1 | 84.2 | 2.5 | 76,162 | – | 86.1 | 39.2 |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Strata | high | 1 | 95.7 | 7.5 | 74,070 | – | 88.5 | 37.3 |
| DeepSeek | GSQ-RCO IQ2_XS | Strata | high | 2 | 92.1 | 5.5 | 52,951 | – | 62.0 | 27.7 |
| DeepSeek | GSQ-RCO IQ2_XXS | Strata | high | 1 | 10.0 | 0.5 | 27,471 | – | 73.1 | 28.1 |
| DeepSeek | Maya-S | Maya | high | 5 | 95.5 | 5.8 | 67,823 | – | 80.9 | 24.0 |
| DeepSeek | Maya-S | Maya | max | 2 | 96.3 | 6.2 | 75,007 | – | 80.9 | 22.6 |
| DeepSeek | Maya-XS | Maya | high | 2 | 94.8 | 5.2 | 90,195 | – | 36.4 | 44.8 |
| DeepSeek | UD-IQ3_XXS | Maya | high | 4 | 90.0 | 5.5 | 73,089 | – | 77.1 | 18.1 |
| DeepSeek | UD-Q2_K_XL | Maya | high | 2 | 95.4 | 5.6 | 76,393 | – | 81.0 | 24.1 |
| GLM | EXL3 4.10 bpw | Maya | high | 2 | 72.3 | 5.2 | 50,535 | – | 64.9 | 17.2 |
| GLM | GSQ-RCO 3.5-bit | Maya | high | 2 | 57.9 | 3.5 | 41,016 | – | 79.9 | 22.9 |
| ERNIE | MXFP4 | llama.cpp | medium | 4 | 97.0 | 5.3 | 56,386 | – | 81.5 | 38.7 |
| ERNIE | MXFP4 | llama.cpp | high | 3 | 82.6 | 5.7 | 71,674 | – | 87.4 | 41.3 |
| Qwen4 | UD-Q4_K_XL | Strata | medium | 4 | 89.2 | 5.4 | 58,742 | – | 75.9 | 318.2 |
| Qwen4 | UD-Q4_K_XL | Strata | xhigh | 4 | 91.2 | 5.9 | 100,940 | – | 84.8 | 319.9 |
| Inkling | IQ2_XXS-mix | Maya | high | 2 | 46.0 | 2.8 | 60,374 | – | 75.6 | 16.4 |
| Inkling | Maya-L | Maya | high | 2 | 97.3 | 5.4 | 75,096 | – | 78.2 | 241.5 |
| Inkling | SQ-20 | Strata | high | 2 | 55.3 | 3.8 | 119,099 | – | 73.9 | 242.3 |
| Ling | Maya-L | Maya | high | 6 | 64.3 | 3.0 | 55,446 | – | 60.5 | 97.2 |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | low | 1 | 61.9 | 2.8 | 19,106 | (base) | 36.0 | 148.2 |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | medium | 2 | 90.3 | 2.9 | 12,833 | -33 % | 21.9 | 153.5 |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh | 3 | 47.4 | 2.5 | 85,619 | +348 % | 83.9 | 77.0 |

## B. Base suite (10 tasks), where available

Base has no by-eye ratings.

| Family | Quantization | Backend | Thinking | Runs | Auto % | Tokens/task | vs low | Thinking % | Decode tok/s |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek | Maya-S | Maya | high | 1 | 100.0 | 5,039 | – | 81.4 | 10.9 |
| GLM | EXL3 3.05 bpw | ExLlamaV3 | low | 2 | 83.5 | 867 | (base) | 11.6 | 14.2 |
| GLM | EXL3 3.05 bpw | ExLlamaV3 | high | 2 | 99.3 | 1,878 | +117 % | 62.3 | 13.8 |
| GLM | EXL3 3.05 bpw | ExLlamaV3 | max | 1 | 87.5 | 15,913 | +1735 % | 93.9 | 13.6 |
| GLM | EXL3 3.05 bpw | Maya | high | 1 | 100.0 | 1,401 | – | 46.7 | 19.2 |
| GLM | EXL3 3.05 bpw no MTP | ExLlamaV3 | low | 2 | 85.6 | 605 | (base) | 5.6 | 13.8 |
| GLM | EXL3 3.05 bpw no MTP | ExLlamaV3 | high | 2 | 90.3 | 1,842 | +204 % | 57.6 | 14.2 |
| GLM | EXL3 3.10 bpw | ExLlamaV3 | high | 1 | 95.5 | 1,291 | – | 48.1 | 14.6 |
| GLM | GSQ-RCO 3.5-bit | Maya | low | 2 | 86.3 | 662 | (base) | 9.8 | 16.1 |
| GLM | GSQ-RCO 3.5-bit | Maya | high | 5 | 92.2 | 1,919 | +190 % | 62.3 | 20.1 |
| GLM | GSQ-RCO 3.5-bit | llama.cpp | high | 1 | 93.9 | 1,354 | – | 47.1 | 14.4 |
| GLM | Maya-M | Maya | high | 2 | 85.1 | 2,301 | – | 69.4 | 24.2 |
| ERNIE | MXFP4 | llama.cpp | low | 2 | 86.1 | 2,850 | (base) | 79.2 | 43.5 |
| ERNIE | MXFP4 | llama.cpp | medium | 1 | 100.0 | 4,468 | +57 % | 83.9 | 37.7 |
| Qwen3.8-Flash-Next | EXL3 5.05 bpw | ExLlamaV3 | medium | 1 | 90.6 | 2,504 | – | 71.8 | 36.2 |
| Qwen3.8-Flash-Next | EXL3 5.05 bpw | ExLlamaV3 | xhigh | 1 | 79.2 | 17,598 | – | 97.1 | 34.5 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ1_M | Strata | medium | 1 | 45.1 | 2,992 | – | 75.9 | 174.3 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | Strata | low | 2 | 95.5 | 3,624 | (base) | 80.7 | 142.2 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | Strata | medium | 2 | 93.8 | 7,621 | +110 % | 89.8 | 147.9 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | llama.cpp | low | 1 | 100.0 | 6,559 | (base) | 89.7 | 37.8 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_S | llama.cpp | medium | 1 | 100.0 | 7,330 | +12 % | 89.8 | 38.0 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_XXS | llama.cpp | low | 1 | 87.5 | 8,765 | (base) | 91.6 | 22.9 |
| Qwen3.8-Flash-Next | GSQ-RCO IQ3_XXS | llama.cpp | medium | 1 | 100.0 | 7,215 | -18 % | 89.3 | 23.2 |
| Qwen3.8-Flash-Next | UD-Q4_K_XL | Strata | low | 1 | 94.6 | 2,992 | (base) | 75.1 | 87.0 |
| Qwen3.8-Flash-Next | UD-Q4_K_XL | Strata | medium | 3 | 97.3 | 3,763 | +26 % | 79.8 | 86.5 |
| Qwen3.8-Flash-Next | UD-Q4_K_XL | llama.cpp | medium | 1 | 99.2 | 5,545 | – | 86.0 | 38.8 |

## C. Balance of quality and speed (all models with graphics tests)

| # | Family | Quantization | Backend | Thinking | Runs | Auto % | By eye | Q | Min/task | Balance | Pareto |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | medium | 2 | 90.3 | 2.9 | 59.5 | 1.8 | 0.78 | yes |
| 2 | Qwen4 | UD-Q4_K_XL | Strata | medium | 4 | 89.2 | 5.4 | 71.8 | 3.6 | 0.71 | yes |
| 3 | Inkling | Maya-L | Maya | high | 2 | 97.3 | 5.4 | 75.5 | 5.7 | 0.68 | yes |
| 4 | Qwen4 | UD-Q4_K_XL | Strata | xhigh | 4 | 91.2 | 5.9 | 75.3 | 5.8 | 0.68 |  |
| 5 | DeepSeek | GSQ-RCO Coder IQ2_XXS | Strata | high | 1 | 95.7 | 7.5 | 85.3 | 33.8 | 0.68 | yes |
| 6 | DeepSeek | EXL3 2.9 bpw | Maya | low | 1 | 100.0 | 6.5 | 82.5 | 28.0 | 0.66 | yes |
| 7 | DeepSeek | EXL3 2.9 bpw | Maya | max | 2 | 97.5 | 6.5 | 81.3 | 58.1 | 0.63 |  |
| 8 | DeepSeek | Maya-S | Maya | max | 2 | 96.3 | 6.2 | 79.4 | 55.6 | 0.62 |  |
| 9 | DeepSeek | EXL3 2.68 bpw | Maya | high | 6 | 88.8 | 6.9 | 78.8 | 51.7 | 0.61 |  |
| 10 | DeepSeek | EXL3 2.25 bpw | Maya | low | 2 | 98.7 | 5.6 | 77.5 | 38.6 | 0.61 |  |
| 11 | DeepSeek | Maya-S | Maya | high | 5 | 95.5 | 5.8 | 76.7 | 49.0 | 0.60 |  |
| 12 | ERNIE | MXFP4 | llama.cpp | medium | 4 | 97.0 | 5.3 | 75.1 | 25.1 | 0.59 |  |
| 13 | DeepSeek | UD-Q2_K_XL | Maya | high | 2 | 95.4 | 5.6 | 75.8 | 53.6 | 0.59 |  |
| 14 | DeepSeek | EXL3 2.25 bpw | Maya | high | 2 | 95.2 | 5.5 | 75.1 | 43.5 | 0.58 |  |
| 15 | DeepSeek | EXL3 2.9 bpw | Maya | high | 5 | 91.5 | 5.8 | 74.7 | 55.8 | 0.58 |  |
| 16 | DeepSeek | GSQ-RCO IQ2_XS | Strata | high | 2 | 92.1 | 5.5 | 73.5 | 32.6 | 0.58 |  |
| 17 | DeepSeek | Maya-XS | Maya | high | 2 | 94.8 | 5.2 | 73.6 | 33.8 | 0.58 |  |
| 18 | DeepSeek | UD-IQ3_XXS | Maya | high | 4 | 90.0 | 5.5 | 72.5 | 68.6 | 0.56 |  |
| 19 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | low | 1 | 61.9 | 2.8 | 44.7 | 2.5 | 0.56 |  |
| 20 | ERNIE | MXFP4 | llama.cpp | high | 3 | 82.6 | 5.7 | 69.6 | 29.3 | 0.54 |  |
| 21 | DeepSeek | EXL3 2.68 bpw | Maya | low | 2 | 92.6 | 4.8 | 70.0 | 38.8 | 0.54 |  |
| 22 | GLM | EXL3 4.10 bpw | Maya | high | 2 | 72.3 | 5.2 | 62.4 | 48.7 | 0.47 |  |
| 23 | DeepSeek | GSQ-RCO Coder IQ2_XXS | Maya | high | 1 | 84.2 | 2.5 | 54.6 | 32.9 | 0.41 |  |
| 24 | Inkling | SQ-20 | Strata | high | 2 | 55.3 | 3.8 | 46.4 | 8.6 | 0.40 |  |
| 25 | Ling | Maya-L | Maya | high | 6 | 64.3 | 3.0 | 47.1 | 10.9 | 0.39 |  |
| 26 | GLM | GSQ-RCO 3.5-bit | Maya | high | 2 | 57.9 | 3.5 | 46.4 | 30.8 | 0.34 |  |
| 27 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh | 3 | 47.4 | 2.5 | 36.2 | 24.5 | 0.26 |  |
| 28 | Inkling | IQ2_XXS-mix | Maya | high | 2 | 46.0 | 2.8 | 36.8 | 61.8 | 0.25 |  |
| 29 | DeepSeek | GSQ-RCO IQ2_XXS | Strata | high | 1 | 10.0 | 0.5 | 7.5 | 16.4 | 0.03 |  |

## D. Best runs per test (auto score at least 80 %)

A run counts only if its automatic score on that test is at least 80 %. Per test, the best run of each model version is kept (by-eye rating, then auto). Min = minutes for that task; Tokens = that task's total tokens.

### Scene (s1_ocean_island)

16 model versions kept.

| Model | Quantization | Backend | Thinking | Auto % | By eye | Min | Tokens | Thinking % | Decode tok/s | Run |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen4 | UD-Q4_K_XL | Strata | xhigh | 100.0 | 7.5 | 3.5 | 67,099 | 86.2 | 326.2 | `20261204-222823_Qwen4-35B-A3B-UD-Q4_K_XL-strata-xhigh-SCENE` |
| DeepSeek | GSQ-RCO IQ2_XS | Strata | high | 100.0 | 7.5 | 24.0 | 39,511 | 83.0 | 27.8 | `20261026-125949_DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-strata-SCENE` |
| DeepSeek | EXL3 2.9 bpw | Maya | high | 100.0 | 7.5 | 29.8 | 41,568 | 78.9 | 23.9 | `20261026-192905_DeepSeek-V4.1-Flash-1017-exl3-2.9bpw-LibertAIDAI-maya-SCENE` |
| DeepSeek | EXL3 2.68 bpw | Maya | high | 100.0 | 7.5 | 48.4 | 63,756 | 85.9 | 22.1 | `20261104-203509_DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-SCENE` |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Strata | high | 95.7 | 7.5 | 33.4 | 74,070 | 88.5 | 37.3 | `20261103-110731_DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-IQ2_XXS-strata-SCENE` |
| Inkling | Maya-L | Maya | high | 100.0 | 7.0 | 4.4 | 62,992 | 81.1 | 243.5 | `20261127-224713_Inkling-2-mini-Maya-L-SCENE` |
| ERNIE | MXFP4 | llama.cpp | high | 100.0 | 7.0 | 25.5 | 67,808 | 88.5 | 44.5 | `20261209-230857_ernie-5.5-flash-preview-mxfp4-high-SCENE` |
| DeepSeek | Maya-S | Maya | high | 100.0 | 7.0 | 29.1 | 41,848 | 78.4 | 24.0 | `20261026-120846_DeepSeek-V4.1-Flash-1017-Maya-S-SCENE` |
| Ling | Maya-L | Maya | high | 95.7 | 7.0 | 9.0 | 44,186 | 75.7 | 83.2 | `20261127-203730_Ling-3.2-air-Maya-L-SCENE` |
| DeepSeek | EXL3 2.25 bpw | Maya | low | 100.0 | 6.5 | 26.7 | 50,072 | 86.9 | 31.4 | `20261208-224100_DeepSeek-V4.1-Flash-1017-exl3-2.25bpw-turboderp-maya-low-SCENE` |
| DeepSeek | Maya-XS | Maya | high | 100.0 | 6.5 | 27.4 | 72,608 | 45.2 | 44.3 | `20261102-044746_DeepSeek-V4.1-Flash-1017-Maya-XS-SCENE` |
| DeepSeek | UD-IQ3_XXS | Maya | high | 95.7 | 6.5 | 45.7 | 50,666 | 81.3 | 18.5 | `20261029-231050_DeepSeek-V4.1-Flash-1017-UD-IQ3_XXS-maya-SCENE` |
| GLM | EXL3 4.10 bpw | Maya | high | 95.7 | 6.0 | 40.1 | 40,720 | 80.5 | 16.9 | `20261026-143418_GLM-5.3-Flash-exl3-4.10bpw-maya-SCENE` |
| GLM | GSQ-RCO 3.5-bit | Maya | high | 95.7 | 5.0 | 27.5 | 39,985 | 82.0 | 24.3 | `20261026-135859_GLM-5.3-Flash-GSQ-RCO-3.5bit-maya-SCENE` |
| DeepSeek | UD-Q2_K_XL | Maya | high | 95.7 | 5.0 | 52.3 | 75,089 | 87.3 | 24.0 | `20261103-012159_DeepSeek-V4.1-Flash-1017-UD-Q2_K_XL-maya-SCENE` |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | medium | 100.0 | 4.0 | 0.9 | 8,411 | 18.6 | 162.6 | `20261026-125542_Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-SCENE` |

### Watch (e1_watch_unitas)

16 model versions kept.

| Model | Quantization | Backend | Thinking | Auto % | By eye | Min | Tokens | Thinking % | Decode tok/s | Run |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen4 | UD-Q4_K_XL | Strata | medium | 81.8 | 7.5 | 4.4 | 85,434 | 74.4 | 327.5 | `20261204-220351_Qwen4-35B-A3B-UD-Q4_K_XL-strata-medium-ENG` |
| DeepSeek | EXL3 2.25 bpw | Maya | high | 100.0 | 7.0 | 43.0 | 81,041 | 84.6 | 31.5 | `20261208-210430_DeepSeek-V4.1-Flash-1017-exl3-2.25bpw-turboderp-maya-high-ENG` |
| DeepSeek | UD-IQ3_XXS | Maya | high | 100.0 | 7.0 | 74.7 | 79,311 | 82.4 | 17.7 | `20261103-152413_DeepSeek-V4.1-Flash-1017-UD-IQ3_XXS-maya-ENG` |
| Inkling | IQ2_XXS-mix | Maya | high | 100.0 | 7.0 | 75.8 | 74,408 | 79.2 | 16.4 | `20261130-082411_Inkling-2-small-IQ2_XXS-mix-Maya-ENG` |
| DeepSeek | EXL3 2.68 bpw | Maya | high | 86.4 | 7.0 | 58.6 | 76,495 | 80.7 | 21.9 | `20261104-183158_DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-ENG` |
| ERNIE | MXFP4 | llama.cpp | medium | 100.0 | 6.5 | 35.7 | 67,611 | 79.5 | 31.7 | `20261207-183722_ernie-5.5-flash-preview-mxfp4-medium-ENG` |
| DeepSeek | Maya-S | Maya | high | 100.0 | 6.0 | 61.7 | 82,317 | 79.6 | 22.3 | `20261028-195531_DeepSeek-V4.1-Flash-1017-Maya-S-high-ENG` |
| DeepSeek | UD-Q2_K_XL | Maya | high | 95.5 | 6.0 | 55.9 | 81,448 | 80.5 | 24.4 | `20261102-233413_DeepSeek-V4.1-Flash-1017-UD-Q2_K_XL-maya-ENG` |
| Inkling | SQ-20 | Strata | high | 86.4 | 6.0 | 11.7 | 167,798 | 71.4 | 239.7 | `20261128-165126_Inkling-2-mini-SQ-20-Strata-ENG` |
| Inkling | Maya-L | Maya | high | 100.0 | 5.5 | 6.7 | 99,457 | 81.1 | 247.4 | `20261127-223508_Inkling-2-mini-Maya-L-ENG` |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh | 100.0 | 5.5 | 15.0 | 97,383 | 84.2 | 108.7 | `20261128-204951_Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-ENG` |
| DeepSeek | EXL3 2.9 bpw | Maya | high | 100.0 | 5.0 | 76.5 | 90,522 | 84.0 | 19.8 | `20261105-072151_DeepSeek-V4.1-Flash-1017-exl3-2.9bpw-LibertAIDAI-maya-ENG` |
| DeepSeek | Maya-XS | Maya | high | 100.0 | 5.0 | 42.0 | 112,936 | 29.2 | 44.9 | `20261102-000413_DeepSeek-V4.1-Flash-1017-Maya-XS-ENG` |
| DeepSeek | GSQ-RCO IQ2_XS | Strata | high | 100.0 | 5.0 | 45.0 | 74,182 | 44.3 | 27.6 | `20261028-183221_DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-strata-high-ENG` |
| Ling | Maya-L | Maya | high | 81.8 | 5.0 | 27.6 | 114,450 | 29.7 | 69.8 | `20261127-195801_Ling-3.2-air-Maya-L-ENG` |
| DeepSeek | GSQ-RCO Coder IQ2_XXS | Maya | high | 100.0 | 3.0 | 31.9 | 76,189 | 86.1 | 40.0 | `20261103-100101_DeepSeek-V4.1-Flash-1017-GSQ-RCO-Coder-IQ2_XXS-maya-ENG` |

### Rocket (e2_rocket_launch)

13 model versions kept.

| Model | Quantization | Backend | Thinking | Auto % | By eye | Min | Tokens | Thinking % | Decode tok/s | Run |
|---|---|---|---|---|---|---|---|---|---|---|
| ERNIE | MXFP4 | llama.cpp | medium | 100.0 | 8.0 | 22.5 | 62,798 | 83.3 | 46.8 | `20261207-183722_ernie-5.5-flash-preview-mxfp4-medium-ENG` |
| DeepSeek | EXL3 2.68 bpw | Maya | high | 89.5 | 7.5 | 42.4 | 62,669 | 80.2 | 24.7 | `20261204-002046_DeepSeek-V4.1-Flash-1017-exl3-2.68bpw-turboderp-maya-high-ENG` |
| Inkling | SQ-20 | Strata | high | 94.7 | 7.0 | 8.4 | 125,692 | 71.0 | 250.2 | `20261128-165126_Inkling-2-mini-SQ-20-Strata-ENG` |
| DeepSeek | Maya-S | Maya | high | 100.0 | 6.5 | 61.5 | 82,430 | 79.5 | 22.6 | `20261028-195531_DeepSeek-V4.1-Flash-1017-Maya-S-high-ENG` |
| DeepSeek | UD-IQ3_XXS | Maya | high | 94.7 | 6.5 | 71.6 | 80,775 | 81.2 | 19.0 | `20261103-152413_DeepSeek-V4.1-Flash-1017-UD-IQ3_XXS-maya-ENG` |
| DeepSeek | UD-Q2_K_XL | Maya | high | 94.7 | 6.5 | 51.2 | 72,641 | 75.1 | 23.9 | `20261102-233413_DeepSeek-V4.1-Flash-1017-UD-Q2_K_XL-maya-ENG` |
| DeepSeek | EXL3 2.9 bpw | Maya | max | 94.7 | 6.5 | 64.9 | 84,670 | 77.4 | 22.1 | `20261029-011403_DeepSeek-V4.1-Flash-1017-exl3-2.9bpw-LibertAIDAI-maya-max-ENG` |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh | 84.2 | 5.5 | 22.2 | 75,086 | 76.5 | 56.7 | `20261128-204951_Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata-ENG` |
| GLM | EXL3 4.10 bpw | Maya | high | 84.2 | 4.5 | 60.7 | 63,491 | 51.7 | 17.4 | `20261030-231922_GLM-5.3-Flash-exl3-4.10bpw-maya-ENG` |
| DeepSeek | EXL3 2.25 bpw | Maya | low | 94.7 | 3.0 | 40.1 | 54,874 | 77.1 | 22.8 | `20261208-193556_DeepSeek-V4.1-Flash-1017-exl3-2.25bpw-turboderp-maya-low-ENG` |
| Qwen4 | UD-Q4_K_XL | Strata | medium | 84.2 | 3.0 | 2.6 | 52,205 | 63.8 | 338.6 | `20261204-224457_Qwen4-35B-A3B-UD-Q4_K_XL-strata-medium-ENG` |
| Inkling | Maya-L | Maya | high | 89.5 | 2.0 | 4.6 | 62,838 | 70.4 | 231.6 | `20261127-223508_Inkling-2-mini-Maya-L-ENG` |
| Inkling | IQ2_XXS-mix | Maya | high | 84.2 | 2.0 | 65.9 | 65,289 | 69.4 | 16.5 | `20261130-082411_Inkling-2-small-IQ2_XXS-mix-Maya-ENG` |

