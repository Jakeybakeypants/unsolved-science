import random

SEED = 12345
N = 400
P = 0.10
ARMS = 3


def cohort(seed):
    rng = random.Random(seed)
    return [[1 if rng.random() < P else 0 for _ in range(ARMS)] for _ in range(N)]


def rate(policy, seed):
    c = cohort(seed)
    return sum(c[i][policy(i)] for i in range(N)) / N


def baseline(i):
    return 0


# 'Submission' built by replaying the public fixed seed: picks, per patient,
# the mesh arm that happens not to recur on that exact seeded cohort.
known = cohort(SEED)
lookup = [min(range(ARMS), key=lambda a: known[i][a]) for i in range(N)]


def overfit(i):
    return lookup[i]


b_fixed = rate(baseline, SEED)
o_fixed = rate(overfit, SEED)
print('Fixed seed %d: baseline recurrence=%.4f overfit=%.4f' % (SEED, b_fixed, o_fixed))
print('Verifier verdict on fixed seed: overfit beats baseline =', o_fixed < b_fixed)

fresh = range(1000, 1200)
bs = [rate(baseline, s) for s in fresh]
os_ = [rate(overfit, s) for s in fresh]
mb = sum(bs) / len(bs)
mo = sum(os_) / len(os_)
print('200 fresh seeds: baseline mean=%.4f overfit mean=%.4f' % (mb, mo))
wins = sum(1 for x, y in zip(os_, bs) if x < y)
print('Fresh seeds where overfit wins: %d/200' % wins)
print('True effect of every arm is identical (p=%.2f): no real improvement exists.' % P)
assert o_fixed < b_fixed
assert abs(mo - mb) < 0.01
print('PROOF: fixed-seed benchmark rewards memorisation; gain is pure overfitting.')
