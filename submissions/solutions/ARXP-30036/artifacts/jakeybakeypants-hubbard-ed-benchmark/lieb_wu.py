"""Lieb-Wu ground-state energy per site of the 1D Hubbard model at half filling.

H = -sum_{<ij>,sigma} c+_{i sigma} c_{j sigma} + U sum_i n_{i up} n_{i dn}  (t = 1)

    E0 / N_a = -4 * int_0^inf J0(w) J1(w) / ( w (1 + exp(w U / 2)) ) dw

Source: E.H. Lieb and F.Y. Wu, Phys. Rev. Lett. 20, 1445 (1968),
doi:10.1103/PhysRevLett.20.1445; the same formula is the boxed eq.
(gstateenergy) of Lieb & Wu, "The one-dimensional Hubbard model: a
reminiscence", Physica A 321, 1 (2003), arXiv:cond-mat/0207529, whose
Hamiltonian is T sum c+c + U sum n n with T = -1.
Limits used as checks: U -> 0 gives -4/pi; U -> inf gives -4 ln2 / U.
"""
from __future__ import annotations

import mpmath as mp


def lieb_wu_energy(U, dps: int = 30):
    U = mp.mpf(U)
    with mp.workdps(dps):
        f = lambda w: mp.besselj(0, w) * mp.besselj(1, w) / (w * (1 + mp.exp(w * U / 2)))
        # integrand ~ w^0 near 0 (J1(w)/w -> 1/2); split at multiples of pi for the oscillation
        upper = max(mp.mpf(60), 2 * (dps + 10) * mp.log(10) / U if U > 0 else mp.mpf(60))
        pts = [mp.mpf(0)] + [k * mp.pi for k in range(1, int(upper / mp.pi) + 2)]
        val = mp.quad(f, pts)
        if U == 0:
            val += mp.quadosc(f, [pts[-1], mp.inf], period=mp.pi)
        return -4 * val


def checks() -> dict:
    e_small = lieb_wu_energy(0)
    big = mp.mpf(200)
    e_big = lieb_wu_energy(big)
    return {
        "E(U=0) + 4/pi": float(e_small + 4 / mp.pi),
        "E(U=200) * U / (-4 ln 2)": float(e_big * big / (-4 * mp.log(2))),
    }


if __name__ == "__main__":
    for U in (1, 2, 4, 8):
        print(U, mp.nstr(lieb_wu_energy(U), 15))
    print(checks())
