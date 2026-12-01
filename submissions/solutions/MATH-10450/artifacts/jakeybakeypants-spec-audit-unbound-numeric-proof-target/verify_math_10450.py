from math import isqrt, prod


def primes_through(limit):
    flags = bytearray([1]) * (limit + 1)
    flags[0] = flags[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            start = p * p
            flags[start::p] = bytes(1 + (limit - start) // p)
    return [p for p in range(2, limit + 1) if flags[p]]


def passes(p, base):
    return pow(base, p - 1, p * p) == 1


def main():
    limit = 100_000
    primes = primes_through(limit)
    hits = [p for p in primes if passes(p, 2)]
    assert len(primes) == 9_592 and hits == [1093, 3511]
    print(f'Fixed base 2: tested all {len(primes)} primes through {limit}; hits = {hits}.')
    print('This exact enumeration proves only a bounded count, not finiteness or infinitude.')

    sample = primes[:64]
    fitted_base = 1 + prod(sample) ** 2
    fitted = sum(passes(p, fitted_base) for p in sample)
    fixed = sum(passes(p, 2) for p in sample)
    varying = sum(passes(p, 1 + p * p) for p in primes)
    assert fitted == 64 and fixed == 0 and varying == len(primes)
    print(f'Same 64 primes (2 through {sample[-1]}): fitted base passes {fitted}/64; base 2 passes {fixed}/64.')
    print(f'Prime-dependent base 1+p^2 passes {varying}/{len(primes)} exact checks.')
    print('The fitted base is 1 modulo p^2 for every sampled p. The prime-dependent construction works for every prime, so allowing the base to vary makes the infinitude claim follow trivially from infinitude of primes.')


if __name__ == '__main__':
    main()
