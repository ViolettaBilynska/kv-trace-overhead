# Experiment A: all.c1.*  (6 processes: all.c1.p0_1., all.c1.p0_2., all.c1.p0_3., all.c1.p1_1., all.c1.p1_2., all.c1.p1_3.)

## Per process (overhead of end-to-end latency vs none in the same process, 95% bootstrap)

| Process | Level | n | TTFT ms | TPOT ms | E2E median ms | E2E mean ms | Overhead E2E median | Overhead TTFT | Throughput req/s (vs none) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all.c1.p0_1. | L0 none | 250 | 38.1 | 7.88 | 156.6 | 157.0 | baseline | baseline | 6.38 |
| all.c1.p0_1. | L0 again (A/A) | 250 | 38.1 | 7.88 | 156.5 | 157.2 | -0.0% [-0.1, +0.0] | +0.0% [-0.1, +0.1] | 6.36 (-0.3%) |
| all.c1.p0_1. | L2 phases + volume | 250 | 38.1 | 7.89 | 156.7 | 157.4 | +0.0% [-0.0, +0.1] | +0.1% [-0.0, +0.2] | 6.35 (-0.5%) |
| all.c1.p0_1. | L3 hook per call | 250 | 38.2 | 7.90 | 156.9 | 157.4 | +0.2% [+0.1, +0.3] | +0.2% [+0.1, +0.3] | 6.36 (-0.3%) |
| all.c1.p0_1. | L4 LMCache chunk keys | 250 | 38.2 | 7.88 | 156.6 | 157.2 | +0.0% [-0.0, +0.1] | +0.4% [+0.3, +0.5] | 6.37 (-0.2%) |
| all.c1.p0_1. | L2+L4 together | 250 | 38.2 | 7.88 | 156.6 | 157.3 | +0.0% [-0.1, +0.1] | +0.4% [+0.3, +0.5] | 6.38 (-0.1%) |
| all.c1.p0_1. | L3+L4 together | 250 | 38.3 | 7.90 | 157.1 | 157.5 | +0.3% [+0.2, +0.4] | +0.5% [+0.3, +0.5] | 6.35 (-0.5%) |
| all.c1.p0_2. | L0 none | 250 | 37.9 | 7.83 | 155.5 | 155.8 | baseline | baseline | 6.43 |
| all.c1.p0_2. | L0 again (A/A) | 250 | 38.0 | 7.82 | 155.5 | 156.0 | +0.0% [-0.1, +0.1] | +0.1% [-0.0, +0.2] | 6.41 (-0.3%) |
| all.c1.p0_2. | L2 phases + volume | 250 | 37.9 | 7.83 | 155.6 | 155.9 | +0.1% [+0.0, +0.2] | +0.1% [-0.0, +0.2] | 6.42 (-0.1%) |
| all.c1.p0_2. | L3 hook per call | 250 | 38.0 | 7.85 | 155.8 | 156.2 | +0.2% [+0.2, +0.3] | +0.1% [+0.0, +0.2] | 6.40 (-0.4%) |
| all.c1.p0_2. | L4 LMCache chunk keys | 250 | 38.1 | 7.83 | 155.6 | 156.3 | +0.1% [+0.0, +0.2] | +0.4% [+0.3, +0.5] | 6.39 (-0.5%) |
| all.c1.p0_2. | L2+L4 together | 250 | 38.1 | 7.84 | 155.7 | 156.4 | +0.2% [+0.1, +0.3] | +0.4% [+0.3, +0.5] | 6.40 (-0.4%) |
| all.c1.p0_2. | L3+L4 together | 250 | 38.1 | 7.85 | 156.0 | 156.4 | +0.4% [+0.3, +0.4] | +0.4% [+0.3, +0.5] | 6.40 (-0.4%) |
| all.c1.p0_3. | L0 none | 250 | 37.8 | 7.78 | 154.7 | 155.2 | baseline | baseline | 6.45 |
| all.c1.p0_3. | L0 again (A/A) | 250 | 37.8 | 7.78 | 154.7 | 155.5 | -0.0% [-0.1, +0.1] | +0.0% [-0.1, +0.1] | 6.43 (-0.3%) |
| all.c1.p0_3. | L2 phases + volume | 250 | 37.8 | 7.79 | 154.8 | 155.3 | +0.1% [-0.0, +0.2] | +0.0% [-0.1, +0.1] | 6.45 (+0.0%) |
| all.c1.p0_3. | L3 hook per call | 250 | 37.8 | 7.80 | 155.1 | 155.5 | +0.2% [+0.1, +0.3] | +0.0% [-0.1, +0.1] | 6.44 (-0.2%) |
| all.c1.p0_3. | L4 LMCache chunk keys | 250 | 38.0 | 7.78 | 154.9 | 155.5 | +0.1% [+0.0, +0.2] | +0.4% [+0.2, +0.5] | 6.44 (-0.1%) |
| all.c1.p0_3. | L2+L4 together | 250 | 38.0 | 7.79 | 154.9 | 155.8 | +0.1% [+0.0, +0.2] | +0.4% [+0.3, +0.5] | 6.43 (-0.3%) |
| all.c1.p0_3. | L3+L4 together | 250 | 38.0 | 7.80 | 155.1 | 156.0 | +0.3% [+0.2, +0.4] | +0.4% [+0.3, +0.5] | 6.41 (-0.6%) |
| all.c1.p1_1. | L1 phases (vLLM stats) | 250 | 38.2 | 7.88 | 156.5 | 157.1 | baseline | baseline | 6.37 |
| all.c1.p1_1. | L1 again (A/A) | 250 | 38.2 | 7.88 | 156.6 | 157.2 | +0.1% [-0.1, +0.2] | +0.0% [-0.1, +0.2] | 6.36 (-0.2%) |
| all.c1.p1_1. | L2+L4 on top of L1 | 250 | 38.3 | 7.88 | 156.6 | 157.1 | +0.1% [-0.0, +0.2] | +0.3% [+0.2, +0.4] | 6.38 (+0.0%) |
| all.c1.p1_1. | L3+L4 on top of L1 | 250 | 38.3 | 7.90 | 156.9 | 157.6 | +0.3% [+0.2, +0.4] | +0.4% [+0.3, +0.6] | 6.35 (-0.4%) |
| all.c1.p1_2. | L1 phases (vLLM stats) | 250 | 37.8 | 7.89 | 156.4 | 156.8 | baseline | baseline | 6.39 |
| all.c1.p1_2. | L1 again (A/A) | 250 | 37.8 | 7.89 | 156.3 | 157.1 | -0.1% [-0.1, +0.0] | -0.0% [-0.1, +0.1] | 6.36 (-0.4%) |
| all.c1.p1_2. | L2+L4 on top of L1 | 250 | 38.0 | 7.90 | 156.6 | 157.0 | +0.2% [+0.1, +0.2] | +0.3% [+0.2, +0.4] | 6.38 (-0.2%) |
| all.c1.p1_2. | L3+L4 on top of L1 | 250 | 38.0 | 7.92 | 157.0 | 157.7 | +0.4% [+0.3, +0.5] | +0.4% [+0.3, +0.5] | 6.34 (-0.8%) |
| all.c1.p1_3. | L1 phases (vLLM stats) | 250 | 38.0 | 7.83 | 155.6 | 155.9 | baseline | baseline | 6.42 |
| all.c1.p1_3. | L1 again (A/A) | 250 | 38.0 | 7.83 | 155.7 | 156.3 | +0.1% [-0.0, +0.1] | -0.0% [-0.1, +0.1] | 6.40 (-0.3%) |
| all.c1.p1_3. | L2+L4 on top of L1 | 250 | 38.1 | 7.84 | 155.9 | 156.2 | +0.2% [+0.1, +0.3] | +0.3% [+0.3, +0.4] | 6.41 (-0.2%) |
| all.c1.p1_3. | L3+L4 on top of L1 | 250 | 38.1 | 7.85 | 156.1 | 156.9 | +0.4% [+0.3, +0.5] | +0.4% [+0.3, +0.5] | 6.37 (-0.8%) |

