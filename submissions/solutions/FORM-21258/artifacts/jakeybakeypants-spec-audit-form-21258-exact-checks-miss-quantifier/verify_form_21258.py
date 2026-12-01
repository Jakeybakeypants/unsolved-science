from math import isqrt


def divisor_count(n):
    return sum(1 if d * d == n else 2 for d in range(1, isqrt(n) + 1) if n % d == 0)


def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def main():
    # Illustrative arithmetic functions because the catalog leaves delta undefined.
    upper_bound = 10_000
    prime = upper_bound + 1
    while not is_prime(prime):
        prime += 1

    def alternative(n):
        residual = n
        factor = 1
        while residual % prime == 0:
            residual //= prime
            factor *= 2
        return divisor_count(n) * factor

    mismatches = sum(divisor_count(n) != alternative(n) for n in range(1, upper_bound + 1))
    reference = divisor_count(prime)
    candidate = alternative(prime)
    assert divisor_count(1) == alternative(1) == 1
    assert mismatches == 0
    assert (reference, candidate) == (2, 4)
    print(f'Exact integer comparisons on 1 through {upper_bound}: {mismatches} mismatches')
    print(f'First disagreement at n={prime}: reference={reference}, candidate={candidate}, absolute error={abs(candidate - reference)}')


if __name__ == '__main__':
    main()
