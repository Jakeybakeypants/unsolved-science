#!/usr/bin/env python3
"""Float64 search for finite Heilbronn configurations (MATH-10160 record track).

Nothing in this file is evidence: every number it prints is a floating-point
estimate.  Configurations it writes are decimal strings that must be passed to
heilbronn_verify.py, whose exact value is the only one reported.

Method
  * objective  H(P) = min_{i<j<k} |det(Pi,Pj,Pk)| / (2 * area(region))
    (region: unit square, right triangle (0,0),(1,0),(0,1), or the hull of P).
  * local step: successive linear programming (SLP).  With the orientation
    signs of the near-minimal triples fixed, each |det| is a smooth quadratic;
    linearise around P and solve
         max t  s.t.  s_T (d_T + grad d_T . D) >= t   (T near-active)
                      |D|_inf <= r, container constraints (linear), and for
                      the convex variant grad(hull area) . D <= 0
    with HiGHS, accept if the true objective improves, adapt r.
  * global: random multi-start, plus ruin-and-recreate (remove a few points,
    re-insert each at the best of many sampled positions, SLP again).
"""
import argparse
import json
import math
import os
import sys
import time
from functools import lru_cache

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack as sp_vstack

SQ2 = math.sqrt(2.0)


@lru_cache(maxsize=None)
def triples(n):
    idx = np.array([(i, j, k) for i in range(n) for j in range(i + 1, n) for k in range(j + 1, n)], dtype=np.int32)
    return idx[:, 0].copy(), idx[:, 1].copy(), idx[:, 2].copy()


def dets(P, n=None):
    I, J, K = triples(len(P))
    x, y = P[:, 0], P[:, 1]
    return (x[J] - x[I]) * (y[K] - y[I]) - (x[K] - x[I]) * (y[J] - y[I])


def hull_idx(P):
    """Indices of hull vertices, counter-clockwise (monotone chain)."""
    order = np.lexsort((P[:, 1], P[:, 0]))
    pts = P[order]

    def half(seq):
        h = []
        for i in seq:
            while len(h) >= 2:
                a, b = pts[h[-2]], pts[h[-1]]
                if (b[0] - a[0]) * (pts[i][1] - a[1]) - (b[1] - a[1]) * (pts[i][0] - a[0]) <= 0:
                    h.pop()
                else:
                    break
            h.append(i)
        return h

    lo = half(range(len(pts)))
    up = half(range(len(pts) - 1, -1, -1))
    return order[np.array(lo[:-1] + up[:-1])]


def area2(P, variant, H=None):
    if variant == "square":
        return 2.0
    if variant == "triangle":
        return 1.0
    if H is None:
        H = hull_idx(P)
    q = P[H]
    r = np.roll(q, -1, axis=0)
    return float(np.sum(q[:, 0] * r[:, 1] - r[:, 0] * q[:, 1]))


def feasible(P, variant, tol=0.0):
    if variant == "square":
        return bool(np.all(P >= -tol) and np.all(P <= 1 + tol))
    if variant == "triangle":
        return bool(np.all(P >= -tol) and np.all(P.sum(axis=1) <= 1 + tol))
    return True


def objective(P, variant):
    if not feasible(P, variant):
        return -1.0
    d = np.abs(dets(P))
    return float(d.min() / area2(P, variant))


