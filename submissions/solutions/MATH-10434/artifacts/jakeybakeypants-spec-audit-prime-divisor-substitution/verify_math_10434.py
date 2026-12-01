from math import isqrt, prod


def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def factor(n):
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors


def main():
    count = 10
    primes = []
    candidate = 2
    while len(primes) < count:
        if is_prime(candidate):
            primes.append(candidate)
        candidate += 1

    primorial = 1
    divisor_hits = 0
    prime_hits = 0
    print('n p_n E_n exact_factorization prime_divisor_above_p_n E_n_is_prime')
    for n, p in enumerate(primes, start=1):
        primorial *= p
        e = primorial + 1
        factors = factor(e)
        assert prod(factors) == e and all(is_prime(q) for q in factors)
        divisor_hit = any(q > p for q in factors)
        prime_hit = is_prime(e)
        assert all(q > p for q in factors)
        assert prime_hit == (factors == [e])
        if n == 6:
            assert e == 30031 and factors == [59, 509]
            assert divisor_hit and not prime_hit
        divisor_hits += divisor_hit
        prime_hits += prime_hit
        print(n, p, e, '*'.join(map(str, factors)), divisor_hit, prime_hit)

    print(f'Divisor predicate: {divisor_hits}/{count}; whole-number primality: {prime_hits}/{count}; false positives: {divisor_hits - prime_hits}.')
    print('For every n, E_n is 1 modulo each prime <= p_n, so all its prime divisors exceed p_n. This proves unboundedness of the divisors, not infinitude of prime E_n.')


if __name__ == '__main__':
    main()
