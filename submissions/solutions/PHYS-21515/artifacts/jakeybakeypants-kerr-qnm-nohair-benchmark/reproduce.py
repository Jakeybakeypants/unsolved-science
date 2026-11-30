#!/usr/bin/env python3
"""
Reproducer for the PHYS-21515 spec audit (benchmark PHYS-21515-B1).

  python3 reproduce.py            # uses reference_table.json (committed), writes results.json
  python3 reproduce.py --fetch    # also re-downloads Berti's tables, checks their SHA-256 and
                                  # that reference_table.json matches the downloaded files
  python3 reproduce.py --berti-dir DIR   # same check against already downloaded copies

Steps (all seeds fixed):
 1. Leaver solver (kerr_qnm.py) vs Berti's published Kerr s=-2 tables and vs the qnm package
    (Stein 2019) at chi = 0, 0.7, 0.9, 0.99 for (l,m,n) = 220, 221, 330. Requirement 1e-6.
 2. Spline accuracy of the no-hair map (nohair.py) against direct solves.
 3. GW150914 sanity check against numbers stated in LIGO/Virgo, arXiv:1602.03841.
 4. Calibration of the chi2 consistency statistic on synthetic Kerr data, and its power against
    an injected fractional shift of a subdominant-mode frequency.
 5. verify.py on example_payload.json (must pass) and on tampered copies (must fail).
Needs numpy, scipy; the qnm comparison needs `pip install qnm==0.4.4` (skipped, and said so, if absent).
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import os
import sys
import tarfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

import kerr_qnm as kq  # noqa: E402
import nohair  # noqa: E402
import verify  # noqa: E402

CHIS = [0.0, 0.7, 0.9, 0.99]
MODES = {"220": (2, 2, 0), "221": (2, 2, 1), "330": (3, 3, 0)}
REQ = 1e-6
SEED = 20261130

# Linked from https://centra.tecnico.ulisboa.pt/network/grit/files/ringdown/ as
# http://blackholes.ist.utl.pt/Webpagecodes/<file>, which redirects to this host.
BERTI_BASE = "https://blackholes.tecnico.ulisboa.pt/Webpagecodes/"
BERTI_FILES = {
    "l2.tar.gz": "0569faae28e14366480cf594ea398f3d33ac9d3f82dbbddd43a68d920d807086",
    "l3.tar.gz": "e5ba542e327a27783269dd3f69d4c00f01256d0fd1e61c6c39f33dc78dc3ad27",
    "s2l2.dat": "6fb5fde221349f0b036f913df8918c2a88f8ea30755ca342f7b97040f3fe654e",
}
# Berti's file naming: n1 = fundamental (our n = 0), n2 = first overtone.
BERTI_MEMBER = {"220": ("l2.tar.gz", "n1l2m2.dat"), "221": ("l2.tar.gz", "n2l2m2.dat"),
                "330": ("l3.tar.gz", "n1l3m3.dat")}


def fetch_berti(local_dir=None):
    """Download Berti's tables (or read them from local_dir), check SHA-256, and return the rows
    in reference_table.json format."""
    blobs = {}
    for name, sha in BERTI_FILES.items():
        if local_dir:
            with open(os.path.join(local_dir, name), "rb") as fh:
                data = fh.read()
        else:
            with urllib.request.urlopen(BERTI_BASE + name, timeout=300) as r:
                data = r.read()
        got = hashlib.sha256(data).hexdigest()
        if got != sha:
            raise SystemExit("SHA-256 mismatch for %s: %s" % (name, got))
        blobs[name] = data
    rows = {}
    for key, (tarname, member) in BERTI_MEMBER.items():
        with tarfile.open(fileobj=io.BytesIO(blobs[tarname]), mode="r:gz") as tf:
            text = tf.extractfile(member).read().decode()
        rows[key] = {}
        for line in text.splitlines():
            p = line.split()
            if not p:
                continue
            a = float(p[0])
            for c in CHIS:
                if abs(a - c) < 1e-12:
                    rows[key]["%.2f" % c] = line.strip()
    s2 = blobs["s2l2.dat"].decode().splitlines()[:2]
    return rows, s2


def parse_row(line):
    p = [float(x) for x in line.split()]
    return {"chi": p[0], "omega": complex(p[1], p[2]), "A": complex(p[3], p[4])}


def main(argv):
    t0 = time.time()
    out = {"seed": SEED, "requirement_omega_abs": REQ}
    ref = json.load(open(os.path.join(HERE, "reference_table.json")))
    if "--fetch" in argv or "--berti-dir" in argv:
        local = argv[argv.index("--berti-dir") + 1] if "--berti-dir" in argv else None
        rows, s2 = fetch_berti(local)
        same = rows == ref["berti_kerr_rows"] and s2 == ref["berti_schwarzschild_rows"]
        out["fetch_check"] = {"sha256_ok": True, "rows_match_reference_table": same}
        if not same:
            raise SystemExit("reference_table.json does not match the downloaded tables")

    # ---------------- 1. spectrum
    try:
        import qnm  # noqa: F401
        have_qnm = True
        out["qnm_package_version"] = qnm.__version__
    except ImportError:
        have_qnm = False
        out["qnm_package_version"] = None
    table = []
    worst = {"vs_berti": 0.0, "vs_qnm": 0.0, "berti_vs_qnm": 0.0}
    for key, lmn in MODES.items():
        mine = kq.spin_sequence(*lmn, CHIS)
        qseq = qnm.modes_cache(s=-2, l=lmn[0], m=lmn[1], n=lmn[2]) if have_qnm else None
        for c in CHIS:
            w, A, info = mine[c]
            b = parse_row(ref["berti_kerr_rows"][key]["%.2f" % c])
            row = {"mode": key, "chi": c, "leaver": [w.real, w.imag], "leaver_A": [A.real, A.imag],
                   "cf_depth_radial": info["radial_depth"], "cf_converged": info["converged"],
                   "berti": [b["omega"].real, b["omega"].imag],
                   "abs_diff_vs_berti": abs(w - b["omega"]), "abs_diff_A_vs_berti": abs(A - b["A"])}
            worst["vs_berti"] = max(worst["vs_berti"], row["abs_diff_vs_berti"])
            if have_qnm:
                qw, qA, _ = qseq(a=c, interp_only=False)
                row["qnm"] = [qw.real, qw.imag]
                row["abs_diff_vs_qnm"] = abs(w - qw)
                row["abs_diff_berti_vs_qnm"] = abs(b["omega"] - qw)
                worst["vs_qnm"] = max(worst["vs_qnm"], row["abs_diff_vs_qnm"])
                worst["berti_vs_qnm"] = max(worst["berti_vs_qnm"], row["abs_diff_berti_vs_qnm"])
            table.append(row)
    s2 = [float(x) for x in ref["berti_schwarzschild_rows"][0].split()]
    w220 = [r for r in table if r["mode"] == "220" and r["chi"] == 0.0][0]["leaver"]
    out["schwarzschild_220"] = {
        "leaver": w220,
        "berti_s2l2_dat_halved": [s2[0] / 2, -s2[1] / 2],
        "note": "s2l2.dat lists 2M*omega with a positive damping column; halved and sign-flipped here",
        "abs_diff": abs(complex(*w220) - complex(s2[0] / 2, -s2[1] / 2)),
        "rounded_5dp": [round(w220[0], 5), round(w220[1], 5)],
        "matches_0.37367_minus_0.08896i": [round(w220[0], 5), round(w220[1], 5)] == [0.37367, -0.08896],
    }
    out["spectrum_table"] = table
    out["spectrum_worst_abs_diff"] = worst
    out["spectrum_pass"] = bool(worst["vs_berti"] <= REQ and (not have_qnm or worst["vs_qnm"] <= REQ)
                                and out["schwarzschild_220"]["abs_diff"] <= REQ)

    # ---------------- 2. spline accuracy
    R = nohair.KerrRingdown()
    mids = list(R.chi[:-1] + nohair.GRID_STEP / 2)[::10]
    spl = {}
    for key, lmn in MODES.items():
        direct = kq.spin_sequence(*lmn, mids)
        spl[key] = max(abs(direct[float(c)][0] - R.Mw(key, c)) for c in mids)
    out["spline_max_abs_err_Momega"] = spl
    out["spline_points_checked_per_mode"] = len(mids)

    # ---------------- 3. GW150914 (arXiv:1602.03841, Sec. on ringdown, quoted values)
    g = ref["gw150914_1602_03841"]
    M, chi = g["M_f_detector_frame"]["median"], g["a_f"]["median"]
    f, tau = kq.f_tau(kq.spin_sequence(2, 2, 0, [chi])[chi][0], M)
    inv = R.from_f_tau("220", g["f_220_hz"]["median"], g["tau_220_ms"]["median"] * 1e-3)
    def inside(x, d):
        return bool(d["median"] - d["minus90"] <= x <= d["median"] + d["plus90"])
    out["gw150914_check"] = {
        "forward_from_median_Mf_af": {"f_220_hz": f, "tau_220_ms": tau * 1e3,
                                      "f_inside_stated_90pct": inside(f, g["f_220_hz"]),
                                      "tau_inside_stated_90pct": inside(tau * 1e3, g["tau_220_ms"])},
        "inverse_from_median_f_tau": {"M_f": float(inv[0]), "chi_f": float(inv[1]),
                                      "M_inside_stated_90pct": inside(inv[0], g["M_f_detector_frame"]),
                                      "chi_inside_stated_90pct": inside(inv[1], g["a_f"])},
        "caveat": "medians of non-Gaussian posteriors, mapped one point at a time; a sanity check of "
                  "units and conventions, not a reanalysis of GW150914",
    }

    # ---------------- 4. calibration and power of the chi2 statistic (synthetic data)
    rng = np.random.default_rng(SEED)
    Mt, ct = 68.0, 0.67  # same remnant as above, used only as a fiducial point
    truth = {}
    for key in MODES:
        truth["f_" + key], truth["tau_" + key] = R.f_tau(key, Mt, ct)
    scen = {
        "220+330f": {"f_220": 0.01, "tau_220": 0.05, "f_330": 0.02},
        "220+221f": {"f_220": 0.01, "tau_220": 0.05, "f_221": 0.03},
        "220+330f,tau": {"f_220": 0.01, "tau_220": 0.05, "f_330": 0.02, "tau_330": 0.10},
    }
    n_trials = 500
    calib = {}
    for name, rel in scen.items():
        for shift in (0.0, 0.05):
            sig = {k: rel[k] * truth[k] for k in rel}
            target = [k for k in rel if k.startswith("f_") and k != "f_220"][0]
            c2s, rej = [], 0
            for _ in range(n_trials):
                obs = {k: truth[k] * (1 + (shift if k == target else 0.0)) + sig[k] * rng.standard_normal()
                       for k in rel}
                fit = R.fit(obs, sig)
                c2s.append(fit["chi2"])
                rej += int(fit["p_value"] < 0.05)
            dof = len(rel) - 2
            calib["%s shift(%s)=%+.0f%%" % (name, target, 100 * shift)] = {
                "sigmas_relative": rel, "dof": dof, "trials": n_trials,
                "mean_chi2": float(np.mean(c2s)), "reject_fraction_alpha_0.05": rej / n_trials,
            }
    out["chi2_calibration"] = calib
    nulls = [v["reject_fraction_alpha_0.05"] for k, v in calib.items() if k.endswith("+0%")]
    tol = 3 * math.sqrt(0.05 * 0.95 / n_trials)
    out["chi2_null_size_ok"] = bool(all(abs(x - 0.05) <= tol for x in nulls))
    out["chi2_null_size_tolerance"] = tol

    # ---------------- 5. verifier
    pay = json.load(open(os.path.join(HERE, "example_payload.json")))
    rep = verify.verify(pay)
    out["verifier_example_verified"] = rep["verified"]
    bad = []
    t1 = copy.deepcopy(pay)
    t1["modes"][0]["omega_re"] += 2e-6
    bad.append(("omega_re off by 2e-6", t1))
    t2 = copy.deepcopy(pay)
    t2["modes"][0]["l"], t2["modes"][0]["n"] = 2, 1  # 220 value labelled as 221
    bad.append(("220 value labelled 221", t2))
    t3 = copy.deepcopy(pay)
    t3["ringdown_map"][0]["f_hz"] *= 1 + 5e-6
    bad.append(("f off by 5e-6 relative", t3))
    t4 = copy.deepcopy(pay)
    t4["consistency"][0]["claimed"]["kerr_rejected"] = not t4["consistency"][0]["claimed"]["kerr_rejected"]
    bad.append(("flipped verdict", t4))
    out["verifier_tamper_tests"] = {name: (not verify.verify(p)["verified"]) for name, p in bad}

    out["all_pass"] = bool(out["spectrum_pass"] and max(spl.values()) <= REQ and out["chi2_null_size_ok"]
                           and out["verifier_example_verified"] and all(out["verifier_tamper_tests"].values())
                           and all(out["gw150914_check"]["forward_from_median_Mf_af"][k] for k in
                                   ("f_inside_stated_90pct", "tau_inside_stated_90pct"))
                           and all(out["gw150914_check"]["inverse_from_median_f_tau"][k] for k in
                                   ("M_inside_stated_90pct", "chi_inside_stated_90pct")))
    out["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("mode  chi    Leaver (this work)              Berti table                     qnm 0.4.4"
          "                       |L-B|     |L-q|")
    for r in table:
        q = r.get("qnm", [float("nan")] * 2)
        print("%s  %.2f  %.10f %+.10fi  %.10f %+.10fi  %.10f %+.10fi  %.1e  %.1e" % (
            r["mode"], r["chi"], *r["leaver"], *r["berti"], *q, r["abs_diff_vs_berti"],
            r.get("abs_diff_vs_qnm", float("nan"))))
    print(json.dumps({k: out[k] for k in ("spectrum_worst_abs_diff", "spline_max_abs_err_Momega",
                                          "gw150914_check", "chi2_null_size_ok", "verifier_example_verified",
                                          "verifier_tamper_tests", "all_pass", "runtime_s")}, indent=1))
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
