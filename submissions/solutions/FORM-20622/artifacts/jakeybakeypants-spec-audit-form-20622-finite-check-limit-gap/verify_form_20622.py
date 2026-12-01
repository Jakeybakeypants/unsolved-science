from fractions import Fraction
from itertools import product

P = None
Q = Fraction(1, 2)


def scale(i):
    return Fraction(1, 1 << i)


def distance(x, y):
    if x == y:
        return Fraction(0)
    if x is P:
        return 2 * scale(y)
    if y is P:
        return 2 * scale(x)
    return scale(min(x, y))


def shift(x):
    return 0 if x is P else x + 1


def ratio(x, y, transform):
    tx, ty = transform(x), transform(y)
    rhs = max(distance(x, y), distance(x, tx), distance(y, ty),
              distance(x, ty), distance(y, tx))
    return distance(tx, ty) / rhs if rhs else Fraction(0)


for n in (4, 16, 64):
    def capped(x):
        return n if x == n else shift(x)

    points = [P] + list(range(n + 1))
    finite_max = max(ratio(x, y, capped) for x, y in product(points, repeat=2))
    infinite_window_max = max(ratio(x, y, shift) for x, y in product(points, repeat=2))
    assert finite_max == infinite_window_max == Q
    assert all(capped(x) == shift(x) for x in points if x != n)
    assert [x for x in points if capped(x) == x] == [n]
    assert distance(n, shift(n)) == scale(n)
    assert distance(n, P) == 2 * scale(n)
    print(f'cap={n}: {len(points)**2} exact pair checks; max ratio={finite_max}; '
          f'finite fixed point=x_{n}; its residual in the infinite map={scale(n)}')

# Universal calculation: for indices i < j the shifted distance is
# exactly half the original. For a pair P and i the shifted distance
# is 1 and the maximum includes distance(P, shift(P)) = 2.
# Every index advances, and P maps to index 0, so nothing is fixed.
# At P, every convergent sequence eventually avoids each finite set
# of indices. Against a fixed index j its limsup distance is at least
# scale(j), and the sequence of increasing indices attains that bound.
# At any index, convergence forces eventual equality. Thus C = 2 is
# the least JS constant. A Cauchy sequence either is eventually equal
# to an index or eventually avoids every finite set of indices and
# converges to P. This proves completeness without a finite cutoff.
assert distance(P, shift(P)) == 2
assert distance(shift(P), shift(0)) == 1
assert all(distance(i, 0) == 1 for i in range(1, 65))
print(f'Infinite model: exact global max ratio={Q}, least JS constant=2, Cq={2 * Q}')
print('The orbit converges to P, but D(P,T(P))=2 and the infinite map has no fixed point.')
