import math
import random
import statistics


def normal_p_two_sided(z_val: float) -> float:
    return math.erfc(abs(z_val) / math.sqrt(2.0))


def two_sample_stats(treat: list[float], ctrl: list[float]) -> tuple[float, float, float]:
    n1 = len(treat)
    n2 = len(ctrl)
    m1 = statistics.fmean(treat)
    m2 = statistics.fmean(ctrl)
    v1 = statistics.variance(treat)
    v2 = statistics.variance(ctrl)
    pooled_sd = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / (n1 + n2 - 2))
    d_val = (m1 - m2) / pooled_sd if pooled_sd > 0.0 else 0.0
    se = math.sqrt(v1 / n1 + v2 / n2)
    z_val = (m1 - m2) / se if se > 0.0 else 0.0
    p_val = normal_p_two_sided(z_val)
    return d_val, z_val, p_val


def ols_slope_and_r2(x: list[float], y: list[float]) -> tuple[float, float, float, float]:
    mx = statistics.fmean(x)
    my = statistics.fmean(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    syy = sum((yi - my) ** 2 for yi in y)
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    beta = sxy / sxx
    r2 = (sxy * sxy) / (sxx * syy)
    n = len(x)
    resid_ss = syy - beta * sxy
    se_beta = math.sqrt((resid_ss / (n - 2)) / sxx)
    t_stat = beta / se_beta
    p_val = normal_p_two_sided(t_stat)
    return beta, r2, t_stat, p_val


def residualize(target: list[float], covar: list[float]) -> list[float]:
    mt = statistics.fmean(target)
    mc = statistics.fmean(covar)
    beta, _, _, _ = ols_slope_and_r2(covar, target)
    return [(ti - mt) - beta * (ci - mc) for ti, ci in zip(target, covar)]


def run_audit() -> None:
    rng = random.Random(20476)

    # 1. Endpoint-selection gaming under null effect (delta_true = 0)
    n_trials = 250
    n_per_group = 80
    n_endpoints = 12
    rho_common = math.sqrt(0.35)
    rho_noise = math.sqrt(0.65)

    uncorrected_passes = 0
    bonferroni_passes = 0
    max_spurious_d = 0.0
    min_spurious_p = 1.0

    for _ in range(n_trials):
        best_p = 1.0
        best_d = 0.0
        for m in range(n_endpoints):
            _ = m
        treat_cols = [[] for _ in range(n_endpoints)]
        ctrl_cols = [[] for _ in range(n_endpoints)]
        for _ in range(n_per_group):
            u_t = rng.gauss(0.0, 1.0)
            u_c = rng.gauss(0.0, 1.0)
            for m in range(n_endpoints):
                treat_cols[m].append(rho_common * u_t + rho_noise * rng.gauss(0.0, 1.0))
                ctrl_cols[m].append(rho_common * u_c + rho_noise * rng.gauss(0.0, 1.0))
        for m in range(n_endpoints):
            d_val, _, p_val = two_sample_stats(treat_cols[m], ctrl_cols[m])
            if p_val < best_p:
                best_p = p_val
                best_d = d_val
        if best_p < 0.05 and best_d > 0.0:
            uncorrected_passes += 1
        if best_p < (0.05 / n_endpoints) and best_d > 0.0:
            bonferroni_passes += 1
        if best_d > max_spurious_d:
            max_spurious_d = best_d
        if best_p < min_spurious_p:
            min_spurious_p = best_p

    uncorrected_rate = uncorrected_passes / n_trials
    bonferroni_rate = bonferroni_passes / n_trials

    # 2. Causal identifiability / trait-PA confounding under beta_savoring_true = 0
    n_obs = 500
    trait_pa = [rng.gauss(0.0, 1.0) for _ in range(n_obs)]
    savoring_s = [0.75 * t + 0.66 * rng.gauss(0.0, 1.0) for t in trait_pa]
    wellbeing_w = [0.70 * t + 0.71 * rng.gauss(0.0, 1.0) for t in trait_pa]

    beta_naive, r2_naive, t_naive, p_naive = ols_slope_and_r2(savoring_s, wellbeing_w)
    s_perp = residualize(savoring_s, trait_pa)
    w_perp = residualize(wellbeing_w, trait_pa)
    beta_adj, r2_adj, t_adj, p_adj = ols_slope_and_r2(s_perp, w_perp)

    print("=== SOC-20476 Spec Audit Quantitative Proof ===")
    print("[Exploit 1: Multi-Endpoint Selection under True Null Effect]")
    print(f"  Trials={n_trials}, N/group={n_per_group}, Unconstrained endpoints={n_endpoints}")
    print(f"  Naive positive pass rate (p<0.05, d>0): {uncorrected_rate:.3f}")
    print(f"  Bonferroni pass rate (p<{0.05/n_endpoints:.4f}, d>0): {bonferroni_rate:.3f}")
    print(f"  Peak spurious effect on null data: d={max_spurious_d:.3f}, p={min_spurious_p:.6f}")
    print("[Exploit 2: Trait-PA Confounding in Unadjusted Stage-1 Screening]")
    print(f"  True causal savoring->wellbeing slope: 0.000")
    print(f"  Naive unadjusted model: beta={beta_naive:.3f}, R2={r2_naive:.3f}, t={t_naive:.2f}, p={p_naive:.2e}")
    print(f"  Trait-adjusted model:   beta={beta_adj:.3f}, R2={r2_adj:.4f}, t={t_adj:.2f}, p={p_adj:.4f}")


if __name__ == "__main__":
    run_audit()
