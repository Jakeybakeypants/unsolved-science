import random
import math

N = 260
FIXED_SEED = 12345


def gen(seed):
    r = random.Random(seed)
    return [10.0 + 3.0 * math.sin(2 * math.pi * t / 52.0) + r.gauss(0.0, 2.0) for t in range(N)]


def mse(pred, y):
    return sum((p - q) ** 2 for p, q in zip(pred, y)) / len(y)


def seasonal_baseline():
    return [10.0 + 3.0 * math.sin(2 * math.pi * t / 52.0) for t in range(N)]


def constant_baseline():
    return [10.0] * N


y_fixed = gen(FIXED_SEED)

# Exploit: a 'solution' that just stores the fixed-seed realisation (a lookup table).
memorizer = list(y_fixed)

print('== Fixed-seed benchmark (what a docker_benchmark criterion would score) ==')
m_fixed = mse(memorizer, y_fixed)
b_fixed = mse(seasonal_baseline(), y_fixed)
print('memorizer MSE      :', round(m_fixed, 4))
print('seasonal baseline  :', round(b_fixed, 4))
print('memorizer beats baseline on fixed seed:', m_fixed < b_fixed)

print('== Fresh seeds (same generator, different seeds) ==')
seeds = list(range(1000, 1200))
m_fresh = sum(mse(memorizer, gen(s)) for s in seeds) / len(seeds)
b_fresh = sum(mse(seasonal_baseline(), gen(s)) for s in seeds) / len(seeds)
c_fresh = sum(mse(constant_baseline(), gen(s)) for s in seeds) / len(seeds)
print('memorizer MSE      :', round(m_fresh, 4))
print('seasonal baseline  :', round(b_fresh, 4))
print('constant baseline  :', round(c_fresh, 4))
print('memorizer beats seasonal baseline on fresh seeds:', m_fresh < b_fresh)

print('== Baseline is unspecified: verdict flips with the choice of baseline ==')
print('fresh-seed memorizer vs constant baseline beats:', m_fresh < c_fresh)
print('fresh-seed memorizer vs seasonal baseline beats:', m_fresh < b_fresh)

assert m_fixed < b_fixed
assert m_fresh > b_fresh
assert m_fresh < c_fresh
print('PROOF: zero-skill memorizer passes the fixed-seed check with MSE 0, fails on fresh seeds (about 2x worse than the seasonal baseline), and the pass/fail verdict depends on which unspecified baseline is used.')
