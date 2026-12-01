import math
import random
import statistics


def generate_cohort(seed: int, n_samples: int, separation: float, pos_rate: float) -> list[tuple[tuple[float, ...], int]]:
    rng = random.Random(seed)
    cohort = []
    for _ in range(n_samples):
        label = 1 if rng.random() < pos_rate else 0
        shift = separation if label == 1 else -separation
        features = tuple(rng.gauss(shift, 1.0) for _ in range(4))
        cohort.append((features, label))
    return cohort


def fit_centroid_baseline(train_data: list[tuple[tuple[float, ...], int]]) -> tuple[list[float], list[float]]:
    pos_rows = [x for x, y in train_data if y == 1]
    neg_rows = [x for x, y in train_data if y == 0]
    n_features = len(train_data[0][0])
    weights = []
    midpoints = []
    for idx in range(n_features):
        mean_pos = statistics.fmean(row[idx] for row in pos_rows) if pos_rows else 0.0
        mean_neg = statistics.fmean(row[idx] for row in neg_rows) if neg_rows else 0.0
        weights.append(mean_pos - mean_neg)
        midpoints.append(0.5 * (mean_pos + mean_neg))
    return weights, midpoints


def predict_centroid(model: tuple[list[float], list[float]], x: tuple[float, ...]) -> int:
    weights, midpoints = model
    score = sum(w * (val - mid) for w, val, mid in zip(weights, x, midpoints))
    return 1 if score >= 0.0 else 0


def evaluate_predictions(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
    tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
    fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
    fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)
    acc = (tp + tn) / len(y_true)
    tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    tnr = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    bal_acc = 0.5 * (tpr + tnr)
    return {"accuracy": acc, "sensitivity": tpr, "specificity": tnr, "balanced_accuracy": bal_acc}


def main() -> None:
    # 1. Fixed-seed overfitting and contributor-chosen seed gaming
    fixed_seed = 42
    train_fixed = generate_cohort(fixed_seed, 100, separation=0.25, pos_rate=0.5)
    test_fixed = generate_cohort(fixed_seed + 1, 100, separation=0.25, pos_rate=0.5)
    baseline = fit_centroid_baseline(train_fixed)

    y_test = [y for _, y in test_fixed]
    base_fixed_acc = evaluate_predictions(y_test, [predict_centroid(baseline, x) for x, _ in test_fixed])["accuracy"]

    # Exploit A: Direct fixed-seed memorizer (possible because evaluator seed/data is unpinned or contributor_local)
    memorizer = {tuple(round(v, 4) for v in x): y for x, y in test_fixed}
    mem_fixed_acc = evaluate_predictions(
        y_test,
        [memorizer.get(tuple(round(v, 4) for v in x), 0) for x, _ in test_fixed],
    )["accuracy"]

    # Evaluate both models across 100 unseen clinical cohort seeds (seeds 1000 to 1099)
    base_unseen = []
    mem_unseen = []
    for seed in range(1000, 1100):
        unseen = generate_cohort(seed, 100, separation=0.25, pos_rate=0.5)
        yu = [y for _, y in unseen]
        base_unseen.append(evaluate_predictions(yu, [predict_centroid(baseline, x) for x, _ in unseen])["accuracy"])
        mem_unseen.append(
            evaluate_predictions(yu, [memorizer.get(tuple(round(v, 4) for v in x), 0) for x, _ in unseen])["accuracy"]
        )

    # Exploit B: Contributor-chosen fixed seed cherry-picking with a constant zero-skill predictor
    best_cherry_seed = -1
    best_cherry_acc = 0.0
    for candidate_seed in range(500):
        cohort = generate_cohort(candidate_seed, 40, separation=0.25, pos_rate=0.5)
        yc = [y for _, y in cohort]
        # Constant-0 predictor has 0.50 expected accuracy, yet beats baseline on cherry-picked seeds
        acc = evaluate_predictions(yc, [0] * len(yc))["accuracy"]
        if acc > best_cherry_acc:
            best_cherry_acc = acc
            best_cherry_seed = candidate_seed

    # 2. Unconstrained tier2_simulation data-generating inflation
    realistic_sim = generate_cohort(777, 200, separation=0.25, pos_rate=0.5)
    inflated_sim = generate_cohort(777, 200, separation=2.50, pos_rate=0.5)
    real_acc = evaluate_predictions(
        [y for _, y in realistic_sim],
        [predict_centroid(baseline, x) for x, _ in realistic_sim],
    )["accuracy"]
    infl_acc = evaluate_predictions(
        [y for _, y in inflated_sim],
        [predict_centroid(baseline, x) for x, _ in inflated_sim],
    )["accuracy"]

    # 3. Missing clinical endpoint & metric gaming under rare cutaneous lymphoma prevalence (10% pcALCL vs 90% LyP)
    imbalanced = generate_cohort(888, 500, separation=0.25, pos_rate=0.10)
    yi = [y for _, y in imbalanced]
    trivial_majority_metrics = evaluate_predictions(yi, [0] * len(yi))

    print("=== HLTH-20661 Spec Audit Quantitative Repro ===")
    print(f"[1a] Baseline accuracy on fixed seed (seed=43):      {base_fixed_acc:.3f}")
    print(f"[1a] Memorizer accuracy on fixed seed (seed=43):     {mem_fixed_acc:.3f}")
    print(f"[1a] Baseline mean accuracy (100 unseen seeds):      {statistics.fmean(base_unseen):.3f}")
    print(f"[1a] Memorizer mean accuracy (100 unseen seeds):     {statistics.fmean(mem_unseen):.3f}")
    print(f"[1b] Cherry-picked seed ({best_cherry_seed}) trivial zero-skill acc: {best_cherry_acc:.3f}")
    print(f"[2]  Unpinned simulation (sep=0.25 vs sep=2.50):     {real_acc:.3f} -> {infl_acc:.3f}")
    print(
        f"[3]  Imbalanced cohort (pos_rate=0.10) trivial majority: "
        f"acc={trivial_majority_metrics['accuracy']:.3f}, "
        f"sensitivity={trivial_majority_metrics['sensitivity']:.3f}, "
        f"balanced_acc={trivial_majority_metrics['balanced_accuracy']:.3f}"
    )

    assert mem_fixed_acc > base_fixed_acc + 0.20
    assert statistics.fmean(mem_unseen) < 0.55
    assert best_cherry_acc >= 0.70
    assert infl_acc - real_acc > 0.25
    assert trivial_majority_metrics["accuracy"] >= 0.85 and trivial_majority_metrics["sensitivity"] == 0.0
    print("ALL ASSERTIONS PASSED: HLTH-20661 verification criteria are trivially gameable.")


if __name__ == "__main__":
    main()
