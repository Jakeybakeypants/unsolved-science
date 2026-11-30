#!/usr/bin/env python3
"""PHYS-10055 baseline: reconstruct the radial acceleration relation (RAR) from SPARC.

Follows McGaugh, Lelli & Schombert 2016 (PRL 117, 201101; arXiv:1609.05917):
  * SPARC Table 1 (galaxy sample) and Table 2 (Newtonian mass models), Lelli+2016c
  * cuts: drop quality flag Q = 3 and inclination i < 30 deg; keep points with
    e_Vobs / Vobs < 0.10 ("minimum precision of 10% in velocity")
  * Upsilon_disk = 0.50, Upsilon_bulge = 0.70 Msun/Lsun at 3.6 micron
  * g_obs = Vobs^2 / R,  g_bar = (Vgas|Vgas| + Yd Vdisk|Vdisk| + Yb Vbul|Vbul|) / R
  * fit g_obs = g_bar / (1 - exp(-sqrt(g_bar / g_dagger))) with errors on both axes

Then a held-out-galaxy benchmark baseline (5-fold split by galaxy, fixed seed)
and residual-correlation tests against galaxy properties.

Usage:  python3 rar_sparc.py            (downloads into ./data if absent)
Needs:  python3, numpy, scipy.  Writes rar_results_phys10055.json next to itself.
"""
import collections, hashlib, json, math, os, sys, time, urllib.request

import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE = "https://astroweb.cwru.edu/SPARC/"
FILES = {  # name -> SHA-256 recorded on 2026-11-30
    "SPARC_Lelli2016c.mrt": "5aa0501f6b0d881fa579030e315e7b5b6ef561a5bd3a07472f9929c7e5728243",
    "MassModels_Lelli2016c.mrt": "9108994b12cc401b94a1768beca61c53ec354779385c9c9cc571049f3043244c",
    "RAR.mrt": "24aa7059dab7fa44787f7c11191052489899819370f6508621674769f3b72833",
}
YD, YB = 0.50, 0.70
KPC_M = 3.0856775814913673e19
KMS2_PER_KPC_TO_MS2 = 1.0e6 / KPC_M  # (km/s)^2 / kpc -> m/s^2
SEED = 10055
LN10 = math.log(10.0)


def fetch():
    os.makedirs(DATA, exist_ok=True)
    out = {}
    for name, sha in FILES.items():
        path = os.path.join(DATA, name)
        if not os.path.exists(path):
            with urllib.request.urlopen(BASE + name, timeout=120) as r, open(path, "wb") as f:
                f.write(r.read())
        got = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if got != sha:
            sys.exit(f"SHA-256 mismatch for {name}: {got} (expected {sha}); the upstream file changed")
        out[name] = {"url": BASE + name, "sha256": got, "bytes": os.path.getsize(path)}
    return out


def data_lines(path):
    """Rows after the last dashed separator of a CDS/AAS machine-readable table."""
    lines = open(path).read().splitlines()
    last = max(i for i, l in enumerate(lines) if l.startswith("-----"))
    return [l for l in lines[last + 1:] if l.strip()]


def read_table1():
    gal = {}
    # whitespace-split: rows carry a leading space, so byte offsets are shifted by one
    for l in data_lines(os.path.join(DATA, "SPARC_Lelli2016c.mrt")):
        f = l.split()
        gal[f[0]] = dict(
            T=int(f[1]), D=float(f[2]), eD=float(f[3]), fD=int(f[4]), inc=float(f[5]),
            einc=float(f[6]), L36=float(f[7]), Reff=float(f[9]), SBeff=float(f[10]),
            Rdisk=float(f[11]), SBdisk0=float(f[12]), MHI=float(f[13]), Vflat=float(f[15]),
            Q=int(f[17]))
    return gal


def read_table2():
    rows = []
    for l in data_lines(os.path.join(DATA, "MassModels_Lelli2016c.mrt")):
        f = l.split()
        rows.append((f[0],) + tuple(float(v) for v in f[1:8]))
    return rows


def read_rar_mrt():
    a = np.array([[float(x) for x in l.split()] for l in data_lines(os.path.join(DATA, "RAR.mrt"))])
    return a  # log gbar, e, log gobs, e


def rar(lgbar, lgd):
    """log10 g_obs predicted by eq. 4 for log10 g_bar and log10 g_dagger."""
    x = 10.0 ** (lgbar - lgd)
    return lgbar - np.log10(-np.expm1(-np.sqrt(x)))


