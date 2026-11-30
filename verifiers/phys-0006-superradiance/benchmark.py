#!/usr/bin/env python3
"""PHYS-0006: quasi-bound states of a massive scalar field on Kerr (superradiant instability).

Benchmark for verify.py. Computes complex frequencies M*omega = M*omega_R + i*M*omega_I of the
Klein-Gordon field of mass mu (G = c = hbar = 1, M = 1, alpha = M*mu) on Kerr with spin a, by
Leaver's continued-fraction method using the three-term recurrence of Dolan, Phys. Rev. D 76,
084001 (2007), arXiv:0705.2880, eqs. (33)-(48). The angular eigenvalue Lambda_lm(c^2),
c^2 = a^2 (omega^2 - mu^2), is the eigenvalue of the spheroidal operator diagonalised in an
associated-Legendre basis (no small-c series). The continued fraction is re-solved with its depth
doubled until the root moves by less than 1e-3 |Im omega|. Modes are labelled (l, m, n) by the
nearest level of the alpha^5 hydrogenic formula (Baumann, Chia, Porto, arXiv:1804.03208).

Running benchmark.py reproduces benchmark_results.json and checks (exit 0 only if all pass):
  V1  massless limit (mu = 0, quasinormal branch): Schwarzschild scalar QNMs l = 0, 1, 2 within
      2e-6 of Berti-Cardoso-Starinets (arXiv:0905.2975) / Leaver 1985.
  V2  bound-state spectrum for a in {0, 0.5, 0.99}, alpha in {0.05, 0.1, 0.2}, (l, n) in
      {(0,0), (1,0), (1,1), (2,0)}: mode label confirmed and Re(omega) within 2 alpha^5 (relative to mu)
      of the alpha^5 level formula for l >= 1, 15 alpha^5 for l = 0 (whose spin-dependent alpha^5 term the formula lacks).
  V3  l = m = 1, n = 0 at a = 0.99, alpha = 0.10 ... 0.50: Im(omega) > 0 exactly when
      Re(omega) < m Omega_H (superradiance, i.e. the horizon flux / energy-balance condition), and
      at the bisected zero of Im(omega) Re(omega) equals Omega_H to 1e-6.
  V4  small coupling: the ratio of Im(omega) to (1/48)(a - 2 alpha r_+) alpha^9 increases
      monotonically towards 1 as alpha -> 0 (0.83 at alpha = 0.02).
  V5  peak growth rate at a = 0.99: max M*omega_I = 1.504e-7 at alpha = 0.421, reproducing
      Dolan 2007 (~1.5e-7 near alpha ~ 0.42).
  V6  spin dependence at alpha = 0.3: growing exactly for the spins with Omega_H > Re(omega).

Run: python3 benchmark.py   (about 9 minutes on one CPU core; mpmath only)
"""
import json
import os
import sys
import time

import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import bound_state, converged_mode, hydrogenic_level  # noqa: E402


def as_pair(w):
    return [float(mp.re(w)), float(mp.im(w))]


