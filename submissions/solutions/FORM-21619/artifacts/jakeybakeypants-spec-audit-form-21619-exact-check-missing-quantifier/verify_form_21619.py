from math import isqrt, prod


def least_factor(n):
    assert n >= 2
    for d in range(2, isqrt(n) + 1):
        if n % d == 0:
            return d
    return n


def f(n):
    return n * n + n + 41


# Illustrative elementary-number-theory claim, not attributed to the DOI.
values = [f(n) for n in range(40)]
verified = sum(least_factor(v) == v for v in values)
assert verified == 40
assert f(40) == 41 * 41 and least_factor(f(40)) == 41
print(f'Exact finite certificate: {verified}/40 values are prime for 0 <= n < 40')
print(f'Universal claim is false: f(40) = {f(40)} = 41 * 41')

# Exact agreement on any finite prefix need not imply the universal claim.
for bound in (40, 100, 1000):
    def alternate(n):
        return 2 + 2 * prod(n - i for i in range(bound))

    assert all(alternate(n) == 2 for n in range(bound))
    first_missed = alternate(bound)
    assert first_missed > 2 and first_missed % 2 == 0
    print(f'Bound {bound}: {bound}/{bound} values match the constant prime 2; at n={bound} the alternate value is composite ({first_missed.bit_length()} bits, divisible by 2)')
