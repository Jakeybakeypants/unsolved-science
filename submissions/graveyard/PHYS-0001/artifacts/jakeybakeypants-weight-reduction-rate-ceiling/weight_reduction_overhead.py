#!/usr/bin/env python3
"""PHYS-0001: qubit overhead of quantum weight reduction, checked on explicit codes.

Builds, as explicit GF(2) matrices,
  1. Hastings's X-reduced code (copying + gauging, arXiv:2102.10030, Section I),
  2. its thickening by l with a choice of heights (Section II; matrices as in
     arXiv:2402.05228, Eq. (12)),
for several input CSS codes, and checks against the closed formulas of proof.md:
  N1 = qX*N + |E_X| - n_X,  n_X1 = |E_X| + (qX-1)*N,  N2 = l*N1 + (l-1)*n_X1,
  commutation, K unchanged, w_X <= 3 and q_X <= 3 after step 1, w_X <= 5 after step 2,
  and the bounds K <= x, N1 >= 2N + x, N2 >= (6l-3)x of Theorem 1.
It also evaluates the size formulas of the reduced / targeted copying variants of
arXiv:2402.05228 (formulas only), counts the X checks met by each Z check of the
X-reduced code (the number of qubits coning adds per coned Z check before cellulation,
arXiv:2402.05228 Fig. 5(b)), and builds one classically weight-reduced hypergraph
product code [[65, 9]] of check weight 6, written as a payload for the repo verifier.

Deterministic, no random numbers. Runtime: about 1 s on one core.
Run from this folder:  python3 weight_reduction_overhead.py
"""
from __future__ import annotations

import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
spec = importlib.util.spec_from_file_location("phys0001_verify", ROOT / "verifiers/phys-0001-qldpc/verify.py")
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


# ---------- GF(2) helpers (rows as sets of column indices) ----------
def rank(rows: list[set[int]]) -> int:
    basis: dict[int, int] = {}
    r = 0
    for row in rows:
        v = 0
        for c in row:
            v |= 1 << c
        while v:
            lead = v.bit_length() - 1
            if lead in basis:
                v ^= basis[lead]
            else:
                basis[lead] = v
                r += 1
                break
    return r


def commute(hx: list[set[int]], hz: list[set[int]]) -> bool:
    return all(len(a & b) % 2 == 0 for a in hx for b in hz)


def stats(hx, hz, n):
    deg_x = [0] * n
    deg_z = [0] * n
    for r in hx:
        for c in r:
            deg_x[c] += 1
    for r in hz:
        for c in r:
            deg_z[c] += 1
    return {
        "N": n, "n_X": len(hx), "n_Z": len(hz),
        "K": n - rank(hx) - rank(hz),
        "w_X": max(map(len, hx)), "w_Z": max(map(len, hz)),
        "q_X": max(deg_x), "q_Z": max(deg_z),
        "commute": commute(hx, hz),
    }


def dense(rows, n):
    return [[1 if c in r else 0 for c in range(n)] for r in rows]


# ---------- Hastings X-reduction (copying + gauging) ----------
def x_reduce(hx: list[list[int]], hz: list[list[int]], n: int):
    """hx, hz: lists of sorted supports. Returns (HX, HZ, N1) as lists of sets."""
    deg = [0] * n
    for s in hx:
        for q in s:
            deg[q] += 1
    qx = max(deg)
    col = 0
    copy = {}                      # (q, j) -> column, j = 0..qx-1
    for q in range(n):
        for j in range(qx):
            copy[(q, j)] = col
            col += 1
    new = {}                       # [s, k] -> column, k = 0..d_s-2
    for si, s in enumerate(hx):
        for k in range(len(s) - 1):
            new[(si, k)] = col
            col += 1
    used = [0] * n                 # next free copy of qubit q
    HX: list[set[int]] = []
    pos = {}                       # (si, q) -> k, the chain check (s,k) holding a copy of q
    for q in range(n):             # link checks [q, j] = X(q,j) X(q,j+1)
        for j in range(qx - 1):
            HX.append({copy[(q, j)], copy[(q, j + 1)]})
    for si, s in enumerate(hx):    # chain checks (s, k), Eq. (1) of arXiv:2102.10030
        d = len(s)
        for k, q in enumerate(s):
            row = {copy[(q, used[q])]}
            used[q] += 1
            pos[(si, q)] = k
            if d > 1:
                if k > 0:
                    row.add(new[(si, k - 1)])
                if k < d - 1:
                    row.add(new[(si, k)])
            HX.append(row)
    HZ: list[set[int]] = []
    for z in hz:                   # S~ = prod_q Z~_q * G, Eqs. (2)-(3)
        zs = set(z)
        row = {copy[(q, j)] for q in z for j in range(qx)}
        for si, s in enumerate(hx):
            ks = sorted(pos[(si, q)] for q in s if q in zs)
            assert len(ks) % 2 == 0
            for a in range(0, len(ks), 2):
                for k in range(ks[a], ks[a + 1]):
                    row ^= {new[(si, k)]}
        HZ.append(row)
    return HX, HZ, col


