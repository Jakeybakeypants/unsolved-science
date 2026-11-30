#!/usr/bin/env python3
"""Summarise the n = 75 search attempt and estimate how far out of reach it
was (MATH-10074).

Usage: summarize_attempt.py attempt_logs/*.log
Each log is the stderr of
    NO3_PROGRESS=1 ./search_bt 75 SEED 4000000000000 CPU_LIMIT
and its file name must contain "seed<SEED>". A run that reached its CPU
limit ends with a line "n=75 class=rct4 seed=... nodes=... cpu=... result=...";
a run killed from outside has only its progress lines, and then the last
progress line gives lower limits for its nodes and CPU time.
Reads benchmark_results.json (enumeration node counts) in this folder and
writes attempt_n75.json. The largest partial placement in the logs is
re-checked with verify_no3 (as a set of fewer than 2n points).

Cost estimate (order of magnitude only):
  nodes to a first configuration ~ (nodes to enumerate the class) / (number
  of configurations in the class).
  Enumeration nodes are measured for odd n = 9..23 (benchmark step 3) and
  extended by a straight-line fit of log10(nodes) against n. The number of
  rct4 classes is taken from Flammenkamp's table for n = 43..57 (each class
  appears in 4 positions) and extended the same way. The same rule is
  checked against the scaling scan: it is applied to n = 30..36 and printed
  next to the node counts actually needed there.
"""
import json
import math
import os
import re
import statistics
import sys

import verify_no3

HERE = os.path.dirname(os.path.abspath(__file__))
# Flammenkamp table.html (2026-10-28): rct4 column for odd n, rot4 column for even n.
RCT4 = {25: 3, 27: 9, 29: 8, 31: 5, 33: 14, 35: 23, 37: 21, 39: 33, 41: 35, 43: 63,
        45: 106, 47: 105, 49: 196, 51: 264, 53: 377, 55: 573, 57: 833}
ROT4 = {24: 23, 26: 36, 28: 58, 30: 92, 32: 101, 34: 172, 36: 281, 38: 337, 40: 541,
        42: 746, 44: 1016, 46: 1366, 48: 2124, 50: 3381, 52: 5062, 54: 7696, 56: 10441}


def fit(xs, ys):
    """Least squares y = a + b x; returns (a, b)."""
    mx, my = statistics.mean(xs), statistics.mean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


