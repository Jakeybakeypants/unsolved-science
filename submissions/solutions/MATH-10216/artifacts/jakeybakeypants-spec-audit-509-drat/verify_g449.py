#!/usr/bin/env python3
"""Independent exact check of G449 (Heule & Przybocki, arXiv:2611.28518) as a unit-distance graph.

Written from the format description in the G449 repository README only (no code imported).
A row c_0..c_11 of G449.k21 is the complex point z = (sum_j c_j xi^j) / den, xi = exp(i pi/21).

* Phi_42 is computed here with SymPy (not read from the file header) and must match.
* Arithmetic is in Z[X]/(Phi_42), which embeds in C by X -> xi (Phi_42 is irreducible, so
  this is the field Q(xi) and the reduced form is unique): two points are at distance 1 iff
  w = den*(u - v) satisfies w * conj(w) = den^2 exactly, with conj(X^j) = X^(42-j).
  Edges AND non-edges are therefore decided exactly (equality in a field).
* Distinct points: w != 0 for every pair.
* Checks the stated 5-colouring (last column) is proper.
* Compares the edge set with the published sparse6 file (decoded here, standard sparse6
  format) if given.

Usage: python3 verify_g449.py G449.k21 out.edges [G449.s6]
"""
import hashlib
import json
import sys
import time
from itertools import combinations

import sympy as sp


def cyclotomic(n):
    X = sp.Symbol("X")
    return [int(c) for c in reversed(sp.Poly(sp.cyclotomic_poly(n, X), X).all_coeffs())]


PHI = cyclotomic(42)  # low to high degree
DEG = len(PHI) - 1


def red(p):
    p = list(p)
    for k in range(len(p) - 1, DEG - 1, -1):
        c = p[k]
        if c:
            for j in range(DEG + 1):
                p[k - DEG + j] -= c * PHI[j]
    return (p + [0] * DEG)[:DEG]


def mul(a, b):
    r = [0] * (2 * DEG - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return red(r)


def conj(a):
    r = [0] * 42
    for j, c in enumerate(a):
        r[(-j) % 42] += c
    return red(r)


def decode_sparse6(s):
    """Standard sparse6 decoder (McKay's format description); returns n and edge set."""
    s = s.strip()
    assert s.startswith(":")
    data = [ord(c) - 63 for c in s[1:]]
    if data[0] <= 62:
        n, data = data[0], data[1:]
    else:
        assert data[1] <= 62
        n = 0
        for x in data[1:4]:
            n = (n << 6) | x
        data = data[4:]
    k = 1
    while (1 << k) < n:
        k += 1
    bits = []
    for x in data:
        bits.extend((x >> (5 - i)) & 1 for i in range(6))
    edges, v, i = set(), 0, 0
    while i + 1 + k <= len(bits):
        b = bits[i]
        x = 0
        for t in bits[i + 1:i + 1 + k]:
            x = (x << 1) | t
        i += 1 + k
        if b:
            v += 1
        if x > v:
            v = x
        elif v < n:
            edges.add((min(x, v), max(x, v)))
    return n, edges


def main():
    k21, out = sys.argv[1], sys.argv[2]
    s6 = sys.argv[3] if len(sys.argv) > 3 else None
    raw = open(k21, "rb").read()
    rows = [l.split() for l in raw.decode().splitlines() if l.strip()]
    tag, order, deg, den, n = rows[0]
    hdr_ok = tag == "K21" and int(order) == 42 and int(deg) == DEG and int(n) == len(rows) - 1
    den = int(den)
    pts = [list(map(int, r[:DEG])) for r in rows[1:]]
    col = [int(r[DEG]) for r in rows[1:]]
    t0 = time.time()
    cj = [conj(p) for p in pts]
    target = [den * den] + [0] * (DEG - 1)
    edges, coincident = [], 0
    for u, v in combinations(range(len(pts)), 2):
        w = [a - b for a, b in zip(pts[u], pts[v])]
        if not any(w):
            coincident += 1
            continue
        wc = [a - b for a, b in zip(cj[u], cj[v])]
        if mul(w, wc) == target:
            edges.append((u, v))
    t = time.time() - t0
    text = "".join(f"{u} {v}\n" for u, v in edges)
    open(out, "w").write(text)
    proper = all(col[u] != col[v] for u, v in edges)
    res = {"file": k21.split("/")[-1], "sha256": hashlib.sha256(raw).hexdigest(),
           "phi42_low_to_high": PHI, "header_ok": hdr_ok, "vertices": len(pts),
           "edges_exact_unit": len(edges), "coincident_vertex_pairs": coincident,
           "colours_used": sorted(set(col)), "five_colouring_proper": proper,
           "edges_file": out.split("/")[-1],
           "edges_sha256": hashlib.sha256(text.encode()).hexdigest(),
           "seconds_all_pairs": round(t, 1)}
    if s6:
        n6, e6 = decode_sparse6(open(s6).read())
        res.update({"sparse6_sha256": hashlib.sha256(open(s6, "rb").read()).hexdigest(),
                    "sparse6_vertices": n6, "sparse6_edges": len(e6),
                    "sparse6_edges_match_exactly": e6 == set(edges)})
    res["ok"] = hdr_ok and coincident == 0 and proper and res.get("sparse6_edges_match_exactly", True)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
