#!/usr/bin/env python3
"""Numeric and exact sanity checks for proof.md (ARXM-30156, Open Problem 3.2 and Unsolved Problem 6).

Run from this folder:  python3 check.py      (about 5 s, one process, seed 30156)
Writes results.json.  Nothing here is a proof; the proofs are in proof.md and CevianMinimum.lean.

1. Simplex (Theorem A): for d = 1..6 the cevian foot A_i' is found by solving the line/facet
   intersection, and PA_i/PA_i' is compared with (1-l_i)/l_i; E >= d(d+1), F >= d^(d+1) are
   checked on random interior points, and the centroid values are computed exactly.
2. Centrally symmetric polytopes (Theorem C): square, regular hexagon, cube, octahedron,
   4-cube.  Exit points are found from the facet inequalities; r_i * r_{i*} >= 1, E >= n,
   F >= 1 are checked on random interior points.
3. Odd polygons (Theorem B): the corrected product identity is checked in exact rational
   arithmetic on fixed rational pentagon/heptagon data and in floating point on random
   perturbed regular (2k+1)-gons; the verbatim triangle identity is shown to fail for the
   regular pentagon.
"""
import json
import math
from fractions import Fraction as Fr

import numpy as np

SEED = 30156
rng = np.random.default_rng(SEED)
out = {"seed": SEED}

# ---------------------------------------------------------------- 1. simplex
simplex = []
for d in range(1, 7):
    n = d + 1
    worst_ratio_err = 0.0
    min_E = math.inf
    min_F = math.inf
    trials = 2000
    for _ in range(trials):
        V = rng.normal(size=(n, d))                      # random simplex (a.s. nondegenerate)
        l = rng.dirichlet(np.ones(n) * rng.choice([0.3, 1.0, 5.0]))
        while l.min() < 1e-6:                            # stay clear of floating underflow
            l = rng.dirichlet(np.ones(n))
        P = l @ V
        E = 0.0
        F = 1.0
        for i in range(n):
            others = [j for j in range(n) if j != i]
            # A_i + s (P - A_i) = sum_j m_j A_j (j != i), sum m_j = 1: solve for (s, m)
            M = np.zeros((d + 1, d + 1))
            rhs = np.zeros(d + 1)
            M[:d, 0] = P - V[i]
            for c, j in enumerate(others):
                M[:d, c + 1] = -V[j]
                M[d, c + 1] = 1.0
            rhs[:d] = -V[i]
            rhs[d] = 1.0
            sol = np.linalg.solve(M, rhs)
            foot = V[i] + sol[0] * (P - V[i])
            r = np.linalg.norm(P - V[i]) / np.linalg.norm(P - foot)
            pred = (1 - l[i]) / l[i]
            worst_ratio_err = max(worst_ratio_err, abs(r - pred) / pred)
            E += pred
            F *= pred
        min_E = min(min_E, E)
        min_F = min(min_F, F)
    c = Fr(1, n)
    E_c = sum((1 - c) / c for _ in range(n))
    F_c = ((1 - c) / c) ** n
    assert E_c == d * (d + 1) and F_c == d ** (d + 1)
    assert min_E >= d * (d + 1) - 1e-9 and min_F >= d ** (d + 1) * (1 - 1e-9)
    assert worst_ratio_err < 1e-6
    simplex.append({"d": d, "trials": trials, "bound_E": d * (d + 1), "bound_F": d ** (d + 1),
                    "E_centroid_exact": int(E_c), "F_centroid_exact": int(F_c),
                    "min_E_sampled": min_E, "min_F_sampled": min_F,
                    "max_rel_err_ratio_vs_barycentric": worst_ratio_err})
out["simplex"] = simplex

# a point where F = 1 for d = 1 away from the midpoint, exactly
l1 = Fr(1, 7)
assert ((1 - l1) / l1) * (l1 / (1 - l1)) == 1
out["d1_F_identically_1_example"] = "l = (1/7, 6/7): F = 1 exactly"

