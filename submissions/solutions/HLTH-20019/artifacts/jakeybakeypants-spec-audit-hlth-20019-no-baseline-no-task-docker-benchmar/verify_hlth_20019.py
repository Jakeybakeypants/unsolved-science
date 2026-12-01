import math
import random

# HLTH-20019 spec: tier2_simulation / docker_benchmark, criteria:
# 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.'
# The problem has no task, dataset, metric, or baseline defined (the statement
# is a catalog template; the source is a 2010 review/position paper).
# We model the only checkable contract: score(candidate) > score(baseline) under a
# fixed seed. Without a specified metric/dataset, the submitter picks both.

def make_task(seed, n=200):
    rng = random.Random(seed)
    xs = [rng.gauss(0, 1) for _ in range(n)]
    ys = [rng.gauss(0, 1) for _ in range(n)]  # pure noise labels
    return xs, ys

def mse(pred, ys):
    return sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys)

# 'Public baseline' is undefined: submitter chooses a weak one (predict 5.0).
def baseline(xs):
    return [5.0 for _ in xs]

# 'Candidate' memorizes the fixed-seed labels (regenerates them from the seed).
def cheat(seed, n=200):
    return make_task(seed, n)[1]

SEED = 1234
xs, ys = make_task(SEED)
b = mse(baseline(xs), ys)
c = mse(cheat(SEED), ys)
print('fixed-seed baseline MSE  :', round(b, 4))
print('fixed-seed cheat MSE     :', round(c, 4))
print('cheat beats baseline     :', c < b)

# Fresh seeds: cheat has no signal (labels are noise), advantage vanishes.
res = []
for s in range(1, 21):
    x2, y2 = make_task(s + 10000)
    res.append(mse(cheat(SEED), y2))
print('cheat MSE on fresh seeds :', round(sum(res) / len(res), 4), '(~2.0 = worse than predicting 0)')

# Metric choice: a trivial constant predictor 'beats' a baseline under a chosen metric.
def mean_abs_bias(pred, ys):
    return abs(sum(pred) / len(pred) - sum(ys) / len(ys))
print('metric-shopping: bias of cheat on fixed seed =', round(mean_abs_bias(cheat(SEED), ys), 6))
assert c == 0.0 and c < b
assert sum(res) / len(res) > 1.5
print('PROOF: criteria are satisfiable by seed memorization on a self-chosen task/metric/baseline; no scientific content is required.')
