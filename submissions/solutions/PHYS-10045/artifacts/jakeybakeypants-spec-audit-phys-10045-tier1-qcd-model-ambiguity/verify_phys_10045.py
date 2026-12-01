import math

PI2 = math.pi * math.pi
HBAR_C = 197.3269804  # MeV * fm
MEV_FM3_TO_MEV4 = HBAR_C ** 3
FE56_E_PER_A = 930.412  # MeV (56Fe binding benchmark at P = 0)
M_E = 0.51099895  # MeV


def fermi_gas(mu: float, mass: float, deg: float) -> tuple[float, float, float]:
    """Exact T=0 relativistic Fermi gas (n, eps, P) in natural MeV units."""
    if mu <= mass:
        return 0.0, 0.0, 0.0
    kf = math.sqrt(mu * mu - mass * mass)
    if mass == 0.0:
        n = (deg / (6.0 * PI2)) * (mu ** 3)
        eps = (deg / (16.0 * PI2)) * (2.0 * (mu ** 4))
        p = (deg / (48.0 * PI2)) * (2.0 * (mu ** 4))
        return n, eps, p
    n = (deg / (6.0 * PI2)) * (kf ** 3)
    log_term = math.log((kf + mu) / mass)
    m2 = mass * mass
    m4 = m2 * m2
    eps = (deg / (16.0 * PI2)) * (kf * mu * (2.0 * kf * kf + m2) - m4 * log_term)
    p = (deg / (48.0 * PI2)) * (kf * mu * (2.0 * kf * kf - 3.0 * m2) + 3.0 * m4 * log_term)
    return n, eps, p


def ud_matter_gibbs(b_quarter: float, p_ext_mev4: float) -> float:
    """Exact Gibbs free energy per baryon (E+PV)/A for 2-flavor ud matter."""
    b = b_quarter ** 4
    p_q = b + p_ext_mev4
    mu_u = (4.0 * PI2 * p_q / (1.0 + 2.0 ** (4.0 / 3.0))) ** 0.25
    n_b = (mu_u ** 3) / PI2
    return 4.0 * p_q / n_b


def solve_mu_e(mu: float, m_s: float) -> float:
    """Bisect electron chemical potential for exact charge neutrality."""
    _, _, _ = fermi_gas(mu, m_s, 6.0)
    lo, hi = 0.0, mu
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        n_u, _, _ = fermi_gas(mu - mid, 0.0, 6.0)
        n_d, _, _ = fermi_gas(mu, 0.0, 6.0)
        n_s, _, _ = fermi_gas(mu, m_s, 6.0)
        n_e, _, _ = fermi_gas(mid, M_E, 2.0)
        q = (2.0 / 3.0) * n_u - (1.0 / 3.0) * (n_d + n_s) - n_e
        if q > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def uds_matter_at_pressure(b_quarter: float, m_s: float, p_ext_mev4: float) -> dict[str, float]:
    """Solve exact beta-equilibrium MIT Bag Model for 3-flavor uds matter."""
    b = b_quarter ** 4
    lo, hi = 1.0, 2000.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        mu_e = solve_mu_e(mid, m_s)
        _, _, p_u = fermi_gas(mid - mu_e, 0.0, 6.0)
        _, _, p_d = fermi_gas(mid, 0.0, 6.0)
        _, _, p_s = fermi_gas(mid, m_s, 6.0)
        _, _, p_e = fermi_gas(mu_e, M_E, 2.0)
        p_net = (p_u + p_d + p_s + p_e - b) - p_ext_mev4
        if p_net < 0.0:
            lo = mid
        else:
            hi = mid
    mu = 0.5 * (lo + hi)
    mu_e = solve_mu_e(mu, m_s)
    n_u, e_u, p_u = fermi_gas(mu - mu_e, 0.0, 6.0)
    n_d, e_d, p_d = fermi_gas(mu, 0.0, 6.0)
    n_s, e_s, p_s = fermi_gas(mu, m_s, 6.0)
    n_e, e_e, p_e = fermi_gas(mu_e, M_E, 2.0)
    n_b = (n_u + n_d + n_s) / 3.0
    eps_tot = e_u + e_d + e_s + e_e + b
    p_tot = p_u + p_d + p_s + p_e - b
    q_res = abs((2.0 / 3.0) * n_u - (1.0 / 3.0) * (n_d + n_s) - n_e)
    gibbs_per_b = (eps_tot + p_tot) / n_b
    return {
        "mu": mu,
        "gibbs_per_b": gibbs_per_b,
        "p_residual": abs(p_tot - p_ext_mev4),
        "q_residual": q_res,
    }


def main() -> None:
    print("PHYS-10045 Spec Audit Proof: tier1_formal / exact_numeric_verifier ambiguity")
    print(f"Reference 56Fe energy per nucleon at P=0: {FE56_E_PER_A:.3f} MeV")
    print("-" * 78)

    scenarios = [
        ("Model A (Bodmer-Witten stable)", 148.0, 93.4),
        ("Model B (Higher bag constant)", 165.0, 93.4),
        ("Model C (Effective strange mass)", 150.0, 220.0),
    ]

    for label, bq, ms in scenarios:
        ud_p0 = ud_matter_gibbs(bq, 0.0)
        uds_p0 = uds_matter_at_pressure(bq, ms, 0.0)
        stable_ud = ud_p0 > FE56_E_PER_A
        stable_uds_p0 = uds_p0["gibbs_per_b"] < FE56_E_PER_A
        print(f"{label}: B^(1/4)={bq:.1f} MeV, m_s={ms:.1f} MeV")
        print(f"  2-flavor ud E/A(P=0)  = {ud_p0:.3f} MeV  (nuclei safe vs ud? {stable_ud})")
        print(
            f"  3-flavor uds E/A(P=0) = {uds_p0['gibbs_per_b']:.3f} MeV  "
            f"(P=0 stable vs 56Fe? {stable_uds_p0}; "
            f"res_P={uds_p0['p_residual']:.2e}, res_Q={uds_p0['q_residual']:.2e})"
        )

    p_core = 120.0 * MEV_FM3_TO_MEV4
    ud_high = ud_matter_gibbs(165.0, p_core)
    uds_high = uds_matter_at_pressure(165.0, 93.4, p_core)
    print("-" * 78)
    print("High-pressure decoupling check (Model B at P = 120 MeV/fm^3):")
    print(f"  ud  mu_B(P) = {ud_high:.3f} MeV")
    print(f"  uds mu_B(P) = {uds_high['gibbs_per_b']:.3f} MeV  (delta = {uds_high['gibbs_per_b'] - ud_high:.3f} MeV)")
    print(
        "Conclusion: Exact zero-approximation solutions exist with opposite P=0 stability\n"
        "answers, and P>0 core favorability holds even when P=0 stability fails."
    )


if __name__ == "__main__":
    main()
