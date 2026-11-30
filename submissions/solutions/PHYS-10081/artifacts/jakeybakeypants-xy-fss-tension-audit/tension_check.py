#!/usr/bin/env python3
"""Experiment-vs-theory tension checker for the 4He lambda-point exponent (PHYS-10081).

Converts every input to nu (alpha -> nu by hyperscaling in d=3: alpha = 2 - 3 nu;
Delta_s -> nu by nu = 1/(3 - Delta_s)) with first-order error propagation, then
reports for every experiment/theory pair
  z_comb = |x1 - x2| / sqrt(s1^2 + s2^2)       (the standard two-sample z)
  z_exp  = |x1 - x2| / s_exp                   (difference in units of the experimental sigma)
The literature "8 sigma" is z_exp for nu_EXP vs nu_MC; z_comb is about 6.

Pinned inputs (all checked against the sources on 2026-11-30):
  alpha_EXP = -0.0127(3)   Lipa et al., PRB 68, 174518 (2003), doi:10.1103/PhysRevB.68.174518,
                           arXiv:cond-mat/0310163 (abstract)
  nu_EXP    = 0.6709(1)    as quoted in Chester et al. arXiv:1912.03324, eq. (3)
  Delta_s,EXP = 1.50946(22) Chester et al. table 1 (EXP row)
  nu_MC     = 0.67169(7)   Hasenbusch arXiv:1910.05916 (abstract); Delta_s,MC = 1.51122(15) (table 1 of 1912.03324)
  nu_MC+HT  = 0.6717(1)    Campostrini et al. arXiv:cond-mat/0605083, quoted in 1912.03324 eq. (6)
  Delta_s,CB = 1.51136(22) Chester et al. arXiv:1912.03324 eq. (41) (rigorous interval)

Usage:
  python3 tension_check.py                       # pinned literature values, writes nothing
  python3 tension_check.py --json out.json       # also write the report
  python3 tension_check.py --add "this MC" nu 0.672 0.004   # add any value (kind: nu|alpha|delta_s)
  python3 tension_check.py --selftest            # assert the literature statements are reproduced
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys

LIT = [
    # name, side, kind, value, sigma, source
    ("Lipa 2003 alpha", "exp", "alpha", -0.0127, 0.0003, "doi:10.1103/PhysRevB.68.174518 / arXiv:cond-mat/0310163"),
    ("Lipa 2003 nu (as quoted)", "exp", "nu", 0.6709, 0.0001, "arXiv:1912.03324 eq. (3)"),
    ("Lipa 2003 Delta_s (as quoted)", "exp", "delta_s", 1.50946, 0.00022, "arXiv:1912.03324 table 1"),
    ("Hasenbusch 2019 MC", "theory", "nu", 0.67169, 0.00007, "arXiv:1910.05916 abstract"),
    ("Hasenbusch 2019 MC Delta_s", "theory", "delta_s", 1.51122, 0.00015, "arXiv:1912.03324 table 1"),
    ("Campostrini et al. MC+HT", "theory", "nu", 0.6717, 0.0001, "Campostrini et al. PRB 74, 144506 (2006), arXiv:cond-mat/0605083; quoted in arXiv:1912.03324 eq. (6)"),
    ("Chester et al. 2019 bootstrap", "theory", "delta_s", 1.51136, 0.00022, "arXiv:1912.03324 eq. (41)"),
]


def to_nu(kind: str, x: float, s: float) -> tuple[float, float]:
    if kind == "nu":
        return x, s
    if kind == "alpha":  # alpha = 2 - 3 nu (hyperscaling, d = 3)
        return (2.0 - x) / 3.0, s / 3.0
    if kind == "delta_s":  # nu = 1 / (d - Delta_s)
        return 1.0 / (3.0 - x), s / (3.0 - x) ** 2
    raise ValueError(kind)


def alpha_of_nu(nu: float, s: float) -> tuple[float, float]:
    return 2.0 - 3.0 * nu, 3.0 * s


def report(entries):
    rows = []
    for name, side, kind, x, s, src in entries:
        nu, snu = to_nu(kind, x, s)
        a, sa = alpha_of_nu(nu, snu)
        rows.append({"name": name, "side": side, "input": f"{kind} = {x} +- {s}", "source": src,
                     "nu": round(nu, 7), "sigma_nu": round(snu, 7), "alpha": round(a, 6), "sigma_alpha": round(sa, 6)})
    pairs = []
    for r1, r2 in itertools.combinations(rows, 2):
        if r1["side"] == r2["side"]:
            if r1["side"] == "exp":
                continue  # different parametrisations of the same measurement
        d = r2["nu"] - r1["nu"]
        sc = math.hypot(r1["sigma_nu"], r2["sigma_nu"])
        exp_sig = r1["sigma_nu"] if r1["side"] == "exp" else (r2["sigma_nu"] if r2["side"] == "exp" else None)
        pairs.append({"a": r1["name"], "b": r2["name"], "delta_nu": round(d, 7),
                      "z_combined": round(abs(d) / sc, 2),
                      "z_in_units_of_sigma_exp": round(abs(d) / exp_sig, 2) if exp_sig else None})
    return {"values": rows, "pairs": pairs,
            "precision_needed_note": ("To discriminate nu_EXP from nu_theory at 3 sigma (combined) a new "
                                      "determination needs sigma_nu <= |nu_MC - nu_EXP| / 3 / sqrt(2) ~ 1.9e-4 "
                                      "if its error is comparable to the other side; at 5 sigma about 1.1e-4.")}


def selftest(rep) -> list[str]:
    errs = []
    P = {(p["a"], p["b"]): p for p in rep["pairs"]}
    V = {r["name"]: r for r in rep["values"]}

    def chk(cond, msg):
        if not cond:
            errs.append(msg)
    # alpha -> nu reproduces the quoted nu_EXP
    chk(abs(V["Lipa 2003 alpha"]["nu"] - 0.6709) < 1e-6, "alpha_EXP does not map to nu = 0.6709")
    chk(abs(V["Lipa 2003 alpha"]["sigma_nu"] - 0.0001) < 1e-9, "sigma(alpha)/3 != 1e-4")
    # Delta_s,EXP and Delta_s,MC rows of table 1 are consistent with the quoted nu values
    chk(abs(V["Lipa 2003 Delta_s (as quoted)"]["nu"] - 0.6709) < 5e-5, "Delta_s,EXP inconsistent with nu_EXP")
    chk(abs(V["Hasenbusch 2019 MC Delta_s"]["nu"] - 0.67169) < 5e-5, "Delta_s,MC inconsistent with nu_MC")
    # bootstrap nu = 0.67175(10)
    chk(abs(V["Chester et al. 2019 bootstrap"]["nu"] - 0.67175) < 1e-5, "nu_CB != 0.67175")
    chk(abs(V["Chester et al. 2019 bootstrap"]["sigma_nu"] - 0.00010) < 1e-6, "sigma nu_CB != 1e-4")
    # the "8 sigma": nu_EXP vs nu_MC in units of sigma_exp
    p = P[("Lipa 2003 nu (as quoted)", "Hasenbusch 2019 MC")]
    chk(7.5 <= p["z_in_units_of_sigma_exp"] <= 8.5, f"8 sigma not reproduced: {p}")
    chk(6.0 <= p["z_combined"] <= 7.0, f"combined z out of range: {p}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--add", nargs=4, action="append", metavar=("NAME", "KIND", "VALUE", "SIGMA"), default=[],
                    help="extra theory/MC value to compare (kind nu|alpha|delta_s)")
    ap.add_argument("--json")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    entries = list(LIT) + [(n, "theory", k, float(v), float(s), "user supplied") for n, k, v, s in a.add]
    rep = report(entries)
    for r in rep["values"]:
        print(f"{r['name']:32s} nu = {r['nu']:.6f} +- {r['sigma_nu']:.6f}   alpha = {r['alpha']:+.5f} +- {r['sigma_alpha']:.5f}")
    print()
    for p in rep["pairs"]:
        ze = "" if p["z_in_units_of_sigma_exp"] is None else f"  |d|/sigma_exp = {p['z_in_units_of_sigma_exp']:5.2f}"
        print(f"{p['a']:32s} vs {p['b']:32s} d_nu = {p['delta_nu']:+.6f}  z = {p['z_combined']:5.2f}{ze}")
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(rep, fh, indent=1)
    if a.selftest:
        errs = selftest(rep)
        print("\nSELFTEST", "PASS" if not errs else "FAIL")
        for e in errs:
            print("  x", e)
        return 1 if errs else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
