#!/usr/bin/env python3
"""
Gravitational (spin weight s = -2) quasinormal modes of Kerr black holes by Leaver's method.

Reference: E. W. Leaver, "An analytic representation for the quasi-normal modes of Kerr black
holes", Proc. R. Soc. Lond. A 402, 285-298 (1985), doi:10.1098/rspa.1985.0119 (title, volume and
pages checked on Crossref; the paper itself is paywalled and was not read for this work). The
recurrence coefficients below are the standard statement of Leaver's, in his units 2M = 1 (spin
parameter 0 <= a_L <= 1/2) with time dependence exp(-i omega t). The series ansatz for the angular
function and the rule that the n-th overtone is the most stable root of the n-th inversion of the
radial continued fraction are as described in Berti, Cardoso & Starinets, Class. Quantum Grav. 26,
163001 (2009), arXiv:0905.2975, Sec. 4.3, which defers the coefficients themselves to Leaver.
Correctness of the coefficients is therefore established empirically here: reproduce.py compares
the output with Berti's published Kerr tables and with the independent qnm package (Stein 2019)
and both agree to about 1e-10 in M*omega.
All public functions take and return the usual M = 1 quantities: chi = a/M and M*omega.

Angular sector (u = cos theta): S = exp(a w u) (1+u)^k1 (1-u)^k2 sum_n a_n (1+u)^n,
k1 = |m-s|/2, k2 = |m+s|/2, three-term recurrence with
  alpha_n = -2 (n+1)(n+2k1+1)
  beta_n  = n(n-1) + 2n(k1+k2+1-2aw) - [2aw(2k1+s+1) - (k1+k2)(k1+k2+1)] - [a^2 w^2 + s(s+1) + A]
  gamma_n = 2aw(n+k1+k2+s)
Radial sector (b = sqrt(1-4a^2)), Leaver's c0..c4 and
  alpha_n = n^2 + (c0+1)n + c0,  beta_n = -2n^2 + (c1+2)n + c3,  gamma_n = n^2 + (c2-3)n + c4 - c2 + 2.
Both continued-fraction conditions are imposed at once: for each trial omega the separation
constant A is solved from the angular condition (secant, inversion index l - max(|m|,|s|)),
then omega is solved from the radial condition (secant, Leaver inversion index n). Each continued
fraction is plainly truncated at depth N (no remainder estimate); the radial depth starts at 300 and
the angular depth at 60, and both are doubled together until the root moves by less than the
tolerance (1e-12 absolute in M*omega by default). The reported info gives the final depths and the
last change, and converged=False is returned (never hidden) if Nmax is reached first.

Initial guesses come from spin continuation starting at chi = 0 from the eikonal estimate
M w ~ (l + 1/2 - i (n + 1/2)) / sqrt(27), so no tabulated value is used to steer the solver.

Standard library only (cmath). Python 3.9+.
"""
from __future__ import annotations

import cmath
import math

S = -2


# ------------------------------------------------------------------ continued fractions
def _cf_inverted(alpha, beta, gamma, k, N):
    """Leaver's k-th inversion of a three-term-recurrence continued fraction:
    beta_k - a_{k-1} g_k / (beta_{k-1} - a_{k-2} g_{k-1} / (... beta_0))
           - a_k g_{k+1} / (beta_{k+1} - a_{k+1} g_{k+2} / (...)),
    with the infinite part truncated after depth N."""
    # downward (infinite) part
    t = 0j
    for j in range(N, k, -1):
        t = alpha(j - 1) * gamma(j) / (beta(j) - t)
    up = t
    # finite part
    f = 0j
    for j in range(0, k):
        f = alpha(j) * gamma(j + 1) / (beta(j) - f)
    # f now holds a_{k-1} g_k / (beta_{k-1} - ...)
    return beta(k) - f - up if k > 0 else beta(0) - up


def angular_cf(A, c, m, k, N=300):
    """Angular continued-fraction condition (Leaver units: c = a_L * omega_L = chi * M omega)."""
    s = S
    k1 = abs(m - s) / 2.0
    k2 = abs(m + s) / 2.0

    def al(n):
        return -2.0 * (n + 1) * (n + 2 * k1 + 1)

    def be(n):
        return (n * (n - 1) + 2 * n * (k1 + k2 + 1 - 2 * c)
                - (2 * c * (2 * k1 + s + 1) - (k1 + k2) * (k1 + k2 + 1))
                - (c * c + s * (s + 1) + A))

    def ga(n):
        return 2 * c * (n + k1 + k2 + s)

    return _cf_inverted(al, be, ga, k, N)


def radial_cf(wL, aL, A, m, n_inv, N=600):
    """Radial continued-fraction condition, Leaver units (2M = 1)."""
    s = S
    I = 1j
    b = math.sqrt(1 - 4 * aL * aL)
    q = wL / 2 - aL * m
    c0 = 1 - s - I * wL - (2 * I / b) * q
    c1 = -4 + 2 * I * wL * (2 + b) + (4 * I / b) * q
    c2 = s + 3 - 3 * I * wL - (2 * I / b) * q
    c3 = (wL * wL * (4 + 2 * b - aL * aL) - 2 * aL * m * wL - s - 1 + (2 + b) * I * wL - A
          + ((4 * wL + 2 * I) / b) * q)
    c4 = s + 1 - 2 * wL * wL - (2 * s + 3) * I * wL - ((4 * wL + 2 * I) / b) * q

    def al(j):
        return j * j + (c0 + 1) * j + c0

    def be(j):
        return -2 * j * j + (c1 + 2) * j + c3

    def ga(j):
        return j * j + (c2 - 3) * j + c4 - c2 + 2

    return _cf_inverted(al, be, ga, n_inv, N)


