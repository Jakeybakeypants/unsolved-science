import random
import math

# HLTH-20707: qualitative empirical-ethics study (German, staff moral awareness of
# restrictions of liberty in inpatient dementia care) paired with
# tier2_simulation / docker_benchmark and the criterion
# 'fixed-seed benchmark container objectively beating the public baseline'.
# The spec defines no simulator, no metric, no baseline and no ground truth.
# Any harness satisfying the wording therefore has to invent them. This script
# builds the most natural such harness: a fixed-seed synthetic staff-survey
# classification task, scored by accuracy against a majority-class baseline.
# It then shows that an embedded answer key 'beats the baseline' perfectly
# while carrying zero information about moral problem awareness.

FIXED_SEED = 12345
N = 200
P_AWARE = 0.6  # arbitrary, since the spec gives no prevalence


def make(seed, n=N):
    r = random.Random(seed)
    # Features: tenure, ward ratio, training hours. Labels are independent of them,
    # because the spec supplies no generative model linking them.
    X = [[r.gauss(0, 1) for _ in range(3)] for _ in range(n)]
    y = [1 if r.random() < P_AWARE else 0 for _ in range(n)]
    return X, y


def acc(pred, y):
    return sum(1 for a, b in zip(pred, y) if a == b) / len(y)


def majority_baseline(train_y, n):
    m = 1 if sum(train_y) * 2 >= len(train_y) else 0
    return [m] * n


# The 'solver': an answer key frozen from the fixed-seed container.
# It never looks at the features.
_, KEY = make(FIXED_SEED)


def memorizer(X):
    return [KEY[i % len(KEY)] for i in range(len(X))]


# Part 1: score on the fixed-seed benchmark
Xf, yf = make(FIXED_SEED)
_, ytr = make(999)
b_fixed = acc(majority_baseline(ytr, len(yf)), yf)
m_fixed = acc(memorizer(Xf), yf)
print('FIXED-SEED benchmark (seed=%d, n=%d)' % (FIXED_SEED, N))
print('  public-style baseline (majority) accuracy : %.3f' % b_fixed)
print('  answer-key memorizer accuracy             : %.3f' % m_fixed)
print('  memorizer beats baseline                  :', m_fixed > b_fixed)

# Part 2: score on fresh seeds from the identical task
bs, ms = [], []
for s in range(1000, 1200):
    X, y = make(s)
    bs.append(acc(majority_baseline(ytr, len(y)), y))
    ms.append(acc(memorizer(X), y))
mb = sum(bs) / len(bs)
mm = sum(ms) / len(ms)
sd = math.sqrt(sum((v - mm) ** 2 for v in ms) / (len(ms) - 1))
print('FRESH seeds (200 reseeds of the same task)')
print('  baseline mean accuracy    : %.3f' % mb)
print('  memorizer mean accuracy   : %.3f (sd %.3f)' % (mm, sd))
print('  memorizer beats baseline  :', mm > mb)

# Part 3: the baseline is unspecified, so the pass threshold is arbitrary
Xa, ya = make(FIXED_SEED)
always1 = acc([1] * len(ya), ya)
coin = acc([random.Random(7).randint(0, 1) for _ in ya], ya)
print('Candidate unspecified baselines on the same fixed seed: '
      'always-aware=%.3f coin=%.3f majority=%.3f' % (always1, coin, b_fixed))
print('  threshold to beat varies by %.3f depending on baseline choice'
      % (max(always1, coin, b_fixed) - min(always1, coin, b_fixed)))

assert m_fixed == 1.0 and m_fixed > b_fixed
assert mm < mb
print('PROOF: a score of 1.0 against the baseline on the fixed seed is reachable with '
      'zero domain content, and it collapses below baseline on reseeding. The '
      'criterion cannot tell understanding of moral problem awareness from a '
      'memorized seed.')
