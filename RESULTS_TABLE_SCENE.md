# Results table: scene suite (--suite scene)

1 large graphics task: a boat rocking on an ocean next to a tropical island (Three.js, 60 min). The checks test what can be measured (the boat floats on the waves the shader draws, swaying leaves, shadows, fog, sky); how good it looks is compared on scene_gallery.jpg and in each run's scene.html.

Hardware: RTX 5090 32 GB + 128 GB RAM, and RTX 4080 16 GB + 32 GB DDR5; since 12 Dec also RTX 5090 + RTX 4080 in one PC (the GPU column says which). All runs: temperature 1.0, sampling preset recommended by the model maker, 60-minute and 98,304-token limit for the task (30 minutes in the first runs). Settings that were run more than once are averaged under "Mean per setting"; every single run is listed under "Every run".

## Mean per setting

**Score @10 min/32k** = the score if every task had to finish within 10 minutes and 32,768 tokens (the `--limits practical` profile; later tasks count as 0). **Broken** = share of tasks where generation itself failed: ran out of tokens or time, stopped mid-thought, looped, or gave no final answer.

| # | Model | Quant | Backend | GPU | Reasoning effort | Runs | Mean score | Min–max | Score @10 min/32k | Broken | Mean time (min) | Mean tokens | Avg tok/s (from time) | VRAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | medium | 1 | **100.0%** | – | 100.0% | 0% | 1.2 | 8.4k | 155.8 | 30.8 |
| 2 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | 2 | **100.0%** | 100–100 | 0.0% | 0% | 4.7 | 76.8k | 308.3 | 29.5 |
| 3 | Inkling-2-Mini | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 1 | **100.0%** | – | 0.0% | 0% | 4.9 | 63.0k | 238.6 | 25.7 |
| 4 | ERNIE-5.5-Flash | STQ | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | 1 | **100.0%** | – | 0.0% | 0% | 7.4 | 38.4k | 91.5 | 45.7 |
| 5 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XS | Strata | RTX 5090 32 GB + 192 GB RAM | high | 1 | **100.0%** | – | 0.0% | 0% | 24.3 | 39.5k | 27.4 | 31.3 |
| 6 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | high | 1 | **100.0%** | – | 0.0% | 0% | 25.9 | 67.8k | 44.3 | 30.1 |
| 7 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | 1 | **100.0%** | – | 0.0% | 0% | 27.1 | 50.1k | 31.3 | 31.0 |
| 8 | DeepSeek-V4.1-Flash | Maya-XS | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **100.0%** | – | 0.0% | 0% | 27.9 | 72.6k | 44.2 | 31.2 |
| 9 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | 1 | **100.0%** | – | 0.0% | 0% | 28.0 | 40.1k | 24.2 | 31.0 |
| 10 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **100.0%** | – | 0.0% | 0% | 30.2 | 41.6k | 23.2 | 31.2 |
| 11 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | max, 60 min | 1 | **100.0%** | – | 0.0% | 0% | 44.5 | 60.0k | 22.7 | 31.0 |
| 12 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | 4 | **98.9%** | 96–100 | 0.0% | 0% | 14.3 | 45.7k | 54.6 | 46.2 |
| 13 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | 2 | **97.8%** | 96–100 | 0.0% | 0% | 20.8 | 42.7k | 35.0 | 31.2 |
| 14 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 2 | **97.8%** | 96–100 | 0.0% | 0% | 45.0 | 57.9k | 21.6 | 31.0 |
| 15 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 3 | **97.1%** | 96–100 | 0.0% | 0% | 43.3 | 60.3k | 23.5 | 31.3 |
| 16 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | 1 | **95.7%** | – | 0.0% | 0% | 24.3 | 34.7k | 24.2 | 30.9 |
| 17 | GLM-5.3-Flash | GSQ-RCO 3.5-bit | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **95.7%** | – | 0.0% | 0% | 27.8 | 40.0k | 24.2 | 31.0 |
| 18 | DeepSeek-V4.1-Flash | GSQ-RCO Coder IQ2_XXS | Strata | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | **95.7%** | – | 0.0% | 0% | 33.8 | 74.1k | 37.0 | 31.2 |
| 19 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | **95.7%** | – | 0.0% | 0% | 34.1 | 67.3k | 33.3 | 31.0 |
| 20 | GLM-5.3-Flash | EXL3 4.10 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 180 min | 1 | **95.7%** | – | 0.0% | 0% | 40.5 | 40.7k | 16.9 | 30.7 |
| 21 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | max, 60 min | 1 | **95.7%** | – | 0.0% | 0% | 45.5 | 60.2k | 22.2 | 31.3 |
| 22 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | **95.7%** | – | 0.0% | 0% | 49.7 | 70.9k | 24.0 | 31.3 |
| 23 | DeepSeek-V4.1-Flash | UD-Q2_K_XL | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | **95.7%** | – | 0.0% | 0% | 52.9 | 75.1k | 23.9 | 31.0 |
| 24 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | 2 | **95.7%** | 91–100 | 0.0% | 0% | 4.1 | 66.5k | 308.0 | 29.4 |
| 25 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 2 | **93.5%** | 91–96 | 0.0% | 0% | 15.5 | 46.5k | 51.3 | 46.6 |
| 26 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | 2 | **93.5%** | 87–100 | 0.0% | 0% | 28.8 | 42.6k | 24.9 | 31.4 |
| 27 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 2 | **89.2%** | 83–96 | 0.0% | 0% | 50.7 | 53.6k | 17.8 | 31.0 |
| 28 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 1 | **82.6%** | – | 0.0% | 0% | 19.6 | 54.4k | 47.8 | 46.1 |
| 29 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 3 | **63.8%** | 0–96 | 0.0% | 33% | 7.9 | 43.9k | 96.3 | 31.2 |
| 30 | Inkling-2-Mini | SQ-20 | Strata | RTX 5090 32 GB + 192 GB RAM | high (Strata config) | 1 | **20.0%** | – | 0.0% | 0% | 4.9 | 63.8k | 236.3 | 26.0 |
| 31 | Inkling-2-Small | IQ2_XXS-mix | Maya | RTX 5090 32 GB + 192 GB RAM | default (high), 60 min | 1 | **0.0%** | – | 0.0% | 0% | 42.7 | 41.4k | 16.3 | 31.1 |
| 32 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh, 60 min | 1 | **0.0%** | – | 0.0% | 100% | 60.0 | ~76.9k | 21.4 | 31.0 |

