# Results table: engineering suite (--suite engineering)

2 Three.js tasks that test physics and mechanics (120 min each): a Unitas 6497-1 watch movement that works as a mechanism (balance at 2.5 Hz, pallet fork in step with it, half a tooth per beat, meshing toothed wheels with the right ratios, an exploded view), and a realistic rocket launch from Cape Canaveral (thrust-to-weight, burn, gravity turn, plume and steam at the pad, the Karman line with a dark sky and stars). How real it looks is rated by eye from each run's pictures and scene.html.

Hardware: RTX 5090 32 GB + 128 GB RAM, and RTX 4080 16 GB + 32 GB DDR5; since 12 Dec also RTX 5090 + RTX 4080 in one PC (the GPU column says which). All runs: temperature 1.0, sampling preset recommended by the model maker, 120-minute and 196,608-token limit per task. Settings that were run more than once are averaged under "Mean per setting"; every single run is listed under "Every run".

## Mean per setting

**Score @10 min/32k** = the score if every task had to finish within 10 minutes and 32,768 tokens (the `--limits practical` profile; later tasks count as 0). **Broken** = share of tasks where generation itself failed: ran out of tokens or time, stopped mid-thought, looped, or gave no final answer.

| # | Model | Quant | Backend | GPU | Reasoning effort | Runs | Mean score | Min–max | Score @10 min/32k | Broken | Mean time (min) | Mean tokens | Avg tok/s (from time) | VRAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | **100.0%** | – | 0.0% | 0% | 18.7 | 55.7k | 50.7 | 46.8 |
| 2 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Claude Code harness | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | **100.0%** | – | 0.0% | 0% | 112.7 | n/a | n/a | n/a |
| 3 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL Q6 ngram (fixed by hand) | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | **100.0%** | – | n/a | 0% | n/a | n/a | n/a | n/a |
| 4 | DeepSeek-V4.1-Flash 1214 | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 2 | **97.8%** | 96–100 | 0.0% | 0% | 20.9 | 53.1k | 43.5 | 46.2 |
| 5 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | 1 | **97.4%** | – | 0.0% | 0% | 88.6 | 123.4k | 23.5 | 31.1 |
| 6 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | 4 | **97.4%** | 92–100 | 0.0% | 0% | 39.1 | 118.4k | 51.4 | 46.4 |
| 7 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | 2 | **97.3%** | 95–100 | 0.0% | 0% | 117.8 | 159.3k | 22.6 | 31.1 |
| 8 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | max | 1 | **96.9%** | – | 0.0% | 0% | 121.4 | 164.9k | 22.8 | 30.9 |
| 9 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | 2 | **96.2%** | 92–100 | 0.0% | 0% | 54.4 | 126.4k | 39.2 | 30.9 |
| 10 | DeepSeek-V4.1-Flash | UD-Q2_K_XL | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **95.1%** | – | 0.0% | 50% | 107.8 | 154.1k | 24.0 | 30.9 |
| 11 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | max | 1 | **95.1%** | – | 0.0% | 0% | 129.9 | 168.0k | 21.7 | 30.8 |
| 12 | Inkling-2-Mini | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 1 | **94.7%** | – | 0.0% | 0% | 12.1 | 162.3k | 239.4 | 25.7 |
| 13 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **94.7%** | – | 0.0% | 0% | 96.5 | 167.2k | 29.2 | 31.1 |
| 14 | Inkling-2-Small | IQ2_XXS-mix | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 1 | **92.1%** | – | 0.0% | 0% | 142.6 | 139.7k | 16.4 | 31.1 |
| 15 | DeepSeek-V4.1-Flash 1214 | UD-IQ3_XXS | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 2 | **91.0%** | 86–96 | 0.0% | 0% | 21.6 | 51.3k | 40.4 | 46.8 |
| 16 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high | 2 | **90.8%** | 84–97 | 0.0% | 0% | 155.2 | 165.7k | 17.9 | 31.0 |
| 17 | Inkling-2-Mini | SQ-20 | Strata | RTX 5090 32 GB + 192 GB RAM | high (Strata config) | 1 | **90.6%** | – | 0.0% | 0% | 20.8 | 293.5k | 243.4 | 26.1 |
| 18 | DeepSeek-V4.1-Flash | Maya-XS | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **89.5%** | – | 0.0% | 0% | 73.6 | 198.0k | 45.1 | 31.0 |
| 19 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | 1 | **89.5%** | – | 0.0% | 0% | 92.1 | 128.6k | 23.5 | 31.3 |
| 20 | DeepSeek-V4.1-Flash | GSQ-RCO Coder IQ2_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **84.2%** | – | 0.0% | 0% | 65.8 | 152.3k | 39.1 | 31.2 |
| 21 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XS | Strata | RTX 5090 32 GB + 192 GB RAM | high | 1 | **84.2%** | – | 0.0% | 0% | 73.4 | 119.3k | 27.4 | 31.3 |
| 22 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | 2 | **82.8%** | 80–85 | 19.8% | 0% | 6.8 | 109.7k | 320.8 | 29.5 |
| 23 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | 2 | **82.3%** | 78–87 | 0.0% | 0% | 12.9 | 226.1k | 326.2 | 29.6 |
| 24 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 2 | **80.8%** | 67–95 | 0.0% | 0% | 135.1 | 163.7k | 20.3 | 31.2 |
| 25 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | medium | 1 | **80.7%** | – | 80.7% | 0% | 4.2 | 30.1k | 139.3 | 31.1 |
| 26 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 3 | **80.5%** | 56–95 | 0.0% | 0% | 111.8 | 157.6k | 23.7 | 31.4 |
| 27 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 1 | **80.4%** | – | 0.0% | 0% | 35.1 | 101.1k | 49.1 | 46.2 |
| 28 | ERNIE-5.5-Flash | STQ | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | 1 | **77.8%** | – | 40.9% | 0% | 12.7 | 61.5k | 92.3 | 46.1 |
| 29 | DeepSeek-V4.1-Flash 1214 | Maya-XS | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | **77.3%** | – | n/a | 0% | n/a | n/a | n/a | n/a |
| 30 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 2 | **74.1%** | 59–90 | 0.0% | 0% | 33.0 | 94.4k | 48.6 | 46.4 |
| 31 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | high | 2 | **73.8%** | 48–100 | 0.0% | 25% | 60.3 | ~145.3k | 40.5 | 31.1 |
| 32 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | 2 | **71.0%** | 50–92 | 0.0% | 0% | 31.4 | 175.6k | 96.4 | 31.1 |
| 33 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 3 | **64.7%** | 34–85 | 0.0% | 0% | 24.7 | 122.4k | 86.8 | 31.2 |
| 34 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | low | 1 | **61.9%** | – | 61.9% | 0% | 5.0 | 38.2k | 141.5 | 31.1 |
| 35 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 1 | **50.0%** | – | 0.0% | 50% | 59.8 | ~152.1k | 42.7 | 46.8 |
| 36 | GLM-5.3-Flash | EXL3 4.10 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **48.9%** | – | 0.0% | 0% | 105.7 | 110.9k | 17.6 | 30.8 |
| 37 | GLM-5.3-Flash | GSQ-RCO 3.5-bit | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | **20.0%** | – | 0.0% | 50% | 64.5 | ~83.1k | 21.6 | 31.1 |
| 38 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XXS | Strata | RTX 5090 32 GB + 192 GB RAM | high | 1 | **10.0%** | – | 0.0% | 50% | 32.8 | 54.9k | 28.3 | 31.4 |
| 39 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL Q6 ngram | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | **0.0%** | – | 0.0% | 0% | 16.5 | 52.5k | 54.3 | 46.8 |

