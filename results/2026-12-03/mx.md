# Experiment B: mx.*  (recorded run mx.orig., 200 requests)

| Run | Replay uses | TTFT median / p90 ms | Throughput req/s | Prompt tokens not recomputed | Requests with a load | KV loaded GiB | KV stored GiB | Peak GPU-memory traffic GB/s | TTFT error per request (median) | Load / no-load matches | Traffic profile error, 100 ms / 1 s bins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orig | recorded run | 51 / 442 | 4.51 | 61% | 38 of 200 | 2.66 | 6.07 | 3.0 | reference | reference | reference |
| full | same workload again (A/A) | 51 / 436 | 4.57 | 61% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0% | 200 of 200 | 163% / 33% |
| B3 | lengths + chunk hash chain | 51 / 436 | 4.53 | 61% | 38 of 200 | 2.66 | 6.07 | 3.0 | 0% | 200 of 200 | 119% / 12% |
| B2 | prompt and output lengths | 225 / 579 | 3.04 | 0% | 0 of 200 | 0.00 | 16.41 | 2.3 | 258% | 162 of 200 | 251% / 119% |
| B1 | count and order only | 390 / 416 | 5.40 | 0% | 0 of 200 | 0.00 | 10.93 | 2.3 | 411% | 162 of 200 | 195% / 86% |

Traffic profile error: sum over bins of |replay - recorded| bytes, divided by the recorded total (0% = same traffic at the same times; bins aligned at each run's first transfer). The A/A row (full) is the floor: two runs of the same workload never move KV at exactly the same moments.