## Stability (settings run 2+ times)

**Solved every run** = tasks with 100% in all runs. **Identical answers** = tasks where every run produced exactly the same code or answer; expect 0 at temperature 1.0, and close to all at temperature 0 on a deterministic backend. **Problem tasks** = tasks scored below 90% in at least half of the runs (and at least twice): failed/runs, then how (wrong = wrong answer; time, limit, none = out of time or tokens, or stopped mid-thought).

| Model | Quant | Backend | GPU | Effort | Temp. | Runs | Mean | Std dev | Worst | Solved every run | Broken | Identical answers | Problem tasks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | 1 | 2 | **100.0%** | 0.0 | 100.0% | 1/1 | 0% | 0/1 | – |
| ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | 1 | 4 | **98.9%** | 2.1 | 95.7% | 0/1 | 0% | 0/1 | – |
| ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | 1 | 2 | **97.8%** | 3.0 | 95.7% | 0/1 | 0% | 0/1 | – |
| DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | 2 | **97.8%** | 3.0 | 95.7% | 0/1 | 0% | 0/1 | – |
| DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | 3 | **97.1%** | 2.5 | 95.7% | 0/1 | 0% | 0/1 | – |
| Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | 1 | 2 | **95.7%** | 6.2 | 91.3% | 0/1 | 0% | 0/1 | – |
| DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 1 | 2 | **93.5%** | 3.1 | 91.3% | 0/1 | 0% | 0/1 | – |
| DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | 2 | **93.5%** | 9.2 | 87.0% | 0/1 | 0% | 0/1 | – |
| DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | 1 | 2 | **89.2%** | 9.3 | 82.6% | 0/1 | 0% | 0/1 | – |
| Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 1 | 3 | **63.8%** | 55.3 | 0.0% | 0/1 | 33% | 0/1 | – |

