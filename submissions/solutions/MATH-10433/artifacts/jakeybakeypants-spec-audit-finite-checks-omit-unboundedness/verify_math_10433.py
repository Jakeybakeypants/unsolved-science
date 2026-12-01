from math import isqrt


def cullen(n):
    return (n << n) + 1


def trial_prime(m):
    return m >= 2 and all(m % d != 0 for d in range(2, isqrt(m) + 1))


def main():
    cutoff = 10
    prime_indices = [n for n in range(1, cutoff + 1) if trial_prime(cullen(n))]
    assert prime_indices == [1]
    print(f'Exact exhaustive check for 1 <= n <= {cutoff}: {len(prime_indices)} prime; indices = {prime_indices}')
    print(f'Exact certified interval with no Cullen primes: 2 <= n <= {cutoff} ({cutoff - 1} indices)')

    n = 141
    m = cullen(n)
    # Proth's theorem: for m = k*2**s + 1 with odd 0 < k < 2**s,
    # a base with a**((m-1)//2) == -1 mod m certifies primality.
    assert n % 2 == 1 and 0 < n < (1 << n)
    residue = pow(5, (m - 1) // 2, m)
    assert residue == m - 1
    assert n > cutoff
    print(f'Exact counterexample beyond the cutoff: C_{n} = {m} is prime')
    print(f'Proth certificate: 5^((C_{n}-1)/2) modulo C_{n} = {residue} = C_{n}-1')
    print('The bounded absence claim is true; extending it to all n > 1 is false.')


if __name__ == '__main__':
    main()
