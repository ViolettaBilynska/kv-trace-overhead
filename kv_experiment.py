#!/usr/bin/env python3
"""KV-cache transfer tracing in vLLM + LMCache: overhead (--mode overhead) and replay (--mode mixed).

Trace configurations (--configs):
  none, none2   no tracing; none2 repeats none as an A/A check
  hooksum       L2: KV tokens loaded and stored per request
  hook          L3: one record per KV connector call
  hookstr       L3 with records kept as JSON strings
  l4            L4: one record per LMCache lookup, retrieve and store, with chunk keys
  lite, lite3   L2 + L4, L3 + L4
  kineto        L5: torch.profiler
  kineto+et     L6: L5 + ExecutionTraceObserver
L1 (vLLM request stats, --vllm-stats) is set when the engine starts, so it runs as a separate process.
"""

import argparse
import functools
import gc
import hashlib
import json
import os
import random
import statistics
import sys
import threading
import time

os.environ.setdefault("VLLM_ENABLE_V1_MULTIPROCESSING", "0")  # engine and worker in this process
os.environ.setdefault("LMCACHE_LOCAL_CPU", "True")
os.environ.setdefault("LMCACHE_CHUNK_SIZE", "256")
os.environ.setdefault("LMCACHE_MAX_LOCAL_CPU_SIZE", "8")  # GB, must hold all prefixes
os.environ.setdefault("LMCACHE_SAVE_UNFULL_CHUNK", "False")  # pin LMCache 0.4.6 defaults the analysis assumes
os.environ.setdefault("LMCACHE_USE_LAYERWISE", "False")
os.environ.setdefault("LMCACHE_ENABLE_ASYNC_LOADING", "False")

import torch
from torch.profiler import ExecutionTraceObserver, ProfilerActivity, profile, record_function
from vllm import LLM, SamplingParams
from vllm.config import KVTransferConfig
from vllm.inputs import TokensPrompt

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--mode", choices=["overhead", "mixed"], required=True)
ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
ap.add_argument("--kv-gib", type=float, default=1.0)  # KV cache size; 0 = use --gpu-mem instead
ap.add_argument(
    "--gpu-mem",
    type=float,
    default=None,
    help="gpu_memory_utilization; with --kv-gib, set it lower on a shared GPU",
)
ap.add_argument("--num-prefixes", type=int, default=25, help="overhead mode: prefixes (requests per round)")
ap.add_argument("--prefix-len", type=int, default=4096, help="overhead mode: tokens per prefix")
ap.add_argument("--reps", type=int, default=3, help="overhead mode: rounds per configuration")
ap.add_argument("--out", default="traces")
ap.add_argument("--tag", default="", help="prefix for output file names")
ap.add_argument("--max-tokens", type=int, default=16, help="overhead mode: output tokens per request")
ap.add_argument(
    "--kvhook",
    action="store_true",
    help="install the KV connector hook (L2, L3)",
)
ap.add_argument(
    "--configs",
    default="none,kineto,kineto+et",
    help="overhead mode: comma-separated configs (see above); hook configs need --kvhook, l4 needs --l4hook",
)
ap.add_argument("--concurrency", type=int, default=1, help="requests in flight")
ap.add_argument(
    "--vllm-stats",
    action="store_true",
    help="L1: vLLM request stats",
)
ap.add_argument("--mixed-n", type=int, default=200, help="mixed mode: number of requests")
ap.add_argument("--mixed-pool", type=int, default=30, help="mixed mode: shared prefixes in the pool")
ap.add_argument(
    "--mixed-unique", type=float, default=0.2, help="mixed mode: share of requests whose prefix is used once"
)
ap.add_argument("--mixed-seed", type=int, default=7, help="mixed mode: workload seed")
ap.add_argument("--replay-from", default=None, help="mixed mode: requests.json of an earlier mixed run to replay")
ap.add_argument(
    "--fields",
    choices=["full", "B1", "B2", "B3", "B3L4"],
    default="full",
    help="mixed replay: full = original prompts, B1 count and order, B2 + lengths, B3 + chunk keys, "
    "B3L4 + chunk keys from the L4 hook (needs --l4-from)",
)
ap.add_argument("--l4-from", default=None, help="mixed replay B3L4: l4hook.json of the recorded run")
ap.add_argument(
    "--mixed-unaligned",
    action="store_true",
    help="mixed mode: shared prefixes end inside a chunk",
)
ap.add_argument(
    "--l4hook",
    action="store_true",
    help="install the LMCache hook (L4)",
)
ap.add_argument(
    "--gc-log",
    action="store_true",
    help="log Python garbage-collection pauses",
)
ap.add_argument(
    "--save-traces",
    action="store_true",
    help="overhead mode: export the Kineto trace of every traced round",
)
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
tag = args.tag


