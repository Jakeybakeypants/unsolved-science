from fractions import Fraction as Q
from itertools import product
from math import prod


def patch(t):
    if abs(t) >= 1:
        return Q(0), Q(0), Q(0)
    s = 1 - t * t
    return s**3, -6 * t * s**2, -6 * s**2 + 24 * t * t * s


def profile(x, center):
    factors = [patch(t - a) for t, a in zip(x, center)]
    u = 1 + prod(p[0] for p in factors)
    dx = factors[0][1] * factors[1][0] * factors[2][0]
    lap = sum(factors[i][2] * prod(factors[j][0] for j in range(3) if j != i) for i in range(3))
    return u, dx, lap


def residual(x, center):
    u, dx, lap = profile(x, center)
    return lap + (1 - u * u) * u, -dx


# Illustrative exact pointwise check, not an implementation of the pending adapter.
axis = [Q(i, 2) for i in range(-4, 5)]
samples = list(product(axis, repeat=3))
center = (max(x[0] for x in samples) + 2, Q(0), Q(0))
assert all(profile(x, center) == (1, 0, 0) for x in samples)
checked = [residual(x, center) for x in samples]
max_component = max(abs(v) for pair in checked for v in pair)
assert max_component == 0
assert profile(center, center) == (2, 0, -18)
assert residual(center, center) == (-24, 0)
# The central cube of side one has u >= 1 + (3/4)^9.
b = Q(3, 4)**9
energy_lower_bound = ((1 + b)**2 - 1)**2 / 4
assert energy_lower_bound > 0
print(f'Exact samples checked: {len(samples)}; maximum residual component: {max_component}')
print(f'Untested center: {tuple(str(t) for t in center)}; exact residual: (-24, 0)')
print(f'Exact positive energy lower bound: {energy_lower_bound}')
print('The profile is nonconstant and equals 1 outside a compact cube, but it is not a traveling wave.')