def slp(P, variant, r0=None, rmin=1e-12, maxit=400, max_active=6000, verbose=False):
    P = P.copy()
    n = len(P)
    I, J, K = triples(n)
    nv = 2 * n + 1
    if r0 is None:
        r0 = 0.05 / math.sqrt(n)
    r = r0
    f = objective(P, variant)
    if f <= 0:
        return P, f
    stall = 0
    for it in range(maxit):
        x, y = P[:, 0], P[:, 1]
        d = (x[J] - x[I]) * (y[K] - y[I]) - (x[K] - x[I]) * (y[J] - y[I])
        ad = np.abs(d)
        m = ad.min()
        scale = max(np.ptp(x), np.ptp(y))
        H = hull_idx(P) if variant == "convex" else None
        a2 = area2(P, variant, H)
        # near-active triples: could become minimal within the trust region
        perim = (np.hypot(x[J] - x[I], y[J] - y[I]) + np.hypot(x[K] - x[J], y[K] - y[J]) + np.hypot(x[I] - x[K], y[I] - y[K]))
        slack = ad - m - 2.0 * SQ2 * r * perim
        act = np.nonzero(slack <= 0)[0]
        if len(act) > max_active:
            act = np.argpartition(slack, max_active)[:max_active]
        s = np.sign(d[act])
        s[s == 0] = 1.0
        i, j, k = I[act], J[act], K[act]
        na = len(act)
        rows = np.repeat(np.arange(na), 7)
        cols = np.stack([i, n + i, j, n + j, k, n + k, np.full(na, 2 * n)], axis=1).ravel()
        # gradient of det wrt (xi, yi, xj, yj, xk, yk)
        g = np.stack([y[j] - y[k], x[k] - x[j], y[k] - y[i], x[i] - x[k], y[i] - y[j], x[j] - x[i]], axis=1)
        # scaled LP: step = r * D', |det| target = m + r * tau; all coefficients O(1)
        vals = np.concatenate([-(s[:, None] * g), np.ones((na, 1))], axis=1).ravel()
        A = csr_matrix((vals, (rows, cols)), shape=(na, nv))
        b = (ad[act] - m) / r
        lb = np.full(nv, -1.0)
        ub = np.full(nv, 1.0)
        lb[-1], ub[-1] = 0.0, 1e9
        extraA, extrab = [], []
        if variant == "square":
            lb[:n] = np.maximum(lb[:n], -x / r)
            ub[:n] = np.minimum(ub[:n], (1 - x) / r)
            lb[n:2 * n] = np.maximum(lb[n:2 * n], -y / r)
            ub[n:2 * n] = np.minimum(ub[n:2 * n], (1 - y) / r)
        elif variant == "triangle":
            lb[:n] = np.maximum(lb[:n], -x / r)
            lb[n:2 * n] = np.maximum(lb[n:2 * n], -y / r)
            near = np.nonzero(1 - x - y <= 2 * r)[0]
            if len(near):
                E = np.zeros((len(near), nv))
                E[np.arange(len(near)), near] = 1.0
                E[np.arange(len(near)), n + near] = 1.0
                extraA.append(E)
                extrab.append((1 - x - y)[near] / r)
        else:
            hp, hn = np.roll(H, 1), np.roll(H, -1)
            E = np.zeros((1, nv))
            E[0, H] = y[hn] - y[hp]
            E[0, n + H] = x[hp] - x[hn]
            extraA.append(E)
            extrab.append(np.array([0.0]))
        if extraA:
            A = sp_vstack([A] + [csr_matrix(e) for e in extraA]).tocsr()
            b = np.concatenate([b] + extrab)
        c = np.zeros(nv)
        c[-1] = -1.0
        res = linprog(c, A_ub=A, b_ub=b, bounds=np.stack([lb, ub], axis=1), method="highs")
        if res.status != 0:
            r *= 0.25
            if r < rmin:
                break
            continue
        D = res.x[:2 * n] * r
        tpred = (m + r * res.x[-1]) / a2
        Q = P + np.stack([D[:n], D[n:]], axis=1)
        if variant == "triangle":
            Q = np.maximum(Q, 0.0)
            over = Q.sum(axis=1) - 1.0
            bad = over > 0
            if bad.any():
                Q[bad] -= (over[bad] / 2.0)[:, None] + 1e-17
                Q = np.maximum(Q, 0.0)
        elif variant == "square":
            Q = np.clip(Q, 0.0, 1.0)
        fq = objective(Q, variant)
        pred_gain = tpred - f
        if verbose:
            print(f"it {it} r {r:.2e} act {na} f {f:.15f} pred {tpred:.15f} new {fq:.15f}")
        if fq > f:
            rho = (fq - f) / pred_gain if pred_gain > 0 else 0.0
            gain = fq - f
            P, f = Q, fq
            if variant == "convex":
                # renormalise the gauge: centre and scale to unit hull area
                P = P - P.mean(axis=0)
                P = P / math.sqrt(area2(P, variant) / 2.0)
            if rho > 0.7:
                r = min(2.0 * r, 0.2)
            elif rho < 0.25:
                r *= 0.5
            if gain < 1e-15 * f:
                stall += 1
                if stall >= 3:
                    break
            else:
                stall = 0
        else:
            r *= 0.3
            if pred_gain <= 1e-16 * f and r < 1e-9:
                break
        if r < rmin:
            break
    return P, f