## Across processes (L1 needs a separate process: vLLM stats are fixed when the engine starts)

- Noise floor, none in all.c1.p0_1. vs none in all.c1.p0_2.: E2E -0.7% [-0.8, -0.6]
- Noise floor, none in all.c1.p0_1. vs none in all.c1.p0_3.: E2E -1.2% [-1.3, -1.1]
- Noise floor, none in all.c1.p0_2. vs none in all.c1.p0_3.: E2E -0.5% [-0.6, -0.4]
- Plain processes, none (no vLLM stats): median E2E per process 156.6, 155.5, 154.7 ms; spread (max / min - 1) 1.2%
- Stats processes, none (= L1 alone): median E2E per process 156.5, 156.4, 155.6 ms; spread (max / min - 1) 0.6%
- Requests pooled (ignores the process-to-process spread, so its interval is too narrow): L1 E2E +0.4% [+0.3, +0.4]
- L1 alone vs plain none, mean of per-process medians (3 vs 3 processes): E2E +0.4%, TTFT +0.1%; per stats process vs the plain mean: +0.6%, +0.5%, -0.0%
- L1+L2+L4 together vs plain none, mean of per-process medians (3 vs 3 processes): E2E +0.5%, TTFT +0.5%; per stats process vs the plain mean: +0.7%, +0.7%, +0.2%
- L1+L3+L4 together vs plain none, mean of per-process medians (3 vs 3 processes): E2E +0.7%, TTFT +0.5%; per stats process vs the plain mean: +0.9%, +0.9%, +0.4%
  These compare different processes: read them against the spread between plain processes above.

