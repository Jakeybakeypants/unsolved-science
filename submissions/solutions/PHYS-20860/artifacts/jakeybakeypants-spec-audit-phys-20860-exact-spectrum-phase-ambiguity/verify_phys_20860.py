from fractions import Fraction


def periodic_moment(samples, lag, power):
    size = len(samples)
    increments = [samples[(index + lag) % size] - value
                  for index, value in enumerate(samples)]
    return Fraction(sum(step ** power for step in increments), size)


def spectral_power(samples):
    a, b, c, d = samples
    fundamental = (a - c) ** 2 + (d - b) ** 2
    return ((a + b + c + d) ** 2, fundamental,
            (a - b + c - d) ** 2, fundamental)


# Samples at x = j*pi/2 of cos(x) +/- sin(x) + cos(2*x).
# As the y component of a periodic velocity depending only on x,
# each profile is divergence-free and has zero spatial mean.
first = (2, 0, 0, -2)
second = (2, -2, 0, 0)
powers = spectral_power(first)
assert powers == spectral_power(second) == (0, 8, 16, 8)
second_moments = [periodic_moment(first, lag, 2) for lag in range(4)]
assert second_moments == [periodic_moment(second, lag, 2) for lag in range(4)]
third_first = periodic_moment(first, 1, 3)
third_second = periodic_moment(second, 1, 3)
assert (third_first, third_second) == (12, -12)
print('Exact unnormalized Fourier powers for both profiles:', powers)
print('Exact second-order increments at all four lags:', ', '.join(map(str, second_moments)))
print('Signed third-order increment moments at lag 1:', third_first, third_second)
print('Absolute discrepancy in signed third-order moment:', abs(third_first - third_second))
