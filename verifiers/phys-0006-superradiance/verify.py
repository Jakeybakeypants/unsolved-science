#!/usr/bin/env python3
"""
Tier 2 verifier - PHYS-0006: superradiant quasi-bound states of a massive scalar on Kerr.

The payload claims complex frequencies of Klein-Gordon bound states on Kerr (G = c = hbar = 1,
M = 1): spin a, mass coupling alpha = M*mu, quantum numbers (l, m, n) and M*omega. For every
mode the verifier recomputes the frequency independently by Leaver's continued-fraction method
(Dolan, Phys. Rev. D 76, 084001 (2007), arXiv:0705.2880, eqs. 33-48), starting from the
hydrogenic level of the stated (l, m, n) and NOT from the claimed value, so a claim cannot steer
the solver to a different mode. The angular eigenvalue is computed by diagonalising the
spheroidal operator; the continued-fraction depth is doubled until the root moves by less than
1e-3 |Im omega|. Validation of this code (QNM limit, hydrogenic spectrum, superradiant cutoff,
small-coupling law, Dolan 2007 peak rate) is in benchmark.py / benchmark_results.json.

A mode passes when
  |Re(omega_claim) - Re(omega)| <= 1e-6 * alpha   and
  |Im(omega_claim) - Im(omega)| <= 1e-2 * |Im(omega)| + 1e-18,
and the report states for each mode whether it is superradiant (Re omega < m Omega_H) and
growing (Im omega > 0); the two must agree (horizon energy-flux condition). The tolerances are
fixed here and cannot be loosened by the payload.

Scope (honest): this checks the LINEAR regime only - the benchmark Kerr growth rates named in the
problem's verification criteria. It does not check nonlinear backreaction, saturation, or
gravitational-wave signatures, so a passing payload is reported as
record_status = "linear_benchmark_match", not as a solution.

Domain (runtime and validated range): 0 <= a <= 0.998, 0 < alpha <= 0.6, 0 <= l <= 3, |m| <= l,
0 <= n <= 3. At most 12 modes per payload. Needs mpmath (pip install mpmath==1.3.0).

Usage:
  python verifiers/phys-0006-superradiance/verify.py verifiers/phys-0006-superradiance/example_dolan2007_peak.json
"""
from __future__ import annotations

import json
import sys

import mpmath as mp

mp.mp.dps = 30
MAX_MODES = 12
RE_TOL_PER_ALPHA = mp.mpf("1e-6")
IM_REL_TOL = mp.mpf("1e-2")
IM_ABS_TOL = mp.mpf("1e-18")


# ---------------------------------------------------------------- angular eigenvalue
def spheroidal_lambda(l, m, c2, size=24):
    """Eigenvalue Lambda of (1/sin) d/dtheta(sin dS/dtheta) + [c2 cos^2 - m^2/sin^2 + Lambda] S = 0
    on the branch that tends to l(l+1) as c2 -> 0. Basis: normalised P_L^|m|, L = |m| + parity + 2k."""
    m = abs(m)
    Ls = [L for L in range(m, m + 2 * size + 2) if (L - l) % 2 == 0][:size]
    n = len(Ls)
    A = mp.matrix(n, n)

    def x2_diag(L):
        return mp.mpf(2 * L * (L + 1) - 2 * m * m - 1) / ((2 * L - 1) * (2 * L + 3))

    def x2_off(L):  # <L+2| x^2 |L>
        return mp.sqrt(mp.mpf(((L + 1) ** 2 - m * m) * ((L + 2) ** 2 - m * m)) / ((2 * L + 1) * (2 * L + 3) ** 2 * (2 * L + 5)))

    for i, L in enumerate(Ls):
        A[i, i] = L * (L + 1) - c2 * x2_diag(L)
        if i + 1 < n:
            A[i, i + 1] = A[i + 1, i] = -c2 * x2_off(L)
    ev = mp.eig(A, left=False, right=False)
    target = l * (l + 1) - c2 * x2_diag(l)  # first-order estimate selects the branch
    return min(ev, key=lambda e: abs(e - target))


