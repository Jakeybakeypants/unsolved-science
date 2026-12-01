from math import isqrt


def is_prime(n):
    if n < 2:
        return False
    return all(n % d != 0 for d in range(2, isqrt(n) + 1))


def pierpont_primes_through(limit):
    result = set()
    power_of_two = 1
    while power_of_two < limit:
        product = power_of_two
        while product < limit:
            p = product + 1
            if is_prime(p):
                result.add(p)
            product *= 3
        power_of_two *= 2
    return result


def main():
    cutoff = 65536
    exact = pierpont_primes_through(cutoff + 1)
    truncated = {p for p in exact if p <= cutoff}
    checked = range(2, cutoff + 1)
    mismatches = sum((n in exact) != (n in truncated) for n in checked)
    witness = cutoff + 1
    assert mismatches == 0
    assert exact - truncated == {witness}
    assert witness == 2**16 * 3**0 + 1 and is_prime(witness)
    print(f'Exact exhaustive prefix: {len(checked):,} membership checks, {mismatches} disagreements.')
    print(f'The finite table contains {len(truncated)} genuine Pierpont primes.')
    print(f'First unchecked integer: {witness} = 2^16 * 3^0 + 1 is prime and absent from the finite table.')
    print('The exact prefix certifies neither that the table is complete globally nor that there are infinitely many Pierpont primes.')


if __name__ == '__main__':
    main()