## Drift over the run: median E2E per rep, relative to none in the same rep

- all.c1.p0_1. L0 again (A/A): -0.0 -0.2 -0.1 -0.1 -0.1 +0.2 -0.0 +0.1 +0.0 -0.1 (%)
- all.c1.p0_1. L2 phases + volume: +0.2 +0.1 +0.0 -0.2 -0.1 +0.2 -0.3 +0.6 -0.1 +0.1 (%)
- all.c1.p0_1. L3 hook per call: +0.3 -0.1 -0.0 +0.4 -0.0 +0.4 -0.0 +0.7 +0.4 +0.1 (%)
- all.c1.p0_1. L4 LMCache chunk keys: -0.0 -0.0 -0.1 -0.1 -0.1 +0.3 -0.3 +0.5 +0.1 +0.2 (%)
- all.c1.p0_1. L2+L4 together: +0.1 -0.1 -0.2 -0.1 +0.0 +0.2 -0.2 +0.3 -0.0 +0.2 (%)
- all.c1.p0_1. L3+L4 together: +0.4 +0.1 +0.2 +0.3 +0.2 +0.7 +0.2 +0.3 +0.3 +0.2 (%)
- all.c1.p0_2. L0 again (A/A): +0.0 +0.0 +0.1 -0.2 -0.1 +0.1 -0.2 +0.3 -0.1 +0.1 (%)
- all.c1.p0_2. L2 phases + volume: -0.0 +0.1 +0.1 -0.1 +0.2 +0.3 -0.0 +0.2 -0.0 +0.0 (%)
- all.c1.p0_2. L3 hook per call: +0.1 +0.4 +0.4 +0.3 +0.3 +0.3 +0.0 +0.4 +0.1 +0.1 (%)
- all.c1.p0_2. L4 LMCache chunk keys: +0.1 +0.3 +0.1 +0.0 +0.1 +0.3 -0.1 +0.4 +0.1 -0.1 (%)
- all.c1.p0_2. L2+L4 together: +0.2 +0.2 +0.1 +0.2 +0.3 +0.5 -0.1 +0.3 +0.2 -0.1 (%)
- all.c1.p0_2. L3+L4 together: +0.0 +0.4 +0.5 +0.3 +0.4 +0.7 +0.1 +0.4 +0.3 +0.3 (%)
- all.c1.p0_3. L0 again (A/A): +0.1 -0.2 -0.0 +0.2 -0.1 -0.1 -0.0 +0.0 -0.0 +0.0 (%)
- all.c1.p0_3. L2 phases + volume: -0.0 -0.1 +0.0 +0.2 +0.3 +0.1 +0.0 +0.1 +0.1 -0.0 (%)
- all.c1.p0_3. L3 hook per call: +0.3 -0.0 +0.1 +0.3 +0.2 +0.7 +0.1 +0.1 +0.3 +0.3 (%)
- all.c1.p0_3. L4 LMCache chunk keys: +0.2 -0.2 -0.0 -0.0 +0.2 +0.4 +0.2 -0.1 +0.3 +0.2 (%)
- all.c1.p0_3. L2+L4 together: +0.2 -0.1 -0.1 +0.2 +0.1 -0.0 +0.1 -0.0 +0.4 +0.2 (%)
- all.c1.p0_3. L3+L4 together: +0.5 +0.1 +0.1 +0.3 +0.1 +0.5 +0.2 +0.2 +0.3 +0.4 (%)
- all.c1.p1_1. L1 again (A/A): +0.1 +0.2 +0.0 +0.2 +0.1 -0.1 -0.0 +0.1 +0.0 -0.1 (%)
- all.c1.p1_1. L2+L4 on top of L1: +0.1 +0.2 -0.1 +0.2 +0.3 +0.1 -0.2 +0.2 +0.2 -0.1 (%)
- all.c1.p1_1. L3+L4 on top of L1: +0.0 +0.3 +0.4 +0.4 +0.3 +0.6 +0.1 +0.5 +0.3 +0.1 (%)
- all.c1.p1_2. L1 again (A/A): +0.1 -0.5 -0.1 -0.1 -0.1 -0.0 -0.1 -0.1 +0.0 -0.1 (%)
- all.c1.p1_2. L2+L4 on top of L1: +0.2 -0.3 +0.1 +0.2 +0.1 +0.2 +0.0 +0.2 +0.1 +0.3 (%)
- all.c1.p1_2. L3+L4 on top of L1: +0.5 -0.1 +0.3 +0.5 +0.4 +0.4 +0.1 +0.6 +0.5 +0.4 (%)
- all.c1.p1_3. L1 again (A/A): +0.1 +0.1 +0.2 -0.0 -0.1 +0.1 -0.1 +0.2 +0.1 +0.0 (%)
- all.c1.p1_3. L2+L4 on top of L1: +0.3 +0.2 +0.3 +0.1 +0.2 +0.2 +0.2 +0.3 +0.2 +0.1 (%)
- all.c1.p1_3. L3+L4 on top of L1: +0.3 +0.1 +0.5 +0.5 +0.3 +0.2 +0.2 +0.5 +0.4 +0.3 (%)

