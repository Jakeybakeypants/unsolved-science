from fractions import Fraction


def outcomes(case_count):
    return [1] * case_count + [0] * (1000 - case_count)


def population(y1_cases_untreated, y0_cases_treated):
    untreated = [(0, y0, y1) for y0, y1 in zip(outcomes(300), outcomes(y1_cases_untreated))]
    treated = [(1, y0, y1) for y0, y1 in zip(outcomes(y0_cases_treated), outcomes(100))]
    return untreated + treated


def observed(rows):
    return [(a, y1 if a else y0) for a, y0, y1 in rows]


def brier(rows, predictions):
    return sum((predictions[a] - y) ** 2 for a, y in rows) / len(rows)


worlds = {
    'benefit': population(40, 400),
    'no effect': population(300, 100),
    'harm': population(500, 20),
}
records = observed(worlds['benefit'])
baseline = [Fraction(1, 5)] * 2
candidate = [Fraction(3, 10), Fraction(1, 10)]
base_loss = brier(records, baseline)
candidate_loss = brier(records, candidate)
assert base_loss == Fraction(16, 100)
assert candidate_loss == Fraction(15, 100)
print(f'Observational Brier loss: baseline={float(base_loss):.3f}, candidate={float(candidate_loss):.3f}, improvement={float((base_loss - candidate_loss) / base_loss):.2%}')
expected = [Fraction(-28, 100), Fraction(0), Fraction(14, 100)]
for (label, rows), target in zip(worlds.items(), expected):
    assert observed(rows) == records
    risk_no_policy = Fraction(sum(y0 for _, y0, _ in rows), len(rows))
    risk_policy = Fraction(sum(y1 for _, _, y1 in rows), len(rows))
    effect = risk_policy - risk_no_policy
    assert effect == target
    print(f'{label}: identical observed records; no-policy risk={float(risk_no_policy):.1%}, policy risk={float(risk_policy):.1%}, effect={100 * float(effect):+.1f} percentage points')
assert all(y1 <= y0 for label in ('benefit', 'no effect') for _, y0, y1 in worlds[label])
print('Even under individual-level no-harm monotonicity, the same score is compatible with a 28-point reduction or no effect.')