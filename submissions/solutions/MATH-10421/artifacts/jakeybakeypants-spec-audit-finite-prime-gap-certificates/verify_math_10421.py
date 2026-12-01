from math import isqrt

LIMIT = 1_000_000
LOWER_BOUND = 100_000
MIN_COUNT = 100
GAPS = range(2, 41, 2)


def primes_through(limit):
    flags = bytearray(b'\x01') * (limit + 1)
    flags[:2] = b'\x00\x00'
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            start = p * p
            flags[start:limit + 1:p] = b'\x00' * ((limit - start) // p + 1)
    return [p for p, flag in enumerate(flags) if flag]


def main():
    primes = primes_through(LIMIT)
    witnesses = {gap: set() for gap in GAPS}
    for p, q in zip(primes, primes[1:]):
        gap = q - p
        if gap in witnesses and p > LOWER_BOUND:
            witnesses[gap].add(p)
    counts = {gap: len(starts) for gap, starts in witnesses.items()}
    assert min(counts.values()) >= MIN_COUNT
    print(f'Exact bound: both prime endpoints <= {LIMIT:,}; lower endpoint > {LOWER_BOUND:,}')
    print(f'Bounded check PASSES for all {len(counts)} tested gap sizes with quota {MIN_COUNT}.')
    print('Exact witness counts by gap:', counts)

    # Interpret the certificate itself as a finite relation, not as a model
    # of primality. It passes the bounded check but fails unboundedness.
    threshold = max(witnesses[2])
    beyond = sum(p > threshold for p in witnesses[2])
    assert beyond == 0
    print(f'In the finite certificate relation, gap 2 has {beyond} witnesses above B={threshold:,}.')
    print('The exact bounded check does not entail the unbounded witness condition.')


if __name__ == '__main__':
    main()