## Records per request and throughput

- all.c1.p0_1.: L3 hook per call: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- all.c1.p0_1.: L3+L4 together, L3 part: 8250 records for 250 requests = 33.0 per request; 5.4 KiB per request as compact JSON
- all.c1.p0_1.: L4 LMCache chunk keys: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_1.: L2+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_1.: L3+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_1.: L2: 250 summaries, 152 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p0_1.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p0_1.: concurrency 1, median throughput per round (req/s): L0 none 6.38, L0 again (A/A) 6.36, L2 phases + volume 6.35, L3 hook per call 6.36, L4 LMCache chunk keys 6.37, L2+L4 together 6.38, L3+L4 together 6.35
- all.c1.p0_2.: L3 hook per call: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- all.c1.p0_2.: L3+L4 together, L3 part: 8250 records for 250 requests = 33.0 per request; 5.4 KiB per request as compact JSON
- all.c1.p0_2.: L4 LMCache chunk keys: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_2.: L2+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_2.: L3+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_2.: L2: 250 summaries, 152 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p0_2.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p0_2.: concurrency 1, median throughput per round (req/s): L0 none 6.43, L0 again (A/A) 6.41, L2 phases + volume 6.42, L3 hook per call 6.40, L4 LMCache chunk keys 6.39, L2+L4 together 6.40, L3+L4 together 6.40
- all.c1.p0_3.: L3 hook per call: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- all.c1.p0_3.: L3+L4 together, L3 part: 8250 records for 250 requests = 33.0 per request; 5.4 KiB per request as compact JSON
- all.c1.p0_3.: L4 LMCache chunk keys: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_3.: L2+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_3.: L3+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p0_3.: L2: 250 summaries, 152 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p0_3.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p0_3.: concurrency 1, median throughput per round (req/s): L0 none 6.45, L0 again (A/A) 6.43, L2 phases + volume 6.45, L3 hook per call 6.44, L4 LMCache chunk keys 6.44, L2+L4 together 6.43, L3+L4 together 6.41
- all.c1.p1_1.: L3+L4 on top of L1, L3 part: 8250 records for 250 requests = 33.0 per request; 5.4 KiB per request as compact JSON
- all.c1.p1_1.: L2+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p1_1.: L3+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p1_1.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p1_1.: concurrency 1, median throughput per round (req/s): L1 phases (vLLM stats) 6.37, L1 again (A/A) 6.36, L2+L4 on top of L1 6.38, L3+L4 on top of L1 6.35
- all.c1.p1_2.: L3+L4 on top of L1, L3 part: 8250 records for 250 requests = 33.0 per request; 5.4 KiB per request as compact JSON
- all.c1.p1_2.: L2+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p1_2.: L3+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p1_2.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p1_2.: concurrency 1, median throughput per round (req/s): L1 phases (vLLM stats) 6.39, L1 again (A/A) 6.36, L2+L4 on top of L1 6.38, L3+L4 on top of L1 6.34
- all.c1.p1_3.: L3+L4 on top of L1, L3 part: 8250 records for 250 requests = 33.0 per request; 5.4 KiB per request as compact JSON
- all.c1.p1_3.: L2+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p1_3.: L3+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c1.p1_3.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c1.p1_3.: concurrency 1, median throughput per round (req/s): L1 phases (vLLM stats) 6.42, L1 again (A/A) 6.40, L2+L4 on top of L1 6.41, L3+L4 on top of L1 6.37

