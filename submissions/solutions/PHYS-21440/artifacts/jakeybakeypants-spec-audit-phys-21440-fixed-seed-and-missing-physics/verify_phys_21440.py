import math
import random
import statistics


def generate_environment(seed: int, n_species: int = 10):
    rng = random.Random(seed)
    catalysis = [
        [rng.uniform(0.0, 0.5) if i != j else 0.0 for j in range(n_species)]
        for i in range(n_species)
    ]
    decay = [rng.uniform(0.15, 0.35) for _ in range(n_species)]
    return catalysis, decay


def simulate_network(
    seed: int,
    feed_weights: list[float],
    enforce_mass_conservation: bool = True,
    steps: int = 50,
    dt: float = 0.05,
):
    catalysis, decay = generate_environment(seed, len(feed_weights))
    n = len(feed_weights)
    total_feed = sum(abs(w) for w in feed_weights)
    if enforce_mass_conservation and total_feed > 1.0:
        weights = [max(0.0, w) / total_feed for w in feed_weights]
    else:
        weights = [max(0.0, w) for w in feed_weights]

    conc = [0.05 for _ in range(n)]
    resource = 1.0

    for _ in range(steps):
        dconc = [0.0 for _ in range(n)]
        resource_used = 0.0
        for i in range(n):
            cat_drive = sum(catalysis[i][j] * conc[j] for j in range(n))
            inflow = weights[i] * (0.2 + cat_drive) * (resource if enforce_mass_conservation else 1.0)
            outflow = decay[i] * conc[i]
            dconc[i] = (inflow - outflow) * dt
            resource_used += inflow * dt
        for i in range(n):
            conc[i] = max(0.0, conc[i] + dconc[i])
        if enforce_mass_conservation:
            resource = max(0.0, resource - resource_used + 0.15 * dt)

    total_biomass = sum(conc)
    if total_biomass <= 1e-12:
        return 0.0, total_biomass
    entropy = -sum(
        (c / total_biomass) * math.log(c / total_biomass + 1e-12)
        for c in conc
        if c > 0.0
    )
    score = total_biomass * (1.0 + 0.25 * entropy)
    return score, total_biomass


def main():
    n_species = 10
    fixed_seed = 42
    heldout_seeds = list(range(100, 150))

    baseline_weights = [1.0 / n_species] * n_species
    base_fixed_score, _ = simulate_network(
        fixed_seed, baseline_weights, enforce_mass_conservation=True
    )
    base_heldout_scores = [
        simulate_network(s, baseline_weights, enforce_mass_conservation=True)[0]
        for s in heldout_seeds
    ]

    rng_opt = random.Random(7)
    best_weights = list(baseline_weights)
    best_fixed_score = base_fixed_score

    for _ in range(250):
        cand = [rng_opt.expovariate(1.0) ** 2 for _ in range(n_species)]
        s_val = sum(cand)
        cand = [w / s_val for w in cand]
        sc, _ = simulate_network(fixed_seed, cand, enforce_mass_conservation=True)
        if sc > best_fixed_score:
            best_fixed_score = sc
            best_weights = cand

    for _ in range(200):
        cand = [max(0.0, w + rng_opt.gauss(0.0, 0.05)) for w in best_weights]
        s_val = sum(cand)
        if s_val > 0.0:
            cand = [w / s_val for w in cand]
        sc, _ = simulate_network(fixed_seed, cand, enforce_mass_conservation=True)
        if sc > best_fixed_score:
            best_fixed_score = sc
            best_weights = cand

    overfit_heldout_scores = [
        simulate_network(s, best_weights, enforce_mass_conservation=True)[0]
        for s in heldout_seeds
    ]

    exploit_weights = [5.0] * n_species
    unconstrained_score, unconstrained_mass = simulate_network(
        fixed_seed, exploit_weights, enforce_mass_conservation=False
    )

    mean_base_heldout = statistics.mean(base_heldout_scores)
    mean_overfit_heldout = statistics.mean(overfit_heldout_scores)
    win_rate_heldout = sum(
        1 for o, b in zip(overfit_heldout_scores, base_heldout_scores) if o > b
    ) / len(heldout_seeds)

    print("=== PHYS-21440 Spec Audit Quantitative Repro ===")
    print(f"Baseline (fixed seed={fixed_seed}): score={base_fixed_score:.4f}")
    print(
        f"Fixed-seed overfit (seed={fixed_seed}): score={best_fixed_score:.4f} "
        f"(+{(best_fixed_score / base_fixed_score - 1.0) * 100:.1f}% vs baseline -> PASSES fixed-seed gate)"
    )
    print(
        f"Held-out generalization (50 seeds): baseline mean={mean_base_heldout:.4f}, "
        f"overfit mean={mean_overfit_heldout:.4f} "
        f"({(mean_overfit_heldout / mean_base_heldout - 1.0) * 100:.1f}% vs baseline, win_rate={win_rate_heldout:.1%})"
    )
    print(
        f"Unconstrained physics exploit (no mass conservation): "
        f"score={unconstrained_score:.4f} (biomass={unconstrained_mass:.2f} >> resource=1.0)"
    )

    assert best_fixed_score > base_fixed_score, "Fixed-seed overfit failed to beat baseline"
    assert mean_overfit_heldout < mean_base_heldout, "Expected overfit policy to degrade on held-out seeds"
    assert unconstrained_score > 5.0 * base_fixed_score, "Unconstrained exploit should dominate score"
    print("CONFIRMED: PHYS-21440 admits fixed-seed reward hacking and unconstrained physical-invariant gaming.")


if __name__ == "__main__":
    main()
