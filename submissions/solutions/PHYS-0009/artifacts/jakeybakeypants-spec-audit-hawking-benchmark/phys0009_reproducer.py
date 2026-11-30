#!/usr/bin/env python3
"""PHYS-0009 spec-audit reproducer: why the current criterion can be met trivially, and the
numbers behind a measurable replacement.

Everything below is computed here from CODATA constants (scipy.constants); nothing is fitted.
Parts 2 and 3 use a deliberately crude TOY (photons only, geometric-optics capture cross section
27 pi G^2 M^2 / c^4, no greybody factors, no other species, no QCD fragmentation). The toy is used
only to show (a) how much a model with unstated particle content can be off, and (b) generic
scaling laws (E^-3 time-integrated tail, T ~ tau^-1/3) that do not depend on the toy's prefactor.

1. Hawking temperature T_H = hbar c^3 / (8 pi G M k_B) for a range of masses, and the mass at
   which T_H equals the CMB temperature (2.7255 K). Any black hole heavier than that absorbs more
   CMB than it emits, so "detecting astrophysical Hawking radiation" from stellar or
   supermassive black holes is not a possible deliverable.
2. Toy lifetime and the toy mass expiring today, compared with the literature value of
   ~5e14 g (~5e11 kg) that full-Standard-Model emission gives (HAWC, arXiv:1911.04356).
3. Toy final-burst spectrum: instantaneous peak energy vs remaining lifetime tau, and the local
   spectral index of the time-integrated spectrum, which tends to -3 above the starting
   temperature. A thermality (Planck-shape) test on time-integrated burst data is the wrong test.
4. Upper-limit loophole: with zero events observed, the Poisson 99% upper limit is 4.605 events,
   and a model with burst rate density 0 (or anything below the published limits) is
   "consistent with" Fermi-LAT / HAWC limits. Consistency with an upper limit validates nothing.
5. Page-curve loophole: Haar-random pure states on n qubits (no gravity, no black hole) reproduce
   Page's average-entropy formula, i.e. a "reproducible Page curve" is obtained by a toy with no
   microstate theory in it.

Run:  python3 phys0009_reproducer.py   (a few seconds)
Writes phys0009_results.json next to the script.
"""
import json
import math
import os
import platform

import numpy as np
import scipy
from scipy import constants as C
from scipy import integrate, optimize, stats

hbar, c, G, kB = C.hbar, C.c, C.G, C.k
eV = C.e
YEAR = 365.25 * 86400.0
AGE_UNIVERSE_S = 13.787e9 * YEAR      # Planck 2018 age, used only as a reference time
M_SUN = 1.98847e30                    # IAU nominal solar mass, kg
T_CMB = 2.7255                        # K (Fixsen 2009)
LIT_M_STAR_KG = 5e11                  # ~5e14 g expiring today, HAWC arXiv:1911.04356 abstract
HAWC_UL = 3400.0                      # pc^-3 yr^-1, 99% CL, arXiv:1911.04356 abstract
FERMI_UL = 7.2e3                      # pc^-3 yr^-1, 99% CL, arXiv:1802.00100 abstract


def T_H(M):
    return hbar * c**3 / (8 * math.pi * G * M * kB)


# ---------- 1. temperatures ----------
masses = {
    "1e11 kg": 1e11,
    "5e11 kg (~PBH expiring today, literature)": 5e11,
    "1e15 kg": 1e15,
    "Moon (7.342e22 kg)": 7.342e22,
    "Earth (5.972e24 kg)": 5.972e24,
    "1 M_sun": M_SUN,
    "10 M_sun": 10 * M_SUN,
    "Sgr A* (4.3e6 M_sun)": 4.3e6 * M_SUN,
}
temps = {}
for name, M in masses.items():
    T = T_H(M)
    temps[name] = {
        "M_kg": M,
        "T_H_K": T,
        "kT_eV": kB * T / eV,
        "T_H_over_T_CMB": T / T_CMB,
        "peak_photon_energy_eV_planck_2.821kT": 2.821439 * kB * T / eV,
    }
M_cmb = hbar * c**3 / (8 * math.pi * G * kB * T_CMB)

# ---------- 2. toy lifetime ----------
SIGMA_SB = C.Stefan_Boltzmann
def toy_power(M):
    """Photons only, blackbody at T_H through capture cross section 27 pi G^2 M^2 / c^4."""
    A = 27 * math.pi * G**2 * M**2 / c**4
    return SIGMA_SB * T_H(M)**4 * A

# P = alpha / M^2  ->  dM/dt = -alpha / (M^2 c^2)  ->  t_life = M^3 c^2 / (3 alpha)
alpha = toy_power(1.0)  # W kg^2
def toy_lifetime(M):
    return M**3 * c**2 / (3 * alpha)
def toy_mass_remaining(tau):
    return (3 * alpha * tau / c**2) ** (1 / 3)

M_star_toy = toy_mass_remaining(AGE_UNIVERSE_S)

# ---------- 3. burst spectrum ----------
burst = []
for tau in [1e3, 1.0, 1e-3]:
    M = toy_mass_remaining(tau)
    T = T_H(M)
    burst.append({
        "tau_remaining_s": tau,
        "M_remaining_kg_toy": M,
        "kT_GeV_toy": kB * T / eV / 1e9,
        "instantaneous_peak_E_GeV_toy": 2.821439 * kB * T / eV / 1e9,
    })
r = burst[0]["kT_GeV_toy"] / burst[1]["kT_GeV_toy"]

