#!/usr/bin/env python3
"""CS-10038: run the pruned exhaustive search (concat_search.c) for base 10.

Builds concat_search with gcc, runs every configuration in CONFIGS one after
another (single process), and writes
  search_results.json          survivor counts, node counts, solution counts, timings
  solutions/e<e>_d<d>.txt      every primitive solution n < 10^Lmax (one per line,
                               decimal, followed by its number of distinct digits)
Deterministic: no randomness. Usage: python3 run_search.py  (from this folder)
"""
import json, os, subprocess, sys, time, platform
HERE = os.path.dirname(os.path.abspath(__file__))
# (exponent e, digit budget d, depth Lmax, allowed-set or None)
CONFIGS = [
    (2, 1, 60, None), (2, 2, 60, None), (2, 3, 32, None), (2, 4, 18, None),
    (3, 1, 60, None), (3, 2, 60, None), (3, 3, 40, None), (3, 4, 20, None),
    (2, None, 22, "012"),   # cross-check against OEIS A136808
    (2, None, 19, "0123"),  # cross-check against OEIS A136809 (b-file: all terms <= 19 digits)
]

def main():
    exe = os.path.join(HERE, "concat_search")
    subprocess.run(["gcc", "-O2", "-o", exe, os.path.join(HERE, "concat_search.c")], check=True)
    os.makedirs(os.path.join(HERE, "solutions"), exist_ok=True)
    out = {"base": 10, "engine": "concat_search.c (gcc -O2)", "machine": platform.machine(),
           "note": "Only primitive n (not divisible by 10) are searched; every solution is m*10^j with m primitive, since D(10m) = D(m) u {0}.",
           "runs": []}
    for e, d, L, allow in CONFIGS:
        args = [exe, "10", str(e), str(d or 0), str(L)] + ([allow] if allow else [])
        t0 = time.time()
        res = subprocess.run(args, check=True, capture_output=True, text=True).stdout
        wall = time.time() - t0
        sols, surv, nodes = [], {}, None
        for line in res.splitlines():
            k, *rest = line.split()
            if k == "S": sols.append((int(rest[0]), int(rest[1])))
            elif k == "C": surv[int(rest[0])] = int(rest[1])
            elif k == "N": nodes = int(rest[0])
        sols.sort()
        name = f"e{e}_d{d}" if allow is None else f"e{e}_allowed{allow}"
        with open(os.path.join(HERE, "solutions", name + ".txt"), "w") as f:
            for n, c in sols: f.write(f"{n} {c}\n")
        by = {}
        for n, c in sols: by[c] = by.get(c, 0) + 1
        run = {"name": name, "exponent": e, "digit_budget": d, "allowed_digits": allow,
               "depth_Lmax": L, "certified_bound": f"all primitive n < 10^{L}",
               "solutions_total": len(sols), "solutions_by_distinct_digits": {str(k): by[k] for k in sorted(by)},
               "survivors_by_depth": [surv[i] for i in range(1, L + 1)], "nodes": nodes,
               "tree_empty_at_depth": next((i for i in range(1, L + 1) if surv[i] == 0), None),
               "wall_seconds": round(wall, 1), "solutions_file": f"solutions/{name}.txt"}
        if len(sols) <= 60: run["solutions"] = [n for n, _ in sols]
        out["runs"].append(run)
        print(name, len(sols), "sols", nodes, "nodes", round(wall, 1), "s", flush=True)
    with open(os.path.join(HERE, "search_results.json"), "w") as f:
        json.dump(out, f, indent=1)

if __name__ == "__main__":
    main()
