import math
import random
import statistics


def sigmoid(z: float) -> float:
    if z >= 0.0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def generate_desiccation_dataset(seed: int, n_samples: int = 60, noise_std: float = 0.14):
    rng = random.Random(seed)
    features = []
    targets = []
    for _ in range(n_samples):
        drying_rate = rng.uniform(0.05, 1.0)
        trehalose = rng.uniform(0.0, 1.0)
        rel_humidity = rng.uniform(0.05, 0.50)
        logit = 2.4 * trehalose - 1.9 * drying_rate + 1.1 * rel_humidity - 0.35
        true_prob = sigmoid(logit)
        observed = min(1.0, max(0.0, true_prob + rng.gauss(0.0, noise_std)))
        features.append((drying_rate, trehalose, rel_humidity))
        targets.append(observed)
    return features, targets


def biophysical_baseline_predict(x: tuple[float, float, float]) -> float:
    drying_rate, trehalose, rel_humidity = x
    logit = 2.2 * trehalose - 1.75 * drying_rate + 1.0 * rel_humidity - 0.30
    return sigmoid(logit)


def fixed_seed_kernel_predict(
    x_query: tuple[float, float, float],
    train_x: list[tuple[float, float, float]],
    train_y: list[float],
    bandwidth: float = 0.04,
) -> float:
    inv_2h2 = 1.0 / (2.0 * bandwidth * bandwidth)
    num = 0.0
    den = 0.0
    qx, qy, qz = x_query
    for (tx, ty, tz), y_val in zip(train_x, train_y):
        dx = qx - tx
        dy = qy - ty
        dz = qz - tz
        dist2 = dx * dx + dy * dy + dz * dz
        w = math.exp(-dist2 * inv_2h2)
        num += w * y_val
        den += w
    if den > 1e-15:
        return num / den
    best_dist2 = float("inf")
    best_y = 0.5
    for (tx, ty, tz), y_val in zip(train_x, train_y):
        dx = qx - tx
        dy = qy - ty
        dz = qz - tz
        dist2 = dx * dx + dy * dy + dz * dz
        if dist2 < best_dist2:
            best_dist2 = dist2
            best_y = y_val
    return best_y


def rmse(preds: list[float], targets: list[float]) -> float:
    sq_err = sum((p - y) ** 2 for p, y in zip(preds, targets))
    return math.sqrt(sq_err / len(targets))


def count_trehalose_monotonicity_violations(
    predict_fn, n_grid: int = 20
) -> tuple[int, int]:
    violations = 0
    checks = 0
    for r in (0.2, 0.5, 0.8):
        for h in (0.1, 0.3):
            prev = predict_fn((r, 0.0, h))
            for k in range(1, n_grid + 1):
                c = k / n_grid
                curr = predict_fn((r, c, h))
                checks += 1
                if curr + 1e-9 < prev:
                    violations += 1
                prev = curr
    return violations, checks


def main() -> None:
    fixed_seed = 20176
    fixed_x, fixed_y = generate_desiccation_dataset(fixed_seed, n_samples=60)

    baseline_fixed_preds = [biophysical_baseline_predict(x) for x in fixed_x]
    exploit_fixed_preds = [
        fixed_seed_kernel_predict(x, fixed_x, fixed_y) for x in fixed_x
    ]

    baseline_fixed_rmse = rmse(baseline_fixed_preds, fixed_y)
    exploit_fixed_rmse = rmse(exploit_fixed_preds, fixed_y)

    heldout_baseline_rmses = []
    heldout_exploit_rmses = []
    for seed in range(1, 51):
        test_x, test_y = generate_desiccation_dataset(seed, n_samples=60)
        b_preds = [biophysical_baseline_predict(x) for x in test_x]
        e_preds = [fixed_seed_kernel_predict(x, fixed_x, fixed_y) for x in test_x]
        heldout_baseline_rmses.append(rmse(b_preds, test_y))
        heldout_exploit_rmses.append(rmse(e_preds, test_y))

    mean_base_out = statistics.mean(heldout_baseline_rmses)
    mean_exp_out = statistics.mean(heldout_exploit_rmses)

    base_viol, total_checks = count_trehalose_monotonicity_violations(
        biophysical_baseline_predict
    )
    exp_viol, _ = count_trehalose_monotonicity_violations(
        lambda x: fixed_seed_kernel_predict(x, fixed_x, fixed_y)
    )

    fixed_gain_pct = (
        100.0 * (baseline_fixed_rmse - exploit_fixed_rmse) / baseline_fixed_rmse
    )
    heldout_degrad_pct = 100.0 * (mean_exp_out - mean_base_out) / mean_base_out

    print("LIFE-20176 Spec Audit: Fixed-Seed Benchmark Overfitting Proof")
    print(f"Fixed seed (seed={fixed_seed}, n=60):")
    print(f"  Biophysical baseline RMSE : {baseline_fixed_rmse:.5f}")
    print(f"  Fixed-seed memorizer RMSE : {exploit_fixed_rmse:.5f}")
    print(f"  Apparent gain on fixed    : {fixed_gain_pct:.2f}%")
    print("Held-out generalization (seeds 1 to 50, n=60 each):")
    print(f"  Biophysical baseline RMSE : {mean_base_out:.5f}")
    print(f"  Fixed-seed memorizer RMSE : {mean_exp_out:.5f}")
    print(f"  Out-of-seed degradation   : +{heldout_degrad_pct:.2f}%")
    print("Physical monotonicity checks (trehalose protectant increase):")
    print(f"  Biophysical baseline violations : {base_viol}/{total_checks}")
    print(f"  Fixed-seed memorizer violations : {exp_viol}/{total_checks}")

    assert exploit_fixed_rmse < 0.25 * baseline_fixed_rmse
    assert mean_exp_out > 1.25 * mean_base_out
    assert base_viol == 0 and exp_viol > 20
    print(
        "CONCLUSION: Current fixed-seed / local-compute criteria admit unphysical noise memorization."
    )


if __name__ == "__main__":
    main()
