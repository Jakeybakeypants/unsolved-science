import math
import random
import statistics

def simulate_null_policy(seed: int, n_periods: int = 50) -> float:
    """Null policy model with zero true expected improvement over baseline (mu = 0.0)."""
    rng = random.Random(seed)
    gains = [rng.gauss(0.0, 1.0) for _ in range(n_periods)]
    return statistics.mean(gains)

def main() -> None:
    baseline_score = 0.0
    n_periods = 50
    num_candidate_seeds = 1000

    # 1. Multi-seed evaluation of a zero-skill null model
    all_scores = [simulate_null_policy(seed, n_periods) for seed in range(num_candidate_seeds)]
    mean_across_seeds = statistics.mean(all_scores)
    std_across_seeds = statistics.stdev(all_scores)
    pass_rate = sum(1 for s in all_scores if s > baseline_score) / num_candidate_seeds

    # 2. Fixed-seed gaming permitted by 'fixed-seed benchmark container beating baseline'
    best_seed = max(range(num_candidate_seeds), key=lambda s: all_scores[s])
    best_score = all_scores[best_seed]
    se = 1.0 / math.sqrt(n_periods)
    z_stat = (best_score - baseline_score) / se

    # 3. Objective ambiguity exploit: missing observable allows sign flip on same data
    rng_obs = random.Random(42)
    incomes_a = [rng_obs.uniform(80.0, 120.0) for _ in range(100)]
    incomes_b = [10.0] * 90 + [1010.0] * 10
    mean_a, mean_b = statistics.mean(incomes_a), statistics.mean(incomes_b)
    gini_proxy_a = statistics.pstdev(incomes_a) / mean_a
    gini_proxy_b = statistics.pstdev(incomes_b) / mean_b

    print("=== SOC-20469 Spec Audit Repro ===")
    print(f"Null model true expected gain: 0.0000")
    print(f"1000-seed empirical mean: {mean_across_seeds:.4f} (std={std_across_seeds:.4f})")
    print(f"Unadjusted pass rate (> 0.0): {pass_rate * 100:.1f}%")
    print(f"Cherry-picked fixed seed={best_seed}: score={best_score:.4f} (z={z_stat:.2f}, beats baseline)")
    print(f"Mean income (Regime A vs B): {mean_a:.2f} vs {mean_b:.2f} (B wins on mean)")
    print(f"Inequality CV (Regime A vs B): {gini_proxy_a:.3f} vs {gini_proxy_b:.3f} (A wins on equity)")

    assert best_score > baseline_score and z_stat > 2.5, "Fixed-seed gaming failed"
    assert abs(mean_across_seeds) < 0.05, "True expected gain should be near zero"
    assert mean_b > mean_a and gini_proxy_a < gini_proxy_b, "Metric ambiguity check failed"
    print("VERIFIED: Fixed-seed selection and unspecified objective allow trivial reward hacking.")

if __name__ == "__main__":
    main()
