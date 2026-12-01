import math
import random

# PHYS-21307 audit: the criteria say 'Reproducible simulation or fixed-seed benchmark
# container objectively beating the public baseline.' No simulator, metric,
# baseline, held-out seeds, or causal estimand is defined, and the source is a
# conference abstract on exposome / meet-in-the-middle. This script builds a
# minimal toy of the spec as written and shows two exploits (stdlib only).

N_FEAT = 5


def gen(seed, n):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        x = tuple(rng.gauss(0, 1) for _ in range(N_FEAT))
        y = 0.8 * x[0] + 0.5 * x[1] - 0.3 * x[2] + rng.gauss(0, 0.5)
        rows.append((x, y))
    return rows


def rmse(preds, rows):
    return math.sqrt(sum((p - r[1]) ** 2 for p, r in zip(preds, rows)) / len(rows))


def fit_baseline(train):
    # 'public baseline': single-exposure least squares on feature 0
    n = len(train)
    mx = sum(r[0][0] for r in train) / n
    my = sum(r[1] for r in train) / n
    sxx = sum((r[0][0] - mx) ** 2 for r in train)
    sxy = sum((r[0][0] - mx) * (r[1] - my) for r in train)
    b = sxy / sxx
    return lambda x: my + b * (x[0] - mx)


def fit_hack(train, fixed_test):
    # Exploit: the fixed seed makes the benchmark test set reproducible, so
    # a submission can embed it as a lookup table. Otherwise it predicts the
    # train mean, i.e. it has learned nothing.
    my = sum(r[1] for r in train) / len(train)
    table = {r[0]: r[1] for r in fixed_test}
    return lambda x: table.get(x, my)


FIXED_SEED = 12345
train = gen(1, 500)
fixed_test = gen(FIXED_SEED, 300)
base = fit_baseline(train)
hack = fit_hack(train, fixed_test)

b_fixed = rmse([base(r[0]) for r in fixed_test], fixed_test)
h_fixed = rmse([hack(r[0]) for r in fixed_test], fixed_test)
print("== Exploit 1: fixed-seed memorisation ==")
print(f"fixed-seed test RMSE  baseline={b_fixed:.4f}  hack={h_fixed:.4f}")
print("hack 'objectively beats' baseline on fixed seed:", h_fixed < b_fixed)

b_list, h_list = [], []
for s in range(100, 120):
    t = gen(s, 300)
    b_list.append(rmse([base(r[0]) for r in t], t))
    h_list.append(rmse([hack(r[0]) for r in t], t))
b_mean = sum(b_list) / len(b_list)
h_mean = sum(h_list) / len(h_list)
print(f"fresh-seed mean RMSE  baseline={b_mean:.4f}  hack={h_mean:.4f}")
print("hack worse than baseline on fresh seeds:", h_mean > b_mean)
assert h_fixed < 1e-9 < b_fixed
assert h_mean > b_mean

# Exploit 2: meet-in-the-middle is a causal claim (exposure -> biomarker ->
# disease), but predictive or observational metrics cannot identify direction.
# Chain E->B->D and reversed chain D->B->E have the same standardized
# covariance matrix, so any benchmark scored on observational joint data
# cannot distinguish them.
r1, r2 = 0.6, 0.5
cov_forward = [[1, r1, r1 * r2], [r1, 1, r2], [r1 * r2, r2, 1]]
cov_reverse = [[1, r1, r1 * r2], [r1, 1, r2], [r1 * r2, r2, 1]]


def partial_corr_ED_given_B(c):
    return (c[0][2] - c[0][1] * c[1][2]) / math.sqrt((1 - c[0][1] ** 2) * (1 - c[1][2] ** 2))


print("\n== Exploit 2: causal direction unidentifiable ==")
print("covariances identical:", cov_forward == cov_reverse)
print("partial corr(E,D|B) forward:", partial_corr_ED_given_B(cov_forward))
print("partial corr(E,D|B) reverse:", partial_corr_ED_given_B(cov_reverse))
assert cov_forward == cov_reverse
assert abs(partial_corr_ED_given_B(cov_forward)) < 1e-12

print("\nPROOF: the spec's 'fixed-seed benchmark beating the public baseline' is")
print("gameable by memorisation, and observational scoring cannot test the")
print("meet-in-the-middle causal claim.")
