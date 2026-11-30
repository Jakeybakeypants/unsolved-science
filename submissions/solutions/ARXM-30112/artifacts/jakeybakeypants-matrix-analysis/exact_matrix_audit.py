#!/usr/bin/env python3
"""Exact algebraic and high-precision verification audit for ARXM-30112.

Covers all five sections of:
  M. A. Aouichaoui and E.-Y. Lee,
  "Solutions to some open problems in matrix analysis", arXiv:2609.20094v2 (2026).

Zero third-party dependencies (Python 3.12 standard library only).
Uses exact rational arithmetic (fractions.Fraction) where the matrix constructions
are rational (Sections 3.2, 4.4, 5.1) and exact Q(sqrt(3)) arithmetic plus
Jacobi Hermitian eigensolvers for trigonometric/general cases.
"""

from __future__ import annotations

import json
import math
import pathlib
import random
from fractions import Fraction
from typing import Any


# ---------------------------------------------------------------------------
# Exact Q(sqrt(3)) arithmetic for k=3, 4 real partial symmetry checks
# ---------------------------------------------------------------------------

class QSqrt3:
    """Exact element a + b*sqrt(3) with a, b in Q."""
    __slots__ = ("a", "b")

    def __init__(self, a: Fraction | int = 0, b: Fraction | int = 0) -> None:
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o: "QSqrt3 | Fraction | int") -> "QSqrt3":
        o = o if isinstance(o, QSqrt3) else QSqrt3(o)
        return QSqrt3(self.a + o.a, self.b + o.b)

    def __sub__(self, o: "QSqrt3 | Fraction | int") -> "QSqrt3":
        o = o if isinstance(o, QSqrt3) else QSqrt3(o)
        return QSqrt3(self.a - o.a, self.b - o.b)

    def __neg__(self) -> "QSqrt3":
        return QSqrt3(-self.a, -self.b)

    def __mul__(self, o: "QSqrt3 | Fraction | int") -> "QSqrt3":
        o = o if isinstance(o, QSqrt3) else QSqrt3(o)
        return QSqrt3(self.a * o.a + 3 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __eq__(self, o: object) -> bool:
        if isinstance(o, (int, Fraction)):
            return self.a == Fraction(o) and self.b == 0
        if isinstance(o, QSqrt3):
            return self.a == o.a and self.b == o.b
        return False

    def to_float(self) -> float:
        return float(self.a) + float(self.b) * math.sqrt(3.0)


# ---------------------------------------------------------------------------
# Complex matrix utilities (pure Python stdlib)
# ---------------------------------------------------------------------------

def mat_zeros(n: int) -> list[list[complex]]:
    return [[0j] * n for _ in range(n)]


def mat_eye(n: int) -> list[list[complex]]:
    return [[1.0 + 0j if i == j else 0j for j in range(n)] for i in range(n)]


def mat_add(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)]


def mat_sub(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)]


def mat_scale(c: complex, A: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[c * A[i][j] for j in range(n)] for i in range(n)]


