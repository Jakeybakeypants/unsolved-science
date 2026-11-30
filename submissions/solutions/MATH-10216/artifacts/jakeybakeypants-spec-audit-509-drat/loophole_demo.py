#!/usr/bin/env python3
"""Why a floating-point edge check can be gamed (negative control for the spec audit).

Takes the 509-vertex graph, moves vertex 1 by the rational amount 10^-11 in x (an exact,
genuinely different point), and compares:
  * a float64 checker that accepts |d - 1| < 1e-9 as an edge (a typical tolerance), and
  * the exact verifier from verify_unit_distance.py.
The float checker reports the same 2442 edges, so the perturbed point set would "inherit"
the SAT certificate, even though it is not the unit-distance graph claimed: the edges at
vertex 1 are no longer unit distances.  The exact verifier finds them missing.

Usage: python3 loophole_demo.py <file.vtx>
"""
import json
import math
import os
import sys
from fractions import Fraction
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_unit_distance as V  # noqa: E402


def main():
    lines = [l for l in open(sys.argv[1]).read().splitlines() if l.strip()]
    pts = [V.parse_point(l) for l in lines]
    eps = Fraction(1, 10 ** 11)
    pts[1] = (pts[1][0] + V.E.rat(eps), pts[1][1])

    def fl(e):
        return float(sum(float(v) * math.prod(math.sqrt(p) for p in m) for m, v in e.t.items()))

    fp = [(fl(x), fl(y)) for x, y in pts]
    float_edges = [(u, v) for u, v in combinations(range(len(pts)), 2)
                   if abs(math.hypot(fp[u][0] - fp[v][0], fp[u][1] - fp[v][1]) - 1) < 1e-9]
    exact_edges = []
    for u, v in float_edges:
        dx, dy = pts[u][0] - pts[v][0], pts[u][1] - pts[v][1]
        if (dx * dx + dy * dy - V.E.rat(1)).is_zero():
            exact_edges.append((u, v))
    at1 = [e for e in float_edges if 1 in e]
    res = {"perturbation": "vertex 1, x += 1/10^11 (exact rational shift)",
           "float_checker_tolerance": 1e-9,
           "float_checker_edges": len(float_edges),
           "exact_unit_edges_among_them": len(exact_edges),
           "fake_edges_accepted_by_float_checker": len(float_edges) - len(exact_edges),
           "float_edges_at_vertex_1": len(at1)}
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
