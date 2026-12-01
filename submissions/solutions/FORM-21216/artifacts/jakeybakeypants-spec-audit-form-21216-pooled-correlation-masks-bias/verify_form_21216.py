from fractions import Fraction


def pooled(tables):
    return tuple(sum(cells) for cells in zip(*tables))


def correlation(table):
    n00, n01, n10, n11 = table
    return Fraction(n00 + n11 - n01 - n10, sum(table))


def report(name, tables, bound):
    marginal = pooled(tables)
    by_stratum = tuple(map(correlation, tables))
    average = correlation(marginal)
    worst = max(map(abs, by_stratum))
    print(f'{name}: pooled table={marginal}, pooled correlation={average}')
    print(f'  stratum correlations={tuple(map(str, by_stratum))}, max absolute={worst}')
    print(f'  bound {bound}: pooled pass={abs(average) <= bound}, all strata pass={worst <= bound}')
    return marginal, average, worst


if __name__ == '__main__':
    # Each row is a stratum with 16 equally weighted outcomes.
    # Cell order: 00, 01, 10, 11 for two abstract binary observables.
    bound = Fraction(1, 4)
    balanced = report('Balanced', ((4, 4, 4, 4), (4, 4, 4, 4)), bound)
    cancellation = report('Cancellation', ((6, 2, 2, 6), (2, 6, 6, 2)), bound)
    assert balanced[:2] == cancellation[:2] == ((8, 8, 8, 8), Fraction(0))
    assert balanced[2] == 0 <= bound < cancellation[2] == Fraction(1, 2)
    print('PROVED: even the complete pooled table cannot certify the per-stratum bound.')
