#!/usr/bin/env python3
"""Machine verifier for MATH-10109 (cap sets in the affine space F_3^n).

Input: a JSON file  {"n": int, "points": [[c_1, ..., c_n], ...]}  with every c_i in {0, 1, 2}.
Optional key "claimed_size": if present it must equal the number of points.
Every other key is ignored (and listed in the report). All rules, limits and reference
values are hard-coded below; nothing that decides the verdict is read from the payload.

Checks
  1. n is an integer with 0 <= n <= MAX_N and there are at most MAX_POINTS points.
  2. every point is a list of exactly n integers in {0, 1, 2} (bools are rejected);
  3. the points are pairwise distinct;
  4. no three distinct points are collinear. In F_3^n three distinct points x, y, z lie on
     a line iff x + y + z = 0 (mod 3). For every unordered pair {x, y} the verifier computes
     the unique third point z = -(x + y) mod 3 and looks it up in a hash set: O(c^2 n) time.
     For x != y, z differs from both x and y, so any hit is a genuine collinear triple.

Then the size is compared with the hard-coded reference table (proven maxima for n <= 6,
best published constructions for n = 7, 8, 9, the Ellenberg-Gijswijt upper bound for every n).

Usage:  python3 verify_capset.py payload.json [--quiet]
Prints one JSON report on stdout. Exit code 0 iff the point set is a valid cap set.
(Validity is all the exit code certifies; whether the size is a new record is reported in
"record_status" and is a separate question.)
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations

MAX_N = 16          # 3^16 ~ 4.3e7 cells; above this a point list is not the right certificate
MAX_POINTS = 5000   # O(c^2) pair loop; 5000 points ~ 1.25e7 pairs

# Proven exact maxima r_3(n) of a cap set in F_3^n.
KNOWN_EXACT_MAX = {
    0: (1, "trivial (one point)"),
    1: (2, "trivial; also re-certified by exhaustive search in reproduce_audit.py"),
    2: (4, "Davis & Maclagan, Math. Intelligencer 25(3):33-40 (2003), doi:10.1007/BF02984846; "
           "re-certified by exhaustive search in reproduce_audit.py"),
    3: (9, "Davis & Maclagan (2003), doi:10.1007/BF02984846; re-certified by exhaustive search in reproduce_audit.py"),
    4: (20, "Pellegrino (1970), as surveyed in Davis & Maclagan (2003), doi:10.1007/BF02984846; "
           "re-certified by exhaustive search in reproduce_audit.py"),
    5: (45, "Edel, Ferret, Landjev & Storme, J. Combin. Theory Ser. A 99:95-110 (2002), doi:10.1006/jcta.2002.3261"),
    6: (112, "Potechin, Des. Codes Cryptogr. 46:243-259 (2008), doi:10.1007/s10623-007-9132-z"),
}

# Best published constructions (lower bounds) where the exact value is open.
BEST_KNOWN_LOWER = {
    7: (236, "Romera-Paredes et al., Nature 625:468-475 (2024), doi:10.1038/s41586-023-06924-6, Fig. 4a "
             "('Best known' row; FunSearch also reached 236)"),
    8: (512, "Romera-Paredes et al. (2024), doi:10.1038/s41586-023-06924-6, Fig. 4a/4c "
             "(FunSearch 512-cap; previous best known 496)"),
    9: (1082, "Romera-Paredes et al. (2024) code release github.com/google-deepmind/funsearch, "
              "cap_set/cap_set.ipynb ('largest known cap set for n = 9 has size 1082'; FunSearch matches it)"),
}

# Upper bounds sharper than Ellenberg-Gijswijt for specific n where the exact value is open.
SPECIFIC_UPPER = {
    7: (288, "Thackeray, arXiv:2206.09804 (preprint, 2022): no 289-cap in dimension 7"),
}

EG_SOURCE = ("Ellenberg & Gijswijt, Ann. of Math. 185:339-343 (2017), doi:10.4007/annals.2017.185.1.8; "
             "arXiv:1605.09223 Theorem 4 with q = 3: |A| <= 3 * m_{2n/3}")


def eg_upper_bound(n: int) -> int:
    """3 * m_d with d = 2n/3, m_d = #{a in {0,1,2}^n : a_1 + ... + a_n <= d} (exact integers)."""
    d = Fraction(2 * n, 3)
    # count[s] = number of exponent vectors with sum s
    count = [1]
    for _ in range(n):
        new = [0] * (len(count) + 2)
        for s, c in enumerate(count):
            for e in (0, 1, 2):
                new[s + e] += c
        count = new
    m = sum(c for s, c in enumerate(count) if s <= d)
    return 3 * m


