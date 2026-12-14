# Proposed KV schema changes

A patch on the `kv-proposal-1` branch of [Keysight/chakra](https://github.com/Keysight/chakra/tree/kv-proposal-1)
(commit `7f9da4a`): [diff](https://github.com/Keysight/chakra/compare/kv-proposal-1...ViolettaBilynska:chakra-kv:kv-proposal-ut).
All changes are new fields or comments, so existing traces still parse.

## Changes

- `request_id` on lookup, retrieve and store: the request node an operation belongs to. With several requests in
  flight, timing alone cannot tell, and a replay needs each request's chain of chunk hashes, which its lookup holds.
- `output_token_count` on `InferenceRequestInfo`: with `input_token_count`, the size of each request for a replay.
- `bytes` on retrieve and store: how much data moved. Chunk counts do not give it if the chunk size is unknown or the
  data is compressed, and a batch-level trace has no chunk copies.
- `src` and `dst` (`KVEndpoint`) on retrieve and store: which tiers the data moved between. Set only when all chunks
  share them; otherwise the chunk copies give them per chunk.
- A comment on dependencies: compute that reads retrieved KV depends on the end of the retrieve, and a store depends
  on the compute that produced the KV.
- A comment that chunk hashes identify a chunk within one trace only.

## Why

In our runs (vLLM 0.22, LMCache 0.4.6, one AMD MI210), recording these fields added under 1% to request latency. A
replay built from request order and lengths alone loaded no KV from CPU. Adding each request's chain of chunk hashes
reproduced the original run: 38 loads, the same KV stored, TTFT within 0.3 to 0.4% per request. Details are in the
[main README](https://github.com/ViolettaBilynska/kv-trace-overhead).

## Test

```bash
git clone --branch kv-proposal-ut https://github.com/ViolettaBilynska/chakra-kv.git
cd chakra-kv
pip install --no-deps . && pip install protobuf pytest
pytest tests/test_kv_schema.py
```
