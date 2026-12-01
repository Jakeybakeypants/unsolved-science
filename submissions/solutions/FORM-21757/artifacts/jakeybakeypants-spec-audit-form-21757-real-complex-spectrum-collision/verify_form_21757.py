def add(a, b):
    out = dict(a)
    for power, coefficient in b.items():
        out[power] = out.get(power, 0) + coefficient
    return {power: coefficient for power, coefficient in out.items() if coefficient}


def scale(a, c):
    return {power: coefficient * c for power, coefficient in a.items() if coefficient * c}


def mul(a, b):
    out = {}
    for p, x in a.items():
        for q, y in b.items():
            out[p + q] = out.get(p + q, 0) + x * y
    return {power: coefficient for power, coefficient in out.items() if coefficient}


def determinant(b):
    # Laurent polynomial for 8i times the radial boundary determinant.
    # The index is n = (b/2)^2 and z = exp(ik/2).
    return add(scale(mul({2: 1, -2: -1}, {b: 1, -b: 1}), b),
               scale(mul({2: 1, -2: 1}, {b: 1, -b: -1}), -2))


def reduce_at_complex_witness(poly):
    # Reduce a polynomial in S modulo S^2 + 5.
    return tuple(sum(c * (-5)**(p // 2) for p, c in poly.items() if p % 2 == parity)
                 for parity in (0, 1))


s = {1: 1, -1: -1}
s3 = mul(mul(s, s), s)
low = {3: -1}
high = {5: 1, 3: 5}
assert determinant(1) == scale(s3, -1)
assert determinant(3) == mul(s3, add(mul(s, s), {0: 5}))

# For real k, S = 2i sin(k/2), so the extra factor is in [1, 5].
factor_bounds = (5 - 4, 5)
assert factor_bounds[0] > 0
assert min(low) == min(high) == 3
print('Indices: n = 1/4 and n = 9/4')
print('Extra factor on the real axis has exact range:', factor_bounds)
print('Both complete positive radial k spectra: 2*pi*j, j = 1, 2, and so on; each zero has order 3.')

# At k = pi + 2i log((1+sqrt(5))/2), S = i sqrt(5).
# Indeed, phi + 1/phi = sqrt(5), and z = i/phi.
low_value = reduce_at_complex_witness(low)
high_value = reduce_at_complex_witness(high)
assert low_value == (0, 5) and high_value == (0, 0)
print('Nonreal witness: k = pi + 2i log((1+sqrt(5))/2)')
print('Exact 8i-scaled determinants there: low = 5i sqrt(5), high = 0.')
