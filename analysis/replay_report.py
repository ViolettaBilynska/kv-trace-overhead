#!/usr/bin/env python3
"""Experiment 2 report: how closely each replay reproduces the recorded run.

Usage: replay_report.py TRACES_DIR [PREFIX]    (e.g. work/traces mx.)
"""

import glob
import json
import os
import statistics
import sys

d = sys.argv[1]
prefix = sys.argv[2] if len(sys.argv) > 2 else "mx."
CHUNK = 256
BPT = 28 * 1024  # KV bytes per token, Qwen2.5-1.5B bf16: 2 x 28 layers x 2 KV heads x 128 x 2 B
CHUNK_B = CHUNK * BPT  # 7,340,032 B per LMCache chunk
BIN_NS = 100_000_000  # 100 ms (profile error is also given for 1 s bins: 10 of these)
FIELDS = {
    "orig": "recorded run",
    "full": "same workload again (A/A)",
    "B3": "lengths + chunk hash chain from the prompts",
    "B3L4": "lengths + chunk keys recorded by L4",
    "B2": "prompt and output lengths",
    "B1": "count and order only",
}


def load(p):
    with open(p) as f:
        return json.load(f)


def moves(rec):
    """(engine request id, load|save, tokens, bytes) for one L3 record; stores count full chunks only."""
    out = []
    for r in rec.get("requests") or []:
        if rec["call"] == "start_load_kv":
            sp = r.get("load_spec") or {}
            a, b = sp.get("vllm_cached_tokens", 0), sp.get("lmcache_cached_tokens", 0)
            if sp.get("can_load") and b > a:
                out.append((r.get("req_id"), "load", b - a, (b - a) * BPT))
        else:
            sp = r.get("save_spec") or {}
            a, b = sp.get("skip_leading_tokens", 0), r.get("tokens", 0)
            if sp.get("can_save") and b > a:
                out.append((r.get("req_id"), "save", b - a, max(b // CHUNK - a // CHUNK, 0) * CHUNK_B))
    return out


runs = {}
for p in sorted(glob.glob(os.path.join(d, prefix + "*requests.json"))):
    tag = os.path.basename(p)[: -len("requests.json")]
    reqs = sorted((r for r in load(p)["requests"] if r["config"] == "mixed"), key=lambda r: r["k"])
    if not reqs:
        continue
    eng = {r["engine_req_id"]: r["k"] for r in reqs}
    per = {r["k"]: {"load": 0, "save": 0, "load_b": 0, "save_b": 0} for r in reqs}
    events = []
    hk = os.path.join(d, tag + "kvhook.json")
    for rec in load(hk) if os.path.exists(hk) else []:
        if "mixed" not in (rec.get("window") or ""):
            continue
        for rid, kind, tok, b in moves(rec):
            k = eng.get(rid)
            if k is None:
                continue
            per[k][kind] += tok
            per[k][kind + "_b"] += b
            events.append((rec["wall_ns"], b))
    bins = []
    if events:
        t0 = min(t for t, _ in events)
        bins = [0] * (1 + (max(t for t, _ in events) - t0) // BIN_NS)
        for t, b in events:
            bins[(t - t0) // BIN_NS] += b
    parts = tag[len(prefix) :].rstrip(".").split(".")
    key = parts[0] + ("#" + parts[1] if len(parts) > 1 else "")
    runs[key] = {"field": parts[0], "tag": tag, "reqs": {r["k"]: r for r in reqs}, "per": per, "bins": bins}
if "orig" not in runs:
    sys.exit(f"no recorded run (tag with 'orig') among {prefix}*requests.json in {d}")


def summary(R):
    rs = list(R["reqs"].values())
    span = max(r["t_finish"] for r in rs) - min(r["t_submit"] for r in rs)
    ttft = sorted(r["ttft_ms"] for r in rs if r["ttft_ms"] is not None)
    prompt = sum(r["prompt_tokens"] for r in rs)
    cached = sum(r.get("num_cached_tokens") or 0 for r in rs)
    return {
        "n": len(rs),
        "tput": len(rs) / span,
        "ttft": statistics.median(ttft),
        "ttft90": ttft[int(0.9 * (len(ttft) - 1))],
        "cached": cached / prompt,
        "n_load": sum(1 for v in R["per"].values() if v["load"]),
        "gib_load": sum(v["load_b"] for v in R["per"].values()) / 2**30,
        "gib_save": sum(v["save_b"] for v in R["per"].values()) / 2**30,
        "peak": max(R["bins"], default=0) / 1e9 / (BIN_NS / 1e9),
    }


recorded = runs["orig"]
so = summary(recorded)
print(f"# Experiment B: {prefix}*  (recorded run {recorded['tag']}, {so['n']} requests)\n")
print(
    "| Run | Replay uses | TTFT median / p90 ms | Throughput req/s | Prompt tokens not recomputed "
    "| Requests with a load "
    "| KV loaded GiB | KV stored GiB | Peak GPU-memory traffic GB/s | TTFT error per request (median) "
    "| Load / no-load matches | Traffic profile error, 100 ms / 1 s bins |"
)
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
ORDER = [k for f in FIELDS for k in sorted(runs) if runs[k]["field"] == f]
SPREAD = {}
for key in ORDER:
    R, s = runs[key], summary(runs[key])
    row = [
        key,
        FIELDS[R["field"]],
        f"{s['ttft']:.1f} / {s['ttft90']:.0f}",
        f"{s['tput']:.2f}",
        f"{100 * s['cached']:.1f}%",
        f"{s['n_load']} of {s['n']}",
        f"{s['gib_load']:.2f}",
        f"{s['gib_save']:.2f}",
        f"{s['peak']:.1f}",
    ]
    if key == "orig":
        row += ["reference", "reference", "reference"]
    else:
        common = [k for k in recorded["reqs"] if k in R["reqs"]]
        err = [
            abs(R["reqs"][k]["ttft_ms"] - recorded["reqs"][k]["ttft_ms"]) / recorded["reqs"][k]["ttft_ms"]
            for k in common
        ]
        same = sum(1 for k in common if (recorded["per"][k]["load"] > 0) == (R["per"][k]["load"] > 0))
        a, b = recorded["bins"], R["bins"]
        n = max(len(a), len(b))
        a, b = a + [0] * (n - len(a)), b + [0] * (n - len(b))
        prof = sum(abs(x - y) for x, y in zip(a, b, strict=True)) / max(sum(a), 1)
        a1 = [sum(a[i : i + 10]) for i in range(0, n, 10)]
        b1 = [sum(b[i : i + 10]) for i in range(0, n, 10)]
        prof1 = sum(abs(x - y) for x, y in zip(a1, b1, strict=True)) / max(sum(a1), 1)
        err = sorted(err)
        row += [
            f"{100 * statistics.median(err):.1f}% (p90 {100 * err[int(0.9 * (len(err) - 1))]:.1f}%)",
            f"{same} of {len(common)}",
            f"{100 * prof:.0f}% / {100 * prof1:.0f}%",
        ]
        SPREAD.setdefault(R["field"], []).append((s, statistics.median(err), prof1, same))
    print("| " + " | ".join(map(str, row)) + " |")


def span(xs, fmt):
    return f"{fmt(min(xs))} to {fmt(max(xs))}"


if any(len(v) > 1 for v in SPREAD.values()):
    print("\nRange over repeated runs of the same replay:\n")
    for f, v in SPREAD.items():
        if len(v) < 2:
            continue
        print(
            f"- {f} ({len(v)} runs): TTFT median {span([x[0]['ttft'] for x in v], lambda y: f'{y:.1f}')} ms; "
            f"not recomputed {span([x[0]['cached'] for x in v], lambda y: f'{100 * y:.1f}%')}; "
            f"requests with a load {span([x[0]['n_load'] for x in v], str)}; "
            f"KV loaded {span([x[0]['gib_load'] for x in v], lambda y: f'{y:.2f}')} GiB; "
            f"KV stored {span([x[0]['gib_save'] for x in v], lambda y: f'{y:.2f}')} GiB; "
            f"TTFT error median {span([x[1] for x in v], lambda y: f'{100 * y:.1f}%')}; "
            f"profile error 1 s {span([x[2] for x in v], lambda y: f'{100 * y:.0f}%')}"
        )
print(
    "\nKV loaded and stored are derived from the connector hook's token counts (loads: tokens x 28 KiB; stores: full "
    "256-token chunks x 7,340,032 B), not measured copy sizes. Peak traffic is the largest 100 ms bin of those bytes, "
    "placed at the start time of each connector call: a proxy, not a measured bandwidth."
)
print(
    "\nTraffic profile error: sum over bins of |replay - recorded| bytes, divided by the recorded total "
    "(0% = same traffic at the same times; bins aligned at each run's first transfer). The A/A row (full) is the "
    "floor: two runs of the same workload never move KV at exactly the same moments."
)
