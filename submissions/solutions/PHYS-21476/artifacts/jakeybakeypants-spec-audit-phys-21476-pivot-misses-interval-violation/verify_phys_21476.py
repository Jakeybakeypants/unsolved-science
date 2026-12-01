from fractions import Fraction


def derivative(coefficients):
    return tuple(power * coefficient for power, coefficient in enumerate(coefficients) if power > 0)


def value(coefficients, x):
    result = Fraction(0)
    for coefficient in reversed(coefficients):
        result = result * x + coefficient
    return result


def ratios(potential, x):
    height = value(potential, x)
    slope = value(derivative(potential), x)
    curvature = value(derivative(derivative(potential)), x)
    assert height > 0
    return height, abs(slope) / height, curvature / height


def pivot_observables(potential):
    _, gradient, eta = ratios(potential, Fraction(0))
    epsilon = gradient ** 2 / 2
    return 1 - 6 * epsilon + 2 * eta, 16 * epsilon


threshold = Fraction(1, 10)
linear = (1, -threshold)
quartic = (1, -threshold, 0, 0, Fraction(1, 40))
assert ratios(linear, Fraction(0)) == ratios(quartic, Fraction(0))
assert pivot_observables(linear) == pivot_observables(quartic)
ns, r = pivot_observables(linear)
print(f'Both potentials at the pivot: leading-order n_s={ns}, r={r}, gradient ratio={threshold}')

# On [0, 1] the linear potential is positive and decreasing.
# Its constant absolute slope divided by its largest value bounds the ratio from below.
assert len(linear) == 2 and linear[1] < 0
assert value(linear, Fraction(1)) > 0
lower_bound = -linear[1] / value(linear, Fraction(0))
assert lower_bound >= threshold
print(f'Linear potential passes the gradient branch on [0, 1]: ratio >= {lower_bound}')

# The quartic is also positive throughout: its linear part is at least 9/10
# and its quartic term is nonnegative on the interval.
assert quartic[:2] == linear and quartic[2:4] == (0, 0) and quartic[4] > 0
witness = Fraction(3, 4)
height, gradient, curvature = ratios(quartic, witness)
assert gradient < threshold and curvature > -threshold
print(f'Quartic potential fails both branches at x={witness}: V={height}, gradient={gradient} < {threshold}, curvature={curvature} > {-threshold}')