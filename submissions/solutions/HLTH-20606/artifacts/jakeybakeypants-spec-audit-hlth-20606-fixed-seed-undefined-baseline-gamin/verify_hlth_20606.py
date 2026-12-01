import random
import math

# Toy illustration of the HLTH-20606 verification contract:
# tier2_simulation / docker_benchmark / 'fixed-seed benchmark container objectively
# beating the public baseline'. The spec defines no simulator, metric, baseline,
# or held-out seeds. The source paper (Cells 2019, 8(3):200) is a GCIG consensus
# review with no quantitative benchmark. Pure stdlib, so it runs without numpy.

N = 400
FIXED_SEED = 12345  # the 'fixed seed' of the benchmark container


def make_cohort(seed):
    rng = random.Random(seed)
    X, y = [], []
    for _ in range(N):
        risk = rng.gauss(0.0, 1.0)
        p = 1.0 / (1.0 + math.exp(-(0.8 * risk - 0.5)))
        y.append(1 if rng.random() < p else 0)
        X.append(risk)
    return X, y


def auc(scores, labels):
    # rank-sum AUC with average ranks for ties
    idx = sorted(range(len(scores)), key=lambda i: scores[i])
    ranks = [0.0] * len(scores)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and scores[idx[j + 1]] == scores[idx[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[idx[k]] = avg
        i = j + 1
    n1 = sum(labels)
    n0 = len(labels) - n1
    r1 = sum(ranks[i] for i in range(len(labels)) if labels[i] == 1)
    return (r1 - n1 * (n1 + 1) / 2.0) / (n1 * n0)


# 'Public baseline' (unspecified in spec; here: raw risk score)
def baseline(X):
    return list(X)


# Seed-memorizing 'submission': a lookup table built from the fixed-seed cohort.
X_fix, y_fix = make_cohort(FIXED_SEED)
TABLE = {x: float(l) for x, l in zip(X_fix, y_fix)}


def memorizer(X):
    return [TABLE.get(x, 0.0) for x in X]


base_fixed = auc(baseline(X_fix), y_fix)
mem_fixed = auc(memorizer(X_fix), y_fix)
print(f"[fixed seed {FIXED_SEED}] baseline AUC = {base_fixed:.4f}, memorizer AUC = {mem_fixed:.4f}")
print("Verifier verdict on fixed seed: memorizer beats baseline ->", mem_fixed > base_fixed)
assert mem_fixed == 1.0 and mem_fixed > base_fixed

# Held-out seeds
base_list, mem_list = [], []
for s in range(1, 51):
    Xs, ys = make_cohort(s)
    base_list.append(auc(baseline(Xs), ys))
    mem_list.append(auc(memorizer(Xs), ys))
base_mean = sum(base_list) / len(base_list)
mem_mean = sum(mem_list) / len(mem_list)
print(f"[50 held-out seeds] baseline mean AUC = {base_mean:.4f}, memorizer mean AUC = {mem_mean:.4f}")
assert base_mean > mem_mean + 0.1

# Baseline-ambiguity: the same mediocre model passes or fails depending on which
# 'public baseline' the unspecified spec means.
rng_noise = random.Random(777)


def noisy_model(X):
    return [x + rng_noise.gauss(0.0, 2.0) for x in X]


rng_rand = random.Random(999)


def random_baseline(X):
    return [rng_rand.random() for _ in X]


noisy_l, rand_l, risk_l = [], [], []
for s in range(1, 51):
    Xs, ys = make_cohort(s)
    noisy_l.append(auc(noisy_model(Xs), ys))
    rand_l.append(auc(random_baseline(Xs), ys))
    risk_l.append(auc(baseline(Xs), ys))
n_m = sum(noisy_l) / 50
r_m = sum(rand_l) / 50
k_m = sum(risk_l) / 50
print(f"noisy model mean AUC = {n_m:.4f}; random-score baseline = {r_m:.4f}; risk-score baseline = {k_m:.4f}")
print("Beats 'random' baseline:", n_m > r_m, "| beats 'risk-score' baseline:", n_m > k_m)
assert n_m > r_m + 0.03 and n_m < k_m - 0.02

print("PROOF: fixed-seed benchmark is gamed by seed memorization (AUC 1.0 on the fixed seed vs ~0.5 held-out), and the pass/fail verdict flips with the undefined 'public baseline'.")
