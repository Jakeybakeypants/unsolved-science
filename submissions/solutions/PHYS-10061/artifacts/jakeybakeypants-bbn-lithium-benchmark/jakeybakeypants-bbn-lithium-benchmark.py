#!/usr/bin/env python3
"""PHYS-10061 (cosmological lithium problem): reproducible BBN benchmark with PRyMordial.

What it does
  1. Fetches PRyMordial (arXiv:2307.07061) from GitHub with git, checks out the pinned
     commit, and verifies the SHA-256 of every code file and rate table it will use.
  2. Reference run: Omega_b h^2 = 0.02225, tau_n = 879.5 s, PRIMAT key rates, 63-reaction
     network: the inputs of Pitrou et al. 2018 (PRIMAT, arXiv:1801.08023) Table VII, compared
     with that table (mean and Monte-Carlo sigma).
  3. Planck 2018 run: Omega_b h^2 = 0.02237 (+-0.00015, TT,TE,EE+lowE+lensing, arXiv:1807.06209
     Table 2 / Eq. 24), plus a Monte-Carlo over the 63 log-normal rate uncertainties, omega_b and
     tau_n (879.5 +- 0.8 s, the PRIMAT value), giving this pipeline's own theory errors.
  4. Sensitivity: 7Li/H (and Yp, D/H, 3He/H) vs. scale factors on 7Be(n,p)7Li,
     3He(alpha,gamma)7Be and 7Be(d,p)2alpha, and vs. omega_b; the factor (or omega_b) that
     brings 7Li/H to the Spite plateau value is solved for, re-run, and checked with the tension
     checker against all four observed abundances.

Usage
  python3 jakeybakeypants-bbn-lithium-benchmark.py [--workdir DIR] [--out results.json] [--jobs 4] [--mc 64]
Runtime: about 11 s per BBN run on an idle core (~120 runs with --mc 64). The committed results used --mc 64.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import math
import multiprocessing as mp
import os
import pathlib
import platform
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
PRYM_URL = "https://github.com/vallima/PRyMordial.git"
PRYM_COMMIT = "725d8a8db3ad5ea2630580d825c9d0d69ed76533"  # master, 2026-05-08
# SHA-256 over "relpath sha256" lines of PRyM/*.py and PRyMrates/**/*.txt (92 files) at PRYM_COMMIT
PRYM_TREE_SHA256 = "cdcec1e24b085f1d685186b7ac3d684174504ab4414f115bb6bd10acc2dd6c16"
KEY_TABLES = {  # individually pinned (also covered by the tree digest)
    "PRyMrates/nuclear/key_primat_rates/Be7nLi7p.txt": "6065652b3c3ccb08f646e7935bfa1912a91712bb5ec784481f6e747d29d95502",
    "PRyMrates/nuclear/key_primat_rates/He3aBe7g.txt": "30465dd4802803c94da9ec3f141c512b09fdd496f00eceb575c0df9c6932f3de",
    "PRyMrates/nuclear/other_nucl_rates/Be7daap.txt": "65b36051bb9a23c140a4f3a067f0ca4c98f79cec22cc2b95ca5e8656815f4611",
}

OMEGA_B_PRIMAT = 0.02225      # Pitrou et al. 2018, Sec. VI (reference parameters of Table VII)
TAU_N_PRIMAT = 879.5          # s, same
OMEGA_B_PLANCK = 0.02237      # Planck 2018 VI, Table 2, TT,TE,EE+lowE+lensing
SIG_OMEGA_B_PLANCK = 0.00015
SIG_TAU_N = 0.8               # s, PRIMAT tau_n = 879.5(8) s (Table VIII header)
LI_SPITE = 10 ** (2.199 - 12.0)  # Sbordone et al. 2010, A(Li) = 2.199 +- 0.086

# Pitrou et al. 2018 Table VII (mean and sigma/mean), the published values to reproduce
PRIMAT_TABLE_VII = {
    "yp": {"mean": 0.24709, "rel_sigma": 0.00068},
    "dh": {"mean": 2.459e-5, "rel_sigma": 0.0149},
    "he3": {"mean": 1.074e-5, "rel_sigma": 0.0243},
    "li7": {"mean": 5.623e-10, "rel_sigma": 0.0439},
}

REACTIONS = {  # PRyMordial NP_delta_* name -> label; rate -> (1 + NP_delta) * rate
    "Be7nLi7p": "7Be(n,p)7Li",
    "He3aBe7g": "3He(alpha,gamma)7Be",
    "Be7daap": "7Be(d,p)2alpha",
}
SCAN = {
    "Be7nLi7p": [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0],
    "He3aBe7g": [0.2, 0.25, 0.3, 0.4, 0.5, 0.7, 1.0, 1.5, 2.0],
    "Be7daap": [1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0],
}
OMEGA_SCAN = [0.0020, 0.0030, 0.0040, 0.0050, 0.0060, 0.0080, 0.0100, 0.0130, 0.0160,
              0.0190, 0.0210, 0.02237, 0.0250, 0.0280, 0.0320, 0.0360]


def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tree_digest(root: pathlib.Path) -> str:
    files = sorted(list(root.glob("PRyM/*.py")) + list(root.rglob("PRyMrates/**/*.txt")))
    lines = [f"{p.relative_to(root).as_posix()} {sha256(p)}" for p in files]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def ensure_prym(workdir: pathlib.Path) -> pathlib.Path:
    dest = workdir / "PRyMordial"
    if not dest.exists():
        workdir.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", PRYM_URL, str(dest)], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "-q", PRYM_COMMIT], check=True)
    head = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"], check=True,
                          capture_output=True, text=True).stdout.strip()
    if head != PRYM_COMMIT:
        sys.exit(f"PRyMordial HEAD {head} != pinned {PRYM_COMMIT}")
    for rel, want in KEY_TABLES.items():
        got = sha256(dest / rel)
        if got != want:
            sys.exit(f"SHA-256 mismatch for {rel}: {got}")
    td = tree_digest(dest)
    if td != PRYM_TREE_SHA256:
        sys.exit(f"PRyMordial tree digest mismatch: {td}")
    return dest


# ---------------------------------------------------------------- worker side
_P = None
_M = None


def _init_worker(prym_dir: str) -> None:
    global _P, _M
    os.chdir(prym_dir)
    sys.path.insert(0, prym_dir)
    import PRyM.PRyM_init as P  # noqa: E402  (reads rate tables relative to cwd)
    P.verbose_flag = False
    P.smallnet_flag = False   # 63-reaction network (needed for 7Li)
    P.julia_flag = False
    P.nacreii_flag = False    # PRIMAT key rates (default)
    P.aTid_flag = True
    P.compute_bckg_flag = True
    P.compute_nTOp_flag = True
    P.compute_nTOp_thermal_flag = False  # stored thermal corrections
    import PRyM.PRyM_main as M  # noqa: E402
    _P, _M = P, M


def _run(job: dict) -> dict:
    P = _P
    pnames = sorted(k for k in dir(P) if k.startswith("p_") and isinstance(getattr(P, k), float))
    dnames = sorted(k for k in dir(P) if k.startswith("NP_delta_") and k != "NP_delta_nTOp")
    for k in pnames:
        setattr(P, k, 0.0)
    for k in dnames:
        setattr(P, k, 0.0)
    for k, v in job.get("p", {}).items():
        setattr(P, "p_" + k, float(v))
    scales = job.get("scales", {})
    P.NP_nuclear_flag = bool(scales)
    for k, f in scales.items():
        setattr(P, "NP_delta_" + k, float(f) - 1.0)
    P.eta0b = P.Omegabh2_to_eta0b * job["omega_b"]
    P.tau_n = job["tau_n"] * P.second
    r = _M.PRyMclass().PRyMresults()
    return {**{k: job[k] for k in job if k != "p"}, "eta": P.eta0b, "neff": float(r[0]),
            "yp": float(r[4]), "dh": float(r[5]) * 1e-5, "he3": float(r[6]) * 1e-5,
            "li7": float(r[7]) * 1e-10}


# ---------------------------------------------------------------- driver side
def load_tension():
    spec = importlib.util.spec_from_file_location("bbn_tension", HERE / "jakeybakeypants-bbn-tension.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def solve_loglog(xs, ys, target):
    """x where y(x) = target, by log-log linear interpolation on the first bracketing segment."""
    pts = sorted(zip(xs, ys))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if (y0 - target) * (y1 - target) <= 0 and y0 != y1:
            t = (math.log(target) - math.log(y0)) / (math.log(y1) - math.log(y0))
            return math.exp(math.log(x0) + t * (math.log(x1) - math.log(x0)))
    return None


def stats(vals):
    n = len(vals)
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))
    s = sorted(vals)
    q = lambda f: s[min(n - 1, max(0, int(round(f * (n - 1)))))]  # noqa: E731
    return {"mean": m, "sd": sd, "rel_sd": sd / m, "q16": q(0.15865), "median": q(0.5), "q84": q(0.84135)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workdir", default=str(pathlib.Path.home() / ".cache" / "phys10061-prym"),
                    help="where PRyMordial is cloned (outside the repository)")
    ap.add_argument("--out", default=str(HERE / "jakeybakeypants-bbn-lithium-results.json"))
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 1)))
    ap.add_argument("--mc", type=int, default=64, help="Monte-Carlo samples at the Planck point")
    ap.add_argument("--seed", type=int, default=10061)
    a = ap.parse_args(argv)

    prym = ensure_prym(pathlib.Path(a.workdir).resolve())
    tension = load_tension()
    import numpy as np  # noqa: E402

    pool = mp.get_context("spawn").Pool(a.jobs, initializer=_init_worker, initargs=(str(prym),))
    base = {"tau_n": TAU_N_PRIMAT}

    # 1-3: fixed runs
    fixed = [
        {"name": "primat_reference", "omega_b": OMEGA_B_PRIMAT, **base},
        {"name": "planck2018", "omega_b": OMEGA_B_PLANCK, **base},
        {"name": "planck2018_tau878.4", "omega_b": OMEGA_B_PLANCK, "tau_n": 878.4},
    ]
    # MC: 63 log-normal rate nuisances (PRyMordial p_* ~ N(0,1)), omega_b and tau_n Gaussian
    rng = np.random.default_rng(a.seed)
    probe = _probe_pnames(prym)
    mc_jobs = []
    for i in range(a.mc):
        mc_jobs.append({"name": f"mc{i}", "omega_b": float(rng.normal(OMEGA_B_PLANCK, SIG_OMEGA_B_PLANCK)),
                        "tau_n": float(rng.normal(TAU_N_PRIMAT, SIG_TAU_N)),
                        "p": {k: float(x) for k, x in zip(probe, rng.normal(0.0, 1.0, len(probe)))}})
    scan_jobs = []
    for rx, fs in SCAN.items():
        for f in fs:
            scan_jobs.append({"name": f"scan_{rx}_{f:g}", "omega_b": OMEGA_B_PLANCK, **base, "scales": {rx: f}})
    for w in OMEGA_SCAN:
        scan_jobs.append({"name": f"scan_omega_{w:g}", "omega_b": w, **base})

    res_fixed = pool.map(_run, fixed)
    res_scan = pool.map(_run, scan_jobs)
    res_mc = pool.map(_run, mc_jobs)

    mc = {k: stats([r[k] for r in res_mc]) for k in ("yp", "dh", "he3", "li7")}
    rel_th = {k: mc[k]["rel_sd"] for k in mc}

    # Solve for the change that puts 7Li/H on the Spite plateau, then re-run there
    solutions = []
    for rx in SCAN:
        pts = [r for r in res_scan if r.get("scales", {}).get(rx) is not None]
        f = solve_loglog([r["scales"][rx] for r in pts], [r["li7"] for r in pts], LI_SPITE)
        solutions.append({"name": f"solve_{rx}", "omega_b": OMEGA_B_PLANCK, **base, "scales": {rx: f}} if f else
                         {"name": f"solve_{rx}", "unreached": True, "scan_max": max(r["scales"][rx] for r in pts)})
    om = [r for r in res_scan if r["name"].startswith("scan_omega_")]
    for lo, hi, tag in ((0.0, 0.012, "low_branch"), (0.012, 1.0, "high_branch")):
        sub = [r for r in om if lo <= r["omega_b"] < hi]
        w = solve_loglog([r["omega_b"] for r in sub], [r["li7"] for r in sub], LI_SPITE)
        solutions.append({"name": f"solve_omega_{tag}", "omega_b": w, **base} if w else
                         {"name": f"solve_omega_{tag}", "unreached": True,
                          "li7_min_on_branch": min(r["li7"] for r in sub)})
    res_sol = pool.map(_run, [s for s in solutions if not s.get("unreached")])
    pool.close()
    pool.join()
    res_sol += [s for s in solutions if s.get("unreached")]
    for r in res_sol:
        if not r.get("unreached"):
            r["tension"] = tension.check(r, rel_th)

    ref = res_fixed[0]
    repro = {}
    for k, v in PRIMAT_TABLE_VII.items():
        d = ref[k] / v["mean"] - 1.0
        repro[k] = {"pryM": ref[k], "primat": v["mean"], "rel_diff": d,
                    "primat_rel_sigma": v["rel_sigma"], "within_1sigma": abs(d) <= v["rel_sigma"]}

    out = {
        "problem_id": "PHYS-10061",
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "code": {"name": "PRyMordial", "url": PRYM_URL, "commit": PRYM_COMMIT,
                 "tree_sha256": PRYM_TREE_SHA256, "key_tables_sha256": KEY_TABLES,
                 "settings": "63-reaction network, PRIMAT key rates (nacreii_flag=False), "
                             "incomplete neutrino decoupling (aTid_flag=True), weak rates recomputed, "
                             "stored thermal radiative corrections, Python LSODA solver",
                 "scaling": "rate -> (1 + NP_delta) * median rate via PRyMordial NP_nuclear_flag "
                            "(forward rate; reverse follows by detailed balance)"},
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "scipy": __import__("scipy").__version__,
                        "numba": _ver("numba"), "platform": platform.platform()},
        "inputs": {"omega_b_primat": OMEGA_B_PRIMAT, "tau_n_primat_s": TAU_N_PRIMAT,
                   "omega_b_planck2018": OMEGA_B_PLANCK, "sigma_omega_b_planck2018": SIG_OMEGA_B_PLANCK,
                   "sigma_tau_n_s": SIG_TAU_N, "li7_spite_target": LI_SPITE, "mc_samples": a.mc,
                   "seed": a.seed},
        "reproduction_vs_primat_table_vii": {"run": ref, "comparison": repro,
                                             "all_within_1sigma": all(v["within_1sigma"] for v in repro.values())},
        "planck2018": {"central": res_fixed[1], "central_tau_n_878.4": res_fixed[2], "mc": mc,
                       "tension_central": tension.check(res_fixed[1], rel_th),
                       "tension_central_primat_sigmas": tension.check(res_fixed[1])},
        "sensitivity": {
            "rate_scans": {REACTIONS[rx]: [{k: r[k] for k in ("scales", "yp", "dh", "he3", "li7")}
                                           for r in res_scan if r.get("scales", {}).get(rx) is not None]
                           for rx in SCAN},
            "log_slopes_at_nominal": _slopes(res_scan, res_fixed[1]),
            "omega_b_scan": [{k: r[k] for k in ("omega_b", "eta", "yp", "dh", "he3", "li7")} for r in om],
        },
        "spite_solutions": res_sol,
    }
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"reproduction": repro, "planck_mc": mc,
                      "solutions": [{"name": s["name"], "scales": s.get("scales"), "omega_b": s.get("omega_b"),
                                     "li7": s.get("li7"), "dh": s.get("dh"),
                                     "z": {k: round(v["z"], 2) for k, v in s.get("tension", {}).get("per_abundance", {}).items()}}
                                    for s in res_sol]}, indent=1))
    return 0


def _ver(name):
    try:
        return __import__(name).__version__
    except Exception:  # noqa: BLE001
        return None


def _probe_pnames(prym: pathlib.Path):
    src = (prym / "PRyM" / "PRyM_init.py").read_text(encoding="utf-8")
    line = next(ln for ln in src.splitlines() if ln.startswith("p_npdg,"))
    names = [n.strip()[2:] for n in line.split("=")[0].split(",")]
    assert len(names) == 63, len(names)
    return names


def _slopes(res_scan, nominal):
    """d ln X / d ln f from the scan points bracketing f = 1 (central difference where possible)."""
    out = {}
    for rx in SCAN:
        pts = sorted((r["scales"][rx], r) for r in res_scan if r.get("scales", {}).get(rx) is not None)
        lo = max((p for p in pts if p[0] < 1.0), default=None, key=lambda p: p[0])
        hi = min((p for p in pts if p[0] > 1.0), default=None, key=lambda p: p[0])
        a, b = (lo or (1.0, nominal)), (hi or (1.0, nominal))
        if a[0] == b[0]:
            continue
        out[REACTIONS[rx]] = {k: (math.log(b[1][k]) - math.log(a[1][k])) / (math.log(b[0]) - math.log(a[0]))
                              for k in ("yp", "dh", "he3", "li7")}
    return out


if __name__ == "__main__":
    sys.exit(main())
