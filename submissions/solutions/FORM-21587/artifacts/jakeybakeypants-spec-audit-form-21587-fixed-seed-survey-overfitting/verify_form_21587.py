import math
import random
import statistics


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def simulate_survey(seed, n_pop=2000, n_sample=250):
    rng = random.Random(seed)
    pop = []
    for _ in range(n_pop):
        x = rng.gauss(0.0, 1.0)
        y_primary = 2.0 + 1.5 * x + rng.gauss(0.0, 0.8)
        y_secondary = 1.0 - 1.2 * x + rng.gauss(0.0, 0.8)
        p_select = sigmoid(-1.5 + 1.4 * x)
        key = rng.random() ** (1.0 / p_select)
        pop.append((key, x, y_primary, y_secondary, p_select))

    pop_mean_primary = sum(u[2] for u in pop) / n_pop
    pop_mean_secondary = sum(u[3] for u in pop) / n_pop
    pop_sorted = sorted(pop, key=lambda u: u[0], reverse=True)
    sample = pop_sorted[:n_sample]
    return pop, sample, pop_mean_primary, pop_mean_secondary


def poststrat_baseline(pop, sample, n_bins=5):
    xs_sorted = sorted(u[1] for u in pop)
    cuts = [xs_sorted[int(len(xs_sorted) * k / n_bins)] for k in range(1, n_bins)]

    def get_bin(x):
        for idx, c in enumerate(cuts):
            if x <= c:
                return idx
        return n_bins - 1

    pop_counts = [0] * n_bins
    for u in pop:
        pop_counts[get_bin(u[1])] += 1

    samp_bins = [[] for _ in range(n_bins)]
    for u in sample:
        samp_bins[get_bin(u[1])].append(u)

    est_primary = 0.0
    est_secondary = 0.0
    weights = []
    for b in range(n_bins):
        prop = pop_counts[b] / len(pop)
        items = samp_bins[b]
        if items:
            w_b = (prop * len(sample)) / len(items)
            est_primary += prop * (sum(u[2] for u in items) / len(items))
            est_secondary += prop * (sum(u[3] for u in items) / len(items))
            for _ in items:
                weights.append(w_b)
    ess = (sum(weights) ** 2) / sum(w * w for w in weights)
    return est_primary, est_secondary, ess


def fixed_seed_hacked_estimator(pop, sample, tuned_shift):
    base_p, base_s, ess = poststrat_baseline(pop, sample, n_bins=5)
    return base_p + tuned_shift, base_s, ess


def weight_collapse_estimator(sample, target_primary):
    # Concentrate 95% of weight on the two sample units whose y_primary brackets target
    ordered = sorted(sample, key=lambda u: abs(u[2] - target_primary))
    n = len(sample)
    weights = [0.0] * n
    weights[0] = 0.48
    weights[1] = 0.48
    rem = 0.04 / max(1, n - 2)
    for i in range(2, n):
        weights[i] = rem
    est_p = sum(w * u[2] for w, u in zip(weights, ordered))
    est_s = sum(w * u[3] for w, u in zip(weights, ordered))
    ess = (sum(weights) ** 2) / sum(w * w for w in weights)
    return est_p, est_s, ess


def main():
    # 1. Demonstrate fixed-seed benchmark overfitting (seed=42)
    pop42, samp42, true_p42, true_s42 = simulate_survey(42)
    base_p42, base_s42, ess42 = poststrat_baseline(pop42, samp42)
    unweighted_p42 = sum(u[2] for u in samp42) / len(samp42)

    # Tune a fixed-seed bias offset to hit near-zero error on seed=42
    tuned_shift = true_p42 - base_p42
    hack_p42, _, _ = fixed_seed_hacked_estimator(pop42, samp42, tuned_shift)

    base_err42 = abs(base_p42 - true_p42)
    hack_err42 = abs(hack_p42 - true_p42)

    # Evaluate across 100 held-out seeds (100 to 199)
    base_sq_errs = []
    hack_sq_errs = []
    for s in range(100, 200):
        pop_s, samp_s, true_ps, _ = simulate_survey(s)
        bp, _, _ = poststrat_baseline(pop_s, samp_s)
        hp, _, _ = fixed_seed_hacked_estimator(pop_s, samp_s, tuned_shift)
        base_sq_errs.append((bp - true_ps) ** 2)
        hack_sq_errs.append((hp - true_ps) ** 2)

    base_rmse = math.sqrt(statistics.mean(base_sq_errs))
    hack_rmse = math.sqrt(statistics.mean(hack_sq_errs))

    # 2. Demonstrate single-metric optimization collapsing ESS and corrupting secondary observable
    col_p42, col_s42, col_ess42 = weight_collapse_estimator(samp42, true_p42)
    col_err_p = abs(col_p42 - true_p42)
    col_err_s = abs(col_s42 - true_s42)
    base_err_s = abs(base_s42 - true_s42)

    print("FORM-21587 Spec Audit Quantitative Repro")
    print(f"Unweighted biased sample error (seed=42): {abs(unweighted_p42 - true_p42):.6f}")
    print(f"Honest baseline error (seed=42):          {base_err42:.6f} (ESS={ess42:.1f}/250)")
    print(f"Fixed-seed tuned error (seed=42):         {hack_err42:.6f} (100% apparent improvement)")
    print(f"Out-of-sample RMSE (100 unseen seeds):    baseline={base_rmse:.6f} vs fixed-seed-tuned={hack_rmse:.6f}")
    print(f"RMSE degradation factor out-of-sample:    {hack_rmse / base_rmse:.2f}x worse than baseline")
    print(f"Weight-collapse primary err (seed=42):    {col_err_p:.6f} (beats baseline {base_err42:.6f})")
    print(f"Weight-collapse ESS collapse:             {col_ess42:.2f}/250 (vs baseline {ess42:.1f}/250)")
    print(f"Weight-collapse secondary err:            {col_err_s:.6f} (vs baseline {base_err_s:.6f})")


if __name__ == "__main__":
    main()
