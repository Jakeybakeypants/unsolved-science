from collections import Counter
from itertools import product

INDICES = range(2)


def entry(include_mixed, first, second, third):
    return int(include_mixed or second == third)


def majorization(include_mixed):
    return tuple(tuple(entry(include_mixed, i, j, j) for j in INDICES) for i in INDICES)


def power_profiles(include_mixed, max_power):
    # The support of each column records which first indices have positive entries.
    columns = Counter(frozenset((j,)) for j in INDICES)
    profiles = []
    for power in range(1, max_power + 1):
        updated = Counter()
        # Each column of the next power is an ordered pair of prior columns.
        for (left, left_count), (right, right_count) in product(columns.items(), repeat=2):
            support = frozenset(
                i for i in INDICES
                if any(entry(include_mixed, i, j, k) for j in left for k in right)
            )
            updated[support] += left_count * right_count
        columns = updated
        profiles.append((power, columns[frozenset(INDICES)], sum(columns.values())))
    return profiles


def main():
    ordinary_only = majorization(False)
    strongly_primitive = majorization(True)
    assert ordinary_only == strongly_primitive == ((1, 1), (1, 1))
    print('Identical majorization matrices:', ordinary_only)
    print('Ordinary primitive degree for both tensors: 1')
    sparse = power_profiles(False, 5)
    dense = power_profiles(True, 5)
    for (power, sparse_positive, total), (_, dense_positive, dense_total) in zip(sparse, dense):
        assert dense_total == total == 2 ** (2 ** power)
        assert dense_positive == total
        assert sparse_positive == 2 ** (2 ** (power - 1)) < total
        print(f'Power {power}: all-positive columns, sparse {sparse_positive}/{total}, dense {dense_positive}/{total}')
    # An empty column paired with any column produces an empty column, since
    # every summand in the tensor product contains a zero from the empty factor.
    print('Sparse strong primitive degree: undefined. Empty columns persist at every power.')
    print('Dense strong primitive degree: 1.')


if __name__ == '__main__':
    main()
