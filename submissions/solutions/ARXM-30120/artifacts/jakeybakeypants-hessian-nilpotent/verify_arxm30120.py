#!/usr/bin/env python3
"""Exact algebraic and power-series verification for ARXM-30120.

Independently verifies (over Q[i], zero floating-point approximation):
1. Open Problem 4.8(a) formal power series counterexample (n = 3):
     u = (z1 - i*z2) + z3^2 / (1 + z1 + i*z2),   P = u^3.
   - o(P) >= 3, hence (Hes P)(0) = 0;
   - <grad P, grad P> = 0;
   - F(G(z)) = z and G(F(z)) = z where F(z) = z - grad P(z), G(z) = z + grad P(z);
   - Tr(Hes P) = Delta P = 6 * u^2 / (1 + z1 + i*z2) != 0 (coeff of z3^4 is 6).
2. Open Problem 5.2 HN formal power series VC counterexample (n = 4):
     P = z3 * (z1 + i*z2)^2 + sum_{k >= 3} (z3 + i*z4)^k.
   - Non-polynomial: coeff of z3^k is 1 for all k >= 3;
   - o(P) >= 3;
   - (Hes P)^4 = 0 identically;
   - Delta^m(P^m) = 0 for all tested m >= 1;
   - Delta^m(P^{m+1}) = 2^m * (m+1)! * psi^(m)(z3 + i*z4) * (z1 + i*z2)^{2m} != 0 for m >= 2,
     and Delta^m(P^{m+1}) != 0 for m = 0, 1 as well.
"""
from __future__ import annotations

from fractions import Fraction
import math

C = tuple[Fraction, Fraction]
ZERO: C = (Fraction(0), Fraction(0))
ONE: C = (Fraction(1), Fraction(0))
I_UNIT: C = (Fraction(0), Fraction(1))


def c_add(a: C, b: C) -> C:
    return (a[0] + b[0], a[1] + b[1])


def c_sub(a: C, b: C) -> C:
    return (a[0] - b[0], a[1] - b[1])


def c_mul(a: C, b: C) -> C:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def c_scale(a: C, s: Fraction) -> C:
    return (a[0] * s, a[1] * s)


def c_zero(a: C) -> bool:
    return a[0] == 0 and a[1] == 0


Poly = dict[tuple[int, ...], C]


def p_add(A: Poly, B: Poly) -> Poly:
    R = dict(A)
    for k, v in B.items():
        nv = c_add(R.get(k, ZERO), v)
        if c_zero(nv):
            R.pop(k, None)
        else:
            R[k] = nv
    return R


def p_sub(A: Poly, B: Poly) -> Poly:
    R = dict(A)
    for k, v in B.items():
        nv = c_sub(R.get(k, ZERO), v)
        if c_zero(nv):
            R.pop(k, None)
        else:
            R[k] = nv
    return R


def p_mul(A: Poly, B: Poly, max_deg: int) -> Poly:
    R: Poly = {}
    for k1, v1 in A.items():
        d1 = sum(k1)
        for k2, v2 in B.items():
            if d1 + sum(k2) > max_deg:
                continue
            k = tuple(a + b for a, b in zip(k1, k2))
            nv = c_add(R.get(k, ZERO), c_mul(v1, v2))
            if c_zero(nv):
                R.pop(k, None)
            else:
                R[k] = nv
    return R


def p_diff(A: Poly, idx: int) -> Poly:
    R: Poly = {}
    for k, v in A.items():
        if k[idx] > 0:
            nk = list(k)
            nk[idx] -= 1
            R[tuple(nk)] = c_scale(v, Fraction(k[idx]))
    return R


def p_lap(A: Poly, n: int) -> Poly:
    R: Poly = {}
    for i in range(n):
        R = p_add(R, p_diff(p_diff(A, i), i))
    return R


def p_subst(f: Poly, subs: list[Poly], max_deg: int) -> Poly:
    n = len(subs)
    R: Poly = {}
    for exp, coeff in f.items():
        if sum(exp) > max_deg:
            continue
        term: Poly = {(0,) * n: coeff}
        for i, e in enumerate(exp):
            for _ in range(e):
                term = p_mul(term, subs[i], max_deg)
        R = p_add(R, term)
    return R


