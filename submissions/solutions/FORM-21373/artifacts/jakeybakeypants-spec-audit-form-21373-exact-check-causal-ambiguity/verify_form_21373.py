from fractions import Fraction
from itertools import product


def main():
    # A indicates adoption of a grand challenge. Y is a binary legitimacy measure.
    observed = [(0, 0)] * 3 + [(0, 1)] + [(1, 0)] + [(1, 1)] * 3
    untreated_rate = Fraction(sum(y for a, y in observed if a == 0), 4)
    treated_rate = Fraction(sum(y for a, y in observed if a == 1), 4)
    gap = treated_rate - untreated_rate
    effects = set()

    for missing in product((0, 1), repeat=len(observed)):
        potential = [(a, y, other) if a == 0 else (a, other, y)
                     for (a, y), other in zip(observed, missing)]
        assert [(a, (y0, y1)[a]) for a, y0, y1 in potential] == observed
        effects.add(Fraction(sum(y1 - y0 for a, y0, y1 in potential), len(observed)))

    lower, upper = min(effects), max(effects)
    assert gap == Fraction(1, 2)
    assert (lower, upper) == (Fraction(-1, 4), Fraction(3, 4))
    assert effects == {Fraction(n, 8) for n in range(-2, 7)}
    print('Observed counts (A=0,Y=0; A=0,Y=1; A=1,Y=0; A=1,Y=1):',
          tuple(observed.count(pair) for pair in product((0, 1), repeat=2)))
    print(f'Exact observed legitimacy-rate gap: {gap}')
    print(f'Sharp average causal effect bounds with the same observed records: [{lower}, {upper}]')
    print('The same records admit negative, zero, and positive average causal effects.')


if __name__ == '__main__':
    main()
