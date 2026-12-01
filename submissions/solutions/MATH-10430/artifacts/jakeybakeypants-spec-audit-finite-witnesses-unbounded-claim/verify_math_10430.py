from math import isqrt


def primes_through(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[:2] = bytes(2)
    for p in range(2, isqrt(n) + 1):
        if sieve[p]:
            start = p * p
            sieve[start:n + 1:p] = bytes((n - start) // p + 1)
    return [p for p in range(2, n + 1) if sieve[p]]


def main():
    cutoff = 1_000_000
    primes = primes_through(cutoff + 100)
    successor = next(p for p in primes if p > cutoff)
    witnesses = [b for a, b, c in zip(primes, primes[1:], primes[2:])
                 if b <= cutoff and a + c == 2 * b]
    assert witnesses[:3] == [5, 53, 157]
    print(f'Complete exact audit through {cutoff:,}; first prime above cutoff: {successor:,}')
    print(f'Balanced primes in audited range: {len(witnesses):,}; largest: {witnesses[-1]:,}')
    print(f'Cutoff queries certified: every B from 0 through {witnesses[-1] - 1:,} has a balanced prime p > B within the audit.')
    assert not any(p > witnesses[-1] for p in witnesses)
    print(f'At B = {witnesses[-1]:,}, the artifact supplies 0 witnesses; this proves nothing about primes beyond {cutoff:,}.')


if __name__ == '__main__':
    main()
