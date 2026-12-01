from fractions import Fraction

N = 100


def marginal_rates(cells):
    a, b, c, d = cells
    return (
        Fraction(a + b + c + d, 4 * N),
        Fraction(a + b, 2 * N),
        Fraction(c + d, 2 * N),
        Fraction(a + c, 2 * N),
        Fraction(b + d, 2 * N),
    )


def joint_gap(cells):
    return Fraction(max(cells) - min(cells), N)


target = (Fraction(1, 2),) * 5
# Each joint group has N members. Each row and column has N successes.
# Once the first cell is set, those four sum constraints fix the other cells.
compatible = [(x, N - x, N - x, x) for x in range(N + 1)]
balanced = (50, 50, 50, 50)
excluded = (100, 0, 0, 100)
assert all(marginal_rates(cells) == target for cells in compatible)
assert joint_gap(balanced) == 0
assert joint_gap(excluded) == 1
assert excluded.count(0) * N == 200
gaps = [joint_gap(cells) for cells in compatible]
print('Identical exact overall and four single-attribute access rates:', ', '.join(map(str, target)))
print('Balanced joint-group success counts:', balanced, 'joint gap:', joint_gap(balanced))
print('Exclusion joint-group success counts:', excluded, 'joint gap:', joint_gap(excluded))
print('In the exclusion table, 200 residents belong to groups with zero access.')
print(f'Across {len(compatible)} compatible tables, the sharp joint-gap bounds are {min(gaps)} and {max(gaps)}.')
