from fractions import Fraction
from math import comb


def count_law(n, p):
    return tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))


def total_variation(left, right):
    return sum(abs(a - b) for a, b in zip(left, right)) / 2


def main():
    n = 100
    within = Fraction(4, 5)
    compatible = {(a, b): within for a in ('A', 'B') for b in ('A', 'B')}
    isolated = {(a, b): within if a == b else Fraction(1, 20) for a, b in compatible}
    observed = (('A', 'A'), ('B', 'B'))
    for label, pairs in (('Independent analytical holdout', observed), ('Independent lab confirmation of the same endpoint', observed)):
        left = tuple(count_law(n, compatible[pair]) for pair in pairs)
        right = tuple(count_law(n, isolated[pair]) for pair in pairs)
        for a, b in zip(left, right):
            assert sum(a) == sum(b) == 1
        assert left == right
        print(f'{label}: exact joint total variation = 0 under independent trials')
    print('Best possible classification accuracy from both stages with equal priors: 50%')
    cross = ('A', 'B')
    tv = total_variation(count_law(1, compatible[cross]), count_law(1, isolated[cross]))
    assert tv == Fraction(3, 4)
    print(f'Omitted between-lineage cross: one-trial total variation = {tv}')
    print(f'Expected successes in {n} between-lineage trials: {n * compatible[cross]} versus {n * isolated[cross]}')


if __name__ == '__main__':
    main()
