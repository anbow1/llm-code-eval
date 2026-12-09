# Model comparison by quantization and thinking level

Generated from the run folders. Each row groups the runs of one family, quantization, backend and thinking level (`low`, `medium`, `high`, `xhigh`, `max`). The `vs low` column compares tokens per task with the `low` row of the same quantization and backend.

## Method

- **Auto %:** mean automatic score of the runs in the row (checks passed).
- **By eye:** mean of the by-eye ratings (scene = overall; engineering = mean of watch and rocket).
- **Tokens/task:** total generated tokens (answer + thinking) divided by the number of tasks, over all runs in the row.
- **vs low (tokens):** tokens/task of this row compared with the `low` row of the same family, quantization and backend. Rows with different test mixes are only roughly comparable.
- **Thinking %:** reasoning tokens divided by total tokens.
- **Decode tok/s:** mean of the runs' average decode speed.
- Time limits (60, 180 min) and `default (high)` are merged into the level name; `default (high)` is counted as `high`.

## A. Shared graphics tests (scene + engineering)

| Family | Quantization | Backend | Thinking level | Runs | Auto % | By eye | Tokens/task | vs low (tokens) | Thinking % | Decode tok/s |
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
| ERNIE | MXFP4 | llama.cpp | medium | 2 | 97.8 | 5.1 | 56,808 | – | 82.0 | 35.1 |
| ERNIE | MXFP4 | llama.cpp | high | 1 | 47.7 | 3.2 | 52,864 | – | 88.1 | 39.2 |
| Qwen4 | UD-Q4_K_XL | Strata | medium | 4 | 89.2 | 5.4 | 58,742 | – | 75.9 | 318.2 |
| Qwen4 | UD-Q4_K_XL | Strata | xhigh | 4 | 91.2 | 5.9 | 100,940 | – | 84.8 | 319.9 |
| Inkling | IQ2_XXS-mix | Maya | high | 2 | 46.0 | 2.8 | 60,374 | – | 75.6 | 16.4 |
| Inkling | Maya-L | Maya | high | 2 | 97.3 | 5.4 | 75,096 | – | 78.2 | 241.5 |
| Inkling | SQ-20 | Strata | high | 2 | 55.3 | 3.8 | 119,099 | – | 73.9 | 242.3 |

## B. Base suite (10 tasks), where available

Base has no by-eye ratings. Rows exist only for families that ran the base suite.

| Family | Quantization | Backend | Thinking level | Runs | Auto % | Tokens/task | vs low (tokens) | Thinking % | Decode tok/s |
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
