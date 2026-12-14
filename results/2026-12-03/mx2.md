# Experiment B: mx2.*  (recorded run mx2.orig., 200 requests)

| Run | Replay uses | TTFT median / p90 ms | Throughput req/s | Prompt tokens not recomputed | Requests with a load | KV loaded GiB | KV stored GiB | Peak GPU-memory traffic GB/s | TTFT error per request (median) | Load / no-load matches | Traffic profile error, 100 ms / 1 s bins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig | recorded run | 51.4 / 439 | 4.51 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | reference | reference | reference |
| full#1 | same workload again (A/A) | 51.0 / 440 | 4.54 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0.4% (p90 2.0%) | 200 of 200 | 112% / 8% |
| full#2 | same workload again (A/A) | 51.7 / 441 | 4.54 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0.7% (p90 2.5%) | 200 of 200 | 125% / 9% |
| B3#1 | lengths + chunk hash chain from the prompts | 51.1 / 436 | 4.53 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0.4% (p90 1.4%) | 200 of 200 | 80% / 8% |
| B3#2 | lengths + chunk hash chain from the prompts | 51.1 / 439 | 4.52 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0.3% (p90 1.7%) | 200 of 200 | 53% / 8% |
| B3L4#1 | lengths + chunk keys recorded by L4 | 51.5 / 442 | 4.51 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0.3% (p90 1.5%) | 200 of 200 | 44% / 1% |
| B3L4#2 | lengths + chunk keys recorded by L4 | 51.2 / 439 | 4.50 | 60.6% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0.4% (p90 1.2%) | 200 of 200 | 120% / 14% |

Range over repeated runs of the same replay:

- full (2 runs): TTFT median 51.0 to 51.7 ms; not recomputed 60.6% to 60.6%; requests with a load 38 to 38; KV loaded 2.66 to 2.66 GiB; KV stored 6.07 to 6.07 GiB; TTFT error median 0.4% to 0.7%; profile error 1 s 8% to 9%
- B3 (2 runs): TTFT median 51.1 to 51.1 ms; not recomputed 60.6% to 60.6%; requests with a load 38 to 38; KV loaded 2.66 to 2.66 GiB; KV stored 6.07 to 6.07 GiB; TTFT error median 0.3% to 0.4%; profile error 1 s 8% to 8%
- B3L4 (2 runs): TTFT median 51.2 to 51.5 ms; not recomputed 60.6% to 60.6%; requests with a load 38 to 38; KV loaded 2.66 to 2.66 GiB; KV stored 6.07 to 6.07 GiB; TTFT error median 0.3% to 0.4%; profile error 1 s 1% to 14%

KV loaded and stored are derived from the connector hook's token counts (loads: tokens x 28 KiB; stores: full 256-token chunks x 7,340,032 B), not measured copy sizes. Peak traffic is the largest 100 ms bin of those bytes, placed at the start time of each connector call: a proxy, not a measured bandwidth.

Traffic profile error: sum over bins of |replay - recorded| bytes, divided by the recorded total (0% = same traffic at the same times; bins aligned at each run's first transfer). The A/A row (full) is the floor: two runs of the same workload never move KV at exactly the same moments.

## Chunk keys recorded by L4 vs the prompts (mx2.orig., PYTHONHASHSEED=None)

- Requests with an L4 lookup record: 200 of 200; more than one lookup: 0; chain covers all full chunks of the prompt: 200 of 200
- L4 keys vs keys computed from the prompt tokens, chunk by chunk (2400 chunks, length differences 0): 876 distinct L4 keys, 876 distinct prompt keys; L4 keys with more than one prompt key: 0; prompt keys with more than one L4 key: 0
- Store / retrieve keys that equal the request's lookup key for the same token range: 1277 of 1277
- L4 store / retrieve records whose request id is not a request of the run: 0

## Sharing structure of each replay vs the recorded run (L4 keys, request by request, chunk by chunk)

| Run | Requests with a chain | Chunks compared | Replay keys with more than one recorded key | Recorded keys with more than one replay key | Distinct keys replay / recorded | Keys equal to the recorded run's |
| --- | --- | --- | --- | --- | --- | --- |
| mx2.B3.1. | 200 of 200 | 2400 | 0 | 0 | 876 / 876 | 0 of 2400 |
| mx2.B3.2. | 200 of 200 | 2400 | 0 | 0 | 876 / 876 | 0 of 2400 |
| mx2.B3L4.1. | 200 of 200 | 2400 | 0 | 0 | 876 / 876 | 0 of 2400 |
| mx2.B3L4.2. | 200 of 200 | 2400 | 0 | 0 | 876 / 876 | 0 of 2400 |
| mx2.full.1. | 200 of 200 | 2400 | 0 | 0 | 876 / 876 | 0 of 2400 |
| mx2.full.2. | 200 of 200 | 2400 | 0 | 0 | 876 / 876 | 0 of 2400 |

A replay with the recorded sharing structure has 0 in both 'more than one' columns and the same number of distinct keys. Equal keys across processes need the same prompt tokens and the same NONE_HASH (PYTHONHASHSEED).
