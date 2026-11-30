#!/usr/bin/env python3
"""Fast float64 screening for finite Heilbronn configurations (numba).

Basin hopping.  A move (relocate one or two points, or jiggle all of them) is
followed by normalised gradient ascent on a soft minimum of the triangle areas
(temperature and step length annealed geometrically) and accepted by a
Metropolis rule; only configurations that end close to the best one found are
handed to the SLP polisher in heilbronn_opt.py.  Random restart after
`patience` moves without progress.  Everything here is floating point: results are candidates
for heilbronn_verify.py, never evidence.
"""
import argparse
import math
import os
import sys
import time

import numpy as np
from numba import njit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heilbronn_opt as ho

CODE = {"square": 0, "triangle": 1, "convex": 2}


@njit(cache=True)
def _hull(x, y, order, H):
    """Monotone chain; `order` = argsort by (x, y).  Returns hull size, indices in H (ccw)."""
    n = x.shape[0]
    k = 0
    for ii in range(n):
        i = order[ii]
        while k >= 2:
            a, b = H[k - 2], H[k - 1]
            if (x[b] - x[a]) * (y[i] - y[a]) - (y[b] - y[a]) * (x[i] - x[a]) <= 0:
                k -= 1
            else:
                break
        H[k] = i
        k += 1
    lo = k + 1
    for ii in range(n - 2, -1, -1):
        i = order[ii]
        while k >= lo:
            a, b = H[k - 2], H[k - 1]
            if (x[b] - x[a]) * (y[i] - y[a]) - (y[b] - y[a]) * (x[i] - x[a]) <= 0:
                k -= 1
            else:
                break
        H[k] = i
        k += 1
    return k - 1


@njit(cache=True)
def anneal(P, code, iters, lr0, lr1, tau0, tau1, I, J, K):
    n = P.shape[0]
    nt = I.shape[0]
    x = P[:, 0].copy()
    y = P[:, 1].copy()
    gx = np.zeros(n)
    gy = np.zeros(n)
    d = np.empty(nt)
    H = np.empty(2 * n + 2, dtype=np.int64)
    for it in range(iters):
        frac = it / (iters - 1.0)
        lr = lr0 * (lr1 / lr0) ** frac
        tau = tau0 * (tau1 / tau0) ** frac
        m = 1e300
        for t in range(nt):
            i, j, k = I[t], J[t], K[t]
            v = (x[j] - x[i]) * (y[k] - y[i]) - (x[k] - x[i]) * (y[j] - y[i])
            d[t] = v
            a = abs(v)
            if a < m:
                m = a
        inv = 1.0 / (tau * max(m, 1e-9))
        for i in range(n):
            gx[i] = 0.0
            gy[i] = 0.0
        W = 0.0
        for t in range(nt):
            v = d[t]
            a = abs(v)
            e = (a - m) * inv
            if e > 30.0:
                continue
            w = math.exp(-e)
            W += w
            if v < 0:
                w = -w
            i, j, k = I[t], J[t], K[t]
            gx[i] += w * (y[j] - y[k])
            gy[i] += w * (x[k] - x[j])
            gx[j] += w * (y[k] - y[i])
            gy[j] += w * (x[i] - x[k])
            gx[k] += w * (y[i] - y[j])
            gy[k] += w * (x[j] - x[i])
        scale = 1.0
        if code == 2:
            # objective m / A2: direction g/W - (m/A2) * grad A2
            order = np.argsort(x + 1e-9 * y)
            h = _hull(x, y, order, H)
            A2 = 0.0
            for q in range(h):
                a_, b_ = H[q], H[(q + 1) % h]
                A2 += x[a_] * y[b_] - x[b_] * y[a_]
            c = m / A2 * W
            for q in range(h):
                p_, c_, n_ = H[(q - 1) % h], H[q], H[(q + 1) % h]
                gx[c_] -= c * (y[n_] - y[p_])
                gy[c_] -= c * (x[p_] - x[n_])
            scale = math.sqrt(abs(A2) / 2.0)
        # drop gradient components blocked by the container boundary
        if code == 0:
            for i in range(n):
                if (x[i] <= 0.0 and gx[i] < 0.0) or (x[i] >= 1.0 and gx[i] > 0.0):
                    gx[i] = 0.0
                if (y[i] <= 0.0 and gy[i] < 0.0) or (y[i] >= 1.0 and gy[i] > 0.0):
                    gy[i] = 0.0
        elif code == 1:
            for i in range(n):
                if x[i] + y[i] >= 1.0 - 1e-15 and gx[i] + gy[i] > 0.0:
                    sh = 0.5 * (gx[i] + gy[i])
                    gx[i] -= sh
                    gy[i] -= sh
                if x[i] <= 0.0 and gx[i] < 0.0:
                    gx[i] = 0.0
                if y[i] <= 0.0 and gy[i] < 0.0:
                    gy[i] = 0.0
        g = 0.0
        for i in range(n):
            g = max(g, abs(gx[i]), abs(gy[i]))
        if g <= 0.0:
            break
        st = lr * scale / g
        for i in range(n):
            x[i] += st * gx[i]
            y[i] += st * gy[i]
            if code == 0:
                x[i] = min(max(x[i], 0.0), 1.0)
                y[i] = min(max(y[i], 0.0), 1.0)
            elif code == 1:
                if x[i] < 0.0:
                    x[i] = 0.0
                if y[i] < 0.0:
                    y[i] = 0.0
                s = x[i] + y[i] - 1.0
                if s > 0.0:
                    x[i] -= 0.5 * s
                    y[i] -= 0.5 * s
                    if x[i] < 0.0:
                        x[i] = 0.0
                        y[i] = 1.0
                    if y[i] < 0.0:
                        y[i] = 0.0
                        x[i] = 1.0
    out = np.empty((n, 2))
    out[:, 0] = x
    out[:, 1] = y
    return out