class KVHook:
    """KV connector hook: one record per start_load_kv / wait_for_save call (L3) or a per-request summary (L2)."""

    def __init__(self):
        self.on, self.window, self.records = False, None, []
        self.mode, self.sums = "full", {}  # mode "sum" (L2): one running summary per request

    @staticmethod
    def moves(conn, name):
        """(request id, tokens moved) per request in this call. Store covers [skip_leading_tokens, len(token_ids)),
        load covers [vllm_cached_tokens, lmcache_cached_tokens)."""
        try:
            m = conn._get_connector_metadata()
        except Exception:
            return []
        out = []
        for r in getattr(m, "requests", None) or []:
            if name == "start_load_kv":
                sp = getattr(r, "load_spec", None)
                if sp is None or not getattr(sp, "can_load", False):
                    continue
                n = getattr(sp, "lmcache_cached_tokens", 0) - getattr(sp, "vllm_cached_tokens", 0)
            else:
                sp = getattr(r, "save_spec", None)
                if sp is None or not getattr(sp, "can_save", False):
                    continue
                t = getattr(r, "token_ids", None)
                end = 0 if t is None else (int(t.shape[0]) if hasattr(t, "shape") else len(t))
                n = end - getattr(sp, "skip_leading_tokens", 0)
            if n > 0:
                out.append((getattr(r, "req_id", None), n))
        return out

    def add(self, moves, name, t0, t1):
        kind = "load" if name == "start_load_kv" else "save"
        for rid, n in moves:
            s = self.sums.get(rid)
            if s is None:
                s = self.sums[rid] = {
                    "window": self.window,
                    "load_calls": 0,
                    "load_tokens": 0,
                    "save_calls": 0,
                    "save_tokens": 0,
                    "first_ns": t0,
                    "last_ns": t1,
                }
            s[kind + "_calls"] += 1
            s[kind + "_tokens"] += n
            s["last_ns"] = t1

    @staticmethod
    def meta(conn):
        try:
            m = conn._get_connector_metadata()
        except Exception as e:
            return {"meta_error": repr(e)[:160]}
        reqs = []
        for r in getattr(m, "requests", None) or []:
            d = {}
            try:
                d["req_id"] = getattr(r, "req_id", None)
                t = getattr(r, "token_ids", None)
                if t is not None:
                    d["tokens"] = int(t.shape[0]) if hasattr(t, "shape") else len(t)
                for spec in ("load_spec", "save_spec"):
                    sp = getattr(r, spec, None)
                    if sp is not None:
                        d[spec] = {k: v for k, v in vars(sp).items() if isinstance(v, (bool, int, float, str))}
                for k, v in vars(r).items():
                    if isinstance(v, (bool, int, float, str)) and k not in d:
                        d[k] = v
            except Exception as e:
                d["error"] = repr(e)[:160]
            reqs.append(d)
        return {"requests": reqs, "meta_type": type(m).__name__}

    def wrap(self, cls, name):
        orig, hook = getattr(cls, name), self

        @functools.wraps(orig)
        def wrapped(conn, *a, **k):
            if not hook.on:
                return orig(conn, *a, **k)
            if hook.mode == "sum":
                moves = hook.moves(conn, name)
                t0 = time.perf_counter_ns()
                try:
                    return orig(conn, *a, **k)
                finally:
                    hook.add(moves, name, t0, time.perf_counter_ns())
            meta = hook.meta(conn)
            w0, t0 = time.time_ns(), time.perf_counter_ns()
            try:
                return orig(conn, *a, **k)
            finally:
                rec = {
                    "call": name,
                    "window": hook.window,
                    "wall_ns": w0,
                    "dur_ns": time.perf_counter_ns() - t0,
                    **meta,
                }
                hook.records.append(json.dumps(rec, separators=(",", ":")) if hook.mode == "str" else rec)

        setattr(cls, name, wrapped)


