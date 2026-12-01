from fractions import Fraction as F


def signature(rates):
    a, b, c = rates
    assert min(rates) > 0
    # Eliminating the ion inventory gives J' + (b + c) J = a*c*u.
    return a * c, b + c


def steady_flux(rates, drive):
    gain, decay = signature(rates)
    return F(gain, decay) * drive


def main():
    left = (2, 3, 1)
    right = (1, 2, 2)
    gain, decay = signature(left)
    assert signature(right) == (gain, decay) == (2, 4)
    print('Exact common output equation: J_prime + 4*J = 2*u; J(0) = 0')
    print('By uniqueness the full extracted flux trace matches for every continuous drive u.')
    print('All comparisons below use exact rational arithmetic.')
    for drive in (F(1, 3), F(1), F(7, 2)):
        measured = steady_flux(left, drive)
        assert measured == steady_flux(right, drive)
        print(f'Drive {drive}: identical steady extracted flux {measured}')
    fractions = tuple(F(c, b + c) for a, b, c in (left, right))
    assert fractions == (F(1, 4), F(1, 2))
    assert F(left[0], right[0]) == 2
    print('Volume production differs by a factor of 2 at the same nonzero drive.')
    print(f'Extraction fractions: {fractions[0]} versus {fractions[1]}')
    # In this model-only intervention, set c to a known value and hold a and b fixed.
    predictions = tuple(steady_flux((a, b, 1), F(1)) for a, b, c in (left, right))
    assert predictions == (F(1, 2), F(1, 3))
    assert predictions[0] - predictions[1] == F(1, 6)
    print(f'Unit drive with calibrated c=1: flux {predictions[0]} versus {predictions[1]}')


if __name__ == '__main__':
    main()
