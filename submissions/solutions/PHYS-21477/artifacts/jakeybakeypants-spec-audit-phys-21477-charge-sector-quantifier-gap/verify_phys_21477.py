from fractions import Fraction


def charge_to_mass(charge, mass):
    return Fraction(abs(charge), mass)


def main():
    # A test spectrum of single-particle states in a U(1) charge lattice.
    # Use opposite-charge partners and a unit threshold for this test.
    # These inputs exercise candidate predicates, independent of any 3D theory.
    prime = 101
    positive_states = {1: 2, prime: 1}
    spectrum = {sign * q: m for q, m in positive_states.items()
                for sign in (-1, 1)}
    threshold = Fraction(1)
    ratios = {q: charge_to_mass(q, m) for q, m in spectrum.items()}
    any_charged_state = max(ratios.values()) >= threshold
    primitive_charge_state = max(ratios[q] for q in (-1, 1)) >= threshold

    # An unbound multiparticle check uses additive masses. Opposite-charge
    # particles can cancel charge, so enumerate them as well.
    target = 1
    limit = positive_states[1]
    costs = {(0, 0)}
    for _ in range(limit):
        costs |= {(q + p, m + w) for q, m in costs
                  for p, w in spectrum.items() if m + w <= limit}
    minimum_mass = min(m for q, m in costs if q == target)
    composite_ratio = charge_to_mass(target, minimum_mass)

    assert any_charged_state and not primitive_charge_state
    assert max(ratios.values()) == prime
    assert composite_ratio == Fraction(1, 2)
    print(f'Exact threshold: {threshold}')
    print(f'Any charged single-particle witness: {any_charged_state}, maximum ratio {max(ratios.values())}')
    print(f'Primitive-charge witness: {primitive_charge_state}, ratio {ratios[target]}')
    print(f'Best unit-charge ratio including additive composites: {composite_ratio}')
    print('Replacing 101 with any larger integer increases the maximum ratio while the unit-charge ratio stays at 1/2.')


if __name__ == '__main__':
    main()