## Stability (settings run 2+ times)

**Solved every run** = tasks with 100% in all runs. **Identical answers** = tasks where every run produced exactly the same code or answer; expect 0 at temperature 1.0, and close to all at temperature 0 on a deterministic backend. **Problem tasks** = tasks scored below 90% in at least half of the runs (and at least twice): failed/runs, then how (wrong = wrong answer; time, limit, none = out of time or tokens, or stopped mid-thought).

| Model | Quant | Backend | GPU | Effort | Temp. | Runs | Mean | Std dev | Worst | Solved every run | Broken | Identical answers | Problem tasks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DeepSeek-V4.1-Flash 1214 | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | 2 | **97.8%** | 3.2 | 95.5% | 0/1 | 0% | 0/1 | – |
| ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | 1 | 4 | **97.4%** | 3.7 | 92.1% | 1/2 | 0% | 0/2 | – |
| DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | 2 | **97.3%** | 3.8 | 94.6% | 0/2 | 0% | 0/2 | – |
| ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | 1 | 2 | **96.2%** | 5.3 | 92.5% | 0/2 | 0% | 0/2 | – |
| DeepSeek-V4.1-Flash 1214 | UD-IQ3_XXS | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | 1 | 2 | **91.0%** | 6.4 | 86.4% | 0/1 | 0% | 0/1 | – |
| DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | 2 | **90.8%** | 9.3 | 84.2% | 1/2 | 0% | 0/2 | – |
| Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | 1 | 2 | **82.8%** | 3.5 | 80.4% | 0/2 | 0% | 0/2 | e2_rocket_launch 2/2 (wrong 2); e1_watch_unitas 2/2 (wrong 2) |
| Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | 1 | 2 | **82.3%** | 6.4 | 77.8% | 0/2 | 0% | 0/2 | e2_rocket_launch 2/2 (wrong 2) |
| DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | 2 | **80.8%** | 19.7 | 66.9% | 0/2 | 0% | 0/2 | e2_rocket_launch 2/2 (wrong 2) |
| DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | 1 | 3 | **80.5%** | 21.2 | 56.1% | 0/2 | 0% | 0/2 | e1_watch_unitas 2/3 (wrong 2); e2_rocket_launch 2/3 (wrong 2) |
| DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | 1 | 2 | **74.1%** | 21.8 | 58.7% | 0/2 | 0% | 0/2 | – |
| ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | high | 1 | 2 | **73.8%** | 37.0 | 47.7% | 0/2 | 25% | 0/2 | – |
| Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | 1 | 2 | **71.0%** | 29.8 | 50.0% | 1/2 | 0% | 0/2 | e2_rocket_launch 2/2 (wrong 2) |
| Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | 1 | 3 | **64.7%** | 26.9 | 34.2% | 0/2 | 0% | 0/2 | e2_rocket_launch 3/3 (wrong 3); e1_watch_unitas 2/3 (wrong 2) |

## Every run

