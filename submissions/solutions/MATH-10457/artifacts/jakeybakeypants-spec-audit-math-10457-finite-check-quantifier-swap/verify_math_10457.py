from math import isqrt, prod


def lucas_mod(a, index, modulus):
    u, v = 0, 1
    for _ in range(index):
        u, v = v, (a * v + u) % modulus
    return u


def passes(a, p):
    discriminant = (a * a + 4) % p
    if discriminant == 0:
        return False
    euler = pow(discriminant, (p - 1) // 2, p)
    assert euler in (1, p - 1)
    symbol = 1 if euler == 1 else -1
    return lucas_mod(a, p - symbol, p * p) == 0


def main():
    primes = [p for p in range(3, 200, 2)
              if all(p % d for d in range(3, isqrt(p) + 1, 2))]
    assert len(primes) == 45
    for count in (1, 8, 16, len(primes)):
        tested = primes[:count]
        a = prod(p * p for p in tested)
        hits = sum(passes(a, p) for p in tested)
        assert hits == count
        print(f'{hits}/{count} exact congruences pass with a={a}')
    fixed_hits = sum(passes(1, p) for p in primes)
    assert fixed_hits == 0
    print(f'Fixed a=1 passes {fixed_hits}/{len(primes)} of the same tests.')
    print('For any finite set of odd primes, take a=product(p^2).')
    print('At each tested p, the discriminant is 4 mod p and the index is p-1.')
    print('Modulo p^2 the recurrence has U_n=U_(n-2), so U_(p-1)=0.')


if __name__ == '__main__':
    main()
