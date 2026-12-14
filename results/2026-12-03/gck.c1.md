# Experiment A: gck.c1.*  (1 processes: gck.c1.p0_1.)

## Per process (overhead of end-to-end latency vs none in the same process, 95% bootstrap)

| Process | Level | n | TTFT ms | TPOT ms | E2E median ms | E2E mean ms | Overhead E2E median | Overhead TTFT | Throughput req/s (vs none) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gck.c1.p0_1. | L0 none | 250 | 38.3 | 7.87 | 156.8 | 156.9 | baseline | baseline | 6.37 |
| gck.c1.p0_1. | L0 again (A/A) | 250 | 38.3 | 7.87 | 156.6 | 197.8 | -0.1% [-0.2, +0.1] | -0.2% [-0.4, +0.2] | 6.37 (-0.0%) |
| gck.c1.p0_1. | L2 phases + volume | 250 | 39.0 | 7.90 | 157.3 | 175.3 | +0.4% [+0.1, +0.5] | +1.8% [+0.2, +2.7] | 6.34 (-0.5%) |
| gck.c1.p0_1. | L3 hook per call | 250 | 40.6 | 8.06 | 161.7 | 273.0 | +3.1% [+2.8, +3.4] | +5.9% [+5.3, +6.5] | 5.12 (-19.6%) |
| gck.c1.p0_1. | L3, records as strings | 250 | 40.6 | 8.08 | 162.0 | 161.6 | +3.3% [+3.1, +3.6] | +5.9% [+5.4, +6.4] | 6.15 (-3.5%) |
| gck.c1.p0_1. | L5 Kineto | 250 | 57.1 | 15.09 | 284.3 | 306.6 | +81.4% [+80.0, +82.5] | +48.8% [+47.6, +50.0] | 3.49 (-45.2%) |
| gck.c1.p0_1. | L6 Kineto + host ET | 250 | 131.7 | 48.16 | 855.2 | 862.8 | +445.6% [+444.1, +447.4] | +243.4% [+242.4, +244.5] | 1.17 (-81.6%) |

## Across processes (L1 needs a separate process: vLLM stats are fixed when the engine starts)


## Drift over the run: median E2E per rep, relative to none in the same rep

- gck.c1.p0_1. L0 again (A/A): +0.3 -0.3 -0.2 -0.3 -0.2 +3.7 -0.1 +0.2 -0.4 -0.2 (%)
- gck.c1.p0_1. L2 phases + volume: +0.2 +2.0 +0.5 -0.2 -0.0 +3.8 +0.2 +3.8 -0.4 -0.1 (%)
- gck.c1.p0_1. L3 hook per call: +0.5 +2.3 +5.4 +3.3 +2.1 +4.3 +0.4 +4.2 +3.7 +3.9 (%)
- gck.c1.p0_1. L3, records as strings: +0.5 +2.6 +4.7 +3.7 +0.1 +4.4 +0.5 +4.3 +3.9 +4.1 (%)
- gck.c1.p0_1. L5 Kineto: +88.3 +73.7 +84.7 +79.0 +84.7 +72.5 +72.6 +75.7 +85.0 +85.6 (%)
- gck.c1.p0_1. L6 Kineto + host ET: +452.3 +437.1 +446.5 +445.3 +436.2 +448.4 +484.4 +442.6 +443.6 +444.5 (%)

## Python garbage collection per level (--gc-log)

| Process | Level | Gen-2 collections | Gen-2 pause ms (median / max) | All GC ms per request |
| --- | --- | --- | --- | --- |
| gck.c1.p0_1. | L0 none | 0 | none | 0.00 |
| gck.c1.p0_1. | L0 again (A/A) | 0 | none | 37.41 |
| gck.c1.p0_1. | L2 phases + volume | 0 | none | 16.09 |
| gck.c1.p0_1. | L3 hook per call | 0 | none | 101.84 |
| gck.c1.p0_1. | L3, records as strings | 0 | none | 0.01 |
| gck.c1.p0_1. | L5 Kineto | 0 | none | 21.07 |
| gck.c1.p0_1. | L6 Kineto + host ET | 0 | none | 0.00 |

## Records per request and throughput

- gck.c1.p0_1.: L3 hook per call: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- gck.c1.p0_1.: L3, records as strings: 8250 records for 250 requests = 33.0 per request; 5.3 KiB per request as compact JSON
- gck.c1.p0_1.: L2 250 summaries (1 per request), 218 B per request; by (load tokens, save tokens): {(4096, 0): 250}
- gck.c1.p0_1.: L5 Kineto trace per request: device 20998 KiB
- gck.c1.p0_1.: L6 Kineto + host ET trace per request: host 39915 KiB + device 21255 KiB
- gck.c1.p0_1.: concurrency 1, median throughput per round (req/s): L0 none 6.37, L0 again (A/A) 6.37, L2 phases + volume 6.34, L3 hook per call 5.12, L3, records as strings 6.15, L5 Kineto 3.49, L6 Kineto + host ET 1.17
