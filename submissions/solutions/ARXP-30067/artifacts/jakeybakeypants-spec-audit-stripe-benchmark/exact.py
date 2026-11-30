#!/usr/bin/env python3
"""Exact critical-percolation crossing probabilities for the L x L square, L -> infinity.

Free BC (Barros, Krapivsky, Redner, arXiv:0905.3521, Eq. 5):
  P(stripe) = 2 F_{h not v}(1) = 1/2 - (sqrt(3)/(2 pi)) ln(27/16).
  Cross-checked against Watts' formula: F_{h not v} = Cardy - Watts
  = (sqrt(3)/(2 pi)) eta 3F2(1,1,4/3; 2,5/3; eta), eta = 1/2 for the square
  (Cardy's horizontal-crossing probability is 1/2 there; computed too).
Periodic BC (torus; Pinson 1994 as written in BKR Eq. 6-7, with g = 2/3):
  P_{a,b}, cross-topology P_X; Olejarz-Krapivsky-Redner arXiv:1208.2944 Table I
  lists P_0 = 2P_{0,1} = 0.3388, P_1 = 2P_{1,1} = 0.04196, P_2 = 4P_{2,1} = 1.567e-4.
  pdftotext renders the fraction in BKR's Z_{m,n}(.;r) ambiguously; g = 2/3 is the
  value that reproduces OKR Table I, and with it P_0 + P_1 + P_2 + 2 P_X = 1 to ~1e-11 (P_4 ~ 2e-15 is the next term).
"""
import json
import mpmath as mp
mp.mp.dps = 30

def eta(q):
    return q ** (mp.mpf(1) / 24) * mp.nprod(lambda k: 1 - q ** k, [1, mp.inf])

def Zmn(m, n, g, r=1):
    return mp.sqrt(g / r) * mp.exp(-mp.pi * g * (m * m / r + n * n * r)) / eta(mp.exp(-2 * mp.pi * r)) ** 2

def P_ab(a, b, r=1, g=mp.mpf(2) / 3, M=40):
    s = 0
    for l in range(-M, M + 1):
        s += (Zmn(3 * a * l, 3 * b * l, g, r) - Zmn(2 * a * l, 2 * b * l, g, r)
              - Zmn((3 * l + 1) * a, (3 * l + 1) * b, g, r) / 2 - Zmn((3 * l + 2) * a, (3 * l + 2) * b, g, r) / 2
              + Zmn((2 * l + 1) * a, (2 * l + 1) * b, g, r))
    return s

def P_X(r=1, g=mp.mpf(8) / 3, M=30):
    def Zf(f):
        return f * sum(Zmn(f * m, f * n, g, r) for m in range(-M, M + 1) for n in range(-M, M + 1))
    return (Zf(1) - Zf(mp.mpf(1) / 2)) / 2

if __name__ == '__main__':
    half = mp.mpf(1) / 2
    free = half - mp.sqrt(3) / (2 * mp.pi) * mp.log(mp.mpf(27) / 16)
    watts = 2 * mp.sqrt(3) / (2 * mp.pi) * half * mp.hyp3f2(1, 1, mp.mpf(4) / 3, 2, mp.mpf(5) / 3, half)
    cardy = 3 * mp.gamma(mp.mpf(2) / 3) / mp.gamma(mp.mpf(1) / 3) ** 2 * half ** (mp.mpf(1) / 3) * mp.hyp2f1(mp.mpf(1) / 3, mp.mpf(2) / 3, mp.mpf(4) / 3, half)
    P0 = 2 * P_ab(0, 1); P1 = 2 * P_ab(1, 1); P2 = 4 * P_ab(2, 1); P3 = 4 * P_ab(3, 1); PX2 = 2 * P_X()
    out = {
        'free_stripe_closed_form': mp.nstr(free, 15),
        'free_stripe_via_watts': mp.nstr(watts, 15),
        'cardy_square_horizontal_crossing': mp.nstr(cardy, 15),
        'free_ground': mp.nstr(1 - free, 15),
        'periodic_P0_straight_stripe': mp.nstr(P0, 15),
        'periodic_P1_diagonal_11': mp.nstr(P1, 15),
        'periodic_P2_21': mp.nstr(P2, 15),
        'periodic_P3_31': mp.nstr(P3, 15),
        'periodic_2PX_cross': mp.nstr(PX2, 15),
        'periodic_sum_rule_residual': mp.nstr(1 - P0 - P1 - P2 - P3 - PX2, 5),
        'periodic_ground_eventually_nn': mp.nstr(1 - P0, 15),
    }
    print(json.dumps(out, indent=1))
    json.dump(out, open('exact_values.json', 'w'), indent=1)