# --------------------------------------------- 2. centrally symmetric polytopes
def hrep_cube(m):
    N = np.vstack([np.eye(m), -np.eye(m)])
    return N, np.ones(2 * m)

def verts_cube(m):
    return np.array([[1 if (k >> j) & 1 else -1 for j in range(m)] for k in range(2 ** m)], float)

def hrep_octa():
    N = np.array([[a, b, c] for a in (1, -1) for b in (1, -1) for c in (1, -1)], float)
    return N, np.ones(8)

def verts_octa():
    return np.vstack([np.eye(3), -np.eye(3)])

def hexagon():
    ang = np.arange(6) * math.pi / 3
    V = np.c_[np.cos(ang), np.sin(ang)]
    mid = ang + math.pi / 6
    N = np.c_[np.cos(mid), np.sin(mid)]
    return V, N, np.full(6, math.cos(math.pi / 6))

def exit_ratio(A, P, N, h):
    """PA / PA' where A' is where the ray from A through P leaves {x : N x <= h}."""
    u = P - A
    den = N @ u
    slack = h - N @ P
    s = min(slack[k] / den[k] for k in range(len(h)) if den[k] > 1e-14)
    return 1.0 / s

def random_interior(N, h, m):
    while True:
        x = rng.uniform(-1, 1, size=m)
        if np.all(N @ x < h - 1e-6):
            return x

bodies = []
Vh, Nh, hh = hexagon()
for name, V, (N, h) in [("square", verts_cube(2), hrep_cube(2)),
                        ("regular hexagon", Vh, (Nh, hh)),
                        ("cube", verts_cube(3), hrep_cube(3)),
                        ("octahedron", verts_octa(), hrep_octa()),
                        ("4-cube", verts_cube(4), hrep_cube(4))]:
    n, m = V.shape
    trials = 4000
    # index of the antipodal vertex -A_i
    anti = [int(np.argmin(np.linalg.norm(V + V[i], axis=1))) for i in range(n)]
    assert all(np.linalg.norm(V[anti[i]] + V[i]) < 1e-12 for i in range(n))
    min_E = math.inf
    min_F = math.inf
    min_pair = math.inf
    for _ in range(trials):
        P = random_interior(N, h, m) * rng.choice([1.0, 0.3, 0.02])
        r = [exit_ratio(A, P, N, h) for A in V]
        E = sum(r)
        F = math.prod(r)
        min_pair = min(min_pair, min(r[i] * r[anti[i]] for i in range(n)))
        min_E = min(min_E, E)
        min_F = min(min_F, F)
    centre = [exit_ratio(A, np.zeros(m), N, h) for A in V]
    assert max(abs(x - 1) for x in centre) < 1e-12
    assert min_pair >= 1 - 1e-9 and min_E >= n - 1e-9 and min_F >= 1 - 1e-9
    bodies.append({"body": name, "vertices": n, "trials": trials,
                   "E_centre": sum(centre), "F_centre": math.prod(centre),
                   "min_pair_product_sampled": min_pair,
                   "min_E_sampled": min_E, "min_F_sampled": min_F})
out["centrally_symmetric"] = bodies

# ------------------------------------------------------------ 3. odd polygons
def cross(u, v):
    return u[0] * v[1] - u[1] * v[0]

