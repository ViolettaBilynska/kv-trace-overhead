#!/usr/bin/env python3
"""Check that the chunk keys recorded by the L4 hook carry the prompts' prefix-sharing structure.

Usage: l4_chain_check.py TRACES_DIR PREFIX    (e.g. work/traces mx2.)
"""

import glob
import json
import os
import sys

d, prefix = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "mx2.")
CHUNK = 256


def load(p):
    with open(p) as f:
        return json.load(f)


def run(tag):
    rq = load(os.path.join(d, tag + "requests.json"))
    reqs = {r["k"]: r for r in rq["requests"] if r["config"] == "mixed"}
    l4p = os.path.join(d, tag + "l4hook.json")
    recs = load(l4p) if os.path.exists(l4p) else None
    look, nlook, ops = {}, {}, {}
    for r in recs or []:
        op, rid, chunks = r[0], r[2], r[6]
        if op == "lookup":
            nlook[rid] = nlook.get(rid, 0) + 1
            if rid not in look:
                look[rid] = [(c[0], c[1], c[2]) for c in chunks]
        else:
            ops.setdefault(rid, []).append((op, [(c[0], c[1], c[2]) for c in chunks]))
    chain = {}
    for k, r in reqs.items():
        ch = look.get(r["engine_req_id"])
        if ch is not None:
            chain[k] = [c[2] for c in ch[: r["prompt_tokens"] // CHUNK]]
    return {
        "tag": tag,
        "reqs": reqs,
        "recs": recs,
        "look": look,
        "nlook": nlook,
        "ops": ops,
        "chain": chain,
        "seed": rq.get("env", {}).get("PYTHONHASHSEED"),
    }


def one_to_one(pairs):
    """For (a, b) pairs at the same (request, chunk): how many a map to several b, and the reverse."""
    ab, ba = {}, {}
    for a, b in pairs:
        ab.setdefault(a, set()).add(b)
        ba.setdefault(b, set()).add(a)
    return sum(1 for v in ab.values() if len(v) > 1), sum(1 for v in ba.values() if len(v) > 1), len(ab), len(ba)


recorded = run(prefix + "orig.")
if recorded["recs"] is None:
    sys.exit(f"no {prefix}orig.l4hook.json in {d}: run run_mixed.sh with L4=1")
print(f"\n## Chunk keys recorded by L4 vs the prompts ({prefix}orig., PYTHONHASHSEED={recorded['seed']})\n")
n = len(recorded["reqs"])
full_len = sum(
    1
    for k, r in recorded["reqs"].items()
    if k in recorded["chain"] and len(recorded["chain"][k]) == r["prompt_tokens"] // CHUNK
)
multi = sum(1 for k, r in recorded["reqs"].items() if recorded["nlook"].get(r["engine_req_id"], 0) > 1)
print(
    f"- Requests with an L4 lookup record: {len(recorded['chain'])} of {n}; more than one lookup: {multi}; "
    f"chain covers all full chunks of the prompt: {full_len} of {n}"
)
pairs, extra = [], 0
for k, r in recorded["reqs"].items():
    spec = r.get("spec", {}).get("chunk_hashes", [])
    ch = recorded["chain"].get(k, [])
    pairs += list(zip(ch, spec, strict=False))  # length differences counted below
    extra += abs(len(ch) - len(spec))
a, b, na, nb = one_to_one(pairs)
print(
    f"- L4 keys vs keys computed from the prompt tokens, chunk by chunk ({len(pairs)} chunks, "
    f"length differences {extra}): "
    f"{na} distinct L4 keys, {nb} distinct prompt keys; L4 keys with more than one prompt key: {a}; "
    f"prompt keys with more than one L4 key: {b}"
)
inside, total, wrong = 0, 0, []
for k, r in recorded["reqs"].items():
    lk = {(s, e): h for s, e, h in recorded["look"].get(r["engine_req_id"], [])}
    for op, chunks in recorded["ops"].get(r["engine_req_id"], []):
        for s, e, h in chunks:
            total += 1
            if lk.get((s, e)) == h:
                inside += 1
            elif len(wrong) < 3:
                wrong.append((k, op, s, e))
print(
    f"- Store / retrieve keys that equal the request's lookup key for the same token range: {inside} of {total}"
    + (f"; first mismatches (request, op, start, end): {wrong}" if wrong else "")
)
unmatched = sum(
    1
    for r in recorded["recs"]
    if r[0] != "lookup" and r[2] not in {q["engine_req_id"] for q in recorded["reqs"].values()}
)
print(f"- L4 store / retrieve records whose request id is not a request of the run: {unmatched}")

others = sorted(os.path.basename(p)[: -len("l4hook.json")] for p in glob.glob(os.path.join(d, prefix + "*l4hook.json")))
others = [t for t in others if t != prefix + "orig."]
if others:
    print("\n## Sharing structure of each replay vs the recorded run (L4 keys, request by request, chunk by chunk)\n")
    print(
        "| Run | Requests with a chain | Chunks compared | Replay keys with more than one recorded key | "
        "Recorded keys with more than one replay key | Distinct keys replay / recorded "
        "| Keys equal to the recorded run's |"
    )
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for t in others:
        R = run(t)
        pairs = []
        for k in recorded["chain"]:
            if k in R["chain"]:
                pairs += list(zip(R["chain"][k], recorded["chain"][k], strict=False))
        a, b, na, nb = one_to_one(pairs)
        eq = sum(1 for x, y in pairs if x == y)
        print(
            f"| {t} | {len(R['chain'])} of {len(R['reqs'])} | {len(pairs)} | {a} | {b} | {na} / {nb} "
            f"| {eq} of {len(pairs)} |"
        )
    print(
        "\nA replay with the recorded sharing structure has 0 in both 'more than one' columns and the same number of "
        "distinct keys. Equal keys across processes need the same prompt tokens and the same NONE_HASH "
        "(PYTHONHASHSEED)."
    )
