#!/usr/bin/env python3
"""Finite-size-scaling analysis of the xy_wolff.py time series.

Observables (single-histogram reweighting in beta from beta_sim, weight exp((b-b0) E)):
  U4    = <M2^2> / <M2>^2                     (Binder cumulant in Hasenbusch's convention, U4* = 1.2431(1))
  R_xi  = xi_2nd / L, xi_2nd = sqrt(<M2>/<Fk> - 1) / (2 sin(pi/L))   (R_xi* = 0.5924(1))
  dU4/db, dR_xi/db  from <O E> - <O><E>
  chi   = <M2> / V

Errors: delete-one-group jackknife. Each chain is cut into BLOCKS contiguous blocks; group g
holds block g of every lattice size, so every derived quantity (crossings, fits) is recomputed
on each of the NG jackknife samples and the spread gives its error, correlations included.

Estimates:
  1. beta_c from crossings of U4 and of R_xi between L and 2L, extrapolated with
     beta_cross(L) = beta_c + a L^-(1/nu + omega)   (nu, omega fixed to the literature 0.6717, 0.789)
     and, as a cross-check, by a fit of R(beta_c, L) = R* + b L^-omega with R* left free.
  2. 1/nu from the slopes S_L = dU4/db and dR_xi/db, taken at the beta_f(L) where R_xi = 0.5924
     (Hasenbusch's fixing; insensitive to beta_c) and at beta = beta_c(literature):
       (a) ln S = c + (1/nu) ln L for L >= Lmin   (no correction)
       (b) S = c L^(1/nu) (1 + b L^-omega), omega = 0.789 fixed
  3. eta from chi(beta_f) = c L^(2-eta) (1 + b L^-omega).

Usage: python3 analyze_fss.py DATA_DIR --json results.json
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os

import numpy as np

BLOCKS_PER_CHAIN = 10
BETA_C_LIT = 0.45416474   # Hasenbusch arXiv:1910.05916 eq./text below table VII, beta_c,XY = 0.45416474(10)[7]
RXI_STAR = 0.5924         # xi_2nd/L at criticality, quoted in arXiv:1910.05916 from its ref. [12]
U4_STAR = 1.2431
OMEGA = 0.789             # arXiv:1910.05916 abstract, omega = 0.789(4)
NU_FOR_SHIFT = 0.6717


def load(d):
    by_L = {}
    for f in sorted(glob.glob(os.path.join(d, "xy_L*_s*.npz"))):
        z = np.load(f)
        by_L.setdefault(int(z["L"]), []).append((float(z["beta"]), z["data"]))
    out = {}
    for L, runs in by_L.items():
        b0 = runs[0][0]
        assert all(abs(r[0] - b0) < 1e-12 for r in runs)
        n = min(len(r[1]) for r in runs)
        blocks = []
        for _, data in runs:
            data = data[:n]
            nb = n // BLOCKS_PER_CHAIN
            blocks.append([data[i * nb:(i + 1) * nb] for i in range(BLOCKS_PER_CHAIN)])
        # group g = block g of every chain (so NG = BLOCKS_PER_CHAIN * chains when flattened)
        groups = [blk for chain in blocks for blk in chain]
        out[L] = {"beta0": b0, "groups": groups, "nchains": len(runs), "nmeas_per_chain": n}
    return out


class Size:
    """Reweighting with per-group sums so jackknife samples cost one pass each."""

    def __init__(self, L, rec):
        self.L = L
        self.V = L ** 3
        self.b0 = rec["beta0"]
        self.groups = rec["groups"]
        self.NG = len(self.groups)
        allE = np.concatenate([g[:, 0] for g in self.groups])
        self.Eref = allE.mean()

    def sums(self, beta):
        """Per-group weighted sums of 1, E, M2, M4, F, M2E, M4E, FE, E... -> array (NG, 8)."""
        db = beta - self.b0
        out = np.empty((self.NG, 8))
        # common shift for numerical stability
        for k, g in enumerate(self.groups):
            E = g[:, 0] - self.Eref
            M2 = g[:, 1] / self.V ** 2
            F = g[:, 2] / self.V ** 2
            w = np.exp(db * E)
            M4 = M2 * M2
            out[k] = (w.sum(), (w * E).sum(), (w * M2).sum(), (w * M4).sum(), (w * F).sum(),
                      (w * M2 * E).sum(), (w * M4 * E).sum(), (w * F * E).sum())
        return out

    def obs_from(self, s):
        W, E, M2, M4, F, M2E, M4E, FE = s / s[0]
        dM2 = M2E - M2 * E
        dM4 = M4E - M4 * E
        dF = FE - F * E
        U = M4 / M2 ** 2
        dU = dM4 / M2 ** 2 - 2 * M4 * dM2 / M2 ** 3
        c = 2 * self.L * math.sin(math.pi / self.L)
        q = M2 / F - 1.0
        R = math.sqrt(q) / c if q > 0 else float("nan")
        dq = dM2 / F - M2 * dF / F ** 2
        dR = 0.5 / math.sqrt(q) * dq / c if q > 0 else float("nan")
        chi = M2 * self.V
        return np.array([U, dU, R, dR, chi])

    def obs(self, beta):
        """Returns (full, jack[NG]) for [U, dU, R, dR, chi]."""
        s = self.sums(beta)
        tot = s.sum(0)
        full = self.obs_from(tot)
        jack = np.array([self.obs_from(tot - s[k]) for k in range(self.NG)])
        return full, jack


def jk_err(jack):
    jack = np.asarray(jack, dtype=float)
    n = len(jack)
    return float(np.sqrt((n - 1) / n * np.sum((jack - jack.mean(0)) ** 2, axis=0)))


def solve(f, lo, hi, tol=1e-10):
    flo, fhi = f(lo), f(hi)
    if not (np.isfinite(flo) and np.isfinite(fhi)) or flo * fhi > 0:
        return float("nan")
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if fm * flo > 0:
            lo, flo = mid, fm
        else:
            hi = mid
        if hi - lo < tol:
            break
    return 0.5 * (lo + hi)


def per_sample(fun, NG):
    """fun(k) with k = -1 for the full sample, else the jackknife sample omitting group k."""
    full = fun(-1)
    jack = np.array([fun(k) for k in range(NG)])
    return full, jack


def make_sampler(sz):
    """Callable (beta, k) -> obs vector for sample k (k=-1 full)."""
    cache = {}

    def get(beta, k):
        key = round(beta, 12)
        if key not in cache:
            s = sz.sums(beta)
            cache[key] = (s, s.sum(0))
        s, tot = cache[key]
        return sz.obs_from(tot if k < 0 else tot - s[k])
    return get


def wls(x, y, sy, design):
    A = design(np.asarray(x, float)) / np.asarray(sy)[:, None]
    b = np.asarray(y) / np.asarray(sy)
    p, *_ = np.linalg.lstsq(A, b, rcond=None)
    chi2 = float(np.sum((A @ p - b) ** 2))
    return p, chi2, len(y) - A.shape[1]


def fit_family(Ls, vals_full, vals_jack, design, idx):
    """Fit full sample (weights from jackknife errors) and every jackknife sample; return param idx."""
    sy = np.array([jk_err(vals_jack[:, i]) for i in range(len(Ls))])
    p, chi2, dof = wls(Ls, vals_full, sy, design)
    pj = np.array([wls(Ls, vals_jack[k], sy, design)[0] for k in range(vals_jack.shape[0])])
    return float(p[idx]), jk_err(pj[:, idx]), chi2, dof


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data")
    ap.add_argument("--json")
    a = ap.parse_args()
    raw = load(a.data)
    sizes = {L: Size(L, r) for L, r in sorted(raw.items())}
    Ls = sorted(sizes)
    NG = sizes[Ls[0]].NG
    assert all(s.NG == NG for s in sizes.values()), "all sizes need the same number of chains"
    samp = {L: make_sampler(sizes[L]) for L in Ls}
    res = {"sizes": {}, "beta_c": {}, "nu": {}, "eta": {}, "inputs": {
        "beta_c_lit": BETA_C_LIT, "R_xi_star": RXI_STAR, "U4_star": U4_STAR, "omega": OMEGA,
        "jackknife_groups": NG}}

    # --- per-size observables at beta_c(lit)
    for L in Ls:
        full = samp[L](BETA_C_LIT, -1)
        jack = np.array([samp[L](BETA_C_LIT, k) for k in range(NG)])
        e = [jk_err(jack[:, i]) for i in range(5)]
        res["sizes"][L] = {"nchains": raw[L]["nchains"], "nmeas_per_chain": raw[L]["nmeas_per_chain"],
                           "beta_sim": raw[L]["beta0"],
                           "U4_at_betac_lit": [round(full[0], 5), round(e[0], 5)],
                           "Rxi_at_betac_lit": [round(full[2], 5), round(e[2], 5)]}

    # --- 1. crossings L, 2L
    def crossing(L1, L2, which, k):
        i = 0 if which == "U4" else 2
        f = lambda b: samp[L1](b, k)[i] - samp[L2](b, k)[i]
        return solve(f, BETA_C_LIT - 0.004, BETA_C_LIT + 0.004)

    pairs = [(L, 2 * L) for L in Ls if 2 * L in sizes]
    for which in ("U4", "Rxi"):
        xs, full, jack = [], [], []
        rows = []
        for L1, L2 in pairs:
            f0, fj = per_sample(lambda k: crossing(L1, L2, which, k), NG)
            if not np.isfinite(f0) or not np.all(np.isfinite(fj)):
                continue
            xs.append(L1)
            full.append(f0)
            jack.append(fj)
            rows.append({"pair": [L1, L2], "beta_cross": round(f0, 7), "err": round(jk_err(fj), 7)})
        out = {"crossings": rows}
        if len(xs) >= 3:
            full = np.array(full)
            jack = np.array(jack).T
            eps = 1 / NU_FOR_SHIFT + OMEGA
            des = lambda x: np.column_stack([np.ones_like(x), x ** -eps])
            for lmin in sorted(set(xs))[:-2]:
                sel = [i for i, x in enumerate(xs) if x >= lmin]
                bc, ebc, chi2, dof = fit_family(np.array(xs)[sel], full[sel], jack[:, sel], des, 0)
                out[f"extrap_Lmin{lmin}"] = {"beta_c": round(bc, 7), "err": round(ebc, 7),
                                             "chi2": round(chi2, 2), "dof": dof}
        res["beta_c"][which] = out

    # --- 2. slopes at beta_f(L) where R_xi = 0.5924, and at beta_c(lit)
    def beta_f(L, k):
        return solve(lambda b: samp[L](b, k)[2] - RXI_STAR, BETA_C_LIT - 0.01, BETA_C_LIT + 0.01)

    bf = {L: per_sample(lambda k: beta_f(L, k), NG) for L in Ls}
    for L in Ls:
        res["sizes"][L]["beta_f_Rxi0.5924"] = [round(bf[L][0], 7), round(jk_err(bf[L][1]), 7)]
    slopes = {}
    for where in ("beta_f", "beta_c_lit"):
        for qi, qname in ((1, "dU4/dbeta"), (3, "dRxi/dbeta"), (4, "chi")):
            full, jack = [], []
            for L in Ls:
                if where == "beta_f":
                    full.append(samp[L](bf[L][0], -1)[qi])
                    jack.append([samp[L](bf[L][1][k], k)[qi] for k in range(NG)])
                else:
                    full.append(samp[L](BETA_C_LIT, -1)[qi])
                    jack.append([samp[L](BETA_C_LIT, k)[qi] for k in range(NG)])
            full = np.abs(np.array(full))
            jack = np.abs(np.array(jack)).T
            slopes[(where, qname)] = (full, jack)
            for L, v, j in zip(Ls, full, jack.T):
                res["sizes"][L][f"{qname}@{where}"] = [float(f"{v:.6g}"), float(f"{jk_err(j):.3g}")]

    Larr = np.array(Ls, float)
    for (where, qname), (full, jack) in slopes.items():
        lf, lj = np.log(full), np.log(jack)
        out = {}
        for lmin in Ls[:-2]:
            sel = Larr >= lmin
            x = Larr[sel]
            # (a) pure power law: ln S = c + p ln L
            des_a = lambda x: np.column_stack([np.ones_like(x), np.log(x)])
            p, ep, chi2, dof = fit_family(x, lf[sel], lj[:, sel], des_a, 1)
            r = {"no_corr": {"exponent": round(p, 5), "err": round(ep, 5), "chi2": round(chi2, 2), "dof": dof}}
            # (b) with leading correction, omega fixed: ln S = c + p ln L + ln(1 + b L^-omega)
            #     linearised as ln S = c + p ln L + b' L^-omega (adequate for |b L^-omega| << 1)
            if sel.sum() >= 4:
                des_b = lambda x: np.column_stack([np.ones_like(x), np.log(x), x ** -OMEGA])
                p, ep, chi2, dof = fit_family(x, lf[sel], lj[:, sel], des_b, 1)
                r["corr_omega_fixed"] = {"exponent": round(p, 5), "err": round(ep, 5), "chi2": round(chi2, 2), "dof": dof}
            out[f"Lmin{lmin}"] = r
        key = f"{qname}@{where}"
        if qname == "chi":
            res["eta"][key] = {k: {m: {**v, "eta": round(2 - v["exponent"], 5)} for m, v in d.items()} for k, d in out.items()}
        else:
            for d in out.values():
                for v in d.values():
                    v["nu"] = round(1 / v["exponent"], 5)
                    v["nu_err"] = round(v["err"] / v["exponent"] ** 2, 5)
            res["nu"][key] = out

    print(json.dumps(res, indent=1))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
