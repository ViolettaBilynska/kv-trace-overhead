# Experiment A: all.c8.*  (6 processes: all.c8.p0_1., all.c8.p0_2., all.c8.p0_3., all.c8.p1_1., all.c8.p1_2., all.c8.p1_3.)

## Per process (overhead of end-to-end latency vs none in the same process, 95% bootstrap)

| Process | Level | n | TTFT ms | TPOT ms | E2E median ms | E2E mean ms | Overhead E2E median | Overhead TTFT | Throughput req/s (vs none) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all.c8.p0_1. | L0 none | 250 | 102.8 | 13.39 | 303.9 | 300.3 | baseline | baseline | 23.28 |
| all.c8.p0_1. | L0 again (A/A) | 250 | 102.6 | 13.40 | 303.4 | 297.7 | -0.2% [-0.3, -0.0] | -0.2% [-0.6, +0.3] | 23.31 (+0.1%) |
| all.c8.p0_1. | L2 phases + volume | 250 | 102.5 | 13.42 | 304.2 | 300.5 | +0.1% [-0.1, +0.2] | -0.3% [-0.6, +0.3] | 23.25 (-0.1%) |
| all.c8.p0_1. | L3 hook per call | 250 | 102.8 | 13.43 | 304.6 | 303.1 | +0.2% [+0.1, +0.4] | -0.0% [-0.5, +0.5] | 23.13 (-0.6%) |
| all.c8.p0_1. | L4 LMCache chunk keys | 250 | 103.2 | 13.42 | 304.6 | 299.7 | +0.2% [+0.0, +0.4] | +0.4% [-0.0, +1.0] | 23.21 (-0.3%) |
| all.c8.p0_1. | L2+L4 together | 250 | 103.4 | 13.41 | 304.7 | 299.3 | +0.3% [+0.1, +0.4] | +0.6% [+0.2, +1.1] | 23.21 (-0.3%) |
| all.c8.p0_1. | L3+L4 together | 250 | 103.1 | 13.42 | 304.6 | 300.6 | +0.2% [+0.1, +0.4] | +0.3% [-0.1, +0.8] | 23.22 (-0.2%) |
| all.c8.p0_2. | L0 none | 250 | 103.1 | 13.47 | 305.5 | 301.0 | baseline | baseline | 23.14 |
| all.c8.p0_2. | L0 again (A/A) | 250 | 102.8 | 13.48 | 305.0 | 299.3 | -0.2% [-0.4, +0.0] | -0.3% [-0.7, +0.2] | 23.17 (+0.1%) |
| all.c8.p0_2. | L2 phases + volume | 250 | 102.9 | 13.49 | 305.7 | 301.9 | +0.1% [-0.1, +0.3] | -0.1% [-0.6, +0.3] | 23.15 (+0.1%) |
| all.c8.p0_2. | L3 hook per call | 250 | 102.9 | 13.51 | 306.0 | 303.5 | +0.2% [-0.0, +0.4] | -0.1% [-0.6, +0.3] | 22.92 (-1.0%) |
| all.c8.p0_2. | L4 LMCache chunk keys | 250 | 103.4 | 13.48 | 305.7 | 300.1 | +0.0% [-0.1, +0.2] | +0.3% [-0.2, +0.8] | 23.17 (+0.1%) |
| all.c8.p0_2. | L2+L4 together | 250 | 103.2 | 13.47 | 305.5 | 300.2 | -0.0% [-0.2, +0.2] | +0.2% [-0.3, +0.6] | 23.16 (+0.1%) |
| all.c8.p0_2. | L3+L4 together | 250 | 103.4 | 13.51 | 306.2 | 302.8 | +0.2% [+0.0, +0.4] | +0.3% [-0.2, +0.7] | 23.15 (+0.0%) |
| all.c8.p0_3. | L0 none | 250 | 102.9 | 13.33 | 303.2 | 298.6 | baseline | baseline | 23.27 |
| all.c8.p0_3. | L0 again (A/A) | 250 | 102.9 | 13.33 | 302.9 | 297.2 | -0.1% [-0.3, +0.0] | -0.1% [-0.6, +0.3] | 23.31 (+0.2%) |
| all.c8.p0_3. | L2 phases + volume | 250 | 102.8 | 13.33 | 303.0 | 299.4 | -0.1% [-0.2, +0.1] | -0.1% [-0.6, +0.2] | 23.30 (+0.1%) |
| all.c8.p0_3. | L3 hook per call | 250 | 102.8 | 13.37 | 303.7 | 301.2 | +0.2% [-0.0, +0.3] | -0.1% [-0.6, +0.3] | 23.22 (-0.2%) |
| all.c8.p0_3. | L4 LMCache chunk keys | 250 | 103.3 | 13.33 | 303.4 | 299.1 | +0.0% [-0.1, +0.2] | +0.3% [-0.1, +0.8] | 23.24 (-0.1%) |
| all.c8.p0_3. | L2+L4 together | 250 | 103.5 | 13.34 | 304.0 | 298.7 | +0.2% [+0.1, +0.4] | +0.5% [+0.1, +0.9] | 23.24 (-0.1%) |
| all.c8.p0_3. | L3+L4 together | 250 | 103.5 | 13.35 | 304.1 | 300.3 | +0.3% [+0.1, +0.5] | +0.5% [+0.0, +1.0] | 23.23 (-0.2%) |
| all.c8.p1_1. | L1 phases (vLLM stats) | 250 | 103.1 | 13.40 | 304.6 | 299.0 | baseline | baseline | 23.20 |
| all.c8.p1_1. | L1 again (A/A) | 250 | 102.9 | 13.40 | 304.2 | 298.6 | -0.1% [-0.3, +0.0] | -0.2% [-0.6, +0.3] | 23.23 (+0.1%) |
| all.c8.p1_1. | L2+L4 on top of L1 | 250 | 103.5 | 13.41 | 305.0 | 301.4 | +0.1% [-0.0, +0.3] | +0.4% [-0.1, +0.8] | 23.16 (-0.2%) |
| all.c8.p1_1. | L3+L4 on top of L1 | 250 | 103.6 | 13.43 | 305.4 | 301.5 | +0.3% [+0.1, +0.5] | +0.4% [-0.0, +0.9] | 23.09 (-0.5%) |
| all.c8.p1_2. | L1 phases (vLLM stats) | 250 | 103.0 | 13.46 | 306.1 | 302.3 | baseline | baseline | 23.10 |
| all.c8.p1_2. | L1 again (A/A) | 250 | 103.0 | 13.47 | 305.8 | 305.0 | -0.1% [-0.4, +0.2] | -0.0% [-0.4, +0.5] | 23.13 (+0.1%) |
| all.c8.p1_2. | L2+L4 on top of L1 | 250 | 103.5 | 13.43 | 305.7 | 302.4 | -0.1% [-0.4, +0.1] | +0.5% [+0.1, +1.0] | 23.10 (+0.0%) |
| all.c8.p1_2. | L3+L4 on top of L1 | 250 | 103.7 | 13.47 | 306.0 | 302.9 | -0.0% [-0.3, +0.2] | +0.6% [+0.1, +1.1] | 23.08 (-0.1%) |
| all.c8.p1_3. | L1 phases (vLLM stats) | 250 | 102.8 | 13.37 | 303.6 | 298.3 | baseline | baseline | 23.23 |
| all.c8.p1_3. | L1 again (A/A) | 250 | 102.5 | 13.36 | 303.0 | 298.3 | -0.2% [-0.4, -0.0] | -0.4% [-0.7, +0.2] | 23.28 (+0.2%) |
| all.c8.p1_3. | L2+L4 on top of L1 | 250 | 103.2 | 13.38 | 304.0 | 301.4 | +0.1% [-0.1, +0.3] | +0.3% [-0.1, +0.8] | 23.17 (-0.2%) |
| all.c8.p1_3. | L3+L4 on top of L1 | 250 | 103.2 | 13.38 | 304.4 | 300.9 | +0.2% [+0.1, +0.4] | +0.4% [-0.1, +0.9] | 23.12 (-0.5%) |

