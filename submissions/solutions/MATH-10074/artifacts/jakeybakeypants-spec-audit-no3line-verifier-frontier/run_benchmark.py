#!/usr/bin/env python3
"""MATH-10074 benchmark: verifier tests, known frontier, class counts, own search.

Run from this folder:  python3 run_benchmark.py
Needs: Python 3 (standard library) and a C compiler (cc). No network.
Writes benchmark_results.json and found_solutions.json.
Deterministic: every search uses a fixed seed and a fixed node budget, so the
node counts and the configurations found do not depend on machine speed.
Runtime: about 1 CPU-minute (measured 2026-11-30 on a shared 4-core machine).

Steps
 1. Verifier tests: verify_no3.check (direction hashing) against brute-force
    cross products on random point sets and on damaged known solutions.
 2. Known frontier: every configuration in known_solutions.json (one per n,
    taken from Flammenkamp's database) is verified both ways.
 3. Completeness check of search_bt: the number of configurations it
    enumerates in the classes rot4 (even n) / rct4 (odd n) is compared with
    the counts in Flammenkamp's table (2026-10-28).
 4. Own search: search_bt finds a configuration for every n <= 32 whose class
    is not empty; each is verified both ways and saved.
"""
import json
import os
import random
import re
import subprocess
import sys
import time

import verify_no3

HERE = os.path.dirname(os.path.abspath(__file__))

# Flammenkamp, "Number of Solutions of the No-Three-in-Line Problem on Small
# Grids", table.html dated 2026-10-28: columns o (rot4), * (full), c (rct4).
TABLE_ROT4 = {2: 0, 4: 0, 6: 3, 8: 4, 10: 6, 12: 4, 14: 13, 16: 13, 18: 7, 20: 16, 22: 8}
TABLE_FULL = {2: 1, 4: 1, 10: 1}
TABLE_RCT4 = {3: 1, 5: 0, 7: 0, 9: 1, 11: 0, 13: 0, 15: 0, 17: 1, 19: 2, 21: 1, 23: 1}


def expected_count(n):
    """Configurations (not classes) that search_bt must enumerate for n.
    Even n: each class with exactly quarter-turn symmetry appears twice (itself
    and its mirror image), each fully symmetric class once.
    Odd n: each rct4 class has only the half turn as symmetry, so it appears in
    4 positions; the single n = 3 configuration also has both diagonal
    reflections and appears in 2."""
    if n % 2 == 0:
        return 2 * TABLE_ROT4[n] + TABLE_FULL.get(n, 0)
    return 2 if n == 3 else 4 * TABLE_RCT4[n]


def both_ways(n, pts):
    ok, msg, _ = verify_no3.check(n, pts)
    if not ok and "three points" not in msg:
        return ok, None, msg          # format failure: brute force not applicable
    bok, _ = verify_no3.check_brute(n, pts)
    return ok, bok, msg


def step_verifier_tests(known):
    rng = random.Random(10074)
    res = {"random_sets": 0, "random_sets_valid": 0, "disagreements": 0}
    for _ in range(4000):
        n = rng.randint(3, 9)
        cells = [(x, y) for x in range(n) for y in range(n)]
        pts = [list(p) for p in rng.sample(cells, 2 * n)]
        ok, bok, _ = both_ways(n, pts)
        res["random_sets"] += 1
        res["random_sets_valid"] += bool(ok)
        res["disagreements"] += (ok != bok)
    # damaged copies of known solutions
    dmg = {"moved_point_tests": 0, "moved_point_rejected": 0, "moved_point_still_valid": 0,
           "dropped_point_rejected": 0, "repeated_point_rejected": 0,
           "outside_grid_rejected": 0, "non_integer_rejected": 0, "tests_each": 0}
    for s in known:
        n, pts = verify_no3.decode_flammenkamp(s["code"])
        pts = [list(p) for p in pts]
        dmg["tests_each"] += 1
        dmg["dropped_point_rejected"] += not verify_no3.check(n, pts[1:])[0]
        dmg["repeated_point_rejected"] += not verify_no3.check(n, pts[1:] + [pts[1]])[0]
        dmg["outside_grid_rejected"] += not verify_no3.check(n, pts[1:] + [[n, 0]])[0]
        dmg["non_integer_rejected"] += not verify_no3.check(n, pts[1:] + [[float(pts[0][0]), pts[0][1]]])[0]
        if n > 40 or 2 * n == n * n:      # n = 2 fills the whole grid: nothing to move to
            continue
        taken = {tuple(p) for p in pts}
        for _ in range(10):
            i = rng.randrange(len(pts))
            while True:
                q = (rng.randrange(n), rng.randrange(n))
                if q not in taken:
                    break
            bad = pts[:i] + [list(q)] + pts[i + 1:]
            ok, bok, _ = both_ways(n, bad)
            dmg["moved_point_tests"] += 1
            dmg["moved_point_rejected"] += (not ok)
            dmg["moved_point_still_valid"] += bool(ok)
            res["disagreements"] += (ok != bok)
    res["damaged_known_solutions"] = dmg
    res["pass"] = (res["disagreements"] == 0
                   and all(dmg[k] == dmg["tests_each"] for k in
                           ("dropped_point_rejected", "repeated_point_rejected",
                            "outside_grid_rejected", "non_integer_rejected")))
    return res


