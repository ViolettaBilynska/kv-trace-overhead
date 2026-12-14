# KV-cache transfer tracing in vLLM + LMCache: overhead and replay

Code for two experiments on recording KV-cache transfers between GPU and CPU memory with vLLM and LMCache, for the
MLCommons Chakra working group.

1. Overhead (`run_levels.sh`, "Experiment A" in the reports): how much each trace level adds to request latency, from
   vLLM's request stats up to Kineto plus the host execution trace, which is what Chakra records today.
2. Replay (`run_mixed.sh`, "Experiment B" in the reports): which recorded fields a replay needs to reproduce the KV
   loads, the KV stored and the TTFT of the original run.

## Layout

| Path | What it is |
| --- | --- |
| `kv_experiment.py` | The vLLM engine, workloads and trace hooks: `--mode overhead` and `--mode mixed` |
| `run_levels.sh`, `run_mixed.sh` | Run experiment 1 and 2 and print their reports |
| `analysis/` | Report scripts, and checks of the chunk keys and request IDs that the L4 hook records |
| `results/2026-12-03/` | The reports behind the numbers below |
| `schema-proposal/` | Proposed protobuf changes to the Chakra KV schema, as a patch on `kv-proposal-1` |

## Setup used for the results

- GPU: 1x AMD Instinct MI210 (gfx90a, 64 GB HBM2e), host ROCm 6.3.3 driver.
- CPU: TODO (model, host RAM). The process was pinned with `taskset` to the GPU's NUMA node, CPUs 96-191.
- Software: Docker image `vllm/vllm-openai-rocm` with vLLM 0.22.0+rocm721 (commit 0b3ba88f1), LMCache 0.4.6 (commit
  a7f22be7), PyTorch 2.10.0, Python TODO.

Fixed in `kv_experiment.py`:

- `Qwen/Qwen2.5-1.5B-Instruct` in bf16, `max_model_len=8192`, `enforce_eager=True` (no CUDA/HIP graphs, so the
  profiler sees every kernel), prefix caching on, greedy decoding with `ignore_eos=True`.
- GPU KV cache capped at 1 GiB (`--kv-gib`), 37,440 tokens. One token of KV is 28 KiB, a 256-token LMCache chunk 7 MiB.
- LMCache through `LMCacheConnectorV1`: CPU backend of 8 GB, 256-token chunks, partial chunks not stored, no layerwise
  or async transfer.
- Engine and worker in one process (`VLLM_ENABLE_V1_MULTIPROCESSING=0`), requests sent in a closed loop with
  `--concurrency` in flight. Latency is measured from submitting a request to the step that returns its last token.

## Trace levels

| Level | Config | What is recorded | How |
| --- | --- | --- | --- |
| L1 | process with `--vllm-stats` | Per request: arrival, queued, scheduled, first token, last token | vLLM's request stats, fixed when the engine starts |
| L2 | `hooksum` | Per request: KV tokens loaded and stored | Wrapper on `LMCacheConnectorV1.start_load_kv` and `wait_for_save` |
| L3 | `hook` | One record per connector call: time, duration, request IDs, token counts | Same wrapper |
| L4 | `l4` | One record per `LMCacheEngine` lookup, retrieve and store, with the key of every chunk | Wrappers on `LMCacheEngine` and `ChunkedTokenDatabase.process_tokens` |
| L5 | `kineto` | `torch.profiler` with CPU and CUDA activities, `record_shapes=True`, `with_stack=False` | |
| L6 | `kineto+et` | L5 plus `ExecutionTraceObserver` | The two inputs of `chakra_trace_link` |

`lite` runs L2 and L4 together, `lite3` runs L3 and L4. The Kineto trace is exported after the timed requests; the host
execution trace is written while it records, so writing it is part of the cost of L6.

## How overhead is measured

- The configs take turns in rounds of 25 requests, one per prefix, with the order rotated every round: 250 requests per
  config per process with `REPS=10`. The 25 prefixes do not fit in the GPU KV cache, so LMCache loads each one from CPU.
- Overhead = median end-to-end latency of a config / median of `none` in the same process - 1, with a 95% bootstrap
  interval. `none2` repeats `none` to show the noise inside a process (within 0.2%).
- L1 is compared between processes with stats on and off. Untraced processes differed by up to 1.2% at concurrency 1
  and 0.8% at concurrency 8.
- After Kineto rounds, L3 cost 2 to 5% in the same process instead of under 1%, so levels 1 to 4 were also measured
  in processes without the profiler.

## Replay workload and fields

The mixed workload (`--mixed-seed 7`) has 200 requests at concurrency 8. About 80% start with one of 30 shared prefixes
of 1,024 to 6,144 tokens with Zipf popularity, the rest with a prefix used once. Each request adds 32 to 255 tokens of
its own and generates 16 to 128 tokens. `--mixed-unaligned` makes every shared prefix end inside a 256-token chunk.

