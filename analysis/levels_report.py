#!/usr/bin/env python3
"""Experiment 1 report: latency overhead of each trace level.

Usage: levels_report.py TRACES_DIR [TAG_PREFIX]    (e.g. work/traces lv.c1.)
"""

import glob
import json
import os
import random
import statistics
import sys

d = sys.argv[1]
prefix = sys.argv[2] if len(sys.argv) > 2 else "lv."
LEVEL = {
    "none": "L0 none",
    "none2": "L0 again (A/A)",
    "stats": "L1 phases (vLLM stats)",
    "stats2": "L1 again (A/A)",
    "hooksum": "L2 phases + volume",
    "hook": "L3 hook per call",
    "hookstr": "L3, records as strings",
    "l4": "L4 LMCache chunk keys",
    "kineto": "L5 Kineto",
    "kineto+et": "L6 Kineto + host ET",
    "lite": "L2+L4 together",
    "lite3": "L3+L4 together",
    "stats+lite": "L2+L4 on top of L1",
    "stats+lite3": "L3+L4 on top of L1",
}
STATS_NAME = {"none": "stats", "none2": "stats2", "lite": "stats+lite", "lite3": "stats+lite3"}
rng = random.Random(0)


def load(p):
    with open(p) as f:
        return json.load(f)


def ratio_ci(a, b, n=2000):
    """median(b) / median(a) - 1 with a 95% bootstrap interval, in percent."""
    if len(a) < 3 or len(b) < 3:
        return None, None, None
    point = statistics.median(b) / statistics.median(a) - 1
    boots = sorted(
        statistics.median(rng.choices(b, k=len(b))) / statistics.median(rng.choices(a, k=len(a))) - 1 for _ in range(n)
    )
    return 100 * point, 100 * boots[int(0.025 * n)], 100 * boots[int(0.975 * n)]


def fmt(t):
    p, lo, hi = t
    return "n/a" if p is None else f"{p:+.1f}% [{lo:+.1f}, {hi:+.1f}]"


procs = {}
for p in sorted(glob.glob(os.path.join(d, prefix + "*requests.json"))):
    tag = os.path.basename(p)[: -len("requests.json")]
    j = load(p)
    stats = j["args"].get("vllm_stats", False)
    reqs = [r for r in j["requests"] if r["config"] not in ("warmup", "fill", "overhead")]
    by = {}
    for r in reqs:
        c = STATS_NAME.get(r["config"], r["config"]) if stats else r["config"]
        by.setdefault(c, []).append(r)
    procs[tag] = {"stats": stats, "by": by, "conc": j["args"].get("concurrency", 1)}
if not procs:
    sys.exit(f"no {prefix}*requests.json in {d}")


def col(rs, k):
    return [r[k] for r in rs if r.get(k) is not None]


print(f"# Experiment A: {prefix}*  ({len(procs)} processes: {', '.join(procs)})\n")
print("## Per process (overhead of end-to-end latency vs none in the same process, 95% bootstrap)\n")


def tput(rs):
    """Median over rounds of requests per second, from the first submit to the last finish."""
    per = {}
    for r in rs:
        per.setdefault(r["rnd"], []).append(r)
    return statistics.median(
        len(x) / (max(r["t_finish"] for r in x) - min(r["t_submit"] for r in x)) for x in per.values()
    )


print(
    "| Process | Level | n | TTFT ms | TPOT ms | E2E median ms | E2E mean ms | Overhead E2E median | Overhead TTFT "
    "| Throughput req/s (vs none) |"
)
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for tag, P in procs.items():
    base = P["by"].get("none") or P["by"].get("stats")
    for c, rs in P["by"].items():
        e2e = col(rs, "e2e_ms")
        row = [
            tag,
            LEVEL.get(c, c),
            len(rs),
            f"{statistics.median(col(rs, 'ttft_ms')):.1f}",
            f"{statistics.median(col(rs, 'tpot_ms')):.2f}",
            f"{statistics.median(e2e):.1f}",
            f"{statistics.mean(e2e):.1f}",
        ]
        tp, tp0 = tput(rs), tput(base)
        if rs is base:
            row += ["baseline", "baseline", f"{tp:.2f}"]
        else:
            row += [
                fmt(ratio_ci(col(base, "e2e_ms"), e2e)),
                fmt(ratio_ci(col(base, "ttft_ms"), col(rs, "ttft_ms"))),
                f"{tp:.2f} ({100 * (tp / tp0 - 1):+.1f}%)",
            ]
        print("| " + " | ".join(map(str, row)) + " |")

