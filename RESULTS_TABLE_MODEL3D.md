# Results table: 3D modelling suite (--suite model3d)

1 vehicle as a game asset (60 min): a Blender script builds an M2A2 Bradley from a photo and real dimensions. The checks measure the exported model (proportions, named parts, axes of rotation, closed meshes, triangles); likeness and realism are rated by eye from four fixed renders.

Hardware: RTX 5090 32 GB + 128 GB RAM, and RTX 4080 16 GB + 32 GB DDR5; since 12 Dec also RTX 5090 + RTX 4080 in one PC (the GPU column says which). All runs: temperature 1.0, sampling preset recommended by the model maker, 60-minute limit for the task (131,072 tokens for a model without an agent). Settings that were run more than once are averaged under "Mean per setting"; every single run is listed under "Every run".

## Mean per setting

**Score @10 min/32k** = the score if every task had to finish within 10 minutes and 32,768 tokens (the `--limits practical` profile; later tasks count as 0). **Broken** = share of tasks where generation itself failed: ran out of tokens or time, stopped mid-thought, looped, or gave no final answer.

| # | Model | Quant | Backend | GPU | Reasoning effort | Runs | Mean score | Min–max | Score @10 min/32k | Broken | Mean time (min) | Mean tokens | Avg tok/s (from time) | VRAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | 1 | **100.0%** | – | 0.0% | 0% | 15.6 | 57.1k | n/a | n/a |
| 2 | Hy4.1-Flash | STQ 4 bpw | basalt + DeepSeek Harness | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | 1 | **100.0%** | – | 0.0% | 0% | 20.9 | 88.2k | n/a | n/a |
| 3 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (75 min), several photos, continued from an earlier model with a list of faults | 1 | **100.0%** | – | 0.0% | 0% | 25.9 | 55.1k | n/a | n/a |
| 4 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + DeepSeek Harness | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | 1 | **100.0%** | – | 0.0% | 0% | 31.4 | 88.4k | n/a | n/a |
| 5 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | 1 | **100.0%** | – | 0.0% | 0% | 34.1 | 92.4k | n/a | n/a |
| 6 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (120 min), several photos, continued from an earlier model | 1 | **100.0%** | – | 0.0% | 0% | 43.4 | 121.3k | n/a | n/a |
| 7 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (120 min) | 1 | **100.0%** | – | 0.0% | 0% | 79.0 | 228.1k | n/a | n/a |
| 8 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (120 min), several photos | 1 | **100.0%** | – | 0.0% | 0% | 94.1 | 202.4k | n/a | n/a |

## Every run

| # | Run | Model | Quant | Backend | GPU | Reasoning effort | Score | Python | Three.js | Time (min) | Total tokens | of which thinking | Answer | Avg tok/s (from time) | tok/s (decode) | VRAM GB | RAM GB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 28.12 09:24 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | **100.0%** | n/a | 100.0 | 15.6 | 57.1k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 2 | 29.12 07:31 | Hy4.1-Flash | STQ 4 bpw | basalt + DeepSeek Harness | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | **100.0%** | n/a | 100.0 | 20.9 | 88.2k | 49.1k | 39.0k | **n/a** | 70 | n/a | n/a |
| 3 | 29.12 05:09 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (75 min), several photos, continued from an earlier model with a list of faults | **100.0%** | n/a | 100.0 | 25.9 | 55.1k | 32.4k | 22.7k | **n/a** | n/a | n/a | n/a |
| 4 | 29.12 07:05 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + DeepSeek Harness | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | **100.0%** | n/a | 100.0 | 31.4 | 88.4k | 53.2k | 35.2k | **n/a** | 47 | n/a | n/a |
| 5 | 28.12 08:58 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k | **100.0%** | n/a | 100.0 | 34.1 | 92.4k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 6 | 28.12 17:59 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (120 min), several photos, continued from an earlier model | **100.0%** | n/a | 100.0 | 43.4 | 121.3k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 7 | 28.12 12:40 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (120 min) | **100.0%** | n/a | 100.0 | 79.0 | 228.1k | n/a | n/a | **n/a** | n/a | n/a | n/a |
| 8 | 28.12 21:03 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | RTX 5090 32 GB + RTX 4080 16 GB + 192 GB RAM | thinking limit 24k, high quality (120 min), several photos | **100.0%** | n/a | 100.0 | 94.1 | 202.4k | 114.3k | 88.1k | **n/a** | n/a | n/a | n/a |