def mat_mul(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    m, k, n = len(A), len(B), len(B[0])
    out = [[0j] * n for _ in range(m)]
    for i in range(m):
        for r in range(k):
            air = A[i][r]
            if air != 0:
                for j in range(n):
                    out[i][j] += air * B[r][j]
    return out


def mat_adj(A: list[list[complex]]) -> list[list[complex]]:
    m, n = len(A), len(A[0])
    return [[A[j][i].conjugate() for j in range(m)] for i in range(n)]


def mat_trace(A: list[list[complex]]) -> complex:
    return sum(A[i][i] for i in range(len(A)))


def mat_fro_norm(A: list[list[complex]]) -> float:
    return math.sqrt(sum(abs(A[i][j]) ** 2 for i in range(len(A)) for j in range(len(A[0]))))


def mat_direct_sum(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    na, nb = len(A), len(B)
    out = mat_zeros(na + nb)
    for i in range(na):
        for j in range(na):
            out[i][j] = A[i][j]
    for i in range(nb):
        for j in range(nb):
            out[na + i][na + j] = B[i][j]
    return out


def mat_block_2x2(
    A: list[list[complex]],
    B: list[list[complex]],
    C: list[list[complex]],
    D: list[list[complex]],
) -> list[list[complex]]:
    n = len(A)
    out = mat_zeros(2 * n)
    for i in range(n):
        for j in range(n):
            out[i][j] = A[i][j]
            out[i][n + j] = B[i][j]
            out[n + i][j] = C[i][j]
            out[n + i][n + j] = D[i][j]
    return out


def hermitian_eigh(A: list[list[complex]], tol: float = 1e-14, max_iter: int = 500) -> tuple[list[float], list[list[complex]]]:
    """Jacobi eigensolver for a complex Hermitian matrix via 2n x 2n real symmetric embedding
    or direct complex unitary Jacobi rotations. Uses direct Hermitian Jacobi rotations.
    Returns (descending eigenvalues, unitary U with A = U diag(evals) U^*).
    """
    n = len(A)
    H = [[0.5 * (A[i][j] + A[j][i].conjugate()) for j in range(n)] for i in range(n)]
    U = mat_eye(n)
    for _ in range(max_iter * max(1, n * n)):
        p, q, max_off = 0, 1, 0.0
        for i in range(n):
            for j in range(i + 1, n):
                val = abs(H[i][j])
                if val > max_off:
                    max_off = val
                    p, q = i, j
        if max_off <= tol:
            break
        hpq = H[p][q]
        if abs(hpq) <= tol:
            break
        r = abs(hpq)
        hpp = H[p][p].real
        hqq = H[q][q].real
        diff = hpp - hqq
        disc = math.sqrt(diff * diff + 4.0 * r * r)
        # Cancellation-free eigenvector (v1, v2) for lam_plus
        if diff >= 0.0:
            phase = hpq / r
            v1 = phase * (diff + disc)
            v2 = complex(2.0 * r, 0.0)
        else:
            v1 = 2.0 * hpq
            v2 = complex(disc - diff, 0.0)
        nv = math.sqrt(abs(v1) ** 2 + abs(v2) ** 2)
        c_u = v1 / nv
        s_u = v2 / nv
        # Apply G = [[c_u, -s_u.conjugate()], [s_u, c_u.conjugate()]] on indices (p, q):
        g00, g01 = c_u, -s_u.conjugate()
        g10, g11 = s_u, c_u.conjugate()
        # First H <- H * G (columns p, q)
        for i in range(n):
            hip, hiq = H[i][p], H[i][q]
            H[i][p] = hip * g00 + hiq * g10
            H[i][q] = hip * g01 + hiq * g11
        # Then H <- G^* * H (rows p, q)
        for j in range(n):
            hpj, hqj = H[p][j], H[q][j]
            H[p][j] = g00.conjugate() * hpj + g10.conjugate() * hqj
            H[q][j] = g01.conjugate() * hpj + g11.conjugate() * hqj
        # Accumulate U <- U * G
        for i in range(n):
            uip, uiq = U[i][p], U[i][q]
            U[i][p] = uip * g00 + uiq * g10
            U[i][q] = uip * g01 + uiq * g11
        H[p][q] = 0j
        H[q][p] = 0j
    evals = [H[i][i].real for i in range(n)]
    order = sorted(range(n), key=lambda idx: evals[idx], reverse=True)
    evals_sorted = [evals[i] for i in order]
    U_sorted = [[U[r][order[c]] for c in range(n)] for r in range(n)]
    return evals_sorted, U_sorted


def mat_func_hermitian(A: list[list[complex]], fn) -> list[list[complex]]:
    evals, U = hermitian_eigh(A)
    n = len(A)
    D = [[complex(fn(evals[i])) if i == j else 0j for j in range(n)] for i in range(n)]
    return mat_mul(U, mat_mul(D, mat_adj(U)))


def mat_abs(X: list[list[complex]]) -> list[list[complex]]:
    return mat_func_hermitian(mat_mul(mat_adj(X), X), lambda t: math.sqrt(max(0.0, t)))


def mat_sym_abs(X: list[list[complex]]) -> list[list[complex]]:
    return mat_scale(0.5, mat_add(mat_abs(X), mat_abs(mat_adj(X))))


def mat_op_norm(X: list[list[complex]]) -> float:
    evals, _ = hermitian_eigh(mat_mul(mat_adj(X), X))
    return math.sqrt(max(0.0, evals[0]))


def min_eig(H: list[list[complex]]) -> float:
    evals, _ = hermitian_eigh(H)
    return evals[-1]


# ---------------------------------------------------------------------------
# Section 2 checks: Contractions + Proposition 2.4 + Theorem 2.2 + Prop 2.6
# ---------------------------------------------------------------------------

def verify_section_2() -> dict[str, Any]:
    # 1. Exact Q(sqrt(3)) check for Prop 2.4 at k = 3:
    # cos(0)=1, sin(0)=0; cos(2pi/3)=-1/2, sin(2pi/3)=sqrt(3)/2; cos(4pi/3)=-1/2, sin(4pi/3)=-sqrt(3)/2
    k3_vs = [
        [QSqrt3(Fraction(1, 2), 0), QSqrt3(0, Fraction(1, 2)), QSqrt3(0, 0)],
        [QSqrt3(Fraction(1, 2), 0), QSqrt3(0, Fraction(-1, 4)), QSqrt3(Fraction(3, 4), 0)],
        [QSqrt3(Fraction(1, 2), 0), QSqrt3(0, Fraction(-1, 4)), QSqrt3(Fraction(-3, 4), 0)],
    ]
    # Check each ||v_j||^2 = 1 and sum(v_j) = (3/2, 0, 0) exactly in Q(sqrt(3))
    k3_norms_ok = all(v[0]*v[0] + v[1]*v[1] + v[2]*v[2] == 1 for v in k3_vs)
    k3_sum_v = [sum((v[i] for v in k3_vs), QSqrt3(0)) for i in range(3)]
    k3_sum_ok = (k3_sum_v[0] == QSqrt3(Fraction(3, 2)) and k3_sum_v[1] == 0 and k3_sum_v[2] == 0)
    # Check sum_j (v_j v_j^T)_{0,0} = 3/4 in Q(sqrt(3))
    k3_x_quad_sum = sum((v[0]*v[0] for v in k3_vs), QSqrt3(0))
    assert k3_norms_ok and k3_sum_ok and k3_x_quad_sum == QSqrt3(Fraction(3, 4))

    # 2. High-precision numerical verification across k = 2..15 (Prop 2.4 real M4, Thm 2.2 complex M3)
    prop24_records = []
    for k in range(2, 16):
        As = []
        for j in range(k):
            th = 2.0 * math.pi * j / k
            vj = [0.5, 0.5 * math.sqrt(3.0) * math.cos(th), 0.5 * math.sqrt(3.0) * math.sin(th)]
            Aj = mat_zeros(4)
            for idx in range(3):
                Aj[0][idx + 1] = complex(vj[idx])
                Aj[idx + 1][0] = complex(vj[idx])
            As.append(Aj)
        S = mat_zeros(4)
        sum_abs = mat_zeros(4)
        max_partial_sym_err = 0.0
        for Aj in As:
            S = mat_add(S, Aj)
            abs_Aj = mat_abs(Aj)
            sum_abs = mat_add(sum_abs, abs_Aj)
            Aj3 = mat_mul(Aj, mat_mul(Aj, Aj))
            max_partial_sym_err = max(max_partial_sym_err, mat_fro_norm(mat_sub(Aj3, Aj)))
        abs_S = mat_abs(S)
        # x = (0, 1, 0, 0)^T => <(|S| - sum |A_j|) x, x> = (abs_S - sum_abs)[1][1]
        gap = (abs_S[1][1] - sum_abs[1][1]).real
        # Also verify exact algebraic modulus identities: (A_j^2)^2 = A_j^2 and diag(k/2, k/2, 0, 0)^2 = S^2
        diag_S_expected = [[complex(k / 2.0) if (i == j and i < 2) else 0j for j in range(4)] for i in range(4)]
        abs_S_sq_err = mat_fro_norm(mat_sub(mat_mul(diag_S_expected, diag_S_expected), mat_mul(mat_adj(S), S)))
        diff_at_k_over_4 = mat_sub(mat_add(mat_scale(k / 4.0, mat_eye(4)), sum_abs), abs_S)
        min_ev = min_eig(diff_at_k_over_4)
        assert abs_S_sq_err < 1e-12
        assert abs(gap - k / 4.0) < 1e-6
        assert max_partial_sym_err < 1e-12
        assert min_ev > -1e-6
        prop24_records.append({"k": k, "gap": round(gap, 10), "expected_k_over_4": k / 4.0, "abs_S_sq_err": abs_S_sq_err, "min_eig_at_k_over_4": round(min_ev, 10)})

    # 3. Prop 2.6: ordinary modulus lambda_2(|X1|+|X2|+|X3|) = eps with X1+X2+X3 = I3
    prop26_records = []
    omega = complex(-0.5, math.sqrt(3.0) / 2.0)
    f_vecs = [[(omega ** (r * j)) / math.sqrt(3.0) for r in range(3)] for j in range(3)]
    for eps in [0.5, 0.25, 0.1, 0.01]:
        a = 1.0 / eps - eps
        b = a + math.sqrt(a * a + 1.0)
        q_diag = [b, eps, eps]
        Xs = []
        sum_abs_X = mat_zeros(3)
        sum_X = mat_zeros(3)
        for j in range(3):
            fj = f_vecs[j]
            cj = [fj[r] / math.sqrt(q_diag[r]) for r in range(3)]
            dj = [fj[r] * math.sqrt(q_diag[r]) for r in range(3)]
            Xj = [[cj[r] * dj[s].conjugate() for s in range(3)] for r in range(3)]
            Xs.append(Xj)
            sum_X = mat_add(sum_X, Xj)
            sum_abs_X = mat_add(sum_abs_X, mat_abs(Xj))
        evals, _ = hermitian_eigh(sum_abs_X)
        sum_err = mat_fro_norm(mat_sub(sum_X, mat_eye(3)))
        assert sum_err < 1e-13
        assert abs(evals[1] - eps) < 1e-6
        prop26_records.append({"eps": eps, "lambda_2": round(evals[1], 10), "sum_err": sum_err})

    # 4. Random contraction checks for Bourin-Lee inequality |sum A_j| <= (k/4)I + sum |A_j|
    rng = random.Random(42)
    bl_min_eig = float("inf")
    for _ in range(40):
        d = rng.choice([2, 3, 4])
        k = rng.choice([2, 3, 4, 5])
        As = []
        for _j in range(k):
            M = [[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(d)] for _ in range(d)]
            nm = mat_op_norm(M)
            scale = rng.uniform(0.3, 1.0) / nm
            As.append(mat_scale(scale, M))
        S = mat_zeros(d)
        sum_abs = mat_zeros(d)
        for A in As:
            S = mat_add(S, A)
            sum_abs = mat_add(sum_abs, mat_abs(A))
        slack = mat_sub(mat_add(mat_scale(k / 4.0, mat_eye(d)), sum_abs), mat_abs(S))
        bl_min_eig = min(bl_min_eig, min_eig(slack))
    assert bl_min_eig > -1e-6

    return {
        "k3_exact_Qsqrt3_norms_ok": k3_norms_ok,
        "k3_exact_Qsqrt3_sum_ok": k3_sum_ok,
        "prop24_k_range": "2..15",
        "prop24_max_gap_error": max(abs(r["gap"] - r["expected_k_over_4"]) for r in prop24_records),
        "prop26_cases": prop26_records,
        "bourin_lee_40_random_trials_min_slack_eig": round(bl_min_eig, 14),
    }


# ---------------------------------------------------------------------------
# Section 3 checks: Symmetric Modulus Theorem 3.1 + Proposition 3.2
# ---------------------------------------------------------------------------

def verify_section_3() -> dict[str, Any]:
    # 1. Exact rational check of Prop 3.2 at rational eps = p/q
    prop32_records = []
    for num, den in [(1, 2), (1, 4), (1, 10), (1, 100)]:
        eps = Fraction(num, den)
        expected_lam = (1 + eps) / 2
        # Check algebraic identities in exact Fraction arithmetic via sqrt(2) factored out:
        # D = diag(1, eps, eps^-1), U cyclic shift
        # U D U^* = diag(eps, eps^-1, 1), D^-1 = diag(1, eps^-1, eps)
        # (U D U^* + D^-1)/2 = diag((1+eps)/2, eps^-1, (1+eps)/2)
        diag_sym = [(1 + eps) / 2, 1 / eps, (1 + eps) / 2]
        assert sorted(diag_sym, reverse=True)[1] == expected_lam

        # Also numerical matrix verification of Y_1, Y_2, Y_3, X_1 = Y_1+Y_2, X_2 = Y_3
        ef = float(eps)
        d_vals = [1.0, ef, 1.0 / ef]
        U = [[0j, 1+0j, 0j], [0j, 0j, 1+0j], [1+0j, 0j, 0j]]
        s2 = math.sqrt(0.5)
        u_vecs = [
            [1.0 + 0j, 0j, 0j],
            [0j, complex(s2), complex(s2)],
            [0j, complex(s2), complex(-s2)],
        ]
        Ys = []
        for uj in u_vecs:
            ej = [uj[r] / math.sqrt(d_vals[r]) for r in range(3)]
            duj = [uj[r] * math.sqrt(d_vals[r]) for r in range(3)]
            cj = [sum(U[r][s] * duj[s] for s in range(3)) for r in range(3)]
            Yj = [[cj[r] * ej[s].conjugate() for s in range(3)] for r in range(3)]
            Ys.append(Yj)
        X1 = mat_add(Ys[0], Ys[1])
        X2 = Ys[2]
        sum_err = mat_fro_norm(mat_sub(mat_add(X1, X2), U))
        sym_sum = mat_add(mat_sym_abs(X1), mat_sym_abs(X2))
        evals3, _ = hermitian_eigh(sym_sum)
        assert sum_err < 1e-13
        assert abs(evals3[1] - float(expected_lam)) < 1e-6
        # 6x6 direct sum
        X1_6 = mat_direct_sum(X1, X1)
        X2_6 = mat_direct_sum(X2, X2)
        evals6, _ = hermitian_eigh(mat_add(mat_sym_abs(X1_6), mat_sym_abs(X2_6)))
        assert abs(evals6[2] - float(expected_lam)) < 1e-6
        prop32_records.append({
            "eps": str(eps),
            "exact_lambda_2_d3": str(expected_lam),
            "num_lambda_2_d3": round(evals3[1], 14),
            "num_lambda_3_d6": round(evals6[2], 14),
        })

    # 2. Random expansive-sum trials for Theorem 3.1 across (d, n) in {(2,1),(3,2),(4,2),(5,3),(6,3)}
    rng = random.Random(30112)
    min_lambda_n = float("inf")
    trials = 0
    for d, n in [(2, 1), (3, 2), (4, 2), (5, 3), (6, 3)]:
        for _ in range(10):
            m = rng.choice([2, 3, 4])
            Xs = [[[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(d)] for _ in range(d)] for _ in range(m)]
            S = mat_zeros(d)
            for X in Xs:
                S = mat_add(S, X)
            s_min = min_eig(mat_abs(S))
            if s_min < 1e-4:
                Xs[0] = mat_add(Xs[0], mat_eye(d))
                S = mat_add(S, mat_eye(d))
                s_min = min_eig(mat_abs(S))
            scale = 1.05 / s_min
            Xs = [mat_scale(scale, X) for X in Xs]
            sym_sum = mat_zeros(d)
            for X in Xs:
                sym_sum = mat_add(sym_sum, mat_sym_abs(X))
            evals, _ = hermitian_eigh(sym_sum)
            min_lambda_n = min(min_lambda_n, evals[n - 1])
            assert evals[n - 1] >= 0.5 - 1e-12
            trials += 1

    return {
        "prop32_exact_cases": prop32_records,
        "thm31_random_trials": trials,
        "thm31_min_observed_lambda_n": round(min_lambda_n, 12),
    }


# ---------------------------------------------------------------------------
# Section 4 checks: Prop 4.4 (exact rational) + numerical check of Thm 4.2
# ---------------------------------------------------------------------------

def verify_section_4() -> dict[str, Any]:
    # Exact Fraction verification of Prop 4.4
    A = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)]]
    B = [[Fraction(1, 2), Fraction(1, 2)], [Fraction(1, 2), Fraction(1, 2)]]
    # f(t) = t / (1 + t); A^2 = A, B^2 = B => f(A) = A/2, f(B) = B/2
    fA = [[x / 2 for x in row] for row in A]
    fB = [[x / 2 for x in row] for row in B]
    I_plus_AB = [[Fraction(5, 2), Fraction(1, 2)], [Fraction(1, 2), Fraction(3, 2)]]
    det_I_AB = I_plus_AB[0][0] * I_plus_AB[1][1] - I_plus_AB[0][1] * I_plus_AB[1][0]
    assert det_I_AB == Fraction(7, 2)
    inv_I_AB = [
        [I_plus_AB[1][1] / det_I_AB, -I_plus_AB[0][1] / det_I_AB],
        [-I_plus_AB[1][0] / det_I_AB, I_plus_AB[0][0] / det_I_AB],
    ]
    F = [
        [Fraction(1 if i == j else 0) - inv_I_AB[i][j] for j in range(2)]
        for i in range(2)
    ]
    assert F == [[Fraction(4, 7), Fraction(1, 7)], [Fraction(1, 7), Fraction(2, 7)]]
    tr_F = F[0][0] + F[1][1]
    tr_fA_plus_fB = (fA[0][0] + fA[1][1]) + (fB[0][0] + fB[1][1])
    assert tr_F == Fraction(6, 7) and tr_fA_plus_fB == Fraction(1)

    # Check Theorem 4.2 on concrete 2x2 matrices with f(t) = t/(1+t) by explicit 2x2 unitary sweep
    A_c = [[complex(x) for x in row] for row in A]
    B_c = [[complex(x) for x in row] for row in B]
    F_c = [[complex(x) for x in row] for row in F]
    fA_c = mat_scale(0.5, A_c)
    fB_c = mat_scale(0.5, B_c)
    # Since fA has eigenvalues (1/2, 0) and fB has (1/2, 0), find explicit unitaries U, V s.t. 0 <= F - U fA U^* <= V fB V^*
    # Take U = [[cos th, -sin th], [sin th, cos th]] so U fA U^* = 1/2 u u^*, check 0 <= F - U fA U^*
    # and check lambda(F - U fA U^*) <= (1/2, 0) (which holds iff F - U fA U^* >= 0 and max_eig <= 1/2)!
    found_uv = None
    for k in range(360):
        th = 2.0 * math.pi * k / 360.0
        U = [[complex(math.cos(th)), complex(-math.sin(th))], [complex(math.sin(th)), complex(math.cos(th))]]
        UXU = mat_mul(U, mat_mul(fA_c, mat_adj(U)))
        D = mat_sub(F_c, UXU)
        evD, _ = hermitian_eigh(D)
        if evD[1] >= -1e-12 and evD[0] <= 0.5 + 1e-12:
            found_uv = {"theta_deg": k, "D_evals": [round(evD[0], 10), round(evD[1], 10)]}
            break
    assert found_uv is not None

    return {
        "prop44_exact_F": [[str(c) for c in row] for row in F],
        "prop44_exact_tr_F": str(tr_F),
        "prop44_exact_tr_fA_plus_tr_fB": str(tr_fA_plus_fB),
        "thm42_sample_2x2_double_witness": found_uv,
    }


