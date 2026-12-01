from math import isqrt


def main():
    limit = 1_000_000
    prime = bytearray([1]) * (limit + 1)
    prime[0] = prime[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if prime[p]:
            start = p * p
            prime[start:limit + 1:p] = bytes((limit - start) // p + 1)

    cutoff = limit - 2
    starts = frozenset(n for n in range(2, cutoff + 1) if prime[n] and prime[n + 2])
    tail_start = cutoff + 1 + (5 - (cutoff + 1)) % 6

    def finite_completion(n):
        return n in starts

    def infinite_completion(n):
        return n in starts or (n >= tail_start and (n - tail_start) % 6 == 0)

    disagreements = sum(
        finite_completion(n) != infinite_completion(n)
        for n in range(cutoff + 1)
    )
    assert len(starts) == 8169
    assert disagreements == 0
    assert not finite_completion(tail_start) and infinite_completion(tail_start)
    print(f'Exact twin-prime pairs with both entries <= {limit:,}: {len(starts):,}')
    print(f'Synthetic completions disagree on {disagreements:,} of {cutoff + 1:,} checked start indices.')
    print(f'Finite completion: exactly {len(starts):,} hits; last hit at {max(starts):,}.')
    print(f'Infinite completion: also hits at {tail_start:,} + 6*k for every integer k >= 0.')
    print('These are completions of the finite transcript, not alternative definitions of primality.')
    print('Exactness certifies the checked prefix; it does not certify the unbounded quantifier.')


if __name__ == '__main__':
    main()
