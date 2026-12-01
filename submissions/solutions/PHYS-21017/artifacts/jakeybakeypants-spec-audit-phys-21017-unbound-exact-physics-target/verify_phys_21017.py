from fractions import Fraction

# Phase exponents encode Gaussian integers exactly: 0, 1, 2, 3 map to 1, i, -1, -i.
ROOTS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def matrix_phases(a):
    return ((0, 0, 0, 0), (0, a, 2, (a + 2) % 4),
            (0, 2, 0, 2), (0, (a + 2) % 4, 2, a))


def exact_certificate(a, claimed_probability):
    phases = matrix_phases(a)
    for j, row in enumerate(phases):
        for k, other in enumerate(phases):
            terms = [ROOTS[(x - y) % 4] for x, y in zip(row, other)]
            dot_numerator = tuple(map(sum, zip(*terms)))
            assert dot_numerator == ((4, 0) if j == k else (0, 0))
    rates = tuple(Fraction(x*x + y*y, 4) for row in phases
                  for phase in row for x, y in (ROOTS[phase],))
    assert rates == (Fraction(1, 4),) * 16
    # Input is the normalized equal-phase sum of channels 0 and 1.
    # Output channel 1 has amplitude (1 + i**a) / (2 * sqrt(2)).
    x, y = ROOTS[phases[1][1]]
    probability = Fraction((1 + x)**2 + y*y, 8)
    assert probability == claimed_probability
    # This quartet is invariant under independent row and column rephasing.
    phase = (phases[0][0] + phases[1][1] - phases[0][1] - phases[1][0]) % 4
    quartet = tuple(Fraction(v, 16) for v in ROOTS[phase])
    return rates, probability, quartet


def main():
    first = exact_certificate(0, Fraction(1, 2))
    second = exact_certificate(1, Fraction(1, 4))
    assert first[0] == second[0]
    assert first[2] != second[2]
    gap = first[1] - second[1]
    assert gap == Fraction(1, 4)
    print('Both matrices exactly unitary; all 16 basis transition rates identical at 1/4.')
    print(f'Coherent-input probability into output 1: {first[1]} versus {second[1]}; exact gap {gap}.')
    print(f'Rephasing-invariant quartet (real, imaginary): {first[2]} versus {second[2]}.')
    print('Specification counterexample only: no repository verifier was invoked.')


if __name__ == '__main__':
    main()
