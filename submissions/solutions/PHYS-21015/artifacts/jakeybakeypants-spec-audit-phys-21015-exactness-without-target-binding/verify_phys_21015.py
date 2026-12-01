from fractions import Fraction as F


def multiply(a, b):
    result = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] += x * y
    return tuple(result)


def value(coefficients, z):
    result = F(0)
    for coefficient in reversed(coefficients):
        result = result * z + coefficient
    return result


# FLRW convention: positive Omega_K means negative spatial curvature.
# In units c = H0 = 1, E^2 times (D prime)^2 equals 1 + Omega_K D^2.
# D is transverse comoving distance. The increasing branch has D(0) = 0.
# Test the exact distance D(z) = z + z^2/2 on 0 <= z <= 1/2.
d = (F(0), F(1), F(1, 2))
d_prime = tuple(i * d[i] for i in range(1, len(d)))
d_squared = multiply(d, d)
denominator = multiply(d_prime, d_prime)
numerators = {
    -1: (F(1), F(0), F(-1), F(-1), F(-1, 4)),
    1: (F(1), F(0), F(1), F(1), F(1, 4)),
}
zero, end = F(0), F(1, 2)
# Nonnegative coefficients establish monotonicity on the whole interval.
assert all(term >= 0 for term in d_prime)
assert value(d_prime, zero) > 0
assert value(d, zero) == 0 and value(d, end) == F(5, 8)
assert 1 - value(d, end) ** 2 == F(39, 64) > 0
expansion_squared = {}
for curvature, numerator in numerators.items():
    expected = tuple(F(i == 0) + curvature * term for i, term in enumerate(d_squared))
    residual = tuple(x - y for x, y in zip(numerator, expected, strict=True))
    assert residual == (F(0),) * 5
    assert value(numerator, zero) == value(denominator, zero) == 1
    expansion_squared[curvature] = value(numerator, end) / value(denominator, end)
    print(f'Omega_K = {curvature:+d}: distance identity residual coefficients = {tuple(map(str, residual))}')
    print(f'Omega_K = {curvature:+d}: E(1/2)^2 = {expansion_squared[curvature]}')

luminosity_distance = (1 + end) * value(d, end)
assert luminosity_distance == F(15, 16)
gap = expansion_squared[1] - expansion_squared[-1]
assert gap == F(25, 72)
print(f'Same normalized luminosity distance at z = 1/2: {luminosity_distance}')
print(f'Exact difference in squared expansion rates at z = 1/2: {gap}')
print('The distance identities hold on the full interval, not just at a finite sample.')
print('This is a criterion-level counterexample, not a test of the pending adapter.')