"""Quantitative Spec Audit Repro for SOC-20342 (pure Python 3.12 stdlib)."""

import math
import random


SPEC = {
    "id": "SOC-20342",
    "title": "How Digital Inclusion Can Help Solve Grand Challenges",
    "domain": "Social Sciences",
    "field": "Sociology",
    "subfield": "Economic Sociology",
    "statement": (
        "Peer-reviewed open frontier (2021, 14 citations) in Sociology > "
        "Economic Sociology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20342",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical "
            "screening followed by experimental lab confirmation or expert review."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def mean(vals):
    return sum(vals) / len(vals)


def ols_simple(x, y):
    n = len(x)
    mx = mean(x)
    my = mean(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    sxy = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    beta = sxy / sxx
    alpha = my - beta * mx
    rss = sum((yi - (alpha + beta * xi)) ** 2 for xi, yi in zip(x, y))
    se = math.sqrt((rss / (n - 2)) / sxx)
    t_stat = beta / se
    p_val = math.erfc(abs(t_stat) / math.sqrt(2.0))
    return beta, se, t_stat, p_val


def ols_fwl_adjusted(d, y, w):
    n = len(d)
    md = mean(d)
    my = mean(y)
    mw = mean(w)
    sww = sum((wi - mw) ** 2 for wi in w)
    b_dw = sum((wi - mw) * (di - md) for wi, di in zip(w, d)) / sww
    b_yw = sum((wi - mw) * (yi - my) for wi, yi in zip(w, y)) / sww
    d_res = [(di - md) - b_dw * (wi - mw) for di, wi in zip(d, w)]
    y_res = [(yi - my) - b_yw * (wi - mw) for yi, wi in zip(y, w)]
    sxx = sum(dr * dr for dr in d_res)
    sxy = sum(dr * yr for dr, yr in zip(d_res, y_res))
    beta = sxy / sxx
    rss = sum((yr - beta * dr) ** 2 for dr, yr in zip(d_res, y_res))
    se = math.sqrt((rss / (n - 3)) / sxx)
    t_stat = beta / se
    p_val = math.erfc(abs(t_stat) / math.sqrt(2.0))
    return beta, se, t_stat, p_val


def demo_estimand_sign_reversal():
    rng = random.Random(20342)
    n = 2000
    true_causal_effect = -0.35
    w_list, d_list, y_list = [], [], []
    for _ in range(n):
        w = rng.gauss(0.0, 1.0)
        d = 0.80 * w + rng.gauss(0.0, 0.50)
        y = true_causal_effect * d + 1.20 * w + rng.gauss(0.0, 0.50)
        w_list.append(w)
        d_list.append(d)
        y_list.append(y)

    b_naive, se_naive, t_naive, p_naive = ols_simple(d_list, y_list)
    b_adj, se_adj, t_adj, p_adj = ols_fwl_adjusted(d_list, y_list, w_list)
    return {
        "true_causal_effect": true_causal_effect,
        "naive_beta": b_naive,
        "naive_se": se_naive,
        "naive_t": t_naive,
        "naive_p": p_naive,
        "adj_beta": b_adj,
        "adj_se": se_adj,
        "adj_t": t_adj,
        "adj_p": p_adj,
    }


def demo_proxy_shopping_fdr():
    rng = random.Random(20342)
    trials = 300
    num_proxies = 20
    n = 80
    t_crit = 1.9908
    false_discovery_trials = 0
    max_abs_t_sum = 0.0

    for _ in range(trials):
        d = [rng.gauss(0.0, 1.0) for _ in range(n)]
        md = mean(d)
        sxx = sum((di - md) ** 2 for di in d)
        trial_max_t = 0.0
        for _ in range(num_proxies):
            y = [rng.gauss(0.0, 1.0) for _ in range(n)]
            my = mean(y)
            syy = sum((yi - my) ** 2 for yi in y)
            sxy = sum((di - md) * (yi - my) for di, yi in zip(d, y))
            r = sxy / math.sqrt(sxx * syy)
            t_stat = abs(r) * math.sqrt((n - 2) / max(1e-12, 1.0 - r * r))
            if t_stat > trial_max_t:
                trial_max_t = t_stat
        if trial_max_t > t_crit:
            false_discovery_trials += 1
        max_abs_t_sum += trial_max_t

    empirical_fwer = false_discovery_trials / trials
    theoretical_fwer = 1.0 - (1.0 - 0.05) ** num_proxies
    return {
        "trials": trials,
        "num_proxies": num_proxies,
        "n": n,
        "empirical_fwer": empirical_fwer,
        "theoretical_fwer": theoretical_fwer,
        "mean_max_t": max_abs_t_sum / trials,
    }


def main():
    stmt_words = len(SPEC["statement"].split())
    verifier_pending = "pending" in SPEC["verification"]["verifier_repo"]
    tier = SPEC["verification"]["tier"]
    adapter = SPEC["verification"]["adapter"]

    print("=== SOC-20342 SPEC AUDIT REPRO ===")
    print(f"Statement word count: {stmt_words} (generic template, 0 observables)")
    print(f"Verification tier/adapter: {tier} / {adapter}")
    print(f"Verifier repo pending: {verifier_pending} ({SPEC['verification']['verifier_repo']})")
    print()

    res_sign = demo_estimand_sign_reversal()
    print("[1] Unspecified Estimand & Confounder Sign-Reversal (n=2000):")
    print(f"    True causal beta(D->Y | W) = {res_sign['true_causal_effect']:+.4f}")
    print(
        f"    Naive unadjusted beta      = {res_sign['naive_beta']:+.4f} "
        f"(SE={res_sign['naive_se']:.4f}, t={res_sign['naive_t']:+.2f}, p={res_sign['naive_p']:.2e})"
    )
    print(
        f"    Confounder-adjusted beta   = {res_sign['adj_beta']:+.4f} "
        f"(SE={res_sign['adj_se']:.4f}, t={res_sign['adj_t']:+.2f}, p={res_sign['adj_p']:.2e})"
    )
    assert res_sign["naive_beta"] > 0.5 and res_sign["adj_beta"] < -0.2
    assert res_sign["naive_p"] < 1e-6 and res_sign["adj_p"] < 1e-6
    print("    -> Opposite signs both reach p < 1e-6 under missing identification spec.")
    print()

    res_fdr = demo_proxy_shopping_fdr()
    print("[2] Construct / Proxy-Shopping Inflation Under Null (300 trials, M=20 proxies):")
    print(f"    Nominal alpha              = 0.0500")
    print(f"    Theoretical FWER (M=20)    = {res_fdr['theoretical_fwer']:.4f}")
    print(f"    Empirical FWER (M=20)      = {res_fdr['empirical_fwer']:.4f}")
    print(f"    Mean max |t| across M=20   = {res_fdr['mean_max_t']:.2f}")
    assert res_fdr["empirical_fwer"] > 0.50
    print("    -> >50% false-positive screening pass rate via post-hoc proxy selection.")


if __name__ == "__main__":
    main()