p0 = [t for t, P in procs.items() if not P["stats"]]
p1 = [t for t, P in procs.items() if P["stats"]]
print("\n## Across processes (L1 needs a separate process: vLLM stats are fixed when the engine starts)\n")


def pool(tags, c, k):
    return [x for t in tags for x in col(procs[t]["by"].get(c, []), k)]


def pmed(t, c, k="e2e_ms"):
    xs = col(procs[t]["by"].get(c, []), k)
    return statistics.median(xs) if xs else None


for i in range(len(p0)):
    for j in range(i + 1, len(p0)):
        print(
            f"- Noise floor, none in {p0[i]} vs none in {p0[j]}: E2E "
            f"{fmt(ratio_ci(pool([p0[i]], 'none', 'e2e_ms'), pool([p0[j]], 'none', 'e2e_ms')))}"
        )
for label, tags, c in (
    ("Plain processes, none (no vLLM stats)", p0, "none"),
    ("Stats processes, none (= L1 alone)", p1, "stats"),
):
    meds = [m for m in (pmed(t, c) for t in tags) if m is not None]
    if meds:
        print(
            f"- {label}: median E2E per process "
            + ", ".join(f"{m:.1f}" for m in meds)
            + " ms"
            + (f"; spread (max / min - 1) {100 * (max(meds) / min(meds) - 1):.1f}%" if len(meds) > 1 else "")
        )
if p0 and p1:
    b_e = statistics.mean(pmed(t, "none") for t in p0)
    b_t = statistics.mean(pmed(t, "none", "ttft_ms") for t in p0)
    print(
        f"- Requests pooled (ignores the process-to-process spread, so its interval is too narrow): L1 E2E "
        f"{fmt(ratio_ci(pool(p0, 'none', 'e2e_ms'), pool(p1, 'stats', 'e2e_ms')))}"
    )
    for c, label in (("stats", "L1 alone"), ("stats+lite", "L1+L2+L4 together"), ("stats+lite3", "L1+L3+L4 together")):
        ts = [t for t in p1 if procs[t]["by"].get(c)]
        if not ts:
            continue
        e = [pmed(t, c) for t in ts]
        tt = [pmed(t, c, "ttft_ms") for t in ts]
        print(
            f"- {label} vs plain none, mean of per-process medians ({len(ts)} vs {len(p0)} processes): E2E "
            f"{100 * (statistics.mean(e) / b_e - 1):+.1f}%, TTFT {100 * (statistics.mean(tt) / b_t - 1):+.1f}%; "
            f"per stats process vs the plain mean: " + ", ".join(f"{100 * (x / b_e - 1):+.1f}%" for x in e)
        )
    print("  These compare different processes: read them against the spread between plain processes above.")

print("\n## Drift over the run: median E2E per rep, relative to none in the same rep\n")
for tag, P in procs.items():
    base = P["by"].get("none") or P["by"].get("stats")
    bm = {}
    for r in base:
        bm.setdefault(r["rep"], []).append(r["e2e_ms"])
    for c, rs in P["by"].items():
        if rs is base:
            continue
        cm = {}
        for r in rs:
            cm.setdefault(r["rep"], []).append(r["e2e_ms"])
        reps = sorted(k for k in cm if k in bm)
        print(
            f"- {tag} {LEVEL.get(c, c)}: "
            + " ".join(f"{100 * (statistics.median(cm[k]) / statistics.median(bm[k]) - 1):+.1f}" for k in reps)
            + " (%)"
        )
