#!/usr/bin/env python3
"""Check that L4 lookup records carry vLLM's request ids, which the B3L4 replay needs.

Usage: l4_ids_check.py TRACES_DIR TAG    (e.g. work/traces l4.c1.p0_1.)
"""

import json
import os
import sys

d, tag = sys.argv[1], sys.argv[2]
with open(os.path.join(d, tag + "requests.json")) as f:
    reqs = json.load(f)["requests"]
with open(os.path.join(d, tag + "l4hook.json")) as f:
    recs = json.load(f)
ids = {r["engine_req_id"]: r for r in reqs}
look = [x for x in recs if x[0] == "lookup"]
match = [x for x in look if x[2] in ids]
print(
    f"lookup records: {len(look)}; with a request id of this run: {len(match)}; "
    f"configs of the matched requests: {sorted({ids[x[2]]['config'] for x in match})}"
)
if look:
    x = look[0]
    print(
        f"first lookup: id {x[2]!r}, {len(x[6])} chunks, key type {type(x[6][0][2]).__name__ if x[6] else None}, "
        f"first chunk {x[6][0][:2] if x[6] else None}"
    )
ok = sum(1 for x in match if len(x[6]) == ids[x[2]]["prompt_tokens"] // 256)
print(f"lookups whose chunk count = prompt tokens // 256: {ok} of {len(match)}")
