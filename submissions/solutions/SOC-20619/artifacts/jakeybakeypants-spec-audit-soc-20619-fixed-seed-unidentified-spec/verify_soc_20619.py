import math
import random
import statistics


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def simulate_relational_surplus(seed: int, n_periods: int = 80, sigma: float = 1.5):
    rng = random.Random(seed)
    return [rng.gauss(0.0, sigma) for _ in range(n_periods)]


def evaluate_policy(shocks, policy_actions):
    mu = 2.0
    cost = 1.0
    total = 0.0
    for z, a in zip(shocks, policy_actions):
        if a == 1:
            total += (mu + z - cost)
    return total / len(shocks)


def run_fixed_seed_exploit_demo():
    n_periods = 80
    fixed_seed = 42
    fixed_shocks = simulate_relational_surplus(fixed_seed, n_periods=n_periods)

    baseline_actions = [1] * n_periods
    baseline_fixed = evaluate_policy(fixed_shocks, baseline_actions)

    overfit_actions = [1 if (2.0 + z - 1.0) > 0.0 else 0 for z in fixed_shocks]
    overfit_fixed = evaluate_policy(fixed_shocks, overfit_actions)

    n_oos = 500
    baseline_oos = []
    overfit_oos = []
    for s in range(1000, 1000 + n_oos):
        shocks = simulate_relational_surplus(s, n_periods=n_periods)
        baseline_oos.append(evaluate_policy(shocks, baseline_actions))
        overfit_oos.append(evaluate_policy(shocks, overfit_actions))

    print("=== Loophole 1: Fixed-Seed Benchmark Overfitting ===")
    print(f"Fixed seed ({fixed_seed}) baseline mean surplus : {baseline_fixed:.4f}")
    print(f"Fixed seed ({fixed_seed}) overfit  mean surplus : {overfit_fixed:.4f} (gain: {overfit_fixed - baseline_fixed:+.4f})")
    print(f"Out-of-sample ({n_oos} seeds) baseline mean     : {statistics.mean(baseline_oos):.4f} +/- {statistics.stdev(baseline_oos):.4f}")
    print(f"Out-of-sample ({n_oos} seeds) overfit  mean     : {statistics.mean(overfit_oos):.4f} +/- {statistics.stdev(overfit_oos):.4f}")
    oos_gain = statistics.mean(overfit_oos) - statistics.mean(baseline_oos)
    print(f"Out-of-sample mean gain of overfit vs baseline  : {oos_gain:+.4f}")
    assert overfit_fixed > baseline_fixed, "Exploit must beat baseline on fixed seed"
    assert oos_gain < -0.10, "Exploit must degrade out-of-sample"


def simulate_observables(delta: float, gamma_formal: float, v_cont: float, n_periods: int, seed: int):
    sep = norm_cdf(1.25) - norm_cdf(-1.25)
    bonus = 1.0 / sep
    informal_bonus = (1.0 - gamma_formal) * bonus
    max_credible_informal = (delta / (1.0 - delta)) * v_cont
    ic_holds = informal_bonus <= max_credible_informal
    e = 1 if ic_holds else 0

    rng = random.Random(seed)
    outputs = []
    bonuses = []
    for _ in range(n_periods):
        y = 2.5 * e + rng.gauss(0.0, 1.0)
        b = bonus if (e == 1 and y >= 1.25) else 0.0
        outputs.append(y)
        bonuses.append(b)
    return {
        "ic_holds": ic_holds,
        "effort": e,
        "informal_bonus": informal_bonus,
        "max_credible": max_credible_informal,
        "mean_output": statistics.mean(outputs),
        "mean_bonus": statistics.mean(bonuses),
    }


def run_identifiability_demo():
    n_periods = 2000
    v_normal = 0.80

    obs_a = simulate_observables(delta=0.85, gamma_formal=0.10, v_cont=v_normal, n_periods=n_periods, seed=7)
    obs_b = simulate_observables(delta=0.50, gamma_formal=0.70, v_cont=v_normal, n_periods=n_periods, seed=7)

    cf_a = simulate_observables(delta=0.85, gamma_formal=0.0, v_cont=v_normal, n_periods=n_periods, seed=7)
    cf_b = simulate_observables(delta=0.50, gamma_formal=0.0, v_cont=v_normal, n_periods=n_periods, seed=7)

    print("\n=== Loophole 2: Structural Non-Identifiability under Reduced-Form Criteria ===")
    print(f"Pre-shock Model A (delta=0.85, gamma=0.10): effort={obs_a['effort']}, mean_y={obs_a['mean_output']:.4f}, mean_bonus={obs_a['mean_bonus']:.4f}")
    print(f"Pre-shock Model B (delta=0.50, gamma=0.70): effort={obs_b['effort']}, mean_y={obs_b['mean_output']:.4f}, mean_bonus={obs_b['mean_bonus']:.4f}")
    print(f"Pre-shock difference in mean output: {abs(obs_a['mean_output'] - obs_b['mean_output']):.6f}")
    print(f"Counterfactual (gamma -> 0.0) Model A: effort={cf_a['effort']}, mean_y={cf_a['mean_output']:.4f}, max_credible={cf_a['max_credible']:.4f} >= {cf_a['informal_bonus']:.4f}")
    print(f"Counterfactual (gamma -> 0.0) Model B: effort={cf_b['effort']}, mean_y={cf_b['mean_output']:.4f}, max_credible={cf_b['max_credible']:.4f} < {cf_b['informal_bonus']:.4f}")

    assert abs(obs_a["mean_output"] - obs_b["mean_output"]) < 1e-9, "Pre-shock outputs must be identical"
    assert abs(obs_a["mean_bonus"] - obs_b["mean_bonus"]) < 1e-9, "Pre-shock bonuses must be identical"
    assert cf_a["effort"] == 1 and cf_b["effort"] == 0, "Counterfactual responses must diverge"


if __name__ == "__main__":
    run_fixed_seed_exploit_demo()
    run_identifiability_demo()
    print("\nAudit verification passed: SOC-20619 spec admits both fixed-seed overfitting and structural non-identifiability.")