## Across processes (L1 needs a separate process: vLLM stats are fixed when the engine starts)

- Noise floor, none in all.c8.p0_1. vs none in all.c8.p0_2.: E2E +0.5% [+0.3, +0.7]
- Noise floor, none in all.c8.p0_1. vs none in all.c8.p0_3.: E2E -0.2% [-0.4, -0.1]
- Noise floor, none in all.c8.p0_2. vs none in all.c8.p0_3.: E2E -0.7% [-0.9, -0.6]
- Plain processes, none (no vLLM stats): median E2E per process 303.9, 305.5, 303.2 ms; spread (max / min - 1) 0.8%
- Stats processes, none (= L1 alone): median E2E per process 304.6, 306.1, 303.6 ms; spread (max / min - 1) 0.8%
- Requests pooled (ignores the process-to-process spread, so its interval is too narrow): L1 E2E +0.1% [+0.0, +0.3]
- L1 alone vs plain none, mean of per-process medians (3 vs 3 processes): E2E +0.2%, TTFT +0.1%; per stats process vs the plain mean: +0.1%, +0.6%, -0.2%
- L1+L2+L4 together vs plain none, mean of per-process medians (3 vs 3 processes): E2E +0.2%, TTFT +0.5%; per stats process vs the plain mean: +0.3%, +0.5%, -0.1%
- L1+L3+L4 together vs plain none, mean of per-process medians (3 vs 3 processes): E2E +0.3%, TTFT +0.5%; per stats process vs the plain mean: +0.4%, +0.6%, +0.0%
  These compare different processes: read them against the spread between plain processes above.

