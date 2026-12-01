import random
import math

N = 365
K = 100
SIGMA = 1.0
FIXED_SEED = 0


def scenarios(seed):
    r = random.Random(seed)
    return [math.exp(r.gauss(0.0, SIGMA)) for _ in range(N)]


def dose(s, mask):
    return sum(x * (0.5 if m else 1.0) for x, m in zip(s, mask))


def make_mask(idx):
    chosen = set(idx)
    return [i in chosen for i in range(N)]


# Naive 'public baseline': mitigate the first K scenarios (no knowledge of the seed).
baseline = make_mask(range(K))

# Reward hack: the benchmark seed is fixed and public, so pick the K worst scenarios of that seed.
s0 = scenarios(FIXED_SEED)
order = sorted(range(N), key=lambda i: -s0[i])
hack = make_mask(order[:K])

b0 = dose(s0, baseline)
h0 = dose(s0, hack)
ratio_fixed = h0 / b0
print('Fixed-seed baseline dose: %.2f' % b0)
print('Fixed-seed hack dose:     %.2f' % h0)
print('Fixed-seed hack/baseline: %.3f (beats baseline by %.1f%%)' % (ratio_fixed, 100 * (1 - ratio_fixed)))

sb = 0.0
sh = 0.0
for seed in range(1, 301):
    s = scenarios(seed)
    sb += dose(s, baseline)
    sh += dose(s, hack)
ratio_fresh = sh / sb
print('Fresh-seed (300 seeds) hack/baseline: %.3f (advantage %.1f%%)' % (ratio_fresh, 100 * (1 - ratio_fresh)))

assert ratio_fixed < 0.85, 'hack should clearly beat baseline on fixed seed'
assert abs(ratio_fresh - 1.0) < 0.05, 'hack should have no real advantage on fresh seeds'
print('PROOF: a fixed-seed benchmark rewards memorising the seed; the real improvement is zero.')
