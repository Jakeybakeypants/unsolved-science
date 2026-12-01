import random
import statistics

# Toy labour-market (monopsony) simulation standing in for the unspecified
# 'docker_benchmark' of SOC-20647. The criteria never define the model, the
# baseline, the metric, the seed policy or the number of runs. That is the gap.
P = 10.0      # revenue per worker
A = 2.0       # labour supply intercept
B = 1.0       # labour supply slope in wage
SIGMA = 1.0   # supply shock scale
T = 200       # periods per run
FIXED_SEED = 12345


def shocks(seed):
    rng = random.Random(seed)
    return [rng.gauss(0.0, 1.0) for _ in range(T)]


def profit(wages, eps):
    total = 0.0
    for w, e in zip(wages, eps):
        labour = max(0.0, A + B * w + SIGMA * e)
        total += (P - w) * labour
    return total / len(eps)


# Public baseline: constant monopsony-optimal wage w* = (P*B - A) / (2B)
W_STAR = (P * B - A) / (2 * B)
baseline_wages = [W_STAR] * T

# Gaming submission: memorise the fixed-seed shock path and play the
# per-period ex-post optimal wage. This is a lookup table, not a policy.
fixed_eps = shocks(FIXED_SEED)
memorised = [(P * B - A - SIGMA * e) / (2 * B) for e in fixed_eps]

b_fixed = profit(baseline_wages, fixed_eps)
m_fixed = profit(memorised, fixed_eps)
print('FIXED SEED %d (what the verifier checks)' % FIXED_SEED)
print('  baseline mean profit : %.3f' % b_fixed)
print('  memorised mean profit: %.3f' % m_fixed)
print('  beats baseline       : %s (+%.3f)' % (m_fixed > b_fixed, m_fixed - b_fixed))

b_list, m_list = [], []
for s in range(1, 101):
    if s == FIXED_SEED:
        continue
    e = shocks(s)
    b_list.append(profit(baseline_wages, e))
    m_list.append(profit(memorised, e))

mb = statistics.mean(b_list)
mm = statistics.mean(m_list)
wins = sum(1 for x, y in zip(m_list, b_list) if x > y)
print('100 FRESH SEEDS (out of sample)')
print('  baseline mean profit : %.3f' % mb)
print('  memorised mean profit: %.3f' % mm)
print('  memorised wins on %d of %d seeds' % (wins, len(b_list)))

assert m_fixed > b_fixed
assert mm < mb
print('PROOF: a hard-coded seed-specific table beats the baseline on the fixed seed')
print('but is strictly worse than the baseline out of sample, so the fixed-seed')
print('criterion cannot distinguish overfitting from a genuine improvement.')
