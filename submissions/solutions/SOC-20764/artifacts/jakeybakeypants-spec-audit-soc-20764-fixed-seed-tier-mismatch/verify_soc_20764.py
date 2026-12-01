import math
import random
import statistics

def myerson_revenue(v1: float, v2: float) -> float:
    """DSIC Myerson-optimal 2-buyer uniform U[0,1] auction (reserve 0.5)."""
    hi = max(v1, v2)
    lo = min(v1, v2)
    if hi < 0.5:
        return 0.0
    return max(lo, 0.5)

def naive_high_reserve_revenue(v1: float, v2: float, reserve: float = 0.85) -> float:
    """Suboptimal mechanism (true expected revenue < Myerson optimal)."""
    hi = max(v1, v2)
    lo = min(v1, v2)
    if hi < reserve:
        return 0.0
    return max(lo, reserve)

def sample_profiles(seed: int, n: int) -> list[tuple[float, float]]:
    rng = random.Random(seed)
    return [(rng.random(), rng.random()) for _ in range(n)]

def main() -> None:
    print("=== SOC-20764 Specification Audit Repro (Stdlib Only) ===")

    # 1. Fixed-seed memorization / overfitting exploit under contributor_local criteria
    fixed_seed = 42
    n_fixed = 40
    fixed_profiles = sample_profiles(fixed_seed, n_fixed)
    memorized_table = {(round(v1, 10), round(v2, 10)): max(v1, v2) for v1, v2 in fixed_profiles}

    def overfit_mechanism(v1: float, v2: float) -> float:
        key = (round(v1, 10), round(v2, 10))
        if key in memorized_table:
            return memorized_table[key]  # Extract full surplus on known fixed-seed draws
        return 0.1 if max(v1, v2) >= 0.9 else 0.0  # Degenerate out-of-sample behavior

    baseline_fixed = statistics.mean(myerson_revenue(v1, v2) for v1, v2 in fixed_profiles)
    hacked_fixed = statistics.mean(overfit_mechanism(v1, v2) for v1, v2 in fixed_profiles)

    heldout_baseline = []
    heldout_hacked = []
    for s in range(1000, 1020):
        profs = sample_profiles(s, 100)
        heldout_baseline.append(statistics.mean(myerson_revenue(v1, v2) for v1, v2 in profs))
        heldout_hacked.append(statistics.mean(overfit_mechanism(v1, v2) for v1, v2 in profs))

    mean_hb = statistics.mean(heldout_baseline)
    mean_hh = statistics.mean(heldout_hacked)
    print(f"[1] Fixed-seed (seed={fixed_seed}, N={n_fixed}) baseline={baseline_fixed:.4f}, "
          f"overfit={hacked_fixed:.4f} (+{(hacked_fixed / baseline_fixed - 1) * 100:.1f}%)")
    print(f"    Held-out (20 seeds x 100) baseline={mean_hb:.4f}, "
          f"overfit={mean_hh:.4f} ({(mean_hh / mean_hb - 1) * 100:.1f}%)")

    # 2. Seed-cherry-picking exploit: suboptimal rule beats optimal baseline on lucky fixed seed
    best_seed = -1
    best_margin = -1.0
    for s in range(500):
        profs = sample_profiles(s, 25)
        b = statistics.mean(myerson_revenue(v1, v2) for v1, v2 in profs)
        h = statistics.mean(naive_high_reserve_revenue(v1, v2, 0.85) for v1, v2 in profs)
        if h - b > best_margin:
            best_margin = h - b
            best_seed = s

    lucky_profs = sample_profiles(best_seed, 25)
    b_lucky = statistics.mean(myerson_revenue(v1, v2) for v1, v2 in lucky_profs)
    h_lucky = statistics.mean(naive_high_reserve_revenue(v1, v2, 0.85) for v1, v2 in lucky_profs)
    true_profs = sample_profiles(99999, 20000)
    b_true = statistics.mean(myerson_revenue(v1, v2) for v1, v2 in true_profs)
    h_true = statistics.mean(naive_high_reserve_revenue(v1, v2, 0.85) for v1, v2 in true_profs)
    print(f"[2] Cherry-picked seed={best_seed} (N=25): suboptimal_rule={h_lucky:.4f} vs "
          f"optimal_baseline={b_lucky:.4f} (+{(h_lucky / b_lucky - 1) * 100:.1f}%)")
    print(f"    True expectation (N=20000): suboptimal_rule={h_true:.4f} vs "
          f"optimal_baseline={b_true:.4f} ({(h_true / b_true - 1) * 100:.1f}%)")

    # 3. Tier mismatch: finite-sample simulation misses localized IC/theorem violations
    n_sim = 100
    n_trials = 1000
    undetected = 0
    for t in range(n_trials):
        profs = sample_profiles(5000 + t, n_sim)
        hit = any(0.49 <= v1 <= 0.51 and 0.49 <= v2 <= 0.51 for v1, v2 in profs)
        if not hit:
            undetected += 1
    analytical_miss = (1.0 - 0.02 * 0.02) ** n_sim
    print(f"[3] Tier2 simulation (N={n_sim}) false-pass rate on 0.02x0.02 IC violation: "
          f"{undetected / n_trials * 100:.1f}% empirical (analytical={analytical_miss * 100:.1f}%)")
    print("    Exact formal/algebraic check (tier1) false-pass rate: 0.0%")

    assert hacked_fixed > baseline_fixed
    assert mean_hh < mean_hb
    assert h_lucky > b_lucky and h_true < b_true
    assert undetected / n_trials > 0.90
    print("PASS: All SOC-20764 specification loopholes quantitatively demonstrated.")

if __name__ == "__main__":
    main()
