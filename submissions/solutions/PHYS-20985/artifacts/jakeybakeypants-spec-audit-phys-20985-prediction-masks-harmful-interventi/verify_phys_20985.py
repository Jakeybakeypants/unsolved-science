from fractions import Fraction
from statistics import mean


def observed_rows(population):
    return [(assigned, treated if assigned else untreated)
            for assigned, untreated, treated in population]


def mae(rows, predictions):
    return mean(abs(outcome - predictions[assigned])
                for assigned, outcome in rows)


def average_effect(population):
    return Fraction(sum(treated - untreated
                        for _, untreated, treated in population),
                    len(population))


# Each tuple gives observed assignment and both potential outcomes.
# Outcomes are weekly grams of animal products per person.
beneficial = [(0, 100, 60), (1, 100, 60)] * 200
harmful = [(0, 100, 120), (1, 40, 60)] * 200
beneficial_rows = observed_rows(beneficial)
harmful_rows = observed_rows(harmful)
assert beneficial_rows == harmful_rows

train = beneficial_rows[:200]
baseline_value = mean(outcome for _, outcome in train)
baseline = {assignment: baseline_value for assignment in (0, 1)}
predictor = {assignment: mean(outcome for group, outcome in train
                              if group == assignment)
             for assignment in (0, 1)}

for label, population, rows in (
    ('beneficial', beneficial, beneficial_rows),
    ('harmful', harmful, harmful_rows),
):
    baseline_error = mae(rows[200:], baseline)
    predictor_error = mae(rows[200:], predictor)
    effect = average_effect(population)
    assert baseline_error == 20 and predictor_error == 0
    assert effect == (-40 if label == 'beneficial' else 20)
    print(f'{label}: held-out baseline MAE={baseline_error:g}, predictor MAE={predictor_error:g}, true intervention effect={float(effect):+g} grams/person/week')

print('All 400 observed assignment and outcome pairs match across worlds.')
print('The same strict benchmark win is compatible with opposite causal effects.')
