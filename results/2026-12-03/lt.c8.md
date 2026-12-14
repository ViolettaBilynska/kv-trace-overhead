# Experiment A: lt.c8.*  (2 processes: lt.c8.p0_1., lt.c8.p0_2.)

## Per process (overhead of end-to-end latency vs none in the same process, 95% bootstrap)

| Process | Level | n | TTFT ms | TPOT ms | E2E median ms | E2E mean ms | Overhead E2E median | Overhead TTFT | Throughput req/s (vs none) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lt.c8.p0_1. | L0 none | 250 | 102.2 | 13.33 | 302.2 | 296.6 | baseline | baseline | 23.37 |
| lt.c8.p0_1. | L0 again (A/A) | 250 | 102.2 | 13.34 | 302.4 | 297.0 | +0.1% [-0.1, +0.3] | -0.0% [-0.4, +0.5] | 23.34 (-0.1%) |
| lt.c8.p0_1. | L2 phases + volume | 250 | 102.1 | 13.33 | 302.3 | 298.4 | +0.0% [-0.2, +0.2] | -0.1% [-0.5, +0.4] | 23.38 (+0.0%) |
| lt.c8.p0_1. | L3 hook per call | 250 | 102.0 | 13.35 | 302.5 | 298.9 | +0.1% [-0.1, +0.3] | -0.2% [-0.7, +0.3] | 23.34 (-0.1%) |
| lt.c8.p0_2. | L0 none | 250 | 102.7 | 13.48 | 305.0 | 299.5 | baseline | baseline | 23.19 |
| lt.c8.p0_2. | L0 again (A/A) | 250 | 102.6 | 13.46 | 305.0 | 301.2 | -0.0% [-0.2, +0.1] | -0.1% [-0.6, +0.3] | 23.19 (+0.0%) |
| lt.c8.p0_2. | L2 phases + volume | 250 | 102.6 | 13.48 | 305.0 | 302.1 | +0.0% [-0.2, +0.2] | -0.0% [-0.6, +0.3] | 23.12 (-0.3%) |
| lt.c8.p0_2. | L3 hook per call | 250 | 102.5 | 13.48 | 305.1 | 301.6 | +0.0% [-0.1, +0.2] | -0.1% [-0.6, +0.3] | 23.14 (-0.2%) |

## Across processes (L1 needs a separate process: vLLM stats are fixed when the engine starts)

- Noise floor, none in lt.c8.p0_1. vs none in lt.c8.p0_2.: E2E +0.9% [+0.8, +1.1]

## Drift over the run: median E2E per rep, relative to none in the same rep

- lt.c8.p0_1. L0 again (A/A): -1.1 -0.4 +1.1 +0.2 -0.0 -0.2 +0.4 -0.2 +0.3 +0.2 (%)
- lt.c8.p0_1. L2 phases + volume: -0.4 -0.2 +0.0 +0.2 -0.2 -0.4 -0.3 -0.2 +0.5 +4.7 (%)
- lt.c8.p0_1. L3 hook per call: -0.4 -0.0 +0.7 -0.1 -0.4 -0.3 +0.4 +0.1 +0.6 -0.0 (%)
- lt.c8.p0_2. L0 again (A/A): -1.2 +0.1 +0.9 -0.0 -0.0 -0.5 +0.9 -0.6 -0.3 +0.1 (%)
- lt.c8.p0_2. L2 phases + volume: -0.7 +0.3 +0.4 +0.4 +0.1 -0.3 -0.4 -0.2 +0.1 -0.4 (%)
- lt.c8.p0_2. L3 hook per call: -0.2 +0.1 +0.5 -0.1 -0.2 -0.4 +0.4 -0.1 +0.1 -0.3 (%)

## Records per request and throughput

- lt.c8.p0_1.: L3 hook per call: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- lt.c8.p0_1.: L2 250 summaries (1 per request), 217 B per request; by (load tokens, save tokens): {(4096, 0): 250}
- lt.c8.p0_1.: concurrency 8, median throughput per round (req/s): L0 none 23.37, L0 again (A/A) 23.34, L2 phases + volume 23.38, L3 hook per call 23.34
- lt.c8.p0_2.: L3 hook per call: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- lt.c8.p0_2.: L2 250 summaries (1 per request), 217 B per request; by (load tokens, save tokens): {(4096, 0): 250}
- lt.c8.p0_2.: concurrency 8, median throughput per round (req/s): L0 none 23.19, L0 again (A/A) 23.19, L2 phases + volume 23.12, L3 hook per call 23.14
