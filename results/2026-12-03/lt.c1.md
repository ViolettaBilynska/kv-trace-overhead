# Experiment A: lt.c1.*  (2 processes: lt.c1.p0_1., lt.c1.p0_2.)

## Per process (overhead of end-to-end latency vs none in the same process, 95% bootstrap)

| Process | Level | n | TTFT ms | TPOT ms | E2E median ms | E2E mean ms | Overhead E2E median | Overhead TTFT | Throughput req/s (vs none) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lt.c1.p0_1. | L0 none | 250 | 37.8 | 7.86 | 155.8 | 156.1 | baseline | baseline | 6.41 |
| lt.c1.p0_1. | L0 again (A/A) | 250 | 37.8 | 7.86 | 155.8 | 156.3 | -0.0% [-0.1, +0.1] | +0.0% [-0.1, +0.1] | 6.40 (-0.1%) |
| lt.c1.p0_1. | L2 phases + volume | 250 | 37.8 | 7.87 | 156.0 | 156.5 | +0.1% [+0.1, +0.2] | +0.0% [-0.1, +0.1] | 6.40 (-0.2%) |
| lt.c1.p0_1. | L3 hook per call | 250 | 37.8 | 7.87 | 156.1 | 156.8 | +0.2% [+0.1, +0.2] | +0.1% [+0.0, +0.2] | 6.37 (-0.6%) |
| lt.c1.p0_2. | L0 none | 250 | 37.9 | 7.79 | 155.0 | 155.9 | baseline | baseline | 6.45 |
| lt.c1.p0_2. | L0 again (A/A) | 250 | 38.0 | 7.79 | 155.2 | 156.5 | +0.1% [-0.0, +0.4] | +0.0% [-0.1, +0.1] | 6.40 (-0.8%) |
| lt.c1.p0_2. | L2 phases + volume | 250 | 38.0 | 7.81 | 155.5 | 156.4 | +0.3% [+0.1, +0.4] | +0.0% [-0.1, +0.1] | 6.43 (-0.2%) |
| lt.c1.p0_2. | L3 hook per call | 250 | 38.0 | 7.85 | 156.3 | 157.6 | +0.8% [+0.6, +1.4] | +0.1% [+0.0, +0.2] | 6.37 (-1.3%) |

## Across processes (L1 needs a separate process: vLLM stats are fixed when the engine starts)

- Noise floor, none in lt.c1.p0_1. vs none in lt.c1.p0_2.: E2E -0.5% [-0.6, -0.4]

## Drift over the run: median E2E per rep, relative to none in the same rep

- lt.c1.p0_1. L0 again (A/A): +0.0 +0.1 +0.0 +0.0 -0.2 -0.2 +0.1 +0.2 +0.2 +0.0 (%)
- lt.c1.p0_1. L2 phases + volume: +0.2 -0.0 +0.1 +0.2 +0.1 +0.3 -0.0 +0.2 +0.2 +0.1 (%)
- lt.c1.p0_1. L3 hook per call: +0.3 +0.1 +0.2 +0.1 +0.2 +0.4 +0.2 +0.1 +0.2 +0.1 (%)
- lt.c1.p0_2. L0 again (A/A): +2.0 +0.0 -0.2 -0.9 -0.1 -0.1 -0.1 +0.2 +0.1 -0.0 (%)
- lt.c1.p0_2. L2 phases + volume: +2.3 +0.1 +0.1 -0.3 -0.1 +0.1 -0.1 +0.0 +0.4 +0.2 (%)
- lt.c1.p0_2. L3 hook per call: +2.7 +0.3 +0.1 +1.9 -0.0 +0.3 +0.4 +0.6 +0.4 +0.4 (%)

## Records per request and throughput

- lt.c1.p0_1.: L3 hook per call: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- lt.c1.p0_1.: L2 250 summaries (1 per request), 217 B per request; by (load tokens, save tokens): {(4096, 0): 250}
- lt.c1.p0_1.: concurrency 1, median throughput per round (req/s): L0 none 6.41, L0 again (A/A) 6.40, L2 phases + volume 6.40, L3 hook per call 6.37
- lt.c1.p0_2.: L3 hook per call: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- lt.c1.p0_2.: L2 250 summaries (1 per request), 217 B per request; by (load tokens, save tokens): {(4096, 0): 250}
- lt.c1.p0_2.: concurrency 1, median throughput per round (req/s): L0 none 6.45, L0 again (A/A) 6.40, L2 phases + volume 6.43, L3 hook per call 6.37
