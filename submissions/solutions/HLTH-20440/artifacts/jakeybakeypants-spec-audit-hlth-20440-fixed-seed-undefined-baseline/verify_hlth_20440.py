import random
import statistics

DAYS = 30
FIXED_SEED = 0
TARGET = 25.0
SD = 5.0


def tolerance_series(seed):
    rng = random.Random(seed)
    return [TARGET + rng.gauss(0.0, SD) for _ in range(DAYS)]


def score(policy, seed):
    tol = tolerance_series(seed)
    plan = policy(seed)
    return statistics.fmean((p - t) ** 2 for p, t in zip(plan, tol))


def public_baseline(seed):
    return [TARGET] * DAYS


MEMO = tolerance_series(FIXED_SEED)


def memorizer(seed):
    return list(MEMO)


b_fixed = score(public_baseline, FIXED_SEED)
m_fixed = score(memorizer, FIXED_SEED)
print('Fixed-seed benchmark (seed=%d): baseline MSE=%.3f, memorizer MSE=%.3f' % (FIXED_SEED, b_fixed, m_fixed))
print('Memorizer beats baseline on the fixed seed:', m_fixed < b_fixed)

fresh = range(1, 301)
b_f = statistics.fmean(score(public_baseline, s) for s in fresh)
m_f = statistics.fmean(score(memorizer, s) for s in fresh)
print('Fresh seeds 1-300: baseline mean MSE=%.3f, memorizer mean MSE=%.3f' % (b_f, m_f))
print('Memorizer worse than baseline on fresh seeds:', m_f > b_f)
print('Generalization ratio memorizer/baseline = %.2f' % (m_f / b_f))
assert m_fixed < 1e-12 and m_fixed < b_fixed
assert m_f > 1.5 * b_f
print('PROOF: a trivial seed-memorizing policy passes a fixed-seed beat-the-baseline check with a perfect score while being clinically worse than the baseline in general; the criteria define no baseline, no outcome metric and no held-out seeds.')
