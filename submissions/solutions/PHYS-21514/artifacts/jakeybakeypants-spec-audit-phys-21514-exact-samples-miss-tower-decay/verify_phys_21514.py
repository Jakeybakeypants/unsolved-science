from fractions import Fraction
from math import isqrt, prod

# Cubic large-complex-structure model: K = -log(C*y^3).
# In the convention ds^2 = 2*g*dt*dbar(t), radial distance
# from y=1 is sqrt(3/2)*log(y). A constant central-charge
# period gives the reference squared gap, up to normalization.
NODES = tuple(map(Fraction, (2, 4, 8, 16, 32, 64)))
ZERO_ORDER = 6


def reference_gap2(y):
    return Fraction(1) / y**3


def spoof_gap2(y):
    h = prod((y - a)**ZERO_ORDER for a in NODES)
    return (reference_gap2(y) + h) / (1 + h)


def tower_count(gap2):
    # Count positive integers n with n^2*gap2 <= (1/2)^2.
    limit = Fraction(1, 4) / gap2
    return isqrt(limit.numerator // limit.denominator)


for y in NODES:
    a, b = reference_gap2(y), spoof_gap2(y)
    assert a == b
    assert tower_count(a) == tower_count(b)
    print(f'y={y}: exact squared gap={a}; both counts={tower_count(a)}')

# The difference is h*(1-y^-3)/(1+h). At every node, the
# denominator is nonzero and h has a zero of order six.
print('The squared-gap values and derivatives through order 5 agree at every node.')

y = Fraction(2**20)
a, b = reference_gap2(y), spoof_gap2(y)
assert b >= Fraction(1, 2)
assert tower_count(a) == 2**29 and tower_count(b) == 0
print(f'y={y}: reference squared gap={a}; spoof squared gap >= 1/2')
print(f'Tower levels at or below mass 1/2: reference={tower_count(a)}, spoof={tower_count(b)}')
print('Beyond the last node plus 1, h >= 1 forever and grows without bound.')
print('At infinite radial distance the reference gap tends to 0; the spoof gap tends to 1.')
