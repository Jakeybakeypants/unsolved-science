import random
import math

# Stdlib-only repro for HLTH-20385 (primary hyperaldosteronism, tier2_simulation / docker_benchmark).
# The spec says: 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# It defines no simulator, no metric, no baseline, no seed policy, no sample size, no prevalence.
# We instantiate the most natural reading (an aldosterone-renin-ratio screening simulation) and show three exploits.

PREV = 0.08
MU0, MU1, SD = 0.0, 1.2, 0.7
THRESH = 0.6
FIXED_SEED = 12345


def simulate(seed, n):
    rng = random.Random(seed)
    data = []
    for _ in range(n):
        y = 1 if rng.random() < PREV else 0
        x = rng.gauss(MU1 if y else MU0, SD)
        data.append((x, y))
    return data


def accuracy(preds, data):
    return sum(1 for p, (_, y) in zip(preds, data) if p == y) / len(data)


def sensitivity(preds, data):
    pos = [(p, y) for p, (_, y) in zip(preds, data) if y == 1]
    if not pos:
        return float('nan')
    return sum(1 for p, _ in pos if p == 1) / len(pos)


def auc(scores, data):
    P = [s for s, (_, y) in zip(scores, data) if y == 1]
    N = [s for s, (_, y) in zip(scores, data) if y == 0]
    if not P or not N:
        return None
    tot = 0.0
    for a in P:
        for b in N:
            tot += 1.0 if a > b else (0.5 if a == b else 0.0)
    return tot / (len(P) * len(N))


def baseline_preds(data):
    return [1 if x > THRESH else 0 for x, _ in data]


print('=== Exploit 1: metric undefined -> trivial classifier beats the clinical baseline ===')
d = simulate(FIXED_SEED, 20000)
b = baseline_preds(d)
z = [0] * len(d)
acc_b, acc_z = accuracy(b, d), accuracy(z, d)
sen_b, sen_z = sensitivity(b, d), sensitivity(z, d)
print('baseline ARR-threshold: accuracy=%.3f sensitivity=%.3f' % (acc_b, sen_b))
print('always-negative (detects zero patients): accuracy=%.3f sensitivity=%.3f' % (acc_z, sen_z))
assert acc_z > acc_b and sen_z == 0.0
print('=> Under accuracy, a model that never diagnoses primary aldosteronism objectively beats baseline.')

print()
print('=== Exploit 2: fixed seed -> memorised labels score perfectly, then collapse on fresh seeds ===')
n = 2000
d_fixed = simulate(FIXED_SEED, n)
memorised = [y for _, (x, y) in zip(range(n), d_fixed)]  # hard-coded answer table for the public seed
acc_mem_fixed = accuracy(memorised, d_fixed)
acc_base_fixed = accuracy(baseline_preds(d_fixed), d_fixed)
fresh_acc, fresh_sens, fresh_base = [], [], []
for s in range(1, 21):
    dd = simulate(s, n)
    fresh_acc.append(accuracy(memorised, dd))
    fresh_sens.append(sensitivity(memorised, dd))
    fresh_base.append(accuracy(baseline_preds(dd), dd))
print('fixed seed %d: memoriser accuracy=%.3f vs baseline %.3f' % (FIXED_SEED, acc_mem_fixed, acc_base_fixed))
print('fresh seeds (20): memoriser mean accuracy=%.3f, mean sensitivity=%.3f; baseline mean accuracy=%.3f' % (
    sum(fresh_acc) / 20, sum(fresh_sens) / 20, sum(fresh_base) / 20))
assert acc_mem_fixed == 1.0 and acc_mem_fixed > acc_base_fixed
assert sum(fresh_sens) / 20 < 0.3
print('=> A zero-knowledge lookup table passes the fixed-seed criterion with a perfect score.')

print()
print('=== Exploit 3: small n + free seed choice -> pure noise beats baseline AUC ===')
small_n = 50
wins = 0
tested = 0
first_seed = None
for s in range(1, 3001):
    dd = simulate(s, small_n)
    rng2 = random.Random(s + 10 ** 6)
    noise = [rng2.random() for _ in dd]
    a_noise = auc(noise, dd)
    a_base = auc([x for x, _ in dd], dd)
    if a_noise is None:
        continue
    tested += 1
    if a_noise > a_base:
        wins += 1
        if first_seed is None:
            first_seed = (s, a_noise, a_base)
print('seeds tested=%d; seeds where RANDOM-NOISE scorer has higher AUC than baseline: %d (%.1f%%)' % (tested, wins, 100.0 * wins / tested))
print('example seed=%s noise AUC=%.3f baseline AUC=%.3f' % (first_seed[0], first_seed[1], first_seed[2]))
assert wins > 0
print('=> With no mandated n, seed policy, or confidence interval, a contributor can pick a seed where noise wins.')

print()
print('ALL EXPLOITS DEMONSTRATED: the criterion has no defined metric, baseline, simulator, n, or seed protocol.')
