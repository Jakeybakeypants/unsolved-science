from fractions import Fraction
from math import comb


def fisher_two_sided(first, second, size):
    total = first + second
    observed = comb(size, first) * comb(size, second)
    lower = max(0, total - size)
    upper = min(size, total)
    weights = [comb(size, x) * comb(size, total - x)
               for x in range(lower, upper + 1)]
    return Fraction(sum(weight for weight in weights if weight <= observed),
                    comb(2 * size, total))


def main():
    size = 100
    early = (80, 60)
    early_effect = Fraction(early[0] - early[1], size)
    p_value = fisher_two_sided(*early, size)
    assert p_value < Fraction(1, 100)
    print(f'Identical end-of-treatment data: {early[0]}/{size} vs {early[1]}/{size}')
    print(f'Early risk difference: {100 * float(early_effect):+.0f} pp, two-sided Fisher p={float(p_value):.6g}')

    effects = []
    for label, sustained in [('A', (70, 40)), ('B', (30, 50))]:
        relapsed = tuple(e - s for e, s in zip(early, sustained))
        never_responded = tuple(size - e for e in early)
        for s, r, n in zip(sustained, relapsed, never_responded):
            assert min(s, r, n) >= 0 and s + r + n == size
        assert tuple(s + r for s, r in zip(sustained, relapsed)) == early
        effect = Fraction(sustained[0] - sustained[1], size)
        effects.append(effect)
        print(f'Follow-up {label}: {sustained[0]}/{size} vs {sustained[1]}/{size}, sustained risk difference {100 * float(effect):+.0f} pp, relapses {relapsed}')
    assert effects == [Fraction(3, 10), Fraction(-1, 5)]
    print('The same early observations support opposite signs for the sustained contrast.')


if __name__ == '__main__':
    main()
