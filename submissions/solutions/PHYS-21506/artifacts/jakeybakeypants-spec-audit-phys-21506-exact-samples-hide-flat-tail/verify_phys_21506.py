from fractions import Fraction


def multiply_by_linear(polynomial, linear):
    result = [0] * (len(polynomial) + 1)
    for degree, coefficient in enumerate(polynomial):
        result[degree] += coefficient
        result[degree + 1] += linear * coefficient
    return result


def polynomial_value(polynomial, point):
    value = Fraction(0)
    for coefficient in reversed(polynomial):
        value = value * point + coefficient
    return value


def derivative(polynomial):
    return [degree * coefficient for degree, coefficient in enumerate(polynomial) if degree > 0]


samples = (1, 2, 4, 8, 16)
max_derivative_order = 3
polynomial = [1]
for sample in samples:
    for _ in range(max_derivative_order + 1):
        polynomial = multiply_by_linear(polynomial, -(2 ** sample))

# Use canonical field phi >= 0 and t = 2 raised to minus phi.
# The potentials are t and t + P(t)/(1 + phi).
# A root of multiplicity four in t forces agreement through order three in phi.
current = polynomial
for order in range(max_derivative_order + 1):
    residuals = [polynomial_value(current, Fraction(1, 2 ** sample)) for sample in samples]
    assert all(residual == 0 for residual in residuals)
    print(f'Order {order}: maximum absolute polynomial derivative at samples = {max(map(abs, residuals))}')
    current = derivative(current)

# P is a product of fourth powers, so both potentials are positive.
# P(0) = 1 gives the second potential a positive tail proportional to 1/phi.
assert polynomial[0] == 1
# The reference slope is log(2), strictly between 1/2 and 1 by integration of 1/x on [1, 2].
field = 64
point = Fraction(1, 2 ** field)
scale = 1 + field
value = polynomial_value(polynomial, point)
slope = polynomial_value(derivative(polynomial), point)
potential = point + value / scale
assert potential > 0
# Apply log(2) < 1 to bound the absolute logarithmic slope using rational arithmetic.
bound = (point * abs(1 + slope / scale) + abs(value) / scale ** 2) / potential
assert bound < Fraction(1, 64)
print('Both potentials agree exactly in 20 sampled values and derivatives.')
print('At phi = 64, the second normalized slope is below 1/64 while the reference slope exceeds 1/2.')
print('As phi tends to infinity, the second normalized slope tends to 0 since P(0) = 1 and t decays exponentially.')
