#!/usr/bin/env python3
"""Scaling scan for search_bt (MATH-10074): how fast does the cost of finding
a first 2n-point configuration grow with n?

For every n in the range and every seed the search runs with a fixed node
budget (deterministic for a given seed, independent of machine load). Every
configuration found is checked with verify_no3 (hashing and brute force)
and one per n is kept.
Usage: scan_scaling.py N_FROM N_TO SEEDS MAX_NODES OUT.json
Runtime of the committed run (22..44, 3 seeds, 3,000,000 nodes): see the
"cpu_s_total" field of the output; about 7.5 CPU-minutes.
"""
import json
import re
import subprocess
import sys
import os

import verify_no3

HERE = os.path.dirname(os.path.abspath(__file__))


def run(n, seed, max_nodes, cpu_cap=600):
    p = subprocess.run([os.path.join(HERE, "search_bt"), str(n), str(seed),
                        str(max_nodes), str(cpu_cap)], capture_output=True, text=True)
    st = re.search(r"class=(\w+) seed=\d+ restarts=(\d+) nodes=(\d+) cpu=([\d.]+) result=(\w+)", p.stderr)
    rec = {"n": n, "seed": seed, "class": st.group(1), "restarts": int(st.group(2)),
           "nodes": int(st.group(3)), "cpu_s": float(st.group(4)), "result": st.group(5)}
    tok = p.stdout.split()
    if tok and tok[0] in ("SOLUTION", "PARTIAL"):
        off = 2 if tok[0] == "SOLUTION" else 3
        v = list(map(int, tok[off:]))
        pts = [[v[i], v[i + 1]] for i in range(0, len(v), 2)]
        required = None if tok[0] == "SOLUTION" else len(pts)
        ok, msg, _ = verify_no3.check(n, pts, required)
        bok, _ = verify_no3.check_brute(n, pts)
        rec["verified"] = bool(ok and bok)
        if tok[0] == "SOLUTION":
            rec["points"] = pts
        else:
            rec["best_partial_points"] = len(pts)
    return rec


def main():
    n0, n1, seeds, max_nodes = map(int, sys.argv[1:5])
    out = sys.argv[5]
    rows, sols = [], {}
    dead = {0: 0, 1: 0}
    for n in range(n0, n1 + 1):
        if dead[n % 2] >= 2:
            continue
        recs = [run(n, s, max_nodes) for s in range(1, seeds + 1)]
        found = [r for r in recs if r["result"] == "found"]
        for r in found:
            assert r["verified"], r
            sols.setdefault(n, r["points"])
        dead[n % 2] = 0 if found else dead[n % 2] + 1
        row = {"n": n, "class": recs[0]["class"], "seeds": seeds, "found": len(found),
               "results": [r["result"] for r in recs],
               "nodes": [r["nodes"] for r in recs],
               "cpu_s": [r["cpu_s"] for r in recs],
               "best_partial_points": [r.get("best_partial_points") for r in recs]}
        rows.append(row)
        print(json.dumps(row), flush=True)
        doc = {"max_nodes_per_run": max_nodes, "seeds_per_n": seeds,
               "stop_rule": "a parity is dropped after two consecutive n with no seed succeeding",
               "cpu_s_total": round(sum(sum(r["cpu_s"]) for r in rows), 1),
               "rows": rows,
               "solutions": [{"n": n, "points": sols[n]} for n in sorted(sols)]}
        with open(out, "w") as f:
            json.dump(doc, f)
            f.write("\n")


if __name__ == "__main__":
    main()