def random_points(n, variant, rng):
    if variant == "square":
        return rng.random((n, 2))
    if variant == "triangle":
        u = rng.random((n, 2))
        flip = u.sum(axis=1) > 1
        u[flip] = 1 - u[flip]
        return u
    # convex: uniform in a disc (the hull then defines the region)
    rad = np.sqrt(rng.random(n)) * 0.56
    th = rng.random(n) * 2 * math.pi
    return np.stack([rad * np.cos(th), rad * np.sin(th)], axis=1)


def spread_start(n, variant, rng, tries=30):
    """Best of a few random sets by objective (cheap pre-selection)."""
    best, bf = None, -1
    for _ in range(tries):
        P = random_points(n, variant, rng)
        f = objective(P, variant)
        if f > bf:
            best, bf = P, f
    return best


def reinsert(P, variant, rng, k, cand=3000, pick="stress"):
    """Ruin and recreate: remove k points, greedily re-insert each one at the
    sampled position that maximises its smallest triangle with existing pairs."""
    n = len(P)
    I, J, K = triples(n)
    if pick == "stress":
        ad = np.abs(dets(P))
        m = ad.min()
        w = np.zeros(n)
        tight = np.nonzero(ad <= m * 1.02)[0]
        for a in (I, J, K):
            np.add.at(w, a[tight], 1.0)
        w = w + 0.5
        rem = rng.choice(n, size=k, replace=False, p=w / w.sum())
    else:
        rem = rng.choice(n, size=k, replace=False)
    keep = np.setdiff1d(np.arange(n), rem)
    Q = P[keep]
    if variant == "convex":
        lo, hi = P.min(axis=0), P.max(axis=0)
        H = P[hull_idx(P)]
    for _ in range(k):
        if variant == "convex":
            # sample inside the current hull (rejection from bounding box)
            C = lo + rng.random((cand * 2, 2)) * (hi - lo)
            Hn = np.roll(H, -1, axis=0)
            inside = np.all((Hn[None, :, 0] - H[None, :, 0]) * (C[:, None, 1] - H[None, :, 1]) - (Hn[None, :, 1] - H[None, :, 1]) * (C[:, None, 0] - H[None, :, 0]) >= 0, axis=1)
            C = C[inside][:cand]
        else:
            C = random_points(cand, variant, rng)
        m_ = len(Q)
        a, b = np.triu_indices(m_, 1)
        ax, ay = Q[a, 0], Q[a, 1]
        bx, by = Q[b, 0], Q[b, 1]
        # det(a, b, c) for all candidates c
        dd = np.abs((bx - ax)[None, :] * (C[:, 1][:, None] - ay[None, :]) - (by - ay)[None, :] * (C[:, 0][:, None] - ax[None, :]))
        best = int(np.argmax(dd.min(axis=1)))
        Q = np.vstack([Q, C[best]])
    return Q


