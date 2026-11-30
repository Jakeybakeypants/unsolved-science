#!/usr/bin/env python3
"""Independent cross-check of the edge list with SymPy (separate parser and arithmetic).

For every edge (u, v) in <edges>, checks that (x_u-x_v)^2 + (y_u-y_v)^2 - 1 simplifies to
exactly 0 in SymPy: coordinates are parsed with sympy.parsing.mathematica, nested radicals
are denested with sqrtdenest, and the difference is expanded (SymPy keeps sqrt(n) for
square-free n in canonical form, so a zero result is an exact identity).  If expand does not
return 0, minimal_polynomial is used as a fallback (it returns x exactly when the value is 0).

Usage: python3 crosscheck_sympy.py <file.vtx> <edges>
"""
import json
import sys
import time

import sympy as sp
from sympy.parsing.mathematica import parse_mathematica


def main():
    vtx, edges_path = sys.argv[1:]
    t0 = time.time()
    pts = []
    for line in open(vtx).read().splitlines():
        if line.strip():
            x, y = parse_mathematica(line.strip())
            pts.append((sp.sqrtdenest(x), sp.sqrtdenest(y)))
    edges = [tuple(map(int, l.split())) for l in open(edges_path) if l.strip()]
    X = sp.Symbol("X")
    by_expand = by_minpoly = failed = 0
    for u, v in edges:
        d = sp.expand((pts[u][0] - pts[v][0]) ** 2 + (pts[u][1] - pts[v][1]) ** 2 - 1)
        if d == 0:
            by_expand += 1
        elif sp.minimal_polynomial(d, X) == X:
            by_minpoly += 1
        else:
            failed += 1
    nested_left = sum(1 for x, y in pts for e in (x, y)
                      if any(isinstance(a, sp.Pow) and a.exp == sp.S.Half and not a.base.is_Rational
                             for a in sp.preorder_traversal(e)))
    res = {"vtx_file": vtx.split("/")[-1], "edges_checked": len(edges),
           "zero_by_expand": by_expand, "zero_by_minimal_polynomial": by_minpoly,
           "failed": failed, "coordinates_with_nested_radicals_after_sqrtdenest": nested_left,
           "sympy_version": sp.__version__, "seconds": round(time.time() - t0, 1),
           "ok": failed == 0}
    print(json.dumps(res, indent=2))
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