def main():
    logs = sys.argv[1:]
    runs, best = [], None
    for path in logs:
        text = open(path).read()
        seed = int(re.search(r"seed(\d+)", os.path.basename(path)).group(1))
        fin = re.search(r"n=75 class=(\w+) seed=(\d+) restarts=(\d+) nodes=(\d+) cpu=([\d.]+) result=(\w+)", text)
        if fin:
            assert int(fin.group(2)) == seed
            run = {"seed": seed, "restarts": int(fin.group(3)), "nodes": int(fin.group(4)),
                   "cpu_s": float(fin.group(5)), "result": fin.group(6), "complete": True}
        else:                   # the container was restarted under the run: no final line
            last = re.findall(r"PROGRESS nodes=(\d+) cpu=([\d.]+)", text)[-1]
            run = {"seed": seed, "nodes": int(last[0]), "cpu_s": float(last[1]),
                   "result": "interrupted", "complete": False,
                   "note": "killed by a container restart; nodes and CPU are those of the last "
                           "progress line, so they are lower limits"}
        for m in re.finditer(r"PROGRESS nodes=(\d+) cpu=([\d.]+) PARTIAL 75 (\d+) ([\d ]+)", text):
            k = int(m.group(3))
            v = list(map(int, m.group(4).split()))
            pts = [[v[i], v[i + 1]] for i in range(0, len(v), 2)]
            run["best_partial_points"] = k
            run["best_partial_at_node"] = int(m.group(1))
            if best is None or k > len(best):
                best = pts
        runs.append(run)
    ok, msg, _ = verify_no3.check(75, best, len(best))
    bok, _ = verify_no3.check_brute(75, best)
    nodes_total = sum(r["nodes"] for r in runs)
    cpu_total = sum(r["cpu_s"] for r in runs)
    rate = nodes_total / cpu_total

    bench = json.load(open(os.path.join(HERE, "benchmark_results.json")))
    enum = {r["n"]: r["nodes"] for r in bench["3_class_counts_vs_flammenkamp_table"]["per_n"]}
    est = {}
    for name, par, table, mult in (("rct4 (odd n)", 1, RCT4, 4), ("rot4 (even n)", 0, ROT4, 2)):
        ns = [n for n in enum if n % 2 == par and n >= 9]
        a, b = fit(ns, [math.log10(enum[n]) for n in ns])
        ts = [n for n in table if n >= 43]
        c, d = fit(ts, [math.log10(mult * table[n]) for n in ts])
        est[par] = (a, b, c, d, table, mult)
    a, b, c, d, table, mult = est[1]
    log_enum75 = a + b * 75
    log_cfg75 = c + d * 75
    log_first75 = log_enum75 - log_cfg75
    check_rows = []
    scal = json.load(open(os.path.join(HERE, "scaling_results.json")))
    for row in scal["rows"]:
        n = row["n"]
        if n < 30 or n > 36:
            continue
        ea, eb, _, _, tab, mu = est[n % 2]
        pred = 10 ** (ea + eb * n) / (mu * tab[n])
        check_rows.append({"n": n, "predicted_nodes_to_first": int(pred),
                           "observed_nodes": row["nodes"], "observed_results": row["results"]})
    out = {
        "n": 75, "class": "rct4", "target_points": 150,
        "command": "NO3_PROGRESS=1 ./search_bt 75 SEED 4000000000000 CPU_LIMIT  (CPU_LIMIT 2700 s for the two interrupted runs, 900 s for the two complete ones)",
        "machine": "shared 4-core cloud container, 2026-11-30; two runs at a time",
        "runs_complete": sum(1 for r in runs if r["complete"]),
        "runs_interrupted": sum(1 for r in runs if not r["complete"]),
        "runs": runs, "nodes_total": nodes_total, "cpu_s_total": round(cpu_total, 1),
        "nodes_per_cpu_second": int(rate),
        "result": "no configuration found",
        "best_partial_points": len(best), "best_partial_verified": bool(ok and bok),
        "best_partial_note": "largest partial placement met during the search; a valid no-three-in-line set, "
                             "smaller than the 148 points obtained by truncating the n = 76 configuration",
        "best_partial": best,
        "extrapolation": {
            "rule": "nodes to a first configuration ~ enumeration nodes of the class / configurations in the class",
            "enumeration_nodes_fit": "log10(nodes) = %.3f + %.4f n, from odd n = 9..23 (factor %.2f per step of 2)" % (a, b, 10 ** (2 * b)),
            "configurations_fit": "log10(4 x rct4 classes) = %.3f + %.4f n, from Flammenkamp's table for n = 43..57 (factor %.2f per step of 2)" % (c, d, 10 ** (2 * d)),
            "log10_enumeration_nodes_n75": round(log_enum75, 1),
            "log10_configurations_n75": round(log_cfg75, 1),
            "log10_nodes_to_first_n75": round(log_first75, 1),
            "log10_nodes_spent": round(math.log10(nodes_total), 1),
            "cpu_years_at_measured_rate": float("%.2g" % (10 ** log_first75 / rate / 3.156e7)),
            "shortfall_orders_of_magnitude": round(log_first75 - math.log10(nodes_total), 1),
            "check_against_scan": check_rows,
            "caveat": "Both fits are extrapolated far outside their range (enumeration from n <= 23 to 75); "
                      "treat the result as good to a few orders of magnitude at best."}}
    with open(os.path.join(HERE, "attempt_n75.json"), "w") as f:
        json.dump(out, f, separators=(",", ":"))
        f.write("\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("best_partial",)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
