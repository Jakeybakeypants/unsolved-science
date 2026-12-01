from fractions import Fraction as Q
from math import comb

WIDTH = Q(1, 4)
THRESHOLD = Q(11, 2)


def bands(parity):
    return [(Q(1 + j), Q(comb(5, j), 16)) for j in range(parity, 6, 2)]


def integral_power(lo, hi, power):
    return (hi ** (power + 1) - lo ** (power + 1)) / (power + 1)


def moment(distribution, power):
    return sum((weight * integral_power(lo, lo + WIDTH, power) / WIDTH
                for lo, weight in distribution), Q(0))


def rate_coefficient(distribution):
    total = Q(0)
    for lo, weight in distribution:
        hi = lo + WIDTH
        start = max(lo, THRESHOLD)
        if start < hi:
            total += weight * integral_power(start, hi, 1) / WIDTH
    return total


a, b = bands(0), bands(1)
for distribution in (a, b):
    assert all(lo > 0 and weight > 0 for lo, weight in distribution)
    assert moment(distribution, 0) == 1

# Each band has uniform speed and isotropic direction. In units with
# electron mass 2, energy is speed squared. A fifth finite difference
# vanishes on every polynomial of degree below five.
for power in range(5):
    left, right = moment(a, power), moment(b, power)
    assert left == right
    print(f'Speed moment {power}: A = B = {left}')

energy_mean = moment(a, 2)
energy_variance = moment(a, 4) - energy_mean ** 2
assert energy_variance > 0
print(f'Shared energy mean: {energy_mean}; shared energy variance: {energy_variance}')

# Unit cross section above threshold, zero below, for stationary targets.
ka, kb = rate_coefficient(a), rate_coefficient(b)
assert ka == 0 and kb == Q(49, 128)
print(f'Exact threshold rate coefficients: A = {ka}, B = {kb}')
print(f'Minimum worst-case absolute error for any shared moment-only prediction: {abs(kb - ka) / 2}')
