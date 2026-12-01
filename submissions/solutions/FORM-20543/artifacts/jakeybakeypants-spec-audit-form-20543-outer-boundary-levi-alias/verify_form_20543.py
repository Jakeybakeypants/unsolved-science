from fractions import Fraction as Q
from itertools import product


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def radial_jet(s, shell):
    t = s - 1
    if shell:
        return t + 8 * t**4, 1 + 32 * t**3, 96 * t**2
    return t, Q(1), Q(0)


def boundary_test(z, v, shell):
    s = dot(z, z)
    value, first, second = radial_jet(s, shell)
    assert value == 0 and first != 0 and s > 0
    a, b, c, d = z
    jz = (-b, a, -d, c)
    real_part = dot(z, v)
    imag_part = dot(jz, v)
    assert real_part == 0 and imag_part == 0
    assert dot(v, v) == 1
    return first * dot(v, v) + second * (real_part**2 + imag_part**2)


assert radial_jet(Q(1), False) == radial_jet(Q(1), True) == (0, 1, 0)
count = 0
for u in product(range(-4, 5), repeat=3):
    r = dot(u, u)
    a, b, c = (Q(2 * x, 1 + r) for x in u)
    d = Q(1 - r, 1 + r)
    z = (a, b, c, d)
    v = (-c, d, a, -b)
    assert dot(z, z) == 1
    assert boundary_test(z, v, False) == boundary_test(z, v, True) == 1
    count += 1

# For s >= 0, the shell polynomial factors as t times (1 + (2*t)**3).
# The second factor changes sign only at t = -1/2, so the negative
# set is exactly 1/2 < s < 1. Both boundary components are regular.
inner = (Q(1, 2), Q(1, 2), Q(0), Q(0))
levi = boundary_test(inner, (0, 0, 1, 0), True)
assert levi == -3
removed_fraction = Q(1, 2)**2
print(f'Exact outer tests: {count}; both domains give unit-tangent Levi value +1 at every test')
print('Whole outer sphere: defining functions differ by 8*(s-1)^4, so all jets through order 3 agree there')
print(f'Exact omitted inner-boundary test: unit-tangent Levi value {levi}')
print(f'Fraction of ball volume removed: {removed_fraction}')
