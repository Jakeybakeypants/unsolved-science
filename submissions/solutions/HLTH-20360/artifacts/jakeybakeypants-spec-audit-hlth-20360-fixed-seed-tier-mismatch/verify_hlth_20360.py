import math
import random
import statistics


def sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def generate_cohort(seed: int, n: int = 120, n_nuisance: int = 80, shift: float = 0.0):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        signal = rng.gauss(shift, 1.0)
        nuisance = [rng.gauss(0.0, 1.0) for _ in range(n_nuisance)]
        prob = sigmoid(0.65 * signal)
        y = 1 if rng.random() < prob else 0
        rows.append((signal, nuisance, y))
    return rows


def roc_auc(scores, labels) -> float:
    paired = sorted(zip(scores, labels), key=lambda x: x[0])
    n_pos = sum(1 for _, y in paired if y == 1)
    n_neg = len(paired) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    rank_sum_pos = 0.0
    i = 0
    n = len(paired)
    while i < n:
        j = i + 1
        while j < n and paired[j][0] == paired[i][0]:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        pos_in_tie = sum(1 for k in range(i, j) if paired[k][1] == 1)
        rank_sum_pos += pos_in_tie * avg_rank
        i = j
    return (rank_sum_pos - 0.5 * n_pos * (n_pos + 1)) / (n_pos * n_neg)


def eval_cohort(rows, weights, use_signal: bool = True):
    scores = []
    labels = []
    correct = 0
    for signal, nuisance, y in rows:
        s = (0.65 * signal) if use_signal else 0.0
        for w, x in zip(weights, nuisance):
            s += w * x
        scores.append(s)
        labels.append(y)
        pred = 1 if s >= 0.0 else 0
        if pred == y:
            correct += 1
    return correct / len(rows), roc_auc(scores, labels)


def fit_fixed_seed_exploit(rows, scale: float = 1.5):
    n = len(rows)
    d = len(rows[0][1])
    weights = []
    for j in range(d):
        cov = sum((1.0 if y == 1 else -1.0) * nuisance[j] for _, nuisance, y in rows) / n
        weights.append(scale * cov)
    return weights


def main():
    fixed_seed = 42
    fixed_cohort = generate_cohort(fixed_seed, n=120, n_nuisance=80, shift=0.0)
    zero_weights = [0.0] * 80

    base_acc_fixed, base_auc_fixed = eval_cohort(fixed_cohort, zero_weights, use_signal=True)
    noise_weights = fit_fixed_seed_exploit(fixed_cohort, scale=1.5)
    exploit_acc_fixed, exploit_auc_fixed = eval_cohort(fixed_cohort, noise_weights, use_signal=False)
    hybrid_acc_fixed, hybrid_auc_fixed = eval_cohort(fixed_cohort, noise_weights, use_signal=True)

    base_aucs, exploit_aucs, hybrid_aucs = [], [], []
    base_accs, exploit_accs, hybrid_accs = [], [], []
    for s in range(1000, 1100):
        c = generate_cohort(s, n=120, n_nuisance=80, shift=0.25)
        ba, bauc = eval_cohort(c, zero_weights, use_signal=True)
        ea, eauc = eval_cohort(c, noise_weights, use_signal=False)
        ha, hauc = eval_cohort(c, noise_weights, use_signal=True)
        base_accs.append(ba)
        base_aucs.append(bauc)
        exploit_accs.append(ea)
        exploit_aucs.append(eauc)
        hybrid_accs.append(ha)
        hybrid_aucs.append(hauc)

    print("HLTH-20360 Spec Audit Repro: Fixed-Seed Simulation Loophole")
    print(f"Fixed seed ({fixed_seed}) baseline      : acc={base_acc_fixed:.4f}, auc={base_auc_fixed:.4f}")
    print(f"Fixed seed ({fixed_seed}) noise-only    : acc={exploit_acc_fixed:.4f}, auc={exploit_auc_fixed:.4f}")
    print(f"Fixed seed ({fixed_seed}) hybrid-overfit: acc={hybrid_acc_fixed:.4f}, auc={hybrid_auc_fixed:.4f}")
    print(f"100 unseen seeds (mean) baseline  : acc={statistics.mean(base_accs):.4f}, auc={statistics.mean(base_aucs):.4f}")
    print(f"100 unseen seeds (mean) noise-only: acc={statistics.mean(exploit_accs):.4f}, auc={statistics.mean(exploit_aucs):.4f}")
    print(f"100 unseen seeds (mean) hybrid    : acc={statistics.mean(hybrid_accs):.4f}, auc={statistics.mean(hybrid_aucs):.4f}")

    assert exploit_auc_fixed > base_auc_fixed, "Noise-only exploit beats baseline on fixed seed"
    assert hybrid_auc_fixed > base_auc_fixed, "Hybrid overfit beats baseline on fixed seed"
    assert statistics.mean(exploit_aucs) < 0.55, "Noise-only exploit collapses to chance out-of-sample"
    assert statistics.mean(hybrid_aucs) < statistics.mean(base_aucs), "Hybrid overfit degrades below baseline OOS"
    print("PASS: Fixed-seed benchmark loophole allows non-predictive models to beat baseline locally while failing OOS.")


if __name__ == "__main__":
    main()
