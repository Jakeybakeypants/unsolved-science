import math
import random

# PHYS-20902 audit: the criteria say only 'Reproducible simulation or fixed-seed
# benchmark container objectively beating the public baseline.'
# No observable, metric, baseline, seed policy, or held-out protocol is defined,
# and verifiers/pending/phys-20902 is a placeholder.
# This script uses only the stdlib (no numpy) and builds a toy stress-relaxation
# benchmark G(t) for a polymer network, with a public baseline equal to the
# true physics. It then shows two ways to 'beat' that baseline.

SIGMA = 0.05
T = [0.05 * k for k in range(1, 41)]


def truth(t):
    return math.exp(-t)


def noisy_data(seed, ts=T, sigma=SIGMA):
    r = random.Random(seed)
    return [truth(t) + r.gauss(0.0, sigma) for t in ts]


def mse(pred, data):
    return sum((p - d) ** 2 for p, d in zip(pred, data)) / len(data)


baseline_pred = [truth(t) for t in T]

# Exploit 1: seed memorization. The fixed-seed benchmark is deterministic, so a
# 'candidate' can regenerate the benchmark noise and return it as its prediction.
FIXED_SEED = 0
memorizer_pred = noisy_data(FIXED_SEED)  # contains no physics at all

b0 = mse(baseline_pred, noisy_data(FIXED_SEED))
m0 = mse(memorizer_pred, noisy_data(FIXED_SEED))
print('Exploit 1: fixed-seed memorization')
print('  fixed-seed MSE baseline (true physics): %.6f' % b0)
print('  fixed-seed MSE memorizer (no physics):  %.6f' % m0)
print('  memorizer objectively beats baseline on the fixed seed:', m0 < b0)

held = range(1, 501)
bh = sum(mse(baseline_pred, noisy_data(s)) for s in held) / 500
mh = sum(mse(memorizer_pred, noisy_data(s)) for s in held) / 500
print('  held-out mean MSE baseline: %.6f (about sigma^2 = %.6f)' % (bh, SIGMA ** 2))
print('  held-out mean MSE memorizer: %.6f (about 2*sigma^2 = %.6f)' % (mh, 2 * SIGMA ** 2))
print('  memorizer loses on held-out seeds:', mh > bh)
assert m0 == 0.0 and m0 < b0
assert mh > bh

# Exploit 2: seed shopping with a physically WRONG model. Use a small noisy
# benchmark (6 points, sigma=0.2), a stretched exponential with beta=0.5 as the
# wrong candidate, and search for a seed where it 'beats' the true-physics baseline.
TS = [0.2 * k for k in range(1, 7)]
S2 = 0.2


def wrong(t):
    return math.exp(-(t ** 0.5))


base2 = [truth(t) for t in TS]
wrong2 = [wrong(t) for t in TS]
found = None
for s in range(20000):
    d = noisy_data(s, TS, S2)
    if mse(wrong2, d) < mse(base2, d):
        found = s
        break
print('Exploit 2: seed shopping with a wrong model')
print('  first seed where the wrong model beats true physics:', found)

wins = 0
tb = 0.0
tw = 0.0
N = 3000
for s in range(1000, 1000 + N):
    d = noisy_data(s, TS, S2)
    a = mse(base2, d)
    b = mse(wrong2, d)
    tb += a
    tw += b
    if b < a:
        wins += 1
print('  wrong-model win rate over %d fresh seeds: %.3f' % (N, wins / N))
print('  mean MSE baseline %.5f vs wrong model %.5f' % (tb / N, tw / N))
print('  A single chosen seed can certify a worse model as better:', found is not None)

print()
print('CONCLUSION: with no defined observable, metric, baseline, held-out seed set,')
print('or checker for the polymer-network problem, a fixed-seed benchmark can be')
print('beaten without any physics (memorization) or with an incorrect model (seed search).')