## Drift over the run: median E2E per rep, relative to none in the same rep

- all.c8.p0_1. L0 again (A/A): -0.6 -0.0 -0.0 -0.8 -0.2 -0.2 +0.1 +0.2 -0.3 -0.1 (%)
- all.c8.p0_1. L2 phases + volume: -0.1 -0.4 +0.7 -0.2 -0.2 +0.2 -0.4 +0.8 +0.5 -0.1 (%)
- all.c8.p0_1. L3 hook per call: +0.7 -0.4 +1.3 -1.2 -0.1 +0.7 +0.5 +0.7 +0.6 -0.1 (%)
- all.c8.p0_1. L4 LMCache chunk keys: -0.3 -0.2 +0.9 -0.6 +0.5 +0.9 -0.1 +0.7 +0.5 -0.1 (%)
- all.c8.p0_1. L2+L4 together: -0.2 +0.1 +0.6 +0.1 +0.1 +0.4 +0.4 +0.7 +0.1 +0.3 (%)
- all.c8.p0_1. L3+L4 together: -0.4 -0.2 +1.1 -0.3 +0.3 +0.1 +0.6 +1.1 +0.0 +0.1 (%)
- all.c8.p0_2. L0 again (A/A): -1.0 -2.0 -0.4 -0.7 +0.1 +0.1 +0.1 +0.4 +0.5 +0.2 (%)
- all.c8.p0_2. L2 phases + volume: -0.5 -2.0 +1.7 -0.0 -0.3 +1.1 -0.2 +0.9 +0.3 -0.1 (%)
- all.c8.p0_2. L3 hook per call: -0.3 -1.9 +2.1 -0.5 -0.0 +2.5 +4.1 +0.4 +0.5 -0.1 (%)
- all.c8.p0_2. L4 LMCache chunk keys: -0.9 -1.7 +2.0 -0.6 +0.4 +0.5 -0.1 +0.6 +0.5 -0.2 (%)
- all.c8.p0_2. L2+L4 together: -0.9 -1.6 +0.9 -0.4 +0.4 -0.0 +0.0 +0.8 +0.3 -0.3 (%)
- all.c8.p0_2. L3+L4 together: -0.8 -0.1 +0.4 -0.2 +0.2 +0.0 +0.4 +1.3 +0.4 -0.0 (%)
- all.c8.p0_3. L0 again (A/A): -1.0 -0.0 -0.8 -0.6 -0.1 -0.0 +0.3 -0.0 +0.4 +0.1 (%)
- all.c8.p0_3. L2 phases + volume: -0.6 -0.4 -0.2 +0.2 -0.4 +0.2 +0.0 +0.4 +0.3 -0.4 (%)
- all.c8.p0_3. L3 hook per call: -0.1 -0.1 -0.2 -0.7 +0.4 +0.7 +0.6 +0.5 +0.6 -0.1 (%)
- all.c8.p0_3. L4 LMCache chunk keys: -1.3 -0.2 -0.1 -0.6 +0.4 +0.4 +0.2 +0.8 +0.4 -0.2 (%)
- all.c8.p0_3. L2+L4 together: -1.0 +0.4 +0.6 -0.2 +0.3 +0.5 +0.3 +0.7 +0.5 -0.3 (%)
- all.c8.p0_3. L3+L4 together: -0.9 +0.4 +1.7 -0.3 +0.3 +0.1 +0.9 +1.1 +0.5 +0.1 (%)
- all.c8.p1_1. L1 again (A/A): -1.0 -0.4 +0.4 -0.1 +0.1 -1.2 +0.4 +0.4 -0.0 -0.3 (%)
- all.c8.p1_1. L2+L4 on top of L1: -0.3 +0.1 +0.2 +0.3 +7.3 -0.8 +0.3 +0.1 +0.3 +0.1 (%)
- all.c8.p1_1. L3+L4 on top of L1: -0.4 +0.3 +0.8 -0.2 -0.1 -0.2 +1.0 +0.6 +0.5 -0.1 (%)
- all.c8.p1_2. L1 again (A/A): -1.2 -0.3 +0.5 +0.3 -0.4 -0.3 +4.3 +0.7 -0.6 +0.3 (%)
- all.c8.p1_2. L2+L4 on top of L1: -0.5 +0.5 +0.1 +0.4 -0.7 +0.0 -4.2 +1.5 +0.0 -0.2 (%)
- all.c8.p1_2. L3+L4 on top of L1: -0.2 +0.5 +0.3 +0.1 -0.3 +0.2 -3.0 +1.3 -2.9 +0.1 (%)
- all.c8.p1_3. L1 again (A/A): -2.0 -0.4 +0.1 +0.3 +0.1 -0.4 +0.6 +0.1 -0.3 -0.4 (%)
- all.c8.p1_3. L2+L4 on top of L1: -1.0 +0.3 +0.2 +0.6 +0.5 -0.2 +0.3 -0.0 +0.2 -0.4 (%)
- all.c8.p1_3. L3+L4 on top of L1: -1.0 +0.6 +0.1 +0.1 +0.6 -0.0 +0.9 +0.6 +0.2 -0.1 (%)

