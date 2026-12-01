from math import isqrt, prod


def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def exact_prime_factors(n):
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
    cutoff = 31
    checked = []
    for p in range(2, cutoff + 1):
        if not is_prime(p):
            continue
        m = (1 << p) - 1
        factors = exact_prime_factors(m)
        assert prod(factors) == m and all(is_prime(q) for q in factors)
        assert len(factors) == len(set(factors))
        checked.append(p)
        print(f'p={p:2}: {m} = ' + ' * '.join(map(str, factors)))
    omitted = cutoff + 1
    while not is_prime(omitted):
        omitted += 1
    assert len(checked) == 11 and omitted == 37
    print(f'Exact square-free checks passed: {len(checked)}/{len(checked)}')
    print(f'First prime index outside the certificate: p={omitted}; 2^p-1={(1 << omitted) - 1}')
    print('This verifies the bounded claim only; no coverage argument is supplied.')


if __name__ == '__main__':
    main()