def upper_bound(n: int) -> tuple[int, str]:
    cands = [(3 ** n, "trivial: |F_3^n| = 3^n"), (eg_upper_bound(n), EG_SOURCE)]
    if n in KNOWN_EXACT_MAX:
        cands.append(KNOWN_EXACT_MAX[n])
    if n in SPECIFIC_UPPER:
        cands.append(SPECIFIC_UPPER[n])
    return min(cands, key=lambda t: t[0])


def fail(report: dict, msg: str) -> dict:
    report["valid"] = False
    report["errors"].append(msg)
    return report


def verify(payload) -> dict:
    report: dict = {"verifier": "MATH-10109 verify_capset.py v1", "valid": None, "errors": [],
                    "ignored_keys": []}
    if not isinstance(payload, dict):
        return fail(report, "payload must be a JSON object")
    report["ignored_keys"] = sorted(k for k in payload if k not in ("n", "points", "claimed_size"))
    n = payload.get("n")
    if isinstance(n, bool) or not isinstance(n, int):
        return fail(report, "'n' must be given as an integer (the dimension is part of the claim)")
    if not 0 <= n <= MAX_N:
        return fail(report, f"n = {n} outside the supported range 0..{MAX_N}")
    report["n"] = n
    pts = payload.get("points")
    if not isinstance(pts, list):
        return fail(report, "'points' must be a list of coordinate lists")
    if len(pts) > MAX_POINTS:
        return fail(report, f"{len(pts)} points exceeds MAX_POINTS = {MAX_POINTS}")
    vecs = []
    for i, p in enumerate(pts):
        if not isinstance(p, list) or len(p) != n:
            return fail(report, f"point {i} is not a list of length n = {n}")
        for c in p:
            if isinstance(c, bool) or not isinstance(c, int) or c not in (0, 1, 2):
                return fail(report, f"point {i} has coordinate {c!r}; coordinates must be the integers 0, 1, 2")
        vecs.append(tuple(p))
    pset = set(vecs)
    if len(pset) != len(vecs):
        seen = set()
        for i, v in enumerate(vecs):
            if v in seen:
                return fail(report, f"point {i} {list(v)} is a duplicate; a cap set is a set of distinct points")
            seen.add(v)
    size = len(vecs)
    report["size"] = size
    if "claimed_size" in payload and payload["claimed_size"] != size:
        return fail(report, f"claimed_size {payload['claimed_size']!r} != actual size {size}")
    # Collinearity check via the third point of every pair.
    for a, b in combinations(vecs, 2):
        c = tuple((-x - y) % 3 for x, y in zip(a, b))
        if c in pset:
            report["collinear_triple"] = [list(a), list(b), list(c)]
            return fail(report, "three distinct points are collinear (x + y + z = 0 mod 3)")
    report["valid"] = True
    report["pairs_checked"] = size * (size - 1) // 2

    ub, ub_src = upper_bound(n)
    report["upper_bound"] = {"value": ub, "source": ub_src}
    report["ellenberg_gijswijt_bound"] = eg_upper_bound(n)
    if n in KNOWN_EXACT_MAX:
        mx, src = KNOWN_EXACT_MAX[n]
        report["reference"] = {"kind": "proven_exact_maximum", "value": mx, "source": src}
        if size == mx:
            report["record_status"] = "matches_proven_maximum"
        elif size < mx:
            report["record_status"] = "below_proven_maximum"
        else:  # impossible if the cited theorem and this verifier are both correct
            report["record_status"] = "contradicts_proven_maximum"
    elif n in BEST_KNOWN_LOWER:
        lb, src = BEST_KNOWN_LOWER[n]
        report["reference"] = {"kind": "best_published_construction", "value": lb, "source": src}
        report["record_status"] = ("new_record" if size > lb else "ties_record" if size == lb else "below_record")
        if size > ub:
            report["record_status"] = "contradicts_upper_bound"
    else:
        report["reference"] = {"kind": "none_tabulated", "value": None,
                               "source": "no record for this n is hard-coded; compare with the literature by hand"}
        report["record_status"] = "untabulated"
    report["size_to_the_1_over_n"] = round(size ** (1.0 / n), 6) if n > 0 else None
    return report


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            payload = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"valid": False, "errors": [f"cannot read payload: {exc}"]}))
        return 1
    rep = verify(payload)
    print(json.dumps(rep, indent=None if "--quiet" in argv else 2))
    return 0 if rep["valid"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
