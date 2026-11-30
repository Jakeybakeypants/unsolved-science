"""Reproducer for the ARXP-30036 spec audit (Hubbard model, Lieb cond-mat/9311033).

Runs, in order:
  1. internal self-tests of the ED code and the Lieb-Wu quadrature;
  2. Lieb's Theorem 1 (half filling, bipartite, U_x > 0: unique ground state, S = ||A|-|B||/2);
  3. Theorem 2 / Nagaoka-Thouless-Tasaki (U = +inf, N = |Lambda| - 1, t_xy <= 0: S = N/2);
  4. 1D rings vs the Lieb-Wu Bethe-ansatz energy, with a finite-size extrapolation;
  5. the baseline of the proposed benchmark ARXP-30036-B1 (two holes, U = +inf).
Writes results.json next to this file. Usage: python3 reproduce.py [--quick] [--out FILE]
Exit code 0 only if every rigorous check (1-3) passes and the 1D extrapolation is within tolerance.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import platform
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import hubbard_ed as H  # noqa: E402  (sets single-thread BLAS before numpy loads)
import numpy as np  # noqa: E402
import scipy  # noqa: E402
import mpmath as mp  # noqa: E402
import lieb_wu as LW  # noqa: E402

TOL = 1e-8


def lieb_graphs(quick: bool):
    rng = np.random.default_rng(2026)
    g = []
    g.append(("dimer", H.adjacency(2, [(0, 1)])))
    g.append(("ring4", H.ring(4)))
    g.append(("ring6", H.ring(6)))
    g.append(("open_chain6", H.adjacency(6, [(i, i + 1) for i in range(5)])))
    g.append(("star_K1_3", H.adjacency(4, [(0, i) for i in range(1, 4)])))
    g.append(("star_K1_5", H.adjacency(6, [(0, i) for i in range(1, 6)])))
    g.append(("complete_bipartite_K2_4", H.adjacency(6, [(a, b) for a in (0, 1) for b in range(2, 6)])))
    # spider tree: centre 0 with legs of length 1, 1, 1 and 3, plus a leaf on the long leg
    g.append(("spider_tree8", H.adjacency(8, [(0, 1), (0, 2), (0, 3), (0, 4), (4, 5), (5, 6), (5, 7)])))
    # Lieb-lattice (CuO2-type) fragment: square plaquette with a site on every bond
    # (survey Sect. 3 example) plus 2 pendant 'O' sites
    g.append(("lieb_plaquette_2pendants", H.decorate(4, [(0, 1), (1, 2), (2, 3), (3, 0)], dangling=(0, 2))))
    g.append(("decorated_K4", H.decorate(4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])))
    # random connected bipartite graph, random real hoppings of both signs
    A, B = [0, 1, 2, 3, 4], [5, 6, 7]
    edges = [(a, B[i % 3]) for i, a in enumerate(A)] + [(0, 6), (2, 7), (4, 5), (1, 7)]
    w = rng.uniform(0.3, 1.7, len(edges)) * rng.choice([-1.0, 1.0], len(edges))
    g.append(("random_bipartite8_random_t", H.adjacency(8, edges, w)))
    if not quick:
        g.append(("lieb_plaquette_4pendants", H.decorate(4, [(0, 1), (1, 2), (2, 3), (3, 0)], dangling=(0, 1, 2, 3))))
    return g


def run_lieb(quick: bool):
    out, ok = [], True
    rng = np.random.default_rng(99)
    for name, h in lieb_graphs(quick):
        col = H.bipartition(h)
        L = h.shape[0]
        nA, nB = int(np.sum(col == 0)), int(np.sum(col == 1))
        S_pred = abs(nA - nB) / 2
        Us = [4.0] if L >= 12 else [0.5, 4.0, 20.0]
        for U in Us:
            Uval = U
            t0 = time.time()
            r = H.ground_state_spin(h, Uval, L, k=3, max_sz=S_pred + 1)
            passed = (abs(r["S_from_S2"] - S_pred) < 1e-6 and r["S_from_sector_energies"] == S_pred
                      and r["unique_up_to_2S+1"] and r["sector_scan_conclusive"])
            ok &= passed
            out.append({"graph": name, "sites": L, "A": nA, "B": nB, "U": U, "S_predicted": S_pred,
                        "S_from_S2": round(r["S_from_S2"], 10), "S_from_sector_energies": r["S_from_sector_energies"],
                        "S2": r["S2"], "E0": r["E0"], "gap_min_Sz_sector": r["gap_in_min_Sz_sector"],
                        "dim_min_Sz_sector": r["dim_min_Sz_sector"], "pass": bool(passed),
                        "seconds": round(time.time() - t0, 2)})
            print(f"[Lieb] {name:28s} L={L:2d} |A|={nA} |B|={nB} U={U:>5} "
                  f"S_pred={S_pred} S={r['S_from_S2']:.6f} gap={r['gap_in_min_Sz_sector']:.4g} {'PASS' if passed else 'FAIL'}",
                  flush=True)
    return out, ok


def run_site_dependent_u(quick: bool):
    """The survey states Theorem 1 for 'U_x > 0 for all x'. Check site-dependent U_x literally.
    Pinned counterexample on the star K_{1,3} (t = 1 on its 3 bonds), confirmed by an independent
    Jordan-Wigner Fock-space diagonalization; plus random U_x on the other test graphs."""
    star = H.adjacency(4, [(0, 1), (0, 2), (0, 3)])
    pinned = []
    for U in ([1.0, 0.5, 8.0, 8.0], [0.5, 0.5, 16.0, 16.0], [4.0, 4.0, 4.0, 4.0]):
        r = H.ground_state_spin(star, U, 4, k=3, max_sz=2)
        bf = H.brute_force_ground_spin(star, U, 4)
        pinned.append({"graph": "star_K1_3 (centre = site 0)", "U_x": U, "S_predicted_by_literal_statement": 1.0,
                       "S_ground": r["S_from_sector_energies"], "S_from_S2": round(r["S_from_S2"], 10),
                       "E0_Sz0": r["E0_by_Sz"][0.0], "E0_Sz1": r["E0_by_Sz"][1.0],
                       "singlet_minus_triplet": r["E0_by_Sz"][0.0] - r["E0_by_Sz"][1.0],
                       "brute_force_E0": bf[0], "brute_force_ground_degeneracy": bf[1],
                       "brute_force_S(S+1)_on_ground_space": bf[2]})
        print(f"[site-U] K1,3 U_x={U}: S={r['S_from_sector_energies']} (literal statement predicts 1); "
              f"brute force E0={bf[0]:.10f} deg={bf[1]} S(S+1)={bf[2]}", flush=True)
    rng = np.random.default_rng(99)
    survey = []
    for name, h in lieb_graphs(True):
        col = H.bipartition(h)
        L = h.shape[0]
        S_pred = abs(int(np.sum(col == 0)) - int(np.sum(col == 1))) / 2
        Uv = rng.uniform(0.5, 8.0, L)
        r = H.ground_state_spin(h, Uv, L, k=3, max_sz=S_pred + 1)
        survey.append({"graph": name, "U_x": [round(float(x), 6) for x in Uv], "S_predicted": S_pred,
                       "S_ground": r["S_from_sector_energies"], "agrees": r["S_from_sector_energies"] == S_pred})
    counter = pinned[0]["S_ground"] != 1.0 and pinned[0]["brute_force_S(S+1)_on_ground_space"] == [0.0]
    return {"pinned": pinned, "random_U_x": survey, "literal_site_dependent_statement_refuted": bool(counter)}


def nagaoka_graphs(quick: bool):
    rng = np.random.default_rng(7)
    g = [("plaquette_ring4", H.ring(4), True),
         ("square_torus_3x3", H.torus(3, 3), True),
         ("triangular_torus_3x3", H.triangular_torus(3, 3), True),
         ("ring6_1D", H.ring(6), False)]   # 1D: Tasaki's connectivity condition fails
    edges = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 3), (1, 4), (0, 5), (5, 6), (6, 0)]
    g.append(("random_graph7_random_positive_h", H.adjacency(7, edges, rng.uniform(0.3, 1.7, len(edges))), True))
    if not quick:
        g.append(("square_torus_3x4", H.torus(3, 4), True))
    return g


def run_nagaoka(quick: bool):
    """Survey Theorem 2 with K = -sum t c+c and t_xy <= 0, i.e. h = -t >= 0 here."""
    out, ok = [], True
    for name, adj, conn in nagaoka_graphs(quick):
        L = adj.shape[0]
        N = L - 1
        for sign in (+1.0, -1.0):
            h = sign * adj
            bip = H.bipartition(h) is not None
            t0 = time.time()
            r = H.ground_state_spin(h, np.inf, N, k=3)
            spinless = float(np.sort(np.linalg.eigvalsh(h))[:N].sum())  # eq. (3.10)
            e_full = r["E0_by_Sz"][N / 2]
            theorem_applies = sign > 0 or bip  # t_xy <= 0, or bipartite (sign can be gauged away)
            row = {"graph": name, "sites": L, "electrons": N, "h_sign": sign, "lieb_t_sign": -sign,
                   "bipartite": bip, "theorem2_hypotheses_hold": theorem_applies,
                   "S_from_S2": round(r["S_from_S2"], 10), "S_from_sector_energies": r["S_from_sector_energies"],
                   "E0": r["E0"], "E_fully_polarized_ED": e_full, "E_spinless_eq_3_10": spinless,
                   "gap_min_Sz_sector": r["gap_in_min_Sz_sector"], "E0_by_Sz": r["E0_by_Sz"],
                   "seconds": round(time.time() - t0, 2)}
            if theorem_applies:
                passed = (r["S_from_sector_energies"] == N / 2 and abs(e_full - spinless) < 1e-9
                          and abs(r["E0"] - spinless) < 1e-9 * max(1, abs(spinless)))
                if conn:
                    passed &= bool(r["unique_up_to_2S+1"] and abs(r["S_from_S2"] - N / 2) < 1e-6)
                row["pass"] = bool(passed)
                ok &= passed
            else:
                row["pass"] = None  # control: theorem says nothing
            out.append(row)
            print(f"[Nagaoka] {name:32s} h_sign={sign:+.0f} S={r['S_from_sector_energies']} "
                  f"(N/2={N / 2}) gap={r['gap_in_min_Sz_sector']:.3g} "
                  f"{'control' if row['pass'] is None else ('PASS' if row['pass'] else 'FAIL')}", flush=True)
    return out, ok


def run_lieb_wu(big: bool):
    Us = [2.0, 4.0, 8.0]
    Ls_by_U = {2.0: [6, 8, 10], 4.0: [6, 8, 10, 12] + ([14] if big else []), 8.0: [6, 8, 10]}
    exact = {U: LW.lieb_wu_energy(U, dps=30) for U in Us}
    rows, fits, ok = [], [], True
    for U in Us:
        e = []
        Ls = Ls_by_U[U]
        for L in Ls:
            twist = 1.0 if (L // 2) % 2 == 1 else -1.0  # closed shell: periodic for L=4n+2, antiperiodic for 4n
            t0 = time.time()
            sec = H.Sector(-H.ring(L, twist), U, L // 2, L // 2)
            w, V = sec.lowest(k=1)
            eL = float(w[0]) / L
            s2 = sec.s2(V[:, 0]) if L <= 12 else None
            e.append(eL)
            rows.append({"U": U, "L": L, "bc": "periodic" if twist > 0 else "antiperiodic", "E_per_site": eL,
                         "S2_ground": s2, "minus_lieb_wu": eL - float(exact[U]), "seconds": round(time.time() - t0, 2)})
            print(f"[1D] U={U} L={L:2d} E/L={eL:.10f}  E/L - LiebWu = {eL - float(exact[U]):+.3e}", flush=True)
        Ls_a, e_a = np.array(Ls, float), np.array(e)
        X = np.column_stack([np.ones_like(Ls_a), Ls_a ** -2, Ls_a ** -4])
        coef, *_ = np.linalg.lstsq(X, e_a, rcond=None)
        X2 = X[1:, :2]  # e_inf + a/L^2 on all but the smallest L
        coef2, *_ = np.linalg.lstsq(X2, e_a[1:], rcond=None)
        einf = float(coef[0])
        dev = einf - float(exact[U])
        spread = abs(float(coef[0]) - float(coef2[0]))
        tol = 5e-3 if U == 4.0 else 1e-2
        good = abs(dev) < tol
        ok &= good
        fits.append({"U": U, "lieb_wu_exact": mp.nstr(exact[U], 16), "fit": "E/L = e_inf + a/L^2 + b/L^4 over L=" + str(Ls),
                     "e_inf": einf, "a": float(coef[1]), "b": float(coef[2]), "e_inf_minus_exact": dev,
                     "alt_fit_e_inf(a/L^2 only, drop smallest L)": float(coef2[0]),
                     "fit_spread": spread, "tolerance": tol, "pass": bool(good)})
        print(f"[1D] U={U}: Lieb-Wu {mp.nstr(exact[U], 12)}  extrapolated {einf:.8f}  diff {dev:+.2e}", flush=True)
    return {"rows": rows, "extrapolation": fits}, ok


def run_two_hole(quick: bool):
    """Baseline for ARXP-30036-B1: U = +inf, N = |Lambda| - 2 (survey Sect. 3, 'obvious next question')."""
    out = []
    clusters = [("square_torus_3x3", H.torus(3, 3)), ("triangular_torus_3x3", H.triangular_torus(3, 3)),
                ("plaquette_ladder_2x4_torus", H.torus(4, 2))]
    if not quick:
        clusters.append(("square_torus_3x4", H.torus(3, 4)))
    for name, adj in clusters:
        L = adj.shape[0]
        N = L - 2
        for sign in (+1.0, -1.0):
            h = sign * adj
            t0 = time.time()
            r = H.ground_state_spin(h, np.inf, N, k=3)
            spinless = float(np.sort(np.linalg.eigvalsh(h))[:N].sum())
            out.append({"cluster": name, "sites": L, "electrons": N, "h_sign": sign, "lieb_t_sign": -sign,
                        "bipartite": H.bipartition(h) is not None,
                        "S_ground": r["S_from_sector_energies"], "S_from_S2_min_Sz": round(r["S_from_S2"], 10),
                        "S_max": N / 2, "E0": r["E0"], "E_S_max_eq_3_10": spinless,
                        "E0_by_Sz": r["E0_by_Sz"], "gap_min_Sz_sector": r["gap_in_min_Sz_sector"],
                        "seconds": round(time.time() - t0, 2)})
            print(f"[2-hole] {name:28s} h_sign={sign:+.0f} S={r['S_from_sector_energies']} of S_max={N / 2} "
                  f"E0={r['E0']:.10f} E(S_max)={spinless:.10f}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="skip the 12-site clusters (about 5 min)")
    ap.add_argument("--big", action="store_true", help="add the L=14 ring at U=4 (about 10 extra min, 3 GB RAM)")
    ap.add_argument("--out", default=str(pathlib.Path(__file__).with_name("results.json")))
    a = ap.parse_args()
    T0 = time.time()
    st = H.self_test()
    lwc = LW.checks()
    lw_ok = abs(lwc["E(U=0) + 4/pi"]) < 1e-8 and abs(lwc["E(U=200) * U / (-4 ln 2)"] - 1) < 1e-3
    u4 = LW.lieb_wu_energy(4, dps=40)
    print("self-test", st, lwc, "E_LW(U=4) =", mp.nstr(u4, 20), flush=True)
    lieb, lieb_ok = run_lieb(a.quick)
    nag, nag_ok = run_nagaoka(a.quick)
    siteu = run_site_dependent_u(a.quick)
    oned, oned_ok = run_lieb_wu(a.big)
    two = run_two_hole(a.quick)
    res = {
        "problem_id": "ARXP-30036",
        "source": "E.H. Lieb, 'The Hubbard Model: Some Rigorous Results and Open Problems', arXiv:cond-mat/9311033",
        "conventions": "H = sum h_xy c+_{x s} c_{y s} + sum U_x n_up n_dn; survey's t_xy = -h_xy; 1D: h = -1 on bonds (t = 1)",
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                        "mpmath": mp.__version__, "quick": a.quick, "big": a.big},
        "self_test": st,
        "lieb_wu_checks": {**lwc, "pass": bool(lw_ok)},
        "lieb_wu_E_per_site_U4": mp.nstr(u4, 20),
        "triage_value_U4": "-0.5737293679",
        "triage_value_agrees_to_1e-10": bool(abs(u4 - mp.mpf("-0.5737293679")) < 1e-10),
        "lieb_theorem_1": {"hypotheses": "connected bipartite, real t_xy, N = |Lambda| even, uniform U > 0",
                           "cases": lieb, "all_pass": bool(lieb_ok)},
        "lieb_theorem_1_site_dependent_U": siteu,
        "nagaoka_theorem_2": {"cases": nag, "all_pass": bool(nag_ok)},
        "one_dimension_vs_lieb_wu": {**oned, "all_pass": bool(oned_ok)},
        "benchmark_B1_two_hole_baseline": two,
        "runtime_seconds": round(time.time() - T0, 1),
    }
    all_ok = bool(st["passed"] and lw_ok and lieb_ok and nag_ok and oned_ok)
    res["all_rigorous_checks_pass"] = all_ok
    pathlib.Path(a.out).write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(f"done in {res['runtime_seconds']} s; all checks pass: {all_ok}; wrote {a.out}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
