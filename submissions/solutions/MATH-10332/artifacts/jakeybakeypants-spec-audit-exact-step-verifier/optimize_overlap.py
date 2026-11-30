#!/usr/bin/env python3
"""Floating-point search for low-overlap step functions (Erdos minimum overlap problem).

This is the search code that produced certificate_n*.json.  It works in float64 and
proves nothing: only verify_overlap.py, run on the rounded rational certificate
written by make_certificate.py, establishes a bound.

Unknowns: heights h_0..h_{n-1} in [0, 1] with sum n/2 (mass 1 on [0, 2]).
Objective: max over shifts j of c_j(h) = (2/n) * sum_i h_i (1 - h_{i+j}).

Three stages, run as sub-commands (needs numpy and scipy; set OMP_NUM_THREADS=1):

  multistart N SEED0 COUNT OUT
      Random starts, each improved by sequential linear programming: linearize every
      c_j at the current h, minimize the largest linearized value over a box trust
      region |d_i| <= delta with sum(d) = 0 and 0 <= h + d <= 1 (HiGHS through
      scipy.optimize.linprog), accept the step only if the true maximum goes down,
      and grow or shrink delta from the ratio of actual to predicted decrease.
  slp-refine SRC FACTOR OUT [SECONDS] [DELTA]
      Split every step of SRC into FACTOR equal steps (the same function, so the same
      value) and continue the sequential LP.
  lse-refine SRC FACTOR OUT [SECONDS] [BETA0] [BETA1]
      Split steps as above, then minimize the smoothed maximum
      (1/beta) * log(sum_j exp(beta * c_j)) with L-BFGS-B under the box 0 <= h <= 1,
      holding the mass with an augmented-Lagrangian term, for beta doubling from BETA0
      to BETA1.  All c_j and the gradient come from FFT convolutions.

The run behind the submitted certificate (numpy 2.5.3, scipy 1.18.1):
  multistart 60 2000 150 ms60.json               -> seed 2028, 0.3809763 at 60 steps
  slp-refine ms60.json 2 r120.json 300 0.02      -> 0.3809435 at 120 steps
  lse-refine r120.json 2 l240.json 90 1e4 1e8    -> 0.3808883 at 240 steps
  lse-refine l240.json 2 a480.json 400 3e4 1e9   -> 0.3808872 at 480 steps
  lse-refine a480.json 1 e480.json 400 2e3 1e9   -> 0.3808817 at 480 steps (re-anneal, no split)
  lse-refine e480.json 2 r960.json 660 5e6 1e10  -> 0.3808815 at 960 steps
The 60-step multistart ran as three batches (seeds from 0, 1000 and 2000) and was stopped
after 333 starts in all; seed 2028 was the best of them.  Other things tried and not used:
about 120 more random starts at 48, 60 and 84 steps; fourteen of the next-best starts refined
to 240-252 steps (best 0.3809119); random starts given straight to lse-refine (0.3811 or
worse); re-anneals of e480 from beta 450 to 2000 (no gain); and the plain split chain
a480 -> 960 -> 1920 steps (0.3808867).
LP solvers and L-BFGS are not bit-reproducible across versions, so a re-run can land
on slightly different heights; the certificate is the record of what was found.
"""
import json
import sys
import time

import numpy as np
from scipy.optimize import linprog, minimize
from scipy.signal import fftconvolve


def overlaps(h):
    """c_j for j = -(n-1)..(n-1), at index j + n - 1 (direct sums)."""
    return np.correlate(1.0 - h, h, mode="full") * (2.0 / len(h))


def overlaps_fft(h):
    return fftconvolve(1.0 - h, h[::-1], mode="full") * (2.0 / len(h))


def project(h):
    """Clip to [0, 1] and spread the mass error over the interior heights."""
    h = np.clip(h, 0, 1)
    n = len(h)
    for _ in range(100):
        r = n / 2 - h.sum()
        if abs(r) < 1e-13:
            break
        free = (h > 0) & (h < 1)
        h[free] += r / free.sum()
        h = np.clip(h, 0, 1)
    return h


# ---------------------------------------------------------------- sequential LP
def grad_matrix(h, js):
    n = len(h)
    g = 1.0 - h
    G = np.zeros((len(js), n))
    idx = np.arange(n)
    for r, j in enumerate(js):
        a = idx + j
        ok = (a >= 0) & (a < n)
        G[r, ok] += g[a[ok]]                      # d c_j / d h_m gets  (1 - h_{m+j})
        b = idx - j
        ok = (b >= 0) & (b < n)
        G[r, ok] -= h[b[ok]]                      # ... and  - h_{m-j}
    return G * (2.0 / n)


def slp(h, iters=200, delta=0.05, tmax=1e9, dmin=1e-9):
    n = len(h)
    t0 = time.time()
    c = overlaps(h)
    best = c.max()
    js_all = np.arange(-(n - 1), n)
    for _ in range(iters):
        if time.time() - t0 > tmax or delta < dmin:
            break
        sel = c >= best - (4 * delta + 1e-4)
        js = js_all[sel]
        G = grad_matrix(h, js)
        A = np.hstack([G, -np.ones((len(js), 1))])
        cost = np.zeros(n + 1)
        cost[-1] = 1
        lo = np.maximum(-delta, -h)
        hi = np.minimum(delta, 1 - h)
        bounds = [(lo[i], hi[i]) for i in range(n)] + [(None, None)]
        Aeq = np.ones((1, n + 1))
        Aeq[0, -1] = 0
        res = linprog(cost, A_ub=A, b_ub=-c[sel], A_eq=Aeq, b_eq=[0.0], bounds=bounds, method="highs")
        if res.status != 0:
            delta *= 0.5
            continue
        hn = np.clip(h + res.x[:n], 0, 1)
        hn = np.clip(hn + (n / 2 - hn.sum()) / n, 0, 1)
        cn = overlaps(hn)
        val = cn.max()
        if val < best - 1e-13:
            ratio = (best - val) / max(best - res.x[-1], 1e-18)
            h, c, best = hn, cn, val
            if ratio > 0.6:
                delta = min(delta * 1.5, 0.3)
            elif ratio < 0.25:
                delta *= 0.6
        else:
            delta *= 0.4
    return h, best


