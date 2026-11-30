#!/usr/bin/env python3
"""PHYS-20313 numeric check of M(0++) = 8 Lambda_QCD (doi:10.5281/zenodo.19646567,
file O1-bethe_salpeter_resolution_patched.pdf, eqs. 6.7-6.10: M_SU(N) = (N^2-1) Lambda,
with Lambda = 213 +- 8 MeV 'in the MS scheme (with four active flavors)').

The formula is stated for pure SU(N) Yang-Mills, so the only consistent Lambda is the
pure-gauge (n_f = 0) Lambda-parameter of the same theory. References used (all checked
on export.arxiv.org on 2026-11-30):
  [MP99] Morningstar & Peardon, hep-lat/9901004, PRD 60 034509: r0 m(0++) = 4.21(11)(4),
         1730(50)(80) MeV with r0^-1 = 410(20) MeV.
  [CLSW] Capitani, Luescher, Sommer, Wittig, hep-lat/9810063, NPB 544 669: Lambda_MSbar^(0) = 0.602(48)/r0  (eq. 6.2).
  [LTW04] Lucini, Teper, Wenger, hep-lat/0404008, JHEP 0406:012, Table 14: continuum m(0++)/sqrt(sigma)
         SU(3) 3.55(7), SU(4) 3.36(6), SU(6) 3.25(9), SU(8) 3.55(12), SU(inf) 3.307(53).
  [ATT08] Allton, Teper, Trivini, arXiv:0803.1092, JHEP 0807:021: Lambda_MSbar/sqrt(sigma) = 0.503(2)(40) + 0.33(3)(3)/N^2 for N > 2.
  [PDG24] PDG 2024 QCD review (rev. Aug 2023): alpha_s(M_Z) = 0.1180 +- 0.0009.
Part C (Lambda^(n_f) of full QCD from alpha_s) is this script's own 4-loop running with
2-loop decoupling at mu = m_q(m_q), m_b = 4.18 GeV, m_c = 1.27 GeV, M_Z = 91.1876 GeV (standard
inputs, not re-verified here); it agrees with published Lambda^(n_f) values to within a few percent, enough to show the n_f dependence.
Standard library only; deterministic; runtime < 1 s.
"""
import json, math

Z3 = 1.2020569031595942

def betas(nf):
    b0 = (33 - 2 * nf) / (12 * math.pi)
    b1 = (153 - 19 * nf) / (24 * math.pi ** 2)
    b2 = (2857 - 5033 / 9 * nf + 325 / 27 * nf ** 2) / (128 * math.pi ** 3)
    b3 = (149753 / 6 + 3564 * Z3 - (1078361 / 162 + 6508 / 27 * Z3) * nf
          + (50065 / 162 + 6472 / 81 * Z3) * nf ** 2 + 1093 / 729 * nf ** 3) / (256 * math.pi ** 4)
    return b0, b1, b2, b3

def alpha_from_lambda(mu, lam, nf):  # PDG 4-loop asymptotic formula
    b0, b1, b2, b3 = betas(nf)
    t = math.log(mu * mu / (lam * lam)); L = math.log(t)
    return (1 / (b0 * t)) * (1 - b1 * L / (b0 ** 2 * t)
            + (b1 ** 2 * (L * L - L - 1) + b0 * b2) / (b0 ** 4 * t * t)
            - (b1 ** 3 * (L ** 3 - 2.5 * L * L - 2 * L + 0.5) + 3 * b0 * b1 * b2 * L - 0.5 * b0 ** 2 * b3) / (b0 ** 6 * t ** 3))

def lambda_from_alpha(mu, a, nf):
    lo, hi = 1e-4, mu / 2
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if alpha_from_lambda(mu, mid, nf) > a: hi = mid
        else: lo = mid
    return math.sqrt(lo * hi)

def run(a, mu0, mu1, nf, steps=4000):  # RK4 in ln mu^2
    b = betas(nf); f = lambda x: -x * x * (b[0] + b[1] * x + b[2] * x * x + b[3] * x ** 3)
    h = (math.log(mu1 ** 2) - math.log(mu0 ** 2)) / steps
    for _ in range(steps):
        k1 = f(a); k2 = f(a + h * k1 / 2); k3 = f(a + h * k2 / 2); k4 = f(a + h * k3)
        a += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
    return a

def lambdas(asmz, MZ=91.1876, mb=4.18, mc=1.27):
    L5 = lambda_from_alpha(MZ, asmz, 5)
    ab5 = run(asmz, MZ, mb, 5); ab4 = ab5 * (1 + 11 / 72 * (ab5 / math.pi) ** 2)
    L4 = lambda_from_alpha(mb, ab4, 4)
    ac4 = run(ab4, mb, mc, 4); ac3 = ac4 * (1 + 11 / 72 * (ac4 / math.pi) ** 2)
    L3 = lambda_from_alpha(mc, ac3, 3)
    return {5: L5 * 1000, 4: L4 * 1000, 3: L3 * 1000}

