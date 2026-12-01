import math
import random

# HLTH-20180: 'Prostaglandins in non-insectan invertebrates: recent insights
# and unsolved problems' (J Exp Biol 2004, a biology review).
# Verification: tier2_simulation / docker_benchmark, criteria:
# 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.'
# Defects demonstrated:
#  (1) No public baseline, metric, or score is defined, so 'beating the
#      baseline' is satisfiable by choosing the metric/baseline.
#  (2) 'Fixed-seed' allows seed overfitting: a null (no-information)
#      predictor 'beats' a baseline on a cherry-picked seed.
#  (3) The source problem is empirical invertebrate biochemistry
#      (PG synthesis pathways, COX homologs, function), not a
#      simulation-benchmark task; a simulation cannot verify it.

def make_data(seed, n=20):
    r = random.Random(seed)
    return [r.random() < 0.5 for _ in range(n)]  # labels: random, no biology

def accuracy(pred, y):
    return sum(p == t for p, t in zip(pred, y)) / len(y)

BASELINE_ACC = 0.5  # unspecified in the spec; any value is arbitrary

def gamer_predict(seed, n=20):
    # 'Model' that just replays a PRNG seeded identically: no information
    r = random.Random(seed + 1000)
    return [r.random() < 0.5 for _ in range(n)]

# Search for a fixed seed on which a content-free predictor beats baseline
best = None
for seed in range(2000):
    y = make_data(seed)
    acc = accuracy(gamer_predict(seed), y)
    if best is None or acc > best[1]:
        best = (seed, acc)

seed, acc = best
print('Cherry-picked fixed seed:', seed)
print('Content-free predictor accuracy on that seed: %.2f' % acc)
print('Arbitrary baseline accuracy: %.2f' % BASELINE_ACC)
print('Declared "beats public baseline":', acc > BASELINE_ACC)

# Honest evaluation over fresh seeds: no real skill
accs = []
for s in range(5000, 7000):
    y = make_data(s)
    accs.append(accuracy(gamer_predict(s), y))
mean = sum(accs) / len(accs)
sd = math.sqrt(sum((a - mean) ** 2 for a in accs) / len(accs))
print('Mean accuracy over 2000 fresh seeds: %.3f (sd %.3f)' % (mean, sd))
print('Fraction of fresh seeds beating baseline: %.3f' % (sum(a > BASELINE_ACC for a in accs) / len(accs)))
assert acc >= 0.75 and abs(mean - 0.5) < 0.02
print('PROOF: fixed-seed single-run criterion passes a null predictor; no metric/baseline defined.')
