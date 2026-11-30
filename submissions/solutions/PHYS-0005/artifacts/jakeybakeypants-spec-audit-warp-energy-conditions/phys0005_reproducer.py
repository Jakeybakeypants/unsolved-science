#!/usr/bin/env python3
"""PHYS-0005 spec-audit reproducer: exact Einstein tensor of the Alcubierre warp metric.

Metric (G = c = 1), constant bubble speed v, shape function f(r_s) left fully general:

    ds^2 = -dt^2 + (dx - v f(r_s) dt)^2 + dy^2 + dz^2,   r_s = sqrt((x - v t)^2 + y^2 + z^2)

What this script checks, all exactly with sympy (no floating point in parts 1-3):

1. G_{mu nu} computed from the metric (Christoffels -> Ricci -> Einstein), T = G / 8 pi.
2. Eulerian energy density rho = T(n, n), n = (1, v f, 0, 0), equals the closed form
       rho = -(v^2 / 32 pi) * (y^2 + z^2) / r_s^2 * f'(r_s)^2
   (Alcubierre 1994, eq. 19). So rho <= 0 everywhere and < 0 wherever f' != 0 off the axis:
   the weak energy condition fails for every non-constant f.
3. Loophole checks on the criterion "check WEC/NEC/DEC across the full 4D manifold":
   (a) v = 0 or constant f gives G = 0 exactly (flat space): every energy condition holds, so a
       "feasibility" claim passes trivially unless the spec demands a nonzero net displacement /
       superluminal shift.
   (b) NEC along null rays k = n +/- e_x: T(k,k) = rho + T(e_x,e_x) +/- 2 T(n,e_x). Evaluated
       symbolically and sampled; the minimum over directions is reported, showing that an
       Eulerian-only WEC check is a strictly weaker test than the full NEC over null directions.
4. Numeric scale of the violation for the standard Alcubierre top-hat f (R, sigma): the total
   Eulerian negative energy E_- = int rho d^3x on a slice, by quadrature, and its scaling with
   v, R, sigma. The fitted scaling shows the "lower bound" is not a single number: E_- ~ -v^2 R^2 sigma
   (thin wall), so any bound statement must fix a normalization (v, R, wall thickness, or
   a quantum-inequality sampling time).

Run:  python3 phys0005_reproducer.py         (about 1-3 minutes on a laptop CPU)
Writes phys0005_results.json next to the script.
"""
import json
import math
import os
import sys
import time

import sympy as sp
from scipy import integrate

t, x, y, z = sp.symbols("t xi y z", real=True)  # x here is the comoving coordinate xi = x_lab - v t
v = sp.symbols("v", real=True)
X = [t, x, y, z]
H = sp.Function("h")
h = H(x, y, z)  # general shape function in the bubble frame (Alcubierre: h = f(r_s), r_s = |(xi, y, z)|)