# ---------------------------------------------------------------- Dolan (2007) recurrence
def coefficients(omega, a, mu, l, m, bound=True):
    b = mp.sqrt(1 - a * a)
    q = mp.sqrt(mu * mu - omega * omega)
    if bound:
        if mp.re(q) > 0:
            q = -q
    else:
        if mp.re(q) < 0:
            q = -q
    Lam = spheroidal_lambda(l, m, a * a * (omega * omega - mu * mu))
    I = mp.mpc(0, 1)
    w = omega - a * m / 2
    wq = omega - I * q
    c0 = 1 - 2 * I * omega - 2 * I / b * w
    c1 = -4 + 4 * I * (omega - I * q * (1 + b)) + 4 * I / b * w - 2 * (omega ** 2 + q ** 2) / q
    c2 = 3 - 2 * I * omega - 2 * (q ** 2 - omega ** 2) / q - 2 * I / b * w
    c3 = (2 * I * wq ** 3 / q + 2 * wq ** 2 * b + q ** 2 * a ** 2 + 2 * I * q * a * m - Lam - 1
          - wq ** 2 / q + 2 * q * b + 2 * I / b * (wq ** 2 / q + 1) * w)
    c4 = wq ** 4 / q ** 2 + 2 * I * omega * wq ** 2 / q - 2 * I / b * wq ** 2 / q * w
    return c0, c1, c2, c3, c4


def leaver(omega, a, mu, l, m, N, bound=True):
    """Left-hand side of Dolan 2007 eq. (48), beta_0 - alpha_0 gamma_1 / (beta_1 - ...), truncated at
    depth N. It is deliberately NOT divided by beta_0: in the hydrogenic limit beta_0 vanishes at the
    n = l^2 level (e.g. the l = 0 ground state), so F / beta_0 has a pole within O(alpha^4) of that
    root and a secant started at the hydrogenic guess runs away."""
    c0, c1, c2, c3, c4 = coefficients(omega, a, mu, l, m, bound)

    def al(n):
        return n * n + (c0 + 1) * n + c0

    def be(n):
        return -2 * n * n + (c1 + 2) * n + c3

    def ga(n):
        return n * n + (c2 - 3) * n + c4

    tail = mp.mpc(0)
    for n in range(N, 0, -1):
        tail = al(n - 1) * ga(n) / (be(n) - tail)
    return be(0) - tail


def find_mode(guess, a, mu, l, m, N, bound=True, maxsteps=80):
    """Complex secant iteration on the continued-fraction condition; stops when the step is below
    1e-22 relative (well under the 1e-7 growth rates resolved here)."""
    f = lambda w: leaver(w, a, mu, l, m, N, bound)
    x0 = mp.mpc(guess)
    x1 = x0 * (1 + mp.mpf("1e-5")) + mp.mpc(0, 1) * mp.mpf("1e-9")
    f0, f1 = f(x0), f(x1)
    for _ in range(maxsteps):
        if f1 == f0:
            return x1
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        if abs(x2 - x1) < mp.mpf("1e-22") * abs(x2):
            return x2
        x0, f0, x1, f1 = x1, f1, x2, f(x2)
    raise RuntimeError("secant did not converge from %s" % mp.nstr(guess, 8))


def converged_mode(guess, a, mu, l, m, bound=True, N0=1000, rel=mp.mpf("1e-3"), Nmax=64000):
    """Root of the continued fraction, re-solved with the truncation depth doubled until the root moves
    by less than rel*|Im omega| (or 1e-20 absolute). Returns (omega, last change, depth)."""
    N = N0
    w1 = find_mode(guess, a, mu, l, m, N, bound)
    while True:
        N *= 2
        w2 = find_mode(w1, a, mu, l, m, N, bound)
        if abs(w2 - w1) < max(rel * abs(mp.im(w2)), mp.mpf("1e-20")) or N >= Nmax:
            return w2, abs(w2 - w1), N
        w1 = w2


def hydrogenic_level(a, mu, l, m, n):
    """Bound-state real frequency through (M mu)^5: Baumann, Chia, Porto, PRD 99, 044001 (2019),
    arXiv:1804.03208, eq. (2.32) without the (M mu)^6 terms. Used for initial guesses and labelling."""
    nb = l + 1 + n
    al = mu
    half = mp.mpf(1) / 2
    r = 1 - al ** 2 / (2 * nb ** 2) - al ** 4 / (8 * nb ** 4) + (2 * l - 3 * nb + 1) * al ** 4 / (nb ** 4 * (l + half))
    if l > 0:
        r += 2 * a * m * al ** 5 / (nb ** 3 * l * (l + half) * (l + 1))
    return mu * r


