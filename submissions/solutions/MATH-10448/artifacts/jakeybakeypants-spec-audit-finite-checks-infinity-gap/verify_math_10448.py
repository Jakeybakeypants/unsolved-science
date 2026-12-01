from math import isqrt


def prime_table(limit):
    prime = bytearray([1]) * (limit + 1)
    prime[0] = prime[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if prime[p]:
            start = p * p
            prime[start:limit + 1:p] = bytes((limit - start) // p + 1)
    return prime


def main():
    cutoffs = (100, 10_000, 100_000)
    max_cutoff = cutoffs[-1]
    largest_tested_p = 2 * max_cutoff + 1
    prime = prime_table(largest_tested_p)
    print('Cutoff B | Sophie Germain p <= B | corresponding safe primes | last witness p')
    for b in cutoffs:
        witnesses = [p for p in range(2, b + 1) if prime[p] and prime[2 * p + 1]]
        safe = [q for q in range(5, 2 * b + 2, 2) if prime[q] and prime[(q - 1) // 2]]
        assert safe == [2 * p + 1 for p in witnesses]
        print(f'{b:8,d} | {len(witnesses):21,d} | {len(safe):26,d} | {witnesses[-1]:14,d}')
    observed = frozenset(witnesses)
    # These extend the observed membership data, not the arithmetic prime predicate.
    def finite_extension(p):
        return p in observed

    def unbounded_extension(p):
        return p in observed or p > max_cutoff

    differences = sum(finite_extension(p) != unbounded_extension(p) for p in range(max_cutoff + 1))
    assert differences == 0
    assert not finite_extension(max_cutoff + 1) and unbounded_extension(max_cutoff + 1)
    print(f'Exact sieve limit: {largest_tested_p:,}. Differences on checked p values: {differences} of {max_cutoff + 1:,}.')
    print(f'Finite extension: {len(observed):,} hits total. Unbounded extension: a hit at every p > {max_cutoff:,}.')
    print('The extensions illustrate what the finite membership data alone establish; neither is asserted to describe primality beyond the cutoff.')


if __name__ == '__main__':
    main()
