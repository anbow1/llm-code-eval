# Ling-3.2-air-Maya-L-SCENE

- Date: 2026-11-27 20:46
- Model: local
- Endpoint: http://localhost:8080/v1 (preset none, temperature 1.0, max_tokens 98304, think default)
- Total time: 9.5 min (generation 9.0 min)
- Tokens: 44186 total, 33455 of them thinking
- Speed: 83.2 tok/s decode, first token after 9.1 s on average
- Peak VRAM: 30.3 GB | Peak RAM: 70.1 GB (at start 68.9 GB) | Disk read: 0.0 GB
- Tasks: 1/1 answered, 0 hit max_tokens, 0 timed out, 0 not run, 0 broken generations

| Part | Score |
|---|---|
| TypeScript + Three.js | 95.7% |
| **Overall** | **95.7%** |
| Only tasks it finished | 95.7% |

| Task | Score | Status | Time s | Tokens | Thinking | tok/s |
|---|---|---|---|---|---|---|
| s1_ocean_island | 96% | ok | 540.2 | 44186 | 33455 | 83.2 |

## s1_ocean_island — 96%
- FAIL compiles_strict
- PASS loads
- PASS renders
- PASS ocean_api
- PASS waves_move
- PASS waves_visible
- PASS boat_floats
- PASS boat_tilts
- PASS boat_built
- PASS boat_casts_shadow
- PASS palm_leaves
- PASS leaves_sway
- PASS island
- PASS shadows
- PASS fog_and_tone_mapping
- PASS camera_view
- PASS sky_gradient
- PASS water_animates
- PASS picture_rich
- PASS water_visible
- PASS island_lit
- PASS resize
- PASS no_console_errors
  - note: src/s1_ocean_island.ts(301,9): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(453,5): error TS2322: Type '{ [k: string]: IUniform<any>; } | null' is not assignable to type '{ [uniform: string]: IUniform<any>; } | undefined'.
  - note: src/s1_ocean_island.ts(488,42): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(502,39): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(502,61): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(563,38): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(563,61): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(581,11): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(582,11): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
  - note: src/s1_ocean_island.ts(728,19): error TS2339: Property 'assets' does not exist on type '{ renderer: WebGLRenderer | null; scene: Scene<Object3DEventMap> | null; camera: PerspectiveCamera | null; controls: OrbitControls<...> | null; ... 11 more ...; ready: boolean; }'.
