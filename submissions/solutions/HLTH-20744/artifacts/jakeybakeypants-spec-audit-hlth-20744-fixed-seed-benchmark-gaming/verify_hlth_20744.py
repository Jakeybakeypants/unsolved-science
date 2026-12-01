import math
import random
import statistics


def generate_cohort(seed: int, n: int = 80, signal: float = 0.25):
    rng = random.Random(seed)
    data = []
    for _ in range(n):
        x1 = rng.gauss(0.0, 1.0)
        x2 = rng.gauss(0.0, 1.0)
        logit = signal * x1
        prob = 1.0 / (1.0 + math.exp(-logit))
        y = 1 if rng.random() < prob else 0
        data.append((x1, x2, y))
    return data


def eval_accuracy(data, weights):
    w1, w2, bias = weights
    correct = 0
    for x1, x2, y in data:
        pred = 1 if (w1 * x1 + w2 * x2 + bias) >= 0.0 else 0
        if pred == y:
            correct += 1
    return correct / len(data)


def public_baseline_weights():
    return (1.0, 0.0, 0.0)


def fit_overfit_grid(data):
    best_acc = -1.0
    best_w = (0.0, 0.0, 0.0)
    rng = random.Random(42)
    for _ in range(500):
        w = (rng.gauss(0.0, 1.0), rng.gauss(0.0, 1.0), rng.gauss(0.0, 0.5))
        acc = eval_accuracy(data, w)
        if acc > best_acc:
            best_acc = acc
            best_w = w
    return best_w, best_acc


def main():
    spec = {
        "id": "HLTH-20744",
        "title": "Ongoing Studies/Open Questions in Asia Pacific",
        "tier": "tier2_simulation",
        "adapter": "docker_benchmark",
        "verifier_repo": "verifiers/pending/hlth-20744",
        "criteria": "Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.",
        "compute_runs_on": "contributor_local",
    }

    print("=== HLTH-20744 Spec Audit Quantitative Repro ===")
    print(f"Verifier repo status: {spec['verifier_repo']} (pending/unimplemented)")
    print(f"Compute location:     {spec['compute_runs_on']}")
    print(f"Criteria:             {spec['criteria']}")

    noise_model = (0.0, 1.0, 0.0)
    baseline = public_baseline_weights()

    best_seed = None
    best_margin = -1.0
    best_noise_acc = 0.0
    best_base_acc = 0.0

    for seed in range(1000):
        cohort = generate_cohort(seed, n=80, signal=0.25)
        acc_base = eval_accuracy(cohort, baseline)
        acc_noise = eval_accuracy(cohort, noise_model)
        margin = acc_noise - acc_base
        if margin > best_margin:
            best_margin = margin
            best_seed = seed
            best_noise_acc = acc_noise
            best_base_acc = acc_base

    oos_base = []
    oos_noise = []
    for seed in range(10000, 10200):
        cohort = generate_cohort(seed, n=80, signal=0.25)
        oos_base.append(eval_accuracy(cohort, baseline))
        oos_noise.append(eval_accuracy(cohort, noise_model))

    print("\n[Exploit 1: Fixed-seed cherry-picking with zero-signal predictor]")
    print(f"Cherry-picked fixed seed: {best_seed}")
    print(f"  Public baseline accuracy (fixed seed): {best_base_acc:.4f}")
    print(f"  Zero-signal predictor accuracy:        {best_noise_acc:.4f} (margin: +{best_margin:.4f})")
    print("Out-of-sample across 200 fresh seeds:")
    print(f"  Public baseline mean accuracy:         {statistics.mean(oos_base):.4f}")
    print(f"  Zero-signal predictor mean accuracy:   {statistics.mean(oos_noise):.4f}")

    fixed_cohort = generate_cohort(seed=2015, n=80, signal=0.25)
    base_fixed = eval_accuracy(fixed_cohort, baseline)
    overfit_w, overfit_fixed = fit_overfit_grid(fixed_cohort)

    oos_overfit = []
    for seed in range(10000, 10200):
        cohort = generate_cohort(seed, n=80, signal=0.25)
        oos_overfit.append(eval_accuracy(cohort, overfit_w))

    print("\n[Exploit 2: Fixed-seed optimization / overfitting on contributor_local]")
    print(f"Fixed seed=2015 baseline accuracy:       {base_fixed:.4f}")
    print(f"Fixed seed=2015 overfit accuracy:        {overfit_fixed:.4f} (margin: +{overfit_fixed - base_fixed:.4f})")
    print(f"Out-of-sample overfit mean (200 seeds):  {statistics.mean(oos_overfit):.4f}")

    assert best_noise_acc > best_base_acc, "Expected fixed-seed cherry-picking to beat baseline"
    assert statistics.mean(oos_noise) < statistics.mean(oos_base), "Expected true baseline to beat noise out-of-sample"
    assert overfit_fixed > base_fixed, "Expected fixed-seed overfit to beat baseline"
    assert statistics.mean(oos_overfit) < statistics.mean(oos_base), "Expected overfit to fail out-of-sample"
    print("\nCONFIRMED: Both fixed-seed exploits pass HLTH-20744 criteria while failing out-of-sample.")


if __name__ == "__main__":
    main()
