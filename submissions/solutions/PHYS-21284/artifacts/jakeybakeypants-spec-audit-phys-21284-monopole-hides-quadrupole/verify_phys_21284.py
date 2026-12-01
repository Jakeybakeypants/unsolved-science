from fractions import Fraction as F


def sky_average(coefficients):
    return sum(coefficient * F(1, degree + 1)
               for degree, coefficient in enumerate(coefficients)
               if degree % 2 == 0)


def multiply(left, right):
    result = [F(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


# mu is the cosine of the polar angle. A sky average is half the integral
# over mu from -1 to 1. The two spectra can be Planck spectra at distinct
# temperatures. Each sky uses weight w for spectrum A and 1-w for B.
p2 = [F(-1, 2), F(0), F(3, 2)]
isotropic = [F(1, 2), F(0), F(0)]
quadrupolar = [base + mode / 4 for base, mode in zip(isotropic, p2)]

for name, weight in [('isotropic', isotropic), ('quadrupolar', quadrupolar)]:
    # Both polynomials are affine in mu squared, whose range is [0, 1].
    assert weight[1] == 0
    endpoints = [weight[0], weight[0] + weight[2]]
    assert 0 <= min(endpoints) <= max(endpoints) <= 1
    monopole = sky_average(weight)
    projection = 5 * sky_average(multiply(weight, p2))
    centered = [weight[0] - monopole, *weight[1:]]
    variance = sky_average(multiply(centered, centered))
    assert monopole == F(1, 2)
    assert (projection, variance) == ((F(0), F(0)) if name == 'isotropic' else (F(1, 4), F(1, 80)))
    print(f'{name}: monopole weights A={monopole}, B={1 - monopole}; '
          f'P2 coefficient per unit spectral contrast={projection}; '
          f'angular variance per squared unit of spectral contrast={variance}')

print('Exact degeneracy: identical full sky-averaged spectra at every frequency, distinct quadrupoles whenever A and B differ.')