## Every run

| # | Run | Model | Quant | Backend | GPU | Reasoning effort | Score | Python | Three.js | Time (min) | Total tokens | of which thinking | Answer | Avg tok/s (from time) | tok/s (decode) | VRAM GB | RAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 26.10 12:55 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 1.2 | 8.4k | 1.6k | 6.8k | **152.4** | 163 | 30.8 | 85.8 |
| 2 | 04.12 23:04 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 3.6 | 58.6k | 48.1k | 10.5k | **321.0** | 325 | 29.3 | 88.4 |
| 3 | 04.12 22:28 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | **100.0%** | n/a | 100.0 | 4.1 | 67.1k | 57.9k | 9.2k | **322.1** | 326 | 29.4 | 85.7 |
| 4 | 27.11 22:47 | Inkling-2-Mini | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **100.0%** | n/a | 100.0 | 4.9 | 63.0k | 51.1k | 11.9k | **241.2** | 244 | 25.7 | 41.3 |
| 5 | 04.12 23:07 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | **100.0%** | n/a | 100.0 | 5.3 | 86.4k | 73.7k | 12.7k | **299.6** | 302 | 29.5 | 95.1 |
| 6 | 14.12 07:44 | ERNIE-5.5-Flash | STQ | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 7.4 | 38.4k | 32.3k | 6.1k | **92.1** | 93 | 45.7 | 86.0 |
| 7 | 13.12 16:26 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 9.5 | 34.2k | 26.9k | 7.3k | **62.7** | 63 | 45.6 | 138.4 |
| 8 | 12.12 20:14 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 16.9 | 46.4k | 38.4k | 8.1k | **47.0** | 47 | 29.7 | 143.1 |
| 9 | 09.12 22:50 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 18.0 | 45.5k | 39.4k | 6.1k | **43.0** | 43 | 30.1 | 164.2 |
| 10 | 13.12 17:42 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 18.4 | 55.7k | 48.2k | 7.5k | **51.6** | 52 | 46.0 | 140.2 |
| 11 | 26.10 12:59 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XS | Strata | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 24.3 | 39.5k | 32.8k | 6.7k | **27.4** | 28 | 31.3 | 166.4 |
| 12 | 09.12 23:08 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 25.9 | 67.8k | 60.0k | 7.8k | **44.3** | 44 | 30.1 | 160.4 |
| 13 | 08.12 22:41 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | **100.0%** | n/a | 100.0 | 27.1 | 50.1k | 43.5k | 6.5k | **31.3** | 31 | 31.0 | 154.9 |
| 14 | 02.11 04:47 | DeepSeek-V4.1-Flash | Maya-XS | Maya | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 27.9 | 72.6k | 32.8k | 39.8k | **44.1** | 44 | 31.2 | 118.5 |
| 15 | 26.10 16:43 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | **100.0%** | n/a | 100.0 | 28.0 | 40.1k | 32.8k | 7.3k | **24.2** | 25 | 31.0 | 177.0 |
| 16 | 26.10 12:08 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 29.4 | 41.8k | 32.8k | 9.1k | **24.0** | 24 | 31.3 | 163.2 |
| 17 | 26.10 19:29 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 30.2 | 41.6k | 32.8k | 8.8k | **23.3** | 24 | 31.2 | 187.2 |
| 18 | 26.10 21:35 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | max, 60 min | **100.0%** | n/a | 100.0 | 44.5 | 60.0k | 51.2k | 8.8k | **22.7** | 23 | 31.0 | 189.1 |
| 19 | 04.11 20:35 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **100.0%** | n/a | 100.0 | 48.8 | 63.8k | 54.8k | 9.0k | **22.0** | 22 | 31.3 | 173.4 |
| 20 | 26.10 22:20 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **100.0%** | n/a | 100.0 | 49.7 | 68.2k | 59.7k | 8.5k | **23.1** | 23 | 31.0 | 190.2 |
| 21 | 27.11 22:01 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **95.7%** | n/a | 95.7 | 7.2 | 43.1k | 33.3k | 9.8k | **105.9** | 106 | 31.2 | 77.4 |
| 22 | 27.11 20:37 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **95.7%** | n/a | 95.7 | 9.5 | 44.2k | 33.5k | 10.7k | **81.8** | 83 | 30.3 | 70.1 |
| 23 | 13.12 18:57 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **95.7%** | n/a | 95.7 | 12.6 | 46.4k | 38.3k | 8.2k | **63.5** | 64 | 46.2 | 140.7 |
| 24 | 13.12 22:17 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **95.7%** | n/a | 95.7 | 14.3 | 53.1k | 32.8k | 20.3k | **63.9** | 64 | 46.6 | 132.6 |
| 25 | 07.12 20:19 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | **95.7%** | n/a | 95.7 | 23.5 | 40.0k | 33.8k | 6.3k | **28.9** | 31 | 31.2 | 146.6 |
| 26 | 04.12 02:12 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | **95.7%** | n/a | 95.7 | 24.3 | 34.7k | 28.1k | 6.7k | **24.2** | 24 | 30.9 | 179.8 |
| 27 | 26.10 13:58 | GLM-5.3-Flash | GSQ-RCO 3.5-bit | Maya | RTX 5090 32 GB + 192 GB RAM | high | **95.7%** | n/a | 95.7 | 27.8 | 40.0k | 32.8k | 7.2k | **24.3** | 24 | 31.0 | 129.0 |
| 28 | 03.11 11:07 | DeepSeek-V4.1-Flash | GSQ-RCO Coder IQ2_XXS | Strata | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 33.8 | 74.1k | 65.5k | 8.5k | **37.0** | 37 | 31.2 | 68.3 |
| 29 | 08.12 23:08 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 34.1 | 67.3k | 60.6k | 6.7k | **33.2** | 33 | 31.0 | 152.7 |
| 30 | 04.12 02:37 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 36.0 | 50.9k | 42.6k | 8.2k | **23.8** | 24 | 30.9 | 180.1 |
| 31 | 05.11 09:51 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 40.3 | 47.6k | 39.0k | 8.6k | **19.9** | 20 | 31.0 | 189.5 |
| 32 | 26.10 14:34 | GLM-5.3-Flash | EXL3 4.10 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 180 min | **95.7%** | n/a | 95.7 | 40.5 | 40.7k | 32.8k | 7.9k | **16.9** | 17 | 30.7 | 155.7 |
| 33 | 22.11 23:03 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 45.0 | 66.3k | 58.1k | 8.2k | **24.8** | 25 | 31.3 | 178.0 |
| 34 | 26.10 23:16 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | max, 60 min | **95.7%** | n/a | 95.7 | 45.5 | 60.2k | 50.8k | 9.4k | **22.2** | 22 | 31.3 | 166.4 |
| 35 | 29.10 23:10 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 46.2 | 50.7k | 41.2k | 9.5k | **18.5** | 18 | 31.0 | 191.0 |
| 36 | 27.10 00:01 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 49.7 | 70.9k | 63.3k | 7.7k | **24.0** | 24 | 31.3 | 166.2 |
| 37 | 03.11 01:21 | DeepSeek-V4.1-Flash | UD-Q2_K_XL | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **95.7%** | n/a | 95.7 | 52.9 | 75.1k | 65.6k | 9.5k | **23.9** | 24 | 31.0 | 177.8 |
| 38 | 04.12 22:23 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | **91.3%** | n/a | 91.3 | 4.6 | 74.4k | 64.0k | 10.4k | **295.2** | 298 | 29.4 | 84.5 |
| 39 | 12.12 21:18 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **91.3%** | n/a | 91.3 | 16.7 | 39.9k | 32.8k | 7.0k | **40.6** | 41 | 46.0 | 21.7 |
| 40 | 26.10 11:37 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | **87.0%** | n/a | 87.0 | 28.2 | 43.4k | 32.8k | 10.6k | **25.9** | 26 | 31.4 | 161.6 |
| 41 | 13.12 23:11 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **82.6%** | n/a | 82.6 | 19.6 | 54.4k | 32.8k | 21.6k | **47.8** | 48 | 46.1 | 25.7 |
| 42 | 03.11 17:51 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high, 60 min | **82.6%** | n/a | 82.6 | 55.2 | 56.5k | 46.7k | 9.9k | **17.2** | 18 | 31.0 | 191.0 |
| 43 | 28.11 17:12 | Inkling-2-Mini | SQ-20 | Strata | RTX 5090 32 GB + 192 GB RAM | high (Strata config) | **20.0%** | n/a | 20.0 | 4.9 | 63.8k | 55.0k | 8.8k | **237.4** | 240 | 26.0 | 40.3 |
| 44 | 27.11 21:09 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **0.0%** | n/a | 0.0 | 7.0 | 44.4k | 33.4k | 11.0k | **106.2** | 107 | 31.1 | 78.0 |
| 45 | 30.11 10:46 | Inkling-2-Small | IQ2_XXS-mix | Maya | RTX 5090 32 GB + 192 GB RAM | default (high), 60 min | **0.0%** | n/a | 0.0 | 42.7 | 41.4k | 32.7k | 8.7k | **16.3** | 16 | 31.1 | 160.6 |
| 46 | 28.11 21:28 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh, 60 min | **0.0%** | n/a | 0.0 | 60.0 | ~76.9k | ~74.3k | ~2.7k | **21.4** | 21 | 31.0 | 155.2 |

