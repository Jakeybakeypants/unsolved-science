#!/usr/bin/env python3
"""
Verifier for benchmark PHYS-21515-B1 (Kerr ringdown no-hair test).

The payload may contain any of three sections; every claim in it is recomputed independently and
the tolerances below are fixed here (a payload cannot loosen them).

  "modes":        [{"chi", "l", "m", "n", "omega_re", "omega_im"}, ...]
                  Kerr s = -2 QNM M*omega claimed for (l, m, n) in {220, 221, 330}, 0 <= chi <= 0.99.
                  Recomputed by Leaver's continued fractions (kerr_qnm.py) from chi = 0 by spin
                  continuation, so the claim cannot steer the solver to another root.
                  Pass: |dRe| <= 1e-6 and |dIm| <= 1e-6 (absolute, in M*omega).
  "ringdown_map": [{"M_solar", "chi", "mode", "f_hz", "tau_s"}, ...]
                  Forward map (detector-frame mass). Pass: relative error <= 1e-6 on f and on tau.
                  Recomputed with the direct solver, not the spline.
  "consistency":  [{"observables": {name: [value, sigma]}, "claimed": {"M", "chi", "chi2", "dof",
                  "kerr_rejected"}, "alpha"}, ...]
                  Pass: |dM|/M <= 1e-5, |dchi| <= 1e-5, |dchi2| <= 1e-4 * max(1, chi2), dof equal,
                  and the reject/accept verdict at alpha equal.

At most 30 modes, 30 map entries and 5 consistency cases. Exit 0 only if every claim passes.
Usage: python3 verify.py example_payload.json
"""
from __future__ import annotations

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import kerr_qnm as kq  # noqa: E402

TOL_OMEGA = 1e-6
TOL_F_TAU_REL = 1e-6
TOL_FIT_M_REL = 1e-5
TOL_FIT_CHI = 1e-5
TOL_CHI2 = 1e-4
CHI_MAX = 0.99
ALLOWED = {(2, 2, 0), (2, 2, 1), (3, 3, 0)}
LIMITS = {"modes": 30, "ringdown_map": 30, "consistency": 5}

_cache: dict = {}


def omega(l, m, n, chi):
    key = (l, m, n, round(chi, 12))
    if key not in _cache:
        res = kq.spin_sequence(l, m, n, [chi])
        w, A, info = res[float(chi)]
        if not info["converged"]:
            raise RuntimeError("continued fraction did not converge")
        _cache[key] = w
    return _cache[key]


def check_mode(c):
    l, m, n, chi = int(c["l"]), int(c["m"]), int(c["n"]), float(c["chi"])
    if (l, m, n) not in ALLOWED or not 0 <= chi <= CHI_MAX:
        return {"ok": False, "error": "outside domain"}
    w = omega(l, m, n, chi)
    dre, dim = abs(float(c["omega_re"]) - w.real), abs(float(c["omega_im"]) - w.imag)
    return {"ok": dre <= TOL_OMEGA and dim <= TOL_OMEGA, "computed": [w.real, w.imag],
            "abs_err": [dre, dim]}


def check_map(c):
    key = str(c["mode"])
    lmn = tuple(int(x) for x in key)
    chi, M = float(c["chi"]), float(c["M_solar"])
    if lmn not in ALLOWED or not 0 <= chi <= CHI_MAX or not M > 0:
        return {"ok": False, "error": "outside domain"}
    f, tau = kq.f_tau(omega(*lmn, chi), M)
    ef = abs(float(c["f_hz"]) - f) / f
    et = abs(float(c["tau_s"]) - tau) / tau
    return {"ok": ef <= TOL_F_TAU_REL and et <= TOL_F_TAU_REL, "computed": [f, tau], "rel_err": [ef, et]}


def check_consistency(c, R):
    obs = {k: float(v[0]) for k, v in c["observables"].items()}
    sig = {k: float(v[1]) for k, v in c["observables"].items()}
    if any(s <= 0 for s in sig.values()):
        return {"ok": False, "error": "sigmas must be positive"}
    alpha = float(c.get("alpha", 0.05))
    out = R.consistency(obs, sig, n_mc=200, alpha=alpha)
    fit, cl = out["kerr_fit"], c["claimed"]
    ok = (abs(float(cl["M"]) - fit["M"]) <= TOL_FIT_M_REL * fit["M"]
          and abs(float(cl["chi"]) - fit["chi"]) <= TOL_FIT_CHI
          and abs(float(cl["chi2"]) - fit["chi2"]) <= TOL_CHI2 * max(1.0, fit["chi2"])
          and int(cl["dof"]) == fit["dof"]
          and bool(cl["kerr_rejected"]) == out["kerr_rejected"])
    return {"ok": bool(ok), "computed": {**fit, "kerr_rejected": out["kerr_rejected"]}}


def verify(payload):
    if not isinstance(payload, dict) or not any(k in payload for k in LIMITS):
        return {"verified": False, "error": "payload needs modes, ringdown_map and/or consistency"}
    report = {"tolerances": {"omega_abs": TOL_OMEGA, "f_tau_rel": TOL_F_TAU_REL, "fit_M_rel": TOL_FIT_M_REL,
                             "fit_chi_abs": TOL_FIT_CHI, "chi2_rel": TOL_CHI2}}
    ok = True
    R = None
    for sec, fn in (("modes", check_mode), ("ringdown_map", check_map), ("consistency", None)):
        items = payload.get(sec)
        if items is None:
            continue
        if not isinstance(items, list) or len(items) > LIMITS[sec]:
            return {"verified": False, "error": "%s must be a list of at most %d" % (sec, LIMITS[sec])}
        res = []
        for i, c in enumerate(items):
            try:
                if sec == "consistency":
                    if R is None:
                        import nohair
                        R = nohair.KerrRingdown()
                    r = check_consistency(c, R)
                else:
                    r = fn(c)
            except Exception as exc:  # a failure to recompute is a failure, never a pass
                r = {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
            r["index"] = i
            ok = ok and r["ok"]
            res.append(r)
        report[sec] = res
    report["verified"] = bool(ok)
    report["record_status"] = "benchmark_match" if ok else "mismatch"
    report["scope"] = ("Kerr QNM spectrum, ringdown map and no-hair consistency statistic only; "
                       "says nothing about whether any real signal contains these modes")
    return report


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        payload = json.load(fh)
    rep = verify(payload)
    print(json.dumps(rep, indent=1))
    return 0 if rep["verified"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
