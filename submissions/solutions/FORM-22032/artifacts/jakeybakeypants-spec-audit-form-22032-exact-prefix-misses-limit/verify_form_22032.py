from fractions import Fraction
from math import isqrt


def primes_through(bound):
    return [n for n in range(2, bound + 1)
            if all(n % d for d in range(2, isqrt(n) + 1))]


def sign_at_prime(n, p):
    sign = 1
    while n % p == 0:
        sign = -sign
        n //= p
    return sign


def multiplicative_sign(n, primes):
    sign = 1
    for p in primes:
        sign *= sign_at_prime(n, p)
    return sign


def local_mean(p):
    # At shift 3, the two arguments have disjoint divisibility events
    # unless p is 3. A single valuation is odd with probability 1/(p+1).
    if p != 3:
        return 1 - Fraction(4, p + 1)
    # Two thirds of n are units. For n=3*m both valuations lose one
    # upon division by 3, leaving the local correlation at shift 1.
    return Fraction(2, 3) + Fraction(1, 3) * (1 - Fraction(4, 4))


def main():
    bound = 100
    shift = 3
    prefix_primes = primes_through(bound)
    truth_primes = primes_through(bound + shift)
    liouville = [multiplicative_sign(n, truth_primes) for n in range(1, bound + 1)]
    impostor = [multiplicative_sign(n, prefix_primes) for n in range(1, bound + 1)]
    assert liouville == impostor
    weights = [Fraction(1, n) for n in range(1, bound - shift + 1)]
    def weighted_mean(values):
        return sum(w * values[i] * values[i + shift] for i, w in enumerate(weights)) / sum(weights)
    assert weighted_mean(liouville) == weighted_mean(impostor)
    assert multiplicative_sign(101, truth_primes) == -1
    assert multiplicative_sign(101, prefix_primes) == 1

    # Truncate valuations at depth k and apply the Chinese remainder
    # theorem to the resulting periodic factors. The discrepancy in
    # mean is at most sum(4/p**k): there are two exceptional residue
    # classes per prime and the pointwise error is at most two.
    # Letting k grow gives the product of the exact local means.
    # Partial summation gives the same limit under harmonic weighting.
    limit = Fraction(1)
    for p in prefix_primes:
        limit *= local_mean(p)
    assert limit < 0
    distance = sum(Fraction(2, p) for p in prefix_primes)
    print(f'Exact prefix matches: {bound}/{bound}; first mismatch: n=101')
    print(f'Identical exact shift-{shift} weighted means on {len(weights)} terms: {float(weighted_mean(liouville)):.12g} (decimal display)')
    print(f'Impostor shift-{shift} logarithmic limit: {limit} ({float(limit):.12g})')
    print(f'Liouville shift-{shift} logarithmic limit in the cited theorem: 0')
    print(f'Impostor pretentious distance squared to 1 for every cutoff >= {bound}: {distance}')


if __name__ == '__main__':
    main()