## Score per task (%)

| Run | Model / effort | s1_ocean_island |
|---|---|---|
| 26.10 12:55 | Qwen3.8-Flash-Next NVFP4 GPTQ (Strata) / medium | 100 |
| 04.12 23:04 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / medium | 100 |
| 04.12 22:28 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / xhigh | 100 |
| 27.11 22:47 | Inkling-2-Mini Maya-L (Maya) / default (high) | 100 |
| 04.12 23:07 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / xhigh | 100 |
| 14.12 07:44 | ERNIE-5.5-Flash STQ (basalt) / medium | 100 |
| 13.12 16:26 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 |
| 12.12 20:14 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 |
| 09.12 22:50 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 |
| 13.12 17:42 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 |
| 26.10 12:59 | DeepSeek-V4.1-Flash GSQ-RCO IQ2_XS (Strata) / high | 100 |
| 09.12 23:08 | ERNIE-5.5-Flash MXFP4 (basalt) / high | 100 |
| 08.12 22:41 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / low | 100 |
| 02.11 04:47 | DeepSeek-V4.1-Flash Maya-XS (Maya) / high | 100 |
| 26.10 16:43 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / low | 100 |
| 26.10 12:08 | DeepSeek-V4.1-Flash Maya-S (Maya) / high | 100 |
| 26.10 19:29 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / high | 100 |
| 26.10 21:35 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / max, 60 min | 100 |
| 04.11 20:35 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high, 60 min | 100 |
| 26.10 22:20 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / high, 60 min | 100 |
| 27.11 22:01 | Ling-3.2-air Maya-L (Maya) / default (high) | 96 |
| 27.11 20:37 | Ling-3.2-air Maya-L (Maya) / default (high) | 96 |
| 13.12 18:57 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 96 |
| 13.12 22:17 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / high | 96 |
| 07.12 20:19 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 96 |
| 04.12 02:12 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / low | 96 |
| 26.10 13:58 | GLM-5.3-Flash GSQ-RCO 3.5-bit (Maya) / high | 96 |
| 03.11 11:07 | DeepSeek-V4.1-Flash GSQ-RCO Coder IQ2_XXS (Strata) / high, 60 min | 96 |
| 08.12 23:08 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / high, 60 min | 96 |
| 04.12 02:37 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high, 60 min | 96 |
| 05.11 09:51 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / high, 60 min | 96 |
| 26.10 14:34 | GLM-5.3-Flash EXL3 4.10 bpw (Maya) / high, 180 min | 96 |
| 22.11 23:03 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high, 60 min | 96 |
| 26.10 23:16 | DeepSeek-V4.1-Flash Maya-S (Maya) / max, 60 min | 96 |
| 29.10 23:10 | DeepSeek-V4.1-Flash UD-IQ3_XXS (Maya) / high, 60 min | 96 |
| 27.10 00:01 | DeepSeek-V4.1-Flash Maya-S (Maya) / high, 60 min | 96 |
| 03.11 01:21 | DeepSeek-V4.1-Flash UD-Q2_K_XL (Maya) / high, 60 min | 96 |
| 04.12 22:23 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / medium | 91 |
| 12.12 21:18 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / high | 91 |
| 26.10 11:37 | DeepSeek-V4.1-Flash Maya-S (Maya) / high | 87 |
| 13.12 23:11 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high | 83 |
| 03.11 17:51 | DeepSeek-V4.1-Flash UD-IQ3_XXS (Maya) / high, 60 min | 83 |
| 28.11 17:12 | Inkling-2-Mini SQ-20 (Strata) / high (Strata config) | 20 |
| 27.11 21:09 | Ling-3.2-air Maya-L (Maya) / default (high) | 0 |
| 30.11 10:46 | Inkling-2-Small IQ2_XXS-mix (Maya) / default (high), 60 min | 0 |
| 28.11 21:28 | Qwen3.8-Flash-Next NVFP4 GPTQ (Strata) / xhigh, 60 min | 0 (time) |

