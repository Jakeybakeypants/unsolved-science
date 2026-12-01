from fractions import Fraction as Q
from itertools import zip_longest


def add(a, b):
    return [x + y for x, y in zip_longest(a, b, fillvalue=0)]


def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def term(rate):
    return [rate], [rate, Q(1)]


def serial(a, b):
    n, d = term(a)
    m, e = term(b)
    return mul(n, m), mul(d, e)


def parallel(a, b):
    # Both tasks must finish. The completion CDF is the product of their CDFs.
    n, d = term(a)
    m, e = term(b)
    k, f = term(a + b)
    numer = add(mul(mul(n, e), f), mul(mul(m, d), f))
    numer = add(numer, [-x for x in mul(mul(k, d), e)])
    return numer, mul(mul(d, e), f)


def residual(left, right):
    n, d = left
    m, e = right
    return add(mul(n, e), [-x for x in mul(m, d)])


def mean(transform):
    # Negative derivative of the Laplace transform at zero.
    n, d = transform
    n1 = n[1] if len(n) > 1 else Q(0)
    assert n[0] == d[0]
    return (n[0] * d[1] - n1 * d[0]) / d[0] ** 2


baseline_s = serial(Q(2), Q(1))
baseline_p = parallel(Q(1), Q(1))
r = residual(baseline_s, baseline_p)
assert not any(r)
assert mean(baseline_s) == mean(baseline_p) == Q(3, 2)
print('Baseline Laplace-transform residual coefficients:', [str(x) for x in r])
print('Identical full baseline completion-time laws; common mean:', mean(baseline_s))

# Double the duration of component one in each model by halving its rate.
slowed_s = serial(Q(1), Q(1))
slowed_p = parallel(Q(1, 2), Q(1))
assert any(residual(slowed_s, slowed_p))
ms, mp = mean(slowed_s), mean(slowed_p)
assert (ms, mp, mp - ms) == (Q(2), Q(7, 3), Q(1, 3))
print('After selective slowing: serial mean =', ms, '; parallel mean =', mp)
print('Exact gap between predictions:', mp - ms)
