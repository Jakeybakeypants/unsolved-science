#!/usr/bin/env python3
"""SAT search for 2n-point no-three-in-line configurations (MATH-10074).

The search is restricted to the two symmetry classes in which every recent
record was found (Flammenkamp's notation):
  even n: rot4 - invariant under a quarter turn about the grid centre;
  odd  n: rct4 - invariant under a quarter turn except on the two long
          diagonals, where only the half turn is required.
One Boolean variable per block of points (a quarter-turn orbit, or a
half-turn pair on a long diagonal for odd n).
Clauses:
  * every row holds exactly two points (columns follow by symmetry);
  * every grid line with at least three grid points holds at most two chosen
    points: all 3-subsets as clauses when the line meets at most DIRECT
    blocks, a sequential-counter at-most-2 otherwise.
A model is decoded to points and re-checked with verify_no3.check before it
is reported, so a wrong encoding cannot produce a false solution; "UNSAT"
or a timeout says nothing about solutions outside the symmetry class.

Usage: search_sat.py N [--timeout SECONDS] [--seed S] [--solver NAME]
       [--out FILE]
   or: search_sat.py --scan 9,11,13,16 --timeout 600 --out sat_results.json
Prints one JSON line per n. Exit 0 if a verified solution was found (single
n), 3 if not. The committed sat_results.json was made with
  --scan 9,11,13,16,17,20,24,25,28,29 --timeout 900
(about 20 CPU-seconds in total).
Needs python-sat (pip install python-sat).
"""
import argparse
import json
import multiprocessing as mp
import os
import random
import sys
import time
from math import gcd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_no3

DIRECT = 6


def blocks_for(n):
    """Return (list of blocks, each a list of points; symmetry class name)."""
    m = n // 2
    rot = lambda p: (n - 1 - p[1], p[0])
    blocks = []
    if n % 2 == 0:
        for x in range(m):
            for y in range(m):
                p = (x, y)
                orb = [p]
                for _ in range(3):
                    orb.append(rot(orb[-1]))
                blocks.append(orb)
        return blocks, "rot4"
    for x in range(m):
        for y in range(m + 1):
            p = (x, y)
            orb = [p]
            for _ in range(3):
                orb.append(rot(orb[-1]))
            if x == y:                      # corners of a square on the long diagonals
                blocks.append([orb[0], orb[2]])     # main-diagonal pair
                blocks.append([orb[1], orb[3]])     # anti-diagonal pair
            else:
                blocks.append(orb)
    return blocks, "rct4"


def grid_lines(n):
    """Yield every line with >= 3 grid points as a list of points, rows and
    columns included."""
    for a in range(0, n):
        for b in range(-(n - 1), n):
            if (a, b) == (0, 0) or gcd(a, abs(b)) != 1:
                continue
            if a == 0 and b != 1:
                continue
            if 2 * a > n - 1 or 2 * abs(b) > n - 1:
                continue                     # fewer than 3 points fit
            for x in range(n):
                for y in range(n):
                    px, py = x - a, y - b
                    if 0 <= px < n and 0 <= py < n:
                        continue             # not the first point of its line
                    x2, y2 = x + 2 * a, y + 2 * b
                    if not (0 <= x2 < n and 0 <= y2 < n):
                        continue
                    pts = []
                    cx, cy = x, y
                    while 0 <= cx < n and 0 <= cy < n:
                        pts.append((cx, cy))
                        cx += a
                        cy += b
                    yield pts


