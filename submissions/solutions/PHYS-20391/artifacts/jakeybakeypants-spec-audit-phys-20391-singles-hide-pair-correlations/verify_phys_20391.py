from fractions import Fraction


def project(yields):
    assert all(value > 0 for row in yields for value in row)
    proton = tuple(sum(row) for row in yields)
    neutron = tuple(sum(column) for column in zip(*yields, strict=True))
    return proton, neutron, sum(proton)


def same_bin_fraction(yields, total):
    return Fraction(yields[0][0] + yields[1][1], total)


def main():
    # Rows are proton angular bins and columns are neutron angular bins.
    # Entries are synthetic bin-integrated coincidence yields in common units.
    low = ((1, 9), (9, 1))
    high = ((9, 1), (1, 9))
    observed = project(low)
    assert observed == project(high) == ((10, 10), (10, 10), 20)
    proton, neutron, total = observed
    low_fraction = same_bin_fraction(low, total)
    high_fraction = same_bin_fraction(high, total)
    gap = high_fraction - low_fraction
    # Any estimator of the shared inputs gives the same value for both tables.
    # The triangle inequality bounds its larger error by at least half the gap.
    error_floor = gap / 2
    midpoint = (low_fraction + high_fraction) / 2
    assert (low_fraction, high_fraction, gap) == (Fraction(1, 10), Fraction(9, 10), Fraction(4, 5))
    assert abs(midpoint - low_fraction) == abs(midpoint - high_fraction) == error_floor
    print(f'Identical proton projections: {proton}')
    print(f'Identical neutron projections: {neutron}')
    print(f'Identical total coincidence yield: {total}')
    print(f'Same-bin coincidence fractions: {low_fraction} versus {high_fraction}')
    print(f'Exact difference: {gap}')
    print(f'Minimum worst-case absolute error for these two tables: {error_floor}')


if __name__ == '__main__':
    main()