def bound_state(a, mu, l, m, n, guess=None):
    """Bound state labelled (l, m, n): solve from the hydrogenic guess and confirm the root is nearest
    to level n among n-1, n, n+1."""
    g = guess if guess is not None else mp.mpc(hydrogenic_level(a, mu, l, m, n), 0)
    w, err, N = converged_mode(g, a, mu, l, m, bound=True)
    levels = {k: hydrogenic_level(a, mu, l, m, k) for k in (n - 1, n, n + 1) if k >= 0}
    label = min(levels, key=lambda k: abs(mp.re(w) - levels[k]))
    return w, err, N, label == n


def as_pair(w):
    return [float(mp.re(w)), float(mp.im(w))]


def check_mode(i: int, mode: dict) -> dict:
    out: dict = {"index": i}
    try:
        a = mp.mpf(str(mode["a"]))
        alpha = mp.mpf(str(mode["alpha"]))
        l, m, n = int(mode["l"]), int(mode["m"]), int(mode["n"])
        claim = mp.mpc(mp.mpf(str(mode["omega_re"])), mp.mpf(str(mode["omega_im"])))
    except (KeyError, TypeError, ValueError) as exc:
        return {**out, "ok": False, "error": f"mode needs numeric a, alpha, l, m, n, omega_re, omega_im ({exc})"}
    out.update({"a": float(a), "alpha": float(alpha), "l": l, "m": m, "n": n})
    if not (0 <= a <= mp.mpf("0.998") and 0 < alpha <= mp.mpf("0.6") and 0 <= n <= 3 and abs(m) <= l):
        return {**out, "ok": False, "error": "outside the supported domain (see docstring)"}
    if not 0 <= l <= 3:
        return {**out, "ok": False, "error": "l must be 0..3"}
    a_eff = a if a > 0 else mp.mpf("1e-12")
    try:
        w, change, depth, label_ok = bound_state(a_eff, alpha, l, m, n)
    except Exception as exc:  # solver failure is a verifier failure, never a pass
        return {**out, "ok": False, "error": f"solver did not converge: {exc}"}
    rp = 1 + mp.sqrt(1 - a_eff * a_eff)
    omega_h = a_eff / (2 * rp)
    re_ok = abs(mp.re(claim) - mp.re(w)) <= RE_TOL_PER_ALPHA * alpha
    im_ok = abs(mp.im(claim) - mp.im(w)) <= IM_REL_TOL * abs(mp.im(w)) + IM_ABS_TOL
    superradiant = bool(mp.re(w) < m * omega_h)
    growing = bool(mp.im(w) > 0)
    out.update({
        "omega_computed": [float(mp.re(w)), float(mp.im(w))],
        "omega_claimed": [float(mp.re(claim)), float(mp.im(claim))],
        "label_confirmed": bool(label_ok), "re_within_tol": bool(re_ok), "im_within_tol": bool(im_ok),
        "m_Omega_H": float(m * omega_h), "superradiant": superradiant, "growing": growing,
        "energy_condition_consistent": superradiant == growing,
        "cf_depth": depth, "cf_last_change": float(change),
    })
    out["ok"] = bool(label_ok and re_ok and im_ok and superradiant == growing)
    return out


def verify(payload: dict) -> dict:
    modes = payload.get("modes") if isinstance(payload, dict) else None
    if not isinstance(modes, list) or not modes:
        return {"verified": False, "error": "payload must be {\"modes\": [ ... ]}"}
    if len(modes) > MAX_MODES:
        return {"verified": False, "error": f"at most {MAX_MODES} modes per payload"}
    results = [check_mode(i, m if isinstance(m, dict) else {}) for i, m in enumerate(modes)]
    ok = all(r["ok"] for r in results)
    best = max((r for r in results if r.get("ok")), key=lambda r: r["omega_computed"][1], default=None)
    return {
        "verified": ok,
        "record_status": "linear_benchmark_match" if ok else "mismatch",
        "scope": "linear-regime bound-state frequencies only; nonlinear backreaction, saturation and GW signatures are not checked",
        "modes_checked": len(results),
        "max_growth_rate_M_omega_I": best["omega_computed"][1] if best else None,
        "tolerances": {"re_abs_per_alpha": float(RE_TOL_PER_ALPHA), "im_rel": float(IM_REL_TOL), "im_abs": float(IM_ABS_TOL)},
        "modes": results,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        payload = json.load(fh)
    report = verify(payload)
    print(json.dumps(report, indent=2))
    return 0 if report["verified"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
