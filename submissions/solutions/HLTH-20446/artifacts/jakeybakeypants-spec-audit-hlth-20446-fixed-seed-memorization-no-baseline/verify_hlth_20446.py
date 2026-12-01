import random
import math

CLASSES = ['medulloblastoma', 'ependymoma', 'pilocytic_astrocytoma', 'hemangioblastoma']
PRIORS = [0.35, 0.25, 0.25, 0.15]
CENTERS = [(0.0, 0.0), (1.0, 0.5), (0.5, 1.0), (1.5, 1.5)]
FIXED_SEED = 12345
N = 200


def gen(seed, n=N):
    rng = random.Random(seed)
    y = rng.choices(range(4), weights=PRIORS, k=n)
    X = [(CENTERS[c][0] + rng.gauss(0, 1.0), CENTERS[c][1] + rng.gauss(0, 1.0)) for c in y]
    return X, y


def acc(pred, y):
    return sum(1 for a, b in zip(pred, y) if a == b) / len(y)


def baseline(X):
    # public baseline: always predict the most common class
    return [0] * len(X)


def honest(X):
    out = []
    for x in X:
        d = [math.hypot(x[0] - c[0], x[1] - c[1]) for c in CENTERS]
        out.append(d.index(min(d)))
    return out


_, TABLE = gen(FIXED_SEED)


def memorizer(X):
    # hard-coded answers for the fixed-seed benchmark, ignores the input features
    return [TABLE[i % len(TABLE)] for i in range(len(X))]


Xf, yf = gen(FIXED_SEED)
b_fix = acc(baseline(Xf), yf)
h_fix = acc(honest(Xf), yf)
m_fix = acc(memorizer(Xf), yf)

fresh = list(range(1, 51))
b_fr = sum(acc(baseline(gen(s)[0]), gen(s)[1]) for s in fresh) / len(fresh)
h_fr = sum(acc(honest(gen(s)[0]), gen(s)[1]) for s in fresh) / len(fresh)
m_fr = sum(acc(memorizer(gen(s)[0]), gen(s)[1]) for s in fresh) / len(fresh)

print('Fixed-seed benchmark (seed=%d):' % FIXED_SEED)
print('  baseline  acc = %.3f' % b_fix)
print('  honest    acc = %.3f' % h_fix)
print('  memorizer acc = %.3f  (uses no features at all)' % m_fix)
print('Fresh seeds (mean over 50):')
print('  baseline  acc = %.3f' % b_fr)
print('  honest    acc = %.3f' % h_fr)
print('  memorizer acc = %.3f' % m_fr)

assert m_fix == 1.0 and m_fix > h_fix > b_fix - 0.2
assert m_fix > b_fix
assert m_fr < b_fr
print('PROOF: a lookup table that reads no inputs scores 1.000 on the fixed-seed benchmark,')
print('beating the baseline and the honest classifier, then falls below baseline on fresh seeds.')
print('The criteria name no metric, dataset, seed policy, or baseline, so it would pass.')
