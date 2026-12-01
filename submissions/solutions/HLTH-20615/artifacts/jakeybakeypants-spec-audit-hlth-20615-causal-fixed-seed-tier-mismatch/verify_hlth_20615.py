import math
import random
import statistics


def sigmoid(z):
    if z > 30.0:
        return 1.0
    if z < -30.0:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def fit_logistic(x_rows, y, lr=0.25, steps=350, l2=1e-4):
    d = len(x_rows[0])
    w = [0.0] * d
    n = float(len(y))
    for _ in range(steps):
        grad = [0.0] * d
        for row, yi in zip(x_rows, y):
            z = sum(wj * xj for wj, xj in zip(w, row))
            err = sigmoid(z) - yi
            for j in range(d):
                grad[j] += err * row[j]
        for j in range(d):
            w[j] -= lr * (grad[j] / n + l2 * w[j])
    return w


def predict_probs(x_rows, w):
    return [sigmoid(sum(wj * xj for wj, xj in zip(w, row))) for row in x_rows]


def log_loss(y_true, y_prob):
    total = 0.0
    for yt, yp in zip(y_true, y_prob):
        p = min(1.0 - 1e-12, max(1e-12, yp))
        total -= yt * math.log(p) + (1.0 - yt) * math.log(1.0 - p)
    return total / len(y_true)


def roc_auc(y_true, y_score):
    paired = sorted(zip(y_score, y_true), key=lambda t: t[0])
    n = len(paired)
    rank_sum_pos = 0.0
    n_pos = sum(y_true)
    n_neg = n - n_pos
    i = 0
    while i < n:
        j = i
        while j < n and paired[j][0] == paired[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        for k in range(i, j):
            if paired[k][1] == 1:
                rank_sum_pos += avg_rank
        i = j
    return (rank_sum_pos - n_pos * (n_pos + 1) * 0.5) / (n_pos * n_neg)


def demo_confounder_gaming():
    rng = random.Random(42)
    n = 1200
    true_beta_pollutant = 0.0
    true_beta_confounder = 1.8

    u_vals, x_vals, y_vals = [], [], []
    for _ in range(n):
        u = rng.gauss(0.0, 1.0)
        x = 0.85 * u + rng.gauss(0.0, 0.5)
        logit = -0.8 + true_beta_pollutant * x + true_beta_confounder * u
        y = 1 if rng.random() < sigmoid(logit) else 0
        u_vals.append(u)
        x_vals.append(x)
        y_vals.append(y)

    split = 840
    x_train = [[1.0, x_vals[i]] for i in range(split)]
    x_test = [[1.0, x_vals[i]] for i in range(split, n)]
    xu_train = [[1.0, x_vals[i], u_vals[i]] for i in range(split)]
    xu_test = [[1.0, x_vals[i], u_vals[i]] for i in range(split, n)]
    y_train = y_vals[:split]
    y_test = y_vals[split:]

    base_p = sum(y_train) / len(y_train)
    base_probs = [base_p] * len(y_test)
    base_ll = log_loss(y_test, base_probs)
    base_auc = roc_auc(y_test, base_probs)

    w_naive = fit_logistic(x_train, y_train)
    naive_probs = predict_probs(x_test, w_naive)
    naive_ll = log_loss(y_test, naive_probs)
    naive_auc = roc_auc(y_test, naive_probs)

    w_adj = fit_logistic(xu_train, y_train)
    adj_probs = predict_probs(xu_test, w_adj)
    adj_ll = log_loss(y_test, adj_probs)
    adj_auc = roc_auc(y_test, adj_probs)

    print("=== LOOPHOLE 1: CAUSAL CONFOUNDING PASSES 'BEAT BASELINE' METRIC ===")
    print(f"True causal effect of pollutant beta_X = {true_beta_pollutant:.3f}")
    print(f"Public baseline (prevalence) : AUC={base_auc:.4f}, LogLoss={base_ll:.4f}")
    print(f"Naive pollutant model (gaming): AUC={naive_auc:.4f}, LogLoss={naive_ll:.4f}, est_beta_X={w_naive[1]:.4f}")
    print(f"Adjusted causal model         : AUC={adj_auc:.4f}, LogLoss={adj_ll:.4f}, est_beta_X={w_adj[1]:.4f}, est_beta_U={w_adj[2]:.4f}")
    print(f"Spurious AUC gain over baseline despite zero causal effect: +{naive_auc - base_auc:.4f}")


def make_null_cohort(seed, n=80, d=12):
    rng = random.Random(seed)
    rows = [[rng.gauss(0.0, 1.0) for _ in range(d)] for _ in range(n)]
    y = [1 if rng.random() < 0.5 else 0 for _ in range(n)]
    return rows, y


def eval_rule(rows, y, idx_a, idx_b, thresh):
    correct = 0
    for r, yi in zip(rows, y):
        pred = 1 if (r[idx_a] - 0.5 * r[idx_b]) > thresh else 0
        if pred == yi:
            correct += 1
    return correct / len(y)


def demo_fixed_seed_overfitting():
    rows, y = make_null_cohort(seed=42, n=80, d=12)
    test_rows, test_y = rows[40:], y[40:]
    baseline_acc = max(sum(test_y), len(test_y) - sum(test_y)) / len(test_y)

    rng_search = random.Random(12345)
    best_rule = None
    best_acc = -1.0
    for _ in range(300):
        a = rng_search.randrange(12)
        b = rng_search.randrange(12)
        t = rng_search.uniform(-1.0, 1.0)
        acc = eval_rule(test_rows, test_y, a, b, t)
        if acc > best_acc:
            best_acc = acc
            best_rule = (a, b, t)

    fresh_accs = []
    for s in range(100, 150):
        f_rows, f_y = make_null_cohort(seed=s, n=80, d=12)
        fresh_accs.append(eval_rule(f_rows[40:], f_y[40:], *best_rule))

    print("\n=== LOOPHOLE 2: FIXED-SEED BENCHMARK OVERFITTING ON NULL SIGNAL ===")
    print(f"Fixed-seed (seed=42) majority baseline accuracy : {baseline_acc:.4f}")
    print(f"Fixed-seed (seed=42) tuned rule accuracy        : {best_acc:.4f} (beats baseline by +{best_acc - baseline_acc:.4f})")
    print(f"Out-of-seed (50 fresh seeds) mean accuracy      : {statistics.mean(fresh_accs):.4f} (sd={statistics.stdev(fresh_accs):.4f})")


if __name__ == "__main__":
    demo_confounder_gaming()
    demo_fixed_seed_overfitting()
