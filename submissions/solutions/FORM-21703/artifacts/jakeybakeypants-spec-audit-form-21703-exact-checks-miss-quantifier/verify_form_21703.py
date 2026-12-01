from math import isqrt


def primes_through(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = flags[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            start = p * p
            count = (limit - start) // p + 1
            flags[start:limit + 1:p] = bytes(count)
    return [n for n, flag in enumerate(flags) if flag]


def main():
    cutoff = 1_000_000
    claimed_bound = 114
    primes = primes_through(1_400_000)
    assert primes[-1] > cutoff
    checked = 0
    max_gap = 0
    counterexample = None
    for p, q in zip(primes, primes[1:]):
        gap = q - p
        if p <= cutoff:
            checked += 1
            max_gap = max(max_gap, gap)
        elif gap > claimed_bound and counterexample is None:
            counterexample = (p, q, gap)
    assert checked == 78_498
    assert max_gap == claimed_bound
    assert counterexample == (1_349_533, 1_349_651, 118)
    p, q, gap = counterexample
    print(f'Bounded claim passes: all {checked:,} consecutive prime pairs with smaller prime <= {cutoff:,} have gap <= {claimed_bound}. Exact maximum: {max_gap}.')
    print(f'Unbounded claim fails: consecutive primes {p:,} and {q:,} have gap {gap} > {claimed_bound}.')
    print('The check uses only integer arithmetic. Exactness does not establish the missing universal quantifier.')


if __name__ == '__main__':
    main()
