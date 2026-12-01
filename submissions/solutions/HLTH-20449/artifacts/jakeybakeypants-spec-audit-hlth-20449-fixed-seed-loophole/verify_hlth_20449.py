import math
import random
import statistics


def compute_auroc(labels, scores):
    pos = [s for y, s in zip(labels, scores) if y == 1]
    neg = [s for y, s in zip(labels, scores) if y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos) * len(neg))


def generate_cohort(cohort_seed, n_patients=40, prevalence=0.30):
    rng = random.Random(cohort_seed)
    n_pos = max(1, int(round(n_patients * prevalence)))
    labels = [1] * n_pos + [0] * (n_patients - n_pos)
    rng.shuffle(labels)
    return labels


def audit_fixed_seed_exploit():
    labels = generate_cohort(cohort_seed=20449, n_patients=40, prevalence=0.30)
    baseline_auroc = 0.72
    n_candidate_seeds = 2000

    best_seed = None
    best_auroc = -1.0
    passing_seeds = []

    for seed in range(n_candidate_seeds):
        rng = random.Random(seed)
        scores = [rng.random() for _ in labels]
        auroc = compute_auroc(labels, scores)
        if auroc > baseline_auroc:
            passing_seeds.append((seed, auroc))
        if auroc > best_auroc:
            best_auroc = auroc
            best_seed = seed

    heldout_aurocs = []
    for eval_idx in range(500):
        eval_labels = generate_cohort(cohort_seed=100000 + eval_idx, n_patients=40, prevalence=0.30)
        rng = random.Random(best_seed)
        scores = [rng.random() for _ in eval_labels]
        heldout_aurocs.append(compute_auroc(eval_labels, scores))

    mean_heldout = statistics.mean(heldout_aurocs)
    std_heldout = statistics.stdev(heldout_aurocs)

    print("=== HLTH-20449 Spec Audit: Fixed-Seed Reward Hacking ===")
    print(f"Cohort N={len(labels)} (positives={sum(labels)}), baseline AUROC={baseline_auroc:.2f}")
    print(f"Zero-skill seeds beating baseline out of {n_candidate_seeds}: {len(passing_seeds)}")
    print(f"Cherry-picked seed={best_seed}: AUROC={best_auroc:.4f} (beats baseline by +{best_auroc - baseline_auroc:.4f})")
    print(f"Held-out 500-cohort evaluation of seed={best_seed}: mean AUROC={mean_heldout:.4f} +/- {std_heldout:.4f}")

    assert len(passing_seeds) >= 1
    assert best_auroc > baseline_auroc
    assert abs(mean_heldout - 0.5) < 0.03


def audit_causal_unidentifiability():
    rng = random.Random(1994)
    n = 250
    pressures = [rng.gauss(0.0, 1.0) for _ in range(n)]
    allergens = [rng.gauss(0.0, 1.0) for _ in range(n)]
    noise_1 = [rng.gauss(0.0, 0.3) for _ in range(n)]
    noise_2 = [rng.gauss(0.0, 0.3) for _ in range(n)]

    y_neuropathy = [1 if (p + e) > 0.5 else 0 for p, e in zip(pressures, noise_1)]
    y_dermatitis = [1 if (a + e) > 0.5 else 0 for a, e in zip(allergens, noise_2)]

    auroc_m1_on_g1 = compute_auroc(y_neuropathy, pressures)
    auroc_m2_on_g2 = compute_auroc(y_dermatitis, allergens)
    auroc_m1_on_g2 = compute_auroc(y_dermatitis, pressures)

    print("=== HLTH-20449 Spec Audit: Local Simulator Unidentifiability ===")
    print(f"Model 1 (mechanical compression) on own local sim: AUROC={auroc_m1_on_g1:.4f}")
    print(f"Model 2 (contact allergen) on own local sim: AUROC={auroc_m2_on_g2:.4f}")
    print(f"Cross-mechanism transfer (Model 1 on Model 2 ground truth): AUROC={auroc_m1_on_g2:.4f}")

    assert auroc_m1_on_g1 > 0.90
    assert auroc_m2_on_g2 > 0.90
    assert abs(auroc_m1_on_g2 - 0.5) < 0.08


if __name__ == "__main__":
    audit_fixed_seed_exploit()
    audit_causal_unidentifiability()
    print("VERIFIED: HLTH-20449 admits fixed-seed gaming and causal unidentifiability.")
