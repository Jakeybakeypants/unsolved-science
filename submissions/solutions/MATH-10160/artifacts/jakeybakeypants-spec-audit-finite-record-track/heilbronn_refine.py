#!/usr/bin/env python3
"""High-precision refinement of a rigid ('vertex') Heilbronn configuration.

For the square and triangle variants only.  If the float configuration has
T tied minimal triangles and C boundary contacts with T + C >= 2n + 1, the
optimum is (generically) the isolated solution of the polynomial system

      s_T * det_T(P) = t          for every tied triple T (s_T = orientation)
      boundary equation = 0       for every contact (x=0, y=0, x+y=1, x=1, y=1)

in the 2n + 1 unknowns (P, t).  Newton's method (Gauss-Newton when over-
determined) with mpmath solves it to `--dps` digits.  The output coordinates
are decimal strings truncated toward the interior of the region; boundary
coordinates are written exactly (0, 1, or y = 1 - x on the hypotenuse).

This is still not evidence: pass the output to heilbronn_verify.py.
"""
import argparse
import json
import os
import sys

import mpmath as mp
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heilbronn_opt as ho


def refine(path, out, dps=60, digits=40, tie_tol=1e-7, bnd_tol=1e-9):
    obj = json.load(open(path))
    variant = obj["variant"]
    if variant not in ("square", "triangle"):
        raise SystemExit("refine: only square and triangle are supported")
    P = ho.load_points(path)
    n = len(P)
    I, J, K = ho.triples(n)
    d = ho.dets(P)
    ad = np.abs(d)
    m = ad.min()
    ties = [(int(I[t]), int(J[t]), int(K[t]), 1 if d[t] > 0 else -1) for t in np.nonzero(ad <= m * (1 + tie_tol))[0]]
    contacts = []  # (kind, i)
    for i, (x, y) in enumerate(P):
        if x < bnd_tol:
            contacts.append(("x0", i))
        if y < bnd_tol:
            contacts.append(("y0", i))
        if variant == "triangle" and 1 - x - y < bnd_tol:
            contacts.append(("hyp", i))
        if variant == "square" and 1 - x < bnd_tol:
            contacts.append(("x1", i))
        if variant == "square" and 1 - y < bnd_tol:
            contacts.append(("y1", i))
    neq, nun = len(ties) + len(contacts), 2 * n + 1
    if neq < nun:
        raise SystemExit("refine: %d ties + %d contacts < %d unknowns: not a rigid vertex" % (len(ties), len(contacts), nun))
    mp.mp.dps = dps
    z = mp.matrix([mp.mpf(float(v)) for v in P[:, 0]] + [mp.mpf(float(v)) for v in P[:, 1]] + [mp.mpf(float(m))])

    def system(z):
        F = mp.matrix(neq, 1)
        Jm = mp.zeros(neq, nun)
        for r, (i, j, k, s) in enumerate(ties):
            xi, yi, xj, yj, xk, yk = z[i], z[n + i], z[j], z[n + j], z[k], z[n + k]
            F[r] = s * ((xj - xi) * (yk - yi) - (xk - xi) * (yj - yi)) - z[2 * n]
            Jm[r, i] = s * (yj - yk)
            Jm[r, n + i] = s * (xk - xj)
            Jm[r, j] = s * (yk - yi)
            Jm[r, n + j] = s * (xi - xk)
            Jm[r, k] = s * (yi - yj)
            Jm[r, n + k] = s * (xj - xi)
            Jm[r, 2 * n] = -1
        for q, (kind, i) in enumerate(contacts):
            r = len(ties) + q
            if kind == "x0":
                F[r] = z[i]; Jm[r, i] = 1
            elif kind == "y0":
                F[r] = z[n + i]; Jm[r, n + i] = 1
            elif kind == "x1":
                F[r] = z[i] - 1; Jm[r, i] = 1
            elif kind == "y1":
                F[r] = z[n + i] - 1; Jm[r, n + i] = 1
            else:
                F[r] = z[i] + z[n + i] - 1; Jm[r, i] = 1; Jm[r, n + i] = 1
        return F, Jm

    for it in range(40):
        F, Jm = system(z)
        res = max(abs(v) for v in F)
        if res < mp.mpf(10) ** (-(dps - 8)):
            break
        if neq == nun:
            dz = mp.lu_solve(Jm, -F)
        else:
            dz = mp.lu_solve(Jm.T * Jm, -(Jm.T * F))
        z = z + dz
    F, _ = system(z)
    res = max(abs(v) for v in F)
    q = mp.mpf(10) ** digits

    def trunc(v):
        w = int(mp.floor(v * q))
        w = max(w, 0)
        return w

    def dec(w):
        return "%d.%0*d" % (w // 10 ** digits, digits, w % 10 ** digits)

    bkind = {}
    for kind, i in contacts:
        bkind.setdefault(i, set()).add(kind)
    pts = []
    for i in range(n):
        xi, yi = trunc(z[i]), trunc(z[n + i])
        ks = bkind.get(i, set())
        if "x0" in ks:
            xi = 0
        if "y0" in ks:
            yi = 0
        if "x1" in ks:
            xi = 10 ** digits
        if "y1" in ks:
            yi = 10 ** digits
        if "hyp" in ks:
            yi = 10 ** digits - xi
        pts.append([dec(xi), dec(yi)])
    result = {"variant": variant, "n": n, "points": pts,
              "refinement": {"program": "heilbronn_refine.py", "source": os.path.basename(path), "ties": len(ties), "contacts": len(contacts),
                             "unknowns": nun, "newton_iterations": it, "max_residual": mp.nstr(res, 5), "dps": dps,
                             "value_estimate": mp.nstr(z[2 * n] / (1 if variant == "triangle" else 2), dps - 10)}}
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result["refinement"], indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("out")
    ap.add_argument("--dps", type=int, default=60)
    ap.add_argument("--digits", type=int, default=40)
    a = ap.parse_args()
    refine(a.file, a.out, a.dps, a.digits)
