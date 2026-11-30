#!/usr/bin/env python3
"""
Ringdown no-hair consistency test built on kerr_qnm.py.

Forward map:  remnant (M_f in solar masses, detector frame; chi_f) -> (f, tau) of the Kerr modes
(l, m, n) = (2,2,0), (2,2,1), (3,3,0), with f = Re(M w) / (2 pi M T_sun) and tau = M T_sun / |Im(M w)|,
T_sun = GM_sun / c^3 (IAU 2015 nominal GM_sun).

Inverse maps (each uses exactly two measured numbers, so each gives one (M, chi)):
  "220:f,tau"     from (f_220, tau_220):  pi f tau = Q_220(chi), then M from f_220
  "220f+221f"     from (f_220, f_221):    f_221 / f_220 = Re w_221 / Re w_220 (chi), then M
  "220f+330f"     from (f_220, f_330):    likewise with 330
  "330:f,tau", "221:f,tau" when the damping time of that mode is also given.
Each ratio is inverted only on the interval [chi_lo, CHI_MAX] where it is strictly monotonic
(chi_lo = 0 for the Q factors and f_221/f_220; about 0.01 for f_330/f_220, which turns over there),
and the interval is reported.

Consistency statistic (the benchmark's pass/fail number): with independent Gaussian errors on the
N >= 3 measured observables, fit the two Kerr parameters by weighted least squares,
  chi2_min = min_{M, chi} sum_k ((obs_k - model_k(M, chi)) / sigma_k)^2,   dof = N - 2,
and report its p-value. Kerr (no hair: every mode fixed by M and chi) is rejected at level alpha
when p < alpha. The pair inferences are reported alongside, with Monte Carlo (fixed seed) 90%
intervals (conditional on the draw landing inside the map's domain; the fraction that does not is
reported), linearised 1-sigma errors, and a linearised Mahalanobis distance D2 (2 dof) between the
"220:f,tau" pair and each two-mode pair. D2 is a diagnostic: with three observables it carries the
same information as chi2_min, which is the statistic the benchmark uses.

Interpolation: Q(chi), the frequency ratios and Re/Im w are cubic splines on a grid of directly
solved Leaver frequencies (chi step 0.0025 on [0, 0.995]); reproduce.py reports the largest spline
error against direct solves at the grid mid-points. Needs numpy and scipy.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares
from scipy.stats import chi2 as chi2_dist

import kerr_qnm as kq

MODES = [(2, 2, 0), (2, 2, 1), (3, 3, 0)]
CHI_MAX = 0.99          # domain of the inverse maps and of the fit
GRID_STEP = 0.0025
GRID_TOP = 0.995
T_SUN = kq.T_SUN


def mode_key(lmn):
    return "%d%d%d" % lmn


class KerrRingdown:
    def __init__(self, step=GRID_STEP, top=GRID_TOP):
        self.chi = np.round(np.arange(0.0, top + 1e-12, step), 10)
        self.omega = {}
        for lmn in MODES:
            res = kq.spin_sequence(*lmn, list(self.chi), step=step, tol=1e-11)
            self.omega[mode_key(lmn)] = np.array([res[float(c)][0] for c in self.chi])
        self.re = {k: CubicSpline(self.chi, v.real) for k, v in self.omega.items()}
        self.im = {k: CubicSpline(self.chi, v.imag) for k, v in self.omega.items()}
        self._lo = {}

    # ---------------- forward
    def Mw(self, key, chi):
        return complex(self.re[key](chi), self.im[key](chi))

    def f_tau(self, key, M, chi):
        w = self.Mw(key, chi)
        tM = M * T_SUN
        return w.real / (2 * math.pi * tM), tM / abs(w.imag)

    def Q(self, key, chi):
        w = self.Mw(key, chi)
        return w.real / (2 * abs(w.imag))

    # ---------------- monotonicity guard
    def monotone_domain(self, g, n=4000):
        """Largest interval [chi_lo, CHI_MAX] on which g is strictly monotonic (sampled on n points).
        f_330/f_220 is the case that needs it: it rises very slightly for chi < ~0.01 and then falls,
        so below its turning point a measured ratio corresponds to two spins."""
        x = np.linspace(0.0, CHI_MAX, n)
        d = np.diff([g(c) for c in x])
        trend = np.sign(d[-1])
        bad = np.nonzero(np.sign(d) != trend)[0]
        return float(x[bad[-1] + 1]) if bad.size else 0.0

    def _domain(self, k, g):
        if k not in self._lo:
            self._lo[k] = self.monotone_domain(g)
        return self._lo[k]

    def _invert(self, g, target, lo=0.0):
        a, b = g(lo) - target, g(CHI_MAX) - target
        if a * b > 0:
            return None
        return brentq(lambda c: g(c) - target, lo, CHI_MAX, xtol=1e-14, rtol=1e-14)

    def from_f_tau(self, key, f, tau):
        g = lambda c: self.Q(key, c)
        lo = self._domain((key, key), g)
        chi = self._invert(g, math.pi * f * tau, lo)
        if chi is None:
            return None
        return self.re[key](chi) / (2 * math.pi * f * T_SUN), chi

    def from_two_f(self, key_a, f_a, key_b, f_b):
        g = lambda c: float(self.re[key_b](c) / self.re[key_a](c))
        lo = self._domain((key_a, key_b), g)
        chi = self._invert(g, f_b / f_a, lo)
        if chi is None:
            return None
        return self.re[key_a](chi) / (2 * math.pi * f_a * T_SUN), chi

    def pair_functions(self):
        """name -> (observable names used, ratio function used for chi, inverse callable)."""
        out = {}
        for k in ("220", "221", "330"):
            out[k + ":f,tau"] = (("f_" + k, "tau_" + k), (lambda c, k=k: self.Q(k, c)),
                                 (lambda o, k=k: self.from_f_tau(k, o["f_" + k], o["tau_" + k])))
        for k in ("221", "330"):
            out["220f+%sf" % k] = (("f_220", "f_" + k),
                                   (lambda c, k=k: float(self.re[k](c) / self.re["220"](c))),
                                   (lambda o, k=k: self.from_two_f("220", o["f_220"], k, o["f_" + k])))
        return out

    # ---------------- model vector and fit
    def model(self, names, M, chi):
        vals = []
        for nm in names:
            kind, key = nm.split("_")
            f, tau = self.f_tau(key, M, chi)
            vals.append(f if kind == "f" else tau)
        return np.array(vals)

    def fit(self, obs, sig):
        names = list(obs)
        y = np.array([obs[n] for n in names])
        s = np.array([sig[n] for n in names])
        best = None
        for c0 in (0.1, 0.3, 0.5, 0.7, 0.85, 0.95):
            # mass guess from f_220 at this spin
            M0 = self.re["220"](c0) / (2 * math.pi * obs["f_220"] * T_SUN) if "f_220" in obs else 60.0
            r = least_squares(lambda p: (self.model(names, p[0], p[1]) - y) / s, [M0, c0],
                              bounds=([1e-3, 0.0], [1e6, CHI_MAX]), xtol=1e-14, ftol=1e-14, gtol=1e-14)
            c2 = float(np.sum(r.fun ** 2))
            if best is None or c2 < best[0]:
                best = (c2, r.x)
        c2, (M, chi) = best
        dof = len(names) - 2
        return {"M": float(M), "chi": float(chi), "chi2": c2, "dof": dof,
                "p_value": float(chi2_dist.sf(c2, dof)) if dof > 0 else None}

    # ---------------- the checker
    def consistency(self, obs, sig, n_mc=4000, seed=20261130, alpha=0.05):
        """obs, sig: dicts over names f_220, tau_220, f_221, tau_221, f_330, tau_330 (Hz, s).
        Needs f_220 and tau_220 and at least one more observable."""
        if not ("f_220" in obs and "tau_220" in obs) or len(obs) < 3:
            raise ValueError("need f_220, tau_220 and at least one of f_221, f_330, tau_221, tau_330")
        if set(obs) != set(sig):
            raise ValueError("every observable needs a sigma")
        rng = np.random.default_rng(seed)
        names = list(obs)
        sig = {n: float(sig[n]) for n in names}
        obs = {n: float(obs[n]) for n in names}
        draws = {n: obs[n] + sig[n] * rng.standard_normal(n_mc) for n in names}
        pairs = {}
        for pname, (needs, g, inv) in self.pair_functions().items():
            if not all(n in obs for n in needs):
                continue
            ka, kb = (needs[0][-3:], needs[1][-3:])
            chi_lo = self._domain((ka, kb), g)
            central = inv(obs)
            samp = []
            for i in range(n_mc):
                r = inv({n: draws[n][i] for n in needs})
                samp.append((np.nan, np.nan) if r is None else r)
            samp = np.array(samp, dtype=float)
            ok = ~np.isnan(samp[:, 0])
            q = lambda a: [float(x) for x in np.percentile(a[ok], [5, 50, 95])] if ok.any() else None
            pairs[pname] = {
                "uses": list(needs),
                "chi_domain": [chi_lo, CHI_MAX],
                "M": None if central is None else float(central[0]),
                "chi": None if central is None else float(central[1]),
                "M_5_50_95": q(samp[:, 0]), "chi_5_50_95": q(samp[:, 1]),
                "mc_fraction_outside_domain": float(1 - ok.mean()),
            }
        # Linear error propagation (central finite differences, step 1e-4 sigma) for each pair and
        # for the difference of each two-mode pair from the "220:f,tau" pair; the difference shares
        # f_220 with the reference, and the Jacobian carries that correlation exactly.
        def jac(inv, needs):
            J = np.zeros((2, len(names)))
            for j, n in enumerate(names):
                if n not in needs:
                    continue
                h = 1e-4 * sig[n]
                up, dn = dict(obs), dict(obs)
                up[n] += h
                dn[n] -= h
                ru, rd = inv(up), inv(dn)
                if ru is None or rd is None:
                    return None
                J[:, j] = (np.array(ru, dtype=float) - np.array(rd, dtype=float)) / (2 * h)
            return J

        Sig = np.diag([sig[n] ** 2 for n in names])
        fns = self.pair_functions()
        Js = {}
        for pname, info in pairs.items():
            if info["M"] is None:
                continue
            J = jac(fns[pname][2], fns[pname][0])
            if J is None:
                continue
            Js[pname] = J
            C = J @ Sig @ J.T
            info["linear_sigma_M_chi"] = [float(math.sqrt(C[0, 0])), float(math.sqrt(C[1, 1]))]
        ref = "220:f,tau"
        for pname in pairs:
            if pname == ref or pname not in Js or ref not in Js:
                continue
            Jd = Js[pname] - Js[ref]
            C = Jd @ Sig @ Jd.T
            delta = np.array([pairs[pname]["M"] - pairs[ref]["M"], pairs[pname]["chi"] - pairs[ref]["chi"]])
            D2 = float(delta @ np.linalg.solve(C, delta))
            pairs[pname]["vs_220_f_tau"] = {"delta_M": float(delta[0]), "delta_chi": float(delta[1]),
                                            "mahalanobis_D2_linear": D2,
                                            "p_value_chi2_2dof": float(chi2_dist.sf(D2, 2))}
        fit = self.fit(obs, sig)
        return {
            "observables": {n: [obs[n], sig[n]] for n in names},
            "kerr_fit": fit,
            "pairs": pairs,
            "alpha": alpha,
            "kerr_rejected": bool(fit["p_value"] is not None and fit["p_value"] < alpha),
            "mc": {"n": n_mc, "seed": seed},
        }
