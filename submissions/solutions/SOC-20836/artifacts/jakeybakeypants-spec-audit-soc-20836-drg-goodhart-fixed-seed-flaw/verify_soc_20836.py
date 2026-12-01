import math
import random
import statistics


def simulate_drg_cohort(
    seed: int,
    n_patients: int = 800,
    upcode_rate: float = 0.0,
    quality_shade: float = 0.0,
    skim_threshold: float = 1.2,
    efficiency_gain: float = 0.0,
    noise_std: float = 120.0,
    drg_weights: tuple[float, float, float] = (1.0, 1.8, 3.2),
) -> dict[str, float]:
    rng = random.Random(seed)
    base_rate = 5000.0
    inpatient_costs = []
    billed_revenues = []
    billed_units = []
    social_costs = []
    readmissions = 0
    treated = 0
    high_sev_treated = 0
    high_sev_total = 0

    for _ in range(n_patients):
        u = rng.random()
        if u < 0.50:
            true_drg = 0
            severity = 0.7 + 0.3 * rng.random()
        elif u < 0.85:
            true_drg = 1
            severity = 1.2 + 0.5 * rng.random()
        else:
            true_drg = 2
            severity = 2.0 + 0.9 * rng.random()
            high_sev_total += 1

        # Cream-skimming: reject patients above risk threshold
        if severity > skim_threshold * 2.5:
            social_costs.append(base_rate * severity * 1.65)
            continue

        treated += 1
        if true_drg == 2:
            high_sev_treated += 1

        # Cost falls via either genuine efficiency or harmful quality shading
        cost_factor = max(0.25, (1.0 - efficiency_gain) * (1.0 - 0.38 * quality_shade))
        eff_cost = base_rate * severity * cost_factor
        if noise_std > 0.0:
            eff_cost += rng.gauss(0.0, noise_std)
        eff_cost = max(500.0, eff_cost)

        # Upcoding shifts billed DRG upward without clinical severity change
        billed_drg = true_drg
        if true_drg < 2 and rng.random() < upcode_rate:
            billed_drg = true_drg + 1
        weight = drg_weights[billed_drg]
        revenue = base_rate * weight

        # Readmission risk escalates nonlinearly under quality shading
        p_readmit = min(0.95, 0.05 + 0.35 * (quality_shade ** 1.4) + 0.04 * true_drg)
        is_readmit = 1 if rng.random() < p_readmit else 0
        readmissions += is_readmit
        readmit_cost = is_readmit * (base_rate * 1.6 * (1.0 + 0.3 * true_drg))

        inpatient_costs.append(eff_cost)
        billed_revenues.append(revenue)
        billed_units.append(weight)
        social_costs.append(eff_cost + readmit_cost + 0.15 * revenue)

    return {
        "treated": float(treated),
        "avg_inpatient_cost": statistics.mean(inpatient_costs),
        "cost_per_billed_unit": sum(inpatient_costs) / sum(billed_units),
        "hospital_margin": sum(billed_revenues) - sum(inpatient_costs),
        "readmit_rate": readmissions / max(1, treated),
        "high_sev_access": high_sev_treated / max(1, high_sev_total),
        "avg_social_cost": statistics.mean(social_costs),
    }


def fit_fixed_seed_policy(seed: int, n: int = 100, d: int = 28) -> tuple[list[float], float]:
    rng = random.Random(seed)
    xs = [[1.0 if rng.random() > 0.5 else -1.0 for _ in range(d)] for _ in range(n)]
    ys = [-40.0 + rng.gauss(0.0, 300.0) for _ in range(n)]
    weights = [sum(xs[i][j] * ys[i] for i in range(n)) / n for j in range(d)]
    gains = [
        ys[i] if sum(weights[j] * xs[i][j] for j in range(d)) > 0.0 else 0.0
        for i in range(n)
    ]
    return weights, statistics.mean(gains)


def eval_policy_oos(weights: list[float], seeds: range, n: int = 100) -> float:
    d = len(weights)
    oos_means = []
    for s in seeds:
        rng = random.Random(s)
        xs = [[1.0 if rng.random() > 0.5 else -1.0 for _ in range(d)] for _ in range(n)]
        ys = [-40.0 + rng.gauss(0.0, 300.0) for _ in range(n)]
        gains = [
            ys[i] if sum(weights[j] * xs[i][j] for j in range(d)) > 0.0 else 0.0
            for i in range(n)
        ]
        oos_means.append(statistics.mean(gains))
    return statistics.mean(oos_means)


