import math
import random
from fractions import Fraction

# Stdlib-only demonstration for FORM-21817.
# The catalog entry pairs an operator-learning THEORY survey (convergence rates,
# statistical limits) with tier1_formal / exact_numeric_verifier and the criterion
# 'exact algebraic/numeric verification with zero approximation'.
# No concrete claim, input schema, or held-out protocol is specified, so a finite
# exact check can be satisfied by memorization, and cannot certify any rate.

M = 8


def G(u):
    # target operator: discrete antiderivative (prefix sums), exact integers
    out = []
    s = 0
    for x in u:
        s += x
        out.append(s)
    return out


def sqnorm(v):
    return sum(Fraction(x) * Fraction(x) for x in v)


def sqerr(a, b):
    return sum((Fraction(x) - Fraction(y)) ** 2 for x, y in zip(a, b))


def sample(rng, n):
    return [[rng.randint(-5, 5) for _ in range(M)] for _ in range(n)]


print('PART A: lookup-table pseudo-learner passes an exact zero-error check')
rng = random.Random(0)  # fixed public seed: the verifier's own data can be reproduced
zeros = [0] * M
all_train_exact_zero = True
max_test_rel = 0.0
for n in (10, 20, 40, 80, 160, 320):
    train = sample(rng, n)
    table = {tuple(u): G(u) for u in train}

    def learner(u, table=table):
        return table.get(tuple(u), zeros)

    train_err = sum(sqerr(learner(u), G(u)) for u in train)  # exact Fraction
    test = sample(random.Random(10_000 + n), 200)
    num = sum(sqerr(learner(u), G(u)) for u in test)
    den = sum(sqnorm(G(u)) for u in test)
    rel = float(num / den)
    max_test_rel = max(max_test_rel, rel)
    print(f'  n={n:4d}  exact train error = {train_err}  '
          f'held-out relative sq. error = {rel:.4f}')
    if train_err != 0:
        all_train_exact_zero = False
    # held-out error must stay near 1 (no generalization) for this to be a valid exploit
    assert rel > 0.9

assert all_train_exact_zero
print('  => exact error is identically 0 for every n (any claimed rate C*n^-alpha holds),')
print('     yet held-out relative error is ~1.0: no operator was learned.')

print()
print('PART B: finite exact checks cannot certify an asymptotic rate')
# a_n = 1/n (rate n^-1); b_n = max(1/n, 1/1000) (error floor, no convergence)
N = 1000
a = lambda n: Fraction(1, n)
b = lambda n: max(Fraction(1, n), Fraction(1, 1000))
identical = all(a(n) == b(n) for n in range(1, N + 1))
print(f'  sequences exactly equal for all n in [1, {N}]: {identical}')
assert identical
n_big = 10 ** 6
slope_a = (math.log(float(a(n_big))) - math.log(float(a(N)))) / (math.log(n_big) - math.log(N))
slope_b = (math.log(float(b(n_big))) - math.log(float(b(N)))) / (math.log(n_big) - math.log(N))
print(f'  log-log slope on [1000, 1e6]: a = {slope_a:.3f}, b = {slope_b:.3f}')
assert abs(slope_a + 1) < 1e-9 and abs(slope_b) < 1e-9
print('  => an exact verifier on any finite grid accepts both; only one converges.')

print()
print('RESULT: exact_numeric_verifier + tier1_formal cannot distinguish memorization')
print('from learning, nor certify a convergence rate or statistical lower bound.')