KVHOOK = None
if args.kvhook:  # must happen before LLM(...) constructs the connector
    from vllm.distributed.kv_transfer.kv_connector.v1 import lmcache_connector as _lc

    KVHOOK = KVHook()
    for _n in ("start_load_kv", "wait_for_save"):
        KVHOOK.wrap(_lc.LMCacheConnectorV1, _n)


class L4Hook:
    """LMCache hook (L4): one record per LMCacheEngine lookup, retrieve and store, with its chunk keys."""

    def __init__(self):
        self.on, self.window, self.records, self.tl = False, None, [], threading.local()  # tl.cur: per thread

    def wrap_op(self, cls, name):
        orig, hook = getattr(cls, name), self

        @functools.wraps(orig)
        def wrapped(eng, *a, **k):
            if not hook.on or getattr(hook.tl, "cur", None) is not None:
                return orig(eng, *a, **k)
            hook.tl.cur, res = [], None
            w0, t0 = time.time_ns(), time.perf_counter_ns()
            try:
                res = orig(eng, *a, **k)
                return res
            finally:
                chunks, hook.tl.cur = hook.tl.cur, None
                out = None
                try:
                    out = res if isinstance(res, int) else (int(res.sum().item()) if res is not None else None)
                except Exception:
                    pass
                hook.records.append(
                    json.dumps(
                        [
                            name,
                            hook.window,
                            k.get("req_id", k.get("lookup_id")),
                            w0,
                            time.perf_counter_ns() - t0,
                            out,
                            chunks,
                        ],
                        separators=(",", ":"),
                    )
                )

        setattr(cls, name, wrapped)

    def wrap_tokens(self, cls):
        orig, hook = cls.process_tokens, self

        @functools.wraps(orig)
        def wrapped(db, *a, **k):
            it = orig(db, *a, **k)
            cur = getattr(hook.tl, "cur", None)
            return it if cur is None else hook._tap(it, cur)

        cls.process_tokens = wrapped

    @staticmethod
    def _tap(it, cur):
        for st, en, key in it:
            cur.append((st, en, getattr(key, "chunk_hash", key)))
            yield st, en, key


L4 = None
if args.l4hook:
    from lmcache.v1.cache_engine import LMCacheEngine as _LE
    from lmcache.v1.token_database import ChunkedTokenDatabase as _CTD

    L4 = L4Hook()
    for _n in ("store", "retrieve", "lookup"):
        L4.wrap_op(_LE, _n)
    L4.wrap_tokens(_CTD)


def l4ed(name, fn):
    """Run fn with the L4 hook recording."""
    L4.on, L4.window = True, f"{tag}{name}"
    try:
        return fn()
    finally:
        L4.on, L4.window = False, None


def hooked(name, fn, mode="full"):
    """Run fn with the KV connector hook on; mode "sum" = L2, "full" = L3."""
    KVHOOK.on, KVHOOK.window, KVHOOK.mode = True, f"{tag}{name}", mode
    try:
        return fn()
    finally:
        KVHOOK.on, KVHOOK.window, KVHOOK.mode = False, None, "full"


def mark(text):
    """Mark a trace window in both streams, so LMCache log lines can be counted per window."""
    for stream in (sys.stdout, sys.stderr):
        print(f"=== {text} ===", file=stream, flush=True)


kv_size = (
    {"kv_cache_memory_bytes": int(args.kv_gib * 2**30)}
    if args.kv_gib > 0
    else {"gpu_memory_utilization": args.gpu_mem or 0.15}
)
if args.kv_gib > 0 and args.gpu_mem:
    kv_size["gpu_memory_utilization"] = args.gpu_mem
llm = LLM(
    model=args.model,
    max_model_len=8192,
    enforce_eager=True,
    enable_prefix_caching=True,
    kv_transfer_config=KVTransferConfig(kv_connector="LMCacheConnectorV1", kv_role="kv_both"),
    **kv_size,
    disable_log_stats=not args.vllm_stats,  # LLM() turns stats off by default; L1 turns them on
)
params = SamplingParams(max_tokens=args.max_tokens, temperature=0.0, ignore_eos=True)


def random_tokens(seed, n):
    rng = random.Random(seed)
    return [rng.randrange(1000, 150000) for _ in range(n)]  # stays clear of special tokens


prefixes = [random_tokens(i, args.prefix_len) for i in range(args.num_prefixes)]

