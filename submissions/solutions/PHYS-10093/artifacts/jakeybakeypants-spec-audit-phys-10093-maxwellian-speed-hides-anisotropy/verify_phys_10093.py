from fractions import Fraction
from math import factorial, pi

# Let g be the standard 3D Gaussian in dimensionless velocity coordinates.
# Define f = g * (1 + H * exp(-(x*x + y*y)/2)), where H = x^3*y - x*y^3.
# In polar coordinates in the xy plane, H = rho^4 * sin(4*phi) / 4.
# The perturbation multiplier has magnitude at most 4/exp(2) < 1,
# so f is positive. Reflection in x cancels it on every speed shell.
# Integration over x or y cancels it in each coordinate marginal.
H = {(3, 1, 0): 1, (1, 3, 0): -1}
assert all(i % 2 == j % 2 == 1 for i, j, _ in H)


def gaussian_moment(power, variance):
    if power % 2:
        return Fraction(0)
    half = power // 2
    return Fraction(factorial(power), 2**half * factorial(half)) * variance**half


def moment_change(a, b, c):
    # The exponential factor halves the Gaussian mass and the x and y variances.
    return sum(
        Fraction(coefficient, 2)
        * gaussian_moment(a + i, Fraction(1, 2))
        * gaussian_moment(b + j, Fraction(1, 2))
        * gaussian_moment(c + k, Fraction(1))
        for (i, j, k), coefficient in H.items()
    )


moments = {
    (a, b, c): moment_change(a, b, c)
    for a in range(3)
    for b in range(3 - a)
    for c in range(3 - a - b)
}
assert len(moments) == 10 and all(delta == 0 for delta in moments.values())
angular_moment = sum(coefficient * moment_change(*powers) for powers, coefficient in H.items())
assert angular_moment == Fraction(3, 8)

# The radial integral of rho**5 * exp(-rho**2) is 2!/2.
# The angular mean of abs(sin(4*phi)) is 2/pi.
# Total variation is half the Gaussian expectation of the absolute perturbation.
tv_times_pi = Fraction(1, 2) * Fraction(1, 4) * Fraction(factorial(2), 2) * 2
assert tv_times_pi == Fraction(1, 4)
print('Speed CDF and all three coordinate marginal CDFs: exactly identical by reflection symmetry')
print(f'Moments through degree two: {len(moments)} of {len(moments)} identical by rational arithmetic')
print(f'E[x^3 y - x y^3]: Gaussian = 0, alternative = {angular_moment}')
print(f'Joint total variation: {tv_times_pi}/pi = {float(tv_times_pi) / pi:.8f}')
