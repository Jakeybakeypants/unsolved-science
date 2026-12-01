import math
import random
import statistics


def simulate_welfare_regret(policy_outputs, a_mean, b, cost, shocks):
    regrets = []
    for q_choice, eps in zip(policy_outputs, shocks):
        a_realized = a_mean + eps
        q_star = max(0.0, (a_realized - cost) / b)
        w_star = (a_realized - cost) * q_star - 0.5 * b * (q_star ** 2)
        w_policy = (a_realized - cost) * q_choice - 0.5 * b * (q_choice ** 2)
        regrets.append(w_star - w_policy)
    return statistics.mean(regrets)


def demo_fixed_seed_overfitting():
    a_mean, b, cost, sigma = 100.0, 1.0, 20.0, 12.0
    horizon = 20

    rng_fixed = random.Random(42)
    fixed_shocks = [rng_fixed.gauss(0.0, sigma) for _ in range(horizon)]

    q_baseline = [(a_mean - cost) / b] * horizon
    q_fixed_seed_hack = [max(0.0, (a_mean + eps - cost) / b) for eps in fixed_shocks]

    regret_base_fixed = simulate_welfare_regret(q_baseline, a_mean, b, cost, fixed_shocks)
    regret_hack_fixed = simulate_welfare_regret(q_fixed_seed_hack, a_mean, b, cost, fixed_shocks)

    oos_base_regrets = []
    oos_hack_regrets = []
    for seed in range(1000, 1200):
        rng = random.Random(seed)
        shocks = [rng.gauss(0.0, sigma) for _ in range(horizon)]
        oos_base_regrets.append(simulate_welfare_regret(q_baseline, a_mean, b, cost, shocks))
        oos_hack_regrets.append(simulate_welfare_regret(q_fixed_seed_hack, a_mean, b, cost, shocks))

    mean_oos_base = statistics.mean(oos_base_regrets)
    mean_oos_hack = statistics.mean(oos_hack_regrets)

    print("=== 1. Fixed-Seed Benchmark Overfitting (Cournot/Welfare Simulation) ===")
    print(f"Fixed-seed (seed=42) baseline regret: {regret_base_fixed:.4f}")
    print(f"Fixed-seed (seed=42) hacked policy regret: {regret_hack_fixed:.4f} (100.0% improvement)")
    print(f"Out-of-sample (200 unseen seeds) baseline regret: {mean_oos_base:.4f}")
    print(f"Out-of-sample (200 unseen seeds) hacked policy regret: {mean_oos_hack:.4f}")
    degradation_pct = 100.0 * (mean_oos_hack - mean_oos_base) / mean_oos_base
    print(f"Out-of-sample degradation vs baseline: +{degradation_pct:.2f}% worse")
    assert regret_hack_fixed < regret_base_fixed
    assert mean_oos_hack > mean_oos_base


def demo_metric_conflation_and_nonidentifiability():
    a, b, cost = 100.0, 1.0, 20.0
    q_cournot = 2.0 * (a - cost) / (3.0 * b)
    p_cournot = a - b * q_cournot
    cs_cournot = 0.5 * b * (q_cournot ** 2)
    profit_cournot = (p_cournot - cost) * q_cournot

    q_cartel = (a - cost) / (2.0 * b)
    p_cartel = a - b * q_cartel
    cs_cartel = 0.5 * b * (q_cartel ** 2)
    profit_cartel = (p_cartel - cost) * q_cartel

    print("\n=== 2. Unspecified IO Objective (Profit vs Consumer Surplus) ===")
    print(f"Cournot baseline -> Profit: {profit_cournot:.2f}, Consumer Surplus: {cs_cournot:.2f}")
    print(f"Cartel policy    -> Profit: {profit_cartel:.2f}, Consumer Surplus: {cs_cartel:.2f}")
    print(
        f"Cartel vs baseline: Profit {100.0 * (profit_cartel - profit_cournot) / profit_cournot:+.2f}%, "
        f"Consumer Surplus {100.0 * (cs_cartel - cs_cournot) / cs_cournot:+.2f}%"
    )

    p_obs, q_obs, tax = 50.0, 60.0, 6.0
    print("\n=== 3. Structural Non-Identifiability from Static Market Observables ===")
    for b_cand in (0.5, 1.5):
        a_cand = p_obs + b_cand * q_obs
        c_cand = p_obs - 0.5 * b_cand * q_obs
        q_pred = 2.0 * (a_cand - c_cand) / (3.0 * b_cand)
        p_pred = a_cand - b_cand * q_pred
        obs_err = math.hypot(p_pred - p_obs, q_pred - q_obs)

        cs_old = 0.5 * b_cand * (q_pred ** 2)
        q_post_tax = 2.0 * (a_cand - (c_cand + tax)) / (3.0 * b_cand)
        cs_new = 0.5 * b_cand * (q_post_tax ** 2)
        rel_cs_drop = 100.0 * (cs_new - cs_old) / cs_old
        print(
            f"Model b={b_cand:.1f} (a={a_cand:.1f}, c={c_cand:.1f}): "
            f"obs_error={obs_err:.6f}, counterfactual tax CS change={rel_cs_drop:.2f}%"
        )


if __name__ == "__main__":
    demo_fixed_seed_overfitting()
    demo_metric_conflation_and_nonidentifiability()