# time-integrated photon spectrum from M0 to 0 (units dropped: only the shape matters)
# dN/dE dt  ∝ M^2 E^2 / (exp(E/kT(M)) - 1),  kT = kappa / M,  dt = M^2 dM c^2 / alpha
# => dN/dE ∝ E^2 ∫_0^M0 M^4 / (exp(E M / kappa) - 1) dM
M0 = 1.0
kappa = 1.0  # kT(M0) = 1 in these units
def integrated(E):
    f = lambda m: m**4 / np.expm1(E * m / kappa)
    with np.errstate(over="ignore"):
        val, _ = integrate.quad(f, 0, M0, limit=400, epsabs=0, epsrel=1e-10)
    return E**2 * val
slopes = {}
for E in [0.3, 1, 3, 10, 30, 100, 1000]:
    h = 1e-3
    s = (math.log(integrated(E * (1 + h))) - math.log(integrated(E * (1 - h)))) / (
        math.log(1 + h) - math.log(1 - h))
    slopes[f"E/kT0={E}"] = s
# compare: a single Planck spectrum's local index at E/kT = 10 (2 - x e^x/(e^x - 1))
planck_index_at_10 = 2 - 10 * math.exp(10) / math.expm1(10)

# ---------- 4. upper-limit loophole ----------
ul99 = optimize.brentq(lambda mu: math.exp(-mu) - 0.01, 0.1, 20)  # P(0 | mu) = 0.01
upper = {
    "poisson_99pct_UL_zero_observed_events": ul99,
    "one_sided_p_value_5_sigma": float(stats.norm.sf(5.0)),
    "HAWC_99pct_UL_burst_rate_pc3_yr": HAWC_UL,
    "FermiLAT_99pct_UL_burst_rate_pc3_yr": FERMI_UL,
    "trivial_models_consistent_with_both_limits": [
        "rho_dot = 0 (no PBHs)", f"rho_dot = {HAWC_UL/10:g} pc^-3 yr^-1",
        "any burst spectrum whose predicted counts are below the instrument sensitivity",
    ],
}

# ---------- 5. Page curve from Haar-random states ----------
def page_formula(m, n):
    """Page 1993 (gr-qc/9305007): average entropy of an m-dim subsystem, m <= n, mn total dim."""
    if m > n:
        m, n = n, m
    return sum(1.0 / k for k in range(n + 1, m * n + 1)) - (m - 1) / (2.0 * n)

rng = np.random.default_rng(20261130)
NQ, SAMPLES = 12, 20
page = []
max_dev = 0.0
for k in range(0, NQ + 1):
    ent = []
    for _ in range(SAMPLES):
        psi = rng.normal(size=2**NQ) + 1j * rng.normal(size=2**NQ)
        psi /= np.linalg.norm(psi)
        mat = psi.reshape(2**k, 2**(NQ - k))
        sv = np.linalg.svd(mat, compute_uv=False) ** 2
        sv = sv[sv > 1e-300]
        ent.append(float(-(sv * np.log(sv)).sum()))
    pf = page_formula(2**k, 2**(NQ - k))
    mean = float(np.mean(ent))
    max_dev = max(max_dev, abs(mean - pf))
    page.append({"radiation_qubits": k, "mean_S_nats": mean, "page_formula_nats": pf,
                 "naive_hawking_k_ln2": k * math.log(2)})

res = {
    "script": "phys0009_reproducer.py",
    "python": platform.python_version(),
    "numpy": np.__version__,
    "scipy": scipy.__version__,
    "constants": "scipy.constants (CODATA)",
    "part1_temperatures": temps,
    "part1_mass_where_T_H_equals_T_CMB_kg": M_cmb,
    "part1_M_cmb_over_moon_mass": M_cmb / 7.342e22,
    "part2_toy_photon_only_model": {
        "note": "photons only, geometric-optics cross section, no greybody, no other species",
        "toy_mass_expiring_after_13.787_Gyr_kg": M_star_toy,
        "literature_mass_expiring_today_kg": LIT_M_STAR_KG,
        "toy_over_literature": M_star_toy / LIT_M_STAR_KG,
        "toy_lifetime_of_5e11_kg_over_age_of_universe": toy_lifetime(LIT_M_STAR_KG) / AGE_UNIVERSE_S,
    },
    "part3_burst": {
        "final_seconds_toy": burst,
        "kT_ratio_tau_1e3_over_tau_1": r,
        "expected_ratio_from_tau^-1/3": (1e3 / 1.0) ** (-1 / 3),
        "time_integrated_local_spectral_index": slopes,
        "single_planck_local_index_at_E_over_kT_10": planck_index_at_10,
    },
    "part4_upper_limits": upper,
    "part5_page_curve_haar_random": {
        "qubits": NQ,
        "samples_per_cut": SAMPLES,
        "seed": 20261130,
        "max_abs_dev_from_page_formula_nats": max_dev,
        "curve": page,
    },
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phys0009_results.json")
with open(out, "w") as fh:
    json.dump(res, fh, indent=2)
print(json.dumps({
    "M_cmb_kg": M_cmb,
    "T_H_1Msun_K": temps["1 M_sun"]["T_H_K"],
    "T_H_SgrA_K": temps["Sgr A* (4.3e6 M_sun)"]["T_H_K"],
    "kT_5e11kg_GeV": temps["5e11 kg (~PBH expiring today, literature)"]["kT_eV"] / 1e9,
    "toy_M_star_kg": M_star_toy, "toy_over_lit": M_star_toy / LIT_M_STAR_KG,
    "burst": burst, "slopes": slopes, "planck_idx10": planck_index_at_10,
    "ul99": ul99, "page_max_dev": max_dev,
}, indent=1))