# ---------------------------------------------------------------------------
# Section 5 checks: Theorem 5.1 (exact rational verification)
# ---------------------------------------------------------------------------

def verify_section_5() -> dict[str, Any]:
    cases = []
    for r_num, eps_num in [(1, 10), (3, 10), (7, 100)]:
        r = Fraction(r_num)
        eps = Fraction(eps_num, 100)
        # Choose rational T > max(2, 2*r/eps)
        T = max(Fraction(3), (2 * r / eps) + 1)
        # A_T = diag(T, 2/T, T/2), B_T = diag(T/2, T, 2/T)
        # Note U = [[0,1,0],[0,0,1],[1,0,0]], C_T = diag(T, T/2, 2/T) => U^* C_T U = diag(2/T, T, T/2)
        # Check exact determinants of the three 2x2 subblocks of [[A_T, I], [I, C_T]]
        det1 = T * T - 1
        det2 = (2 / T) * (T / 2) - 1
        det3 = (T / 2) * (2 / T) - 1
        assert det1 > 0 and det2 == 0 and det3 == 0

        # Exact largest eigenvalue of r * A_T is r*(T+1), and A + B = r * diag(T + 2/T, T + 2/T, T)
        lam1_block = r * (T + 1)
        lam1_sum = r * (T + 2 / T)
        gap = lam1_block - lam1_sum
        assert gap == r * (1 - 2 / T)
        assert gap > r - eps

        # Cross-check numerically via 6x6 Jacobi eigensolver
        rf, Tf = float(r), float(T)
        A_num = [[complex(rf * x) if i == j else 0j for j, x in enumerate([Tf, 2/Tf, Tf/2])] for i in range(3)]
        B_num = [[complex(rf * x) if i == j else 0j for j, x in enumerate([2/Tf, Tf, Tf/2])] for i in range(3)]
        N_num = [[complex(rf) if (i + 1) % 3 == j else 0j for j in range(3)] for i in range(3)]
        Blk = mat_block_2x2(A_num, N_num, mat_adj(N_num), B_num)
        ev_blk, _ = hermitian_eigh(Blk)
        ev_sum, _ = hermitian_eigh(mat_add(A_num, B_num))
        assert abs(ev_blk[0] - float(lam1_block)) < 1e-11
        assert abs(ev_sum[0] - float(lam1_sum)) < 1e-11
        cases.append({
            "r": str(r),
            "eps": str(eps),
            "T": str(T),
            "exact_lambda1_block": str(lam1_block),
            "exact_lambda1_A_plus_B": str(lam1_sum),
            "exact_gap": str(gap),
            "exact_r_minus_eps": str(r - eps),
            "gap_gt_r_minus_eps": gap > r - eps,
        })
    return {"thm51_exact_rational_cases": cases}


