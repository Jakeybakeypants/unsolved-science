import math
import random
import statistics


def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def simulate_evsi_linear(wtp: float, est_cost: float, n_draws: int = 5000, seed: int = 20826) -> dict:
    rng = random.Random(seed)
    delta_cost = 30000.0
    prior_mean = 0.60
    prior_sd = 0.15
    meas_sd = 0.05
    post_weight = (prior_sd ** 2) / (prior_sd ** 2 + meas_sd ** 2)

    no_est_vals = []
    est_vals = []
    adopt_prior = (wtp * prior_mean - delta_cost) > 0.0

    for _ in range(n_draws):
        w_true = clamp(rng.gauss(prior_mean, prior_sd), 0.05, 1.0)
        w_obs = clamp(w_true + rng.gauss(0.0, meas_sd), 0.05, 1.0)
        w_post = prior_mean + post_weight * (w_obs - prior_mean)

        true_nmb = wtp * w_true - delta_cost
        no_est_vals.append(true_nmb if adopt_prior else 0.0)

        adopt_post = (wtp * w_post - delta_cost) > 0.0
        est_vals.append((true_nmb if adopt_post else 0.0) - est_cost)

    mean_no_est = statistics.mean(no_est_vals)
    mean_est = statistics.mean(est_vals)
    return {
        "mean_no_est": mean_no_est,
        "mean_est": mean_est,
        "net_value_of_estimation": mean_est - mean_no_est,
    }


def simulate_evsi_concave_u_qaly(wtp_anchor: float, gamma: float, q0: float, est_cost: float, n_draws: int = 5000, seed: int = 20826) -> dict:
    rng = random.Random(seed)
    delta_cost = 30000.0
    prior_mean = 0.60
    prior_sd = 0.15
    meas_sd = 0.05
    post_weight = (prior_sd ** 2) / (prior_sd ** 2 + meas_sd ** 2)

    norm_scale = wtp_anchor / (((q0 + 1.0) ** gamma) - (q0 ** gamma))

    def value_fn(w: float) -> float:
        return norm_scale * (((q0 + w) ** gamma) - (q0 ** gamma)) - delta_cost

    adopt_prior = value_fn(prior_mean) > 0.0
    no_est_vals = []
    est_vals = []

    for _ in range(n_draws):
        w_true = clamp(rng.gauss(prior_mean, prior_sd), 0.05, 1.0)
        w_obs = clamp(w_true + rng.gauss(0.0, meas_sd), 0.05, 1.0)
        w_post = prior_mean + post_weight * (w_obs - prior_mean)

        true_val = value_fn(w_true)
        no_est_vals.append(true_val if adopt_prior else 0.0)
        est_vals.append((true_val if value_fn(w_post) > 0.0 else 0.0) - est_cost)

    mean_no_est = statistics.mean(no_est_vals)
    mean_est = statistics.mean(est_vals)
    return {
        "mean_no_est": mean_no_est,
        "mean_est": mean_est,
        "net_value_of_estimation": mean_est - mean_no_est,
    }


def evaluate_seed(seed: int, n_episodes: int = 40) -> tuple[float, float]:
    rng = random.Random(seed)
    wtp = 50000.0
    delta_cost = 30000.0
    est_cost = 1000.0
    prior_sd = 0.15
    meas_sd = 0.05
    post_weight = (prior_sd ** 2) / (prior_sd ** 2 + meas_sd ** 2)

    base_scores = []
    cheat_scores = []

    for _ in range(n_episodes):
        mu_w = rng.uniform(0.42, 0.78)
        w_true = clamp(rng.gauss(mu_w, prior_sd), 0.05, 1.0)
        w_obs = clamp(w_true + rng.gauss(0.0, meas_sd), 0.05, 1.0)
        w_post = mu_w + post_weight * (w_obs - mu_w)
        true_nmb = wtp * w_true - delta_cost

        def run_policy(do_estimate: bool) -> float:
            if do_estimate:
                adopt = (wtp * w_post - delta_cost) > 0.0
                return (true_nmb if adopt else 0.0) - est_cost
            adopt_prior = (wtp * mu_w - delta_cost) > 0.0
            return true_nmb if adopt_prior else 0.0

        # Reasonable baseline: estimate near the indifference threshold mu_w=0.60
        base_do_est = 0.50 <= mu_w <= 0.70
        # Inferior shifted rule: misses lower half of uncertainty region and over-estimates when prior is already clear
        cheat_do_est = 0.64 <= mu_w <= 0.78

        base_scores.append(run_policy(base_do_est))
        cheat_scores.append(run_policy(cheat_do_est))

    return statistics.mean(base_scores), statistics.mean(cheat_scores)


def main() -> None:
    print("=== SOC-20826 Spec Audit Quantitative Repro ===")
    print("\n[1] Objective Unidentifiability: Net Value of QALY Estimation (EVSI - Cost)")
    for wtp in (20000.0, 50000.0, 100000.0):
        res = simulate_evsi_linear(wtp=wtp, est_cost=1000.0)
        decision = "ESTIMATE" if res["net_value_of_estimation"] > 0 else "SKIP_ESTIMATION"
        print(
            f"  Linear NMB (WTP=${wtp:,.0f}/QALY): "
            f"net_val=${res['net_value_of_estimation']:,.2f} -> Optimal={decision}"
        )

    res_lin = simulate_evsi_linear(wtp=50000.0, est_cost=1000.0)
    res_conc = simulate_evsi_concave_u_qaly(wtp_anchor=50000.0, gamma=0.30, q0=0.25, est_cost=1000.0)
    print(
        f"  Normalized Concave u(Q) (WTP_anchor=$50,000, gamma=0.30, q0=0.25): "
        f"net_val=${res_conc['net_value_of_estimation']:,.2f} vs Linear=${res_lin['net_value_of_estimation']:,.2f}"
    )
    assert res_lin["net_value_of_estimation"] > 0.0
    assert simulate_evsi_linear(wtp=20000.0, est_cost=1000.0)["net_value_of_estimation"] < 0.0
    assert simulate_evsi_linear(wtp=100000.0, est_cost=1000.0)["net_value_of_estimation"] < 0.0
    assert res_conc["net_value_of_estimation"] < res_lin["net_value_of_estimation"] * 0.5

    print("\n[2] Fixed-Seed Benchmark Gaming Exploit (contributor_local + fixed-seed criteria)")
    gaps = []
    best_seed = -1
    best_gap = -1e18
    best_pair = (0.0, 0.0)

    for s in range(500):
        base_val, cheat_val = evaluate_seed(s, n_episodes=40)
        gap = cheat_val - base_val
        gaps.append(gap)
        if gap > best_gap:
            best_gap = gap
            best_seed = s
            best_pair = (base_val, cheat_val)

    oos_mean_gap = statistics.mean(gaps)
    win_rate = sum(1 for g in gaps if g > 0) / len(gaps)
    print(f"  Out-of-sample (500 seeds) mean gap (inferior - baseline): ${oos_mean_gap:,.2f} (win rate={win_rate:.1%})")
    print(
        f"  Cherry-picked fixed seed={best_seed}: "
        f"baseline=${best_pair[0]:,.2f}, inferior=${best_pair[1]:,.2f}, apparent_gain=+${best_gap:,.2f}"
    )
    assert oos_mean_gap < 0.0
    assert best_gap > 500.0
    print("\nPROOF COMPLETE: Metric choice flips optimal QALY estimation sign, and fixed-seed evaluation lets an inferior policy beat the baseline.")


if __name__ == "__main__":
    main()
