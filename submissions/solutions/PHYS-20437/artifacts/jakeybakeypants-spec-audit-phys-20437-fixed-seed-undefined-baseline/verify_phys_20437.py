import random
import math

N = 2000
SD = 0.15
K = 4.0
FIXED_SEED = 0


def feedstock(seed):
    r = random.Random(seed)
    return [0.5 + r.gauss(0.0, SD) for _ in range(N)]


def mean_yield(policy, optima):
    total = 0.0
    for i, o in enumerate(optima):
        u = policy(i)
        total += 1.0 - K * (u - o) ** 2
    return total / len(optima)


def baseline(i):
    return 0.5


memo = feedstock(FIXED_SEED)


def overfit(i):
    return memo[i]


fixed = feedstock(FIXED_SEED)
b_fixed = mean_yield(baseline, fixed)
o_fixed = mean_yield(overfit, fixed)

held = []
for s in range(1, 21):
    o = feedstock(s)
    held.append((mean_yield(baseline, o), mean_yield(overfit, o)))
b_held = sum(h[0] for h in held) / len(held)
o_held = sum(h[1] for h in held) / len(held)

print('Toy cellulosic-process benchmark (per-batch feedstock variability, fixed seed)')
print('fixed seed %d: baseline=%.4f memorized=%.4f -> beats baseline: %s' % (FIXED_SEED, b_fixed, o_fixed, o_fixed > b_fixed))
print('20 held-out seeds: baseline=%.4f memorized=%.4f -> beats baseline: %s' % (b_held, o_held, o_held > b_held))
print('fixed-seed gain = %+.4f, held-out gain = %+.4f' % (o_fixed - b_fixed, o_held - b_held))

assert o_fixed > b_fixed + 0.05
assert o_held < b_held - 0.05
assert not math.isnan(o_held)
print('PROOF: a lookup table of the fixed-seed noise passes the stated criterion but is strictly worse than baseline on fresh seeds.')