gcs = sorted(glob.glob(os.path.join(d, prefix + "*gclog.json")))
if gcs:
    print("\n## Python garbage collection per level (--gc-log)\n")
    print("| Process | Level | Gen-2 collections | Gen-2 pause ms (median / max) | All GC ms per request |")
    print("| --- | --- | --- | --- | --- |")
    for p in gcs:
        tag = os.path.basename(p)[: -len("gclog.json")]
        if tag not in procs:
            continue
        log = load(p)
        for c, rs in procs[tag]["by"].items():
            raw = "none" if c == "stats" else ("none2" if c == "stats2" else c)
            mine = [x for x in log if x[0] == raw]
            g2 = [x[3] / 1e6 for x in mine if x[2] == 2]
            print(
                f"| {tag} | {LEVEL.get(c, c)} | {len(g2)} | "
                + (f"{statistics.median(g2):.1f} / {max(g2):.1f}" if g2 else "none")
                + f" | {sum(x[3] for x in mine) / 1e6 / max(len(rs), 1):.2f} |"
            )

print("\n## Records per request and throughput\n")
for tag, P in procs.items():
    hk = os.path.join(d, tag + "kvhook.json")
    if os.path.exists(hk):
        recs = load(hk)
        for c, w in (("hook", "ovh_h"), ("hookstr", "ovh_t")):
            n_hook = len(P["by"].get(c, []))
            if not n_hook:
                continue
            mine = [r for r in recs if w in (r.get("window") or "")]
            size = sum(len(json.dumps(r, separators=(",", ":"))) for r in mine)
            print(
                f"- {tag}: {LEVEL[c]}: {len(mine)} records for {n_hook} requests = "
                f"{len(mine) / n_hook:.1f} per request; "
                f"{size / 1024 / n_hook:.1f} KiB per request as compact JSON"
            )
        for c, w in (("lite3", "lite3_h"), ("stats+lite3", "lite3_h")):
            n_hook = len(P["by"].get(c, []))
            if not n_hook:
                continue
            mine = [r for r in recs if w in (r.get("window") or "")]
            size = sum(len(json.dumps(r, separators=(",", ":"))) for r in mine)
            print(
                f"- {tag}: {LEVEL[c]}, L3 part: {len(mine)} records for {n_hook} requests = "
                f"{len(mine) / n_hook:.1f} per request; "
                f"{size / 1024 / n_hook:.1f} KiB per request as compact JSON"
            )
    l4p = os.path.join(d, tag + "l4hook.json")
    if os.path.exists(l4p):
        l4recs = load(l4p)
        for c, w in (
            ("l4", "ovh_l"),
            ("lite", "lite_l"),
            ("stats+lite", "lite_l"),
            ("lite3", "lite3_l"),
            ("stats+lite3", "lite3_l"),
        ):
            n4 = len(P["by"].get(c, []))
            if not n4:
                continue
            recs = [r for r in l4recs if w in (r[1] or "")]
            size = sum(len(json.dumps(r, separators=(",", ":"))) for r in recs)
            print(
                f"- {tag}: {LEVEL[c]}{'' if c == 'l4' else ', L4 part'}: {len(recs)} records for {n4} requests = "
                f"{len(recs) / n4:.1f} per request; "
                f"{sum(len(r[6]) for r in recs) / n4:.1f} chunk keys and {size / 1024 / n4:.1f} KiB per request"
            )
    hs = os.path.join(d, tag + "kvhook_sum.json")
    sums = load(hs) if os.path.exists(hs) else {}
    for w, lab in (("ovh_s", "L2"), ("lite_s", "L2 part of L2+L4")):
        mine = [v for v in sums.values() if w in (v.get("window") or "")]
        if not mine:
            continue
        kinds = {}
        for v in mine:
            kinds[(v["load_tokens"], v["save_tokens"])] = kinds.get((v["load_tokens"], v["save_tokens"]), 0) + 1
        size = sum(len(json.dumps(v, separators=(",", ":"))) for v in mine)
        print(
            f"- {tag}: {lab}: {len(mine)} summaries, {size / len(mine):.0f} B per request as compact JSON; "
            f"by (load tokens, save tokens): {kinds}"
        )
    ov = os.path.join(d, tag + "overhead.json")
    tb = load(ov).get("trace_bytes", {}) if os.path.exists(ov) else {}
    b = P["by"].get("none") or P["by"].get("stats") or []
    n_round = len(b) / max(len({r["rnd"] for r in b}), 1) or 1  # requests per round
    for lvl, keys in (("L5 Kineto", ("device.ovh_k",)), ("L6 Kineto + host ET", ("host.ovh_ket", "device.ovh_ket"))):
        parts = []
        for key in keys:
            sizes = [v for k, v in tb.items() if k.startswith(key) and k[len(key) :].isdigit()]
            if sizes:
                parts.append(f"{key.split('.')[0]} {statistics.median(sizes) / 1024 / n_round:.0f} KiB")
        if parts:
            print(f"- {tag}: {lvl} trace per request: " + " + ".join(parts))
    rounds = {}
    for c, rs in P["by"].items():
        for r in rs:
            rounds.setdefault((c, r["rnd"]), []).append(r)
    tp = {}
    for (c, _), rs in rounds.items():
        span = max(r["t_finish"] for r in rs) - min(r["t_submit"] for r in rs)
        tp.setdefault(c, []).append(len(rs) / span)
    print(
        f"- {tag}: concurrency {P['conc']}, median throughput per round (req/s): "
        + ", ".join(f"{LEVEL.get(c, c)} {statistics.median(v):.2f}" for c, v in tp.items())
    )