def build(n, seed=0):
    from pysat.card import CardEnc, EncType
    blocks, cls = blocks_for(n)
    order = list(range(len(blocks)))
    if seed:
        random.Random(seed).shuffle(order)   # a different variable numbering per seed
    var_of = {}
    for k, bi in enumerate(order):
        for p in blocks[bi]:
            var_of[p] = k + 1
    block_of_var = {k + 1: blocks[bi] for k, bi in enumerate(order)}
    top = len(blocks)
    clauses = []
    seen = set()
    stats = {"lines": 0, "distinct_line_constraints": 0}
    for pts in grid_lines(n):
        stats["lines"] += 1
        count = {}
        for p in pts:
            v = var_of.get(p)
            if v is not None:
                count[v] = count.get(v, 0) + 1
        sig = tuple(sorted(count.items()))
        if sig in seen:
            continue
        seen.add(sig)
        stats["distinct_line_constraints"] += 1
        singles = [v for v, c in sig if c == 1]
        doubles = [v for v, c in sig if c == 2]
        for v, c in sig:
            if c >= 3:
                clauses.append([-v])
        for i, v in enumerate(doubles):
            for u in doubles[i + 1:]:
                clauses.append([-v, -u])
            for u in singles:
                clauses.append([-v, -u])
        k = len(singles)
        if k >= 3:
            if k <= DIRECT:
                for i in range(k):
                    for j in range(i + 1, k):
                        for l in range(j + 1, k):
                            clauses.append([-singles[i], -singles[j], -singles[l]])
            else:
                enc = CardEnc.atmost(lits=singles, bound=2, top_id=top,
                                     encoding=EncType.seqcounter)
                top = max(top, enc.nv)
                clauses.extend(enc.clauses)
    # at least two points in every row (at most two is a line constraint above)
    seen_rows = set()
    for y in range(n):
        count = {}
        for x in range(n):
            v = var_of.get((x, y))
            if v is not None:
                count[v] = count.get(v, 0) + 1
        sig = tuple(sorted(count.items()))
        if sig in seen_rows:
            continue
        seen_rows.add(sig)
        lits = []
        for v, c in sig:
            lits.append(v)
            for _ in range(c - 1):           # a block with two points in the row counts twice
                top += 1
                clauses.append([-v, top])
                clauses.append([v, -top])
                lits.append(top)
        enc = CardEnc.atleast(lits=lits, bound=2, top_id=top,
                              encoding=EncType.seqcounter)
        top = max(top, enc.nv)
        clauses.extend(enc.clauses)
    stats.update({"class": cls, "block_variables": len(blocks),
                  "variables": top, "clauses": len(clauses)})
    return clauses, block_of_var, stats


def _worker(n, seed, solver_name, queue):
    from pysat.solvers import Solver
    t0 = time.process_time()
    clauses, block_of_var, stats = build(n, seed)
    t1 = time.process_time()
    queue.put(("built", stats, t1 - t0))
    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        del clauses
        sat = s.solve()
        t2 = time.process_time()
        if not sat:
            queue.put(("unsat", None, t2 - t1))
            return
        model = s.get_model()
    pts = []
    for lit in model:
        if lit > 0 and lit in block_of_var:
            pts.extend(block_of_var[lit])
    queue.put(("sat", sorted(pts), t2 - t1))


def search(n, timeout=60.0, seed=0, solver_name="cadical195"):
    queue = mp.Queue()
    proc = mp.Process(target=_worker, args=(n, seed, solver_name, queue))
    wall0 = time.time()
    proc.start()
    result = {"n": n, "seed": seed, "solver": solver_name, "status": "timeout",
              "timeout_s": timeout}
    deadline = wall0 + timeout
    while True:
        remaining = deadline - time.time()
        if remaining <= 0:
            break
        try:
            kind, payload, cpu = queue.get(timeout=min(remaining, 1.0))
        except Exception:
            if not proc.is_alive() and queue.empty():
                result["status"] = "solver process died"
                break
            continue
        if kind == "built":
            result["encoding"] = payload
            result["build_cpu_s"] = round(cpu, 2)
            continue
        result["solve_cpu_s"] = round(cpu, 2)
        if kind == "unsat":
            result["status"] = "unsat in this symmetry class"
        else:
            pts = [list(p) for p in payload]
            ok, message, witness = verify_no3.check(n, pts)
            result["status"] = "solution verified" if ok else "MODEL FAILED VERIFICATION"
            result["verifier_message"] = message
            if ok:
                result["points"] = pts
        break
    if proc.is_alive():
        proc.terminate()
    proc.join()
    result["wall_s"] = round(time.time() - wall0, 1)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int, nargs="?")
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--solver", default="cadical195")
    ap.add_argument("--out")
    ap.add_argument("--scan", help="comma-separated list of n; writes all results to --out")
    a = ap.parse_args()
    if a.scan:
        rows = []
        for n in [int(t) for t in a.scan.split(",")]:
            r = search(n, a.timeout, a.seed, a.solver)
            if "points" in r:
                r["code"] = verify_no3.encode_flammenkamp(n, r.pop("points"),
                                                          "o" if n % 2 == 0 else "c")
            rows.append(r)
            print(json.dumps({k: v for k, v in r.items() if k != "code"}), flush=True)
        if a.out:
            with open(a.out, "w") as f:
                json.dump({"note": "search_sat.py --scan; CPU times are for the solver "
                                   "process (clause generation and solving separately); wall times "
                                   "depend on machine load.", "rows": rows}, f, indent=1)
                f.write("\n")
        return 0
    if a.n is None:
        ap.error("give N or --scan")
    r = search(a.n, a.timeout, a.seed, a.solver)
    line = json.dumps(r)
    if a.out:
        with open(a.out, "w") as f:
            f.write(line + "\n")
    brief = {k: v for k, v in r.items() if k != "points"}
    print(json.dumps(brief))
    return 0 if r["status"] == "solution verified" else 3


if __name__ == "__main__":
    sys.exit(main())
