#!/usr/bin/env python3
"""Wolff single-cluster Monte Carlo of the 3D XY model on L^3 periodic lattices.

H = -beta * sum_<ij> s_i . s_j,  s_i a unit vector in the plane (angle theta_i).

For each run (L, beta_sim, seed) the script writes a time series of
  E   = sum over nearest-neighbour bonds of s_i . s_j   (so the weight is exp(beta*E))
  M2  = |sum_i s_i|^2
  Fk  = (1/3) sum_{d=x,y,z} |sum_i s_i exp(i 2 pi x_d / L)|^2
which is all the analysis needs for single-histogram reweighting in beta of the
Binder cumulant U4 = <M2^2>/<M2>^2, of xi_2nd/L, and of their beta-derivatives.

Each measurement is taken after n_cl Wolff clusters, n_cl chosen during
thermalisation so that n_cl * <cluster size> ~ V (about one sweep).

Usage:
  python3 xy_wolff.py --out DIR [--sizes 8 12 16 24 32 48 64] [--chains 4] [--procs 4]
                      [--beta 0.45417] [--nmeas N] [--seed 20261130]
Seeds are fixed: chain c of size L uses seed = base_seed + 1000*L + c.
Requires numpy and numba.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import time
from multiprocessing import Pool

import numpy as np
from numba import njit


@njit(cache=True)
def _seed(s):
    np.random.seed(s)


@njit(cache=True)
def _wolff_cluster(cx, cy, L, beta, stack, flag, mark):
    """Grow and flip one Wolff cluster. Returns its size. `flag` holds the cluster id
    of the last cluster a site joined; `mark` is this cluster's id (avoids clearing)."""
    V = L * L * L
    phi = 2.0 * math.pi * np.random.random()
    rx = math.cos(phi)
    ry = math.sin(phi)
    i0 = np.random.randint(V)
    flag[i0] = mark
    p0 = cx[i0] * rx + cy[i0] * ry
    cx[i0] -= 2.0 * p0 * rx
    cy[i0] -= 2.0 * p0 * ry
    # store the projection before the flip (sign flips with the spin)
    top = 0
    stack[top] = i0
    top += 1
    size = 1
    L2 = L * L
    while top > 0:
        top -= 1
        i = stack[top]
        # projection of the (already flipped) spin: pi_new = -pi_old
        pi = -(cx[i] * rx + cy[i] * ry)
        x = i % L
        y = (i // L) % L
        z = i // L2
        for nb in range(6):
            if nb == 0:
                j = i + 1 if x < L - 1 else i - (L - 1)
            elif nb == 1:
                j = i - 1 if x > 0 else i + (L - 1)
            elif nb == 2:
                j = i + L if y < L - 1 else i - (L - 1) * L
            elif nb == 3:
                j = i - L if y > 0 else i + (L - 1) * L
            elif nb == 4:
                j = i + L2 if z < L - 1 else i - (L - 1) * L2
            else:
                j = i - L2 if z > 0 else i + (L - 1) * L2
            if flag[j] == mark:
                continue
            pj = cx[j] * rx + cy[j] * ry
            arg = 2.0 * beta * pi * pj
            if arg > 0.0:
                if np.random.random() < 1.0 - math.exp(-arg):
                    flag[j] = mark
                    cx[j] -= 2.0 * pj * rx
                    cy[j] -= 2.0 * pj * ry
                    stack[top] = j
                    top += 1
                    size += 1
    return size


@njit(cache=True)
def _measure(cx, cy, L, ck, sk):
    V = L * L * L
    L2 = L * L
    E = 0.0
    mx = 0.0
    my = 0.0
    # Fourier sums at k = 2 pi / L along each axis: re/im for each spin component
    fr = np.zeros((3, 2))
    fi = np.zeros((3, 2))
    for i in range(V):
        x = i % L
        y = (i // L) % L
        z = i // L2
        sx = cx[i]
        sy = cy[i]
        jx = i + 1 if x < L - 1 else i - (L - 1)
        jy = i + L if y < L - 1 else i - (L - 1) * L
        jz = i + L2 if z < L - 1 else i - (L - 1) * L2
        E += sx * (cx[jx] + cx[jy] + cx[jz]) + sy * (cy[jx] + cy[jy] + cy[jz])
        mx += sx
        my += sy
        fr[0, 0] += sx * ck[x]
        fi[0, 0] += sx * sk[x]
        fr[0, 1] += sy * ck[x]
        fi[0, 1] += sy * sk[x]
        fr[1, 0] += sx * ck[y]
        fi[1, 0] += sx * sk[y]
        fr[1, 1] += sy * ck[y]
        fi[1, 1] += sy * sk[y]
        fr[2, 0] += sx * ck[z]
        fi[2, 0] += sx * sk[z]
        fr[2, 1] += sy * ck[z]
        fi[2, 1] += sy * sk[z]
    Fk = 0.0
    for d in range(3):
        for c in range(2):
            Fk += fr[d, c] ** 2 + fi[d, c] ** 2
    return E, mx * mx + my * my, Fk / 3.0


@njit(cache=True)
def _run(L, beta, seed, ntherm_sweeps, nmeas, ncl_fixed):
    _seed(seed)
    V = L * L * L
    cx = np.empty(V)
    cy = np.empty(V)
    for i in range(V):
        t = 2.0 * math.pi * np.random.random()
        cx[i] = math.cos(t)
        cy[i] = math.sin(t)
    stack = np.empty(V, dtype=np.int64)
    flag = np.zeros(V, dtype=np.int64)
    mark = 0
    # thermalise for ntherm_sweeps * V flipped sites; the second half sets <cluster size>
    tot = 0.0
    while tot < 0.5 * ntherm_sweeps * V:
        mark += 1
        tot += _wolff_cluster(cx, cy, L, beta, stack, flag, mark)
    tot2 = 0.0
    n2 = 0
    while tot2 < 0.5 * ntherm_sweeps * V:
        mark += 1
        tot2 += _wolff_cluster(cx, cy, L, beta, stack, flag, mark)
        n2 += 1
    mean_c = tot2 / n2
    ncl = ncl_fixed if ncl_fixed > 0 else max(1, int(round(V / mean_c)))
    ck = np.empty(L)
    sk = np.empty(L)
    for x in range(L):
        ck[x] = math.cos(2.0 * math.pi * x / L)
        sk[x] = math.sin(2.0 * math.pi * x / L)
    out = np.empty((nmeas, 3))
    csum = 0.0
    for m in range(nmeas):
        for c in range(ncl):
            mark += 1
            csum += _wolff_cluster(cx, cy, L, beta, stack, flag, mark)
        E, M2, Fk = _measure(cx, cy, L, ck, sk)
        out[m, 0] = E
        out[m, 1] = M2
        out[m, 2] = Fk
    return out, ncl, csum / (nmeas * ncl)


def _job(args):
    L, beta, seed, nmeas, outdir = args
    t0 = time.time()
    data, ncl, meanc = _run(L, beta, seed, NTHERM_SWEEPS, nmeas, 0)
    path = pathlib.Path(outdir) / f"xy_L{L:03d}_s{seed}.npz"
    np.savez_compressed(path, data=data, L=L, beta=beta, seed=seed, ncl=ncl, mean_cluster=meanc)
    return {"L": L, "seed": seed, "beta": beta, "nmeas": nmeas, "clusters_per_meas": int(ncl),
            "mean_cluster_size": float(meanc), "seconds": round(time.time() - t0, 1), "file": path.name}


NTHERM_SWEEPS = 500  # thermalisation, in sweep equivalents (Wolff tau_int is O(1) sweeps)


def default_nmeas(L):
    # Full plan (about 3 h of single-core time, < 1 h on 4 free cores). The submitted run used
    # --sizes 8 12 16 24 32 48 --scale 0.2 because the shared container was heavily loaded.
    return {8: 400000, 12: 300000, 16: 250000, 24: 150000, 32: 100000, 48: 50000, 64: 20000}.get(L, 20000)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sizes", type=int, nargs="+", default=[8, 12, 16, 24, 32, 48, 64])
    ap.add_argument("--chains", type=int, default=4)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--beta", type=float, default=0.45417)
    ap.add_argument("--nmeas", type=int, default=0, help="per chain; 0 = size-dependent default")
    ap.add_argument("--scale", type=float, default=1.0, help="multiply default nmeas")
    ap.add_argument("--seed", type=int, default=20261130)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    _run(4, a.beta, 1, 10, 10, 0)  # compile once before forking
    jobs = []
    for L in sorted(a.sizes, reverse=True):  # big lattices first for load balance
        n = a.nmeas or int(default_nmeas(L) * a.scale)
        for c in range(a.chains):
            jobs.append((L, a.beta, a.seed + 1000 * L + c, n, str(out)))
    t0 = time.time()
    with Pool(a.procs) as pool:
        logs = []
        for r in pool.imap_unordered(_job, jobs):
            print(json.dumps(r), flush=True)
            logs.append(r)
    meta = {"beta_sim": a.beta, "sizes": a.sizes, "chains": a.chains, "base_seed": a.seed,
            "wall_seconds": round(time.time() - t0, 1), "runs": sorted(logs, key=lambda r: (r["L"], r["seed"]))}
    (out / "run_meta.json").write_text(json.dumps(meta, indent=1))
    print(f"done in {meta['wall_seconds']} s")


if __name__ == "__main__":
    main()
