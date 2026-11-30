#!/usr/bin/env python3
"""PHYS-0003 spec-audit reproducer: how much the Boltzmann-brain verdict depends on the
choice of measure, of Delta S and of the (unknown) vacuum decay rate.

Everything is an explicitly defined toy calculation in Hubble units (H_Lambda = 1). No result
here is a claim about the real multiverse; the point is that the problem statement leaves the
inputs that decide the verdict unspecified.

Inputs (stated, with sources):
  * Planck 2018 (arXiv:1807.06209, TT,TE,EE+lowE+lensing): H0 = 67.36 km/s/Mpc, Omega_L = 0.6847,
    age t0 = 13.797 Gyr.
  * CODATA constants from scipy.constants.
  * Standard molar entropy of liquid water at 298.15 K: 69.95 J/(mol K) (NIST Chemistry WebBook),
    used only to show an alternative (much smaller) reading of "Delta S of a brain".

Quantities:
  Lambda   = 3 Omega_L H0^2 / c^2,  H_L = H0 sqrt(Omega_L)  (asymptotic de Sitter rate)
  S_dS / k = 3 pi c^3 / (G hbar Lambda)           (Gibbons-Hawking horizon entropy)
  T_dS     = hbar H_L / (2 pi k)
  Delta S(m) = m c^2 / (k T_dS) = 2 pi m c^2 / (hbar H_L)  (horizon-entropy cost of a mass-m
                                  fluctuation, m << horizon mass; cf. hep-th/0208013)
  Gamma_BB = exp(-Delta S)   BB nucleation rate per Hubble 4-volume (prefactor dropped:
                              ln prefactor is O(100), negligible against Delta S >= 1e26)
  kappa    = vacuum decay rate per Hubble 4-volume (free parameter: not measured)
  n_OO     = ordinary observers per Hubble volume, produced once (placeholder 1e20)

Toy measures for one metastable de Sitter vacuum (ours):
  M1 causal patch (Bousso, hep-th/0605263): expected 4-volume of one patch before decay is
     (4pi/3) * 1/((4pi/3) kappa) = 1/kappa, so  ln R1 = -Delta S - ln kappa - ln n_OO.
  M2 global volume with proper-time cutoff T: surviving volume grows as exp(g t),
     g = 3 - (4pi/3) kappa (eternal iff kappa < 9/(4pi)),
     ln R2(T) = -Delta S + ln((e^{gT} - 1)/g) - ln n_OO   ->  +infinity as T -> infinity if g > 0.
  M3 stable dS (kappa = 0) with Poincare recurrences, counted over one recurrence time
     t_rec ~ exp(S_dS) per patch (hep-th/0208013):  ln R3 = S_dS - Delta S - ln n_OO.
  R = N_BB / N_OO; BB-dominated iff ln R > 0.

Run: python3 phys0003_reproducer.py   (well under a second). Writes phys0003_results.json.
"""
import json
import math
import os

import mpmath as mp
from scipy import constants as C

mp.mp.dps = 160  # enough digits that e.g. -2.5e69 + 1e50 is resolved exactly in the log domain

c, G, hbar, kB = C.c, C.G, C.hbar, C.k
Mpc = 1e6 * C.parsec
H0 = 67.36e3 / Mpc
OmL = 0.6847
t0 = 13.797e9 * C.Julian_year

Lam = 3 * OmL * H0**2 / c**2
HL = H0 * math.sqrt(OmL)
S_dS = 3 * math.pi * c**3 / (G * hbar * Lam)
T_dS = hbar * HL / (2 * math.pi * kB)
m_P = math.sqrt(hbar * c / G)


def dS_mass(m):
    return 2 * math.pi * m * c**2 / (hbar * HL)


water_S = 69.95 / 18.015e-3 * 1.0 / kB  # S/k of 1 kg liquid water at 298 K
dS_choices = {
    "1 kg (brain-mass fluctuation, Delta S = m c^2 / k T_dS)": dS_mass(1.0),
    "1e-15 kg (~bacterium-mass observer)": dS_mass(1e-15),
    "Planck mass observer": dS_mass(m_P),
    "thermodynamic entropy of 1 kg water at 298 K (alternative reading)": water_S,
}
ln_nOO = math.log(1e20)

# ln kappa grid (kappa per Hubble 4-volume). kappa=0 handled by M3.
ln_kappa_grid = [-1e2, -1e30, -1e50, -1e65, -1e100, -S_dS]


def lnR1(dS, lnk):
    return mp.mpf(-dS) - mp.mpf(lnk) - ln_nOO


def lnR2(dS, kappa, T):
    g = 3 - 4 * math.pi * kappa / 3
    return mp.mpf(-dS) + mp.log((mp.exp(g * T) - 1) / g) - ln_nOO


def lnR3(dS):
    return mp.mpf(S_dS) - mp.mpf(dS) - ln_nOO


def sgn(x):
    return "BB-dominated" if x > 0 else "ordinary observers dominate"


