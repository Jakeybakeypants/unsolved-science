from fractions import Fraction as Q
from itertools import combinations

STEP = Q(3, 4)
HEIGHT = Q(1, 3)
ORIGIN = (Q(0), Q(0))


def phi(x):
    return (x + STEP) / (1 + STEP * x)


def rho(x, y):
    return abs((x - y) / (1 - x * y))


def metric_key(p, q):
    # On these real bidisk points this is tanh of the Kobayashi distance.
    return max(rho(p[0], q[0]), rho(p[1], q[1]))


steady = [(Q(0), HEIGHT)]
flipping = steady.copy()
for n in range(1, 33):
    x, y = steady[-1]
    steady.append((phi(x), y))
    x, y = flipping[-1]
    flipping.append((phi(x), -y))

assert rho(HEIGHT, -HEIGHT) == Q(3, 5) < STEP
for n, (p, q) in enumerate(zip(steady, flipping)):
    power = 7 ** n
    assert p == (Q(power - 1, power + 1), HEIGHT)
    assert q == (p[0], (-1) ** n * HEIGHT)
    assert metric_key(ORIGIN, p) == metric_key(ORIGIN, q)

count = 0
for i, j in combinations(range(len(steady)), 2):
    power = 7 ** (j - i)
    expected = Q(power - 1, power + 1)
    assert expected >= STEP
    assert metric_key(steady[i], steady[j]) == metric_key(flipping[i], flipping[j]) == expected
    count += 1

assert all(abs(p[1] - q[1]) == Q(2, 3) for p, q in zip(flipping, flipping[1:]))
print(f'{count} exact pairwise distance keys and {len(steady)} exact origin distance keys agree.')
print('All-index certificate: x_n = (7^n - 1)/(7^n + 1); for i < j the horizontal key is x_(j-i) >= 3/4, while the vertical key is at most 3/5.')
print('One orbit converges to (1, 1/3); the other has subsequential limits (1, 1/3) and (1, -1/3), separated by 2/3.')