| # | Run | Model | Quant | Backend | GPU | Reasoning effort | Score | Python | Three.js | Time (min) | Total tokens | of which thinking | Answer | Avg tok/s (from time) | tok/s (decode) | VRAM GB | RAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 15.12 13:13 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **100.0%** | n/a | 100.0 | 18.7 | 55.7k | 32.9k | 22.8k | **50.6** | 51 | 46.8 | 147.1 |
| 2 | 15.12 17:34 | DeepSeek-V4.1-Flash 1214 | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **100.0%** | n/a | 100.0 | 19.4 | 51.1k | 32.9k | 18.2k | **44.8** | 45 | 46.0 | 22.1 |
| 3 | 13.12 18:24 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 33.5 | 124.1k | 99.0k | 25.2k | **63.2** | 63 | 46.3 | 140.7 |
| 4 | 13.12 17:00 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 42.3 | 118.0k | 92.8k | 25.2k | **47.4** | 48 | 46.4 | 140.4 |
| 5 | 07.12 18:37 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | **100.0%** | n/a | 100.0 | 58.8 | 130.4k | 106.1k | 24.3k | **37.4** | 39 | 30.9 | 173.7 |
| 6 | 09.12 21:33 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 77.4 | 184.8k | 159.9k | 25.0k | **40.2** | 40 | 30.2 | 165.1 |
| 7 | 16.12 01:09 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Claude Code harness | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **100.0%** | n/a | 100.0 | 112.7 | n/a | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 8 | 28.10 19:55 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | **100.0%** | n/a | 100.0 | 123.8 | 164.7k | 131.1k | 33.7k | **22.3** | 22 | 31.1 | 165.9 |
| 9 | 15.12 17:26 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL Q6 ngram (fixed by hand) | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **100.0%** | n/a | 100.0 | n/a | n/a | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 10 | 13.12 15:45 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **97.4%** | n/a | 97.4 | 40.5 | 122.1k | 97.1k | 25.0k | **51.2** | 51 | 45.8 | 138.5 |
| 11 | 08.12 19:35 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | **97.4%** | n/a | 97.4 | 88.6 | 123.4k | 98.9k | 24.5k | **23.5** | 24 | 31.1 | 155.9 |
| 12 | 03.11 15:24 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high | **97.4%** | n/a | 97.4 | 147.0 | 160.1k | 130.9k | 29.2k | **18.2** | 18 | 31.0 | 191.1 |
| 13 | 28.10 03:57 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | max | **96.9%** | n/a | 96.9 | 121.4 | 164.9k | 131.2k | 33.7k | **22.8** | 23 | 30.9 | 160.7 |
| 14 | 15.12 18:01 | DeepSeek-V4.1-Flash 1214 | UD-IQ3_XXS | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **95.5%** | n/a | 95.5 | 21.7 | 51.8k | 32.8k | 18.9k | **41.3** | 42 | 46.8 | 146.6 |
| 15 | 15.12 15:53 | DeepSeek-V4.1-Flash 1214 | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **95.5%** | n/a | 95.5 | 22.3 | 55.0k | 32.9k | 22.1k | **42.2** | 43 | 46.2 | 34.9 |
| 16 | 02.11 23:34 | DeepSeek-V4.1-Flash | UD-Q2_K_XL | Maya | RTX 5090 32 GB + 192 GB RAM | high | **95.1%** | n/a | 95.1 | 107.8 | 154.1k | 120.2k | 33.9k | **24.0** | 24 | 30.9 | 177.9 |
| 17 | 29.10 01:14 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | max | **95.1%** | n/a | 95.1 | 129.9 | 168.0k | 131.1k | 36.9k | **21.7** | 22 | 30.8 | 191.0 |
| 18 | 27.11 22:35 | Inkling-2-Mini | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **94.7%** | n/a | 94.7 | 12.1 | 162.3k | 125.0k | 37.3k | **239.2** | 240 | 25.7 | 41.5 |
| 19 | 08.12 21:04 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **94.7%** | n/a | 94.7 | 96.5 | 167.2k | 141.3k | 25.9k | **29.2** | 29 | 31.1 | 156.6 |
| 20 | 04.12 00:20 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **94.7%** | n/a | 94.7 | 111.9 | 167.9k | 142.4k | 25.5k | **25.2** | 25 | 30.9 | 180.1 |
| 21 | 05.11 07:21 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **94.7%** | n/a | 94.7 | 149.9 | 179.6k | 148.2k | 31.4k | **20.1** | 20 | 31.0 | 190.1 |
| 22 | 28.10 02:05 | DeepSeek-V4.1-Flash | Maya-S | Maya | RTX 5090 32 GB + 192 GB RAM | high | **94.6%** | n/a | 94.6 | 111.9 | 153.9k | 124.3k | 29.6k | **23.0** | 23 | 30.9 | 160.0 |
| 23 | 09.12 20:43 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | medium | **92.5%** | n/a | 92.5 | 50.0 | 122.4k | 96.7k | 25.7k | **41.3** | 42 | 30.2 | 163.6 |
| 24 | 28.11 20:49 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | **92.1%** | n/a | 92.1 | 38.4 | 172.5k | 139.5k | 33.0k | **77.4** | 83 | 31.1 | 154.7 |
| 25 | 12.12 19:34 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **92.1%** | n/a | 92.1 | 40.1 | 109.4k | 86.4k | 22.9k | **46.2** | 46 | 29.5 | 141.6 |
| 26 | 30.11 08:24 | Inkling-2-Small | IQ2_XXS-mix | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **92.1%** | n/a | 92.1 | 142.6 | 139.7k | 104.3k | 35.4k | **16.4** | 16 | 31.1 | 163.2 |
| 27 | 28.11 16:51 | Inkling-2-Mini | SQ-20 | Strata | RTX 5090 32 GB + 192 GB RAM | high (Strata config) | **90.6%** | n/a | 90.6 | 20.8 | 293.5k | 208.9k | 84.6k | **243.0** | 245 | 26.1 | 39.6 |
| 28 | 04.11 18:31 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **90.6%** | n/a | 90.6 | 123.2 | 163.9k | 132.9k | 31.0k | **22.3** | 22 | 31.4 | 181.8 |
| 29 | 13.12 21:51 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **89.5%** | n/a | 89.5 | 25.5 | 92.4k | 65.7k | 26.7k | **62.2** | 63 | 46.4 | 132.0 |
| 30 | 02.11 00:04 | DeepSeek-V4.1-Flash | Maya-XS | Maya | RTX 5090 32 GB + 192 GB RAM | high | **89.5%** | n/a | 89.5 | 73.6 | 198.0k | 65.7k | 132.3k | **45.2** | 45 | 31.0 | 114.2 |
| 31 | 03.12 22:48 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | low | **89.5%** | n/a | 89.5 | 92.1 | 128.6k | 99.8k | 28.8k | **23.5** | 24 | 31.3 | 183.0 |
| 32 | 04.12 22:50 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | **86.8%** | n/a | 86.8 | 13.4 | 242.6k | 210.7k | 31.9k | **340.7** | 336 | 29.3 | 77.4 |
| 33 | 15.12 16:35 | DeepSeek-V4.1-Flash 1214 | UD-IQ3_XXS | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **86.4%** | n/a | 86.4 | 21.6 | 50.8k | 32.8k | 17.9k | **39.6** | 40 | 46.8 | 145.0 |
| 34 | 04.12 22:44 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | **85.3%** | n/a | 85.3 | 6.0 | 102.0k | 70.8k | 31.3k | **328.8** | 334 | 29.2 | 79.8 |
| 35 | 27.11 21:42 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **84.9%** | n/a | 84.9 | 18.9 | 105.5k | 67.2k | 38.3k | **103.0** | 104 | 31.2 | 77.6 |
| 36 | 03.11 10:01 | DeepSeek-V4.1-Flash | GSQ-RCO Coder IQ2_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high | **84.2%** | n/a | 84.2 | 65.8 | 152.3k | 131.2k | 21.2k | **39.1** | 39 | 31.2 | 68.6 |
| 37 | 28.10 18:32 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XS | Strata | RTX 5090 32 GB + 192 GB RAM | high | **84.2%** | n/a | 84.2 | 73.4 | 119.3k | 65.7k | 53.7k | **27.4** | 28 | 31.3 | 165.6 |
| 38 | 30.10 02:01 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | RTX 5090 32 GB + 192 GB RAM | high | **84.2%** | n/a | 84.2 | 163.5 | 171.3k | 119.5k | 51.8k | **17.6** | 18 | 31.0 | 190.9 |
| 39 | 27.10 21:31 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | medium | **80.7%** | n/a | 80.7 | 4.2 | 30.1k | 6.9k | 23.2k | **139.8** | 144 | 31.1 | 137.8 |
| 40 | 04.12 22:03 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | medium | **80.4%** | n/a | 80.4 | 7.6 | 117.4k | 84.8k | 32.6k | **315.8** | 315 | 29.5 | 88.0 |
| 41 | 13.12 22:36 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **80.4%** | n/a | 80.4 | 35.1 | 101.1k | 65.6k | 35.4k | **49.1** | 50 | 46.2 | 19.6 |
| 42 | 04.12 22:11 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | **77.8%** | n/a | 77.8 | 12.3 | 209.5k | 171.1k | 38.4k | **312.9** | 316 | 29.6 | 88.2 |
| 43 | 14.12 07:31 | ERNIE-5.5-Flash | STQ | basalt | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | medium | **77.8%** | n/a | 77.8 | 12.7 | 61.5k | 39.3k | 22.2k | **92.3** | 103 | 46.1 | 86.2 |
| 44 | 15.12 19:43 | DeepSeek-V4.1-Flash 1214 | Maya-XS | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **77.3%** | n/a | 77.3 | n/a | n/a | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 45 | 27.11 19:58 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **75.1%** | n/a | 75.1 | 39.5 | 164.2k | 67.4k | 96.7k | **71.3** | 74 | 31.0 | 77.2 |
| 46 | 28.10 23:13 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **66.9%** | n/a | 66.9 | 120.3 | 147.9k | 118.7k | 29.3k | **20.7** | 21 | 31.2 | 191.0 |
| 47 | 27.10 21:26 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | low | **61.9%** | n/a | 61.9 | 5.0 | 38.2k | 13.8k | 24.4k | **141.4** | 148 | 31.1 | 135.9 |
| 48 | 12.12 20:38 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **58.7%** | n/a | 58.7 | 40.5 | 96.4k | 65.6k | 30.8k | **40.3** | 41 | 46.1 | 22.0 |
| 49 | 22.11 21:22 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **56.1%** | n/a | 56.1 | 100.2 | 141.2k | 115.1k | 26.0k | **23.6** | 24 | 31.3 | 184.0 |
| 50 | 27.10 21:36 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | RTX 5090 32 GB + 192 GB RAM | xhigh | **50.0%** | n/a | 50.0 | 24.3 | 178.7k | 145.6k | 33.1k | **126.0** | 127 | 30.8 | 139.0 |
| 51 | 15.12 10:14 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | high | **50.0%** | n/a | 50.0 | 59.8 | ~152.1k | ~131.6k | ~20.5k | **42.6** | 38 | 46.8 | 159.9 |
| 52 | 30.10 23:19 | GLM-5.3-Flash | EXL3 4.10 bpw | Maya | RTX 5090 32 GB + 192 GB RAM | high | **48.9%** | n/a | 48.9 | 105.7 | 110.9k | 65.7k | 45.2k | **17.6** | 18 | 30.8 | 158.9 |
| 53 | 07.12 19:36 | ERNIE-5.5-Flash | MXFP4 | basalt | RTX 5090 32 GB + 192 GB RAM | high | **47.7%** | n/a | 47.7 | 43.2 | ~105.7k | ~93.2k | ~12.5k | **41.2** | 39 | 31.1 | 166.7 |
| 54 | 27.11 20:54 | Ling-3.2-air | Maya-L | Maya | RTX 5090 32 GB + 192 GB RAM | default (high) | **34.2%** | n/a | 34.2 | 15.7 | 97.6k | 67.0k | 30.6k | **108.3** | 109 | 31.1 | 72.6 |
| 55 | 30.10 21:59 | GLM-5.3-Flash | GSQ-RCO 3.5-bit | Maya | RTX 5090 32 GB + 192 GB RAM | high | **20.0%** | n/a | 20.0 | 64.5 | ~83.1k | ~65.6k | ~17.5k | **21.6** | 22 | 31.1 | 133.9 |
| 56 | 28.10 22:09 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XXS | Strata | RTX 5090 32 GB + 192 GB RAM | high | **10.0%** | n/a | 10.0 | 32.8 | 54.9k | 40.2k | 14.8k | **28.3** | 28 | 31.4 | 128.4 |
| 57 | 15.12 17:06 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL Q6 ngram | Maya | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 32k | **0.0%** | n/a | 0.0 | 16.5 | 52.5k | 32.8k | 19.6k | **54.2** | 55 | 46.8 | 146.1 |

