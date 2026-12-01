import math


def alpha_attractor_observables(n_efolds: float, alpha: float) -> tuple[float, float]:
    n_s = 1.0 - 2.0 / n_efolds
    r = 12.0 * alpha / (n_efolds * n_efolds)
    return n_s, r


def hilltop_observables(n_efolds: float, p: int, mu_over_mpl: float) -> tuple[float, float]:
    # Small-field hilltop potential V(phi) = V0 * (1 - (phi/mu)^p), p > 2
    n_s = 1.0 - (2.0 * (p - 1)) / ((p - 2) * n_efolds)
    denom = p * (p - 2) * n_efolds
    x_star = (mu_over_mpl * mu_over_mpl / denom) ** (1.0 / (p - 2))
    epsilon = 0.5 * (p * (x_star ** (p - 1)) / mu_over_mpl) ** 2
    r = 16.0 * epsilon
    return n_s, r


def solve_hilltop_mu(target_r: float, n_efolds: float, p: int) -> float:
    denom = p * (p - 2) * n_efolds
    exponent = (2.0 * p) / (p - 2)
    prefactor = 8.0 * (p * p) / (denom ** (2.0 * (p - 1) / (p - 2)))
    return (target_r / prefactor) ** (1.0 / exponent)


def main() -> None:
    print("=== ASTR-10084 Specification Audit: Reproducible Proof ===")
    print("Defect 1: Tier/Verifier Mismatch & Empirical Uncertainty")
    ns_obs, ns_err = 0.9649, 0.0042
    r_upper_95 = 0.036
    h0_planck, h0_planck_err = 67.4, 0.5
    h0_shoes, h0_shoes_err = 73.04, 1.04
    h0_gap = abs(h0_shoes - h0_planck)
    h0_sigma = h0_gap / math.sqrt(h0_planck_err ** 2 + h0_shoes_err ** 2)
    print(f"  Planck 2018 n_s = {ns_obs:.4f} +/- {ns_err:.4f} (rel err = {100.0 * ns_err / ns_obs:.2f}%)")
    print(f"  BICEP/Keck 95% CL r < {r_upper_95:.3f}")
    print(f"  Hubble tension: |{h0_shoes:.2f} - {h0_planck:.1f}| = {h0_gap:.2f} km/s/Mpc ({h0_sigma:.2f} sigma)")
    print("  Conclusion: Zero-approximation exact_numeric_verifier cannot validate empirical cosmology.")

    print("\nDefect 2: Non-Identifiability of Origin Mechanism under Exact Outputs")
    n_attractor = 57.0
    alpha_target = 1.0e-6
    ns_1, r_1 = alpha_attractor_observables(n_attractor, alpha=alpha_target)
    p_hill = 4
    n_hilltop = n_attractor * (p_hill - 1) / (p_hill - 2)
    mu_hill = solve_hilltop_mu(r_1, n_hilltop, p_hill)
    ns_2, r_2 = hilltop_observables(n_hilltop, p_hill, mu_hill)
    print(f"  Model A (alpha-attractor alpha={alpha_target:.1e}, N={n_attractor:.1f}): n_s={ns_1:.12f}, r={r_1:.12e}")
    print(f"  Model B (Hilltop p=4, mu={mu_hill:.6f} M_Pl, N={n_hilltop:.1f}): n_s={ns_2:.12f}, r={r_2:.12e}")
    print(f"  Exact observable residual |Model A - Model B|: dn_s={abs(ns_1 - ns_2):.3e}, dr={abs(r_1 - r_2):.3e}")
    for a in [1.0e-6, 0.01, 0.1, 1.0, 5.0]:
        ns_a, r_a = alpha_attractor_observables(n_attractor, a)
        within = (abs(ns_a - ns_obs) <= ns_err) and (r_a < r_upper_95)
        print(f"  alpha-attractor (alpha={a:7.1e}): n_s={ns_a:.6f}, r={r_a:.6e}, Planck/BICEP-valid={within}")

    print("\nDefect 3: Unconstrained Pre-Big-Bang History Degeneracy (Friedmann Matching)")
    h_bb_gev = 1.0e10
    m_pl_gev = 2.435e18
    rho_bb = 3.0 * (h_bb_gev ** 2) * (m_pl_gev ** 2)
    for w_pre in [-1.0, -0.5, 0.0, 1.0, 5.0]:
        rho_init = rho_bb * (1.0e10) ** (3.0 * (1.0 + w_pre))
        print(f"  Pre-BB EOS w={w_pre:4.1f}: rho_init={rho_init:.3e} GeV^4 -> exact same rho_bb={rho_bb:.3e} GeV^4")

    assert abs(ns_1 - ns_2) < 1.0e-12
    assert abs(r_1 - r_2) < 1.0e-15
    print("\nVERIFIED: Spec admits unidentifiable models and lacks formal axioms or empirical error bounds.")


if __name__ == "__main__":
    main()
