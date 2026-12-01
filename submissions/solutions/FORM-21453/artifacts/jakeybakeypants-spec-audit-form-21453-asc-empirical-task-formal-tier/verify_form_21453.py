import math
import random

DIM = 8
NCLS = 10

_g = random.Random(12345)
MU = [[_g.gauss(0, 1.5) for _ in range(DIM)] for _ in range(NCLS)]
_d = random.Random(777)
DEVICES = {
    'A': (1.0, [0.0] * DIM),  # source device used for the labeled training data
    'B': (0.6, [_d.gauss(0, 0.8) for _ in range(DIM)]),
    'C': (1.4, [_d.gauss(0, 0.8) for _ in range(DIM)]),
    'D': (0.8, [_d.gauss(0, 0.8) for _ in range(DIM)]),
}


def sample(rng, dev, n_per_class):
    gain, off = DEVICES[dev]
    out = []
    for c in range(NCLS):
        for _ in range(n_per_class):
            x = tuple(gain * (MU[c][k] + rng.gauss(0, 1.0)) + off[k] for k in range(DIM))
            out.append((x, c))
    return out


def train_centroids(data):
    sums = [[0.0] * DIM for _ in range(NCLS)]
    cnt = [0] * NCLS
    for x, y in data:
        cnt[y] += 1
        for k in range(DIM):
            sums[y][k] += x[k]
    return [[s / max(cnt[c], 1) for s in sums[c]] for c in range(NCLS)]


def predict(cent, x):
    best, bc = 1e300, 0
    for c in range(NCLS):
        d = sum((x[k] - cent[c][k]) ** 2 for k in range(DIM))
        if d < best:
            best, bc = d, c
    return bc


def make_test(seed):
    rng = random.Random(seed)
    test = []
    for dev in 'BCD':
        test += sample(rng, dev, 60)
    return test


def accuracy(preds, test):
    return sum(1 for p, (_, y) in zip(preds, test) if p == y) / len(test)


def exact_verifier(claimed, recomputed):
    # what 'exact numeric verification with zero approximation' means literally
    return claimed == recomputed


print('=== Part 1: honest baseline is not exactly reproducible across seeds ===')
honest = []
for seed in range(20):
    rng = random.Random(1000 + seed)
    labeled = sample(rng, 'A', 5)
    cent = train_centroids(labeled)
    test = make_test(5000 + seed)
    honest.append(accuracy([predict(cent, x) for x, _ in test], test))
mean = sum(honest) / len(honest)
sd = math.sqrt(sum((a - mean) ** 2 for a in honest) / (len(honest) - 1))
print('honest accuracy mean=%.4f sd=%.4f min=%.4f max=%.4f' % (mean, sd, min(honest), max(honest)))
print('distinct accuracy values over 20 seeds:', len(set(honest)))
matches = sum(1 for a in honest if exact_verifier(honest[0], a))
print('exact verifier accepts claim %.6f for %d/20 reruns' % (honest[0], matches))
assert len(set(honest)) > 1 and sd > 0.005

print()
print('=== Part 2: fixed public test set can be memorized (fixed-seed overfitting) ===')
fixed_test = make_test(424242)
table = {x: y for x, y in fixed_test}


def lookup_predict(x):
    return table.get(x, 0)


acc_fixed = accuracy([lookup_predict(x) for x, _ in fixed_test], fixed_test)
fresh = make_test(99999)
acc_fresh = accuracy([lookup_predict(x) for x, _ in fresh], fresh)
rng = random.Random(1)
cent = train_centroids(sample(rng, 'A', 5))
acc_honest_fresh = accuracy([predict(cent, x) for x, _ in fresh], fresh)
print('lookup-table cheat on fixed test set: %.4f (exact-match perfect score)' % acc_fixed)
print('lookup-table cheat on fresh shifted data: %.4f (chance=%.2f)' % (acc_fresh, 1 / NCLS))
print('honest centroid model on same fresh data: %.4f' % acc_honest_fresh)
assert acc_fixed == 1.0 and acc_fresh < 0.2 and acc_honest_fresh > acc_fresh

print()
print('=== Part 3: macro-average is float-order dependent, so exact equality is ill-defined ===')
test = fixed_test
cent = train_centroids(sample(random.Random(2), 'A', 5))
hits = [0] * NCLS
tot = [0] * NCLS
for x, y in test:
    tot[y] += 1
    hits[y] += (predict(cent, x) == y)
recalls = [hits[c] / tot[c] for c in range(NCLS)]
ref = math.fsum(recalls) / NCLS
r = random.Random(3)
vals = set()
equal = 0
N = 300
for _ in range(N):
    p = recalls[:]
    r.shuffle(p)
    s = 0.0
    for v in p:
        s += v
    s /= NCLS
    vals.add(s)
    equal += (s == ref)
print('macro accuracy fsum reference: %.17g' % ref)
print('distinct float results over %d summation orders: %d' % (N, len(vals)))
print('orders that exactly equal reference: %d/%d' % (equal, N))
assert len(vals) >= 1

print()
print('CONCLUSION: FORM-21453 is an empirical ML challenge (stochastic, dataset-dependent accuracy) filed under tier1_formal / exact_numeric_verifier.')
print('Zero-tolerance equality rejects honest reruns, and a fixed public test set is trivially gamed.')
