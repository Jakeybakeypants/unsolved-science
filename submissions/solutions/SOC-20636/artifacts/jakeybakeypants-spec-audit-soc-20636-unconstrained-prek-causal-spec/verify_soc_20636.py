import math
import random
import statistics


def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def two_sided_p(t_stat: float) -> float:
    return max(1e-300, 2.0 * (1.0 - normal_cdf(abs(t_stat))))


def diff_in_means(treated: list[float], control: list[float]) -> tuple[float, float, float]:
    n1 = len(treated)
    n0 = len(control)
    m1 = statistics.fmean(treated)
    m0 = statistics.fmean(control)
    v1 = statistics.variance(treated)
    v0 = statistics.variance(control)
    se = math.sqrt(v1 / n1 + v0 / n0)
    est = m1 - m0
    t_stat = est / se if se > 0.0 else 0.0
    return est, se, two_sided_p(t_stat)


def main() -> None:
    rng = random.Random(42)
    n = 1200

    print("=== SOC-20636 Spec Audit Quantitative Repro ===")

    # 1. Unconstrained Causal Identification: Observational confounding under true null (tau = 0.00)
    obs_treated: list[float] = []
    obs_control: list[float] = []
    for _ in range(n):
        u = rng.gauss(0.0, 1.0)
        p_treat = 1.0 / (1.0 + math.exp(-0.9 * u))
        d = 1 if rng.random() < p_treat else 0
        y = 0.65 * u + 0.0 * d + rng.gauss(0.0, 0.7)
        if d == 1:
            obs_treated.append(y)
        else:
            obs_control.append(y)
    est_obs, se_obs, p_obs = diff_in_means(obs_treated, obs_control)
    print(
        f"[1] Unconstrained identification (true tau=0.00 SD): "
        f"naive est={est_obs:+.4f} SD (SE={se_obs:.4f}, p={p_obs:.3e})"
    )

    # 2. Horizon / Endpoint Switching: Kindergarten immediate gain vs Grade 3 fade-out
    k_t, k_c, g3_t, g3_c = [], [], [], []
    for i in range(n):
        d = 1 if i < n // 2 else 0
        y_k = 0.35 * d + rng.gauss(0.0, 1.0)
        y_g3 = 0.0 * d + rng.gauss(0.0, 1.0)
        if d == 1:
            k_t.append(y_k)
            g3_t.append(y_g3)
        else:
            k_c.append(y_k)
            g3_c.append(y_g3)
    est_k, se_k, p_k = diff_in_means(k_t, k_c)
    est_g3, se_g3, p_g3 = diff_in_means(g3_t, g3_c)
    print(
        f"[2a] Endpoint horizon switching (same RCT): "
        f"Kindergarten est={est_k:+.4f} SD (p={p_k:.3e}) vs "
        f"Grade3 est={est_g3:+.4f} SD (p={p_g3:.3e})"
    )

    # 2b. Uncorrected multiple outcome / subgroup shopping under pure Grade 3 null
    trials = 200
    n_mc = 150
    k_outcomes = 12
    false_positives = 0
    for _ in range(trials):
        min_p = 1.0
        for _ in range(k_outcomes):
            t_grp = [rng.gauss(0.0, 1.0) for _ in range(n_mc // 2)]
            c_grp = [rng.gauss(0.0, 1.0) for _ in range(n_mc // 2)]
            _, _, p_val = diff_in_means(t_grp, c_grp)
            if p_val < min_p:
                min_p = p_val
        if min_p < 0.05:
            false_positives += 1
    fwer = false_positives / trials
    theoretical_fwer = 1.0 - (0.95 ** k_outcomes)
    print(
        f"[2b] Unadjusted shopping across {k_outcomes} null endpoints (p<0.05): "
        f"empirical FWER={fwer:.3f} (theoretical={theoretical_fwer:.3f})"
    )

    # 3. Counterfactual Substitution Ambiguity (home care vs alternative center care)
    for sub_rate in (0.10, 0.50, 0.80):
        sub_t, sub_c = [], []
        for i in range(n):
            if i < n // 2:
                sub_t.append(0.40 + rng.gauss(0.0, 1.0))
            else:
                alt_gain = 0.38 if rng.random() < sub_rate else 0.0
                sub_c.append(alt_gain + rng.gauss(0.0, 1.0))
        est_sub, se_sub, p_sub = diff_in_means(sub_t, sub_c)
        print(
            f"[3] Counterfactual center-care rate={sub_rate:.0%}: "
            f"ITT est={est_sub:+.4f} SD (SE={se_sub:.4f}, p={p_sub:.3e})"
        )

    # 4. Catalog & Verifier Metadata Mismatch Summary
    statement = (
        "Peer-reviewed open frontier (2021, 8 citations) in Education > Early "
        "Childhood Education. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    )
    print(
        f"[4] Metadata audit: tier='tier3_hybrid_lab' mismatched to Social Sciences; "
        f"verifier='verifiers/pending/soc-20636'; statement_chars={len(statement)} "
        f"with 0 estimands, 0 horizons, and 0 quantitative thresholds."
    )


if __name__ == "__main__":
    main()
