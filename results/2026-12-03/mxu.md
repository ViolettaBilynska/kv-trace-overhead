# Experiment B: mxu.*  (recorded run mxu.orig., 200 requests)

| Run | Replay uses | TTFT median / p90 ms | Throughput req/s | Prompt tokens not recomputed | Requests with a load | KV loaded GiB | KV stored GiB | Peak GPU-memory traffic GB/s | TTFT error per request (median) | Load / no-load matches | Traffic profile error, 100 ms / 1 s bins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig | recorded run | 73.5 / 453 | 4.31 | 60.6% | 38 of 200 | 2.72 | 6.67 | 2.3 | reference | reference | reference |
| full | same workload again (A/A) | 73.6 / 454 | 4.30 | 60.6% | 38 of 200 | 2.72 | 6.67 | 2.3 | 0.3% (p90 1.6%) | 200 of 200 | 81% / 7% |
| B3 | lengths + chunk hash chain from the prompts | 81.8 / 456 | 4.15 | 58.9% | 38 of 200 | 2.72 | 6.67 | 2.3 | 1.6% (p90 39.4%) | 200 of 200 | 145% / 33% |
| B3L4 | lengths + chunk keys recorded by L4 | 81.9 / 453 | 4.18 | 58.9% | 38 of 200 | 2.72 | 6.67 | 2.3 | 1.6% (p90 40.9%) | 200 of 200 | 154% / 31% |

KV loaded and stored are derived from the connector hook's token counts (loads: tokens x 28 KiB; stores: full 256-token chunks x 7,340,032 B), not measured copy sizes. Peak traffic is the largest 100 ms bin of those bytes, placed at the start time of each connector call: a proxy, not a measured bandwidth.

Traffic profile error: sum over bins of |replay - recorded| bytes, divided by the recorded total (0% = same traffic at the same times; bins aligned at each run's first transfer). The A/A row (full) is the floor: two runs of the same workload never move KV at exactly the same moments.

## Chunk keys recorded by L4 vs the prompts (mxu.orig., PYTHONHASHSEED=None)

- Requests with an L4 lookup record: 200 of 200; more than one lookup: 0; chain covers all full chunks of the prompt: 200 of 200
- L4 keys vs keys computed from the prompt tokens, chunk by chunk (2516 chunks, length differences 0): 976 distinct L4 keys, 976 distinct prompt keys; L4 keys with more than one prompt key: 0; prompt keys with more than one L4 key: 0
- Store / retrieve keys that equal the request's lookup key for the same token range: 1374 of 1374
- L4 store / retrieve records whose request id is not a request of the run: 0

## Sharing structure of each replay vs the recorded run (L4 keys, request by request, chunk by chunk)

| Run | Requests with a chain | Chunks compared | Replay keys with more than one recorded key | Recorded keys with more than one replay key | Distinct keys replay / recorded | Keys equal to the recorded run's |
| --- | --- | --- | --- | --- | --- | --- |
| mxu.B3. | 200 of 200 | 2516 | 0 | 0 | 976 / 976 | 0 of 2516 |
| mxu.B3L4. | 200 of 200 | 2516 | 0 | 0 | 976 / 976 | 0 of 2516 |
| mxu.full. | 200 of 200 | 2516 | 0 | 0 | 976 / 976 | 0 of 2516 |

A replay with the recorded sharing structure has 0 in both 'more than one' columns and the same number of distinct keys. Equal keys across processes need the same prompt tokens and the same NONE_HASH (PYTHONHASHSEED).