ENGINE = llm.llm_engine
GCLOG = []  # (config, rep, generation, pause ns, objects collected), with --gc-log
if args.gc_log:
    _gc_t0 = [0]

    def _gc_cb(phase, info):
        if phase == "start":
            _gc_t0[0] = time.perf_counter_ns()
        else:
            GCLOG.append(
                (
                    LABEL["config"],
                    LABEL["rep"],
                    info.get("generation"),
                    time.perf_counter_ns() - _gc_t0[0],
                    info.get("collected"),
                )
            )

    gc.callbacks.append(_gc_cb)
CLOCK = {"time_ns": time.time_ns(), "monotonic": time.monotonic(), "perf_counter": time.perf_counter()}
REQS = []  # one record per request: client-side times (+ vLLM phase stats with --vllm-stats)
LABEL = {"config": "warmup", "rep": None, "rnd": 0}
PHASES = ("arrival_time", "queued_ts", "scheduled_ts", "first_token_ts", "last_token_ts")
_next_id = [0]


def run_requests(prompts):
    """Send prompts in a closed loop with args.concurrency in flight; return end-to-end seconds per request."""
    todo, inflight, done = list(enumerate(prompts)), {}, {}
    while todo or inflight:
        while todo and len(inflight) < args.concurrency:
            k, item = todo.pop(0)  # (prefix, ids) or (prefix, ids, max_tokens, spec)
            pidx, ids = item[0], item[1]
            p = params if len(item) < 3 else SamplingParams(max_tokens=item[2], temperature=0.0, ignore_eos=True)
            _next_id[0] += 1
            ext = f"q{_next_id[0]}"
            t_submit = time.perf_counter()
            internal = ENGINE.add_request(ext, TokensPrompt(prompt_token_ids=ids), p)
            inflight[ext] = {
                **LABEL,
                "k": k,
                "prefix": pidx,
                "req_id": ext,
                "engine_req_id": internal,
                "prompt_tokens": len(ids),
                "t_submit": t_submit,
                "t_first": None,
                **({"spec": item[3]} if len(item) > 3 else {}),
            }
        outs = ENGINE.step()
        now = time.perf_counter()
        for out in outs:
            st = inflight.get(out.request_id)
            if st is None:
                continue
            toks = out.outputs[0].token_ids if out.outputs else []
            if st["t_first"] is None and len(toks) > 0:
                st["t_first"] = now
            if out.finished:
                st["t_finish"], st["n_out"] = now, len(toks)
                st["num_cached_tokens"] = getattr(out, "num_cached_tokens", None)  # GPU prefix cache + LMCache
                m = getattr(out, "metrics", None)  # RequestStateStats when vLLM stats are on, else None
                if m is not None:
                    st["vllm"] = {f: getattr(m, f, None) for f in PHASES}
                done[st["k"]] = inflight.pop(out.request_id)
    recs = [done[k] for k in range(len(prompts))]
    for r in recs:
        r["e2e_ms"] = 1000 * (r["t_finish"] - r["t_submit"])
        r["ttft_ms"] = 1000 * (r["t_first"] - r["t_submit"]) if r["t_first"] else None
        r["tpot_ms"] = (
            1000 * (r["t_finish"] - r["t_first"]) / (r["n_out"] - 1) if r["t_first"] and r["n_out"] > 1 else None
        )
    REQS.extend(recs)
    return [r["e2e_ms"] / 1000 for r in recs]


def run_round(rnd, ids=None):
    ids = range(args.num_prefixes) if ids is None else ids
    LABEL["rnd"] = rnd
    return run_requests([(i, prefixes[i] + random_tokens(1_000_000 * rnd + i, 32)) for i in ids])


CHUNK = 256


