from fractions import Fraction


def add(*polys):
    out = {}
    for poly in polys:
        for power, coeff in poly.items():
            out[power] = out.get(power, 0) + coeff
    return {power: coeff for power, coeff in out.items() if coeff}


def euler(poly):
    return {p: sum(p) * c for p, c in poly.items() if sum(p)}


def angular(poly):
    return add(
        {(i + 1, j - 1): j * c for (i, j), c in poly.items() if j},
        {(i - 1, j + 1): -i * c for (i, j), c in poly.items() if i},
    )


def radius_squared_times_laplacian(poly):
    lap = add(
        {(i - 2, j): i * (i - 1) * c for (i, j), c in poly.items() if i >= 2},
        {(i, j - 2): j * (j - 1) * c for (i, j), c in poly.items() if j >= 2},
    )
    return add(
        {(i + 2, j): c for (i, j), c in lap.items()},
        {(i, j + 2): c for (i, j), c in lap.items()},
    )


def at_point(poly, x, y):
    return sum(c * x**i * y**j for (i, j), c in poly.items())


radial = {(0, 0): 1}
for degree in range(33):
    candidate = euler(euler(radial))
    reference = radius_squared_times_laplacian(radial)
    assert candidate == reference
    assert angular(radial) == {}
    radial = add(
        {(i + 2, j): c for (i, j), c in radial.items()},
        {(i, j + 2): c for (i, j), c in radial.items()},
    )
print('Radial sector: 33 of 33 exact polynomial identities pass.')
print('The equality extends to every radial polynomial: L(x^2+y^2)=0, and L is a derivation.')

witness = {(2, 0): 1, (0, 2): -1}
candidate = euler(euler(witness))
reference = radius_squared_times_laplacian(witness)
assert add(candidate, angular(angular(witness))) == reference
assert reference == {}
actual = Fraction(at_point(candidate, 3, 4), 25)
expected = Fraction(at_point(reference, 3, 4), 25)
assert actual - expected == Fraction(-28, 25)
print(f'Angular witness at (3, 4): radial-only operator = {actual}, full Laplacian = {expected}.')
print(f'Exact absolute discrepancy = {abs(actual - expected)}.')
