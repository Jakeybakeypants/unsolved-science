from fractions import Fraction
from random import Random


def make_graph(m, cross_degree, rng):
    within_degree = m - cross_degree
    assert within_degree % 2 == 0 and within_degree < m
    adj = [set() for _ in range(2 * m)]
    left = list(range(m))
    right = list(range(m, 2 * m))

    def add(u, v):
        assert u != v
        adj[u].add(v)
        adj[v].add(u)

    for block in (left, right):
        rng.shuffle(block)
        for i, u in enumerate(block):
            for offset in range(1, within_degree // 2 + 1):
                add(u, block[(i + offset) % m])
    rng.shuffle(left)
    rng.shuffle(right)
    for i, u in enumerate(left):
        for offset in range(cross_degree):
            add(u, right[(i + offset) % m])
    return adj


def certify(m, cross_degree, seed):
    n = 2 * m
    adj = make_graph(m, cross_degree, Random(seed))
    x0 = [1] * m + [-1] * m
    assert all(len(row) == m for row in adj)
    assert all(sum(x0[v] != x0[u] for v in row) == cross_degree
               for u, row in enumerate(adj))
    # For x' = (A - D)x/n, certify the initial vector is an eigenvector.
    rate = Fraction(2 * cross_degree, n)
    for u, row in enumerate(adj):
        derivative = Fraction(sum(x0[v] - x0[u] for v in row), n)
        assert derivative == -rate * x0[u]
    # At t = 4 log(2), the eigenmode amplitude exp(-rate*t) is rational.
    power = 4 * rate
    assert power.denominator == 1
    amplitude = Fraction(1, 2 ** power.numerator)
    second_moment = sum((amplitude * x) ** 2 for x in x0) / n
    return Fraction(sum(map(len, adj)), n * (n - 1)), rate, second_moment


print('Exact certificate for x_prime = (A - D)x/n at t = 4 log(2)')
for m in (8, 32, 128):
    density_a, rate_a, moment_a = certify(m, m // 4, 2 * m)
    density_b, rate_b, moment_b = certify(m, 3 * m // 4, 2 * m + 1)
    assert density_a == density_b == Fraction(m, 2 * m - 1)
    assert (rate_a, rate_b) == (Fraction(1, 4), Fraction(3, 4))
    assert (moment_a, moment_b) == (Fraction(1, 4), Fraction(1, 64))
    print(f'n={2*m}, degree={m}, common density={density_a}, '
          f'decay rates={rate_a} and {rate_b}, '
          f'second moments={moment_a} and {moment_b}, gap={moment_a - moment_b}')
print('For every m divisible by 8, the circulant construction gives exactly the same block degrees as above.')
print('Relabeling within blocks preserves the eigenmode for every realization.')
print('Thus both densities tend to 1/2 while the exact second-moment gap stays at 15/64.')
