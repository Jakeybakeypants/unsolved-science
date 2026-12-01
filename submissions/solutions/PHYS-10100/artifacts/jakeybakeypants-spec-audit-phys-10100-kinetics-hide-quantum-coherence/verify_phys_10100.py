from fractions import Fraction as F


def main():
    # Real two-state density matrix with diagonal entries a, d and off-diagonal b.
    # The initial state is pure, with amplitudes 3/5 and 4/5.
    a, d, b = F(9, 25), F(16, 25), F(12, 25)
    c0, c1 = a, d
    p, q = F(1, 4), F(1, 8)
    half = F(1, 2)
    max_population_gap = F(0)
    for n in range(13):
        assert a + d == c0 + c1 == 1
        assert a >= 0 and d >= 0 and a * d >= b * b
        max_population_gap = max(max_population_gap, abs(a - c0), abs(d - c1))
        assert a == c0 == half - F(7, 50) * half**n
        assert d == c1 == half + F(7, 50) * half**n
        assert b == F(12, 25) * F(3, 4)**n
        if n == 4:
            population = d
            population_after_dephasing = c1
            plus_probability = half + b
            plus_after_dephasing = half
        # Quantum channel: independent bit and phase flips.
        # A bit flip swaps the diagonal entries and preserves real b.
        a, d, b = (1 - p) * a + p * d, p * a + (1 - p) * d, (1 - 2 * q) * b
        # Classical comparison: the same population transition, no coherence.
        c0, c1 = c0 + p * (c1 - c0), c1 + p * (c0 - c1)
    gap = plus_probability - plus_after_dephasing
    assert max_population_gap == 0
    assert population == population_after_dephasing == F(407, 800)
    assert gap == F(243, 1600)
    print('Exact population checks: 13 time points, both states; maximum gap =', max_population_gap)
    print('Population of state 1 after four steps:', population, 'with or without dephasing')
    print('Phase-sensitive plus outcome at step four:', plus_probability, 'versus', plus_after_dephasing)
    print('Exact dephasing effect: population endpoint = 0; plus endpoint =', gap)
    print('Population equality holds at every step: both models have the same initial diagonal and identical diagonal recurrence.')


if __name__ == '__main__':
    main()
