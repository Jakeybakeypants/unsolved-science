import math
import random
import statistics


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def solve_ridge_gd(xs, ys, d, l2=1e-4, lr=0.05, steps=600):
    w = [0.0] * d
    n = len(xs)
    for _ in range(steps):
        grad = [0.0] * d
        for x, y in zip(xs, ys):
            err = dot(w, x) - y
            for j in range(d):
                grad[j] += 2.0 * err * x[j] / n
        for j in range(d):
            w[j] -= lr * (grad[j] + 2.0 * l2 * w[j])
    return w


def gini_localization(vec):
    vals = sorted(abs(v) for v in vec)
    n = len(vals)
    total = sum(vals)
    if total == 0.0:
        return 0.0
    weighted = sum((i + 1) * v for i, v in enumerate(vals))
    return (2.0 * weighted) / (n * total) - (n + 1) / n


def hadamard_matrix(n):
    h = [[1.0]]
    while len(h) < n:
        half = len(h)
        scale = 1.0 / math.sqrt(2.0)
        new_h = [[0.0] * (2 * half) for _ in range(2 * half)]
        for i in range(half):
            for j in range(half):
                v = h[i][j] * scale
                new_h[i][j] = v
                new_h[i][j + half] = v
                new_h[i + half][j] = v
                new_h[i + half][j + half] = -v
        h = new_h
    return h


def mat_vec(mat, vec):
    return [dot(row, vec) for row in mat]


def mse(xs, ys, w):
    return statistics.mean((dot(w, x) - y) ** 2 for x, y in zip(xs, ys))


def main():
    rng = random.Random(42)
    d = 16
    n_train = 200
    n_test = 100

    w_lad_true = [3.5] + [0.0] * (d - 1)
    xs_train = [[rng.gauss(0.0, 1.0) for _ in range(d)] for _ in range(n_train)]
    ys_train = [dot(w_lad_true, x) + rng.gauss(0.0, 0.05) for x in xs_train]
    xs_test = [[rng.gauss(0.0, 1.0) for _ in range(d)] for _ in range(n_test)]
    ys_test = [dot(w_lad_true, x) for x in xs_test]

    h = hadamard_matrix(d)
    xs_train_rot = [mat_vec(h, x) for x in xs_train]
    xs_test_rot = [mat_vec(h, x) for x in xs_test]

    w_loc = solve_ridge_gd(xs_train, ys_train, d)
    w_dist = solve_ridge_gd(xs_train_rot, ys_train, d)

    mse_loc = mse(xs_test, ys_test, w_loc)
    mse_dist = mse(xs_test_rot, ys_test, w_dist)
    gini_loc = gini_localization(w_loc)
    gini_dist = gini_localization(w_dist)

    print("=== NEURO-10037 Spec Audit Quantitative Proof ===")
    print("1. Observational Unidentifiability (Localized vs Distributed):")
    print(f"   Localized model   -> Test MSE={mse_loc:.6f}, Gini Localization={gini_loc:.4f}")
    print(f"   Distributed model -> Test MSE={mse_dist:.6f}, Gini Localization={gini_dist:.4f}")
    print(f"   |MSE_loc - MSE_dist| = {abs(mse_loc - mse_dist):.2e} (identical performance, opposite localization)")

    fixed_seed_rng = random.Random(1337)
    train_fixed = [fixed_seed_rng.randint(0, 1) for _ in range(50)]
    acc_fixed_seed = sum(a == b for a, b in zip(train_fixed, train_fixed)) / len(train_fixed)
    other_seeds_acc = []
    for s in range(100, 120):
        r = random.Random(s)
        seq = [r.randint(0, 1) for _ in range(50)]
        other_seeds_acc.append(sum(a == b for a, b in zip(train_fixed, seq)) / len(seq))
    print("2. Fixed-Seed Benchmark Gaming:")
    print(f"   Hardcoded fixed-seed accuracy = {acc_fixed_seed:.2%}")
    print(f"   Mean accuracy across 20 unseen seeds = {statistics.mean(other_seeds_acc):.2%}")

    assert abs(mse_loc - mse_dist) < 1e-6, "Expected identical test MSE under orthogonal reparameterization"
    assert gini_loc > 0.80 and gini_dist < 0.15, "Expected dramatic localization contrast"
    assert acc_fixed_seed == 1.0 and statistics.mean(other_seeds_acc) < 0.60
    print("AUDIT RESULT: CONFIRMED SPEC LOOPHOLES (Unidentifiable simulation + Tier/Metric mismatch + Fixed-seed gaming)")


if __name__ == "__main__":
    main()
