import math
import random

D = 3.0
BMAX = 2.0 * D
SIGMA_TRUE = math.pi * D * D
N = 200
FIXED_SEED = 12345


def honest(seed, n=N):
    r = random.Random(seed)
    hit = 0
    for _ in range(n):
        x = r.uniform(-BMAX, BMAX)
        y = r.uniform(-BMAX, BMAX)
        if x * x + y * y < D * D:
            hit += 1
    return hit / n * (2 * BMAX) ** 2


ERR0 = honest(FIXED_SEED) - SIGMA_TRUE


def gamed(seed):
    # seed-keyed correction: cancels the noise of the one published benchmark seed
    return honest(seed) - ERR0


def rmse(fn, seeds):
    return math.sqrt(sum((fn(s) - SIGMA_TRUE) ** 2 for s in seeds) / len(seeds))


b_fixed = abs(honest(FIXED_SEED) - SIGMA_TRUE)
g_fixed = abs(gamed(FIXED_SEED) - SIGMA_TRUE)
fresh = range(1000, 1400)
b_fresh = rmse(honest, fresh)
g_fresh = rmse(gamed, fresh)

print('toy gas-phase hard-sphere cross-section benchmark, true sigma = %.4f' % SIGMA_TRUE)
print('fixed seed  baseline abs err = %.4f' % b_fixed)
print('fixed seed  gamed    abs err = %.2e  (beats baseline)' % g_fixed)
print('fresh seeds baseline RMSE    = %.4f' % b_fresh)
print('fresh seeds gamed    RMSE    = %.4f' % g_fresh)
assert g_fixed < 1e-9 < b_fixed
assert g_fresh > b_fresh
print('PROOF: fixed-seed scoring rewards seed-keyed overfitting; the gamed solver is strictly worse on fresh seeds (%.2fx).' % (g_fresh / b_fresh))