## Records per request and throughput

- all.c8.p0_1.: L3 hook per call: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p0_1.: L3+L4 together, L3 part: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p0_1.: L4 LMCache chunk keys: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_1.: L2+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_1.: L3+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_1.: L2: 250 summaries, 152 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p0_1.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p0_1.: concurrency 8, median throughput per round (req/s): L0 none 23.28, L0 again (A/A) 23.31, L2 phases + volume 23.25, L3 hook per call 23.13, L4 LMCache chunk keys 23.21, L2+L4 together 23.21, L3+L4 together 23.22
- all.c8.p0_2.: L3 hook per call: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p0_2.: L3+L4 together, L3 part: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p0_2.: L4 LMCache chunk keys: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_2.: L2+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_2.: L3+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_2.: L2: 250 summaries, 152 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p0_2.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p0_2.: concurrency 8, median throughput per round (req/s): L0 none 23.14, L0 again (A/A) 23.17, L2 phases + volume 23.15, L3 hook per call 22.92, L4 LMCache chunk keys 23.17, L2+L4 together 23.16, L3+L4 together 23.15
- all.c8.p0_3.: L3 hook per call: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p0_3.: L3+L4 together, L3 part: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p0_3.: L4 LMCache chunk keys: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_3.: L2+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_3.: L3+L4 together, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p0_3.: L2: 250 summaries, 152 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p0_3.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p0_3.: concurrency 8, median throughput per round (req/s): L0 none 23.27, L0 again (A/A) 23.31, L2 phases + volume 23.30, L3 hook per call 23.22, L4 LMCache chunk keys 23.24, L2+L4 together 23.24, L3+L4 together 23.23
- all.c8.p1_1.: L3+L4 on top of L1, L3 part: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p1_1.: L2+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p1_1.: L3+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p1_1.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p1_1.: concurrency 8, median throughput per round (req/s): L1 phases (vLLM stats) 23.20, L1 again (A/A) 23.23, L2+L4 on top of L1 23.16, L3+L4 on top of L1 23.09
- all.c8.p1_2.: L3+L4 on top of L1, L3 part: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p1_2.: L2+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p1_2.: L3+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p1_2.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p1_2.: concurrency 8, median throughput per round (req/s): L1 phases (vLLM stats) 23.10, L1 again (A/A) 23.13, L2+L4 on top of L1 23.10, L3+L4 on top of L1 23.08
- all.c8.p1_3.: L3+L4 on top of L1, L3 part: 1320 records for 250 requests = 5.3 per request; 1.2 KiB per request as compact JSON
- all.c8.p1_3.: L2+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p1_3.: L3+L4 on top of L1, L4 part: 500 records for 250 requests = 2.0 per request; 32.0 chunk keys and 1.2 KiB per request
- all.c8.p1_3.: L2 part of L2+L4: 250 summaries, 153 B per request as compact JSON; by (load tokens, save tokens): {(4096, 0): 250}
- all.c8.p1_3.: concurrency 8, median throughput per round (req/s): L1 phases (vLLM stats) 23.23, L1 again (A/A) 23.28, L2+L4 on top of L1 23.17, L3+L4 on top of L1 23.12

