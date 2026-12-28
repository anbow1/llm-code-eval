# Results table: game suite (--suite game)

1 game scene with real physics (60 min): a BWP-1 drives down a river bank, swims across and climbs out (Three.js). The checks change the mass, the start and the attitude and measure draught, damping, speed and the crossing; how real it looks is rated by eye from the four saved pictures.

Hardware: RTX 5090 32 GB + 128 GB RAM, and RTX 4080 16 GB + 32 GB DDR5; since 12 Dec also RTX 5090 + RTX 4080 in one PC (the GPU column says which). All runs: temperature 1.0, sampling preset recommended by the model maker, 60-minute limit for the task (131,072 tokens for a model without an agent). Settings that were run more than once are averaged under "Mean per setting"; every single run is listed under "Every run".

## Mean per setting

**Score @10 min/32k** = the score if every task had to finish within 10 minutes and 32,768 tokens (the `--limits practical` profile; later tasks count as 0). **Broken** = share of tasks where generation itself failed: ran out of tokens or time, stopped mid-thought, looped, or gave no final answer.

| # | Model | Quant | Backend | GPU | Reasoning effort | Runs | Mean score | Min–max | Score @10 min/32k | Broken | Mean time (min) | Mean tokens | Avg tok/s (from time) | VRAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | DeepSeek-V4.1-Flash 1214 | STQ 2.25 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | 1 | **100.0%** | – | 0.0% | 0% | 27.7 | 94.3k | n/a | n/a |
| 2 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | default (high) | 1 | **100.0%** | – | 0.0% | 0% | 34.2 | 103.2k | n/a | n/a |
| 3 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | 1 | **100.0%** | – | 0.0% | 0% | 43.1 | 96.8k | n/a | n/a |
| 4 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | default (high) | 1 | **83.3%** | – | 0.0% | 0% | 55.1 | 131.0k | n/a | n/a |

## Every run

| # | Run | Model | Quant | Backend | GPU | Reasoning effort | Score | Python | Three.js | Time (min) | Total tokens | of which thinking | Answer | Avg tok/s (from time) | tok/s (decode) | VRAM GB | RAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 28.12 07:59 | DeepSeek-V4.1-Flash 1214 | STQ 2.25 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | **100.0%** | n/a | 100.0 | 27.7 | 94.3k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 2 | 27.12 21:21 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | default (high) | **100.0%** | n/a | 100.0 | 34.2 | 103.2k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 3 | 28.12 06:57 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | **100.0%** | n/a | 100.0 | 43.1 | 96.8k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 4 | 27.12 20:30 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | default (high) | **83.3%** | n/a | 83.3 | 55.1 | 131.0k | n/a | n/a | **n/a** | n/a | n/a | n/a |

## Score per task (%)

| Run | Model / effort | g1_amphibious |
|---|---|---|
| 28.12 07:59 | DeepSeek-V4.1-Flash 1214 STQ 2.25 bpw (basalt + Claude Code) / thinking limit 24k | 100 |
| 27.12 21:21 | Hy4.1-Flash STQ 4 bpw (basalt + Claude Code) / default (high) | 100 |
| 28.12 06:57 | DeepSeek-V4.1-Flash 1214 STQ 2.75 bpw (basalt + Claude Code) / thinking limit 24k | 100 |
| 27.12 20:30 | DeepSeek-V4.1-Flash 1214 STQ 2.75 bpw (basalt + Claude Code) / default (high) | 83 |

## By eye

How real it looks, 1-10 (from [ratings_game.json](ratings_game.json): rated from land.png, entry.png, river.png and exit.png, software renderer).

| Run | Model | Quant | Backend | Effort | Auto score | Overall | Vehicle | Surroundings | Motion | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 27.12 21:21 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | default (high) | 100% | **7** | 7 | 7 | 7.5 | a recognisable BMP-1 with a flat turret, hatches, antenna, dirty skirts and a trim vane that comes up in the water; layered trees in haze, muddy banks, water with waves, depth colour, wake and spray; still low-poly, wheels and tracks are simple |
| 28.12 06:57 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | thinking limit 24k | 100% | **6.5** | 7.5 | 5 | 6.5 | the best vehicle so far: a sharp nose, camouflage paint, turret, long barrel, wheels with hubs and separate track links, a trim vane in the water; the surroundings are weaker: faceted bushes, simple cone trees, smooth water with a white blob of sun and a hard white shore band; the draught in the text line is wrong on land |
| 28.12 07:59 | DeepSeek-V4.1-Flash 1214 | STQ 2.25 bpw | basalt + Claude Code | thinking limit 24k | 100% | **5.5** | 5 | 6 | 6.5 | a complete but plain vehicle: slab sides, a cone for a turret, black wheels without detail, a noisy camouflage texture and a trim vane that is much too large; the river is good, with waves, depth colour and foam along the bank; simple cone trees in haze |
| 27.12 20:30 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | default (high) | 83% | **2.5** | 2 | 4.5 | 4 | the hull and the turret are missing (one constant is used before it is set, so their size is not a number): only side skirts, tracks, wheels and a floating gun barrel can be seen; plain cone trees, a white band at the shore; the water colour is good |

- **Avg tok/s (from time)** = all generated tokens ÷ total generation time of all tasks (including prompt processing and waiting for the first token). This is the real working speed.
- **tok/s (decode)** = average over tasks, measured from the first token to the end (pure writing speed).
- `~` = token count partly estimated: the server did not report it for some tasks, or under-reported it (ExLlamaV3 / TabbyAPI on long answers), so it was estimated from the text length (see `fix_token_counts.py`).
- (limit) = ran out of tokens, (time) = hit the 60-minute limit, (none) = stopped while still thinking, no answer.
