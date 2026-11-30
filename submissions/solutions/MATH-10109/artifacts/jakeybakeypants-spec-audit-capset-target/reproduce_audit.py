#!/usr/bin/env python3
"""Reproducer for the MATH-10109 spec audit (cap sets in F_3^n).

Deterministic (no randomness, no network). Python 3.10+ standard library; numpy is used
only for the n = 9 greedy rebuild and that step is skipped (and reported) without it.
Runtime: about 3 minutes, almost all of it the n = 4 non-existence search (~5.5 million nodes).

What it does
  A. Constructs caps and checks each one with verify_capset.py (imported, unchanged):
       n = 1..4  exhaustive branch-and-bound search (finds caps of size 2, 4, 9, 20);
       n = 6     the 112-cap D u R (block-design description in Tyrrell, Discrete Analysis 2023:20,
                 Lemma 2.14, arXiv:2209.10045);
       n = 5     a 45-point hyperplane section of that 112-cap, found by scanning all 1092 affine
                 hyperplanes of F_3^6;
       n = 8     the published explicit 512-cap (Romera-Paredes et al., Nature 2024, Fig. 4c);
       n = 9     the FunSearch priority-function greedy that yields 1082 points (same paper, code
                 release cap_set.ipynb; Apache-2.0, logic re-implemented below).
  B. Certifies maximality for n = 1, 2, 3, 4 by exhaustive search (no cap of size r+1 exists).
     Symmetry reduction: a cap larger than r_3(n-1) is not inside a hyperplane, so it contains
     n+1 affinely independent points, which the affine group maps to 0, e_1, ..., e_n.
     Pruning: in every one of the (3^n-1)/2 directions, the three parallel hyperplanes hold at most
     r_3(n-1) cap points each (r_3(n-1) taken from the previous level of this same run).
  C. Puts numbers on the audit's loopholes (see "loopholes" in the output).
Writes results.json next to this script; exit 0 iff every expected check came out as expected.
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verify_capset import (BEST_KNOWN_LOWER, KNOWN_EXACT_MAX, eg_upper_bound,  # noqa: E402
                           verify)

# ---------------------------------------------------------------- exhaustive search (n <= 4)

def max_cap_search(n: int, target: int, r_prev: int):
    """Return a cap of size >= target in F_3^n containing 0, e_1..e_n, or None if none exists.

    Valid as a non-existence certificate whenever target > r_prev = r_3(n-1) (see module doc).
    """
    pts = list(itertools.product(range(3), repeat=n))
    idx = {p: i for i, p in enumerate(pts)}
    third = [[idx[tuple((-x - y) % 3 for x, y in zip(a, b))] for b in pts] for a in pts]
    dirs = [a for a in pts if any(a) and next(x for x in a if x) == 1]
    hyper = [[sum(1 << idx[p] for p in pts if sum(x * y for x, y in zip(a, p)) % 3 == c)
              for c in range(3)] for a in dirs]
    base = [idx[tuple([0] * n)]] + [idx[tuple(int(j == i) for j in range(n))] for i in range(n)]
    cap, blocked = [], 0
    for p in base:
        for q in cap:
            blocked |= 1 << third[p][q]
        cap.append(p)
        blocked |= 1 << p
    nodes = 0

    def bound(mask: int) -> int:
        return min(sum(min(r_prev, bin(mask & h).count("1")) for h in hs) for hs in hyper)

    def dfs(cap, capmask, cand):
        nonlocal nodes
        nodes += 1
        if len(cap) >= target:
            return list(cap)
        if len(cap) + bin(cand).count("1") < target or bound(capmask | cand) < target:
            return None
        while cand:
            low = cand & -cand
            p = low.bit_length() - 1
            cand &= ~low
            nb = 0
            for q in cap:
                nb |= 1 << third[p][q]
            found = dfs(cap + [p], capmask | low, cand & ~nb)
            if found:
                return found
            if len(cap) + bin(cand).count("1") < target:
                return None
        return None

    found = dfs(cap, sum(1 << p for p in cap), ((1 << len(pts)) - 1) & ~blocked)
    return ([list(pts[i]) for i in found] if found else None), nodes

# ---------------------------------------------------------------- explicit constructions

def cap_112() -> list[list[int]]:
    """Tyrrell (2023) Lemma 2.14: A_1 = D u R in F_3^6."""
    supports = ["123", "124", "135", "146", "156", "236", "245", "256", "345", "346"]
    out = []
    for s in supports:
        cols = [int(c) - 1 for c in s]
        for vals in itertools.product((1, 2), repeat=3):
            v = [0] * 6
            for i, x in zip(cols, vals):
                v[i] = x
            out.append(v)
    out += [list(v) for v in itertools.product((1, 2), repeat=6) if v.count(1) % 2 == 0]
    return out


def best_hyperplane_section(cap: list[list[int]], n: int):
    """Largest intersection of the cap with an affine hyperplane a.x = c, mapped to F_3^(n-1)
    by deleting the first coordinate k with a_k = 1 (an affine isomorphism of the hyperplane)."""
    best = None
    for a in itertools.product(range(3), repeat=n):
        if not any(a) or next(x for x in a if x) != 1:
            continue
        for c in range(3):
            sec = [v for v in cap if sum(x * y for x, y in zip(a, v)) % 3 == c]
            if best is None or len(sec) > len(best[0]):
                best = (sec, a, c)
    sec, a, c = best
    k = a.index(1)
    return [[x for i, x in enumerate(v) if i != k] for v in sec], list(a), c


def cap_512() -> list[list[int]]:
    """Explicit 512-cap in F_3^8, Romera-Paredes et al. (Nature 2024) Fig. 4c."""
    n = 8
    V = list(itertools.product(range(3), repeat=n))
    support = lambda v: tuple(i for i in range(n) if v[i] != 0)  # noqa: E731
    reflections = lambda v: sum(1 for i in range(1, n // 2) if v[i] == v[-i])  # noqa: E731
    w8 = [v for v in V if len(support(v)) == 8 and reflections(v) >= 2]
    s16 = [(0, 1, 2, 3), (0, 1, 2, 5), (0, 3, 6, 7), (0, 5, 6, 7),
           (1, 3, 4, 6), (1, 4, 5, 6), (2, 3, 4, 7), (2, 4, 5, 7)]
    w4 = [v for v in V if support(v) in s16]
    s8 = [(0, 1, 2, 7), (0, 1, 2, 6), (0, 1, 3, 7), (0, 1, 6, 7), (0, 1, 5, 7), (0, 2, 3, 6),
          (0, 2, 6, 7), (0, 2, 5, 6), (1, 2, 4, 7), (1, 2, 4, 6), (1, 3, 4, 7), (1, 4, 6, 7),
          (1, 4, 5, 7), (2, 3, 4, 6), (2, 4, 6, 7), (2, 4, 5, 6)]
    w4b = [v for v in V if support(v) in s8 and reflections(v) == 1]
    zeros = [(0, 4, 7), (0, 2, 4), (0, 1, 4), (0, 4, 6), (1, 2, 6), (2, 6, 7), (1, 2, 7), (1, 6, 7)]
    w5 = [v for v in V if tuple(i for i in range(n) if v[i] == 0) in zeros and reflections(v) <= 1
          and (v[1] * v[7]) % 3 != 1 and (v[2] * v[6]) % 3 != 1]
    return [list(v) for v in w8 + w4 + w4b + w5]


def cap_1082():
    """FunSearch n = 9 priority function + greedy skeleton (cap_set.ipynb, Apache-2.0)."""
    try:
        import numpy as np
    except ImportError:
        return None
    n = 9
    allv = np.array(list(itertools.product((0, 1, 2), repeat=n)), dtype=np.int32)
    powers = 3 ** np.arange(n - 1, -1, -1)

    def priority(el):
        el = np.array(el, dtype=np.float32)
        weight = (el @ el) % 3
        a, b = n // 3, n - n // 3
        s_1 = (el[:b] @ el[:b]) % 3
        s_3 = (2 * (el[:a] @ el[:a])) % 3
        s_4 = (el[:a] @ el[a:b]) % 3
        s_5 = np.sum(el[:a] == el[-1]) % 3
        return -3 ** 3 * s_1 + 3 ** 2 * weight + 3 ** 3 * s_3 + 3 ** 2 * s_4 + s_5

    pr = np.array([priority(tuple(v)) for v in allv])
    cap = np.empty((0, n), dtype=np.int32)
    while np.any(pr != -np.inf):
        i = int(np.argmax(pr))
        v = allv[None, i]
        pr[np.einsum("cn,n->c", (-cap - v) % 3, powers)] = -np.inf
        pr[i] = -np.inf
        cap = np.concatenate([cap, v], axis=0)
    return cap.tolist()

# ---------------------------------------------------------------- reference numbers (hard-coded)

GROWTH_CONSTANT = {
    "definition": "Lambda = lim r_3(n)^(1/n) = sup r_3(n)^(1/n) (limit exists by supermultiplicativity, r_3(a+b) >= r_3(a) r_3(b))",
    "upper": [{"value": 2.756, "note": "Lambda <= 3 e^{-I(2/3)} < 2.756", "status": "peer-reviewed",
               "source": "Ellenberg & Gijswijt, Ann. of Math. 185 (2017) 339-343, doi:10.4007/annals.2017.185.1.8 (arXiv:1605.09223)"}],
    "lower": [
        {"value": 2.218021, "status": "peer-reviewed",
         "source": "Tyrrell, Discrete Analysis 2023:20 (arXiv:2209.10045)"},
        {"value": 2.2202, "status": "peer-reviewed",
         "source": "Romera-Paredes et al., Nature 625 (2024) 468-475, doi:10.1038/s41586-023-06924-6"},
        {"value": 2.2203, "status": "preprint, not refereed",
         "source": "arXiv:2508.07932 (X-evolve, 2025)"},
        {"value": 2.22920646813, "status": "preprint posted 2026-11-23, not refereed",
         "source": "arXiv:2611.30110 ('A Constructive Lower Bound for the Growth Constant of Ternary Cap Sets'); "
                   "construction costs 1000 dimensions per recursive level"},
    ],
}


def lean_static_check(repo: pathlib.Path):
    """Loophole demo: the repo's Lean gate pins no theorem statement."""
    tool = repo / "tools" / "lean_check.py"
    if not tool.exists():
        return {"ran": False, "reason": "tools/lean_check.py not found (run from inside the repo)"}
    src = "theorem capset_two_pow_four_le_twenty : (2 : Nat) ^ 4 ≤ 20 := by decide\n"
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "Trivial.lean"
        p.write_text(src, encoding="utf-8")
        r = subprocess.run([sys.executable, str(tool), "--static-only", str(p)],
                           capture_output=True, text=True, cwd=repo)
    return {"ran": True, "lean_source": src.strip(), "exit_code": r.returncode,
            "passed": r.returncode == 0 and "[PASS]" in r.stdout,
            "note": "static gate only; the full compile + axiom audit would also accept this axiom-free file"}