## Score per task (%)

| Run | Model / effort | e1_watch_unitas | e2_rocket_launch |
|---|---|---|---|
| 15.12 13:13 | DeepSeek-V4.1-Flash 1214 UD-Q2_K_XL (Maya) / thinking limit 32k | 100 |  |
| 15.12 17:34 | DeepSeek-V4.1-Flash 1214 EXL3 2.9 bpw (Maya) / thinking limit 32k | 100 |  |
| 13.12 18:24 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 | 100 |
| 13.12 17:00 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 | 100 |
| 07.12 18:37 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 | 100 |
| 09.12 21:33 | ERNIE-5.5-Flash MXFP4 (basalt) / high | 100 | 100 |
| 16.12 01:09 | DeepSeek-V4.1-Flash 1214 UD-Q2_K_XL (Claude Code harness) / thinking limit 32k | 100 |  |
| 28.10 19:55 | DeepSeek-V4.1-Flash Maya-S (Maya) / high | 100 | 100 |
| 15.12 17:26 | DeepSeek-V4.1-Flash 1214 UD-Q2_K_XL Q6 ngram (fixed by hand) (Maya) / thinking limit 32k | 100 |  |
| 13.12 15:45 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 | 95 |
| 08.12 19:35 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / low | 100 | 95 |
| 03.11 15:24 | DeepSeek-V4.1-Flash UD-IQ3_XXS (Maya) / high | 100 | 95 |
| 28.10 03:57 | DeepSeek-V4.1-Flash Maya-S (Maya) / max | 100 | 94 |
| 15.12 18:01 | DeepSeek-V4.1-Flash 1214 UD-IQ3_XXS (Maya) / thinking limit 32k | 95 |  |
| 15.12 15:53 | DeepSeek-V4.1-Flash 1214 EXL3 2.9 bpw (Maya) / thinking limit 32k | 95 |  |
| 02.11 23:34 | DeepSeek-V4.1-Flash UD-Q2_K_XL (Maya) / high | 95 | 95 |
| 29.10 01:14 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / max | 95 | 95 |
| 27.11 22:35 | Inkling-2-Mini Maya-L (Maya) / default (high) | 100 | 89 |
| 08.12 21:04 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / high | 100 | 89 |
| 04.12 00:20 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high | 100 | 89 |
| 05.11 07:21 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / high | 100 | 89 |
| 28.10 02:05 | DeepSeek-V4.1-Flash Maya-S (Maya) / high | 95 | 94 |
| 09.12 20:43 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 95 | 89 |
| 28.11 20:49 | Qwen3.8-Flash-Next NVFP4 GPTQ (Strata) / xhigh | 100 | 84 |
| 12.12 19:34 | ERNIE-5.5-Flash MXFP4 (basalt) / medium | 100 | 84 |
| 30.11 08:24 | Inkling-2-Small IQ2_XXS-mix (Maya) / default (high) | 100 | 84 |
| 28.11 16:51 | Inkling-2-Mini SQ-20 (Strata) / high (Strata config) | 86 | 95 |
| 04.11 18:31 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high | 86 | 95 |
| 13.12 21:51 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / high | 100 | 79 |
| 02.11 00:04 | DeepSeek-V4.1-Flash Maya-XS (Maya) / high | 100 | 79 |
| 03.12 22:48 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / low | 100 | 79 |
| 04.12 22:50 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / xhigh | 100 | 74 |
| 15.12 16:35 | DeepSeek-V4.1-Flash 1214 UD-IQ3_XXS (Maya) / thinking limit 32k | 86 |  |
| 04.12 22:44 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / medium | 86 | 84 |
| 27.11 21:42 | Ling-3.2-air Maya-L (Maya) / default (high) | 91 | 79 |
| 03.11 10:01 | DeepSeek-V4.1-Flash GSQ-RCO Coder IQ2_XXS (Maya) / high | 100 | 68 |
| 28.10 18:32 | DeepSeek-V4.1-Flash GSQ-RCO IQ2_XS (Strata) / high | 100 | 68 |
| 30.10 02:01 | DeepSeek-V4.1-Flash UD-IQ3_XXS (Maya) / high | 100 | 68 |
| 27.10 21:31 | Qwen3.8-Flash-Next NVFP4 GPTQ (Strata) / medium | 86 | 75 |
| 04.12 22:03 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / medium | 82 | 79 |
| 13.12 22:36 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high | 82 | 79 |
| 04.12 22:11 | Qwen4-35B-A3B UD-Q4_K_XL (Strata) / xhigh | 82 | 74 |
| 14.12 07:31 | ERNIE-5.5-Flash STQ (basalt) / medium | 82 | 74 |
| 15.12 19:43 | DeepSeek-V4.1-Flash 1214 Maya-XS (Maya) / thinking limit 32k | 77 |  |
| 27.11 19:58 | Ling-3.2-air Maya-L (Maya) / default (high) | 82 | 68 |
| 28.10 23:13 | DeepSeek-V4.1-Flash EXL3 2.9 bpw (Maya) / high | 86 | 47 |
| 27.10 21:26 | Qwen3.8-Flash-Next NVFP4 GPTQ (Strata) / low | 86 | 38 |
| 12.12 20:38 | DeepSeek-V4.1-Flash EXL3 2.25 bpw (Maya) / high | 23 | 95 |
| 22.11 21:22 | DeepSeek-V4.1-Flash EXL3 2.68 bpw (Maya) / high | 23 | 89 |
| 27.10 21:36 | Qwen3.8-Flash-Next NVFP4 GPTQ (Strata) / xhigh | 100 | 0 |
| 15.12 10:14 | DeepSeek-V4.1-Flash 1214 UD-Q2_K_XL (Maya) / high | 100 | 0 (none) |
| 30.10 23:19 | GLM-5.3-Flash EXL3 4.10 bpw (Maya) / high | 14 | 84 |
| 07.12 19:36 | ERNIE-5.5-Flash MXFP4 (basalt) / high | 95 | 0 (none) |
| 27.11 20:54 | Ling-3.2-air Maya-L (Maya) / default (high) | 0 | 68 |
| 30.10 21:59 | GLM-5.3-Flash GSQ-RCO 3.5-bit (Maya) / high | 40 | 0 (none) |
| 28.10 22:09 | DeepSeek-V4.1-Flash GSQ-RCO IQ2_XXS (Strata) / high | 20 | 0 (none) |
| 15.12 17:06 | DeepSeek-V4.1-Flash 1214 UD-Q2_K_XL Q6 ngram (Maya) / thinking limit 32k | 0 |  |

