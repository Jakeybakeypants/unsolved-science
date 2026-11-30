#!/usr/bin/env python3
"""PHYS-21460 spec audit: numerical illustration of the (already proved)
Kesten-Stigum threshold for the symmetric two-community sparse SBM.

Model: G(n, a/n, b/n), two balanced planted groups (+1/-1), mean degree
c = (a+b)/2, signal-to-noise ratio lambda = (a-b)^2 / (2(a+b)).
Theorem: non-trivial detection is impossible for lambda < 1 (Mossel, Neeman,
Sly, arXiv:1202.1499) and efficiently possible for lambda > 1 (Mossel, Neeman,
Sly, arXiv:1311.4115, Combinatorica 38(3):665-708, 2018; independently
Massoulie, arXiv:1311.3085).

Method: Bethe-Hessian spectral clustering (Saade, Krzakala, Zdeborova 2014),
H(r) = (r^2 - 1) I - r A + D with r = sqrt(c_hat), c_hat the empirical mean
degree; labels = sign of the eigenvector of the 2nd smallest eigenvalue.
Baseline: sign of the 2nd eigenvector of the plain adjacency matrix A, which
is known to fail in very sparse graphs (localisation on high-degree vertices).

Overlap = max over the global label flip of (2 * fraction_correct - 1), so 0 is
chance and 1 is perfect. Fixed seeds; numpy + scipy only.

A simulation ILLUSTRATES the theorem at finite n; it does not prove it.
Usage: python3 ks_threshold_demo.py   (writes results.json next to this file)
"""
import json
import os
import platform
import time

import numpy as np
import scipy
import scipy.sparse as sp
import scipy.sparse.linalg as sla

MEAN_DEGREE = 4.0
# (n, lambda grid, seeds). Lanczos converges slowly below KS (no isolated
# eigenvalue), so the larger n uses a shorter grid and fewer seeds to keep the
# total runtime under 5 minutes on 4 CPU cores.
RUNS = [
    (20000, [0.5, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.25, 1.5, 2.0, 3.0], [0, 1, 2, 3, 4]),
    (50000, [0.5, 0.9, 1.1, 1.5, 2.0], [0, 1, 2]),
]


def _distinct_pairs(m, draw, rng):
    """m distinct unordered pairs (as int64 keys) from the sampler draw(k)."""
    keys = np.empty(0, dtype=np.int64)
    while keys.size < m:
        keys = np.unique(np.concatenate([keys, draw(m - keys.size)]))
    if keys.size > m:
        keys = rng.choice(keys, size=m, replace=False)
    return keys