def relocate(P, variant, rng, k, greedy=True, cand=400):
    """Move k points: stress-weighted choice, re-inserted at the best of `cand`
    sampled positions (largest smallest-triangle with the remaining pairs)."""
    n = len(P)
    I, J, K = ho.triples(n)
    ad = np.abs(ho.dets(P))
    w = np.full(n, 0.5)
    tight = np.nonzero(ad <= ad.min() * 1.03)[0]
    for a in (I, J, K):
        np.add.at(w, a[tight], 1.0)
    if rng.random() < 0.3:
        w[:] = 1.0
    rem = rng.choice(n, size=k, replace=False, p=w / w.sum())
    Q = P[np.setdiff1d(np.arange(n), rem)]
    lo, hi = P.min(axis=0), P.max(axis=0)
    for _ in range(k):
        if variant == "convex":
            pad = 0.08 * (hi - lo)
            C = (lo - pad) + rng.random((cand, 2)) * (hi - lo + 2 * pad)
        else:
            C = ho.random_points(cand, variant, rng)
        if greedy:
            a, b = np.triu_indices(len(Q), 1)
            ax, ay, bx, by = Q[a, 0], Q[a, 1], Q[b, 0], Q[b, 1]
            dd = np.abs((bx - ax)[None, :] * (C[:, 1][:, None] - ay[None, :]) - (by - ay)[None, :] * (C[:, 0][:, None] - ax[None, :])).min(axis=1)
            if variant == "convex":
                # penalise candidates far outside the current hull (they inflate the region)
                c0 = P.mean(axis=0)
                rad = np.abs(P - c0).max()
                dd = dd / (1.0 + np.maximum(0.0, np.abs(C - c0).max(axis=1) / rad - 1.0) * 4.0)
            top = np.argsort(dd)[-5:]
            Q = np.vstack([Q, C[rng.choice(top)]])
        else:
            Q = np.vstack([Q, C[0]])
    return Q


def signature(P, variant):
    """Sorted normalised triangle areas: invariant under relabelling (and under
    affine maps for the convex variant); used to recognise a known basin."""
    return np.sort(np.abs(ho.dets(P))) / ho.area2(P, variant)