## By eye

How the picture looks, 1-10 per part (from [ratings_scene.json](ratings_scene.json): rated from the gallery screenshots, software renderer, same camera). The automatic score checks what can be measured; this is the rest.

| Run | Model | Quant | Backend | Effort | Score | By eye | Water | Island | Light | Boat | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 04.12 22:28 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | xhigh | 100% | **7.5** | 8 | 7 | 7.5 | 7 | turquoise water with wave ridges, foam and sun glints; green island with a sand beach and palms; a clear sailboat |
| 13.12 16:26 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **7.5** | 7.5 | 7.5 | 7.5 | 6.5 | blue swell with sun glitter and light clouds, a green island with rocks, palms and long shadows, a sailboat at the beach |
| 26.10 12:59 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XS | Strata | high | 100% | **7.5** | 7 | 7 | 7 | 7 | turquoise water with a sun glint and a foam ring, green island with a beach, visible sun, a clear sailboat |
| 26.10 19:29 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | high | 100% | **7.5** | 8 | 7 | 7 | 6 | high: clean turquoise water with foam rings, sand beach, green hill, palms; sailboat with a rectangular sail |
| 26.10 21:35 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | max, 60 min | 100% | **7.5** | 7 | 7 | 7 | 7 | max: teal water with soft ripples and a sun glint; sand-and-green island with palms; a clear sailboat |
| 04.11 20:35 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high, 60 min | 100% | **7.5** | 8 | 7 | 7 | 6 | teal water with wave ridges and sun glints, green island with palms and a rock peak, a clear sailboat |
| 03.11 11:07 | DeepSeek-V4.1-Flash | GSQ-RCO Coder IQ2_XXS | Strata | high, 60 min | 96% | **7.5** | 8 | 7 | 7 | 7 | bright turquoise water with foam and sun glints, a sand island with a green hill and palms, a clear sailboat; the water is close to overexposed |
| 04.12 23:04 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | medium | 100% | **7** | 7 | 7 | 6.5 | 6 | turquoise-blue water with wave ridges and foam, a green island with a sand beach and palms, a boat with a dark sail |
| 27.11 22:47 | Inkling-2-Mini | Maya-L | Maya | default (high) | 100% | **7** | 7 | 7 | 7 | 7 | dark blue rippled water with foam rings, a pastel green island with a sand edge, palms and rocks, a white boat with a cabin, clouds and distant hills |
| 04.12 23:07 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | xhigh | 100% | **7** | 7 | 6.5 | 7.5 | 6.5 | blue water with sun glints and wave ridges, a green island with a sand beach and palms, a white sailboat |
| 09.12 23:08 | ERNIE-5.5-Flash | MXFP4 | basalt | high | 100% | **7** | 7 | 7 | 7 | 6.5 | dark-blue water with foam, a green island with palms and a sailboat; no visible grid pattern |
| 26.10 12:08 | DeepSeek-V4.1-Flash | Maya-S | Maya | high | 100% | **7** | 6 | 8 | 6 | 6 | the most complete island (sand, grass, rocky peak, palms, shore foam); water ripples repeat in a visible grid |
| 27.11 20:37 | Ling-3.2-air | Maya-L | Maya | default (high) | 96% | **7** | 8 | 7 | 7.5 | 3 | deep blue choppy water with whitecaps, green island with a sand beach, palms and shadows, sky with clouds; the boat is only a small green box |
| 13.12 18:57 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 96% | **7** | 7 | 6.5 | 8 | 6.5 | warm sunset sky with a sun and its path on turquoise swell, a sailboat; the island is a dark, simple cone |
| 22.11 23:03 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high, 60 min | 96% | **7** | 7.5 | 6 | 7 | 6.5 | blue water with waves, a teal shallow ring and a sun glint; dark green island with palms and rocks, a clear sailboat, hazy sky with the sun |
| 26.10 23:16 | DeepSeek-V4.1-Flash | Maya-S | Maya | max, 60 min | 96% | **7** | 7 | 7 | 7 | 6 | max: sand beach and green island with palms and rocks; sun glints on the water; the boat is small |
| 14.12 07:44 | ERNIE-5.5-Flash | STQ | basalt | medium | 100% | **6.5** | 7 | 7 | 6.5 | 5 | teal water with foam and glitter, an island with a grey peak, grass and palms with shadows; the small boat seems to stand on the sand |
| 12.12 20:14 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **6.5** | 6.5 | 6 | 7 | 5 | teal sea with a sun and its glitter, foam rings around the island; plain cone hill, the boat is small and a checker pattern shows in the foreground |
| 13.12 17:42 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **6.5** | 6 | 6.5 | 6.5 | 6.5 | dark-blue waves with shore foam, an island with a rocky top and palms, a sailboat; moire and checker patterns in the foreground water |
| 08.12 22:41 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | low | 100% | **6.5** | 7 | 5 | 5 | 6 | blue waves with foam, a very dark island with palms, a small sailboat; the island is low-lit and the sky white |
| 02.11 04:47 | DeepSeek-V4.1-Flash | Maya-XS | Maya | high | 100% | **6.5** | 6 | 7 | 6 | 5 | a dark green island with palms and a rock peak, grey-blue water with soft glints; the island's shadow side is dark and the boat is small |
| 26.10 16:43 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | low | 100% | **6.5** | 7 | 6 | 7 | 6 | low: sun glint and foam rings around the island; palm crowns look bushy and odd; sailboat small but clear |
| 26.10 22:20 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | high, 60 min | 100% | **6.5** | 5 | 7 | 7 | 7 | high: the water shows a checkered grid pattern (a repeating ripple texture); island with palms and rocks; sailboat clear |
| 08.12 23:08 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | high, 60 min | 96% | **6.5** | 7 | 6 | 6.5 | 6 | blue waves, a dark green island with palms and a sun above; the island is brighter than at low, the boat small |
| 04.12 02:37 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high, 60 min | 96% | **6.5** | 7 | 6 | 7 | 5.5 | teal and blue water with sky reflections and ripples around the island, a dark island with tall palms, a small boat, hazy sun |
| 05.11 09:51 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | high, 60 min | 96% | **6.5** | 7 | 6 | 6.5 | 6 | blue water with wave ridges, dotted foam rings around the island, green island with palms, a small sailboat |
| 29.10 23:10 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | high, 60 min | 96% | **6.5** | 7 | 6 | 6 | 6 | turquoise water with sun glints and foam, a green island with palms and a rock peak (dark side), a small boat; the island is dark-sided and the boat small |
| 27.10 00:01 | DeepSeek-V4.1-Flash | Maya-S | Maya | high, 60 min | 96% | **6.5** | 8 | 5 | 6 | 7 | high: turquoise water with strong glints, but the island's peak is almost black (lighting); sailboat clear |
| 09.12 22:50 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **6** | 5.5 | 7 | 7 | 6 | island with palms and a dark peak, a sailboat; the water has a repeating grid pattern in the waves |
| 13.12 22:17 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | high | 96% | **6** | 6 | 5.5 | 6 | 6.5 | dark waves with strong sun glitter and a clear sailboat; the sky is blown out, the island is a dark dome and the water shows a grid |
| 04.12 02:12 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | low | 96% | **6** | 6.5 | 5 | 6 | 5 | dark navy water with soft waves and a warm sun glint; backlit dark island with palms and a pale sailboat, washed-out sky |
| 26.10 14:34 | GLM-5.3-Flash | EXL3 4.10 bpw | Maya | high, 180 min | 96% | **6** | 8 | 4 | 6 | 5 | turquoise water with a sun-glitter path and foam, a good sky; the island and palms are very dark |
| 27.11 22:01 | Ling-3.2-air | Maya-L | Maya | default (high) | 96% | **5** | 6 | 4 | 6 | 4 | wavy water with a teal lagoon ring, but banding stripes on the waves; the island is a dark tent-shaped sheet with a few palms, a small boat |
| 26.10 13:58 | GLM-5.3-Flash | GSQ-RCO 3.5-bit | Maya | high | 96% | **5** | 8 | 3 | 4 | 5 | the best-looking deep-blue waves, but the island is a black silhouette (backlit, no fill light) |
| 03.11 01:21 | DeepSeek-V4.1-Flash | UD-Q2_K_XL | Maya | high, 60 min | 96% | **5** | 6 | 5 | 4 | 5 | the island is almost white (blown out), palms pale; dark navy water with waves; the boat is under the island and hard to see |
| 26.10 12:55 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | medium | 100% | **4** | 4 | 3 | 5 | 3 | a flat sand cone with tiny palms; dark blocky water; the boat is a thin sail on an almost invisible hull |
| 04.12 22:23 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | medium | 91% | **4** | 3 | 6 | 4 | 5 | the sea reads as sand: a beige, dune-like surface around a dark, low-lit island with palms and a small sailboat; the sky is grey and flat |
| 03.11 17:51 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | high, 60 min | 83% | **4** | 3 | 5 | 3 | 4 | sand-coloured wavy plane instead of water, black sky with no horizon, dim lighting; green island with palms and a small boat (visible in the other shots); reads as a desert island at night |
| 07.12 20:19 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 96% | **3** | 1 | 6 | 6 | 5 | no sea: the island stands on a flat sand-coloured plane under a grey sky; the palms, rocks and a small sailboat are clear, with soft shadows |
| 12.12 21:18 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | high | 91% | **3** | 0 | 6 | 5 | 4 | no sea: the island is a bent sheet of sand hanging in a flat blue sky; palms with long shadows and the boat are clear |
| 26.10 11:37 | DeepSeek-V4.1-Flash | Maya-S | Maya | high | 87% | **3** | 0 | 7 | 6 | 6 | no ocean on screen: the water shader does not compile; the island itself is good (sand ring, rocks, palms) |
| 28.11 17:12 | Inkling-2-Mini | SQ-20 | Strata | high (Strata config) | 20% | **1** | 1 | 1 | 1 | 1 | the page does not load: white frames |
| 30.11 10:46 | Inkling-2-Small | IQ2_XXS-mix | Maya | default (high), 60 min | 0% | **1** | 1 | 1 | 1 | 1 | does not compile or load: white frames |
| 13.12 23:11 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high | 83% | **0** | 0 | 0 | 0 | 0 | a white, overexposed frame: nothing of the scene is visible |
| 27.11 21:09 | Ling-3.2-air | Maya-L | Maya | default (high) | 0% | **0** | 0 | 0 | 0 | 0 | does not compile or load: no picture |
| 28.11 21:28 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh, 60 min | 0% | **0** | 0 | 0 | 0 | 0 | no picture: the task hit the 60-minute limit |

- **Avg tok/s (from time)** = all generated tokens ÷ total generation time of all tasks (including prompt processing and waiting for the first token). This is the real working speed.
- **tok/s (decode)** = average over tasks, measured from the first token to the end (pure writing speed).
- `~` = token count partly estimated: the server did not report it for some tasks, or under-reported it (ExLlamaV3 / TabbyAPI on long answers), so it was estimated from the text length (see `fix_token_counts.py`).
- (limit) = ran out of tokens, (time) = hit the 60-minute limit, (none) = stopped while still thinking, no answer.