def chunk_hashes(ids):
    """Prefix-chained hash of every full 256-token chunk."""
    out, prev = [], b""
    for i in range(len(ids) // CHUNK):
        prev = hashlib.sha1(prev + repr(ids[i * CHUNK : (i + 1) * CHUNK]).encode()).digest()
        out.append(prev.hex()[:16])
    return out


def mixed_workload():
    """Experiment 2 workload: (group, token ids, output tokens) per request, fixed by the seed."""
    rng = random.Random(args.mixed_seed)
    lens = [1024, 2048, 3072, 4096, 5120, 6144]
    pool = [random_tokens(5_000_000 + j, rng.choice(lens)) for j in range(args.mixed_pool)]
    weights = [1 / (j + 1) ** 1.1 for j in range(args.mixed_pool)]  # Zipf: a few prefixes are popular
    if args.mixed_unaligned:  # same pool size and popularity, but every shared prefix ends off a chunk boundary
        pool = [p + random_tokens(5_500_000 + j, rng.randint(1, 255)) for j, p in enumerate(pool)]
    reqs = []
    for k in range(args.mixed_n):
        if rng.random() < args.mixed_unique:
            group, prefix = f"u{k}", random_tokens(6_000_000 + k, rng.choice(lens))
        else:
            j = rng.choices(range(args.mixed_pool), weights)[0]
            group, prefix = f"p{j}", pool[j]
        reqs.append((group, prefix + random_tokens(7_000_000 + k, rng.randint(32, 255)), rng.randint(16, 128)))
    return reqs


def l4_chains(path):
    """Chunk keys of each request's first lookup. LMCache hashes every full chunk of the prompt in lookup."""
    with open(path) as f:
        recs = json.load(f)
    first, n = {}, {}
    for r in recs:  # [op, window, request id, wall_ns, dur_ns, result, [(start, end, key), ...]]
        if r[0] != "lookup" or r[2] is None:
            continue
        n[r[2]] = n.get(r[2], 0) + 1
        if r[2] not in first:
            first[r[2]] = [c[2] for c in r[6]]
    return first, n


def key_seed(h):
    """Token seed for a recorded chunk key: the same key gives the same 256 tokens."""
    if isinstance(h, int):
        return h
    return int(hashlib.sha1(str(h).encode()).hexdigest()[:16], 16)


def replay_workload(path, fields):
    """Rebuild a recorded mixed run from one field set: B1 count and order, B2 + token counts, B3 + chunk keys."""
    with open(path) as f:
        src = sorted((r for r in json.load(f)["requests"] if r["config"] == "mixed"), key=lambda r: r["k"])
    if fields == "B3L4":
        assert args.l4_from, "B3L4 needs --l4-from <l4hook.json of the recorded run>"
        chains, n_lookups = l4_chains(args.l4_from)
        cov = {"found": 0, "missing": 0, "shorter than the prompt's full chunks": 0, "more than one lookup": 0}
    reqs = []
    for r in src:
        k = r["k"]
        if fields == "B1":
            reqs.append(("r", random_tokens(8_000_000 + k, 2048), 64))
            continue
        n, mt = r["prompt_tokens"], r["n_out"]
        ids = []
        if fields == "B3":
            for h in r["spec"]["chunk_hashes"]:
                ids += random_tokens(int(h, 16), CHUNK)
        if fields == "B3L4":
            ch = chains.get(r["engine_req_id"])
            if ch is None:
                cov["missing"] += 1
                ch = []
            else:
                cov["found"] += 1
                cov["more than one lookup"] += n_lookups[r["engine_req_id"]] > 1
                ch = ch[: n // CHUNK]
                cov["shorter than the prompt's full chunks"] += len(ch) < n // CHUNK
            for h in ch:
                ids += random_tokens(key_seed(h), CHUNK)
        reqs.append(("r", ids + random_tokens(8_000_000 + k, n - len(ids)), mt))
    if fields == "B3L4":
        print(
            f"B3L4 replay: chunk keys from {args.l4_from} ({len(chains)} request ids with a lookup); "
            f"requests of the recorded run: {cov}",
            flush=True,
        )
    return reqs


def warm_up():
    mark("WARMUP START")
    LABEL.update(config="warmup", rep=None, rnd=0)
    run_requests([(-1, random_tokens(s, args.prefix_len) + random_tokens(s, 32)) for s in (900_001, 900_002)])
    mark("WARMUP END")


TRACE_BYTES = {}  # trace file sizes per traced round ("device.<name>" / "host.<name>")


def traced(name, fn, host=True, save=True, keep=True):
    """Run fn under torch.profiler (L5), with the host execution trace if host (L6); keep=False keeps only sizes."""
    et = None
    if host:
        et = ExecutionTraceObserver()
        et.register_callback(f"{args.out}/host.{tag}{name}.json")
    mark(f"TRACE START {tag}{name}")
    with profile(
        activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA],
        record_shapes=True,
        with_stack=False,
        execution_trace_observer=et,
    ) as prof:
        with record_function("ProfilerStep#0"):  # chakra_trace_link (via HTA) needs a ProfilerStep annotation
            result = fn()
            torch.cuda.synchronize()
    mark(f"TRACE END {tag}{name}")
    if save:
        prof.export_chrome_trace(f"{args.out}/device.{tag}{name}.json")
    if et:
        et.unregister_callback()
    for kind in ("device", "host"):  # size of each trace file; overhead runs then drop it (keep=False):
        p = f"{args.out}/{kind}.{tag}{name}.json"  # writing it is part of the cost, keeping 20 host ETs fills the disk
        if os.path.exists(p):
            TRACE_BYTES[f"{kind}.{name}"] = os.path.getsize(p)
            if not keep:
                os.remove(p)
    return result


def summary(lat):
    lat = sorted(lat)
    return {
        "n": len(lat),
        "median_ms": 1000 * statistics.median(lat),
        "p90_ms": 1000 * lat[int(0.9 * (len(lat) - 1))],
        "total_s": sum(lat),
    }


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 3) if xs else None


