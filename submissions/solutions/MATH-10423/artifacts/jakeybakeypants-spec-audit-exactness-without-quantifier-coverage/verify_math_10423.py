from math import isqrt


def divisor(x):
    return next((d for d in range(2, isqrt(x) + 1) if x % d == 0), None)


def main():
    k = 78557
    periods = {3: 2, 5: 4, 7: 3, 13: 12, 19: 18, 37: 36, 73: 9}
    period = 36
    for d, order in periods.items():
        assert period % order == 0 and pow(2, order, d) == 1
    covered = {
        r: [d for d in periods if (k * pow(2, r, d) + 1) % d == 0]
        for r in range(period)
    }
    assert all(covered.values()) and max(periods) < 2 * k + 1
    print(f'Exact cover: {sum(bool(ds) for ds in covered.values())}/{period} residue classes; {k} is a Sierpinski number.')
    print(f'This certificate supplies prime witnesses for 0/{len(range(1, k, 2))} smaller positive odd candidates.')

    candidate = 31
    prefix = [candidate * (1 << n) + 1 for n in range(1, 8)]
    factors = [divisor(x) for x in prefix]
    assert all(d is not None for d in factors)
    witness = candidate * (1 << 8) + 1
    assert witness == 7937 and divisor(witness) is None
    print(f'False positive for a prefix-only compositeness test: k={candidate}, 7/7 composite terms at n=1..7, with divisors {factors}.')
    print(f'At n=8 the term is {witness}, prime by exact trial division through {isqrt(witness)}.')


if __name__ == '__main__':
    main()