## Ranges over processes (point estimates vs none in the same process; intervals: lowest and highest bound)

| Level | Processes | E2E median overhead | 95% bounds | TTFT overhead | 95% bounds |
| --- | --- | --- | --- | --- | --- |
| L0 again (A/A) | 3 | -0.2% to -0.1% | -0.3% to +0.0% | -0.3% to -0.1% | -0.8% to +0.4% |
| L1 again (A/A) | 3 | -0.2% to -0.1% | -0.4% to +0.2% | -0.4% to -0.0% | -0.7% to +0.5% |
| L2 phases + volume | 3 | -0.1% to +0.1% | -0.2% to +0.3% | -0.3% to -0.1% | -0.6% to +0.4% |
| L3 hook per call | 3 | +0.2% to +0.2% | -0.0% to +0.4% | -0.1% to -0.0% | -0.6% to +0.5% |
| L4 LMCache chunk keys | 3 | +0.0% to +0.2% | -0.1% to +0.4% | +0.3% to +0.4% | -0.2% to +0.9% |
| L2+L4 together | 3 | -0.0% to +0.3% | -0.2% to +0.4% | +0.2% to +0.6% | -0.3% to +1.1% |
| L3+L4 together | 3 | +0.2% to +0.3% | +0.0% to +0.5% | +0.3% to +0.5% | -0.1% to +0.9% |
| L2+L4 on top of L1 | 3 | -0.1% to +0.1% | -0.4% to +0.3% | +0.3% to +0.5% | -0.1% to +1.0% |
| L3+L4 on top of L1 | 3 | -0.0% to +0.3% | -0.3% to +0.5% | +0.4% to +0.6% | -0.1% to +1.1% |

Additivity (same process):

- all.c8.p0_1. L2+L4 together +0.3% vs sum of its parts measured alone (L2 phases + volume +0.1%, L4 LMCache chunk keys +0.2%) = +0.4%
- all.c8.p0_1. L3+L4 together +0.2% vs sum of its parts measured alone (L3 hook per call +0.2%, L4 LMCache chunk keys +0.2%) = +0.5%
- all.c8.p0_2. L2+L4 together -0.0% vs sum of its parts measured alone (L2 phases + volume +0.1%, L4 LMCache chunk keys +0.0%) = +0.1%
- all.c8.p0_2. L3+L4 together +0.2% vs sum of its parts measured alone (L3 hook per call +0.2%, L4 LMCache chunk keys +0.0%) = +0.2%
- all.c8.p0_3. L2+L4 together +0.2% vs sum of its parts measured alone (L2 phases + volume -0.1%, L4 LMCache chunk keys +0.0%) = -0.0%
- all.c8.p0_3. L3+L4 together +0.3% vs sum of its parts measured alone (L3 hook per call +0.2%, L4 LMCache chunk keys +0.0%) = +0.2%