out = {
    "inputs": {
        "H0_km_s_Mpc": 67.36, "Omega_Lambda": OmL, "age_Gyr": 13.797,
        "source": "Planck 2018 VI, arXiv:1807.06209",
        "n_OO_per_Hubble_volume_placeholder": 1e20, "ln_n_OO": ln_nOO,
    },
    "de_Sitter": {
        "Lambda_m^-2": Lam,
        "H_Lambda_s^-1": HL,
        "S_dS_over_k": S_dS,
        "log10_S_dS": math.log10(S_dS),
        "T_dS_K": T_dS,
        "log10_log10_recurrence_time_hubble_units": math.log10(S_dS / math.log(10)),
        "age_in_Hubble_times_t0_H_Lambda": t0 * HL,
        "note": "survival of our vacuum for t0 ~ 0.8 Hubble times only bounds kappa to roughly kappa < O(1); "
                "kappa can be anything from O(1) down to 0 without conflicting with observation",
    },
    "Delta_S_choices": {k: v for k, v in dS_choices.items()},
    "Delta_S_spread_orders_of_magnitude": math.log10(max(dS_choices.values()) / min(dS_choices.values())),
}

# M1 table
m1 = []
for name, dS in dS_choices.items():
    for lnk in ln_kappa_grid:
        r = lnR1(dS, lnk)
        m1.append({"Delta_S": name, "ln_kappa": lnk, "ln_R1": mp.nstr(r, 6), "verdict": sgn(r)})
out["M1_causal_patch"] = m1

# M2: cutoff time at which BBs take over, for a tiny kappa (eternal) and a fast-decaying vacuum
m2 = []
for name, dS in dS_choices.items():
    kap = 1e-30
    g = 3 - 4 * math.pi * kap / 3
    T_star = (dS + ln_nOO + math.log(g)) / g  # where ln R2 crosses 0 (e^{gT} >> 1)
    m2.append({
        "Delta_S": name, "kappa": kap,
        "ln_R2_at_T_1e3": mp.nstr(lnR2(dS, kap, 1e3), 6),
        "cutoff_T_where_BBs_take_over_hubble_times": T_star,
        "limit_T_to_infinity": "+infinity (BB-dominated)",
    })
kfast = 1.0  # g = 3 - 4pi/3 < 0: not eternal
gf = 3 - 4 * math.pi * kfast / 3
m2.append({
    "kappa": kfast, "g": gf,
    "limit_ln_R2": {name: mp.nstr(mp.mpf(-dS) - mp.log(-gf) - ln_nOO, 6) for name, dS in dS_choices.items()},
    "verdict": "finite and negative: ordinary observers dominate only because the vacuum is not eternal",
})
out["M2_global_proper_time"] = m2

out["M3_stable_dS_recurrence"] = [
    {"Delta_S": name, "ln_R3": mp.nstr(lnR3(dS), 6), "verdict": sgn(lnR3(dS))} for name, dS in dS_choices.items()
]

# Flips: same physical inputs, different measure or different Delta S reading
lnk = -1e65
flips = {
    "fixed_ln_kappa": lnk,
    "M1_1kg": sgn(lnR1(dS_choices[list(dS_choices)[0]], lnk)),
    "M1_planck_mass": sgn(lnR1(dS_choices["Planck mass observer"], lnk)),
    "M1_water_entropy": sgn(lnR1(water_S, lnk)),
    "M2_1kg_kappa_1e-30_T_to_inf": "BB-dominated",
    "M1_1kg_kappa_1e-30": sgn(lnR1(dS_choices[list(dS_choices)[0]], math.log(1e-30))),
    "M3_1kg": sgn(lnR3(dS_choices[list(dS_choices)[0]])),
    "ln_R_gap_M1_1kg_vs_planck_mass": mp.nstr(lnR1(dS_choices["Planck mass observer"], lnk) - lnR1(dS_choices[list(dS_choices)[0]], lnk), 6),
}
out["verdict_flips"] = flips

# Trivial-satisfaction loophole: any finite proper-time cutoff in one causal patch below T_max
out["trivial_cutoff_loophole"] = {
    "statement": "M1 with a hand-picked cutoff T (Hubble times) and no decay: N_BB = (4pi/3) T e^{-Delta S}; "
                 "BB-free iff T < T_max",
    "log10_T_max": {name: float((mp.mpf(dS) + ln_nOO - mp.log(4 * mp.pi / 3)) / mp.log(10)) for name, dS in dS_choices.items()},
    "fiat_weight_measure": "a 'measure' that assigns zero weight to observers not preceded by low-entropy "
                           "evolution gives ln R = -infinity for any inputs; nothing in the current spec rules it out",
}
out["ln_n_OO_negligible"] = "ln n_OO = %.1f vs smallest Delta S = %.3g" % (ln_nOO, min(dS_choices.values()))

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "phys0003_results.json"), "w") as f:
    json.dump(out, f, indent=2, default=str)
print(json.dumps({k: out[k] for k in ("de_Sitter", "Delta_S_choices", "verdict_flips")}, indent=2, default=str))
print(json.dumps(out["M3_stable_dS_recurrence"], indent=1))
print(json.dumps(out["M2_global_proper_time"][:1], indent=1, default=str))
print(json.dumps(out["trivial_cutoff_loophole"]["log10_T_max"], indent=1))
