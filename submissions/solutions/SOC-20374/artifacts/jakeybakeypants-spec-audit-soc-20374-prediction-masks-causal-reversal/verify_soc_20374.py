from fractions import Fraction


def make_world(treated_counterfactual, untreated_counterfactual):
    rows = []
    for country, treated_successes, untreated_successes in [(0, 7, 3), (1, 9, 1)]:
        for index in range(10):
            rows.append((country, 1, treated_counterfactual, int(index < treated_successes)))
            rows.append((country, 0, int(index < untreated_successes), untreated_counterfactual))
    return rows


def observed(rows):
    return [(country, treatment, (y0, y1)[treatment]) for country, treatment, y0, y1 in rows]


def average_effect(rows):
    return Fraction(sum(y1 - y0 for _, _, y0, y1 in rows), len(rows))


def brier(rows, probabilities):
    return sum((probabilities[country, treatment] - outcome) ** 2
               for country, treatment, outcome in rows) / len(rows)


positive = make_world(0, 1)
negative = make_world(1, 0)
assert observed(positive) == observed(negative)

# Reserve a second copy of each population as the observational test set.
training = observed(positive)
probabilities = {}
for country in range(2):
    for treatment in range(2):
        outcomes = [y for c, t, y in training if (c, t) == (country, treatment)]
        probabilities[country, treatment] = Fraction(sum(outcomes), len(outcomes))
pooled_rate = Fraction(sum(y for _, _, y in training), len(training))
baseline = dict.fromkeys(probabilities, pooled_rate)

for label, world in [('A', positive), ('B', negative)]:
    test_rows = observed(world)
    model_score = brier(test_rows, probabilities)
    baseline_score = brier(test_rows, baseline)
    effect = average_effect(world)
    assert model_score == Fraction(3, 20)
    assert baseline_score == Fraction(1, 4)
    assert effect == {'A': Fraction(4, 5), 'B': Fraction(-1, 5)}[label]
    country_effects = [average_effect([row for row in world if row[0] == country])
                       for country in range(2)]
    print(f'World {label}: model Brier {float(model_score):.2f}, baseline {float(baseline_score):.2f}, causal effect {float(effect):+.2f}')
    print('Country effects:', ', '.join(f'{float(value):+.2f}' for value in country_effects))

print('Both worlds have identical observed rows and a 40% reduction in Brier loss.')
