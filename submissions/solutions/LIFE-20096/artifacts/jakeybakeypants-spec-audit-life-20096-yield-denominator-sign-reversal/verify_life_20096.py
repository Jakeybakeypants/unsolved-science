from fractions import Fraction
from itertools import product


def paired_randomization_p(differences):
    observed = abs(sum(differences))
    extreme = sum(
        abs(sum(sign * delta for sign, delta in zip(signs, differences))) >= observed
        for signs in product((-1, 1), repeat=len(differences))
    )
    return Fraction(extreme, 2 ** len(differences))


# Synthetic harvest records for 12 paired blocks. Each plot is one square
# meter and starts with 100 planted positions. Mass is in milligrams.
control = [(100, 100 * (10000 + 250 * i)) for i in range(12)]
treatment = [(50, 50 * (16000 + 400 * i)) for i in range(12)]


def per_survivor(plot):
    survivors, mass = plot
    return Fraction(mass, survivors)


def per_area(plot):
    return Fraction(plot[1], 1)


for label, endpoint, expected in (
    ('mg per surviving plant', per_survivor, Fraction(3, 5)),
    ('mg per square meter', per_area, Fraction(-1, 5)),
):
    c = list(map(endpoint, control))
    t = list(map(endpoint, treatment))
    change = sum(t) / sum(c) - 1
    differences = [b - a for a, b in zip(c, t)]
    wins = sum(delta > 0 for delta in differences)
    p = paired_randomization_p(differences)
    assert change == expected
    assert wins == (12 if expected > 0 else 0)
    assert p == Fraction(1, 2048)
    verdict = 'supports improvement' if change > 0 and p < Fraction(1, 20) else 'rejects improvement'
    print(f'{label}: {float(change):+.1%}, {wins}/12 treatment wins, paired two-sided p={float(p):.8f}; {verdict}')

print('Identical harvest records give opposite yield-improvement verdicts when only the denominator changes.')