def save_json(name, obj):
    with open(f"{args.out}/{tag}{name}.json", "w") as f:
        json.dump(obj, f, indent=2)


warm_up()
LABEL.update(config=args.mode, rep=None)
if args.mode == "mixed":
    work = (
        mixed_workload()
        if args.replay_from is None or args.fields == "full"
        else replay_workload(args.replay_from, args.fields)
    )
    items = [(g, ids, mt, {"group": g, "max_tokens": mt, "chunk_hashes": chunk_hashes(ids)}) for g, ids, mt in work]
    LABEL.update(config="mixed", rep=0, rnd=0)
    if KVHOOK:
        KVHOOK.on, KVHOOK.window, KVHOOK.mode = True, f"{tag}mixed", "full"
    if L4:
        L4.on, L4.window = True, f"{tag}mixed"
    mark("MIXED START")
    t0 = time.perf_counter()
    run_requests(items)
    wall = time.perf_counter() - t0
    mark("MIXED END")
    if KVHOOK:
        KVHOOK.on = False
    if L4:
        L4.on = False
    mine = [r for r in REQS if r["config"] == "mixed"]
    what = f"{args.fields} replay of {args.replay_from}" if args.replay_from else "recorded run"
    print(
        f"mixed ({what}): {len(mine)} requests in "
        f"{wall:.1f} s = {len(mine) / wall:.2f} req/s; TTFT median {med([r['ttft_ms'] for r in mine])} ms; "
        f"prompt tokens {sum(r['prompt_tokens'] for r in mine)}, not recomputed "
        f"{sum(r['num_cached_tokens'] or 0 for r in mine)}",
        flush=True,
    )
elif args.mode == "overhead":
    LABEL.update(config="fill")
    run_round(1)  # fill the CPU tier
    all_configs = {
        "none": lambda r: run_round(r),
        "none2": lambda r: run_round(r),
        "hooksum": lambda r: hooked(f"ovh_s{r}", lambda: run_round(r), mode="sum"),
        "hook": lambda r: hooked(f"ovh_h{r}", lambda: run_round(r)),
        "hookstr": lambda r: hooked(f"ovh_t{r}", lambda: run_round(r), mode="str"),
        "l4": lambda r: l4ed(f"ovh_l{r}", lambda: run_round(r)),
        # separate window names, so the records of each level are counted apart
        "lite": lambda r: hooked(f"lite_s{r}", lambda: l4ed(f"lite_l{r}", lambda: run_round(r)), mode="sum"),
        "lite3": lambda r: hooked(f"lite3_h{r}", lambda: l4ed(f"lite3_l{r}", lambda: run_round(r))),
        # Kineto traces are exported in rep 0 only, outside the timed requests
        "kineto": lambda r: traced(
            f"ovh_k{r}",
            lambda: run_round(r),
            host=False,
            save=args.save_traces or LABEL["rep"] == 0,
            keep=args.save_traces,
        ),
        "kineto+et": lambda r: traced(
            f"ovh_ket{r}", lambda: run_round(r), save=args.save_traces or LABEL["rep"] == 0, keep=args.save_traces
        ),
    }
    configs = {k: all_configs[k] for k in args.configs.split(",")}
    assert "none" in configs, "overhead needs the none baseline"
    assert not ({"hook", "hooksum", "hookstr", "lite", "lite3"} & set(configs)) or KVHOOK, (
        "configs hook, hookstr, hooksum, lite, lite3 need --kvhook"
    )
    assert not ({"l4", "lite", "lite3"} & set(configs)) or L4, "configs l4, lite, lite3 need --l4hook"
    per_rep, rnd, names = {k: [] for k in configs}, 2, list(configs)
    for rep in range(args.reps):  # interleaved, so drift hits all configs
        shift = rep % len(names)  # rotate the order, so no config always runs first
        for name in names[shift:] + names[:shift]:
            LABEL.update(config=name, rep=rep)
            per_rep[name].append(configs[name](rnd))
            rnd += 1
    table = {k: summary([x for rep in v for x in rep]) for k, v in per_rep.items()}
    rep_medians = {k: [1000 * statistics.median(rep) for rep in v] for k, v in per_rep.items()}
    phase = {
        k: {
            "ttft_ms": med([r["ttft_ms"] for r in REQS if r["config"] == k]),
            "tpot_ms": med([r["tpot_ms"] for r in REQS if r["config"] == k]),
        }
        for k in configs
    }
    save_json(
        "overhead",
        {
            "summary": table,
            "rep_medians_ms": rep_medians,
            "raw_s": per_rep,
            "phase_medians": phase,
            "order": names,
            "vllm_stats": args.vllm_stats,
            "concurrency": args.concurrency,
            "trace_bytes": TRACE_BYTES,
        },
    )
    base = table["none"]["median_ms"]
    for k, v in table.items():
        print(
            f"{k:10s} median={v['median_ms']:.1f} ms  p90={v['p90_ms']:.1f} ms  "
            f"overhead={100 * (v['median_ms'] / base - 1):+.1f}%  TTFT={phase[k]['ttft_ms']} ms  "
            f"TPOT={phase[k]['tpot_ms']} ms  per-rep medians={[round(x, 1) for x in rep_medians[k]]}"
        )