def drar(lgbar, lgd, h=1e-4):
    return (rar(lgbar + h, lgd) - rar(lgbar - h, lgd)) / (2 * h)


def fit_effvar(x, y, ex, ey):
    """Effective-variance chi^2 fit of log g_dagger (errors on both axes)."""
    def chi2(p):
        s2 = ey ** 2 + (drar(x, p) * ex) ** 2
        return np.sum((y - rar(x, p)) ** 2 / s2)
    r = optimize.minimize_scalar(chi2, bounds=(-11.5, -9.0), method="bounded",
                                 options={"xatol": 1e-7})
    p = r.x
    h = 1e-3
    curv = (chi2(p + h) - 2 * chi2(p) + chi2(p - h)) / h ** 2
    return p, math.sqrt(2.0 / curv), r.fun


def fit_odr(x, y, ex, ey):
    """Orthogonal distance regression (scipy.odr) as an independent cross-check."""
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from scipy import odr
    except Exception as e:  # scipy.odr is removed in SciPy >= 1.19
        return None
    m = odr.Model(lambda b, xx: rar(xx, b[0]))
    o = odr.ODR(odr.RealData(x, y, sx=ex, sy=ey), m, beta0=[-9.92]).run()
    return float(o.beta[0]), float(o.sd_beta[0])


def fit_ls(x, y):
    """Unweighted least squares in log g_obs (simplest estimator)."""
    r = optimize.minimize_scalar(lambda p: np.sum((y - rar(x, p)) ** 2),
                                 bounds=(-11.5, -9.0), method="bounded", options={"xatol": 1e-7})
    return float(r.x)


def build(gal, rows, yd=YD, yb=YB, eps_v=0.10):
    keep_gal = {n for n, g in gal.items() if g["Q"] < 3 and g["inc"] >= 30.0}
    out = {k: [] for k in ("name", "lgbar", "lgobs", "elgobs", "elgbar", "R")}
    n_all_points_kept_gal = 0
    for (n, D, R, V, eV, Vg, Vd, Vb) in rows:
        if n not in keep_gal:
            continue
        n_all_points_kept_gal += 1
        if not (V > 0 and R > 0 and eV / V < eps_v):
            continue
        g = gal[n]
        vbar2 = Vg * abs(Vg) + yd * Vd * abs(Vd) + yb * Vb * abs(Vb)
        if vbar2 <= 0:
            continue
        gobs = V * V / R * KMS2_PER_KPC_TO_MS2
        gbar = vbar2 / R * KMS2_PER_KPC_TO_MS2
        ti = math.tan(math.radians(g["inc"]))
        # random error: velocity + inclination (V scales as 1/sin i) + distance (g_obs ~ 1/D)
        rel = math.sqrt((2 * eV / V) ** 2 + (2 * math.radians(g["einc"]) / ti) ** 2 + (g["eD"] / g["D"]) ** 2)
        # g_bar error: 0.11 dex scatter in Upsilon* (paper ref [24]) on the stellar share of V_bar^2
        fstar = (yd * Vd * abs(Vd) + yb * Vb * abs(Vb)) / vbar2
        out["name"].append(n); out["R"].append(R)
        out["lgbar"].append(math.log10(gbar)); out["lgobs"].append(math.log10(gobs))
        out["elgobs"].append(rel / LN10)
        out["elgbar"].append(max(abs(fstar) * 0.11, 0.01))
    for k in out:
        if k != "name":
            out[k] = np.array(out[k])
    out["name"] = np.array(out["name"])
    out["n_gal_after_galaxy_cuts"] = len(keep_gal)
    out["n_points_in_kept_galaxies"] = n_all_points_kept_gal
    return out


def scatter(res):
    q = np.percentile(res, [15.865, 84.135])
    return dict(rms=float(np.sqrt(np.mean(res ** 2))), mean=float(np.mean(res)),
                std=float(np.std(res)), sigma_mad=float(1.4826 * np.median(np.abs(res - np.median(res)))),
                sigma_68=float((q[1] - q[0]) / 2))


def bins(x, rr, edges=(-12.5, -11.5, -10.5, -9.5, -8.0)):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (x >= lo) & (x < hi)
        if m.any():
            out.append(dict(log_gbar_range=[lo, hi], n=int(m.sum()), bias=float(np.mean(rr[m])),
                            rms=float(np.sqrt(np.mean(rr[m] ** 2)))))
    return out