def sample_sbm(n, a, b, rng):
    """Exact sparse symmetric 2-block SBM G(n, a/n, b/n).

    For each block pair, the edge count is Binomial(#pairs, p) and that many
    distinct pairs are drawn uniformly, which is the same distribution as
    independent Bernoulli(p) edges. Returns (adjacency CSR, labels +/-1).
    """
    sigma = np.ones(n, dtype=np.int8)
    sigma[n // 2:] = -1
    rng.shuffle(sigma)
    g1 = np.flatnonzero(sigma == 1)
    g2 = np.flatnonzero(sigma == -1)
    rows, cols = [], []

    def within(g, p):
        k = g.size

        def draw(t):
            u = rng.integers(0, k, size=t)
            v = rng.integers(0, k, size=t)
            ok = u != v
            lo, hi = np.minimum(u[ok], v[ok]), np.maximum(u[ok], v[ok])
            return lo.astype(np.int64) * k + hi
        m = rng.binomial(k * (k - 1) // 2, p)
        keys = _distinct_pairs(m, draw, rng)
        rows.append(g[keys // k]); cols.append(g[keys % k])

    def between(p):
        k1, k2 = g1.size, g2.size

        def draw(t):
            return rng.integers(0, k1, size=t).astype(np.int64) * k2 + rng.integers(0, k2, size=t)
        m = rng.binomial(k1 * k2, p)
        keys = _distinct_pairs(m, draw, rng)
        rows.append(g1[keys // k2]); cols.append(g2[keys % k2])

    within(g1, a / n)
    within(g2, a / n)
    between(b / n)
    i = np.concatenate(rows); j = np.concatenate(cols)
    A = sp.coo_matrix((np.ones(i.size), (i, j)), shape=(n, n))
    A = (A + A.T).tocsr()
    return A, sigma


def overlap(pred, sigma):
    agree = np.mean(pred == sigma)
    return float(abs(2.0 * agree - 1.0))


def signs(v, rng):
    s = np.sign(v)
    zero = s == 0
    s[zero] = rng.choice([-1, 1], size=int(zero.sum()))
    return s.astype(np.int8)


def bethe_hessian_labels(A, rng):
    n = A.shape[0]
    deg = np.asarray(A.sum(axis=1)).ravel()
    r = np.sqrt(deg.mean())
    H = sp.identity(n, format="csr") * (r * r - 1.0) - r * A + sp.diags(deg)
    v0 = rng.standard_normal(n)
    # Smallest eigenvalues of H = largest of (shift*I - H); shift exceeds the
    # Gershgorin bound on the spectrum of H, so M = shift*I - H is positive.
    shift = (r * r - 1.0) + r * deg.max() + deg.max()
    M = sp.identity(n, format="csr") * shift - H
    vals, vecs = sla.eigsh(M, k=2, which="LA", v0=v0, tol=1e-6, maxiter=100000)
    order = np.argsort(-vals)  # descending in M = ascending in H
    return signs(vecs[:, order[1]], rng), shift - vals[order]


def adjacency_labels(A, rng):
    v0 = rng.standard_normal(A.shape[0])
    vals, vecs = sla.eigsh(A, k=2, which="LA", v0=v0, tol=1e-6, maxiter=20000)
    order = np.argsort(-vals)
    return signs(vecs[:, order[1]], rng)


def summarize(x):
    x = np.asarray(x, dtype=float)
    return {
        "mean": round(float(x.mean()), 4),
        "sem": round(float(x.std(ddof=1) / np.sqrt(x.size)), 4),
        "min": round(float(x.min()), 4),
        "max": round(float(x.max()), 4),
        "values": [round(float(v), 4) for v in x],
    }


def main():
    t0 = time.time()
    rows = []
    for n, lambdas, seeds in RUNS:
        for lam in lambdas:
            a = MEAN_DEGREE + np.sqrt(lam * MEAN_DEGREE)
            b = MEAN_DEGREE - np.sqrt(lam * MEAN_DEGREE)
            bh, adj, neg = [], [], []
            for seed in seeds:
                rng = np.random.default_rng([21460, n, int(round(lam * 1000)), seed])
                A, sigma = sample_sbm(n, a, b, rng)
                lab, vals_h = bethe_hessian_labels(A, rng)
                bh.append(overlap(lab, sigma))
                neg.append([round(float(v), 4) for v in vals_h])
                adj.append(overlap(adjacency_labels(A, rng), sigma))
            row = {
                "n": n,
                "lambda_snr": lam,
                "a": round(float(a), 6),
                "b": round(float(b), 6),
                "regime": "below_KS" if lam < 1 else ("at_KS" if lam == 1 else "above_KS"),
                "bethe_hessian_overlap": summarize(bh),
                "adjacency_overlap": summarize(adj),
                "seeds": seeds,
                "bethe_hessian_two_smallest_eigs": neg,
            }
            rows.append(row)
            print(f"n={n:6d} lambda={lam:4.2f} a={a:.3f} b={b:.3f}  "
                  f"BH overlap {row['bethe_hessian_overlap']['mean']:.3f}"
                  f" +/- {row['bethe_hessian_overlap']['sem']:.3f}   "
                  f"adjacency {row['adjacency_overlap']['mean']:.3f}"
                  f" +/- {row['adjacency_overlap']['sem']:.3f}   "
                  f"[{time.time() - t0:.0f}s]", flush=True)

    well_below = [r for r in rows if r["lambda_snr"] <= 0.5]
    below = [r for r in rows if r["lambda_snr"] < 1]
    above = [r for r in rows if r["lambda_snr"] >= 1.25]
    checks = {
        "max_mean_BH_overlap_lambda_le_0.5": max(r["bethe_hessian_overlap"]["mean"] for r in well_below),
        "max_mean_BH_overlap_lambda_lt_1": max(r["bethe_hessian_overlap"]["mean"] for r in below),
        "min_mean_BH_overlap_lambda_ge_1.25": min(r["bethe_hessian_overlap"]["mean"] for r in above),
        "rule": "consistent if overlap <= 0.05 at lambda <= 0.5 and >= 0.3 at lambda >= 1.25",
    }
    checks["illustration_consistent_with_theorem"] = bool(
        checks["max_mean_BH_overlap_lambda_le_0.5"] <= 0.05
        and checks["min_mean_BH_overlap_lambda_ge_1.25"] >= 0.3
    )
    out = {
        "problem_id": "PHYS-21460",
        "what_this_is": ("Finite-n numerical illustration of the proved Kesten-Stigum "
                         "threshold lambda=1 for the symmetric 2-community SBM. It does "
                         "not prove anything; the theorem is Mossel-Neeman-Sly "
                         "(Combinatorica 38(3):665-708, 2018; arXiv:1311.4115, arXiv:1202.1499) "
                         "and Massoulie (arXiv:1311.3085)."),
        "model": "G(n, a/n, b/n), 2 balanced groups, mean degree (a+b)/2 = %.1f, lambda = (a-b)^2/(2(a+b))" % MEAN_DEGREE,
        "method": "Bethe-Hessian H(r)=(r^2-1)I - rA + D, r = sqrt(empirical mean degree), sign of 2nd-smallest eigenvector (Saade-Krzakala-Zdeborova, arXiv:1406.1880); baseline: sign of 2nd eigenvector of A",
        "overlap_definition": "max over global flip of (2*fraction_correct - 1); 0 = chance",
        "runs": [{"n": n, "lambdas": l, "seeds": sd} for n, l, sd in RUNS],
        "seed_scheme": "numpy default_rng([21460, n, round(1000*lambda), seed])",
        "finite_size_note": ("Near lambda=1 the overlap vanishes continuously and finite-n "
                             "fluctuations are O(n^-1/2); below KS the measured overlap is "
                             "noise around 0, not exactly 0."),
        "results": rows,
        "checks": checks,
        "runtime_seconds": round(time.time() - t0, 1),
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "scipy": scipy.__version__},
    }
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(json.dumps(checks, indent=2))
    print(f"wrote {path} in {out['runtime_seconds']}s")


if __name__ == "__main__":
    main()
