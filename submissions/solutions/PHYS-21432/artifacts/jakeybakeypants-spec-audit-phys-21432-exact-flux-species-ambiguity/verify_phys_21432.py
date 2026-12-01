from fractions import Fraction

# Idealized cold outward flow of O+, O2+, and CO2+ in normalized units.
# Each species is singly charged and has the same normal speed.
MASS = (16, 32, 44)
SPEED = 1


def bulk_signature(flux):
    ion_number = sum(flux)
    mass = sum(m * j for m, j in zip(MASS, flux))
    return (ion_number, ion_number, mass, mass * SPEED,
            Fraction(mass * SPEED**2, 2))


def main():
    a = (1, 29, 1)
    b = (13, 1, 17)
    delta = tuple(y - x for x, y in zip(a, b))
    assert all(j > 0 for j in a + b)
    assert sum(delta) == 0
    assert sum(m * d for m, d in zip(MASS, delta)) == 0
    signature = bulk_signature(a)
    assert signature == bulk_signature(b) == (31, 31, 988, 988, 494)
    low, high = a[0], b[0]
    best_common_estimate = Fraction(2 * low * high, low + high)
    errors = tuple(abs(best_common_estimate - truth) / truth for truth in (low, high))
    assert errors == (Fraction(6, 7), Fraction(6, 7))
    print('Species order: O+, O2+, CO2+')
    print('Positive flux vectors:', a, b)
    print('Bulk signature labels: ion number, ion charge, mass, normal momentum, kinetic energy')
    print('Identical exact bulk signatures:', tuple(map(str, signature)))
    print('O+ flux ratio:', Fraction(high, low))
    print('Minimum worst-case relative O+ error from this bulk signature alone:', errors[0])
    print('This is a specification counterexample, not a test of repository verifier code.')


if __name__ == '__main__':
    main()
