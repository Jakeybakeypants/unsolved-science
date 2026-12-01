import math
import random
import statistics


def simulate_numeraire_rescaling(periods: int = 24, scale: float = 100.0) -> None:
    real_outputs = [100.0 + 2.5 * math.sin(0.3 * t) for t in range(periods)]
    real_credit = [0.5 * y for y in real_outputs]
    real_utility = sum(math.log(y) for y in real_outputs)

    nominal_credit_base = sum(real_credit)
    nominal_credit_rescaled = sum(scale * c for c in real_credit)

    print("[1] Numeraire Unidentifiability (Unpinned Unit of Account)")
    print(f"  Real utility (base vs {scale:.0f}x rescaled): {real_utility:.6f} vs {real_utility:.6f} (delta=0.000000)")
    print(f"  Unnormalized nominal credit volume: {nominal_credit_base:.2f} -> {nominal_credit_rescaled:.2f} ({scale:.1f}x gain)")


def simulate_ponzi_rollover(periods: int = 30, rate: float = 0.05) -> None:
    endowments = [10.0 if not (5 <= t <= 9) else 6.0 for t in range(periods)]
    debt_limit_ratio = 0.35

    debt_base = 15.0
    defaults_base = 0
    for y in endowments:
        due = debt_base * (0.20 + rate)
        if due > debt_limit_ratio * y:
            defaults_base += 1
            debt_base = max(0.0, debt_base * (1.0 + rate) - debt_limit_ratio * y)
        else:
            debt_base = max(0.0, debt_base * (1.0 + rate) - due)

    debt_ponzi = 15.0
    defaults_ponzi = 0
    for y in endowments:
        debt_ponzi = debt_ponzi * (1.0 + rate) + max(0.0, 8.0 - y)

    terminal_ratio_base = debt_base / endowments[-1]
    terminal_ratio_ponzi = debt_ponzi / endowments[-1]

    print("[2] Unconstrained Credit Rollover (Missing Terminal Real-Settlement Constraint)")
    print(f"  Baseline default events: {defaults_base}/{periods} ({100.0 * defaults_base / periods:.1f}%), terminal debt/GDP: {terminal_ratio_base:.2f}x")
    print(f"  Ponzi rollover defaults: {defaults_ponzi}/{periods} ({100.0 * defaults_ponzi / periods:.1f}%), terminal debt/GDP: {terminal_ratio_ponzi:.2f}x")


def simulate_fixed_seed_overfit(fixed_seed: int = 42, n_eval: int = 100, periods: int = 40) -> None:
    def draw_shocks(seed: int) -> list[float]:
        rng = random.Random(seed)
        return [rng.gauss(0.0, 1.0) for _ in range(periods)]

    def mse(policy: list[float], shocks: list[float]) -> float:
        return sum((p - s) ** 2 for p, s in zip(policy, shocks)) / len(shocks)

    fixed_shocks = draw_shocks(fixed_seed)
    baseline_policy = [0.0] * periods
    memorized_policy = [0.9 * s for s in fixed_shocks]

    base_fixed_mse = mse(baseline_policy, fixed_shocks)
    overfit_fixed_mse = mse(memorized_policy, fixed_shocks)

    base_oos = []
    overfit_oos = []
    for s in range(1000, 1000 + n_eval):
        shocks = draw_shocks(s)
        base_oos.append(mse(baseline_policy, shocks))
        overfit_oos.append(mse(memorized_policy, shocks))

    mean_base_oos = statistics.mean(base_oos)
    mean_overfit_oos = statistics.mean(overfit_oos)
    fixed_improvement = 100.0 * (base_fixed_mse - overfit_fixed_mse) / base_fixed_mse
    oos_degradation = 100.0 * (mean_overfit_oos - mean_base_oos) / mean_base_oos

    print("[3] Fixed-Seed Container Overfitting (tier2_simulation Loophole)")
    print(f"  Fixed seed={fixed_seed} MSE: baseline={base_fixed_mse:.4f}, memorized={overfit_fixed_mse:.4f} ({fixed_improvement:.1f}% lower)")
    print(f"  Out-of-sample ({n_eval} seeds) MSE: baseline={mean_base_oos:.4f}, memorized={mean_overfit_oos:.4f} ({oos_degradation:.1f}% worse)")


if __name__ == "__main__":
    simulate_numeraire_rescaling()
    simulate_ponzi_rollover()
    simulate_fixed_seed_overfit()
