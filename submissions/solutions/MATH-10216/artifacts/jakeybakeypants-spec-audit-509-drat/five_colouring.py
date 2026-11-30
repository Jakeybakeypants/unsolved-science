#!/usr/bin/env python3
"""Find and check a proper 5-colouring of an edge list (upper half of "chromatic number = 5").

Uses python-sat (CaDiCaL 1.9.5 binding) on the 5-colour version of the same encoding; the
colouring is then checked edge by edge in plain Python, so the solver need not be trusted.

Usage: python3 five_colouring.py <edges> <name>
"""
import hashlib
import json
import sys
import time

from pysat.solvers import Solver


def main():
    path, name = sys.argv[1:]
    edges = [tuple(map(int, l.split())) for l in open(path) if l.strip()]
    n = 1 + max(max(e) for e in edges)
    K = 5
    t = time.time()
    with Solver(name="cadical195") as s:
        for v in range(n):
            s.add_clause([K * v + c + 1 for c in range(K)])
        for u, v in edges:
            for c in range(K):
                s.add_clause([-(K * u + c + 1), -(K * v + c + 1)])
        sat = s.solve()
        model = set(x for x in s.get_model() if x > 0) if sat else set()
    col = [next(c for c in range(K) if K * v + c + 1 in model) for v in range(n)] if sat else []
    proper = sat and all(col[u] != col[v] for u, v in edges)
    res = {"graph": name, "vertices": n, "edges": len(edges), "five_colouring_found": bool(sat),
           "five_colouring_proper": bool(proper),
           "colouring_sha256": hashlib.sha256(" ".join(map(str, col)).encode()).hexdigest() if sat else None,
           "seconds": round(time.time() - t, 2)}
    print(json.dumps(res, indent=2))
    sys.exit(0 if proper else 1)


if __name__ == "__main__":
    main()
