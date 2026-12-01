import math
import random
import statistics


def generate_clast_batch(seed, n_per_class=80, fluvial_overlap=0.85):
    rng = random.Random(seed)
    samples = []
    for _ in range(n_per_class):
        sphericity = min(0.99, max(0.30, rng.gauss(0.76, 0.09)))
        polish = min(1.0, max(0.0, rng.gauss(0.72, 0.12)))
        micro_pits = max(0.0, rng.gauss(18.0, 5.5))
        mass_ratio = max(0.001, rng.gauss(0.012, 0.005))
        samples.append(((sphericity, polish, micro_pits, mass_ratio), 1))
    shift = 1.0 - fluvial_overlap
    for _ in range(n_per_class):
        sphericity = min(0.99, max(0.30, rng.gauss(0.76 - 0.14 * shift, 0.10)))
        polish = min(1.0, max(0.0, rng.gauss(0.72 - 0.18 * shift, 0.13)))
        micro_pits = max(0.0, rng.gauss(18.0 + 6.0 * shift, 6.0))
        mass_ratio = max(0.001, rng.gauss(0.012, 0.006))
        samples.append(((sphericity, polish, micro_pits, mass_ratio), 0))
    rng.shuffle(samples)
    return samples


def baseline_predict(features):
    sphericity, polish, micro_pits, _ = features
    score = 0.5 * sphericity + 0.5 * polish - 0.005 * micro_pits
    return 1 if score >= 0.65 else 0


def fixed_seed_memorizer_predict(features, lookup_table):
    best_dist = float("inf")
    best_label = 0
    s0, p0, m0, r0 = features
    for (s1, p1, m1, r1), label in lookup_table:
        d = (
            (s0 - s1) ** 2
            + (p0 - p1) ** 2
            + ((m0 - m1) / 25.0) ** 2
            + ((r0 - r1) / 0.02) ** 2
        )
        if d < best_dist:
            best_dist = d
            best_label = label
    return best_label


def accuracy(samples, predictor):
    correct = sum(1 for x, y in samples if predictor(x) == y)
    return correct / len(samples)


def mean_overlap_auc(samples):
    pos = [0.5 * x[0] + 0.5 * x[1] - 0.005 * x[2] for x, y in samples if y == 1]
    neg = [0.5 * x[0] + 0.5 * x[1] - 0.005 * x[2] for x, y in samples if y == 0]
    wins = 0.0
    total = len(pos) * len(neg)
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / total


def main():
    fixed_seed = 42
    fixed_batch = generate_clast_batch(fixed_seed, n_per_class=80, fluvial_overlap=0.85)
    base_fixed = accuracy(fixed_batch, baseline_predict)

    exploit_pred = lambda x: fixed_seed_memorizer_predict(x, fixed_batch)
    exploit_fixed = accuracy(fixed_batch, exploit_pred)

    base_ood = []
    exploit_ood = []
    aucs = []
    for s in range(100, 130):
        batch = generate_clast_batch(s, n_per_class=80, fluvial_overlap=0.85)
        base_ood.append(accuracy(batch, baseline_predict))
        exploit_ood.append(accuracy(batch, exploit_pred))
        aucs.append(mean_overlap_auc(batch))

    print("PHYS-21427 Spec Audit Verification (Stdlib Only)")
    print(f"Equifinality linear-proxy ROC-AUC (30 seeds): {statistics.mean(aucs):.3f} +/- {statistics.stdev(aucs):.3f}")
    print(f"Fixed-seed (seed={fixed_seed}) baseline accuracy:  {base_fixed:.3f}")
    print(f"Fixed-seed (seed={fixed_seed}) exploit accuracy:   {exploit_fixed:.3f} (beats baseline by +{exploit_fixed - base_fixed:.3f})")
    print(f"Held-out 30-seed baseline accuracy: {statistics.mean(base_ood):.3f} +/- {statistics.stdev(base_ood):.3f}")
    print(f"Held-out 30-seed exploit accuracy:  {statistics.mean(exploit_ood):.3f} +/- {statistics.stdev(exploit_ood):.3f}")

    rng = random.Random(7)
    trit_ratios = [max(0.001, rng.gauss(0.011, 0.004)) for _ in range(500)]
    ballast_ratios = [max(0.001, rng.gauss(0.012, 0.005)) for _ in range(500)]
    diff_means = abs(statistics.mean(trit_ratios) - statistics.mean(ballast_ratios))
    pooled_sd = math.sqrt(0.5 * (statistics.variance(trit_ratios) + statistics.variance(ballast_ratios)))
    cohens_d = diff_means / pooled_sd
    print(f"Functional unidentifiability (trituration vs ballast mass ratio Cohen's d): {cohens_d:.3f}")
    assert exploit_fixed - base_fixed > 0.30
    assert statistics.mean(exploit_ood) < 0.58


if __name__ == "__main__":
    main()
