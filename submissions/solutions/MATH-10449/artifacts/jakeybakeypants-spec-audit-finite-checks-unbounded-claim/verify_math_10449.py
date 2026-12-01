from math import isqrt


def smallest_factor(n):
    assert n >= 2
    if n % 2 == 0:
        return 2
    for d in range(3, isqrt(n) + 1, 2):
        if n % d == 0:
            return d
    return n


def wagstaff_value(p):
    q, r = divmod((1 << p) + 1, 3)
    assert r == 0
    return q


rows = []
for p in range(3, 32, 2):
    if smallest_factor(p) == p:
        q = wagstaff_value(p)
        rows.append((p, q, smallest_factor(q)))

prefix = [p for p, q, d in rows if p <= 29 and q == d]
assert prefix == [3, 5, 7, 11, 13, 17, 19, 23]
assert len([p for p, _, _ in rows if p <= 29]) == 9
print(f'Exhaustive exact scan through exponent 29: {len(prefix)} primes among 9 odd prime exponents.')
print(f'Certified prime exponents: {prefix}')
q29 = wagstaff_value(29)
assert q29 == 59 * 3033169
print(f'Exact composite at p=29: {q29} = 59 * 3033169.')
assert rows[-1] == (31, 715827883, 715827883)
print('Exact prime at p=31: 715827883; the complete scan through 29 missed it.')
print('The scan certifies a finite count, not an unbounded claim. No repository verifier is exercised.')
