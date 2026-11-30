#!/usr/bin/env python3
"""Summarise the solution lists by digit set (exact Python integers). Writes analysis.json."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "search_results.json")))
out = {}
for r in R["runs"]:
    if r["allowed_digits"]: continue
    e = r["exponent"]; sets = {}
    for line in open(os.path.join(HERE, r["solutions_file"])):
        n = int(line.split()[0]); k = "".join(sorted(set(str(n)) | set(str(n ** e))))
        c, big = sets.get(k, (0, 0)); sets[k] = (c + 1, max(big, n))
    rows = sorted(sets.items(), key=lambda kv: -kv[1][0])
    out[r["name"]] = {"certified_bound": r["certified_bound"], "distinct_digit_sets": len(sets),
        "by_digit_set": [{"digits": k, "count": c, "largest": str(b)} for k, (c, b) in rows[:25]],
        "largest_solution": str(max((b for _, b in sets.values()), default=0))}
    if r["digit_budget"] == 3:
        o = [(b, k) for k, (c, b) in sets.items() if k not in ("012",)]
        out[r["name"]]["largest_with_digit_set_not_012"] = str(max(o)[0]) + " (" + max(o)[1] + ")" if o else None
json.dump(out, open(os.path.join(HERE, "analysis.json"), "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])
