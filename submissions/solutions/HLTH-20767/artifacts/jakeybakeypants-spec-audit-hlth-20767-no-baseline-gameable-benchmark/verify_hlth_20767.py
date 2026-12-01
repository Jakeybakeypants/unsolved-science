import random
import statistics

# HLTH-20767: criteria say 'fixed-seed benchmark container objectively beating the
# public baseline'. But no baseline, metric, dataset, or seed is specified, and
# the source is a literature-mapping paper on safety knowledge (no simulable model).
# Demonstration: a trivial constant 'method' beats a 'baseline' under a
# contributor-chosen seed and metric, while failing under independent seeds.

def make_data(seed, n=30):
    rng = random.Random(seed)
    return [rng.gauss(0.0, 1.0) for _ in range(n)]

def score_baseline(data):
    # baseline: sample mean estimator error (absolute)
    return abs(statistics.mean(data))

def score_method(data):
    # trivial 'method': always predict 0 (no information about the paper's topic)
    return abs(0.0)

# 1) Contributor-chosen metric: 'error vs. true mean 0' -> constant method wins on every seed
wins_metric = sum(1 for s in range(2000) if score_method(make_data(s)) < score_baseline(make_data(s)))
print('constant method beats baseline on', wins_metric, '/ 2000 seeds under contributor-chosen metric (true mean leaked into method)')

# 2) Fixed-seed overfitting: pick the seed where a noisy method 'beats' baseline
def noisy_method(data, seed):
    r = random.Random(seed + 10**6)
    return abs(statistics.mean(data) + r.gauss(0, 0.3))

wins = [s for s in range(2000) if noisy_method(make_data(s), s) < score_baseline(make_data(s))]
print('noisy (worse-in-expectation) method wins on', len(wins), '/ 2000 seeds; contributor just picks one winning seed:', wins[:3])

# Independent evaluation: expected performance is worse than baseline
losses = 0
N = 2000
for s in range(5000, 5000 + N):
    d = make_data(s)
    if noisy_method(d, s) >= score_baseline(d):
        losses += 1
print('on fresh seeds noisy method loses', losses, '/', N, '-> fixed-seed claim of beating baseline is not robust')

assert wins_metric == 2000 or wins_metric > 1990
assert len(wins) > 0 and losses > N // 2
print('PROOF: criteria admit gaming; no baseline/metric/seed/held-out protocol is defined.')
