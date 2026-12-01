from math import isqrt


def primes_through(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = flags[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            for m in range(p * p, limit + 1, p):
                flags[m] = 0
    return [n for n, flag in enumerate(flags) if flag]


def exact_rows(primes, bound, cap=None):
    return [
        (p, q, r)
        for p, q, r in zip(primes, primes[1:], primes[2:])
        if r <= bound and (cap is None or r <= cap)
    ]


def main():
    cutoff, extension = 100_000, 110_000
    primes = primes_through(extension)
    prefix = exact_rows(primes, cutoff)
    capped_prefix = exact_rows(primes, cutoff, cap=cutoff)
    assert prefix == capped_prefix and len(prefix) == 9_590
    uncapped = exact_rows(primes, extension)
    capped = exact_rows(primes, extension, cap=cutoff)
    assert capped == prefix and len(uncapped) > len(capped)
    print(f'Exact exhaustive check through {cutoff}: {len(prefix)} identical accepted triples; zero disagreements.')
    print(f'Exact check through {extension}: uncapped={len(uncapped)}, capped={len(capped)}.')
    print(f'First separating triple: {uncapped[len(capped)]}.')
    print(f'Global cardinalities: capped={len(capped)}; uncapped=infinite by Euclid, since each prime starts a consecutive triple.')
    print('Consecutive primes are a reference example, not the source paper relation or a test of the pending adapter.')


if __name__ == '__main__':
    main()
