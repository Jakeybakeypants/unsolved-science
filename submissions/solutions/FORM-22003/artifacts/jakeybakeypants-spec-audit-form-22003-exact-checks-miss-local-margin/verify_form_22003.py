from fractions import Fraction as Q


def normalized_disk_mass(a, t):
    # phi = a log|z| and f = 1. The radial integral is 2 times
    # the integral from zero to one of r raised to 1 - 2*a*t.
    gap = 1 - a * t
    return 1 / gap if gap > 0 else None


def main():
    exponents = [1 + Q(1, n) for n in (2, 4, 8, 16, 32, 64)]
    first = min(exponents)
    family = [1 - Q(1, n) for n in (1, 2, 4, 8, 32, 64)]
    masses = [normalized_disk_mass(a, first) for a in family]
    assert all(m is not None for m in masses)
    print(f'All {len(family)} exact checks support the same multiplier {first}; largest mass = {max(masses)}')

    critical = (1 + first) / 2
    a = 1 / critical
    witness = (1 + critical) / 2
    baseline = normalized_disk_mass(a, Q(1))
    witness_mass = normalized_disk_mass(a, witness)
    rejected = sum(normalized_disk_mass(a, t) is None for t in exponents)
    assert baseline == 129 and witness_mass == 258
    assert 1 < witness < critical < first and rejected == len(exponents)
    print(f'Counterexample weight: a = {a}, critical multiplier = {critical}, baseline mass = {baseline}')
    print(f'Every grid multiplier diverges ({rejected}/{len(exponents)}), but multiplier {witness} works with exact mass {witness_mass}')

    gap = 1 - a * first
    for k in (1, 2, 4, 8):
        radius_power = gap.denominator * k
        mass = (1 - Q(2) ** (-2 * gap.numerator * k)) / gap
        assert mass == 129 * (4 ** k - 1)
        print(f'At failed multiplier {first}, exact mass outside radius 2^(-{radius_power}) = {mass}')
    print('The exact cutoff mass is 129*(4^k - 1), so it diverges as k increases.')


if __name__ == '__main__':
    main()
