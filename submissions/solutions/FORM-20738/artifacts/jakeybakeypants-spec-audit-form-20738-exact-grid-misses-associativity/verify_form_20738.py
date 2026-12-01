from fractions import Fraction as Q
from itertools import product


def main():
    n = 32
    width = Q(1, n)
    grid = tuple(Q(i, n) for i in range(n + 1))

    def tent(x):
        return max(Q(0), min(x, width - x))

    def candidate(x, y):
        return x * y + tent(x) * tent(y)

    def negation(x):
        return 1 - x

    pair_count = 0
    for x, y in product(grid, repeat=2):
        assert candidate(x, y) == x * y
        assert negation(negation(x)) == x
        pair_count += 1

    triple_count = 0
    for x, y, z in product(grid, repeat=3):
        expected = x * y * z
        assert candidate(candidate(x, y), z) == expected
        assert candidate(x, candidate(y, z)) == expected
        triple_count += 1

    b, c = Q(3, 4 * n), Q(1, 2)
    left = candidate(candidate(b, b), c)
    right = candidate(b, candidate(b, c))
    gap = right - left
    assert gap == Q(1, 16 * n * n)
    print(f'Exact agreement with the product t-norm on {pair_count} grid pairs and both bracketings of {triple_count} grid triples.')
    print(f'At ({b}, {b}, {c}), the bracketings give {left} and {right}.')
    print(f'Exact associativity violation: {gap}')


if __name__ == '__main__':
    main()