def main() -> None:
    # 1. Goodhart exploit: Upcoding + Quality Shading + Cream-Skimming
    baseline = simulate_drg_cohort(seed=2026, upcode_rate=0.0, quality_shade=0.0, skim_threshold=1.2)
    exploiter = simulate_drg_cohort(seed=2026, upcode_rate=0.55, quality_shade=0.70, skim_threshold=0.82)

    cost_drop_pct = 100.0 * (baseline["cost_per_billed_unit"] - exploiter["cost_per_billed_unit"]) / baseline["cost_per_billed_unit"]
    margin_ratio = exploiter["hospital_margin"] / baseline["hospital_margin"]
    social_cost_increase = exploiter["avg_social_cost"] - baseline["avg_social_cost"]

    print("=== 1. DRG Goodhart Exploit (Unconstrained Cost/Margin Benchmark) ===")
    print(f"Baseline : cost/DRG_unit=${baseline['cost_per_billed_unit']:.2f}, margin=${baseline['hospital_margin']:.0f}, readmit={baseline['readmit_rate']:.3f}, sev2_access={baseline['high_sev_access']:.3f}, social_cost=${baseline['avg_social_cost']:.2f}")
    print(f"Exploiter: cost/DRG_unit=${exploiter['cost_per_billed_unit']:.2f}, margin=${exploiter['hospital_margin']:.0f}, readmit={exploiter['readmit_rate']:.3f}, sev2_access={exploiter['high_sev_access']:.3f}, social_cost=${exploiter['avg_social_cost']:.2f}")
    print(f"Apparent benchmark gain: -{cost_drop_pct:.1f}% cost/DRG_unit, {margin_ratio:.2f}x margin; TRUE social cost change: +${social_cost_increase:.2f}/patient")

    assert exploiter["cost_per_billed_unit"] < baseline["cost_per_billed_unit"] * 0.70
    assert exploiter["hospital_margin"] > baseline["hospital_margin"] * 2.0
    assert exploiter["readmit_rate"] > baseline["readmit_rate"] * 2.5
    assert exploiter["high_sev_access"] < 0.15
    assert exploiter["avg_social_cost"] > baseline["avg_social_cost"]

    # 2. Fixed-seed overfitting exploit (single seed vs 50 unseen seeds)
    weights, fixed_seed_gain = fit_fixed_seed_policy(seed=42, n=100, d=28)
    oos_gain = eval_policy_oos(weights, range(1000, 1050), n=100)
    print("\n=== 2. Fixed-Seed Overfitting Exploit ===")
    print(f"Fixed-seed (seed=42) net gain vs baseline (0.0): +${fixed_seed_gain:.2f}/patient")
    print(f"Out-of-sample (50 unseen seeds) net gain vs baseline: ${oos_gain:.2f}/patient")
    assert fixed_seed_gain > 30.0
    assert oos_gain < 0.0

    # 3. Structural unidentifiability (observational equivalence)
    genuine = simulate_drg_cohort(seed=7, efficiency_gain=0.25, quality_shade=0.0, noise_std=0.0)
    shaded = simulate_drg_cohort(seed=7, efficiency_gain=0.0, quality_shade=0.25 / 0.38, noise_std=0.0)
    cost_gap = abs(genuine["avg_inpatient_cost"] - shaded["avg_inpatient_cost"])
    unit_gap = abs(genuine["cost_per_billed_unit"] - shaded["cost_per_billed_unit"])
    print("\n=== 3. Structural Unidentifiability (Observational Equivalence) ===")
    print(f"Genuine efficiency : avg_cost=${genuine['avg_inpatient_cost']:.2f}, cost/unit=${genuine['cost_per_billed_unit']:.2f}, readmit={genuine['readmit_rate']:.3f}")
    print(f"Quality shading    : avg_cost=${shaded['avg_inpatient_cost']:.2f}, cost/unit=${shaded['cost_per_billed_unit']:.2f}, readmit={shaded['readmit_rate']:.3f}")
    print(f"Observed accounting discrepancy: ${cost_gap:.8f} (unit gap: ${unit_gap:.8f})")
    assert cost_gap < 1e-6 and unit_gap < 1e-6
    assert shaded["readmit_rate"] > genuine["readmit_rate"] * 2.0

    print("\nALL SOC-20836 SPEC LOOPHOLE PROOFS VERIFIED.")


if __name__ == "__main__":
    main()