def run(args):
    rng = np.random.default_rng(args.seed)
    n, variant = args.n, args.variant
    code = CODE[variant]
    I, J, K = (a.astype(np.int64) for a in ho.triples(n))
    t0 = time.time()
    best, bf = None, -1.0
    if args.init:
        best = ho.load_points(args.init)
        best, bf = ho.slp(best, variant, r0=1e-4)
        print(f"[{time.time()-t0:7.1f}s] seed polished: {bf:.16f}", flush=True)
    best_sig = signature(best, variant) if best is not None else None
    nstart = npol = nhit = nrestart = 0
    last_print = t0
    cur, fc, since = None, -1.0, 0
    runbest = -1.0
    while time.time() - t0 < args.time:
        if cur is None or since > args.patience:
            nrestart += 1
            if best is not None and args.init and rng.random() < 0.7:
                cur, fc = best.copy(), bf
            else:
                fc = -1.0
                for _ in range(20):
                    P = anneal(ho.random_points(n, variant, rng), code, args.iters, 0.05, 2e-6, 1.0, 0.003, I, J, K)
                    f = ho.objective(P, variant)
                    nstart += 1
                    if f > fc:
                        cur, fc = P, f
            since, runbest = 0, fc
        u = rng.random()
        scale = 1.0 if variant != "convex" else math.sqrt(ho.area2(cur, variant) / 2)
        if u < 0.45:
            P0 = relocate(cur, variant, rng, 1)
            lr0 = 0.01
        elif u < 0.6:
            P0 = relocate(cur, variant, rng, 2)
            lr0 = 0.015
        elif u < 0.75:
            P0 = relocate(cur, variant, rng, 1, greedy=False)
            lr0 = 0.02
        else:
            sig = 10 ** rng.uniform(-2.5, -1.2)
            P0 = cur + rng.normal(0, sig * scale, cur.shape)
            if variant == "triangle":
                P0 = np.abs(P0)
                fl = P0.sum(axis=1) > 1
                P0[fl] = P0[fl] / (P0[fl].sum(axis=1, keepdims=True) + 1e-9)
            elif variant == "square":
                P0 = np.clip(P0, 0, 1)
            lr0 = max(2 * sig, 0.004)
        P = anneal(P0, code, args.iters, lr0, 2e-6, 0.3, 0.003, I, J, K)
        f = ho.objective(P, variant)
        nstart += 1
        since += 1
        is_runbest = f > runbest
        if f > fc * (1.0 - args.temp * rng.exponential()):
            cur, fc = P, f
            if f > runbest * (1 + 1e-6):
                runbest, since = f, 0
        if f > args.thresh * bf and (is_runbest or f > 0.9995 * bf):
            sg = signature(P, variant)
            if best_sig is not None and np.abs(sg - best_sig).mean() < 0.004 * best_sig.mean():
                nhit += 1  # fell back into the incumbent's basin: no need to polish
                continue
            P, f = ho.slp(P, variant, r0=2e-3, rmin=1e-12 if f > 0.999 * bf else 1e-8)
            npol += 1
            if f > bf * (1 + 1e-12):
                if f > bf * (1 + 1e-9):
                    nhit = 1
                P, f = ho.slp(P, variant, r0=1e-6, rmin=1e-13)
                best, bf = P, f
                best_sig = signature(best, variant)
                cur, fc = P.copy(), f
                runbest, since = f, 0
                print(f"[{time.time()-t0:7.1f}s] move {nstart} restart {nrestart}, polish {npol}: new best {bf:.16f}", flush=True)
                if args.out:
                    ho.save(args.out, best, variant, bf, {"mode": "seeded" if args.init else "from scratch", "seed": args.seed, "moves": nstart, "seconds": round(time.time() - t0, 1), "program": "heilbronn_fast.py"})
        if time.time() - last_print > 120:
            last_print = time.time()
            print(f"[{time.time()-t0:7.1f}s] moves {nstart} restarts {nrestart} polished {npol} cur {fc:.10f} best {bf:.16f} hits {nhit}", flush=True)
    print(f"done: {nstart} moves, {nrestart} restarts, {npol} polished in {time.time()-t0:.1f}s, best {bf:.16f}, returns to the best basin: {nhit}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("variant", choices=list(CODE))
    ap.add_argument("n", type=int)
    ap.add_argument("--time", type=float, default=60.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--iters", type=int, default=1500)
    ap.add_argument("--patience", type=int, default=1500, help="moves without progress before a random restart")
    ap.add_argument("--temp", type=float, default=0.004, help="relative Metropolis temperature for accepting a worse configuration")
    ap.add_argument("--thresh", type=float, default=0.993, help="polish when the screened value exceeds thresh * best")
    ap.add_argument("--init")
    ap.add_argument("--out")
    run(ap.parse_args())
