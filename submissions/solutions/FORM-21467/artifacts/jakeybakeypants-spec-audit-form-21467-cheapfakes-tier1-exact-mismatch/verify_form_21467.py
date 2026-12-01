import math
import random

# FORM-21467: 'Grand Challenge On Detecting Cheapfakes' (computer vision, ACM MM 2023 grand challenge).
# Spec: tier1_formal + exact_numeric_verifier, 'zero approximation'.
# The underlying task is an empirical classification task on a dataset
# (out-of-context image/caption pairs). Any quantitative claim is a
# finite-sample statistic (accuracy / F1) that is not exact and depends on
# the test split, threshold and seed. We demonstrate three defects.

def make_data(n, seed, pos_rate=0.5):
    rnd = random.Random(seed)
    ys, scores = [], []
    for _ in range(n):
        y = 1 if rnd.random() < pos_rate else 0
        s = rnd.gauss(0.6 * y, 1.0)  # weak detector signal
        ys.append(y)
        scores.append(s)
    return ys, scores

def acc(ys, sc, t):
    return sum((s > t) == bool(y) for y, s in zip(ys, sc)) / len(ys)

# 1) Exact verification is impossible for an empirical metric: the same
# detector yields different 'accuracy' on different fixed seeds/splits.
N = 200
accs = []
for seed in range(50):
    ys, sc = make_data(N, seed)
    accs.append(acc(ys, sc, 0.3))
mean = sum(accs) / len(accs)
sd = math.sqrt(sum((a - mean) ** 2 for a in accs) / (len(accs) - 1))
print(f'[1] same detector, 50 test splits: acc min={min(accs):.3f} max={max(accs):.3f} sd={sd:.3f}')
print('    -> an exact/zero-approximation check cannot define a pass bar; spread is', round(max(accs) - min(accs), 3))

# 2) Fixed-seed / split overfitting: choose threshold on the verifier's
# fixed split (seed 0), report inflated accuracy vs fresh data.
ys0, sc0 = make_data(N, 0)
best_t = max((t / 100 for t in range(-100, 200)), key=lambda t: acc(ys0, sc0, t))
acc_fixed = acc(ys0, sc0, best_t)
fresh = [acc(*make_data(N, s), best_t) for s in range(1000, 1200)]
print(f'[2] tuned-on-fixed-split acc={acc_fixed:.3f} vs fresh mean={sum(fresh)/len(fresh):.3f}')

# 3) Memorization hack: a lookup table keyed on the public test items scores
# 100% with zero detection ability (no generalization constraint).
ys, sc = make_data(N, 7)
keys = [round(s, 9) for s in sc]
table = dict(zip(keys, ys))
hack = sum(table[k] == y for k, y in zip(keys, ys)) / N
ys2, sc2 = make_data(N, 8)
unseen = sum(table.get(round(s, 9), 0) == y for s, y in zip(sc2, ys2)) / N
print(f'[3] lookup-table on public items acc={hack:.3f}; on unseen items acc={unseen:.3f}')

assert max(accs) - min(accs) > 0.05
assert hack == 1.0 and unseen < 0.7
print('PROOF: tier1 exact verification is mismatched to an empirical CV benchmark; no dataset, metric, split or threshold is fixed.')
