#!/usr/bin/env python3
"""PHYS-21377 numeric check: the Zenodo paper's parameter-free mass-deficit formula
(doi:10.5281/zenodo.21870362, record version 21891414, file black0812_3.pdf, eq. 6)

    dM / M_min = (5 - 3*sqrt2)/7 + (5*sqrt2 - 6)/14 * chi + (5 - 3*sqrt2)/14 * chi^2

evaluated against two references that need no fitting:

 1. Equal-mass, non-spinning numerical relativity: Scheel et al., arXiv:0810.1767,
    Phys. Rev. D 79, 024003 (2009): M_f/M = 0.95162 +- 0.00002, chi_f = 0.68646 +- 0.00004
    (abstract checked on export.arxiv.org, 2026-11-30). M is the total initial mass.
 2. Extreme-mass-ratio limit (exact, test-particle): a small body of mass mu falling
    quasi-circularly onto a Kerr black hole radiates mu*(1 - E_ISCO(a)), with E_ISCO from
    Bardeen, Press & Teukolsky, ApJ 178, 347 (1972). This is the leading-order (in mu/M)
    radiated energy; for Schwarzschild it is 1 - sqrt(8/9) = 0.05719.

Standard library only; deterministic; runtime < 1 s.
"""
import json, math
from fractions import Fraction

S2 = math.sqrt(2.0)
C0 = (5 - 3 * S2) / 7
C1 = (5 * S2 - 6) / 14
C2 = (5 - 3 * S2) / 14

def paper_dM_over_Mmin(chi):
    return C0 + C1 * chi + C2 * chi * chi

# --- internal algebra of eqs. (3)-(4): lostA from the spherical-cap construction ---
CA = S2 / 2
TQ1 = TQ2 = (1 - CA ** 2) / 4
TJ0 = (1 - CA) / 2
lostA = (TQ1 + TQ2 - TJ0) / (1 - (1 - CA) * TJ0)
algebra_ok = abs(lostA - C0) < 1e-15

# --- 1. equal-mass non-spinning vs Scheel et al. 2009 ---
Mf_NR, dMf_NR = 0.95162, 0.00002
Erad_NR = 1 - Mf_NR                       # radiated fraction of total mass
Erad_paper = 0.5 * paper_dM_over_Mmin(0)  # M_min = M/2
Mf_paper = 1 - Erad_paper
equal_mass = dict(
    reference="Scheel et al. 2009, arXiv:0810.1767, PRD 79 024003",
    Mf_over_M_NR=Mf_NR, Mf_over_M_NR_err=dMf_NR,
    Erad_over_M_NR=round(Erad_NR, 6),
    Erad_over_M_paper=round(Erad_paper, 6),
    Mf_over_M_paper=round(Mf_paper, 6),
    paper_metric_last_pct=round(abs(Mf_paper - Mf_NR) / Mf_NR * 100, 3),
    paper_metric_lost_pct=round(abs(Mf_paper - Mf_NR) / Erad_NR * 100, 2),
    deviation_in_NR_sigma=round(abs(Mf_paper - Mf_NR) / dMf_NR, 0),
)

# --- 2. extreme-mass-ratio limit, Bardeen-Press-Teukolsky ISCO ---
def r_isco(a):  # a = spin of the big hole, + prograde, - retrograde; units of M
    z1 = 1 + (1 - a * a) ** (1 / 3) * ((1 + a) ** (1 / 3) + (1 - a) ** (1 / 3))
    z2 = math.sqrt(3 * a * a + z1 * z1)
    s = 1 if a >= 0 else -1
    return 3 + z2 - s * math.sqrt((3 - z1) * (3 + z1 + 2 * z2))

def E_isco(a):
    r = r_isco(a)
    v = 1 / math.sqrt(r)
    return (1 - 2 * v * v + a * v ** 3) / math.sqrt(1 - 3 * v * v + 2 * a * v ** 3)

emr = []
for a in (-0.9, -0.5, 0.0, 0.5, 0.9, 0.99):
    exact = 1 - E_isco(a)
    # The paper's deficit depends only on M_min and its own spin; in the test-particle
    # limit the small body's spin does not enter at leading order, so the paper predicts
    # dM/M_min = C0 for a non-spinning small body whatever the big hole's spin.
    pred = paper_dM_over_Mmin(0.0)
    emr.append(dict(big_hole_spin=a, Erad_over_mu_exact=round(exact, 5),
                    Erad_over_mu_paper_chi_small_0=round(pred, 5),
                    ratio_paper_over_exact=round(pred / exact, 3),
                    # generous alternative reading: insert the big hole's spin as chi
                    Erad_over_mu_paper_chi_eq_big_spin=round(paper_dM_over_Mmin(a), 5),
                    ratio_alt_over_exact=round(paper_dM_over_Mmin(a) / exact, 3)))
schw = 1 - math.sqrt(8 / 9)
assert abs(emr[2]["Erad_over_mu_exact"] - schw) < 1e-5

res = dict(
    problem_id="PHYS-21377",
    source="doi:10.5281/zenodo.21870362 (latest version record 21891414), eq. (6)",
    coefficients=dict(C0=C0, C1=C1, C2=C2),
    lostA_from_eqs_3_4=lostA, eq6_constant_matches_eqs_3_4=algebra_ok,
    equal_mass_nonspinning=equal_mass,
    extreme_mass_ratio_limit=emr,
    findings=[
        "Eqs. (3)-(4) do reduce to (5-3*sqrt2)/7 = %.6f: the algebra is internally consistent." % C0,
        "Equal mass, no spin: the formula gives E_rad/M = %.4f vs NR %.4f (Scheel et al.), i.e. %.1f%% too much radiated energy; M_f/M = %.5f vs 0.95162(2), a %.0f-sigma difference."
        % (Erad_paper, Erad_NR, (Erad_paper / Erad_NR - 1) * 100, Mf_paper, equal_mass["deviation_in_NR_sigma"]),
        "Test-particle limit: exact E_rad/mu = 1-sqrt(8/9) = %.5f (Schwarzschild); the formula gives %.5f, %.2fx too large, and it cannot follow the strong dependence on the big hole's spin (exact range %.3f to %.3f for a = -0.9..0.99). Even reading chi as the big hole's spin, the ratio runs from %.2f to %.2f."
        % (schw, C0, C0 / schw, emr[0]["Erad_over_mu_exact"], emr[-1]["Erad_over_mu_exact"], emr[0]["ratio_alt_over_exact"], emr[-1]["ratio_alt_over_exact"]),
        "The paper's own reported mean 'lost' error on SXS (9.54%) is of the same size as the equal-mass miss found here; it is a fit-quality statement, not a derivation that reproduces NR within its errors.",
    ],
    not_checked="The full SXS catalog (4041 runs) and GWTC-based statistics in the paper were not re-run here (catalog download not available from this environment).",
)
json.dump(res, open("results_mass_deficit.json", "w"), indent=1)
print(json.dumps(res, indent=1))
