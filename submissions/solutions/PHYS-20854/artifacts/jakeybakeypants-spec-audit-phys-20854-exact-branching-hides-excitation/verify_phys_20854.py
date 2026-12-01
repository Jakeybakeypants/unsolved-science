from fractions import Fraction


def steady_state_spectrum(pump_a, pump_b):
    # Illustrative optically thin ion with a reservoir and two emitting levels.
    # Level A has effective photon branches of rates 3 and 1.
    # Level B has one effective photon branch of rate 4.
    ground = 1 / (1 + Fraction(pump_a + pump_b, 4))
    upper_a = ground * Fraction(pump_a, 4)
    upper_b = ground * Fraction(pump_b, 4)
    assert ground + upper_a + upper_b == 1
    assert pump_a * ground == 4 * upper_a
    assert pump_b * ground == 4 * upper_b
    return (3 * upper_a, upper_a, 4 * upper_b)


def main():
    first = steady_state_spectrum(3, 1)
    second = steady_state_spectrum(1, 3)
    total = sum(first)
    branching_ratio = first[0] / first[1]
    assert total == sum(second) == 2
    assert branching_ratio == second[0] / second[1] == 3
    first_fraction = first[2] / total
    second_fraction = second[2] / total
    assert first_fraction == Fraction(1, 4)
    assert second_fraction == Fraction(3, 4)
    distance = sum(abs(a - b) for a, b in zip(first, second)) / (2 * total)
    assert distance == Fraction(1, 2)
    print(f'Exact shared total photon flux = {total}')
    print(f'Exact shared branching ratio = {branching_ratio}')
    print('Spectrum A photon fluxes =', ', '.join(map(str, first)))
    print('Spectrum B photon fluxes =', ', '.join(map(str, second)))
    print(f'Third-line photon fractions = {first_fraction} vs {second_fraction}')
    print(f'Total variation distance between normalized spectra = {distance}')


if __name__ == '__main__':
    main()