save_json(
    "requests",
    {"clock": CLOCK, "args": vars(args), "env": {"PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED")}, "requests": REQS},
)
with_phases = [r for r in REQS if r.get("vllm")]
print(f"requests: {len(REQS)} -> {args.out}/{tag}requests.json; with vLLM phase stats: {len(with_phases)}", flush=True)
if with_phases:
    v = with_phases[-1]["vllm"]
    ok = sum(
        1
        for r in with_phases
        if 0 < r["vllm"]["scheduled_ts"] <= r["vllm"]["first_token_ts"] <= r["vllm"]["last_token_ts"]
    )
    print(
        f"  phase order scheduled <= first token <= last token holds for {ok} of {len(with_phases)}; last one: {v}",
        flush=True,
    )
if L4:
    recs = [json.loads(x) for x in L4.records]
    save_json("l4hook", recs)
    ops = {}
    for r in recs:
        o = ops.setdefault(r[0], [0, 0, 0])
        o[0] += 1
        o[1] += len(r[6])
        o[2] += 1 if r[5] else 0
    print(
        f"l4hook: {len(recs)} records -> {args.out}/{tag}l4hook.json; per op [calls, chunks, calls with a hit]: {ops}",
        flush=True,
    )
if args.gc_log:
    save_json("gclog", GCLOG)
    g2 = [x for x in GCLOG if x[2] == 2]
    print(
        f"gc: {len(GCLOG)} collections, {len(g2)} of generation 2, "
        f"{sum(x[3] for x in GCLOG) / 1e6:.0f} ms in total -> {args.out}/{tag}gclog.json",
        flush=True,
    )
if KVHOOK:
    KVHOOK.records = [json.loads(r) if isinstance(r, str) else r for r in KVHOOK.records]
    save_json("kvhook", KVHOOK.records)
    save_json("kvhook_sum", KVHOOK.sums)
    print(
        f"kvhook: {len(KVHOOK.records)} records -> {args.out}/{tag}kvhook.json; "
        f"{len(KVHOOK.sums)} request summaries -> {args.out}/{tag}kvhook_sum.json",
        flush=True,
    )
    kinds = {}
    for s in KVHOOK.sums.values():
        key = (s["load_tokens"], s["save_tokens"])
        kinds[key] = kinds.get(key, 0) + 1
    print("  summaries by (load tokens, save tokens):", dict(sorted(kinds.items())), flush=True)
mark("DONE")
sys.stdout.flush()
sys.stderr.flush()
os._exit(0)  # all outputs are written; vLLM in-process + LMCache can hang at interpreter shutdown