def main():
    t0 = time.time()
    prov = fetch()
    gal, rows = read_table1(), read_table2()
    d = build(gal, rows)
    x, y, ex, ey = d["lgbar"], d["lgobs"], d["elgbar"], d["elgobs"]
    names = d["name"]
    ug = np.unique(names)
    res = {"provenance": prov, "settings": dict(Upsilon_disk=YD, Upsilon_bulge=YB, max_rel_velocity_error=0.10,
           galaxy_cuts="Q<3 and Inc>=30 deg", seed=SEED)}
    res["counts"] = dict(galaxies_in_table1=len(gal), mass_model_points=len(rows),
                         galaxies_after_cuts=d["n_gal_after_galaxy_cuts"],
                         points_in_kept_galaxies=d["n_points_in_kept_galaxies"],
                         points_after_velocity_cut=int(len(x)), galaxies_with_points=int(len(ug)))

    # cross-check against the team's own published RAR table (Lelli+2017 'All Data')
    pub = read_rar_mrt()
    theirs = collections.Counter((round(float(p[0]), 2), round(float(p[2]), 2)) for p in pub)
    ours = collections.Counter(zip(np.round(x, 2).tolist(), np.round(y, 2).tolist()))
    left = collections.Counter(theirs)
    unmatched_by_gal = collections.Counter()
    for n, a_, b_ in zip(names, np.round(x, 2).tolist(), np.round(y, 2).tolist()):
        if left[(a_, b_)] > 0:
            left[(a_, b_)] -= 1
        else:
            unmatched_by_gal[str(n)] += 1
    px, pex, py, pey = pub.T
    pp, ps, pc = fit_effvar(px, py, pex, pey)
    pod = fit_odr(px, py, pex, pey)
    cmp = {"published_rows": int(len(pub)),
           "rows_identical_to_0.01dex_one_to_one": int(sum((ours & theirs).values())),
           "our_points_not_in_published_by_galaxy": dict(unmatched_by_gal),
           "median_published_e_log_gobs": float(np.median(pey)), "median_our_e_log_gobs": float(np.median(ey)),
           "median_published_e_log_gbar": float(np.median(pex)), "median_our_e_log_gbar": float(np.median(ex)),
           "fit_of_published_table": dict(
               effective_variance_g_dagger_1e10=10 ** pp / 1e-10,
               effective_variance_err_1e10=10 ** pp / 1e-10 * LN10 * ps,
               scipy_odr_g_dagger_1e10=(10 ** pod[0] / 1e-10) if pod else None,
               unweighted_ls_g_dagger_1e10=10 ** fit_ls(px, py) / 1e-10)}
    res["crosscheck_vs_published_RAR_mrt"] = cmp

    # fits on the full sample
    p_ev, s_ev, chi2 = fit_effvar(x, y, ex, ey)
    od = fit_odr(x, y, ex, ey)
    p_ls = fit_ls(x, y)
    fits = {"effective_variance": dict(g_dagger_1e10=10 ** p_ev / 1e-10,
                                       g_dagger_err_1e10=10 ** p_ev / 1e-10 * LN10 * s_ev,
                                       chi2=float(chi2), dof=int(len(x) - 1)),
            "unweighted_least_squares_logy": dict(g_dagger_1e10=10 ** p_ls / 1e-10)}
    if od:
        fits["scipy_odr"] = dict(g_dagger_1e10=10 ** od[0] / 1e-10, g_dagger_err_1e10=10 ** od[0] / 1e-10 * LN10 * od[1])
    # galaxy bootstrap (resample galaxies with replacement)
    rng = np.random.default_rng(SEED)
    idx_by_gal = {g: np.where(names == g)[0] for g in ug}
    boot_ls, boot_ev = [], []
    for _ in range(200):
        pick = rng.choice(ug, size=len(ug), replace=True)
        ii = np.concatenate([idx_by_gal[g] for g in pick])
        boot_ls.append(fit_ls(x[ii], y[ii]))
        boot_ev.append(fit_effvar(x[ii], y[ii], ex[ii], ey[ii])[0])
    for key, bb in (("galaxy_bootstrap_unweighted_ls", boot_ls), ("galaxy_bootstrap_effective_variance", boot_ev)):
        bb = 10 ** np.array(bb) / 1e-10
        fits[key] = dict(n_boot=200, mean=float(bb.mean()), std=float(bb.std(ddof=1)))
    # systematic: Upsilon normalisation +-20% (paper: +-0.24 = 20%)
    sysd = {}
    for f in (0.8, 1.2):
        dd = build(gal, rows, yd=YD * f, yb=YB * f)
        sysd[f"Upsilon_x{f}"] = dict(g_dagger_1e10=10 ** fit_effvar(dd["lgbar"], dd["lgobs"], dd["elgbar"], dd["elgobs"])[0] / 1e-10,
                                     points=int(len(dd["lgbar"])))
    fits["systematic_Upsilon_scan"] = sysd
    res["fits"] = fits

    r = y - rar(x, p_ev)
    res["residuals_log_gobs_dex"] = scatter(r)
    res["residuals_log_gobs_dex"]["median_random_error_gobs"] = float(np.median(ey))
    res["newtonian_baryons_only_log_gobs_minus_log_gbar"] = scatter(y - x)

    # per-galaxy residual correlations with galaxy properties (a halo/feedback model
    # generically could leave these; the paper reports none)
    props = {"SBeff": [], "Rdisk": [], "Vflat": [], "gas_fraction": [], "L36": []}
    mres = []
    for g in ug:
        ii = idx_by_gal[g]; G = gal[g]
        mres.append(float(np.mean(r[ii])))
        props["SBeff"].append(G["SBeff"]); props["Rdisk"].append(G["Rdisk"])
        props["Vflat"].append(G["Vflat"] if G["Vflat"] > 0 else np.nan)
        props["L36"].append(G["L36"])
        mstar = YD * G["L36"]; mgas = 1.33 * G["MHI"]
        props["gas_fraction"].append(mgas / (mgas + mstar))
    corr = {}
    mres = np.array(mres)
    for k, v in props.items():
        v = np.array(v, float); ok = np.isfinite(v)
        rho, pv = stats.spearmanr(np.log10(v[ok]) if k != "gas_fraction" else v[ok], mres[ok])
        corr[k] = dict(spearman_rho=float(rho), p_value=float(pv), n_gal=int(ok.sum()))
    res["per_galaxy_mean_residual_correlations"] = corr

    # held-out benchmark baseline: 5 folds by galaxy, g_dagger fit on train galaxies only
    perm = rng.permutation(ug)
    folds = [perm[i::5] for i in range(5)]
    per_fold = []
    allr = np.empty_like(r)
    for k, test in enumerate(folds):
        te = np.isin(names, test)
        pk, _, _ = fit_effvar(x[~te], y[~te], ex[~te], ey[~te])
        rr = y[te] - rar(x[te], pk)
        allr[te] = rr
        lo = x[te] < -10.5  # low-acceleration (DM-dominated) points
        per_fold.append(dict(fold=k, n_test_gal=int(len(test)), n_test_pts=int(te.sum()),
                             g_dagger_train_1e10=10 ** pk / 1e-10, rms=float(np.sqrt(np.mean(rr ** 2))),
                             bias=float(np.mean(rr)), rms_low_gbar=float(np.sqrt(np.mean(rr[lo] ** 2))) if lo.any() else None))
    # intrinsic-scatter estimate: total^2 - mean (random err)^2 projected onto y
    s_err = np.sqrt(ey ** 2 + (drar(x, p_ev) * ex) ** 2)
    tot = float(np.std(allr))
    res["heldout_benchmark_baseline"] = dict(
        folds=per_fold, pooled=scatter(allr),
        pooled_rms_low_gbar=float(np.sqrt(np.mean(allr[x < -10.5] ** 2))),
        n_low_gbar=int((x < -10.5).sum()),
        rms_expected_from_random_errors=float(np.sqrt(np.mean(s_err ** 2))),
        intrinsic_scatter_estimate_dex=float(math.sqrt(max(tot ** 2 - np.mean(s_err ** 2), 0.0))),
        bias_by_log_gbar_bin=bins(x, allr),
        g_dagger_train_spread_frac=float((max(p["g_dagger_train_1e10"] for p in per_fold) -
                                          min(p["g_dagger_train_1e10"] for p in per_fold)) /
                                         (2 * np.mean([p["g_dagger_train_1e10"] for p in per_fold]))))
    res["published_for_comparison"] = dict(g_dagger_1e10="1.20 +- 0.02 (random) +- 0.24 (systematic)",
                                           points=2693, galaxies=153, gaussian_width_dex=0.11, rms_dex=0.13,
                                           expected_scatter_total_dex=0.12)
    res["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(HERE, "rar_results_phys10055.json"), "w") as f:
        json.dump(res, f, indent=2, sort_keys=False)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
