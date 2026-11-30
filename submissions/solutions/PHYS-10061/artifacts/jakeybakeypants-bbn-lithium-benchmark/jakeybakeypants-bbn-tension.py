#!/usr/bin/env python3
"""PHYS-10061 tension checker: BBN prediction vs. primordial-abundance observations.

Every abundance is compared in log space (log-normal errors), because the observed
7Li/H is quoted in dex and all abundances are positive with multiplicative errors:

    z = (ln x_th - ln x_obs) / sqrt(s_th^2 + s_obs^2)

with s = sqrt(ln(1 + (sigma/x)^2)) for a linear 1-sigma error and s = sigma_dex * ln(10)
for an error quoted in dex. 3He/H is used as an upper bound only (one-sided z, positive
only when the prediction exceeds the bound).

Observational inputs (each checked against the source paper/abstract on 2026-11-30):
  Yp     0.2449 +- 0.0040            Aver, Olive & Skillman 2015, arXiv:1503.08146 (abstract)
  D/H    (2.527 +- 0.030) e-5        Cooke, Pettini & Steidel 2018, arXiv:1710.11129 (abstract)
  3He/H  < (1.1 +- 0.2) e-5          Bania, Rood & Balser 2002, as tabulated in Pitrou et al.
                                     2018 (arXiv:1801.08023) Table VIII; not re-read at source
  7Li/H  A(Li) = 2.199 +- 0.086 dex  Sbordone et al. 2010, arXiv:1003.4510 (abstract);
                                     i.e. 7Li/H = 1.58 (+0.35, -0.28) e-10, which Pitrou et al.
                                     2018 Eq. (5) round to (1.58 +- 0.3) e-10

Usage
  python3 jakeybakeypants-bbn-tension.py --yp 0.24709 --dh 2.459e-5 --he3 1.074e-5 --li7 5.623e-10
  python3 jakeybakeypants-bbn-tension.py --json prediction.json      # keys yp, dh, he3, li7 (+ optional sig_*)
Optional theory errors (relative, 1 sigma): --sig-yp --sig-dh --sig-he3 --sig-li7;
defaults are the PRIMAT Monte-Carlo errors (Pitrou et al. 2018 Table VII).
Exit code 0 when the benchmark passes (all four within --zmax), 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import math
import sys

LN10 = math.log(10.0)

OBS = {
    "yp": {"value": 0.2449, "sigma": 0.0040, "kind": "linear", "bound": "two-sided",
           "ref": "Aver, Olive & Skillman 2015, arXiv:1503.08146"},
    "dh": {"value": 2.527e-5, "sigma": 0.030e-5, "kind": "linear", "bound": "two-sided",
           "ref": "Cooke, Pettini & Steidel 2018, arXiv:1710.11129"},
    "he3": {"value": 1.1e-5, "sigma": 0.2e-5, "kind": "linear", "bound": "upper",
            "ref": "Bania, Rood & Balser 2002 (via Pitrou et al. 2018 Table VIII)"},
    "li7": {"value": 10 ** (2.199 - 12.0), "sigma_dex": 0.086, "kind": "dex", "bound": "two-sided",
            "ref": "Sbordone et al. 2010, arXiv:1003.4510, A(Li)=2.199+-0.086"},
}

# PRIMAT Monte-Carlo relative 1-sigma theory errors (Pitrou et al. 2018, Table VII, sigma/mean)
PRIMAT_REL_SIGMA = {"yp": 0.00068, "dh": 0.0149, "he3": 0.0243, "li7": 0.0439}


def s_lin(rel: float) -> float:
    """Log-space sigma of a log-normal with the given linear relative 1-sigma error."""
    return math.sqrt(math.log1p(rel * rel))


def obs_s(key: str) -> float:
    o = OBS[key]
    if o["kind"] == "dex":
        return o["sigma_dex"] * LN10
    return s_lin(o["sigma"] / o["value"])


def z_score(key: str, pred: float, rel_sigma_th: float) -> float:
    o = OBS[key]
    s = math.hypot(s_lin(rel_sigma_th), obs_s(key))
    z = (math.log(pred) - math.log(o["value"])) / s
    if o["bound"] == "upper":
        z = max(z, 0.0)
    return z


def check(pred: dict, rel_sigma: dict | None = None, zmax: float = 2.0) -> dict:
    rel_sigma = {**PRIMAT_REL_SIGMA, **(rel_sigma or {})}
    out = {"zmax": zmax, "per_abundance": {}, "pass": True}
    for key in ("yp", "dh", "he3", "li7"):
        z = z_score(key, float(pred[key]), float(rel_sigma[key]))
        ok = abs(z) <= zmax
        out["per_abundance"][key] = {
            "predicted": float(pred[key]), "observed": OBS[key]["value"],
            "theory_rel_sigma": float(rel_sigma[key]), "obs_log_sigma": obs_s(key),
            "z": z, "within": ok, "bound": OBS[key]["bound"], "obs_ref": OBS[key]["ref"],
        }
        out["pass"] = out["pass"] and ok
    # Same lithium comparison with the symmetric linear error of Pitrou et al. Eq. (5), for reference
    li = float(pred["li7"])
    sig_th = rel_sigma["li7"] * li
    out["li7_linear_gaussian_z"] = (li - 1.58e-10) / math.hypot(sig_th, 0.3e-10)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", help="JSON file with yp, dh, he3, li7 (and optional sig_yp ... relative errors)")
    for k in ("yp", "dh", "he3", "li7"):
        ap.add_argument(f"--{k}", type=float)
        ap.add_argument(f"--sig-{k}", type=float, dest=f"sig_{k}")
    ap.add_argument("--zmax", type=float, default=2.0)
    a = ap.parse_args(argv)
    pred, sig = {}, {}
    if a.json:
        with open(a.json, encoding="utf-8") as fh:
            d = json.load(fh)
        pred = {k: d[k] for k in ("yp", "dh", "he3", "li7")}
        sig = {k: d[f"sig_{k}"] for k in ("yp", "dh", "he3", "li7") if f"sig_{k}" in d}
    for k in ("yp", "dh", "he3", "li7"):
        if getattr(a, k) is not None:
            pred[k] = getattr(a, k)
        if getattr(a, f"sig_{k}") is not None:
            sig[k] = getattr(a, f"sig_{k}")
    missing = [k for k in ("yp", "dh", "he3", "li7") if k not in pred]
    if missing:
        ap.error("missing predictions: " + ", ".join(missing))
    res = check(pred, sig, a.zmax)
    print(json.dumps(res, indent=2))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