# ---------- thickening + choosing heights ----------
def thicken(HX, HZ, n, l):
    """H~X = [HX (x) I_l | I (x) H_l^T]; H~Z = one row of HZ (x) I_l per Z check, plus
    [I_n (x) H_l | HX^T (x) I_{l-1}].  Columns: (q, h) -> q*l + h ; (s, e) -> n*l + s*(l-1) + e."""
    nx = len(HX)
    tot = n * l + nx * (l - 1)
    TX = []
    for si, s in enumerate(HX):
        for h in range(l):
            row = {q * l + h for q in s}
            if h > 0:
                row.add(n * l + si * (l - 1) + h - 1)
            if h < l - 1:
                row.add(n * l + si * (l - 1) + h)
            TX.append(row)
    TZ = []
    for zi, z in enumerate(HZ):
        h = zi % l                 # heights: round robin
        TZ.append({q * l + h for q in z})
    qsup: list[list[int]] = [[] for _ in range(n)]
    for si, s in enumerate(HX):
        for q in s:
            qsup[q].append(si)
    for q in range(n):
        for e in range(l - 1):
            row = {q * l + e, q * l + e + 1}
            for si in qsup[q]:
                row.add(n * l + si * (l - 1) + e)
            TZ.append(row)
    return TX, TZ, tot


# ---------- input codes ----------
def hamming(r):
    cols = list(range(1, 2 ** r))
    return [[i for i, c in enumerate(cols) if (c >> b) & 1] for b in range(r)], len(cols)


def bb72():
    l, m = 6, 6                    # [[72,12,6]]: A = x^3 + y + y^2, B = y^3 + x + x^2
    idx = lambda a, b: (a % l) * m + (b % m)
    A = [(3, 0), (0, 1), (0, 2)]
    B = [(0, 3), (1, 0), (2, 0)]
    hx, hz = [], []
    for a in range(l):
        for b in range(m):
            hx.append(sorted({idx(a + u, b + v) for u, v in A} | {l * m + idx(a + u, b + v) for u, v in B}))
            hz.append(sorted({idx(a - u, b - v) for u, v in B} | {l * m + idx(a - u, b - v) for u, v in A}))
    return hx, hz, 2 * l * m


def shor9():
    hz = [[0, 1], [1, 2], [3, 4], [4, 5], [6, 7], [7, 8]]
    hx = [[0, 1, 2, 3, 4, 5], [3, 4, 5, 6, 7, 8]]
    return hx, hz, 9


def inputs():
    out = {}
    for r in (3, 4, 5, 6):
        h, n = hamming(r)
        out[f"quantum Hamming [[{n},{n - 2 * r},3]]"] = (h, h, n)
    out["Shor [[9,1,3]]"] = shor9()
    out["bivariate bicycle [[72,12,6]]"] = bb72()
    return out


def variant_sizes(hx, n):
    """Size after copying + gauging for the variants of arXiv:2402.05228 (formulas only)."""
    deg = [0] * n
    for s in hx:
        for q in s:
            deg[q] += 1
    g = sum(max(len(s) - 3, 0) for s in hx)          # gauging, Eq. (10): w-3 new qubits and checks
    reduced = sum(max(d, 1) for d in deg)            # copy qubit i  q_i times
    targeted = sum(d - 2 if d > 3 else 1 for d in deg)   # targ q_X = 3
    return {
        "reduced_copying_then_gauging": {"N": reduced + g, "n_X": len(hx) + reduced - n + g},
        "targeted_copying_then_gauging": {"N": targeted + g, "n_X": len(hx) + targeted - n + g},
    }


