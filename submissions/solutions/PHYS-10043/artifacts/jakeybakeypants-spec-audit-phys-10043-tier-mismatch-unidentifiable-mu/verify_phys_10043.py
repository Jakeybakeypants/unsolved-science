from fractions import Fraction
import math

# Audit of PHYS-10043 ('Mu problem')
# Pure Python 3.12 stdlib proof using exact rational arithmetic (Fraction).

SPEC = {
    "id": "PHYS-10043",
    "title": "Mu problem",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/phys-10043",
    "statement": "A problem in supersymmetric theories, concerned with understanding the reasons for parameter values of the theory.",
}

MZ = Fraction(911876, 10000)  # PDG Z boson mass in GeV (91.1876)
MZ2 = MZ * MZ
TAN_BETA = Fraction(10, 1)
T2 = TAN_BETA * TAN_BETA
SIN_2BETA = (2 * TAN_BETA) / (1 + T2)

print("=== PHYS-10043 Spec Audit: Exact-Arithmetic EWSB & Fine-Tuning Exploit ===")
print(f"Catalog tier={SPEC['tier']}, adapter={SPEC['adapter']}, verifier={SPEC['verifier_repo']}")
print(f"Statement word count={len(SPEC['statement'].split())} (omits MSSM superpotential, EWSB, and naturalness bounds)\n")

# 1. Exact algebraic EWSB gaming across 16 orders of magnitude in |mu|
# (32 orders of magnitude in Barbieri-Giudice fine-tuning Delta_mu2)
mu_scales_gev = [100, 10**3, 10**6, 10**10, 10**15, 10**18]
results = []

for mu_val in mu_scales_gev:
    mu = Fraction(mu_val, 1)
    mu2 = mu * mu
    mHd2 = 2 * mu2
    # Solve tree-level MSSM EWSB condition for mHu2 with zero approximation
    mHu2 = (mHd2 - (T2 - 1) * (mu2 + MZ2 / 2)) / T2
    mA2 = mHu2 + mHd2 + 2 * mu2
    Bmu = (SIN_2BETA / 2) * mA2

    # Exact algebraic residuals
    mz2_reconstructed = 2 * ((mHd2 - mHu2 * T2) / (T2 - 1) - mu2)
    ewsb_residual = mz2_reconstructed - MZ2
    tadpole2_residual = Bmu - (SIN_2BETA / 2) * (mHu2 + mHd2 + 2 * mu2)

    # Physical vacuum stability and EWSB origin-destabilization checks
    d_flat_stable = mA2 > 2 * abs(Bmu)
    origin_destabilized = (mHu2 + mu2) * (mHd2 + mu2) < (Bmu * Bmu)

    # Barbieri-Giudice fine-tuning sensitivity: |d ln(MZ^2) / d ln(mu^2)|
    delta_mu2 = (2 * mu2) / MZ2

    assert ewsb_residual == Fraction(0, 1)
    assert tadpole2_residual == Fraction(0, 1)
    assert d_flat_stable and origin_destabilized

    results.append((mu_val, float(delta_mu2), ewsb_residual, tadpole2_residual))
    print(
        f"mu = {mu_val:>8.0e} GeV | EWSB residual = {ewsb_residual} | "
        f"Tadpole2 residual = {tadpole2_residual} | stable={d_flat_stable} | "
        f"Delta_mu2 = {float(delta_mu2):.3e}"
    )

ft_ratio = float(results[-1][1] / results[0][1])
print(f"\nFine-tuning inflation across exact zero-residual solutions: {ft_ratio:.2e}x")

# 2. UV-mechanism unidentifiability for a fixed target mu = 200 GeV
target_mu = Fraction(200, 1)
m_planck = Fraction(122, 10) * Fraction(10**18, 1)  # 1.22e19 GeV

# Giudice-Masiero: mu = c_GM * F / M_Pl
gm_pairs = [
    (Fraction(1, 10), Fraction(2000, 1) * m_planck),
    (Fraction(1, 1), Fraction(200, 1) * m_planck),
    (Fraction(5, 2), Fraction(80, 1) * m_planck),
]
# NMSSM: mu_eff = lambda * <S>
nmssm_pairs = [
    (Fraction(1, 10), Fraction(2000, 1)),
    (Fraction(1, 2), Fraction(400, 1)),
    (Fraction(7, 10), Fraction(2000, 7)),
]

for c_gm, f_susy in gm_pairs:
    assert (c_gm * f_susy) / m_planck - target_mu == Fraction(0, 1)
for lam, vev_s in nmssm_pairs:
    assert lam * vev_s - target_mu == Fraction(0, 1)

print(
    f"UV degeneracy check: {len(gm_pairs)} Giudice-Masiero & {len(nmssm_pairs)} NMSSM "
    f"parameterizations exactly yield mu = {target_mu} GeV (residual = 0)."
)
print("Conclusion: Spec admits zero-residual exact-numeric gaming and unidentifiable UV models.")