def polygon_identity(A, P, exact):
    """Returns (LHS, corrected RHS, verbatim RHS, Ceva product) or None if the hypothesis fails.
    Ratios of collinear segments are computed from the line parameters, so with Fraction
    input everything is exact."""
    n = len(A)
    k = (n - 1) // 2
    one = Fr(1) if exact else 1.0
    a = [(A[i][0] - P[0], A[i][1] - P[1]) for i in range(n)]
    lhs = one; sides = one; ceva = one; corr = one
    for i in range(n):
        B = A[(i + k) % n]; C = A[(i + k + 1) % n]
        # A_i + s (P - A_i) = B + u (C - B)
        d1 = (P[0] - A[i][0], P[1] - A[i][1]); d2 = (C[0] - B[0], C[1] - B[1])
        w = (B[0] - A[i][0], B[1] - A[i][1])
        den = cross(d1, d2)
        if den == 0:
            return None
        s = cross(w, d2) / den
        u = cross(w, d1) / den
        if not (0 < u < 1 and s > 1):
            return None
        lhs *= 1 / (s - 1)            # PA_i / PA_i'
        sides *= 1 / u                # A_{i+k}A_{i+k+1} / A_{i+k}A_i'
        ceva *= u / (1 - u)           # A_{i+k}A_i' / A_i'A_{i+k+1}
        x = cross(a[i], a[(i + k) % n]); sg = cross(a[i], a[(i + 1) % n])
        if not (x > 0 and sg > 0):
            return None
        corr *= x / sg
    return lhs, sides * corr, sides, ceva

poly = {}
# exact rational data (convex, counterclockwise)
pent = [(Fr(4), Fr(0)), (Fr(1), Fr(4)), (Fr(-3), Fr(2)), (Fr(-3), Fr(-2)), (Fr(1), Fr(-4))]
hept = [(Fr(10), Fr(0)), (Fr(6), Fr(8)), (Fr(-2), Fr(10)), (Fr(-9), Fr(4)),
        (Fr(-9), Fr(-4)), (Fr(-2), Fr(-10)), (Fr(6), Fr(-8))]
tri = [(Fr(0), Fr(0)), (Fr(7), Fr(0)), (Fr(2), Fr(5))]
for name, A, P in [("triangle", tri, (Fr(3), Fr(1))),
                   ("pentagon", pent, (Fr(1, 5), Fr(1, 7))),
                   ("heptagon", hept, (Fr(1, 3), Fr(-1, 4)))]:
    res = polygon_identity(A, P, exact=True)
    assert res is not None, name
    lhs, rhs, verb, ceva = res
    assert lhs == rhs and ceva == 1
    if name == "triangle":
        assert verb == lhs
    poly[name + "_exact"] = {"P": [str(P[0]), str(P[1])], "prod_PA_over_PAprime": str(lhs),
                             "corrected_rhs": str(rhs), "verbatim_rhs": str(verb),
                             "ceva_product": str(ceva), "identity_holds_exactly": True}

max_err = 0.0
tested = 0
for k in range(1, 7):
    n = 2 * k + 1
    for _ in range(400):
        ang = np.arange(n) * 2 * math.pi / n + rng.uniform(-0.25, 0.25, n) / n
        rad = 1 + rng.uniform(-0.08, 0.08, n) / k
        A = [(rad[i] * math.cos(ang[i]), rad[i] * math.sin(ang[i])) for i in range(n)]
        P = tuple(rng.uniform(-0.05, 0.05, 2) / k)
        res = polygon_identity(A, P, exact=False)
        if res is None:
            continue
        tested += 1
        lhs, rhs, verb, ceva = res
        max_err = max(max_err, abs(lhs - rhs) / lhs, abs(ceva - 1))
assert tested > 1500 and max_err < 1e-8
poly["random_odd_polygons"] = {"n_values": [3, 5, 7, 9, 11, 13], "configurations_tested": tested,
                               "max_rel_err": max_err}

A5 = [(math.cos(2 * math.pi * i / 5), math.sin(2 * math.pi * i / 5)) for i in range(5)]
lhs, rhs, verb, ceva = polygon_identity(A5, (0.0, 0.0), exact=False)
assert abs(lhs - (math.sqrt(5) - 1) ** 5) < 1e-9 and abs(verb - 32) < 1e-9
poly["regular_pentagon_centre"] = {"prod_PA_over_PAprime": lhs, "closed_form": "(sqrt(5)-1)^5",
                                   "verbatim_triangle_rhs": verb, "corrected_rhs": rhs}
out["odd_polygons"] = poly

with open("results.json", "w") as f:
    json.dump(out, f, indent=1)
print("all checks passed; results.json written")
