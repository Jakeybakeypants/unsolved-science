from functools import cache


@cache
def count_partitions(remaining, part, used_multiplicities):
    if remaining == 0:
        return 1
    if part > remaining:
        return 0
    total = count_partitions(remaining, part + 1, used_multiplicities)
    for multiplicity in range(1, remaining // part + 1):
        bit = 1 << multiplicity
        if used_multiplicities & bit == 0:
            total += count_partitions(
                remaining - part * multiplicity, part + 1,
                used_multiplicities | bit,
            )
    return total


def main():
    cutoff = 40
    exact_prefix = tuple(count_partitions(n, 1, 0) for n in range(cutoff + 1))
    assert exact_prefix[:5] == (1, 1, 2, 2, 4)

    def candidate(n):
        return exact_prefix[n] if n <= cutoff else 1

    exact_errors = sum(
        candidate(n) != count_partitions(n, 1, 0) for n in range(cutoff + 1)
    )
    assert exact_errors == 0
    first_unchecked = cutoff + 1
    exact_next = count_partitions(first_unchecked, 1, 0)
    assert exact_next > candidate(first_unchecked)

    n = 1001
    two_size_witnesses = sum(
        n - 2 * twos != twos for twos in range(1, (n - 1) // 2 + 1)
    )
    lower_bound = 1 + two_size_witnesses
    assert lower_bound == 501
    print(f'Exact integer comparisons: {cutoff + 1}, mismatches: {exact_errors}')
    print(f'n={first_unchecked}: candidate={candidate(first_unchecked)}, exact={exact_next}')
    print(f'n={n}: candidate={candidate(n)}, true count at least {lower_bound}')
    print('For every positive n, the true count is at least (n - 1) // 2.')
    print('The candidate is eventually constant and the true sequence diverges.')


if __name__ == '__main__':
    main()
