from fractions import Fraction as Q
from math import prod

NODES = tuple(Q(i, 4) for i in range(4))
HOLDOUT = Q(7, 8)
ROOTS = NODES + NODES
SCALE = prod(HOLDOUT - r for r in ROOTS)


def temporal(t):
    factors = [t - r for r in ROOTS]
    value = prod(factors) / SCALE
    derivative = sum(prod(factors[:i] + factors[i + 1:])
                     for i in range(len(factors))) / SCALE
    return value, derivative


def mul(a, b):
    return [sum(a[j] * b[k - j] for j in range(k + 1)) for k in range(4)]


def power(a, n):
    out = [Q(1), Q(0), Q(0), Q(0)]
    for _ in range(n):
        out = mul(out, a)
    return out


def spatial(x):
    # Taylor coefficients in the spatial increment through degree three.
    z = x - 1
    num = [1 - z*z, -2*z, Q(-1), Q(0)]
    den = [1 + z*z, 2*z, Q(1), Q(0)]
    inv = [1 / den[0]]
    for k in range(1, 4):
        inv.append(-sum(den[j] * inv[k - j] for j in range(1, k + 1)) / den[0])
    return mul(power(num, 4), power(inv, 8))


def residual(t, x):
    a, at = temporal(t)
    f, fx, _, fxxx_over_six = spatial(x)
    return at*f + 6*a*a*f*fx + 6*a*fxxx_over_six


def main():
    points = [Q(i, 4) for i in range(1, 17)]
    sampled = [residual(t, x) for t in NODES for x in points]
    # A and A' both vanish on each sampled time slice, for every x.
    assert all(temporal(t) == (0, 0) for t in NODES)
    assert temporal(Q(0))[0] == 0
    assert spatial(Q(0)) == [0, 0, 0, 0]
    assert all(r == 0 for r in sampled)
    witness = residual(HOLDOUT, Q(1))
    assert temporal(HOLDOUT)[0] * spatial(Q(1))[0] == 1
    assert witness == Q(2816, 105)
    print(f'{len(sampled)} exact PDE checks: max absolute residual = {max(map(abs, sampled))}')
    print('Initial trace and boundary spatial traces through order three: identically zero')
    print(f'Interior witness (t, x) = ({HOLDOUT}, 1): exact residual = {witness}')


if __name__ == '__main__':
    main()
