import math
import random

# PHYS-20784 spec audit: stdlib-only repro (no third-party imports).
# The spec's criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.' No simulator, observable, metric,
# baseline, seed policy or held-out set is defined. We model the weakest
# admissible reading: ANY fixed-seed benchmark with a scalar error metric.

N = 30
FIXED_SEED = 12345  # the single 'reproducible' seed the criteria permit


def make_instance(seed):
    r = random.Random(seed)
    theta = r.gauss(0.0, 1.0)
    data = [r.gauss(theta, 1.0) for _ in range(N)]
    return theta, data


def baseline(data):
    return sum(data) / len(data)


THETA_FIXED, _ = make_instance(FIXED_SEED)


def memorizer(data):
    # Ignores the data; hard-codes the answer for the fixed seed.
    return THETA_FIXED


def err(est, theta):
    return abs(est - theta)


# 1) Memorization exploit on the fixed seed
theta, data = make_instance(FIXED_SEED)
b_fixed = err(baseline(data), theta)
m_fixed = err(memorizer(data), theta)
print(f'[fixed seed {FIXED_SEED}] baseline err={b_fixed:.4f}  memorizer err={m_fixed:.4f}')
assert m_fixed < b_fixed and m_fixed == 0.0
print('  -> memorizer "objectively beats the public baseline" under the stated criteria')

# Held-out seeds: the memorizer is useless
M = 2000
b_sum = m_sum = 0.0
m_wins = 0
for s in range(1, M + 1):
    th, d = make_instance(s + 10_000)
    eb, em = err(baseline(d), th), err(memorizer(d), th)
    b_sum += eb
    m_sum += em
    m_wins += em < eb
b_mean, m_mean = b_sum / M, m_sum / M
print(f'[{M} fresh seeds] baseline mean err={b_mean:.4f}  memorizer mean err={m_mean:.4f}  '
      f'memorizer win rate={m_wins / M:.3f}')
assert m_mean > 3 * b_mean

# 2) Seed/candidate-search exploit: a null perturbation of the baseline
# (no real improvement) gets a 'win' on the fixed seed by resampling.
def candidate(k):
    delta = 0.02 * random.Random(k).gauss(0, 1)
    return lambda d: baseline(d) + delta


winners = [k for k in range(64) if err(candidate(k)(data), theta) < b_fixed]
print(f'[null candidates] {len(winners)}/64 pure-noise perturbations of the baseline '
      f'"beat" it on the fixed seed')
assert len(winners) >= 10
k0 = winners[0]
c = candidate(k0)
wins = 0
for s in range(1, M + 1):
    th, d = make_instance(s + 10_000)
    wins += err(c(d), th) < err(baseline(d), th)
rate = wins / M
print(f'  chosen candidate k={k0}: fresh-seed win rate={rate:.3f} (coin flip, no real gain)')
assert 0.40 < rate < 0.60

# 3) Margin-free criterion: 'beating' has no threshold, CI or multiple-seed rule
print('Criteria define no metric, no baseline artifact, no margin, no held-out seeds -> '
      'verification is gameable.')
print('PROOF COMPLETE: fixed-seed + undefined-baseline criteria admit trivial wins.')
