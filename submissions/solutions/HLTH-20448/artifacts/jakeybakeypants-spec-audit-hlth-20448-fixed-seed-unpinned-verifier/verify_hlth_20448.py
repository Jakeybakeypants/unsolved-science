import math
import random
import statistics


def generate_radon_cohort(seed: int, n_samples: int = 200):
    """Simulate a radon diagnostic cohort with unmeasured equilibrium factor F
    and thoron interference, matching a tier2_simulation benchmark."""
    rng = random.Random(seed)
    records = []
    for _ in range(n_samples):
        c_rn = math.exp(rng.gauss(4.4, 0.7))
        eq_factor = 0.2 + 0.5 * rng.random()
        thoron_bias = rng.gauss(15.0, 8.0)
        raw = c_rn + thoron_bias + rng.gauss(0.0, 12.0)
        measured_rn = raw if raw > 1.0 else 1.0 + 0.01 * rng.random()
        progeny_eec = eq_factor * c_rn
        label = 1 if progeny_eec > 70.0 else 0
        records.append((measured_rn, label, progeny_eec))
    return records


def public_baseline_predict(measured_rn: float) -> int:
    return 1 if (0.4 * measured_rn) > 70.0 else 0


def accuracy(preds, labels) -> float:
    correct = sum(1 for p, y in zip(preds, labels) if p == y)
    return correct / len(labels)


def main():
    fixed_seed = 42
    fixed_cohort = generate_radon_cohort(fixed_seed, n_samples=200)
    fixed_labels = [row[1] for row in fixed_cohort]

    baseline_preds_fixed = [public_baseline_predict(row[0]) for row in fixed_cohort]
    baseline_acc_fixed = accuracy(baseline_preds_fixed, fixed_labels)

    lookup_table = {}
    for measured_rn, label, _ in fixed_cohort:
        key = round(measured_rn, 6)
        lookup_table[key] = label

    def exploit_predict(measured_rn: float) -> int:
        key = round(measured_rn, 6)
        if key in lookup_table:
            return lookup_table[key]
        return 0 if (0.4 * measured_rn) > 70.0 else 1

    exploit_preds_fixed = [exploit_predict(row[0]) for row in fixed_cohort]
    exploit_acc_fixed = accuracy(exploit_preds_fixed, fixed_labels)

    baseline_oos = []
    exploit_oos = []
    for s in range(100, 150):
        cohort = generate_radon_cohort(s, n_samples=200)
        labels = [row[1] for row in cohort]
        b_preds = [public_baseline_predict(row[0]) for row in cohort]
        e_preds = [exploit_predict(row[0]) for row in cohort]
        baseline_oos.append(accuracy(b_preds, labels))
        exploit_oos.append(accuracy(e_preds, labels))

    b_mean = statistics.mean(baseline_oos)
    e_mean = statistics.mean(exploit_oos)

    print("=== HLTH-20448 Spec Audit Quantitative Repro ===")
    print(f"Fixed seed (seed={fixed_seed}, n=200):")
    print(f"  Public baseline accuracy : {baseline_acc_fixed:.4f}")
    print(f"  Seed-overfit exploit acc : {exploit_acc_fixed:.4f} (delta=+{exploit_acc_fixed - baseline_acc_fixed:.4f})")
    print("Held-out generalization (50 unseen seeds, n=200 each):")
    print(f"  Public baseline mean acc : {b_mean:.4f} (sd={statistics.stdev(baseline_oos):.4f})")
    print(f"  Seed-overfit mean acc    : {e_mean:.4f} (sd={statistics.stdev(exploit_oos):.4f})")
    print(f"Generalization collapse    : {exploit_acc_fixed:.4f} -> {e_mean:.4f} (delta={e_mean - exploit_acc_fixed:.4f})")

    assert exploit_acc_fixed >= 0.99
    assert exploit_acc_fixed > baseline_acc_fixed + 0.05
    assert e_mean < b_mean - 0.30
    print("VERIFIED: Fixed-seed tier2_simulation criteria admit ~100% score via seed memorization despite OOS collapse.")


if __name__ == "__main__":
    main()
