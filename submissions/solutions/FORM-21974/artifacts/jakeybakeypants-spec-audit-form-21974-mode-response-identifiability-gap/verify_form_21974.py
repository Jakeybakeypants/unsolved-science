from collections import Counter
from fractions import Fraction
from math import isclose, log

# Each row is an equally probable pair of potential outcomes (web, in person).
# Outcome 0 means missing, 1 means answered without the feature,
# and 2 means answered with the feature.
WORLDS = (
    ((2, 1), (1, 0), (0, 2), (0, 0)),
    ((1, 2), (2, 0), (0, 1), (0, 0)),
)


def observable_law(rows):
    return {
        (mode, outcome): Fraction(count, 2 * len(rows))
        for mode in range(2)
        for outcome, count in Counter(row[mode] for row in rows).items()
    }


def always_responder_effect(rows):
    paired = [(web, person) for web, person in rows if web and person]
    return Fraction(sum(int(web == 2) - int(person == 2) for web, person in paired), len(paired))


def log_loss(law, predictor):
    return -sum(float(mass) * log(float(predictor[mode, outcome]))
                for (mode, outcome), mass in law.items())


def main():
    laws = tuple(observable_law(rows) for rows in WORLDS)
    effects = tuple(always_responder_effect(rows) for rows in WORLDS)
    assert laws[0] == laws[1]
    assert effects == (1, -1)
    predictor = {key: 2 * mass for key, mass in laws[0].items()}
    baseline = {key: Fraction(1, 3) for key in predictor}
    gains = tuple(log_loss(law, baseline) - log_loss(law, predictor) for law in laws)
    assert gains[0] == gains[1] and gains[0] > 0
    assert isclose(gains[0], log(3) - 1.5 * log(2))
    error_floor = abs(effects[0] - effects[1]) / 2
    assert error_floor == 1
    print('Conditional probabilities (missing, feature absent, feature present):')
    for mode, name in enumerate(('Web', 'In person')):
        values = ', '.join(str(predictor[mode, outcome]) for outcome in range(3))
        print(f'  {name}: {values}')
    print(f'Always-responder effects (web minus in person): {float(effects[0]):+.3f} and {float(effects[1]):+.3f}')
    print(f'Log-loss gain over illustrative uniform baseline: {gains[0]:.6f} nats per observation in both worlds')
    print(f'Minimax expected absolute causal-effect error from observables: {float(error_floor):.3f}')


if __name__ == '__main__':
    main()
