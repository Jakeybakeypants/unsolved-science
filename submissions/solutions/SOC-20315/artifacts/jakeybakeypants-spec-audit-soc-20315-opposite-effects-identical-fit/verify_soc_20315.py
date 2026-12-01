from collections import Counter
from fractions import Fraction
from itertools import product


def enumerate_world(assignment_thresholds, outcome_thresholds):
    observed = Counter()
    intervention_successes = [0, 0]
    for context, assignment_draw, outcome_draw in product(range(2), range(10), range(100)):
        factor = int(assignment_draw < assignment_thresholds[context])
        success = int(outcome_draw < outcome_thresholds[context][factor])
        observed[factor, success] += 1
        for forced_factor in range(2):
            intervention_successes[forced_factor] += int(outcome_draw < outcome_thresholds[context][forced_factor])
    n = observed.total()
    risks = tuple(Fraction(count, n) for count in intervention_successes)
    return observed, risks


def observational_metrics(table):
    risks = [Fraction(table[x, 1], table[x, 0] + table[x, 1]) for x in range(2)]
    accuracy = Fraction(sum(max(table[x, 0], table[x, 1]) for x in range(2)), table.total())
    return risks[1] - risks[0], accuracy


if __name__ == '__main__':
    positive, positive_risks = enumerate_world((5, 5), ((22, 68), (22, 68)))
    negative, negative_risks = enumerate_world((1, 9), ((15, 5), (85, 75)))
    assert positive == negative == {(0, 0): 780, (0, 1): 220, (1, 0): 320, (1, 1): 680}
    observed_difference, accuracy = observational_metrics(positive)
    positive_effect = positive_risks[1] - positive_risks[0]
    negative_effect = negative_risks[1] - negative_risks[0]
    assert (observed_difference, accuracy) == (Fraction(46, 100), Fraction(73, 100))
    assert (positive_effect, negative_effect) == (Fraction(46, 100), Fraction(-10, 100))
    print('Exact observed counts in both worlds (factor, success):', dict(sorted(positive.items())))
    print(f'Observed success difference in both worlds: {observed_difference:+.0%}')
    print(f'Best accuracy using the observed factor alone in both worlds: {accuracy:.0%}')
    print(f'World A intervention: off={positive_risks[0]:.0%}, on={positive_risks[1]:.0%}, change={positive_effect:+.0%}')
    print(f'World B intervention: off={negative_risks[0]:.0%}, on={negative_risks[1]:.0%}, change={negative_effect:+.0%}')
    print('Identical observational evidence implies opposite intervention recommendations.')