## By eye

How real it looks, 1-10 per task (from [ratings_engineering.json](ratings_engineering.json): rated from the saved pictures, software renderer; 0 = no picture). The automatic checks test the physics and the mechanism; this is the rest. Pictures: engineering_watch.jpg and engineering_rocket.jpg.

| Run | Model | Quant | Backend | Effort | Watch score | Watch by eye | Rocket score | Rocket by eye | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 07.12 18:37 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **6.5** | 100% | **8** | watch: complete train and escapement, labelled (barrel, centre, third, fourth, escape wheel, pallet fork, balance); pale plate, the movement is small in the frame and the parts simple; rocket: pad, tower, rocket and flame readable at 1 s, 2 s and 4 s; above 100 km the Earth's limb and stars with the rocket and its flame |
| 04.11 18:31 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high | 86% | **7** | 95% | **7** | watch: full movement in the exploded view with labelled parts; clear wheel train, balance and escapement; labels overlap in the upper right and the plate is plain; rocket: pad, tower and rocket readable at 1 s, 2 s and 4 s, a small plume at 4 s; above 100 km the rocket against stars with a glow, no horizon in the frame |
| 13.12 18:24 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **5.5** | 100% | **8** | watch: white perlage plate with labelled wheels, balance, hairspring and seconds dial; pale wheels fade into the plate and the gold bridges look crude; rocket: clean pad, tower, Falcon 9 and flame at 2 s and 4 s; above 100 km the rocket with its flame, stars and the Earth's limb (blown out to white) |
| 09.12 21:33 | ERNIE-5.5-Flash | MXFP4 | basalt | high | 100% | **6.5** | 100% | **7** | watch: gold plate with the train, balance and hairspring visible and labelled; the movement is small in the frame; rocket: rocket and tower readable at launch; at 100 km the rocket and flame against stars with the Earth's limb |
| 03.11 15:24 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | high | 100% | **7** | 95% | **6.5** | watch: full movement in the exploded view with labels; gilded plate, gear train, blued screws, balance and hairspring read clearly; plain finish, parts small in the frame; rocket: pad, tower and plume stay readable at 1.2 s, 2 s and 4 s (white flame blobs at liftoff); above 100 km a dark sky with stars and the Earth's limb, with a glare in the upper left |
| 22.11 21:22 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high | 23% | **6** | 89% | **7.5** | watch: perlage gold plate with three blue-screwed bridges, part of the train and the crown stem; labels small, the balance is hidden under a bridge; rocket: tower, rocket and a bright flame at 2 s and 4 s; above 100 km the rocket climbs over a curved coastline with stars |
| 04.12 00:20 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high | 100% | **5.5** | 89% | **7.5** | watch: a square gold plate with white wheels, the balance and hairspring and many labels; clear layout but flat, plain parts; rocket: tower and rocket readable at 2 s and 4 s with a small flame; above 100 km the rocket over the curved Earth with stars |
| 28.11 16:51 | Inkling-2-Mini | SQ-20 | Strata | high (Strata config) | 86% | **6** | 95% | **7** | watch: gold perlage plate with labelled white wheels, the mainspring barrel, pallet fork and a crown; reads as a movement, bridges missing; rocket: a Falcon 9 on a lattice tower with arms and a flame at 2 s and 4 s; above 100 km stars and the sun, the rocket only a thin trail |
| 12.12 20:38 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | high | 23% | **6.5** | 95% | **6.5** | watch: dark, contrasty movement with large toothed wheels, mainspring, jewels in chatons and a polished rim; the plate is a rectangle, the labels are blurred, and the watch passes only 23% of the checks; rocket: rocket, tower, masts and a strong glow at 2 s and 4 s; above 100 km the flame is two flat red cones |
| 28.10 19:55 | DeepSeek-V4.1-Flash | Maya-S | Maya | high | 100% | **6** | 100% | **6.5** | watch: perlage plate, gilded barrel with the mainspring, blued hairspring and steel parts, labels; the plate reads as silver rather than brass; rocket: tower, masts with wires, a rocket with a warm plume, grass and haze; steam is faint; above 100 km a dark blue sky with stars and the trail |
| 02.11 23:34 | DeepSeek-V4.1-Flash | UD-Q2_K_XL | Maya | high | 95% | **6** | 95% | **6.5** | watch: gold plate with a dense grain, labelled train and balance, clear wheels and a crown; the grain looks knurled; rocket: pad with a lattice tower and masts with wires, a rocket with a white plume and haze; above 100 km the Earth's limb, stars and a bright trail |
| 28.10 02:05 | DeepSeek-V4.1-Flash | Maya-S | Maya | high | 95% | **6** | 94% | **6.5** | watch: perlage plate (too coarse, looks knurled), Geneva-striped bridges, wheels visible between them, blued hands and hairspring; rocket: lattice tower, white rocket with a flag, a bright plume with a warm glow, haze; little steam; in space the sun, stars and the trail |
| 13.12 17:00 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **5** | 100% | **6.5** | watch: white perlage plate with gold bridges and blued screws; the movement is small in the frame and the bridges hide the train; rocket: Falcon 9, tower and pad readable at 2 s and 4 s with a large white glare; above 100 km a dark rocket with flame over a patterned Earth |
| 13.12 15:45 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **6** | 95% | **5.5** | watch: complete train with barrel, balance and hairspring, all easy to follow, with shadows; the plate is flat and the black label boxes cover parts; rocket: detailed lattice tower and rocket at 2 s and 4 s, but the smoke is a blown-out white mass; above 100 km only stars |
| 04.12 22:03 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | medium | 82% | **7.5** | 79% | **4** | watch: gilded plate and bridges with Geneva stripes, barrel, balance cock, hairspring and labelled wheels all visible; a clean, readable movement; rocket: launch frames hidden by white haze at 2 s and 4 s, the rocket is not visible; at 3 min only stars, no rocket |
| 28.10 03:57 | DeepSeek-V4.1-Flash | Maya-S | Maya | max | 100% | **5** | 94% | **6** | watch: gilded plate with perlage and a domed glass rim, but a strong depth-of-field blur hides the mechanism; rocket: tower, lightning masts with wires, low buildings, a white-hot plume; above 100 km the sky is still dark blue |
| 29.10 01:14 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | max | 95% | **4.5** | 95% | **6.5** | watch: a small gold movement on a brown background, shadows, labels; the file fails to compile (TS7053), but the picture renders; rocket: a Falcon 9 on a pad with a lattice tower, masts with wires, a concrete flame trench, a white-hot plume; above 100 km the Earth's limb and a bright trail; the plume is very white, no steam |
| 05.11 07:21 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | high | 100% | **5** | 89% | **6** | watch: exploded view with labels, but the wheels and bridges read as soft flat blobs; train and escapement are hard to tell apart; rocket: pad, tower and plume readable at 1 s and 4 s; above 100 km the view is low over blocky terrain and sea, not space |
| 28.11 20:49 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh | 100% | **5.5** | 84% | **5.5** | watch: gold toothed wheels and the barrel on a grey plate, but Geneva-striped bridges cover the middle and labels sit on top of everything; rocket: pad, tower and a bright flame in haze at 2 s and 4 s, the rocket hidden in the tower; above 100 km stars and a trail, no rocket |
| 09.12 20:43 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 95% | **2** | 89% | **8** | watch: the saved frame is almost black: only the labels are visible, the movement is not shown (the checks pass); rocket: pad, tower, rocket and flame readable at 1 s, 2 s and 4 s; above 100 km the Earth's limb, stars and the rocket with its flame |
| 04.12 22:50 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | xhigh | 100% | **7** | 74% | **3** | watch: gold plate with a clear train and escapement, the balance with a blue hairspring; crowded labels and a close framing; rocket: rocket and tower readable at 1 s, a white flare covers the pad at 4 s; a thin trail and stars at 100 km, no rocket clearly visible |
| 04.12 22:44 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | medium | 86% | **7** | 84% | **3** | watch: gilded plate with stepped bridges, a train of labelled wheels, the balance with a blue hairspring; parts clearly separated and legible; rocket: pad and tower readable at 1 s, haze covers the pad at 4 s; at 2 s and at 100 km only ground and stars, no rocket visible |
| 08.12 19:35 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | low | 100% | **6.5** | 95% | **3** | watch: clean movement with labelled wheels and hairspring; the plate is flat gold and the lighting is flat; rocket: rocket barely visible: overexposed white frames at liftoff, hidden at 2 s and 4 s, only a thin line at 100 km |
| 30.10 02:01 | DeepSeek-V4.1-Flash | UD-IQ3_XXS | Maya | high | 100% | **6.5** | 68% | **3** | watch: gilded plate with clear bridges, a gear train and blued parts, the balance and the stud read well; the finish is plain and the mechanism is small in the frame; rocket: launch frames are white haze (pad, tower and plume hardly visible at 2 s and 4 s); above 100 km a flame glow and the Earth's limb, but with stripe artefacts on the ground and a flat horizon |
| 08.12 21:04 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | high | 100% | **7** | 89% | **2** | watch: exploded view with labelled escape wheel, pallet fork, balance, fourth and third wheels; the gold plate and blued hairspring read clearly; rocket: tower readable at 1 s, the rocket is hard to see at 2 s and 4 s, and at 100 km only stars and no rocket |
| 30.11 08:24 | Inkling-2-Small | IQ2_XXS-mix | Maya | default (high) | 100% | **7** | 84% | **2** | watch: the richest watch of the new runs: gold wheels, a balance with blue hairspring and red jewels, blued hands and a crown on a guilloche plate; rocket: grey haze at 2 s, at 4 s the camera looks straight down at camouflage-like ground, above 100 km stars and an Earth glow; no rocket shown |
| 30.10 23:19 | GLM-5.3-Flash | EXL3 4.10 bpw | Maya | high | 14% | **4.5** | 84% | **4.5** | watch: gold plate with a hexagon pattern, a sparse gear train and labels; the balance is hard to see; rocket: liftoff and pad frames washed out to white haze; above 100 km a dark sky, the Earth's limb and a rocket with a flame |
| 04.12 22:11 | Qwen4-35B-A3B | UD-Q4_K_XL | Strata | xhigh | 82% | **6.5** | 74% | **2** | watch: close-up of gilded bridges and wheels with labels; the finish reads well but the camera is too close to see the train as a mechanism; rocket: black frames at 1 s and 2 s, at 100 km only a beige glow and stars; no pad or rocket visible |
| 16.12 01:09 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Claude Code harness | thinking limit 32k | 100% | **8** | – | – | watch: the most complete watch so far: gilded perlage plate, striped bridges with blued screws and jewels, ratchet wheel, balance and labels on leader lines; slightly soft picture. Made in the Claude Code harness |
| 02.11 00:04 | DeepSeek-V4.1-Flash | Maya-XS | Maya | high | 100% | **5** | 79% | **3** | watch: dark speckled plate with a visible train, labels and balance; the finish looks dirty rather than polished; rocket: at 2 s the frame is empty sky (rocket not in view); at 4 s the pad with steam clouds and the rocket; above 100 km a dark sky with the rocket and a plume |
| 27.11 22:35 | Inkling-2-Mini | Maya-L | Maya | default (high) | 100% | **5.5** | 89% | **2** | watch: white guilloche plate with labelled wheels, gold hands, the balance and a gold crown; tidy but flat, the wheels are grey discs; rocket: a grey frame at 2 s, at 4 s the camera sits inside the tower in glare, above 100 km only stars; no rocket shown |
| 12.12 19:34 | ERNIE-5.5-Flash | MXFP4 | basalt | medium | 100% | **5.5** | 84% | **2** | watch: gold perlage plate, blued hands and screws, labelled parts; thick plain grey bridges cover most of the train and the wheels are discs with holes; rocket: no rocket and no pad in any frame: only sky and sea, then stars above the Earth's limb |
| 13.12 21:51 | DeepSeek-V4.1-Flash | EXL3 2.25 bpw | Maya | high | 100% | **5.5** | 79% | **2** | watch: square gold plate with a clear train, mainspring, balance and large jewels; flat, toy-like materials and labels that blend into the wheels; rocket: the camera is far too high: the pad is a small square at 4 s, the rocket is never visible, and the land is a flat green rectangle above 100 km |
| 15.12 10:14 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Maya | high | 100% | **7.5** | 0% | **0** | watch: gilded perlage plate, large readable train, barrel with the mainspring, balance with blued hairspring, striped cock and blued screws; labels overlap; rocket: no answer: the model stopped while still thinking |
| 03.12 22:48 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | low | 100% | **6** | 79% | **1** | watch: perlage gold plate, striped bridges with blue screws, wheels, a hairspring and labels; the bridges read as soft stripes; rocket: white blown-out frames at 2 s and 4 s; above 100 km a white glow and stars, no rocket |
| 28.10 18:32 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XS | Strata | high | 100% | **5** | 68% | **2** | watch: gold plate with the gear train, blued hairspring, pallet and labels; flat finishes and a small mechanism in the frame; rocket: launch frames washed out to white (no pad or rocket visible at 2 s and 4 s); the space frame above 100 km is good: stars, the Earth's limb, the trail |
| 15.12 18:01 | DeepSeek-V4.1-Flash 1214 | UD-IQ3_XXS | Maya | thinking limit 32k | 95% | **6.5** | – | – | watch: copper perlage plate, barrel with the mainspring, balance with hairspring and jewels, sharp and labelled; the parts are crowded in one corner and the plate looks knurled |
| 07.12 19:36 | ERNIE-5.5-Flash | MXFP4 | basalt | high | 95% | **6.5** | 0% | **0** | watch: gold-and-steel movement with labelled wheels, the balance and hairspring clearly visible; no Geneva stripes, the plate looks like a honeycomb pattern and the parts are small; rocket: no answer: the model stopped while still thinking (no code) |
| 15.12 17:26 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL Q6 ngram (fixed by hand) | Maya | thinking limit 32k | 100% | **6** | – | – | watch: gold perlage plate with a polished rim, blued screws, train and jewels sharp; the mechanism is small in the frame, few bridges, no readable labels |
| 27.11 19:58 | Ling-3.2-air | Maya-L | Maya | default (high) | 82% | **5** | 68% | **1** | watch: white hexagon-textured plate, glossy bridges with blue screws and big labels; the depth of field blurs most of it and the train is hard to see; rocket: only a blue sky at 2 s, 4 s and above 100 km: the camera never shows the rocket or the pad |
| 28.10 23:13 | DeepSeek-V4.1-Flash | EXL3 2.9 bpw | Maya | high | 86% | **5** | 47% | **1** | watch: gold plate, grey bridges and balance cock, labels; runs, but the train is hard to read from this angle and the finish is flat; rocket: white frames: the page fails on start (setting 'value' of undefined), so the frame is blank |
| 15.12 15:53 | DeepSeek-V4.1-Flash 1214 | EXL3 2.9 bpw | Maya | thinking limit 32k | 95% | **5.5** | – | – | watch: polished copper plate with well-lit wheels, mainspring, balance and jewels, but the bridges float around the plate and are not on the movement |
| 15.12 16:35 | DeepSeek-V4.1-Flash 1214 | UD-IQ3_XXS | Maya | thinking limit 32k | 86% | **5.5** | – | – | watch: coarse gold perlage, striped bridges, balance with hairspring and many labels; the bridges cover most of the train |
| 13.12 22:36 | DeepSeek-V4.1-Flash | EXL3 2.68 bpw | Maya | high | 82% | **4.5** | 79% | **1** | watch: striped ring-shaped bridges cover the train, the labels overlap the parts, soft picture; the barrel and balance can be recognised; rocket: black frames at 2 s and 4 s, above 100 km blocky land and sea with no rocket and no dark sky |
| 14.12 07:31 | ERNIE-5.5-Flash | STQ | basalt | medium | 82% | **4** | 74% | **1.5** | watch: gilded plate with blued screws and jewels, but three plain striped discs cover the train, balance and escapement; the mechanism cannot be seen; rocket: white, overexposed frames at 2 s and 4 s; above 100 km only stars and a line |
| 27.10 21:26 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | low | 86% | **4.5** | 38% | **1** | watch: gold plate with toothed wheels, a balance with a spiral hairspring and red jewels; flat lighting, no finishes, crude; rocket: white frame: UnrealBloomPass (threshold 0.6, strength 1.2-1.7) on the HDR Sky addon blows the whole picture out; without the bloom the same code shows a red lattice tower, the rocket, the pad and a blue sky |
| 15.12 13:13 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL | Maya | thinking limit 32k | 100% | **5** | – | – | watch: labelled wheels, blued hairspring and hands, but a coarse polygonal plate, plain grey bars for bridges and flat finishes |
| 03.11 10:01 | DeepSeek-V4.1-Flash | GSQ-RCO Coder IQ2_XXS | Maya | high | 100% | **3** | 68% | **2** | watch: copper plate with a few wheels that are hard to read, no clear train or bridges; rocket: washed-out frames at liftoff and at 4 s with no rocket; above 100 km stars and the Earth's limb, but no rocket visible |
| 15.12 17:34 | DeepSeek-V4.1-Flash 1214 | EXL3 2.9 bpw | Maya | thinking limit 32k | 100% | **4.5** | – | – | watch: gold plate, striped bridges and blued hands, but the depth of field blurs the whole movement and the labels |
| 27.10 21:36 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | xhigh | 100% | **4** | 0% | **0** | watch: a guilloche plate, but one large Geneva-striped bridge block covers almost the whole train; labels everywhere; rocket: does not compile (TS2339) and stops at startup with 'Cannot read properties of undefined (reading position)': a white page |
| 30.10 21:59 | GLM-5.3-Flash | GSQ-RCO 3.5-bit | Maya | high | 40% | **4** | 0% | **0** | watch: white and gold plate with gears and a balance, but the layout reads as a flat plate; the watch passes only 40% of the checks; rocket: no answer: the model stopped while still thinking (no code) |
| 27.11 21:42 | Ling-3.2-air | Maya-L | Maya | default (high) | 91% | **2.5** | 79% | **1** | watch: a small dark movement on a brown plate buried under overlapping large labels; the parts cannot be told apart; rocket: blue sky at 2 s and 4 s and a starry sky above 100 km; no rocket in any frame |
| 27.10 21:31 | Qwen3.8-Flash-Next | NVFP4 GPTQ | Strata | medium | 86% | **2** | 75% | **1.5** | watch: the camera sits inside the movement: glare, a few parts out of focus, the mechanism cannot be seen; rocket: white frame for the same reason (bloom strength 1.5-2.0 on the bright Sky); above 100 km a black sky with a few stars, no rocket |
| 27.11 20:54 | Ling-3.2-air | Maya-L | Maya | default (high) | 0% | **1** | 68% | **1.5** | watch: does not compile and does not load: a white page; rocket: sky, a green ground at 4 s and a hazy horizon above 100 km, but no rocket, tower or plume in any frame |
| 15.12 19:43 | DeepSeek-V4.1-Flash 1214 | Maya-XS | Maya | thinking limit 32k | 77% | **2** | – | – | watch: a black picture with only five labels: the movement is not shown |
| 28.10 22:09 | DeepSeek-V4.1-Flash | GSQ-RCO IQ2_XXS | Strata | high | 20% | **1** | 0% | **0** | watch: the page does not compile (TS7053) and never starts: a black screen with one button; rocket: no answer: the model stopped while still thinking (no code) |
| 15.12 17:06 | DeepSeek-V4.1-Flash 1214 | UD-Q2_K_XL Q6 ngram | Maya | thinking limit 32k | 0% | **1** | – | – | watch: the page does not start (one wrong line in the code): no movement |

- **Avg tok/s (from time)** = all generated tokens ÷ total generation time of all tasks (including prompt processing and waiting for the first token). This is the real working speed.
- **tok/s (decode)** = average over tasks, measured from the first token to the end (pure writing speed).
- `~` = token count partly estimated: the server did not report it for some tasks, or under-reported it (ExLlamaV3 / TabbyAPI on long answers), so it was estimated from the text length (see `fix_token_counts.py`).
- (limit) = ran out of tokens, (time) = hit the 60-minute limit, (none) = stopped while still thinking, no answer.