# ------------------------------------------------------------------ root finding
def _secant(f, x0, x1, tol=1e-14, maxit=100):
    f0, f1 = f(x0), f(x1)
    for _ in range(maxit):
        if f1 == f0:
            return x1
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        if abs(x2 - x1) <= tol * max(1.0, abs(x2)):
            return x2
        x0, f0, x1, f1 = x1, f1, x2, f(x2)
    raise RuntimeError("secant did not converge")


def separation_constant(c, l, m, A_guess, N=300):
    """Leaver angular separation constant A_{lm}(c), s = -2 (A -> l(l+1) - s(s+1) at c = 0)."""
    k = l - max(abs(m), abs(S))
    f = lambda A: angular_cf(A, c, m, k, N)
    A0 = complex(A_guess)
    return _secant(f, A0, A0 + 1e-6 + 1e-6j)


def _solve_at(chi, l, m, n, w_guess, A_guess, N_r, N_a):
    aL = chi / 2.0
    state = {"A": complex(A_guess)}

    def F(Mw):
        wL = 2 * Mw
        A = separation_constant(aL * wL, l, m, state["A"], N_a)
        state["A"] = A
        return radial_cf(wL, aL, A, m, n, N_r)

    w0 = complex(w_guess)
    w = _secant(F, w0, w0 * (1 + 1e-6) + 1e-7j)
    A = separation_constant(chi * w, l, m, state["A"], N_a)
    return w, A


def qnm(chi, l, m, n, w_guess, A_guess, tol=1e-12, N0=300, Na0=60, Nmax=1 << 17):
    """Converged (M omega, A) at spin chi from a guess; radial and angular truncation depths are
    doubled together until both omega and A move by less than tol (absolute).
    Returns (omega, A, info)."""
    if not 0.0 <= chi < 1.0:
        raise ValueError("need 0 <= chi < 1")
    N, Na = N0, Na0
    w1, A1 = _solve_at(chi, l, m, n, w_guess, A_guess, N, Na)
    while True:
        N, Na = 2 * N, 2 * Na
        w2, A2 = _solve_at(chi, l, m, n, w1, A1, N, Na)
        dw, dA = abs(w2 - w1), abs(A2 - A1)
        done = dw < tol and dA < tol
        if done or N >= Nmax:
            return w2, A2, {"radial_depth": N, "angular_depth": Na, "last_change_omega": dw,
                            "last_change_A": dA, "converged": done}
        w1, A1 = w2, A2


def eikonal_guess(l, n):
    return complex(l + 0.5, -(n + 0.5)) / math.sqrt(27.0)


def spin_sequence(l, m, n, chis, step=0.02, tol=1e-12):
    """Follow mode (l, m, n) from chi = 0 (eikonal guess) to each requested chi, with linear
    extrapolation in chi for the guess. Returns {chi: (omega, A, info)}."""
    targets = sorted(set(float(c) for c in chis))
    w, A, _ = qnm(0.0, l, m, n, eikonal_guess(l, n), l * (l + 1) - S * (S + 1), tol=tol)
    path = [(0.0, w, A)]
    out = {}
    if 0.0 in targets:
        out[0.0] = qnm(0.0, l, m, n, w, A, tol=tol)
    chi = 0.0
    for tgt in targets:
        while chi < tgt - 1e-15:
            h = step if (1 - chi) > 0.1 else step * max(0.05, (1 - chi) / 0.1)
            nxt = min(tgt, chi + h)
            if len(path) >= 2:
                (c0, w0_, A0_), (c1, w1_, A1_) = path[-2], path[-1]
                t = (nxt - c1) / (c1 - c0)
                wg, Ag = w1_ + t * (w1_ - w0_), A1_ + t * (A1_ - A0_)
            else:
                wg, Ag = path[-1][1], path[-1][2]
            w, A, info = qnm(nxt, l, m, n, wg, Ag, tol=1e-9, N0=200, Na0=40)
            path.append((nxt, w, A))
            chi = nxt
        if tgt != 0.0:
            out[tgt] = qnm(tgt, l, m, n, path[-1][1], path[-1][2], tol=tol)
    return out


# ------------------------------------------------------------------ physical units
# Nominal solar mass parameter (IAU 2015 Resolution B3): GM_sun = 1.3271244e20 m^3 s^-2; c exact.
GM_SUN = 1.3271244e20
C_LIGHT = 299792458.0
T_SUN = GM_SUN / C_LIGHT ** 3  # seconds, = 4.925490947...e-6


def f_tau(Mw, M_solar):
    """Ringdown frequency (Hz) and damping time (s) for (detector-frame) mass M_solar in solar masses."""
    tM = M_solar * T_SUN
    return Mw.real / (2 * math.pi * tM), tM / abs(Mw.imag)


if __name__ == "__main__":
    for (l, m, n) in [(2, 2, 0), (2, 2, 1), (3, 3, 0)]:
        res = spin_sequence(l, m, n, [0.0, 0.7, 0.9, 0.99])
        for chi, (w, A, info) in sorted(res.items()):
            print(l, m, n, chi, "%.12f %.12f" % (w.real, w.imag), "A=%.10f%+.10fj" % (A.real, A.imag), info)
