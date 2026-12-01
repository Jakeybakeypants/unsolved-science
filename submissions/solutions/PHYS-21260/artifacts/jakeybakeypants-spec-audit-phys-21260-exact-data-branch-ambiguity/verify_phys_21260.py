from fractions import Fraction as F
from math import prod

nodes = (F(0), F(1, 2), F(1))
epsilon = F(1, 100)


def p(t):
    return prod(t - s for s in nodes)


def r(t):
    return 1 + epsilon * p(t)**3


def observables(h, dh, ddh):
    return (1 / h, -dh / h, h * ddh / dh**2 - 2)


# On [0, 1], each factor of p has magnitude at most one.
# Thus |p| <= 1 and |p'| <= 3. Integrating 1/x from 1 gives
# log(r) >= -1/99, and |r'/r| <= 1/11.
h_lower = F(1, 2) - F(1, 99)
dh_upper = -F(1, 4) + F(1, 11)
assert h_lower > 0 and dh_upper < 0
print('Both histories have positive expansion: h >=', h_lower, 'and h prime <=', dh_upper)

# h0 = 1/(1+t); h1 = h0 + log(r); a = 1/h.
# At each node p has a simple zero. The first nonzero Taylor term
# of log(r) is epsilon times p prime cubed times (t - node) cubed.
third_differences = []
for t in nodes:
    assert r(t) == 1
    v = 1 + t
    base = (1 / v, -1 / v**2, 2 / v**3, -6 / v**4)
    p_prime = prod(t - s for s in nodes if s != t)
    log_derivatives = (F(0), F(0), F(0), 6 * epsilon * p_prime**3)
    branched = tuple(x + y for x, y in zip(base, log_derivatives))
    left = observables(*base[:3])
    right = observables(*branched[:3])
    assert left == right == (v, 1 / v, F(0))
    print('t =', t, '| identical exact (a, H, q) =', ', '.join(map(str, left)))
    third_differences.append(branched[3] - base[3])
assert third_differences[0] == F(3, 400)
print('Difference in third derivative of 1/a at t = 0:', third_differences[0])

# For t < 0, p is negative and p prime is positive by the product rule.
# Thus r prime is positive there. A sign-changing bracket certifies
# one simple zero, so a small positive loop has log monodromy 2*pi*i.
lo, hi = F(-2), F(-1)
assert r(lo) < 0 < r(hi)
print('Simple-zero bracket for r:', lo, hi, '| exact endpoint values:', r(lo), r(hi))
for _ in range(30):
    mid = (lo + hi) / 2
    value = r(mid)
    assert value != 0
    if value < 0:
        lo = mid
    else:
        hi = mid
assert -2 < lo < hi < -1 and r(lo) < 0 < r(hi)
print('Certified root bracket width:', hi - lo)
print('Change in 1/a after a loop around this root, in units of 2*pi*i: baseline = 0; branched = 1')
