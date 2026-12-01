from math import isqrt, lcm


def least_divisor(value):
    assert value >= 2
    for divisor in range(2, isqrt(value) + 1):
        if value % divisor == 0:
            return divisor
    return value


candidate = 107
for n in range(1, 10):
    value = candidate * (1 << n) - 1
    divisor = least_divisor(value)
    assert 1 < divisor < value and value % divisor == 0
    print(f'Finite check: n={n:2d}, {value} = {divisor} * {value // divisor}')
value = candidate * (1 << 10) - 1
assert value == 109567 and least_divisor(value) == value
print(f'False positive: k={candidate} passes all 9 exact compositeness checks, but n=10 gives prime {value}; no divisor through {isqrt(value)}.')

incumbent = 509203
primes = (3, 5, 7, 13, 17, 241)
periods = []
for p in primes:
    assert least_divisor(p) == p and p < 2 * incumbent - 1
    periods.append(next(d for d in range(1, p) if pow(2, d, p) == 1))
period = lcm(*periods)
covered = sum(any((incumbent * pow(2, r, p) - 1) % p == 0 for p in primes) for r in range(period))
assert period == covered == 24
print(f'Universal certificate: k={incumbent} has a proper prime divisor in all {covered}/{period} residue classes of n.')
print(f'This certificate establishes the upper bound only; it supplies no prime witnesses for the {(incumbent - 1) // 2} smaller positive odd candidates.')
