import math
import random
import statistics


def ols_slope_and_t(x, y, df_extra=0):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((xi - mx) ** 2 for xi in x)
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    if sxx <= 1e-12:
        return 0.0, 0.0, 1.0
    b1 = sxy / sxx
    b0 = my - b1 * mx
    rss = sum((yi - (b0 + b1 * xi)) ** 2 for xi, yi in zip(x, y))
    df = n - 2 - df_extra
    se = math.sqrt((rss / df) / sxx)
    if se <= 1e-12:
        return b1, 0.0, 1.0
    t_stat = b1 / se
    p_val = math.erfc(abs(t_stat) / math.sqrt(2.0))
    return b1, t_stat, p_val


def residualize(target, covariate):
    n = len(target)
    mc = sum(covariate) / n
    mt = sum(target) / n
    scc = sum((ci - mc) ** 2 for ci in covariate)
    sct = sum((ci - mc) * (ti - mt) for ci, ti in zip(covariate, target))
    slope = sct / scc if scc > 1e-12 else 0.0
    intercept = mt - slope * mc
    return [ti - (intercept + slope * ci) for ci, ti in zip(covariate, target)]


def run_audit():
    rng = random.Random(20042)
    n_sites = 200
    n_trials = 300
    n_candidate_proxies = 20
    alpha = 0.05

    unconstrained_shopping_passes = 0
    bonferroni_corrected_passes = 0
    unadjusted_confounded_passes = 0
    effort_adjusted_passes = 0
    confounded_betas = []
    adjusted_betas = []

    for _ in range(n_trials):
        # Exploit 1: Multiple-metric shopping across M=20 unspecified citizen-science proxies
        # under exact null hypothesis (true causal effect = 0).
        x_null = [rng.gauss(0.0, 1.0) for _ in range(n_sites)]
        min_p = 1.0
        for _m in range(n_candidate_proxies):
            y_null = [rng.gauss(0.0, 1.0) for _ in range(n_sites)]
            _, _, p_val = ols_slope_and_t(x_null, y_null)
            if p_val < min_p:
                min_p = p_val
        if min_p < alpha:
            unconstrained_shopping_passes += 1
        if min_p < (alpha / n_candidate_proxies):
            bonferroni_corrected_passes += 1

        # Exploit 2: Citizen-science observer-effort confounding (true effect of participation = 0,
        # but spatial/reporting effort drives both participation intensity and reported counts).
        effort = [rng.gauss(0.0, 1.0) for _ in range(n_sites)]
        participation = [0.6 * e + rng.gauss(0.0, 1.0) for e in effort]
        reported_outcome = [0.6 * e + rng.gauss(0.0, 1.0) for e in effort]

        b_naive, _, p_naive = ols_slope_and_t(participation, reported_outcome)
        confounded_betas.append(b_naive)
        if p_naive < alpha:
            unadjusted_confounded_passes += 1

        part_perp = residualize(participation, effort)
        out_perp = residualize(reported_outcome, effort)
        b_adj, _, p_adj = ols_slope_and_t(part_perp, out_perp, df_extra=1)
        adjusted_betas.append(b_adj)
        if p_adj < alpha:
            effort_adjusted_passes += 1

    print("=== LIFE-20042 Spec Audit Quantitative Repro ===")
    print(f"Catalog verifier_repo status: verifiers/pending/life-20042 (unimplemented)")
    print(f"Monte Carlo null trials: {n_trials}, sites per trial: {n_sites}, true effect: 0.000")
    print(
        f"[Exploit 1 - Unconstrained Proxy Shopping, M={n_candidate_proxies}] "
        f"Null pass rate (p<0.05): {unconstrained_shopping_passes}/{n_trials} "
        f"({100.0 * unconstrained_shopping_passes / n_trials:.1f}%)"
    )
    print(
        f"[Fix 1 - Pre-registered / Bonferroni M={n_candidate_proxies}] "
        f"Null pass rate: {bonferroni_corrected_passes}/{n_trials} "
        f"({100.0 * bonferroni_corrected_passes / n_trials:.1f}%)"
    )
    print(
        f"[Exploit 2 - Unadjusted Observer-Effort Confounding] "
        f"Null pass rate (p<0.05): {unadjusted_confounded_passes}/{n_trials} "
        f"({100.0 * unadjusted_confounded_passes / n_trials:.1f}%), "
        f"mean apparent beta={statistics.mean(confounded_betas):.3f}"
    )
    print(
        f"[Fix 2 - Effort-Controlled Screening] "
        f"Null pass rate (p<0.05): {effort_adjusted_passes}/{n_trials} "
        f"({100.0 * effort_adjusted_passes / n_trials:.1f}%), "
        f"mean adjusted beta={statistics.mean(adjusted_betas):.3f}"
    )


if __name__ == "__main__":
    run_audit()
