from fractions import Fraction
from itertools import product


def u3_eighth_power(values):
    total = 0j
    for x, h1, h2, h3 in product(range(2), repeat=4):
        term = 1 + 0j
        for a, b, c in product(range(2), repeat=3):
            value = values[x ^ (a * h1) ^ (b * h2) ^ (c * h3)]
            term *= value.conjugate() if (a + b + c) % 2 else value
        total += term
    assert total.imag == 0
    return Fraction(int(total.real), 16)


def best_correlation_squared(values, witnesses):
    scores = []
    for witness in witnesses:
        total = sum(value * phase.conjugate() for value, phase in zip(values, witness))
        real, imag = int(total.real), int(total.imag)
        scores.append(Fraction(real * real + imag * imag, 4))
    return max(scores)


def main():
    # Normalize at zero because a global phase preserves correlation magnitude.
    values = (1 + 0j, 1j)
    classical = [(1 + 0j, second) for second in (1 + 0j, -1 + 0j)]
    fourth_root_witnesses = [(1 + 0j, second) for second in (1 + 0j, -1 + 0j, 1j, -1j)]
    # Third additive differences of x/4 vanish modulo 1.
    # A zero increment gives zero, and three unit increments give plus or minus 4 modulo 4.
    for x, h1, h2, h3 in product(range(2), repeat=4):
        difference = sum(
            (-1) ** (3 - a - b - c) * (x ^ (a * h1) ^ (b * h2) ^ (c * h3))
            for a, b, c in product(range(2), repeat=3)
        )
        assert difference % 4 == 0
    uniformity = u3_eighth_power(values)
    classical_score = best_correlation_squared(values, classical)
    extended_score = best_correlation_squared(values, fourth_root_witnesses)
    cutoff_squared = Fraction(3, 4) ** 2
    assert uniformity == 1
    assert classical_score == Fraction(1, 2)
    assert extended_score == 1
    assert classical_score < cutoff_squared <= extended_score
    print(f'U3^8 = {uniformity}')
    print(f'Best classical squared correlation = {classical_score}')
    print(f'Best squared correlation with fourth-root witnesses = {extended_score}')
    print(f'At correlation cutoff 3/4 (squared {cutoff_squared}): classical FAIL, extended PASS')


if __name__ == '__main__':
    main()