def verify_open_problem_4_8_a() -> None:
    deg = 10
    z_vars: list[Poly] = [
        {(1, 0, 0): ONE},
        {(0, 1, 0): ONE},
        {(0, 0, 1): ONE},
    ]
    x = p_add(z_vars[0], {(0, 1, 0): I_UNIT})
    y = p_sub(z_vars[0], {(0, 1, 0): I_UNIT})
    w = z_vars[2]

    inv1px: Poly = {(0, 0, 0): ONE}
    negx = p_sub({}, x)
    cur: Poly = {(0, 0, 0): ONE}
    for _ in range(deg):
        cur = p_mul(cur, negx, deg)
        inv1px = p_add(inv1px, cur)

    u = p_add(y, p_mul(p_mul(w, w, deg), inv1px, deg))
    P = p_mul(p_mul(u, u, deg), u, deg)

    assert all(sum(k) >= 3 for k in P), "Order of P must be >= 3"
    grad = [p_diff(P, i) for i in range(3)]
    norm2: Poly = {}
    for g in grad:
        norm2 = p_add(norm2, p_mul(g, g, deg - 2))
    assert all(sum(k) > deg - 2 for k in norm2), "grad P must be isotropic"

    F = [p_sub(z_vars[i], grad[i]) for i in range(3)]
    G = [p_add(z_vars[i], grad[i]) for i in range(3)]
    for i in range(3):
        assert p_subst(G[i], F, 7) == z_vars[i]
        assert p_subst(F[i], G, 7) == z_vars[i]

    lap_P = p_lap(P, 3)
    assert lap_P.get((0, 0, 4)) == (Fraction(6), Fraction(0))
    print("[PASS] Open Problem 4.8(a) FPS counterexample verified up to degree", deg)


def mat_mul(A: list[list[Poly]], B: list[list[Poly]], max_deg: int) -> list[list[Poly]]:
    n = len(A)
    C_mat = [[{} for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            acc: Poly = {}
            for k in range(n):
                acc = p_add(acc, p_mul(A[i][k], B[k][j], max_deg))
            C_mat[i][j] = acc
    return C_mat


def verify_open_problem_5_2() -> None:
    deg = 12
    x: Poly = {(1, 0, 0, 0): ONE, (0, 1, 0, 0): I_UNIT}
    w: Poly = {(0, 0, 1, 0): ONE, (0, 0, 0, 1): I_UNIT}
    z3: Poly = {(0, 0, 1, 0): ONE}

    psi: Poly = {}
    pw = p_mul(w, w, deg)
    for k in range(3, deg + 1):
        pw = p_mul(pw, w, deg)
        psi = p_add(psi, pw)

    P = p_add(p_mul(z3, p_mul(x, x, deg), deg), psi)
    assert all(sum(k) >= 3 for k in P)
    for k in range(3, deg + 1):
        assert P.get((0, 0, k, 0)) == ONE

    hes = [[p_diff(p_diff(P, i), j) for j in range(4)] for i in range(4)]
    h2 = mat_mul(hes, hes, deg - 2)
    h4 = mat_mul(h2, h2, deg - 4)
    for i in range(4):
        for j in range(4):
            valid = {k: v for k, v in h4[i][j].items() if sum(k) <= deg - 4}
            assert len(valid) == 0, f"(Hes P)^4 nonzero at {(i, j)}: {valid}"

    # Verify Delta^m P^m = 0 for m = 1..5
    cur_pow: Poly = {(0, 0, 0, 0): ONE}
    for m in range(1, 6):
        cur_pow = p_mul(cur_pow, P, deg + 3 * (m - 1))
        d = cur_pow
        for _ in range(m):
            d = p_lap(d, 4)
        valid = {k: v for k, v in d.items() if sum(k) <= deg - 2}
        assert len(valid) == 0, f"Delta^{m} P^{m} nonzero: {valid}"

    # Verify Delta^m P^{m+1} == 2^m * (m+1)! * psi^(m)(w) * x^(2m) for m = 2..4
    cur_pow = P
    for m in range(1, 5):
        cur_pow = p_mul(cur_pow, P, deg + 3 * m)
        d = cur_pow
        for _ in range(m):
            d = p_lap(d, 4)
        valid_d = {k: v for k, v in d.items() if sum(k) <= deg + m - 2}
        if m == 1:
            assert valid_d.get((4, 0, 0, 0)) == (Fraction(2), Fraction(0))
        else:
            psi_m = psi
            for _ in range(m):
                psi_m = p_diff(psi_m, 2)
            xm: Poly = {(0, 0, 0, 0): ONE}
            for _ in range(2 * m):
                xm = p_mul(xm, x, deg + m)
            fac = Fraction((2**m) * math.factorial(m + 1))
            pred = {k: c_scale(v, fac) for k, v in p_mul(psi_m, xm, deg + m - 2).items()}
            valid_pred = {k: v for k, v in pred.items() if sum(k) <= deg + m - 2}
            assert valid_d == valid_pred, f"Formula mismatch at m={m}"
            assert len(valid_d) > 0
    print("[PASS] Open Problem 5.2 HN FPS VC counterexample verified up to degree", deg)


if __name__ == "__main__":
    verify_open_problem_4_8_a()
    verify_open_problem_5_2()