def main():
    results = {"codes": {}}
    for name, (hx, hz, n) in inputs().items():
        sx = [set(r) for r in hx]
        sz = [set(r) for r in hz]
        s0 = stats(sx, sz, n)
        E = sum(len(r) for r in hx)
        HX, HZ, n1 = x_reduce(hx, hz, n)
        s1 = stats(HX, HZ, n1)
        pred_n1 = s0["q_X"] * n + E - len(hx)
        pred_nx1 = E + (s0["q_X"] - 1) * n
        entry = {
            "input": {**s0, "E_X": E, "rate": round(s0["K"] / n, 4)},
            "x_reduced": {**s1, "predicted_N": pred_n1, "predicted_n_X": pred_nx1,
                          "rate": round(s1["K"] / n1, 4), "N_over_input_N": round(n1 / n, 3)},
        }
        assert s0["commute"] and s1["commute"]
        assert n1 == pred_n1 and len(HX) == pred_nx1 and s1["K"] == s0["K"]
        assert s1["w_X"] <= 3 and s1["q_X"] <= 3
        # quantities of Theorem 1 in proof.md: x = qubits of X-degree >= 2 lying in no weight-1 X check
        deg = [0] * n
        for r in hx:
            for c in r:
                deg[c] += 1
        w1 = {r[0] for r in hx if len(r) == 1}
        x = sum(1 for q in range(n) if deg[q] >= 2 and q not in w1)
        entry["input"]["x_live_qubits"] = x
        assert s0["K"] <= x and n1 >= 2 * n + x and len(HX) >= 3 * x
        # X checks met by each Z check of the X-reduced code: qubits added by coning it
        met = [sum(1 for s in HX if s & z) for z in HZ]
        entry["x_reduced"]["coning_new_qubits_if_all_Z_checks_coned"] = sum(met)
        entry["x_reduced"]["rate_after_adding_those"] = round(s1["K"] / (n1 + sum(met)), 4)
        for l in (2, 3):
            if n1 * l > 4000 and l == 3:
                continue
            TX, TZ, n2 = thicken(HX, HZ, n1, l)
            s2 = stats(TX, TZ, n2)
            pred = l * n1 + (l - 1) * len(HX)
            assert s2["commute"] and n2 == pred and s2["K"] == s0["K"]
            assert s2["w_X"] <= 5 and n2 >= (6 * l - 3) * x and s2["K"] * (6 * l - 3) <= n2
            entry[f"thickened_l{l}"] = {**s2, "predicted_N": pred, "rate": round(s2["K"] / n2, 4),
                                        "N_over_input_N": round(n2 / n, 3),
                                        "ceiling_1_over_6l_minus_3": round(1 / (6 * l - 3), 4)}
        v = variant_sizes(hx, n)
        for key, val in v.items():
            val["rate_before_thickening_and_coning"] = round(s0["K"] / val["N"], 4)
            val["N_after_thickening_l2"] = 2 * val["N"] + val["n_X"]
            val["rate_after_thickening_l2"] = round(s0["K"] / val["N_after_thickening_l2"], 4)
        entry["variants_formulas_only"] = v
        results["codes"][name] = entry

    # classical (compressed) weight reduction + hypergraph product, arXiv:2402.05228 Section IV
    H = [[0, 1, 3, 4], [1, 3, 5], [2, 3, 4]]            # a [6,3,3] code, one row of weight 4
    Ht = [[0, 1, 6], [3, 4, 6], [1, 3, 5], [2, 3, 4]]    # weight-4 row split, one new bit (index 6)

    def hgp(h, n):
        m = len(h)
        cols = [[i for i, r in enumerate(h) if c in r] for c in range(n)]
        hx, hz = [], []
        for a in range(m):          # H_X = [H (x) I_n | I_m (x) H^T]
            for b in range(n):
                hx.append({c * n + b for c in h[a]} | {n * n + a * m + i for i in cols[b]})
        for a in range(n):          # H_Z = [I_n (x) H | H^T (x) I_m]
            for b in range(m):
                hz.append({a * n + c for c in h[b]} | {n * n + i * m + b for i in cols[a]})
        return hx, hz, n * n + m * m

    cl = {}
    for label, h, n in (("HGP of [6,3,3] parity checks (row weights 4,3,3)", H, 6),
                        ("HGP after compressed classical weight reduction", Ht, 7)):
        hx, hz, nq = hgp(h, n)
        st = stats(hx, hz, nq)
        st["rate"] = round(st["K"] / nq, 4)
        cl[label] = st
        if st["w_X"] <= 6 and st["w_Z"] <= 6:
            payload = {"name": "HGP of a compressed-weight-reduced [6,3,3] code, [[65,9]]",
                       "max_weight_limit": 6, "H_X": dense(hx, nq), "H_Z": dense(hz, nq)}
            (HERE / "wr_hgp_65_9_payload.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
            ok, rep = verifier.verify_css_code(payload)
            st["repo_verifier"] = {k: rep.get(k) for k in (
                "verified", "n_physical_qubits", "k_logical_qubits", "rate_k_over_n", "max_generator_weight",
                "max_qubit_degree", "distance_status", "distance", "distance_upper_bound", "meets_spec_targets")}
    assert cl["HGP after compressed classical weight reduction"]["K"] == 9
    results["classical_weight_reduction_hgp"] = cl
    (HERE / "results.json").write_text(json.dumps(results, indent=1) + "\n")
    for name, e in results["codes"].items():
        print(name, "| in rate", e["input"]["rate"], "| X-reduced", e["x_reduced"]["N"], e["x_reduced"]["rate"],
              "| l=2", e["thickened_l2"]["N"], e["thickened_l2"]["rate"])
    for k, v in cl.items():
        print(k, v)


if __name__ == "__main__":
    main()