Each replay runs in a new process with random token IDs, built from (`--fields`):

| Field set | The replay knows | Prompt tokens |
| --- | --- | --- |
| `full` | The original prompts | Original |
| `B1` | Request count and order | Random, 2,048 prompt and 64 output tokens assumed |
| `B2` | + prompt and output length of each request | Random, recorded lengths |
| `B3` | + chain of chunk keys, computed from the prompts | One random 256-token block per distinct key |
| `B3L4` | + chain of chunk keys recorded by the L4 hook | As B3 |

KV volumes in the replay report are token counts from the L3 records times 28 KiB.

## Running

In an environment with vLLM 0.22 and LMCache 0.4.6:

```bash
export HIP_VISIBLE_DEVICES=2          # AMD; CUDA_VISIBLE_DEVICES on NVIDIA
export CPUS=96-191                    # optional: pin to the GPU's NUMA node
CONC=1 ./run_levels.sh                # experiment 1, one request at a time
CONC=8 ./run_levels.sh                # experiment 1, 8 requests in flight
./run_mixed.sh                        # experiment 2
```

Reports go to `work/logs/`, traces to `work/traces/`. The script headers list their settings, and
`python3 kv_experiment.py --help` lists the rest.

The runs behind `results/2026-12-03/`:

```bash
CONC=1 ./run_levels.sh; CONC=8 ./run_levels.sh                                         # lv: all levels, PAIRS=2
TAG=lt P1=0 P0CONF=none,none2,hooksum,hook CONC=1 ./run_levels.sh                      # lt: L2, L3 without profiler (and CONC=8)
TAG=gck P1=0 PAIRS=1 P0CONF=none,none2,hooksum,hook,hookstr,kineto,kineto+et EXTRA=--gc-log CONC=1 ./run_levels.sh
TAG=l4 P1=0 P0CONF=none,none2,hook,l4 EXTRA=--l4hook CONC=1 ./run_levels.sh           # l4 (and CONC=8)
TAG=all PAIRS=3 P0CONF=none,none2,hooksum,hook,l4,lite,lite3 P1CONF=none,none2,lite,lite3 EXTRA=--l4hook CONC=1 ./run_levels.sh   # (and CONC=8)
TAG=mx L4=0 RUNS="full B3 B2 B1" ./run_mixed.sh
TAG=mx2 RUNS="full B3 B3L4" REPEAT=2 ./run_mixed.sh
TAG=mxu MIXED=--mixed-unaligned RUNS="full B3 B3L4" ./run_mixed.sh
```

## Results (December 2 and 3, 2026)

Experiment 1, overhead on median end-to-end latency (ranges over processes):

| Level | Concurrency 1 | Concurrency 8 |
| --- | --- | --- |
| No tracing (latency) | 156 ms | 304 ms |
| L1 vLLM request stats (across processes) | +0.4% (95%: -0.9 to +1.6) | +0.2% (95%: -0.7 to +1.1) |
| L2 KV summary per request | 0 to +0.3% | 0% |
| L3 connector calls | +0.2 to +0.8% | 0 to +0.1% |
| L4 LMCache chunk keys | 0 to +0.2% | 0 to +0.3% |
| L1 + L3 + L4 (across processes) | +0.7% (95%: -0.6 to +2.0) | +0.3% (95%: -0.4 to +1.1) |
| L5 Kineto | +83 to +85% | +55 to +57% |
| L6 Kineto + host execution trace | +450 to +460% | +253 to +255% |

Experiment 2, 200 requests at concurrency 8:

| Replay built from | Requests loading KV from CPU | KV stored | TTFT median | Error in KV bytes per 1 s |
| --- | --- | --- | --- | --- |
| Original run | 38 of 200 | 6.07 GiB | 51.4 ms | reference |
| Original prompts again (`full`) | 38 | 6.07 GiB | 51.0 to 51.7 ms | 8 to 9% |
| Request count and order (`B1`) | 0 | 10.93 GiB | 390 ms | 86% |
| + lengths (`B2`) | 0 | 16.41 GiB | 225 ms | 119% |
| + chunk keys (`B3`, `B3L4`) | 38 | 6.07 GiB | 51.1 to 51.5 ms | 1 to 14% |

With prefixes that end inside a chunk (`mxu.md`), B3 and B3L4 keep the loads and KV stored but lose vLLM's 16-token
prefix reuse on the GPU: 58.9% instead of 60.6% of prompt tokens reused, TTFT 81.8 ms instead of 73.5 ms.

## Notes

- LMCache chunk keys differ between processes unless `PYTHONHASHSEED` is set, so the replay compares keys only within
  one run.
- The script ends with `os._exit(0)`, because vLLM with LMCache in one process can hang at interpreter shutdown.
- The code has no ROCm-specific calls (`ProfilerActivity.CUDA` also covers HIP), but it has only run on AMD.