def step_known(known):
    rows = []
    for s in known:
        n, pts = verify_no3.decode_flammenkamp(s["code"])
        ok, bok, msg = both_ways(n, [list(p) for p in pts])
        rows.append({"n": n, "points": len(pts), "symmetry": s["symmetry"],
                     "valid": bool(ok and bok and n == s["n"])})
    ns = sorted(r["n"] for r in rows if r["valid"])
    top = ns[-1]
    missing = [n for n in range(2, top + 1) if n not in ns]
    first_open = missing[0] if missing else top + 1
    return {"configurations_checked": len(rows), "all_valid": all(r["valid"] for r in rows),
            "n_with_verified_2n_configuration": ns,
            "largest_n": top, "n_without_one_below_largest": missing,
            "largest_n_with_all_smaller_covered": first_open - 1,
            "first_n_without_a_verified_configuration": first_open,
            "per_n": rows}


def build_search():
    exe = os.path.join(HERE, "search_bt")
    subprocess.run(["cc", "-O2", "-o", exe, os.path.join(HERE, "search_bt.c")], check=True)
    return exe


def run_search(exe, n, seed, max_nodes, first_limit=None):
    cmd = [exe, str(n), str(seed), str(max_nodes), "3600"]
    if first_limit is not None:
        cmd.append(str(first_limit))
    p = subprocess.run(cmd, capture_output=True, text=True)
    st = re.search(r"class=(\w+) seed=\d+ restarts=(\d+) nodes=(\d+) cpu=([\d.]+) result=(\w+)", p.stderr)
    return p.stdout.split(), {"class": st.group(1), "restarts": int(st.group(2)),
                              "nodes": int(st.group(3)), "result": st.group(5)}


def step_counts(exe):
    rows = []
    for n in range(2, 24):
        tok, st = run_search(exe, n, 1, 10 ** 12, 0)
        got = int(tok[2]) if tok and tok[0] == "COUNT" else None
        rows.append({"n": n, "class": st["class"], "enumerated": got,
                     "expected_from_table": expected_count(n), "nodes": st["nodes"],
                     "match": got == expected_count(n)})
    return {"all_match": all(r["match"] for r in rows), "per_n": rows}


def step_own_search(exe):
    rows, sols = [], []
    for n in range(2, 33):
        tok, st = run_search(exe, n, 1, 20_000_000)
        row = {"n": n, "class": st["class"], "seed": 1, "nodes": st["nodes"],
               "restarts": st["restarts"], "result": st["result"]}
        if tok and tok[0] == "SOLUTION":
            v = list(map(int, tok[2:]))
            pts = sorted([v[i], v[i + 1]] for i in range(0, len(v), 2))
            ok, bok, msg = both_ways(n, pts)
            row["verified"] = bool(ok and bok)
            if row["verified"]:
                sols.append({"n": n, "class": st["class"], "points": pts,
                             "code": verify_no3.encode_flammenkamp(n, pts, "o" if n % 2 == 0 else "c")})
        rows.append(row)
    return rows, sols


def main():
    t0 = time.process_time()
    known_doc = json.load(open(os.path.join(HERE, "known_solutions.json")))
    known = known_doc["solutions"]
    out = {"problem_id": "MATH-10074", "script": "run_benchmark.py"}
    out["1_verifier_tests"] = step_verifier_tests(known)
    out["2_known_frontier"] = step_known(known)
    out["2_known_frontier"]["source"] = known_doc["source"]
    out["2_known_frontier"]["source_sha256"] = known_doc["source_sha256"]
    exe = build_search()
    out["3_class_counts_vs_flammenkamp_table"] = step_counts(exe)
    rows, sols = step_own_search(exe)
    found = [r["n"] for r in rows if r.get("verified")]
    empty = [r["n"] for r in rows if r["result"] == "exhausted"]
    out["4_own_search"] = {
        "n_range": [2, 32], "node_budget_per_n": 20_000_000,
        "n_found_and_verified": found,
        "n_class_exhausted_without_solution": empty,
        "n_class_empty_in_flammenkamp_table": sorted(n for n, c in TABLE_RCT4.items() if c == 0),
        "n_budget_hit": [r["n"] for r in rows if r["result"] == "timeout"],
        "per_n": rows}
    out["pass"] = bool(out["1_verifier_tests"]["pass"] and out["2_known_frontier"]["all_valid"]
                       and out["3_class_counts_vs_flammenkamp_table"]["all_match"]
                       and all(r.get("verified", True) for r in rows))
    out["cpu_seconds_python_only"] = round(time.process_time() - t0, 1)
    with open(os.path.join(HERE, "found_solutions.json"), "w") as f:
        json.dump({"note": "Configurations found by search_bt.c in this run (seed 1) and verified "
                           "by verify_no3.py; point = [column, row], 0-based.",
                   "solutions": sols}, f, separators=(",", ":"))
        f.write("\n")
    with open(os.path.join(HERE, "benchmark_results.json"), "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    k = out["2_known_frontier"]
    print("verifier tests pass:", out["1_verifier_tests"]["pass"])
    print("known configurations valid:", k["configurations_checked"], k["all_valid"])
    print("first n without a verified 2n configuration:", k["first_n_without_a_verified_configuration"])
    print("class counts match table:", out["3_class_counts_vs_flammenkamp_table"]["all_match"])
    print("own search found and verified n =", found)
    print("PASS" if out["pass"] else "FAIL")
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