print("\n## Ranges over processes (point estimates vs none in the same process; intervals: lowest and highest bound)\n")
ORDER = [
    "none2",
    "stats2",
    "hooksum",
    "hook",
    "hookstr",
    "l4",
    "lite",
    "lite3",
    "stats+lite",
    "stats+lite3",
    "kineto",
    "kineto+et",
]


def point_range(xs):
    return f"{min(x[0] for x in xs):+.1f}% to {max(x[0] for x in xs):+.1f}%"


def bound_range(xs):
    return f"{min(x[1] for x in xs):+.1f}% to {max(x[2] for x in xs):+.1f}%"


def point(P, c):
    """Overhead point estimate of config c vs none in process P, or None if c did not run there."""
    return ratio_ci(col(P["by"]["none"], "e2e_ms"), col(P["by"][c], "e2e_ms"))[0] if c in P["by"] else None


print("| Level | Processes | E2E median overhead | 95% bounds | TTFT overhead | 95% bounds |")
print("| --- | --- | --- | --- | --- | --- |")
for c in ORDER:
    e, t = [], []
    for P in procs.values():
        base = P["by"].get("none") or P["by"].get("stats")
        if c in P["by"] and P["by"][c] is not base:
            e.append(ratio_ci(col(base, "e2e_ms"), col(P["by"][c], "e2e_ms")))
            t.append(ratio_ci(col(base, "ttft_ms"), col(P["by"][c], "ttft_ms")))
    e, t = [x for x in e if x[0] is not None], [x for x in t if x[0] is not None]
    if not e:
        continue
    print(
        f"| {LEVEL.get(c, c)} | {len(e)} | {point_range(e)} | {bound_range(e)} | {point_range(t)} | {bound_range(t)} |"
    )
adds = []
for tag, P in procs.items():
    if P["stats"]:
        continue
    for combo, parts in (("lite", ("hooksum", "l4")), ("lite3", ("hook", "l4"))):
        if point(P, combo) is not None and all(point(P, x) is not None for x in parts):
            adds.append(
                f"{tag} {LEVEL[combo]} {point(P, combo):+.1f}% vs sum of its parts measured alone "
                f"({', '.join(f'{LEVEL[x]} {point(P, x):+.1f}%' for x in parts)}) = "
                f"{sum(point(P, x) for x in parts):+.1f}%"
            )
if adds:
    print("\nAdditivity (same process):\n")
    for a in adds:
        print(f"- {a}")
