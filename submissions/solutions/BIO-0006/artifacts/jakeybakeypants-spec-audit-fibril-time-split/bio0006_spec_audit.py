#!/usr/bin/env python3
"""BIO-0006 spec-audit reproducer: how loose "benchmarked against Amyloid Atlas cryo-EM structures" is.

Part A (live public data, RCSB PDB search + data + model APIs):
  1. Counts every ELECTRON MICROSCOPY entry whose polymer entity maps to UniProt
     P10636 (tau), P37840 (alpha-synuclein) or P05067 (APP, i.e. Abeta) and whose
     struct_keywords.pdbx_keywords contains "FIBRIL". Splits them by initial release date
     around 2021-09-30 (the PDB training cutoff reported for AlphaFold 3) and 2025-01-01.
  2. Converts each entry's deposited helical symmetry to a twist per 4.75 A layer and
     counts distinct twist clusters (single linkage, 0.25 deg): a rough lower bound on
     distinct fibril architectures per protein.
  3. Downloads the C-alpha trace of one chain of the matching entity per entry
     (ModelServer, model 1), superposes chains on common author residue numbers (Kabsch)
     and (a) clusters the folds at 2.0 A single-chain RMSD (greedy, first-released centroid),
     (b) runs a pure lookup "predictor": for every entry released after the cutoff, return the
     nearest entry released on or before it. This is memorisation, not prediction, and it is
     the score a spec without a time split and a per-polymorph metric rewards.

Part B (synthetic, no data): aggregation kinetics. Generates a noisy sigmoid from the
  moment equations of a primary + secondary nucleation model (Cohen et al. 2011/2013 form,
  illustrative rate constants), fits a two-step Finke-Watzky model to that ONE curve, and
  compares how the two models extrapolate half-times over a monomer-concentration series.
  A single curve is fit well by a mechanistically wrong model; only a held-out concentration
  series separates them.

Run: python3 bio0006_spec_audit.py   (standard library + numpy + scipy; about 2-6 min, network)
Writes bio0006_results.json next to the script.
"""
import concurrent.futures as cf
import datetime as dt
import json
import os
import time
import urllib.request

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.special import expit

HERE = os.path.dirname(os.path.abspath(__file__))
SEARCH = "https://search.rcsb.org/rcsbsearch/v2/query"
GRAPHQL = "https://data.rcsb.org/graphql"
MODELS = "https://models.rcsb.org/v1/{id}/atoms?label_asym_id={asym}&label_atom_id=CA&model_nums=1&encoding=cif"
PROTEINS = {"tau": "P10636", "alpha_synuclein": "P37840", "abeta_APP": "P05067"}
CUTOFF = "2021-09-30"
RECENT = "2025-01-01"
TWIST_TOL_DEG = 0.25
FOLD_RMSD_A = 2.0
MIN_COMMON = 20


