from math import factorial


def factors(n):
    p = 2
    while p * p <= n:
        if n % p == 0:
            a = 0
            while n % p == 0:
                n //= p
                a += 1
            yield p, a
        p += 1
    if n > 1:
        yield n, 1


def valuation_factorial(m, p):
    total = 0
    while m:
        m //= p
        total += m
    return total


def exact_prime_power(p, a):
    lo, hi = 0, p * a
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if valuation_factorial(mid, p) >= a:
            hi = mid
        else:
            lo = mid
    return hi


def smarandache(n, rule):
    return max((rule(p, a) for p, a in factors(n)), default=1)


def shortcut(p, a):
    return exact_prime_power(p, a) if p < 17 else p * a


limit = 10_000
for n in range(1, limit + 1):
    assert smarandache(n, exact_prime_power) == smarandache(n, shortcut), n
print(f'Exact prefix check: {limit:,} inputs, zero mismatches.')

# For 1 <= a <= p, valuation at pa - 1 is a - 1 and at pa
# it is at least a. Thus pa is exact in this range.
# For p >= 17, any exponent a >= p + 1 forces n >= p**a
# >= 17**18. All smaller primes use the exact rule.
p = 17
first = p ** (p + 1)
assert list(factors(first)) == [(p, p + 1)]
correct = smarandache(first, exact_prime_power)
wrong = smarandache(first, shortcut)
assert (correct, wrong) == (289, 306)
assert factorial(correct - 1) % first != 0
assert factorial(correct) % first == 0
assert factorial(wrong) % first == 0
print(f'By the valuation bound, the rules agree on all {first - 1:,} positive integers before the first disagreement.')
print(f'First disagreement: n = 17^18 = {first:,}; exact S(n) = {correct}, shortcut = {wrong}.')
print(f'Direct integer factorial check: {correct - 1}! is not divisible by n; {correct}! and {wrong}! are divisible by n.')
