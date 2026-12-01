from fractions import Fraction


def complete_population(missing_y0, missing_y1):
    rows = []
    for exposed, observed, count in ((0, 0, 20), (0, 1, 30), (1, 0, 10), (1, 1, 40)):
        y0, y1 = (missing_y0, observed) if exposed else (observed, missing_y1)
        rows.extend([(exposed, y0, y1)] * count)
    return rows


def observed_records(rows):
    return [(exposed, y1 if exposed else y0) for exposed, y0, y1 in rows]


def risk(records, group):
    outcomes = [outcome for exposed, outcome in records if exposed == group]
    return Fraction(sum(outcomes), len(outcomes))


def average_effect(rows):
    return Fraction(sum(y1 - y0 for _, y0, y1 in rows), len(rows))


positive = complete_population(0, 1)
negative = complete_population(1, 0)
records = observed_records(positive)
assert records == observed_records(negative)
association = risk(records, 1) - risk(records, 0)
positive_effect = average_effect(positive)
negative_effect = average_effect(negative)
assert (association, positive_effect, negative_effect) == (Fraction(1, 5), Fraction(3, 5), Fraction(-2, 5))
print(f'Identical observations in both models: exposed 40/50, unexposed 30/50')
print(f'Observed risk difference in both models: {association:+.2%}' if False else f'Observed risk difference in both models: {float(association):+.0%}')
print(f'Population average causal effects: {float(positive_effect):+.0%} and {float(negative_effect):+.0%}')
print('Any screening statistic computed solely from the observed records is identical.')
