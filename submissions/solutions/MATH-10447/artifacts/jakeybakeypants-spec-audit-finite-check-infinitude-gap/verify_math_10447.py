from math import isqrt


def prime_flags(n):
    flags = bytearray([1]) * (n + 1)
    flags[0] = flags[1] = 0
    for p in range(2, isqrt(n) + 1):
        if flags[p]:
            start = p * p
            flags[start:n + 1:p] = bytes((n - start) // p + 1)
    return flags


def prime_by_trial_division(n):
    return n >= 2 and all(n % d != 0 for d in range(2, isqrt(n) + 1))


def main():
    cutoff = 1_000_000
    flags = prime_flags(cutoff + 6)
    pairs = [p for p in range(2, cutoff + 1) if flags[p] and flags[p + 6]]
    assert pairs
    assert all(prime_by_trial_division(p) and prime_by_trial_division(p + 6) for p in pairs)
    largest = pairs[-1]
    print(f'Exact sweep: {len(pairs):,} pairs with lower endpoint p <= {cutoff:,}.')
    print(f'Largest certified pair: ({largest:,}, {largest + 6:,}).')
    print(f'This pair witnesses exists p > B for each of the {largest:,} nonnegative integer bounds B < {largest:,}.')

    # This finite relation models the evidence, not primality outside the sweep.
    finite_relation = frozenset(pairs)
    matching = sum((p in finite_relation) == bool(flags[p] and flags[p + 6]) for p in range(cutoff + 1))
    assert matching == cutoff + 1
    assert max(finite_relation) == largest
    assert not any(p > largest for p in finite_relation)
    print(f'A finite relation agrees with all {matching:,} scanned endpoint decisions, yet fails the universal bound test at B = {largest:,}.')
    print('The sweep certifies a finite lower bound on the pair count, not infinitude. No live verifier is invoked.')


if __name__ == '__main__':
    main()