def einstein(g):
    """Christoffel -> Ricci -> Einstein, with only light simplification (cancel) per component."""
    ginv = g.inv()
    ginv = ginv.applyfunc(sp.cancel)
    n = 4
    dg = [[[sp.diff(g[a, b], X[c]) for c in range(n)] for b in range(n)] for a in range(n)]
    Gam = [[[sp.S(0)] * n for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            for c in range(b, n):
                val = sum(ginv[a, d] * (dg[d][b][c] + dg[d][c][b] - dg[b][c][d]) for d in range(n)) / 2
                Gam[a][b][c] = Gam[a][c][b] = sp.expand(val)
    Ric = sp.zeros(n, n)
    for b in range(n):
        for c in range(b, n):
            val = 0
            for a in range(n):
                val += sp.diff(Gam[a][b][c], X[a]) - sp.diff(Gam[a][b][a], X[c])
                for d in range(n):
                    val += Gam[a][a][d] * Gam[d][b][c] - Gam[a][c][d] * Gam[d][b][a]
            Ric[b, c] = Ric[c, b] = sp.expand(val)
    R = sp.expand(sum(ginv[a, b] * Ric[a, b] for a in range(n) for b in range(n)))
    return (Ric - R * g / 2).applyfunc(sp.expand), ginv


def metric(shape):
    """ds^2 = -dt^2 + (dxi + v (1 - shape) dt)^2 + dy^2 + dz^2  (Alcubierre metric in the bubble frame)."""
    w = v * (1 - shape)
    g = sp.Matrix(sp.diag(-1, 1, 1, 1))
    g[0, 0] = -1 + w ** 2
    g[0, 1] = g[1, 0] = w
    return g


def total_negative_energy(vv, R, s):
    """E_- = int rho d^3x for the top-hat f; rho = -(v^2/32 pi) sin^2(theta) f'(r)^2, angular integral 8 pi/3."""
    def sech2(a):
        e = math.exp(-2 * abs(a))
        return 4 * e / (1 + e) ** 2

    def fprime(r):
        return s * (sech2(s * (r + R)) - sech2(s * (r - R))) / (2 * math.tanh(s * R))
    radial, _ = integrate.quad(lambda r: fprime(r) ** 2 * r ** 2, 0, R + 40 / s, points=[R], limit=400)
    return -(vv ** 2) / (32 * math.pi) * (8 * math.pi / 3) * radial


def main():
    out = {"script": os.path.basename(__file__), "sympy": sp.__version__, "python": sys.version.split()[0],
           "coordinates": "bubble frame (t, xi = x - v t, y, z); metric -dt^2 + (dxi + v(1-h)dt)^2 + dy^2 + dz^2"}
    t0 = time.time()
    g = metric(h)
    G, ginv = einstein(g)
    T = G / (8 * sp.pi)
    out["einstein_seconds"] = round(time.time() - t0, 1)

    # 1. Eulerian observer n_mu = (-1, 0, 0, 0), n^mu = -g^{mu 0}
    n_up = sp.Matrix([-ginv[a, 0] for a in range(4)]).applyfunc(sp.cancel)
    out["eulerian_normal_is_unit"] = bool(sp.simplify((n_up.T * g * n_up)[0] + 1) == 0)
    rho = sp.simplify((n_up.T * T * n_up)[0])
    hy, hz = sp.diff(h, y), sp.diff(h, z)
    closed = -(v ** 2) / (32 * sp.pi) * (hy ** 2 + hz ** 2)
    out["rho_equals_minus_v2_over_32pi_times_hy2_plus_hz2_exactly"] = bool(sp.simplify(rho - closed) == 0)
    out["rho_general"] = str(rho)

    # 2. Specialize to Alcubierre h = f(r_s): rho = -(v^2/32 pi) (y^2+z^2)/r_s^2 f'(r_s)^2  (Alcubierre 1994, eq. 19)
    Fs = sp.Function("f")
    r = sp.sqrt(x ** 2 + y ** 2 + z ** 2)
    u = sp.Symbol("u", positive=True)
    rho_alc = closed.subs(h, Fs(r)).doit()
    fp = sp.diff(Fs(u), u).subs(u, r)
    target = -(v ** 2) / (32 * sp.pi) * (y ** 2 + z ** 2) / r ** 2 * fp ** 2
    out["alcubierre_eq19_reproduced_exactly"] = bool(sp.simplify(rho_alc - target) == 0)

    # 3a. Trivial passes of "check WEC/NEC/DEC across the manifold"
    out["G_vanishes_identically_when_v_is_0"] = all(sp.simplify(e) == 0 for e in G.subs(v, 0))
    out["G_vanishes_identically_when_h_is_constant"] = all(sp.simplify(e.subs(h, sp.Symbol("c")).doit()) == 0 for e in G)

    # 3b. NEC along k = n +/- e (e = unit spatial vector orthogonal to n), for e = e_xi and e_y
    comps = {}
    for name, e in (("xi", sp.Matrix([0, 1, 0, 0])), ("y", sp.Matrix([0, 0, 1, 0]))):
        out[f"e_{name}_unit_and_orthogonal_to_n"] = bool(sp.simplify((e.T * g * e)[0] - 1) == 0 and sp.simplify((n_up.T * g * e)[0]) == 0)
        comps[name] = (sp.expand((e.T * T * e)[0]), sp.expand((n_up.T * T * e)[0]))

    R0, S0 = sp.Rational(1), sp.Integer(8)
    tophat = (sp.tanh(S0 * (u + R0)) - sp.tanh(S0 * (u - R0))) / (2 * sp.tanh(S0 * R0))
    vv = sp.Integer(2)

    def concrete(expr):
        e = expr.subs(h, tophat.subs(u, r)).doit().subs(v, vv)
        return sp.lambdify((x, y, z), e, "math")

    rho_n = concrete(rho)
    Tee = {k: (concrete(a), concrete(b)) for k, (a, b) in comps.items()}
    worst = {"rho": [0.0, None], "nec_xi": [0.0, None], "nec_y": [0.0, None]}
    for i in range(-30, 31):
        for j in range(0, 31):
            p = (1.5 * i / 30 + 0.0125, 1.5 * j / 30, 0.0)  # offset avoids the coordinate singularity of r_s at the centre
            rv = rho_n(*p)
            vals = {"rho": rv}
            for k, (Tee_k, Tne_k) in Tee.items():
                a, b = Tee_k(*p), Tne_k(*p)
                vals["nec_" + k] = min(rv + a + 2 * b, rv + a - 2 * b)
            for k, val in vals.items():
                if val < worst[k][0]:
                    worst[k] = [val, list(p)]
    axis = []
    for k in range(-150, 151):
        p = ((k + 0.5) / 100, 0.0, 0.0)
        a, b = Tee["xi"][0](*p), Tee["xi"][1](*p)
        axis.append((abs(rho_n(*p)), min(rho_n(*p) + a + 2 * b, rho_n(*p) + a - 2 * b)))
    out["sample"] = {"v": 2, "R": 1, "sigma": 8, "grid": "xi = 0.0125 + 0.05 i (i = -30..30), y = 0.05 j (j = 0..30), z = 0; axis xi = (k + 0.5)/100",
                     "min_rho_eulerian": worst["rho"], "min_T_kk_k_n_pm_e_xi": worst["nec_xi"],
                     "min_T_kk_k_n_pm_e_y": worst["nec_y"],
                     "on_axis_max_abs_rho": max(a for a, _ in axis), "on_axis_min_T_kk_k_n_pm_e_xi": min(b for _, b in axis)}

    # 4. Total Eulerian negative energy on a slice; thin-wall prediction -v^2 R^2 sigma / 36
    scal = []
    for (vv_, R_, s_) in [(1, 1, 8), (2, 1, 8), (1, 2, 8), (1, 1, 16), (1, 4, 32), (0.5, 10, 50), (1, 10, 200)]:
        E = total_negative_energy(vv_, R_, s_)
        scal.append({"v": vv_, "R": R_, "sigma": s_, "E_minus": E, "E_over_v2_R2_sigma": E / (vv_ ** 2 * R_ ** 2 * s_)})
    out["total_eulerian_negative_energy"] = scal
    out["thin_wall_limit"] = "E_minus / (v^2 R^2 sigma) -> -1/36 = %.6f as sigma R -> infinity (f' ~ -(sigma/2) sech^2, int sech^4 = 4/3)" % (-1 / 36)
    out["total_seconds"] = round(time.time() - t0, 1)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phys0005_results.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))
    checks = [out["eulerian_normal_is_unit"], out["rho_equals_minus_v2_over_32pi_times_hy2_plus_hz2_exactly"],
              out["alcubierre_eq19_reproduced_exactly"], out["G_vanishes_identically_when_v_is_0"],
              out["G_vanishes_identically_when_h_is_constant"]]
    return 0 if all(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