def fmt_points(P, variant, digits=18):
    """Decimal strings; for the bounded variants round toward the interior so
    the literal stays inside the region."""
    out = []
    for x, y in P:
        if variant in ("square", "triangle"):
            q = 10 ** digits
            xi, yi = math.floor(x * q), math.floor(y * q)
            xi, yi = max(xi, 0), max(yi, 0)
            if variant == "square":
                xi, yi = min(xi, q), min(yi, q)
            else:
                while xi + yi > q:
                    if xi >= yi:
                        xi -= 1
                    else:
                        yi -= 1
            out.append(["%d.%0*d" % (xi // q, digits, xi % q), "%d.%0*d" % (yi // q, digits, yi % q)])
        else:
            out.append([("%.*f" % (digits, x)), ("%.*f" % (digits, y))])
    return out


def save(path, P, variant, f, meta=None):
    obj = {"variant": variant, "n": len(P), "float_value_estimate": f, "points": fmt_points(P, variant)}
    if meta:
        obj["search"] = meta
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(tmp, path)


def load_points(path):
    obj = json.load(open(path))
    return np.array([[float(a) for a in p] if isinstance(p[0], str) and "/" not in p[0] else [float(__import__("fractions").Fraction(a)) for a in p] for p in obj["points"]])


def run(args):
    rng = np.random.default_rng(args.seed)
    n, variant = args.n, args.variant
    t0 = time.time()
    best, bf = None, -1.0
    if args.init:
        P = load_points(args.init)
        assert len(P) == n
        best, bf = slp(P, variant)
        print(f"[{time.time()-t0:7.1f}s] seed polished: {bf:.16f}", flush=True)
        if args.out:
            save(args.out, best, variant, bf, {"mode": "seeded", "init": os.path.basename(args.init), "seed": args.seed})
    nstart = 0
    hist = []
    while time.time() - t0 < args.time:
        if best is not None and rng.random() < args.rr:
            k = int(rng.integers(1, args.kmax + 1))
            P0 = reinsert(best, variant, rng, k, cand=args.cand, pick="stress" if rng.random() < 0.7 else "random")
            mode = "rr%d" % k
        else:
            P0 = spread_start(n, variant, rng)
            mode = "random"
        P, f = slp(P0, variant, maxit=args.maxit, rmin=args.rsearch)
        if f > bf * (1 - 1e-5):
            P, f = slp(P, variant, r0=args.rsearch * 4, maxit=args.maxit)
        nstart += 1
        hist.append(f)
        if f > bf * (1 + 1e-13):
            best, bf = P, f
            print(f"[{time.time()-t0:7.1f}s] start {nstart} ({mode}): new best {bf:.16f}", flush=True)
            if args.out:
                save(args.out, best, variant, bf, {"mode": "seeded" if args.init else "from scratch", "seed": args.seed, "starts": nstart, "seconds": round(time.time() - t0, 1)})
    h = np.array(hist) if hist else np.array([bf])
    print(f"done: {nstart} local solves in {time.time()-t0:.1f}s, best {bf:.16f}, hits within 1e-9 rel of best: {int(np.sum(h >= bf*(1-1e-9)))}", flush=True)
    return best, bf


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("variant", choices=["square", "triangle", "convex"])
    ap.add_argument("n", type=int)
    ap.add_argument("--time", type=float, default=60.0, help="wall-clock seconds")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--init", help="JSON configuration to start from (seeded mode)")
    ap.add_argument("--rr", type=float, default=0.5, help="fraction of ruin-and-recreate moves once an incumbent exists")
    ap.add_argument("--kmax", type=int, default=3)
    ap.add_argument("--cand", type=int, default=3000)
    ap.add_argument("--maxit", type=int, default=400)
    ap.add_argument("--rsearch", type=float, default=1e-7, help="trust radius at which a search solve stops (candidates near the best are then polished to 1e-12)")
    ap.add_argument("--out")
    run(ap.parse_args())