def random_start(n, rng, kind):
    x = (np.arange(n) + 0.5) / n
    if kind == 0:
        h = rng.random(n)
    elif kind == 1:
        h = 0.5 + 0.3 * np.sin(2 * np.pi * x * rng.uniform(0.5, 3) + rng.uniform(0, 6.3)) + 0.1 * rng.standard_normal(n)
    else:
        h = np.clip(1.2 * np.exp(-((x - 0.5) / rng.uniform(0.2, 0.5)) ** 2) + 0.1 * rng.standard_normal(n), 0, 1)
    h = np.clip(h, 0, 1)
    for _ in range(50):
        h = np.clip(h + (n / 2 - h.sum()) / n, 0, 1)
    return h


def cmd_multistart(n, seed0, count, out):
    bestv = 9.0
    for s in range(seed0, seed0 + count):
        rng = np.random.default_rng(s)
        h, v = slp(random_start(n, rng, s % 3), iters=300, delta=0.1)
        print("seed %d n=%d val=%.9f" % (s, n, v), flush=True)
        if v < bestv:
            bestv = v
            json.dump({"n": n, "val": v, "seed": s, "h": h.tolist()}, open(out, "w"))


def cmd_slp_refine(src, factor, out, tmax=600.0, delta=0.02):
    h = np.repeat(np.array(json.load(open(src))["h"]), factor)
    best = overlaps(h).max()
    print("start", len(h), best, flush=True)
    t0 = time.time()
    while time.time() - t0 < tmax and delta > 1e-7:
        h2, v = slp(h, iters=20, delta=delta, tmax=tmax - (time.time() - t0))
        if v < best - 1e-12:
            gain = best - v
            h, best = h2, v
            json.dump({"n": len(h), "val": best, "h": h.tolist()}, open(out, "w"))
            print("n=%d val=%.10f delta=%.1e" % (len(h), best, delta), flush=True)
            if gain < 2e-9:
                delta *= 0.5
        else:
            delta *= 0.5
    print("final", len(h), best)


# ------------------------------------------------------- smoothed maximum + L-BFGS
def lse_obj(h, beta, lam, rho):
    n = len(h)
    g = 1.0 - h
    c = overlaps_fft(h)
    m = c.max()
    e = np.exp(beta * (c - m))
    s = e.sum()
    p = e / s                                             # weights p_k for shift j = k - (n-1)
    val = m + np.log(s) / beta
    # gradient_m = (2/n) * sum_j p_j (g_{m+j} - h_{m-j})
    A = fftconvolve(p[::-1], g, mode="full")[n - 1: 2 * n - 1]
    B = fftconvolve(p, h, mode="full")[n - 1: 2 * n - 1]
    grad = (2.0 / n) * (A - B)
    r = h.mean() - 0.5
    return val + lam * r + 0.5 * rho * r * r, grad + (lam + rho * r) / n


def lse_refine(h, betas, maxiter=3000, rho=1e3, tmax=1e9):
    n = len(h)
    lam = 0.0
    t0 = time.time()
    best_h = project(h.copy())
    best = overlaps(best_h).max()
    for beta in betas:
        for _ in range(3):
            res = minimize(lse_obj, h, args=(beta, lam, rho), jac=True, method="L-BFGS-B", bounds=[(0, 1)] * n,
                           options={"maxiter": maxiter, "maxfun": 2 * maxiter, "ftol": 1e-15, "gtol": 1e-12, "maxcor": 30})
            h = res.x
            r = h.mean() - 0.5
            lam += rho * r
            if abs(r) < 1e-12:
                break
        hp = project(h.copy())
        v = overlaps(hp).max()
        if v < best:
            best, best_h = v, hp.copy()
        print("  n=%d beta=%.1e val=%.10f best=%.10f t=%.0fs" % (n, beta, v, best, time.time() - t0), flush=True)
        if time.time() - t0 > tmax:
            break
    return best_h, best


def cmd_lse_refine(src, factor, out, tmax=600.0, b0=1e4, b1=1e8):
    h = np.repeat(np.array(json.load(open(src))["h"]), factor)
    print("start", len(h), overlaps(h).max(), flush=True)
    betas = np.geomspace(b0, b1, int(round(np.log2(b1 / b0))) + 1)
    h, v = lse_refine(h, betas, tmax=tmax)
    json.dump({"n": len(h), "val": v, "h": h.tolist()}, open(out, "w"))
    print("final", len(h), v)


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "multistart":
        cmd_multistart(int(a[0]), int(a[1]), int(a[2]), a[3])
    elif cmd == "slp-refine":
        cmd_slp_refine(a[0], int(a[1]), a[2], *[float(x) for x in a[3:5]])
    elif cmd == "lse-refine":
        cmd_lse_refine(a[0], int(a[1]), a[2], *[float(x) for x in a[3:6]])
    else:
        sys.exit(__doc__)
