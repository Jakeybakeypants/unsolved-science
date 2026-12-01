from math import isqrt, prod


def primes_through(limit):
    return [n for n in range(2, limit + 1)
            if all(n % d for d in range(2, isqrt(n) + 1))]


def square_divisor(value):
    for d in range(2, isqrt(value) + 1):
        if value % (d * d) == 0:
            return d
    return None


def main():
    primes = primes_through(31)
    primorial = 1
    checked = 0
    for n, p in enumerate(primes[:10], 1):
        primorial *= p
        value = primorial + 1
        assert square_divisor(value) is None
        checked += 1
        print(f'E_{n} = {value}: square-free by exhaustive integer testing')
    assert checked == 10
    print(f'Exact prefix certificate covers {checked} indices and certifies no index above {checked}.')

    cutoff_primes = primes[:10]
    q = primes[10]
    q_squared = q * q
    assert primorial == prod(cutoff_primes)
    k = (-pow(primorial, -1, q_squared)) % q_squared
    control = k * primorial + 1
    assert k > 1 and control > primorial + 1
    assert all(control % p == 1 for p in cutoff_primes)
    assert control % q_squared == 0
    print(f'Cutoff control: {control} = {k} * {primorial} + 1 passes all {len(cutoff_primes)} tests for p <= {cutoff_primes[-1]}, but is divisible by {q}^2 = {q_squared}.')
    print('The control tests the cutoff logic on the same residue class; it is not claimed to be a Euclid-number counterexample.')


if __name__ == '__main__':
    main()