def http(url, body=None, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "User-Agent": "spec-audit-script"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read().decode()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def search_query(acc):
    return {"query": {"type": "group", "logical_operator": "and", "nodes": [
        {"type": "terminal", "service": "text", "parameters": {
            "attribute": "rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession",
            "operator": "exact_match", "value": acc}},
        {"type": "terminal", "service": "text", "parameters": {
            "attribute": "exptl.method", "operator": "exact_match", "value": "ELECTRON MICROSCOPY"}}]},
        "return_type": "entry", "request_options": {"return_all_hits": True}}


GQL = """{entries(entry_ids:%s){rcsb_id rcsb_accession_info{initial_release_date}
 struct_keywords{pdbx_keywords} rcsb_entry_info{resolution_combined}
 em_helical_entity{angular_rotation_per_subunit axial_rise_per_subunit axial_symmetry}
 polymer_entities{rcsb_polymer_entity_container_identifiers{entity_id asym_ids
   reference_sequence_identifiers{database_accession}}}}}"""


def metadata(ids):
    out = []
    for i in range(0, len(ids), 100):
        d = json.loads(http(GRAPHQL, {"query": GQL % json.dumps(ids[i:i + 100])}))
        out += d["data"]["entries"]
    return out


def layer_twist(h):
    """Twist per 4.75 A cross-beta layer, mapped to (-180, 180]."""
    tw, rise = h["angular_rotation_per_subunit"], h["axial_rise_per_subunit"]
    if tw is None or not rise:
        return None
    x = (tw * 4.75 / rise) % 360.0
    return x - 360.0 if x > 180.0 else x


def single_linkage(vals, tol):
    vals = sorted(vals)
    if not vals:
        return 0
    n = 1
    for a, b in zip(vals, vals[1:]):
        if b - a > tol:
            n += 1
    return n


def ca_trace(entry, asym, acc):
    txt = http(MODELS.format(id=entry, asym=asym))
    lines = txt.splitlines()
    cols, rows, inloop = [], [], False
    for ln in lines:
        if ln.startswith("_atom_site."):
            cols.append(ln.split(".", 1)[1].strip())
            inloop = True
        elif inloop and (ln.startswith("ATOM") or ln.startswith("HETATM")):
            rows.append(ln.split())
        elif inloop and cols and ln.startswith("#"):
            break
    if not cols:
        return {}
    ix = {c: i for i, c in enumerate(cols)}
    res = {}
    for r in rows:
        if r[ix["label_atom_id"]] != "CA":
            continue
        try:
            n = int(r[ix["auth_seq_id"]])
        except ValueError:
            continue
        res.setdefault(n, (float(r[ix["Cartn_x"]]), float(r[ix["Cartn_y"]]), float(r[ix["Cartn_z"]])))
    if acc == "P05067" and res and min(res) > 600:  # APP numbering -> Abeta numbering (Abeta 1 = APP 672)
        res = {k - 671: v for k, v in res.items()}
    return res


def kabsch_rmsd(a, b):
    a = a - a.mean(0)
    b = b - b.mean(0)
    u, s, vt = np.linalg.svd(a.T @ b)
    d = np.sign(np.linalg.det(u @ vt))
    s[-1] *= d
    e = (a ** 2).sum() + (b ** 2).sum() - 2 * s.sum()
    return float(np.sqrt(max(e, 0.0) / len(a)))


def pair_rmsd(t1, t2):
    common = sorted(set(t1) & set(t2))
    if len(common) < max(MIN_COMMON, int(0.6 * min(len(t1), len(t2)))):
        return None, len(common)
    return kabsch_rmsd(np.array([t1[k] for k in common]), np.array([t2[k] for k in common])), len(common)


def part_a():
    report = {}
    for name, acc in PROTEINS.items():
        q = search_query(acc)
        ids = [x["identifier"] for x in json.loads(http(SEARCH, q))["result_set"]]
        meta = metadata(ids)
        fib = []
        for e in meta:
            kw = ((e.get("struct_keywords") or {}).get("pdbx_keywords") or "").upper()
            if "FIBRIL" not in kw:
                continue
            asym = None
            for pe in e["polymer_entities"] or []:
                ci = pe["rcsb_polymer_entity_container_identifiers"]
                accs = [r["database_accession"] for r in (ci.get("reference_sequence_identifiers") or [])]
                if acc in accs and ci.get("asym_ids"):
                    asym = sorted(ci["asym_ids"])[0]
                    break
            hel = e.get("em_helical_entity") or []
            fib.append({"id": e["rcsb_id"], "released": e["rcsb_accession_info"]["initial_release_date"][:10],
                        "asym": asym, "twist_per_layer_deg": layer_twist(hel[0]) if hel else None,
                        "resolution_A": (e["rcsb_entry_info"].get("resolution_combined") or [None])[0]})
        fib.sort(key=lambda r: (r["released"], r["id"]))
        with cf.ThreadPoolExecutor(8) as ex:
            traces = dict(zip([r["id"] for r in fib],
                              ex.map(lambda r: ca_trace(r["id"], r["asym"], acc) if r["asym"] else {}, fib)))
        usable = [r for r in fib if len(traces[r["id"]]) >= MIN_COMMON]
        # fold clusters at FOLD_RMSD_A (greedy, centroids in release order)
        cents = []
        for r in usable:
            hit = False
            for c in cents:
                rm, _ = pair_rmsd(traces[r["id"]], traces[c])
                if rm is not None and rm <= FOLD_RMSD_A:
                    hit = True
                    break
            if not hit:
                cents.append(r["id"])
        # lookup baseline: post-cutoff targets vs entries released on/before the cutoff
        pre = [r for r in usable if r["released"] <= CUTOFF]
        post = [r for r in usable if r["released"] > CUTOFF]
        nearest, n_within = [], []
        for t in post:
            best, k2 = None, 0
            for s in pre:
                rm, _ = pair_rmsd(traces[t["id"]], traces[s["id"]])
                if rm is None:
                    continue
                best = rm if best is None or rm < best else best
                k2 += rm <= FOLD_RMSD_A
            if best is not None:
                nearest.append(best)
                n_within.append(k2)
        nearest = np.array(nearest)
        twists = [r["twist_per_layer_deg"] for r in fib if r["twist_per_layer_deg"] is not None]
        years = {}
        for r in fib:
            years[r["released"][:4]] = years.get(r["released"][:4], 0) + 1
        report[name] = {
            "uniprot": acc,
            "em_entries_any": len(ids),
            "fibril_entries": len(fib),
            "fibril_released_on_or_before_cutoff": sum(r["released"] <= CUTOFF for r in fib),
            "fibril_released_after_cutoff": sum(r["released"] > CUTOFF for r in fib),
            "fibril_released_on_or_after_" + RECENT: sum(r["released"] >= RECENT for r in fib),
            "fibril_entries_per_release_year": dict(sorted(years.items())),
            "with_helical_parameters": len(twists),
            "distinct_twist_clusters_tol_%.2fdeg" % TWIST_TOL_DEG: single_linkage(twists, TWIST_TOL_DEG),
            "ca_traces_usable": len(usable),
            "fold_clusters_single_chain_rmsd_le_%.1fA" % FOLD_RMSD_A: len(cents),
            "lookup_baseline": {
                "targets_after_cutoff_with_a_comparable_template": int(len(nearest)),
                "nearest_template_rmsd_median_A": round(float(np.median(nearest)), 3) if len(nearest) else None,
                "fraction_nearest_le_1A": round(float((nearest <= 1.0).mean()), 3) if len(nearest) else None,
                "fraction_nearest_le_2A": round(float((nearest <= 2.0).mean()), 3) if len(nearest) else None,
                "fraction_nearest_le_3A": round(float((nearest <= 3.0).mean()), 3) if len(nearest) else None,
                "median_pre_cutoff_templates_within_2A": float(np.median(n_within)) if n_within else None,
                "max_pre_cutoff_templates_within_2A": int(max(n_within)) if n_within else None,
            },
            "entries": [{**r, "ca_count": len(traces[r["id"]])} for r in fib],
        }
        print(name, {k: v for k, v in report[name].items() if k != "entries"}, flush=True)
    return report


# ---------------- Part B: kinetics (synthetic) ----------------
def secnuc_curve(m0, t, kn=1e-5, kp=10.0, k2=1e-3, nc=2, n2=2):
    """Moment equations: dP/dt = kn m^nc + k2 m^n2 M ; dM/dt = 2 k+ m P ; m = m0 - M (uM, h)."""
    def f(_, y):
        P, M = y
        m = max(m0 - M, 0.0)
        return [kn * m ** nc + k2 * m ** n2 * M, 2 * kp * m * P]
    s = solve_ivp(f, (0, t[-1]), [0.0, 0.0], t_eval=t, rtol=1e-9, atol=1e-12, method="LSODA")
    return s.y[1] / m0


def fw_curve(m0, t, k1, k2):
    """Finke-Watzky A->B (k1), A+B->2B (k2): normalised product fraction."""
    a = k1 + k2 * m0
    c = k1 / (k2 * m0)
    return 1.0 - (1.0 + c) * expit(-(a * t + np.log(c)))


def half_time(t, y):
    i = int(np.argmax(y >= 0.5))
    return float(np.interp(0.5, y[i - 1:i + 1], t[i - 1:i + 1])) if i > 0 else None


def part_b():
    rng = np.random.default_rng(6)
    m_fit = 5.0
    t = np.linspace(0, 60, 601)
    truth = secnuc_curve(m_fit, t)
    noisy = truth + rng.normal(0, 0.01, t.size)
    th = half_time(t, truth)
    res = None
    for x0 in [(a, b) for a in np.arange(-10.0, 1.0, 1.0) for b in np.arange(-4.0, 2.0, 1.0)]:  # multi-start
        r = least_squares(lambda p: fw_curve(m_fit, t, 10 ** p[0], 10 ** p[1]) - noisy,
                          x0=list(x0), bounds=([-12, -6], [2, 3]))
        if res is None or r.cost < res.cost:
            res = r
    k1, k2 = 10 ** res.x
    rms = float(np.sqrt(np.mean(res.fun ** 2)))
    series = [1.25, 2.5, 5.0, 10.0, 20.0]
    tl = np.concatenate([[0.0], np.geomspace(1e-4, 5000.0, 200000)])
    th_true, th_fw = [], []
    for m0 in series:
        th_true.append(half_time(tl, secnuc_curve(m0, tl)))
        th_fw.append(half_time(tl, fw_curve(m0, tl, k1, k2)))
    lm = np.log(series)
    g_true = float(np.polyfit(lm, np.log(th_true), 1)[0])
    g_fw = float(np.polyfit(lm, np.log(th_fw), 1)[0])
    return {
        "note": "Synthetic demonstration only; rate constants are illustrative, not fitted to any experiment.",
        "generating_model": "primary (nc=2) + secondary (n2=2) nucleation + elongation, moment equations",
        "fit_concentration_uM": m_fit,
        "noise_sd_fraction": 0.01,
        "true_half_time_h_at_fit_conc": round(th, 3),
        "finke_watzky_fit": {"k1_per_h": float(k1), "k2_per_uM_h": float(k2), "rms_residual": round(rms, 4)},
        "concentration_series_uM": series,
        "half_times_true_h": [round(x, 3) for x in th_true],
        "half_times_finke_watzky_h": [round(x, 3) for x in th_fw],
        "max_abs_log10_halftime_error_fw": round(float(np.max(np.abs(np.log10(th_fw) - np.log10(th_true)))), 3),
        "scaling_exponent_gamma_true": round(g_true, 3),
        "scaling_exponent_gamma_fw": round(g_fw, 3),
    }


if __name__ == "__main__":
    t0 = time.time()
    out = {
        "retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "sources": {"search": SEARCH, "data": GRAPHQL, "models": MODELS},
        "search_query_template": search_query("<UniProt accession>"),
        "fibril_filter": "struct_keywords.pdbx_keywords contains 'FIBRIL'",
        "time_split_cutoff": CUTOFF,
        "fold_cluster_rmsd_threshold_A": FOLD_RMSD_A,
        "min_common_residues": "max(%d, 0.6 * shorter chain)" % MIN_COMMON,
        "part_a_pdb": part_a(),
        "part_b_kinetics": part_b(),
    }
    out["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(HERE, "bio0006_results.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["part_b_kinetics"], indent=1))
    print("wrote bio0006_results.json in", out["runtime_s"], "s")
