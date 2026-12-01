from itertools import product
from math import isqrt


def pure_two_selmer_order(n):
    # Specialized Monsky matrix for n = p or 2p, p = 17.
    # For one odd prime the off-diagonal prime-pair matrix is zero.
    # The remaining entries are additive Legendre symbols of -1, 2,
    # or -2, all zero here in both the odd and even formulas.
    p = 17
    assert n in (p, 2 * p)
    residues = {a * a % p for a in range(1, p)}
    assert all(a % p in residues for a in (-1, 2, -2))
    matrix = ((0, 0), (0, 0))
    return sum(all(sum(a * b for a, b in zip(row, v)) % 2 == 0
                   for row in matrix) for v in product((0, 1), repeat=2))


def tunnell_count(n, z_weight):
    return sum(2*x*x + y*y + z_weight*z*z == n
               for x in range(-isqrt(n // 2), isqrt(n // 2) + 1)
               for y in range(-isqrt(n), isqrt(n) + 1)
               for z in range(-isqrt(n // z_weight), isqrt(n // z_weight) + 1))


def squareclass(a):
    mask = int(a < 0)
    a = abs(a)
    assert a > 0
    for bit, prime in enumerate((2, 17), start=1):
        while a % prime == 0:
            mask ^= 1 << bit
            a //= prime
    assert isqrt(a) ** 2 == a
    return mask


def kummer_image_size(n):
    # On y^2 = x(x-n)(x+n), use (x, x-n) modulo squares.
    # At a vanishing factor use the product of the other two factors.
    pairs = [(-n*n, -n), (n, 2*n*n)]
    for x, y in ((-16, 120), (-2, 48)):
        assert y*y == x*(x-n)*(x+n)
        pairs.append((x, x-n))
    images = {(0, 0)}
    for a, b in pairs:
        u, v = squareclass(a), squareclass(b)
        images |= {(x ^ u, y ^ v) for x, y in images}
    return len(images)


order17 = pure_two_selmer_order(17)
order34 = pure_two_selmer_order(34)
a, b = tunnell_count(17, 32), tunnell_count(17, 8)
assert 2*a != b  # Unconditional necessary condition for congruence.
image34 = kummer_image_size(34)
assert order17 == order34 == 4 and image34 == 16
rank17 = 0  # Positive rank is equivalent to congruence in this family.
rank34 = image34.bit_length() - 1 - 2  # Full rational 2-torsion has dimension 2.
assert 2**rank34 == order34 == 4  # Kummer lower bound meets Selmer upper bound.
print(f'n=17: pure 2-Selmer order={order17}, Tunnell 2A={2*a}, B={b}, algebraic rank={rank17}')
print(f'n=34: pure 2-Selmer order={order34}, Kummer image order={image34}, algebraic rank={rank34}')
print('Exact observable collision: equal 2-Selmer orders, different algebraic ranks.')