## Score per task (%)

| Run | Model / effort | m1_bradley |
|---|---|---|
| 28.12 09:24 | Hy4.1-Flash STQ 4 bpw (basalt + Claude Code) / thinking limit 24k | 100 |
| 29.12 07:31 | Hy4.1-Flash STQ 4 bpw (basalt + DeepSeek Harness) / thinking limit 24k | 100 |
| 29.12 05:09 | Hy4.1-Flash STQ 4 bpw (basalt + Claude Code) / thinking limit 24k, high quality (75 min), several photos, continued from an earlier model with a list of faults | 100 |
| 29.12 07:05 | DeepSeek-V4.1-Flash 1214 STQ 2.75 bpw (basalt + DeepSeek Harness) / thinking limit 24k | 100 |
| 28.12 08:58 | DeepSeek-V4.1-Flash 1214 STQ 2.75 bpw (basalt + Claude Code) / thinking limit 24k | 100 |
| 28.12 17:59 | Hy4.1-Flash STQ 4 bpw (basalt + Claude Code) / thinking limit 24k, high quality (120 min), several photos, continued from an earlier model | 100 |
| 28.12 12:40 | Hy4.1-Flash STQ 4 bpw (basalt + Claude Code) / thinking limit 24k, high quality (120 min) | 100 |
| 28.12 21:03 | Hy4.1-Flash STQ 4 bpw (basalt + Claude Code) / thinking limit 24k, high quality (120 min), several photos | 100 |

## By eye

How real it looks, 1-10 (from [ratings_model3d.json](ratings_model3d.json): rated from photo.png, side.png, rear.png and detail.png, Blender Cycles).