## Ranges over processes (point estimates vs none in the same process; intervals: lowest and highest bound)

| Level | Processes | E2E median overhead | 95% bounds | TTFT overhead | 95% bounds |
| --- | --- | --- | --- | --- | --- |
| L0 again (A/A) | 3 | -0.0% to +0.0% | -0.1% to +0.1% | +0.0% to +0.1% | -0.1% to +0.2% |
| L1 again (A/A) | 3 | -0.1% to +0.1% | -0.1% to +0.2% | -0.0% to +0.0% | -0.1% to +0.2% |
| L2 phases + volume | 3 | +0.0% to +0.1% | -0.1% to +0.2% | +0.0% to +0.1% | -0.1% to +0.2% |
| L3 hook per call | 3 | +0.2% to +0.2% | +0.1% to +0.3% | +0.0% to +0.2% | -0.1% to +0.3% |
| L4 LMCache chunk keys | 3 | +0.0% to +0.1% | -0.0% to +0.2% | +0.4% to +0.4% | +0.2% to +0.5% |
| L2+L4 together | 3 | +0.0% to +0.2% | -0.1% to +0.3% | +0.4% to +0.4% | +0.3% to +0.5% |
| L3+L4 together | 3 | +0.3% to +0.4% | +0.2% to +0.4% | +0.4% to +0.5% | +0.3% to +0.6% |
| L2+L4 on top of L1 | 3 | +0.1% to +0.2% | -0.0% to +0.3% | +0.3% to +0.3% | +0.2% to +0.4% |
| L3+L4 on top of L1 | 3 | +0.3% to +0.4% | +0.2% to +0.5% | +0.4% to +0.4% | +0.3% to +0.6% |

Additivity (same process):

- all.c1.p0_1. L2+L4 together +0.0% vs sum of its parts measured alone (L2 phases + volume +0.0%, L4 LMCache chunk keys +0.0%) = +0.1%
- all.c1.p0_1. L3+L4 together +0.3% vs sum of its parts measured alone (L3 hook per call +0.2%, L4 LMCache chunk keys +0.0%) = +0.2%
- all.c1.p0_2. L2+L4 together +0.2% vs sum of its parts measured alone (L2 phases + volume +0.1%, L4 LMCache chunk keys +0.1%) = +0.2%
- all.c1.p0_2. L3+L4 together +0.4% vs sum of its parts measured alone (L3 hook per call +0.2%, L4 LMCache chunk keys +0.1%) = +0.3%
- all.c1.p0_3. L2+L4 together +0.1% vs sum of its parts measured alone (L2 phases + volume +0.1%, L4 LMCache chunk keys +0.1%) = +0.2%
- all.c1.p0_3. L3+L4 together +0.3% vs sum of its parts measured alone (L3 hook per call +0.2%, L4 LMCache chunk keys +0.1%) = +0.3%