def main() -> int:
    t0 = time.time()
    checks: list[dict] = []
    ok = True

    def record(name, cond, **extra):
        nonlocal ok
        ok &= bool(cond)
        checks.append({"check": name, "passed": bool(cond), **extra})

    # A/B. small n: construct + certify
    r_prev = KNOWN_EXACT_MAX[0][0]  # r_3(0) = 1
    small = {}
    for n in range(1, 5):
        target = KNOWN_EXACT_MAX[n][0]
        cap, nodes = max_cap_search(n, target, r_prev)
        rep = verify({"n": n, "points": cap}) if cap else {"valid": False}
        entry = {"n": n, "size": len(cap) if cap else None, "search_nodes": nodes,
                 "verifier": {k: rep.get(k) for k in ("valid", "size", "record_status")}, "points": cap}
        # exhaustive non-existence of a (target+1)-cap
        t1 = time.time()
        bigger, nodes2 = max_cap_search(n, target + 1, r_prev)
        entry["no_cap_of_size"] = target + 1
        entry["maximality_certified_by_search"] = bigger is None
        entry["maximality_search_nodes"] = nodes2
        entry["maximality_seconds"] = round(time.time() - t1, 3)
        record(f"n={n}: no {target + 1}-cap exists (exhaustive)", bigger is None)
        record(f"n={n}: constructed cap of size {target} is valid", rep.get("valid") and rep.get("size") == target)
        small[n] = entry
        r_prev = target

    c6 = cap_112()
    rep6 = verify({"n": 6, "points": c6})
    record("n=6: D u R (Tyrrell 2023, Lemma 2.14) is a valid 112-cap", rep6["valid"] and rep6["size"] == 112)
    c5, a5, c5c = best_hyperplane_section(c6, 6)
    rep5 = verify({"n": 5, "points": c5})
    record("n=5: best hyperplane section of the 112-cap is a valid 45-cap", rep5["valid"] and rep5["size"] == 45)
    c4s, a4, c4c = best_hyperplane_section(c5, 5)
    rep4s = verify({"n": 4, "points": c4s})

    c8 = cap_512()
    rep8 = verify({"n": 8, "points": c8})
    record("n=8: published FunSearch 512-cap is valid and ties the table", rep8["valid"] and rep8["size"] == 512
           and rep8["record_status"] == "ties_record")
    c9 = cap_1082()
    if c9 is None:
        rep9 = {"valid": None, "note": "numpy not installed; n = 9 rebuild skipped"}
    else:
        rep9 = verify({"n": 9, "points": c9})
        record("n=9: FunSearch greedy rebuild is a valid 1082-cap", rep9["valid"] and rep9["size"] == 1082)

    # Negative controls: the verifier must reject these.
    neg = {
        "collinear_triple": {"n": 2, "points": [[0, 0], [1, 1], [2, 2], [0, 1]]},
        "duplicate_point": {"n": 2, "points": [[0, 0], [0, 1], [0, 1]]},
        "coordinate_out_of_range": {"n": 2, "points": [[0, 0], [0, 3]]},
        "missing_dimension": {"points": [[0, 0], [0, 1]]},
        "wrong_length": {"n": 3, "points": [[0, 0, 0], [0, 1]]},
        "claimed_size_mismatch": {"n": 1, "points": [[0], [1]], "claimed_size": 3},
        "one_point_added_to_112_cap": {"n": 6, "points": c6 + [[0, 0, 0, 0, 0, 0]]},
    }
    neg_out = {}
    for name, pl in neg.items():
        r = verify(pl)
        neg_out[name] = {"valid": r["valid"], "errors": r["errors"]}
        record(f"negative control rejected: {name}", r["valid"] is False)

    # C. loophole numbers
    trivial = []
    for n in range(1, 11):
        pts = [list(v) for v in itertools.product((0, 1), repeat=n)]
        r = verify({"n": n, "points": pts})
        trivial.append({"n": n, "size": 2 ** n, "valid": r["valid"], "record_status": r["record_status"]})
    record("{0,1}^n passes exact verification for n = 1..10", all(t["valid"] for t in trivial))

    table = {n: v[0] for n, v in KNOWN_EXACT_MAX.items()}
    table.update({n: v[0] for n, v in BEST_KNOWN_LOWER.items()})
    eg = [{"n": n, "eg_bound_3m_2n_over_3": eg_upper_bound(n), "3^n": 3 ** n,
           "best_known_lower": table.get(n),
           "eg_over_best": round(eg_upper_bound(n) / table[n], 2) if n in table else None}
          for n in range(1, 13)]
    finite_rates = {n: round(v ** (1.0 / n), 6) for n, v in sorted(table.items()) if n >= 1}
    peer_lower = max(x["value"] for x in GROWTH_CONSTANT["lower"] if x["status"] == "peer-reviewed")
    record("every tabulated finite record has r^(1/n) below the peer-reviewed Lambda lower bound",
           all(v < peer_lower for v in finite_rates.values()))
    lean = lean_static_check(HERE.parents[4]) if len(HERE.parents) > 4 else {"ran": False}
    if lean.get("ran"):
        record("Lean gate accepts a trivially true statement unrelated to r_3(n)", lean["passed"])

    results = {
        "problem_id": "MATH-10109",
        "generated_by": "reproduce_audit.py",
        "python": sys.version.split()[0],
        "runtime_seconds": None,
        "all_checks_passed": None,
        "checks": checks,
        "constructions": {
            "small_n_search": {str(k): {kk: vv for kk, vv in v.items() if kk != "points"} for k, v in small.items()},
            "n6_112_cap": {k: rep6.get(k) for k in ("valid", "size", "record_status")},
            "n5_45_cap_from_section": {"hyperplane_normal": a5, "hyperplane_constant": c5c,
                                        **{k: rep5.get(k) for k in ("valid", "size", "record_status")}},
            "n4_best_section_of_45_cap": {"hyperplane_normal": a4, "hyperplane_constant": c4c,
                                           **{k: rep4s.get(k) for k in ("valid", "size", "record_status")},
                                           "note": "sections of the 45-cap reach only 18; the 20-cap comes from the search"},
            "n8_512_cap": {k: rep8.get(k) for k in ("valid", "size", "record_status")},
            "n9_1082_cap": {k: rep9.get(k) for k in ("valid", "size", "record_status", "note")},
        },
        "negative_controls": neg_out,
        "loopholes": {
            "L1_trivial_exact_constructions_pass": {
                "explanation": "The criterion asks only for 'exact numeric verification with zero approximation'. "
                               "{0,1}^n is a cap of size 2^n in every dimension and verifies exactly; so do the "
                               "published 512-cap (n = 8) and 1082-cap (n = 9). None is new.",
                "binary_cube": trivial,
            },
            "L2_no_target_dimension_or_record_table": {
                "explanation": "The statement fixes no n and no number to beat. Exact values are known only for n <= 6; "
                               "for n = 7 the published window is 236 <= r_3(7) <= 288 (upper bound from a preprint).",
                "exact_known": {str(n): v[0] for n, v in KNOWN_EXACT_MAX.items()},
                "best_known_lower": {str(n): v[0] for n, v in BEST_KNOWN_LOWER.items()},
                "n7_upper_bound_preprint": 288,
            },
            "L3_function_of_n_is_a_different_deliverable": {
                "explanation": "'As a function of n' asks for the growth of r_3(n). No closed form is known; the "
                               "measurable object is Lambda. Finite point lists cannot certify a Lambda record: every "
                               "tabulated record has r^(1/n) below the peer-reviewed lower bound, which comes from "
                               "admissible-set product constructions in hundreds or thousands of dimensions.",
                "finite_record_rates_r_pow_1_over_n": {str(k): v for k, v in finite_rates.items()},
                "growth_constant_bounds": GROWTH_CONSTANT,
                "point_list_size_of_tyrrell_396_dim_cap": "2.217981^396 is about 10^%.1f points (Tyrrell builds a "
                                                          "cap in F_3^396 with this rate)" % (396 * math.log10(2.217981)),
            },
            "L4_upper_bound_as_function_of_n_is_loose": {
                "explanation": "The proven closed-form upper bound 3*m_{2n/3} (Ellenberg-Gijswijt) is exact and "
                               "computable for every n, so it 'answers as a function of n' with zero approximation, "
                               "but it is not tight: for n = 3 it exceeds 3^n, and for n <= 9 it is 1.5 to 8.5 times "
                               "the best known value.",
                "table": eg,
            },
            "L5_formal_route_pins_no_statement": lean,
            "L6_no_verifier_registered": {
                "verifier_repo_in_catalog": "verifiers/pending/math-10109",
                "exists_in_repo": (HERE.parents[4] / "verifiers" / "pending" / "math-10109").exists()
                if len(HERE.parents) > 4 else None,
            },
        },
    }
    results["runtime_seconds"] = round(time.time() - t0, 2)
    results["all_checks_passed"] = ok
    (HERE / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    # example payloads (rewritten each run so they always match the code)
    ex = HERE / "examples"
    ex.mkdir(exist_ok=True)
    (ex / "valid_cap_n4_size20.json").write_text(json.dumps({"n": 4, "points": small[4]["points"]}) + "\n")
    (ex / "valid_cap_n6_size112.json").write_text(json.dumps({"n": 6, "points": c6}) + "\n")
    (ex / "invalid_collinear_n6_size113.json").write_text(
        json.dumps({"n": 6, "points": c6 + [[0, 0, 0, 0, 0, 0]]}) + "\n")
    print(json.dumps({"all_checks_passed": ok, "checks": len(checks),
                      "failed": [c["check"] for c in checks if not c["passed"]],
                      "runtime_seconds": results["runtime_seconds"]}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
