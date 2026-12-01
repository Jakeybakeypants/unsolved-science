from math import comb, isqrt


def is_prime(n):
    return n >= 2 and all(n % d != 0 for d in range(2, isqrt(n) + 1))


def residue(p, exponent):
    return comb(2 * p - 1, p - 1) % (p ** exponent)


def main():
    bound = 1000
    checked = [p for p in range(5, bound + 1) if is_prime(p)]
    cubic_hits = [p for p in checked if residue(p, 3) == 1]
    quartic_hits = [p for p in checked if residue(p, 4) == 1]
    witness = 16843
    assert len(checked) == 166
    assert len(cubic_hits) == 166 and not quartic_hits
    assert witness > bound and is_prime(witness)
    witness_residue = residue(witness, 4)
    assert witness_residue == 1
    print(f'Primes 5 <= p <= {bound}: {len(checked)}')
    print(f'Binomial congruence hits modulo p^3: {len(cubic_hits)}/{len(checked)}')
    print(f'Binomial congruence hits modulo p^4: {len(quartic_hits)}/{len(checked)}')
    print(f'Outside the cutoff: p={witness} is prime and C({2 * witness - 1}, {witness - 1}) mod p^4 = {witness_residue}')
    print('The exact zero-hit scan certifies only the bounded statement, not the absence of larger hits or finiteness.')


if __name__ == '__main__':
    main()