def tension(x, dx, y, dy):
    return (x - y) / math.hypot(dx, dy)

out = {"problem_id": "PHYS-20313", "claim": "M(0++) = 8 Lambda = 1704 +- 64 MeV with Lambda = 213 +- 8 MeV (MSbar, n_f = 4)"}

# A. SU(3) in units of r0 (no MeV conversion needed)
r0L, dr0L = 0.602, 0.048
r0m, dr0m = 4.21, math.hypot(0.11, 0.04)
pred = 8 * r0L; dpred = 8 * dr0L
out["A_SU3_r0_units"] = dict(
    r0_Lambda0=f"{r0L}({int(dr0L*1000)}) [CLSW]", r0_m0pp_lattice=f"4.21(11)(4) [MP99]",
    r0_times_8Lambda0=round(pred, 3), err=round(dpred, 3),
    lattice_m_over_Lambda0=round(r0m / r0L, 2), lattice_m_over_Lambda0_err=round(r0m / r0L * math.hypot(dr0m / r0m, dr0L / r0L), 2),
    tension_sigma=round(tension(pred, dpred, r0m, dr0m), 2),
    MeV_with_r0inv_410=dict(eight_Lambda0=round(pred * 410), lattice=1730))

# B. SU(N) scaling: formula M/Lambda = N^2-1 vs lattice (m/sqrt sigma)/(Lambda/sqrt sigma)
ltw = {3: (3.55, 0.07), 4: (3.36, 0.06), 6: (3.25, 0.09), 8: (3.55, 0.12), "inf": (3.307, 0.053)}
rows = []
for N, (m, dm) in ltw.items():
    inv = 0 if N == "inf" else 1 / N ** 2
    lam = 0.503 + 0.33 * inv; dlam = math.hypot(0.002, 0.040, math.hypot(0.03, 0.03) * inv)
    r = m / lam; dr = r * math.hypot(dm / m, dlam / lam)
    formula = math.inf if N == "inf" else N * N - 1
    rows.append(dict(N=N, lattice_m_over_LambdaMSbar=round(r, 2), err=round(dr, 2),
                     formula_N2_minus_1=("infinite" if N == "inf" else formula),
                     formula_over_lattice=("infinite" if N == "inf" else round(formula / r, 2))))
out["B_SU_N_scaling"] = dict(sources="[LTW04] Table 14 continuum; [ATT08] Lambda/sqrt(sigma) fit (N>2)", rows=rows)

# C. Which Lambda? full-QCD Lambda^(n_f) from alpha_s(M_Z)
c = lambdas(0.1180); lo = lambdas(0.1171); hi = lambdas(0.1189)
out["C_full_QCD_Lambda_by_nf"] = {f"nf={k}": dict(Lambda_MeV=round(c[k]), range_from_alpha_s_err=[round(lo[k]), round(hi[k])],
                                                  eight_Lambda_MeV=round(8 * c[k])) for k in (5, 4, 3)}
out["C_note"] = ("Lambda depends on scheme and n_f; 8*Lambda ranges over about %d-%d MeV for n_f = 5..3, and the "
                 "paper's 213 MeV is close to this script's n_f = 5 value (%d MeV), not its n_f = 4 value (%d MeV). "
                 "A pure Yang-Mills formula should use the n_f = 0 Lambda, part A." % (8 * c[5], 8 * c[3], c[5], c[4]))
out["findings"] = [
    "SU(3), consistent n_f = 0 Lambda: 8 r0 Lambda = %.2f(%.2f) vs lattice r0 m(0++) = 4.21(12): the formula is %.0f%% high, a %.1f-sigma tension; the lattice ratio m/Lambda^(0) is %.2f(%.2f), not 8."
    % (pred, dpred, (pred / r0m - 1) * 100, out["A_SU3_r0_units"]["tension_sigma"], r0m / r0L, out["A_SU3_r0_units"]["lattice_m_over_Lambda0_err"]),
    "SU(N): the formula's M/Lambda = N^2-1 grows as N^2 (15, 35, 63 for N = 4, 6, 8), while lattice m(0++)/Lambda_MSbar stays near 6.5 for every N up to N = infinity; at N = 8 the formula is about 9x the lattice value. This is the decisive test, independent of MeV units.",
    "The 0.35%% agreement with 1710 MeV comes from pairing a pure-gauge formula with a full-QCD Lambda value; with the n_f the paper states (4) this script gets 8 Lambda^(4) = %d MeV." % (8 * c[4]),
]
json.dump(out, open("results_glueball_8lambda.json", "w"), indent=1)
print(json.dumps(out, indent=1))