def main():
    t0 = time.time()
    out = {"method": "Leaver continued fraction, Dolan 2007 three-term recurrence (arXiv:0705.2880 eqs. 33-48); "
                     "spheroidal eigenvalue by Legendre-basis diagonalisation; truncation depth doubled until the "
                     "root moves by < 1e-3 |Im omega|",
           "units": "G = c = hbar = 1, M = 1; frequencies are M*omega, mass coupling is alpha = M*mu",
           "mpmath_dps": mp.mp.dps, "mpmath": mp.__version__, "python": sys.version.split()[0]}
    checks = {}

    # V1 massless limit: Schwarzschild scalar QNMs (a = 1e-12 stands in for 0: b = sqrt(1 - a^2) -> 1)
    ref = {0: (0.110455, -0.104896), 1: (0.292936, -0.097660), 2: (0.483644, -0.096759)}
    v1 = []
    for l, (wr, wi) in ref.items():
        w, err, N = converged_mode(mp.mpc(wr, wi), mp.mpf("1e-12"), 0, l, 0, bound=False, N0=300)
        v1.append({"l": l, "computed": as_pair(w), "reference": [wr, wi], "abs_dev": float(abs(w - mp.mpc(wr, wi)))})
    out["V1_schwarzschild_scalar_qnm"] = {"reference": "Berti, Cardoso, Starinets 2009 (arXiv:0905.2975) tables / Leaver 1985",
                                          "modes": v1}
    checks["V1_qnm_within_2e-6"] = all(r["abs_dev"] < 2e-6 for r in v1)

    # V2 hydrogenic spectrum: Re(omega) vs the alpha^5 level formula; labels confirmed by nearest level
    v2 = []
    for a in (mp.mpf("1e-12"), mp.mpf("0.5"), mp.mpf("0.99")):
        for mu in (mp.mpf("0.05"), mp.mpf("0.1"), mp.mpf("0.2")):
            for (l, n) in ((0, 0), (1, 0), (1, 1), (2, 0)):
                w, err, N, ok = bound_state(a, mu, l, l, n)
                lev = hydrogenic_level(a, mu, l, l, n)
                v2.append({"a": float(a), "alpha": float(mu), "l": l, "m": l, "n": n, "omega": as_pair(w),
                           "level_alpha5": float(lev), "rel_dev_Re": float(abs(mp.re(w) - lev) / mu),
                           "dev_over_alpha5": float((mp.re(w) - lev) / mu ** 6),
                           "label_confirmed": ok, "depth": N, "cf_change": float(err)})
    out["V2_hydrogenic_spectrum"] = v2
    # The level formula carries the alpha^5 spin-orbit term only for l >= 1 (it has a 1/l factor); for
    # l = 0 the first omitted correction is itself O(alpha^5), spin dependent and smooth in alpha
    # (measured coefficient 5-11 for a = 0 ... 0.99; reported per mode as dev_over_alpha5), so the
    # allowed deviation is 2 alpha^5 for l >= 1 and 15 alpha^5 for l = 0.
    checks["V2_labels_and_alpha5_agreement"] = all(
        r["label_confirmed"] and r["rel_dev_Re"] < (15 if r["l"] == 0 else 2) * r["alpha"] ** 5 for r in v2)

    # V3 superradiance: scan l = m = 1, n = 0 at a = 0.99; Im(omega) > 0 iff Re(omega) < m Omega_H
    a = mp.mpf("0.99")
    rp = 1 + mp.sqrt(1 - a * a)
    OmegaH = a / (2 * rp)
    scan = []
    for k in range(10, 52, 2):
        mu = mp.mpf(k) / 100
        w, err, N, ok = bound_state(a, mu, 1, 1, 0)
        scan.append({"alpha": float(mu), "omega": as_pair(w), "superradiant": bool(mp.re(w) < OmegaH),
                     "growing": bool(mp.im(w) > 0), "label_confirmed": ok, "depth": N, "cf_change": float(err)})
    out["V3_scan_a0.99_l1m1n0"] = {"Omega_H": float(OmegaH), "modes": scan}
    checks["V3_growth_iff_superradiant"] = all(r["superradiant"] == r["growing"] and r["label_confirmed"] for r in scan)

    def wmode(mu):
        return bound_state(a, mu, 1, 1, 0)[0]

    # zero crossing of Im(omega): there Re(omega) must equal Omega_H (bisection in alpha)
    lo = max(mp.mpf(r["alpha"]) for r in scan if r["growing"])
    hi = min(mp.mpf(r["alpha"]) for r in scan if not r["growing"] and r["alpha"] > float(lo))
    for _ in range(40):
        mid = (lo + hi) / 2
        if mp.im(wmode(mid)) > 0:
            lo = mid
        else:
            hi = mid
    wc = wmode((lo + hi) / 2)
    out["V3_crossing"] = {"alpha_c": float((lo + hi) / 2), "Re_omega_at_crossing": float(mp.re(wc)),
                          "Omega_H": float(OmegaH), "Im_omega_at_crossing": float(mp.im(wc))}
    checks["V3_crossing_at_Omega_H"] = bool(abs(mp.re(wc) - OmegaH) < mp.mpf("1e-6"))

    # V5 peak growth rate (golden section in alpha)
    k = max(range(len(scan)), key=lambda i: scan[i]["omega"][1])
    lo, hi = mp.mpf(scan[k - 1]["alpha"]), mp.mpf(scan[k + 1]["alpha"])
    gr = (mp.sqrt(5) - 1) / 2
    x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
    f1, f2 = mp.im(wmode(x1)), mp.im(wmode(x2))
    for _ in range(22):
        if f1 > f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - gr * (hi - lo)
            f1 = mp.im(wmode(x1))
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + gr * (hi - lo)
            f2 = mp.im(wmode(x2))
    mus = (lo + hi) / 2
    wpk = wmode(mus)
    out["V5_peak_a0.99_l1m1n0"] = {"alpha_at_max": float(mus), "omega_at_max": as_pair(wpk),
                                   "e_folding_time_in_M": float(1 / mp.im(wpk)),
                                   "reference": "Dolan 2007 (arXiv:0705.2880): max M omega_I ~ 1.5e-7 near M mu ~ 0.42 for a = 0.99"}
    checks["V5_peak_matches_dolan2007"] = bool(abs(mp.im(wpk) - mp.mpf("1.5e-7")) < mp.mpf("0.1e-7") and abs(mus - mp.mpf("0.42")) < mp.mpf("0.02"))

    # V4 small-coupling law M omega_I ~ (1/48)(a - 2 alpha r_+) alpha^9 (l = m = 1, n = 0)
    v4 = []
    for mu in (mp.mpf("0.02"), mp.mpf("0.03"), mp.mpf("0.05"), mp.mpf("0.07"), mp.mpf("0.1")):
        w, err, N, ok = bound_state(a, mu, 1, 1, 0)
        det = (a - 2 * mu * rp) * mu ** 9 / 48
        v4.append({"alpha": float(mu), "M_omega_I": float(mp.im(w)), "small_alpha_law": float(det),
                   "ratio": float(mp.im(w) / det), "depth": N, "cf_change": float(err)})
    out["V4_small_coupling"] = {"law": "M omega_I = (1/48)(a - 2 alpha r_+) alpha^9 (Detweiler 1980 form; coefficient 1/48)",
                                "modes": v4}
    ratios = [r["ratio"] for r in v4]
    checks["V4_ratio_increases_to_1_as_alpha_to_0"] = bool(all(x > y for x, y in zip(ratios, ratios[1:])) and abs(ratios[0] - 1) < 0.2)

    # V6 spin dependence at alpha = 0.3: decaying for slow spin, growing once Omega_H exceeds omega
    v6 = []
    for a6 in ("1e-12", "0.3", "0.6", "0.9", "0.99"):
        a6 = mp.mpf(a6)
        rp6 = 1 + mp.sqrt(1 - a6 * a6)
        w, err, N, ok = bound_state(a6, mp.mpf("0.3"), 1, 1, 0)
        v6.append({"a": float(a6), "omega": as_pair(w), "Omega_H": float(a6 / (2 * rp6)),
                   "growing": bool(mp.im(w) > 0), "superradiant": bool(mp.re(w) < a6 / (2 * rp6)), "label_confirmed": ok})
    out["V6_spin_dependence_alpha0.3"] = v6
    checks["V6_growth_iff_superradiant"] = all(r["growing"] == r["superradiant"] and r["label_confirmed"] for r in v6)

    out["checks"] = checks
    out["all_checks_pass"] = all(checks.values())
    out["seconds"] = round(time.time() - t0, 1)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "benchmark_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(checks, indent=2))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