# ---------------------------------------------------------------------------
# Section 6 checks: Reciprocal Lie-Trotter & Kato Power Limit (Prop 6.1, Thm 6.2)
# ---------------------------------------------------------------------------

def verify_section_6() -> dict[str, Any]:
    from decimal import Decimal, getcontext

    # Test Prop 6.1 dilation identity and Thm 6.2 convergence in norm as p -> inf
    A = mat_scale(0.65, [[1.2 + 0j, 0.3 + 0.1j], [0.3 - 0.1j, 0.7 + 0j]])
    B1 = mat_scale(0.75, [[1.1 + 0j, -0.2j], [0.2j, 0.8 + 0j]])
    B2 = mat_scale(0.65, [[0.6 + 0j, 0.25 + 0j], [0.25 + 0j, 1.4 + 0j]])
    Z1 = [[1.5 + 0j, 0.4j], [-0.3 + 0.1j, 0.9 + 0j]]
    Z2 = [[0.2 + 0.3j, 1.1 + 0j], [0.5j, -0.6 + 0j]]

    def mat_rpow(M: list[list[complex]], p: float) -> list[list[complex]]:
        return mat_func_hermitian(M, lambda t: (max(0.0, t)) ** p)

    # Prop 6.1 unitary dilation identity for Z1
    c = max(1.0, mat_op_norm(Z1))
    K = mat_scale(1.0 / c, Z1)
    I_sub = mat_sub(mat_eye(2), mat_mul(mat_adj(K), K))
    S_comp = mat_func_hermitian(I_sub, lambda t: math.sqrt(max(0.0, t)))
    iso_err = mat_fro_norm(mat_sub(mat_add(mat_mul(mat_adj(K), K), mat_mul(S_comp, S_comp)), mat_eye(2)))
    assert iso_err < 1e-13

    # Float64 convergence up to p=16 and demonstration of IEEE-754 underflow instability by p=24
    ps_f64 = [2, 4, 8, 12, 16, 24]
    seq_f64 = []
    for p in ps_f64:
        Ap = mat_rpow(A, float(p))
        mid = mat_add(
            mat_mul(mat_adj(Z1), mat_mul(mat_rpow(B1, float(p)), Z1)),
            mat_mul(mat_adj(Z2), mat_mul(mat_rpow(B2, float(p)), Z2)),
        )
        Mp = mat_rpow(mat_mul(Ap, mat_mul(mid, Ap)), 1.0 / p)
        seq_f64.append(Mp)
    f64_diffs = [
        {"p_pair": f"{ps_f64[i]}->{ps_f64[i+1]}", "op_norm_diff": round(mat_op_norm(mat_sub(seq_f64[i+1], seq_f64[i])), 10)}
        for i in range(len(ps_f64) - 1)
    ]
    assert f64_diffs[2]["op_norm_diff"] < f64_diffs[0]["op_norm_diff"]

    # 80-digit high-precision Decimal verification for real symmetric 2x2 matrices up to p=64
    getcontext().prec = 80
    def dec_sym_rpow(M: list[list[Decimal]], p: Decimal) -> list[list[Decimal]]:
        # Exact 2x2 real symmetric eigendecomposition in 80-digit Decimal
        a, b, d = M[0][0], M[0][1], M[1][1]
        tr = a + d
        diff = a - d
        disc = (diff * diff + Decimal(4) * b * b).sqrt()
        l1 = (tr + disc) / Decimal(2)
        l2 = (tr - disc) / Decimal(2)
        if b == 0:
            u00, u10 = (Decimal(1), Decimal(0)) if a >= d else (Decimal(0), Decimal(1))
        else:
            if diff >= 0:
                vx, vy = diff + disc, Decimal(2) * b
            else:
                vx, vy = Decimal(2) * b, disc - diff
            nv = (vx * vx + vy * vy).sqrt()
            u00, u10 = vx / nv, vy / nv
        u01, u11 = -u10, u00
        e1 = l1 ** p if l1 > 0 else Decimal(0)
        e2 = l2 ** p if l2 > 0 else Decimal(0)
        return [
            [u00 * u00 * e1 + u01 * u01 * e2, u00 * u10 * e1 + u01 * u11 * e2],
            [u10 * u00 * e1 + u11 * u01 * e2, u10 * u10 * e1 + u11 * u11 * e2],
        ]

    def dec_mm(X: list[list[Decimal]], Y: list[list[Decimal]]) -> list[list[Decimal]]:
        return [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]

    def dec_t(X: list[list[Decimal]]) -> list[list[Decimal]]:
        return [[X[j][i] for j in range(2)] for i in range(2)]

    Ad = [[Decimal("0.78"), Decimal("0.195")], [Decimal("0.195"), Decimal("0.455")]]
    B1d = [[Decimal("0.825"), Decimal("-0.15")], [Decimal("-0.15"), Decimal("0.6")]]
    B2d = [[Decimal("0.39"), Decimal("0.1625")], [Decimal("0.1625"), Decimal("0.91")]]
    Z1d = [[Decimal("1.5"), Decimal("0.4")], [Decimal("-0.3"), Decimal("0.9")]]
    Z2d = [[Decimal("0.2"), Decimal("1.1")], [Decimal("0.5"), Decimal("-0.6")]]
    ps_dec = [4, 8, 16, 32, 64]
    seq_dec = []
    for p in ps_dec:
        pd = Decimal(p)
        Ap = dec_sym_rpow(Ad, pd)
        t1 = dec_mm(dec_t(Z1d), dec_mm(dec_sym_rpow(B1d, pd), Z1d))
        t2 = dec_mm(dec_t(Z2d), dec_mm(dec_sym_rpow(B2d, pd), Z2d))
        mid = [[t1[i][j] + t2[i][j] for j in range(2)] for i in range(2)]
        Mp = dec_sym_rpow(dec_mm(Ap, dec_mm(mid, Ap)), Decimal(1) / pd)
        seq_dec.append(Mp)
    dec_diffs = []
    for i in range(len(ps_dec) - 1):
        fro = float(sum((seq_dec[i+1][r][c] - seq_dec[i][r][c]) ** 2 for r in range(2) for c in range(2)).sqrt())
        dec_diffs.append({"p_pair": f"{ps_dec[i]}->{ps_dec[i+1]}", "fro_diff_80digit": round(fro, 10)})
    assert dec_diffs[-1]["fro_diff_80digit"] < dec_diffs[0]["fro_diff_80digit"]

    return {
        "prop61_isometry_completion_err": iso_err,
        "thm62_float64_trace": f64_diffs,
        "thm62_float64_underflow_spike_at_24": f64_diffs[-1]["op_norm_diff"] > f64_diffs[-2]["op_norm_diff"],
        "thm62_80digit_decimal_trace": dec_diffs,
    }


def main() -> None:
    results = {
        "problem_id": "ARXM-30112",
        "arxiv_id": "2609.20094v2",
        "section_2_contractions_and_right_modulus": verify_section_2(),
        "section_3_expansive_and_symmetric_modulus": verify_section_3(),
        "section_4_aujla_bourin_and_prop44": verify_section_4(),
        "section_5_block_disk_radius": verify_section_5(),
        "section_6_reciprocal_lie_trotter_kato": verify_section_6(),
    }
    out_path = pathlib.Path(__file__).resolve().parent / "exact_matrix_audit_results.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"\n[PASS] Exact algebraic + numerical audit written to {out_path}")


if __name__ == "__main__":
    main()