| Run | Model | Quant | Backend | Effort | Auto score | Overall | Likeness | Detail | Materials | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 29.12 05:09 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | thinking limit 24k, high quality (75 min), several photos, continued from an earlier model with a list of faults | 100% | **9** | 9 | 8.5 | 8.5 | continued from the run from nothing, with a list of faults and the paint of the high quality run as an example; the best model so far. Better: dull olive paint without stripes, ragged mud on skirts and nose, the hull reaches the side armour and closes the deck, a launcher in proportion, small shackles in two pairs, closed hatches. Wrong: the oval door and its ring are half sunk into the ramp, the rear boxes are now flush with the hull, the vision blocks are plain white cubes, a dark gap remains behind the mudguard, the turret is still low, the wheels are almost clean, plain grey headlight boxes |
| 28.12 12:40 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | thinking limit 24k, high quality (120 min) | 100% | **8.5** | 8.5 | 8.5 | 8 | the most convincing surface: faded paint with dust and ragged dried mud on the lower part, stepped side armour with bolts and handles, headlight boxes in the right place, a thin gun, the tan inside of the open hatch, brown wheels and rusty track. Wrong: the nose and mudguards are one curved piece, the shackles are large hoops, the tiles are only thin lines, the open hatch sits on the turret instead of the hull, the track bends sharply at the front, the side armour still reaches past the rear |
| 28.12 21:03 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | thinking limit 24k, high quality (120 min), several photos | 100% | **8.5** | 9 | 8.5 | 6 | from nothing, with photos from four sides; the best shape so far, the side view is the closest to the photo of all: stepped side with low handles above clearly visible wheels, a track that rises to sprocket and idler, separate mudguards, raised tiles, a rear with boxes, lights and a cable ring. Wrong: pale vertical streaks on the paint like a bar code, no ragged mud, the upper side armour stands away from the narrow hull like a fence, long hoops instead of shackles, a dark wedge in front of the first skirt, a launcher that is too tall, a tall open arch on the turret although hatches should be closed |
| 28.12 09:24 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | thinking limit 24k | 100% | **7.5** | 8 | 8 | 6 | close to the photo: two stepped layers on the side, the lower one with handles, a tiled front plate in two blocks, mudguards, a well-shaped turret with a mantlet, sights, stowage and a ribbed launcher, a gun of the right length, a track that goes round the wheels, a rear ramp with a door. Wrong: the headlights sit at the top of the front plate, a black gap under it, the side armour reaches past the rear, sprocket and idler are too low; mud as small flat rectangles, no dust |
| 28.12 17:59 | Hy4.1-Flash | STQ 4 bpw | basalt + Claude Code | thinking limit 24k, high quality (120 min), several photos, continued from an earlier model | 100% | **7.5** | 7.5 | 8 | 6.5 | continued from the high quality model with photos from four sides, and on the whole a step back. Better: raised armour tiles, separate arched mudguards, closed hatches, side armour that ends with the hull, fixing blocks on it. Worse: the paint drifted to a blotchy sand colour and the mud is gone; odd round plates on the nose instead of shackles, a dark disc on a flat rear wall instead of the ramp door, a louvre copied from another vehicle's panel; the corner in the track and the low skirts are unchanged |
| 29.12 07:31 | Hy4.1-Flash | STQ 4 bpw | basalt + DeepSeek Harness | thinking limit 24k | 100% | **7** | 7 | 7.5 | 6 | DeepSeek Harness instead of Claude Code; painted textures with rust and a well-shaped track that rises to sprocket and idler, headlight boxes low and in the right place, two tiled blocks on the front plate, brown wheels, a ramp with a door. Wrong: the paint is mustard brown with a visible checkerboard instead of olive green, mudguards like thick sausages, a black wedge behind them, two thin hoops instead of four shackles, both side layers in one plane, a launcher that is too large, no mud |
| 29.12 07:05 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + DeepSeek Harness | thinking limit 24k | 100% | **7** | 7.5 | 6.5 | 5.5 | DeepSeek Harness instead of Claude Code; proportions a little closer to the photo: a gun of about the right length, stepped mudguards, open headlight boxes with lamp and signal, raised tiles, a track of real links, a ramp with a door and rear boxes, a dull olive. Wrong: a dark triangular hole between the front plate and the side armour, the upper and lower side are one flat wall that covers half of the wheels, wheels all black, sharp corners in the track, two hooks instead of four shackles, a plain turret without a mantlet; one even colour without dust or mud |
| 28.12 08:58 | DeepSeek-V4.1-Flash 1214 | STQ 2.75 bpw | basalt + Claude Code | thinking limit 24k | 100% | **6.5** | 7 | 6.5 | 5.5 | clearly an M2A2: a tiled front plate in two blocks with bolts, headlight boxes with orange signals, the launcher on the left, a turret with hatches and grenade launchers, wheels with hubs. Wrong: the gun reaches 0.8 m past the hull and has a thick muzzle, the side is one flat wall instead of two stepped layers, the track is a band with sharp corners, the turret is low and too far forward; clean, even paint with almost no dust |

- **Avg tok/s (from time)** = all generated tokens ÷ total generation time of all tasks (including prompt processing and waiting for the first token). This is the real working speed.
- **tok/s (decode)** = average over tasks, measured from the first token to the end (pure writing speed).
- `~` = token count partly estimated: the server did not report it for some tasks, or under-reported it (ExLlamaV3 / TabbyAPI on long answers), so it was estimated from the text length (see `fix_token_counts.py`).
- (limit) = ran out of tokens, (time) = hit the 60-minute limit, (none) = stopped while still thinking, no answer.
