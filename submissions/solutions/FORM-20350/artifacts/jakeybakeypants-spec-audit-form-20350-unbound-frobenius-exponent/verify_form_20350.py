from itertools import product

Q = 16


def mul(a, b):
    out = 0
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
        if a & Q:
            a ^= 0b10011
    return out


def power(a, n):
    out = 1
    for _ in range(n):
        out = mul(out, a)
    return out


def inner(x, y):
    out = 0
    for a, b in zip(x, y):
        out ^= mul(a, b)
    return out


def hull_size(scales, k):
    a, b = scales
    rows = ((1, 0, a, 0), (0, 1, 0, b))
    twisted = [tuple(power(v, 1 << k) for v in row) for row in rows]
    count = 0
    for u, v in product(range(Q), repeat=2):
        word = (u, v, mul(u, a), mul(v, b))
        count += all(inner(word, row) == 0 for row in twisted)
    return count


order3 = power(2, 5)
order5 = power(2, 3)
assert order3 != 1 and power(order3, 3) == 1
assert order5 != 1 and power(order5, 5) == 1
assert [hull_size((1, 1), k) for k in (1, 2)] == [256, 256]
print('Base [4,2] code: hull size 256 and dimension 2 at both exponents')
print('Claimed dim | size at k=1 | size at k=2 | passes at k=1 | passes at k=2')
wrong_passes = intended_passes = control_passes = 0
for h in range(3):
    # Scale only the last two coordinates of the base code.
    submitted = (1,) * h + (order5,) * (2 - h)
    control = (1,) * h + (order3,) * (2 - h)
    size1 = hull_size(submitted, 1)
    size2 = hull_size(submitted, 2)
    expected = Q ** h
    print(f'{h:11} | {size1:11} | {size2:11} | {size1 == expected!s:13} | {size2 == expected!s}')
    wrong_passes += size1 == expected
    intended_passes += size2 == expected
    control_passes += hull_size(control, 2) == expected
assert (wrong_passes, intended_passes, control_passes) == (3, 1, 3)
print(f'Wrong-exponent exact check: {wrong_passes}/3 pass')
print(f'Intended-exponent exact check: {intended_passes}/3 pass')
print(f'Correct-witness control at k=2: {control_passes}/3 pass')